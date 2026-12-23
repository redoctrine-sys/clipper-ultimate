#!/usr/bin/env python3
"""campaign_hunter.py — Campaign Hunter: discovery publik + validitas + shortlist + tracking harian ([T]).

Hanya membaca endpoint publik tanpa login/kredensial (references/campaign-rewards.md §2):
Content Rewards (pagination nextCursor sampai null, dedupe per id) dan Clipster
(page=N sampai habis). Tidak join/posting/submit. Saring §3, ranking §4:
expected $/clip = (totalViews/approved/1000)*CPM; views-to-pay = min_payout/CPM*1000.
Status [T]: belum divalidasi produksi; keputusan mengambil campaign = Skipper.
"""
import argparse, datetime, json, math, os, re, sys, urllib.request, urllib.error
from urllib.parse import urlparse
from collections import Counter
from datetime import datetime, timedelta, timezone

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
CR_URL = "https://contentrewards.com/api/campaign/campaigns/discover?collapseGroups=false&limit=50&view=summary"
CLIPSTER_URL = "https://api.clipster.com/campaigns/public?page={page}&limit=50"
BANNED = ("gambling","casino","betting","judi","togel","slot gacor","adult","porn","propaganda")
UGC_WORDS = ("facecam","face cam","show your face","your face","film yourself","record yourself","speaking to camera","talking head","wajahmu","rekam dirimu")
SAMPEL_KECIL = 20; BPS_TUTUP = 9800


# Deteksi bahasa heuristik [T]: kata kunci eksplisit menang, lalu aksara, lalu kata fungsi.
# Bukan saringan: semua bahasa tetap masuk ranking payment.
BAHASA_KATA = {
 "spanyol": ("spanish","español","espanol","castellano","en español","latam","mexico","méxico","argentina","colombia"),
 "indonesia": ("indonesia","bahasa indonesia","indonesian"),
 "portugis": ("portuguese","português","portugues","brasil","brazil","portugal"),
 "prancis": ("french","français","francais","france"),
 "jerman": ("german","deutsch","germany","deutschland"),
 "hindi": ("hindi","india hindi"),
 "arab": ("arabic","arab","العربية"),
 "korea": ("korean","korea","한국"),
 "jepang": ("japanese","japan","日本"),
 "belanda": ("dutch","nederlands","netherlands","holland"),
 "italia": ("italian","italiano","italy","italia"),
 "turki": ("turkish","türkçe","turkey","türkiye"),
 "rusia": ("russian","русский","russia"),
 "filipina": ("filipino","tagalog","philippines"),
 "vietnam": ("vietnamese","tiếng việt","vietnam"),
 "thai": ("thai","thailand","ภาษาไทย"),
 "inggris": ("english","english only","in english","us audience","usa","united states"),
}
KATA_FUNGSI = {
 "inggris": (" the "," and "," with "," your "," you "," for "," this "," from "," must "," post "," video "),
 "spanyol": (" el "," la "," los "," las "," una "," para "," con "," del "," que "," por "),
 "indonesia": (" yang "," dan "," untuk "," dengan "," dari "," ini "," harus "," buat "," video "),
 "portugis": (" o "," a "," os "," as "," uma "," para "," com "," do "," que "," por "),
 "prancis": (" le "," la "," les "," une "," pour "," avec "," des "," qui "," dans "),
 "jerman": (" der "," die "," das "," und "," für "," mit "," von "," den "," ist "),
 "belanda": (" de "," het "," een "," voor "," met "," van "," en "," op "),
 "italia": (" il "," lo "," gli "," una "," per "," con "," del "," che "),
}
def detect_bahasa(teks, nama=""):
    t=" "+re.sub(r"\s+"," ",str(teks or "").casefold())+" "
    if "non-english" in t or "non english" in t: return "non-inggris (eksplisit)"
    n=" "+str(nama or "").casefold()+" "
    skor={}
    for b,katas in BAHASA_KATA.items():
        v=sum(3 for k in katas if k in t)+sum(6 for k in katas if k in n)
        if v: skor[b]=skor.get(b,0)+v
    for b,katas in KATA_FUNGSI.items():
        n=sum(t.count(k) for k in katas)
        if n: skor[b]=skor.get(b,0)+n
    # aksara non-latin
    for b,pat in (("arab",r"[\u0600-\u06ff]"),("korea",r"[\uac00-\ud7a3]"),("jepang",r"[\u3040-\u30ff]"),("rusia",r"[\u0400-\u04ff]"),("thai",r"[\u0e00-\u0e7f]"),("hindi",r"[\u0900-\u097f]")):
        if len(re.findall(pat,t))>=3: skor[b]=skor.get(b,0)+5
    if not skor: return "tidak diketahui"
    b,n=max(skor.items(),key=lambda kv:kv[1])
    return b if n>=2 else "tidak diketahui"

def fetch_json(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, json.loads(r.read().decode("utf-8"))

def fetch_cr(fetch=fetch_json, max_pages=100):
    pages, items, cursor, statuses = [], [], None, []
    for _ in range(max_pages):
        url = CR_URL + (f"&cursor={urllib.parse.quote(cursor)}" if cursor else "")
        status, data = fetch(url); statuses.append(status); pages.append(data)
        items.extend(data.get("data") or [])
        cursor = (data.get("pagination") or {}).get("nextCursor")
        if not cursor: break
    return items, {"http_status": statuses, "halaman": len(pages), "mentah": len(items)}, pages

def fetch_clipster(fetch=fetch_json, max_pages=100):
    pages, items, statuses = [], [], []
    for page in range(1, max_pages + 1):
        status, data = fetch(CLIPSTER_URL.format(page=page)); statuses.append(status); pages.append(data)
        batch = ((data.get("data") or {}).get("campaigns") or [])
        items.extend(batch)
        total = (data.get("data") or {}).get("total_campaigns_count")
        if not batch or (isinstance(total, int) and len(items) >= total): break
    return items, {"http_status": statuses, "halaman": len(pages), "mentah": len(items)}, pages

def _num(x):
    try: return float(x) if x is not None and x != "" else None
    except (TypeError, ValueError): return None

def norm_cr(it, platform):
    m = it.get("metrics") or {}
    pay = next((p for p in (it.get("payouts") or []) if isinstance(p, dict) and p.get("platform") == platform), None)
    bud, spent = _num(it.get("budgetCents")), _num(m.get("budgetSpentCents"))
    cfg = ((it.get("configuration") or {}).get("requirement") or {})
    cats = [c.get("name","") for c in (it.get("categories") or []) if isinstance(c, dict)]
    return {"papan":"content-rewards","id":it.get("id"),"nama":it.get("name") or "","url":f"https://contentrewards.com/c/campaigns/{it.get('id')}",
      "status":it.get("status"),"aktif":str(it.get("status","")).casefold()=="active","private":bool(it.get("private")),
      "platforms":it.get("platforms") or [],"platform_diterima":platform in (it.get("platforms") or []) and pay is not None,
      "tipe_payout":it.get("payoutType"),"cpm_usd":(_num(pay.get("rateCents"))/100 if pay and _num(pay.get("rateCents")) is not None else None),
      "min_payout_usd":(_num(pay.get("minPayoutCents"))/100 if pay and _num(pay.get("minPayoutCents")) is not None else None),
      "max_payout_usd":(_num(pay.get("maxPayoutCents"))/100 if pay and _num(pay.get("maxPayoutCents")) is not None else None),
      "sisa_budget_usd":((bud-spent)/100 if bud is not None and spent is not None else None),
      "budget_progress_bps":it.get("budgetProgressBps", m.get("budgetProgressBps")),
      "total_views":m.get("totalViews"),"approved_count":m.get("approvedSubmissionCount"),"creator_count":m.get("creatorCount"),
      "butuh_aplikasi":bool(it.get("requiresApplication")),"draft_first":bool(cfg.get("preApproval")),
      "musik_sound_resmi":any("music" in c.casefold() or "sound" in c.casefold() for c in cats),"kategori":cats,"min_followers":None,"geo":None,
      "payout_per_platform":{q.get("platform"):{"cpm_usd":(_num(q.get("rateCents"))/100 if _num(q.get("rateCents")) is not None else None),"min_payout_usd":(_num(q.get("minPayoutCents"))/100 if _num(q.get("minPayoutCents")) is not None else None)} for q in (it.get("payouts") or []) if isinstance(q,dict) and q.get("platform")},
      "durasi_min_detik":None,"tipe_mentah":None,"niche":[],
      "teks":" ".join([str(it.get("name") or ""),str(it.get("description") or "")," ".join(cats)])}

def norm_clipster(it, platform):
    plats = [str(p).replace("SOCIAL_MEDIA_PLATFORM_","").casefold() for p in (it.get("allowed_platforms") or [])]
    rate = _num(it.get("rate_per_one_thousand_views")); minviews = _num(it.get("minimum_views_for_earnings"))
    st = it.get("statistics") or {}
    guide = " ".join(str(g.get("content") or "") for g in (it.get("guidelines") or []) if isinstance(g, dict))
    return {"papan":"clipster","id":it.get("id"),"nama":it.get("name") or "","url":f"https://clipster.com/campaigns/{it.get('id')}",
      "status":it.get("status"),"aktif":str(it.get("status","")).upper().endswith("ACTIVE"),"private":False,
      "platforms":plats,"platform_diterima":platform in plats,
      "tipe_payout":"cpm","cpm_usd":rate,
      "min_payout_usd":(rate*minviews/1000 if rate is not None and minviews is not None else None),
      "max_payout_usd":_num(it.get("max_earnings_per_submission")),
      "sisa_budget_usd":None,"budget_progress_bps":None,
      "total_views":st.get("approved_view_count"),"approved_count":st.get("approved_submissions", st.get("total_approved")),"creator_count":st.get("unique_creator_count", st.get("creator_count")),
      "butuh_aplikasi":bool(it.get("is_application_only")),"draft_first":False,
      "musik_sound_resmi":bool(it.get("require_sound_usage")) or str(it.get("type","")).upper().endswith("MUSIC"),
      "kategori":[it.get("category"),it.get("type")],"min_followers":it.get("minimum_followers"),
      "payout_per_platform":{str(q.get("platform","")).replace("SOCIAL_MEDIA_PLATFORM_","").casefold():{"cpm_usd":_num(q.get("rate_per_one_thousand_views")) or rate,"min_payout_usd":(((_num(q.get("rate_per_one_thousand_views")) or rate)*minviews/1000) if (_num(q.get("rate_per_one_thousand_views")) or rate) is not None and minviews is not None else None)} for q in (it.get("platforms") or []) if isinstance(q,dict)} or {pl:{"cpm_usd":rate,"min_payout_usd":(rate*minviews/1000 if rate is not None and minviews is not None else None)} for pl in plats},
      "durasi_min_detik":_num(it.get("minimum_submission_duration_seconds")),"tipe_mentah":it.get("type"),
      "niche":((it.get("niche_data") or {}).get("niches") or []),
      "geo":it.get("geo_rules") if it.get("geo_restrictions_enabled") else None,
      "teks":" ".join([str(it.get("name") or ""),str(it.get("description") or ""),guide,str(it.get("category") or ""),str(it.get("type") or "")])}

def geo_summary(geo):
    # geo_rules Clipster = ambang audiens per negara (gte/lte %), bukan larangan peserta.
    if not geo: return None
    if isinstance(geo,list):
        parts=[]
        for g in geo:
            if isinstance(g,dict): parts.append(f"{g.get('label') or ','.join(g.get('countries') or [])} {g.get('operator')} {g.get('threshold')}%")
        return "; ".join(parts) or str(geo)[:200]
    return str(geo)[:200]

FORMAT_KATA = (
 ("musik/sound resmi", ("music","sound campaign","official sound","song","lagu","musik")),
 ("UGC", ("ugc","user generated","film yourself","record yourself","facecam","talking head")),
 ("gameplay", ("gameplay","gaming","game ","roblox","minecraft","fortnite","gta")),
 ("trailer/film", ("trailer","movie","film","cinema","series","episode")),
 ("podcast/dialog", ("podcast","interview","dialog","conversation","talk show")),
 ("statis/slideshow", ("slideshow","photo","image","poster","static","carousel")),
)
def klasifikasi_format(c):
    txt=" "+c["teks"].casefold()+" "
    if c.get("musik_sound_resmi"): return "musik/sound resmi"
    for nama,katas in FORMAT_KATA:
        if any(k in txt for k in katas): return nama
    return "clipping umum"
def kategori_utama(c):
    for k in c.get("kategori") or []:
        if k: return str(k).replace("CAMPAIGN_CATEGORY_","").replace("CAMPAIGN_TYPE_","").strip().title()
    return "tidak diketahui"
def evaluate(c, platform, views_realistis, min_budget_usd=300):
    alasan, label = [], []
    if not c["aktif"]: alasan.append("tidak aktif")
    if c["private"]: alasan.append("private")
    if not c["platform_diterima"]: alasan.append(f"platform {platform} tidak diterima/tidak ada payout")
    txt = c["teks"].casefold()
    kena = [w for w in BANNED if w in txt]
    if kena: alasan.append("kategori terlarang: "+",".join(kena))
    if c["sisa_budget_usd"] is not None and c["sisa_budget_usd"] < min_budget_usd:
        alasan.append(f"sisa budget < ${min_budget_usd:.0f}")
    if isinstance(c["budget_progress_bps"],(int,float)) and c["budget_progress_bps"] >= BPS_TUTUP:
        alasan.append("budget hampir habis (bps>=9800)")
    if c["tipe_payout"] not in (None,"cpm"): alasan.append(f"bukan CPM ({c['tipe_payout']})")
    cpm, mp = c["cpm_usd"], c["min_payout_usd"]
    vtp = mp/cpm*1000 if isinstance(cpm,(int,float)) and cpm>0 and isinstance(mp,(int,float)) else None
    if not isinstance(cpm,(int,float)) or cpm<=0: alasan.append("CPM kosong/0")
    if mp is None: alasan.append("min payout kosong")
    if vtp is not None and vtp > views_realistis: alasan.append(f"views-to-pay > views realistis {views_realistis:.0f}")
    exp = None; tv, ap = c["total_views"], c["approved_count"]
    if isinstance(tv,(int,float)) and isinstance(ap,(int,float)) and ap>0 and isinstance(cpm,(int,float)):
        exp = tv/ap/1000*cpm
        if ap < SAMPEL_KECIL: label.append("sampel kecil tidak andal")
    else: label.append("expected tidak diketahui")
    if c["butuh_aplikasi"]: label.append("butuh keputusan Skipper (aplikasi)")
    if any(w in txt for w in UGC_WORDS): label.append("butuh keputusan Skipper (UGC wajah/suara)")
    if c["musik_sound_resmi"]: label.append("musik wajib sound resmi")
    if c["draft_first"]: label.append("draft-first")
    if c["sisa_budget_usd"] is None: label.append("budget tidak diketahui")
    if c["geo"]: label.append("geo audience: "+geo_summary(c["geo"])+" (info, bukan saring negara asal)")
    if isinstance(c["min_followers"],(int,float)) and c["min_followers"]>0: label.append(f"min followers {int(c['min_followers'])}")
    out = {k:c[k] for k in ("papan","id","nama","url","status","platforms","kategori","cpm_usd","min_payout_usd","max_payout_usd","sisa_budget_usd","approved_count","total_views","creator_count")}
    out.update({"payout_per_platform":c.get("payout_per_platform") or {},"format_media":klasifikasi_format(c),
                "kategori_utama":kategori_utama(c),"durasi_min_detik":c.get("durasi_min_detik"),"niche":c.get("niche") or []})
    # Skor payment: expected diutamakan, didiskon sampel kecil, dibonus sisa budget sehat & views-to-pay rendah.
    score=None
    if exp is not None:
        rel=math.sqrt(min(ap,20)/20) if isinstance(ap,(int,float)) and ap>0 else 0.3
        bud_factor=1+min(c["sisa_budget_usd"] or 0,10000)/10000*0.2
        vtp_factor=1.2-(vtp/views_realistis*0.2 if vtp is not None else 0.2)
        score=round(exp*rel*bud_factor*vtp_factor,4)
    out.update({"bahasa_terdeteksi":detect_bahasa(c["teks"], c["nama"]),"payment_score":score,"geo_info":geo_summary(c["geo"]) if c["geo"] else None,
                "views_to_pay":round(vtp) if vtp is not None else None,
                "expected_usd_per_clip":round(exp,4) if exp is not None else None,
                "label":label,"alasan_gugur":alasan,"lolos":not alasan})
    return out


def analisis_celah(hasil):
    """Kelompok bahasa: payment vs kepadatan persaingan. Sepi+berbayar = celah [T]."""
    grup={}
    for h in hasil:
        g=grup.setdefault(h["bahasa_terdeteksi"],{"bahasa":h["bahasa_terdeteksi"],"campaign":0,"lolos":0,"approved":0,"creator":0,"views":0,"sisa_budget_usd":0.0,"cpm":[],"expected":[],"vtp":[]})
        g["campaign"]+=1; g["lolos"]+=1 if h["lolos"] else 0
        if not h["lolos"]: continue
        if isinstance(h.get("approved_count"),(int,float)): g["approved"]+=h["approved_count"]
        if isinstance(h.get("creator_count"),(int,float)): g["creator"]+=h["creator_count"]
        if isinstance(h.get("total_views"),(int,float)): g["views"]+=h["total_views"]
        if isinstance(h.get("sisa_budget_usd"),(int,float)): g["sisa_budget_usd"]+=h["sisa_budget_usd"]
        if h["lolos"]:
            if h.get("cpm_usd"): g["cpm"].append(h["cpm_usd"])
            if h.get("expected_usd_per_clip") is not None: g["expected"].append(h["expected_usd_per_clip"])
            if h.get("views_to_pay"): g["vtp"].append(h["views_to_pay"])
    out=[]
    for g in grup.values():
        med=lambda xs: sorted(xs)[len(xs)//2] if xs else None
        g["cpm_median_lolos"]=med(g.pop("cpm")); g["expected_median_lolos"]=med(g.pop("expected")); g["views_to_pay_median_lolos"]=med(g.pop("vtp"))
        g["approved_per_campaign_lolos"]=round(g["approved"]/g["lolos"],1) if g["lolos"] else None
        g["creator_per_campaign_lolos"]=round(g["creator"]/g["lolos"],1) if g["lolos"] else None
        g["views_per_approved"]=round(g["views"]/g["approved"]) if g["approved"] else None
        # skor celah: payment median tinggi, persaingan per campaign rendah, ada budget
        if g["lolos"] and g["expected_median_lolos"] is not None:
            g["skor_celah"]=round(g["expected_median_lolos"]/(1+(g["approved_per_campaign_lolos"] or 0)/50),3)
        else: g["skor_celah"]=None
        out.append(g)
    return sorted(out,key=lambda g:(g["skor_celah"] is None,-(g["skor_celah"] or 0)))

def _grup_stats(grup):
    out=[]
    for nama,g in grup.items():
        med=lambda xs: sorted(xs)[len(xs)//2] if xs else None
        g["cpm_median_lolos"]=med(g.pop("cpm")); g["expected_median_lolos"]=med(g.pop("expected")); g["views_to_pay_median_lolos"]=med(g.pop("vtp"))
        g["approved_per_campaign_lolos"]=round(g["approved"]/g["lolos"],1) if g["lolos"] else None
        g["creator_per_campaign_lolos"]=round(g["creator"]/g["lolos"],1) if g["lolos"] else None
        g["skor_celah"]=round(g["expected_median_lolos"]/(1+(g["approved_per_campaign_lolos"] or 0)/50),3) if g["lolos"] and g["expected_median_lolos"] is not None else None
        out.append(g)
    return sorted(out,key=lambda g:(g["skor_celah"] is None,-(g["skor_celah"] or 0)))
def _tambah(grup,nama,h,lolos,cpm=None,vtp=None,expected=None):
    g=grup.setdefault(nama,{"kelompok":nama,"campaign":0,"lolos":0,"approved":0,"creator":0,"sisa_budget_usd":0.0,"cpm":[],"expected":[],"vtp":[]})
    g["campaign"]+=1
    if not lolos: return
    g["lolos"]+=1
    if isinstance(h.get("approved_count"),(int,float)): g["approved"]+=h["approved_count"]
    if isinstance(h.get("creator_count"),(int,float)): g["creator"]+=h["creator_count"]
    if isinstance(h.get("sisa_budget_usd"),(int,float)): g["sisa_budget_usd"]+=h["sisa_budget_usd"]
    if cpm: g["cpm"].append(cpm)
    if expected is not None: g["expected"].append(expected)
    if vtp: g["vtp"].append(vtp)
def analisis_celah_media(hasil, views_realistis=1000):
    """Celah media [T]: platform, format, kategori, durasi. Kepadatan approved/creator
    adalah angka level campaign (papan tidak memecahnya per platform) — dibaca sebagai
    kepadatan campaign yang menerima platform itu, bukan clipper khusus platform itu."""
    plat, fmt, kat, dur = {}, {}, {}, {}
    for h in hasil:
        _tambah(fmt,h.get("format_media") or "tidak diketahui",h,h["lolos"],h.get("cpm_usd"),h.get("views_to_pay"),h.get("expected_usd_per_clip"))
        _tambah(kat,h.get("kategori_utama") or "tidak diketahui",h,h["lolos"],h.get("cpm_usd"),h.get("views_to_pay"),h.get("expected_usd_per_clip"))
        d=h.get("durasi_min_detik")
        dlab="tidak diketahui [T]" if d is None else ("<15 dtk" if d<15 else "15-30 dtk" if d<=30 else "31-60 dtk" if d<=60 else ">60 dtk")
        _tambah(dur,dlab,h,h["lolos"],h.get("cpm_usd"),h.get("views_to_pay"),h.get("expected_usd_per_clip"))
        for pl in h.get("platforms") or []:
            pay=(h.get("payout_per_platform") or {}).get(pl) or {}
            cpm,mp=pay.get("cpm_usd"),pay.get("min_payout_usd")
            vtp=mp/cpm*1000 if cpm and mp is not None else None
            # lolos platform: gerbang payment platform itu + bukan terlarang/budget habis
            lolos_pl=bool(cpm and vtp is not None and vtp<=views_realistis and not any(a.startswith(("kategori terlarang","sisa budget","budget hampir","tidak aktif","private","bukan CPM")) for a in h["alasan_gugur"]))
            exp=None; tv,ap=h.get("total_views"),h.get("approved_count")
            if isinstance(tv,(int,float)) and isinstance(ap,(int,float)) and ap>0 and cpm: exp=round(tv/ap/1000*cpm,4)
            _tambah(plat,pl,h,lolos_pl,cpm,round(vtp) if vtp else None,exp)
    return {"platform":_grup_stats(plat),"format":_grup_stats(fmt),"kategori":_grup_stats(kat),"durasi_min":_grup_stats(dur),
            "catatan":"[T] approved/creator level campaign, bukan per platform; durasi hanya Clipster yang menyediakan, CR tidak diketahui"}

def hunt(cr_items, clipster_items, platform="tiktok", views_realistis=1000, min_budget_usd=300):
    hasil, seen = [], set()
    for norm, items in ((norm_cr,cr_items),(norm_clipster,clipster_items)):
        for it in items:
            if not isinstance(it,dict) or it.get("id") in seen: continue
            seen.add(it.get("id")); hasil.append(evaluate(norm(it,platform),platform,views_realistis,min_budget_usd))
    shortlist = sorted([h for h in hasil if h["lolos"]],
        key=lambda r:(r["payment_score"] is None, -(r["payment_score"] or 0), r["views_to_pay"] or 0, -(r["sisa_budget_usd"] or 0)))
    sebab = Counter()
    for h in hasil:
        for a in h["alasan_gugur"]: sebab[a.split(" (")[0].split(":")[0]] += 1
    return {"parameter":{"platform":platform,"views_realistis":views_realistis,"min_budget_usd":min_budget_usd,
             "catatan":"ambang [T]; keputusan mengambil campaign = Skipper; tanpa join/posting/submit"},
            "total_unik":len(hasil),"lolos":len(shortlist),"gugur":len(hasil)-len(shortlist),
            "gugur_per_sebab":dict(sebab.most_common()),"bahasa_total":dict(Counter(h["bahasa_terdeteksi"] for h in hasil).most_common()),"bahasa_lolos":dict(Counter(h["bahasa_terdeteksi"] for h in shortlist).most_common()),"celah_bahasa":analisis_celah(hasil),"celah_media":analisis_celah_media(hasil,views_realistis),"shortlist":shortlist,"semua":hasil}

search = hunt  # alias lama

def markdown(res, meta):
    p=res["parameter"]; lines=[f"# Campaign Hunter — {meta['tanggal']}","[T] belum divalidasi produksi. Discovery publik tanpa login; tidak ada join/posting/submit.",
      f"Platform tujuan: {p['platform']} · views realistis: {p['views_realistis']:.0f} · ambang sisa budget: ${p['min_budget_usd']:.0f}","",
      f"Total unik: {res['total_unik']} · lolos: {res['lolos']} · gugur: {res['gugur']}","Bahasa tidak disaring; bahasa_terdeteksi heuristik dari nama+deskripsi+guidelines [T].","",
      "## Bahasa (total / lolos)",""]+[f"- {b}: {n} / {res.get('bahasa_lolos',{}).get(b,0)}" for b,n in res.get("bahasa_total",{}).items()]+["",
      "## Gugur per sebab",""]+[f"- {k}: {v}" for k,v in res["gugur_per_sebab"].items()]+["","## Shortlist teratas","",
      "| # | Campaign | Papan | Bahasa | CPM $ | Min $ | Views-to-pay | Expected $/clip | Sisa budget $ | Approved | Label |",
      "|---|---|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for i,r in enumerate(res["shortlist"][:50],1):
        lines.append(f"| {i} | [{r['nama'][:60]}]({r['url']}) | {r['papan']} | {r.get('bahasa_terdeteksi','')} | {r['cpm_usd']} | {r['min_payout_usd']} | {r['views_to_pay']} | {r['expected_usd_per_clip']} | {r['sisa_budget_usd']} | {r['approved_count']} | {'; '.join(r['label'])} |")
    for dimensi,judul in (("platform","Platform"),("format","Format"),("kategori","Kategori"),("durasi_min","Durasi minimum")):
        rows=(res.get("celah_media") or {}).get(dimensi) or []
        lines+=["",f"## Celah media: {judul}","[T] approved/creator level campaign.","","| Kelompok | Campaign | Lolos | Approved/campaign | Creator/campaign | CPM median $ | Expected median $ | Views-to-pay median | Sisa budget $ | Skor celah |","|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for g in rows[:15]:
            lines.append(f"| {g['kelompok']} | {g['campaign']} | {g['lolos']} | {g['approved_per_campaign_lolos']} | {g['creator_per_campaign_lolos']} | {g['cpm_median_lolos']} | {g['expected_median_lolos']} | {g['views_to_pay_median_lolos']} | {round(g['sisa_budget_usd'],2)} | {g['skor_celah']} |")
    return "\n".join(lines)+"\n"


# --- Snapshot earnings + akun lokal (data mesin ini, tidak ikut repo) ---
MEDIA_DARI_HOST = (("tiktok.","tiktok"),("youtube.","youtube"),("youtu.be","youtube"),
                   ("instagram.","instagram"),("facebook.","facebook"),("fb.watch","facebook"),
                   ("x.com","x"),("twitter.","x"))
STATUS_KLIP = ("belum_submit","pending","tracking","review_required","approved","rejected","deleted","paid")
MEDIA_AKUN = ("tiktok","youtube","instagram","facebook","x")
ATURAN_AKUN = {
 "tiktok":"Tanpa batas akun terpublikasi [S]; 1 email/nomor = 1 akun; satu akun satu niche/bahasa [K].",
 "youtube":"Banyak channel boleh; channel per niche/bahasa [K]; jangan campur aset orisinal YPP.",
 "instagram":"Maks 10 login bersamaan, 1 email maks 5 akun [S]; akun per niche [K].",
 "facebook":"1 akun personal per orang [S]; klaster niche lewat Page per niche [K], bukan akun kedua.",
 "x":"Maks 10 akun tujuan berbeda non-duplikatif [S]; rekomendasi maks 2-3 niche beda [K].",
}
REKOMENDASI_AKUN = ("Mulai 1 akun per media untuk niche/bahasa pertama dari celah Hunter; "
  "Facebook 1 personal + Page per niche; X maks 2-3; akun kedua hanya untuk niche/bahasa "
  "kedua yang terbukti, bukan menggandakan klip sama. Urutan: TikTok, Facebook Page, "
  "Instagram, YouTube, X terakhir. (references/aturan-akun-clipper.md [T])")

def media_dari_url(url):
    host=(urlparse(str(url or "")).hostname or "").lower()
    for kunci,media in MEDIA_DARI_HOST:
        if kunci in host: return media
    return "tidak diketahui"

def _grup(klip,kunci):
    agg={}
    for k in klip:
        nama=kunci(k) or "tidak diketahui"
        a=agg.setdefault(nama,{"nama":nama,"klip":0,"views":0,"earn_usd":0.0,"approved":0,"rejected":0})
        a["klip"]+=1; a["views"]+=k.get("views") or 0
        a["earn_usd"]=round(a["earn_usd"]+(k.get("earn_usd") or 0),4)
        a["approved"]+=k.get("status") in ("approved","paid"); a["rejected"]+=k.get("status")=="rejected"
    return sorted(agg.values(),key=lambda a:-a["earn_usd"])

def earnings_snapshot(ledger_path):
    """Ringkasan earnings hari itu dari ledger lokal; belum ada ledger = nol jujur."""
    kosong={"ada_ledger":False,"total_klip":0,"total_views":0,"total_earnings_usd":0.0,
      "cair_usd":0.0,"menunggu_cair_usd":0.0,"earn_status_lain_usd":0.0,
      "per_papan":[],"per_campaign":[],"per_media":[],
      "per_status":{st:0 for st in STATUS_KLIP},"menunggu_keputusan":0,"jadwal_cair":[],
      "catatan":"Belum ada ledger earnings di mesin ini (campaign-hunter/ledger.json); earnings nol, bukan angka karangan. Catat manual lewat scripts/campaign_tracker.py [T]."}
    if not ledger_path or not os.path.isfile(ledger_path): return kosong
    led=json.load(open(ledger_path,encoding="utf-8"))
    klip=led.get("klip") if isinstance(led,dict) else None
    if not isinstance(klip,list): raise ValueError("ledger rusak: kunci `klip` (daftar) tidak ada")
    if not klip:
        kosong["ada_ledger"]=True
        kosong["catatan"]="Ledger ada tapi belum ada klip tercatat; earnings nol [T]."
        return kosong
    atur=led.get("pengaturan") or {}; earn_days=atur.get("earn_days",7); hold_days=atur.get("hold_days",3)
    per_status={st:0 for st in STATUS_KLIP}; jadwal=[]
    for k in klip:
        if k.get("status") in per_status: per_status[k["status"]]+=1
        if k.get("status")=="approved" and k.get("approved_at"):
            try:
                cair=(datetime.fromisoformat(str(k["approved_at"]))+timedelta(days=earn_days+hold_days)).date()
                jadwal.append({"klip_id":k.get("id"),"campaign":k.get("campaign"),"earn_usd":k.get("earn_usd") or 0,"jadwal_cair":str(cair)})
            except ValueError: pass
    total=round(sum(k.get("earn_usd") or 0 for k in klip),4)
    cair=round(sum(k.get("earn_usd") or 0 for k in klip if k.get("status")=="paid"),4)
    menunggu=round(sum(k.get("earn_usd") or 0 for k in klip if k.get("status")=="approved"),4)
    return {"ada_ledger":True,"total_klip":len(klip),"total_views":sum(k.get("views") or 0 for k in klip),
      "total_earnings_usd":total,"cair_usd":cair,"menunggu_cair_usd":menunggu,
      "earn_status_lain_usd":round(total-cair-menunggu,4),
      "per_papan":_grup(klip,lambda k:k.get("platform")),
      "per_campaign":_grup(klip,lambda k:k.get("campaign")),
      "per_media":_grup(klip,lambda k:media_dari_url(k.get("url"))),
      "per_status":per_status,
      "menunggu_keputusan":sum(per_status[x] for x in ("pending","tracking","review_required")),
      "jadwal_cair":sorted(jadwal,key=lambda j:j["jadwal_cair"]),
      "catatan":f"Earnings ledger lokal campaign_tracker (manual) [T]; media dari domain URL klip; jadwal cair = approve + earn {earn_days} hari + hold {hold_days} hari [T]."}

def akun_snapshot(akun_path):
    """Ringkasan akun clipper lokal; belum ada file = kosong jujur + cara mencatat."""
    kosong={"ada_file":False,"total_akun":0,"per_media":{m:0 for m in MEDIA_AKUN},
      "followers_per_media":{m:0 for m in MEDIA_AKUN},"akun":[],
      "aturan":ATURAN_AKUN,"rekomendasi":REKOMENDASI_AKUN,
      "catatan":("Belum ada akun tercatat di mesin ini. Buat campaign-hunter/akun.json "
        '(tidak ikut repo) berisi {"akun":[{"nama":"@...","media":"tiktok","niche":"...","bahasa":"spanyol",'
        '"followers":0,"status":"aktif","dibuat":"YYYY-MM-DD","catatan":""}]}; '
        "media: tiktok/youtube/instagram/facebook/x (facebook = Page). Jangan catat kata sandi/token.")}
    if not akun_path or not os.path.isfile(akun_path): return kosong
    data=json.load(open(akun_path,encoding="utf-8"))
    daftar=data.get("akun") if isinstance(data,dict) else data
    if not isinstance(daftar,list): raise ValueError("akun.json rusak: kunci `akun` (daftar) tidak ada")
    akun=[]
    for a in daftar:
        if not isinstance(a,dict): continue
        media=str(a.get("media") or "tidak diketahui").casefold()
        akun.append({"nama":a.get("nama") or "","media":media,"niche":a.get("niche") or "",
          "bahasa":a.get("bahasa") or "","followers":a.get("followers") if isinstance(a.get("followers"),(int,float)) else None,
          "status":a.get("status") or "","dibuat":a.get("dibuat") or "","catatan":a.get("catatan") or ""})
    per_media={m:0 for m in MEDIA_AKUN}; fol={m:0 for m in MEDIA_AKUN}
    for a in akun:
        per_media[a["media"]]=per_media.get(a["media"],0)+1
        if isinstance(a["followers"],(int,float)): fol[a["media"]]=fol.get(a["media"],0)+a["followers"]
    return {"ada_file":True,"total_akun":len(akun),"per_media":per_media,
      "followers_per_media":fol,"akun":akun,"aturan":ATURAN_AKUN,
      "rekomendasi":REKOMENDASI_AKUN,
      "catatan":"Akun dicatat manual di campaign-hunter/akun.json (lokal, tidak ikut repo) [T]; followers apa adanya dari catatan, bukan data platform otomatis."}

def diff_earnings(prev,curr):
    prev=prev or earnings_snapshot(None); curr=curr or earnings_snapshot(None)
    papan=lambda e:{r["nama"]:r["earn_usd"] for r in e.get("per_papan",[])}
    pa,pb=papan(prev),papan(curr)
    st=lambda e,s:(e.get("per_status") or {}).get(s,0)
    return {"total":[prev.get("total_earnings_usd",0),curr.get("total_earnings_usd",0)],
      "total_berubah_usd":round(curr.get("total_earnings_usd",0)-prev.get("total_earnings_usd",0),4),
      "cair":[prev.get("cair_usd",0),curr.get("cair_usd",0)],
      "cair_baru_usd":round(curr.get("cair_usd",0)-prev.get("cair_usd",0),4),
      "menunggu_cair":[prev.get("menunggu_cair_usd",0),curr.get("menunggu_cair_usd",0)],
      "klip":[prev.get("total_klip",0),curr.get("total_klip",0)],
      "views":[prev.get("total_views",0),curr.get("total_views",0)],
      "submission_baru":max(0,curr.get("total_klip",0)-prev.get("total_klip",0)),
      "approved_baru":max(0,(st(curr,"approved")+st(curr,"paid"))-(st(prev,"approved")+st(prev,"paid"))),
      "rejected_baru":max(0,st(curr,"rejected")-st(prev,"rejected")),
      "per_status":{s:[st(prev,s),st(curr,s)] for s in STATUS_KLIP},
      "per_papan":{k:[pa.get(k,0),pb.get(k,0)] for k in sorted(set(pa)|set(pb))}}

def diff_akun(prev,curr):
    prev=prev or akun_snapshot(None); curr=curr or akun_snapshot(None)
    kunci=lambda a:(a.get("media"),a.get("nama"))
    lama={kunci(a):a for a in prev.get("akun",[])}; baru={kunci(a):a for a in curr.get("akun",[])}
    berubah=[]
    for k in lama.keys() & baru.keys():
        a,b=lama[k],baru[k]
        if isinstance(a.get("followers"),(int,float)) and isinstance(b.get("followers"),(int,float)) and a["followers"]!=b["followers"]:
            berubah.append({"nama":b.get("nama"),"media":b.get("media"),"followers":[a["followers"],b["followers"]],
                            "followers_berubah":b["followers"]-a["followers"]})
    return {"total":[prev.get("total_akun",0),curr.get("total_akun",0)],
      "per_media":{m:[(prev.get("per_media") or {}).get(m,0),(curr.get("per_media") or {}).get(m,0)]
                   for m in sorted(set(prev.get("per_media") or {})|set(curr.get("per_media") or {}))},
      "followers_per_media":{m:[(prev.get("followers_per_media") or {}).get(m,0),(curr.get("followers_per_media") or {}).get(m,0)]
                   for m in sorted(set(prev.get("followers_per_media") or {})|set(curr.get("followers_per_media") or {}))},
      "akun_baru":[baru[k] for k in baru if k not in lama],
      "akun_hilang":[lama[k] for k in lama if k not in baru],
      "followers_berubah":berubah}

def markdown_earnings_akun(res,diff=None):
    e=res.get("earnings") or earnings_snapshot(None); ak=res.get("akun") or akun_snapshot(None)
    lines=["","## Earnings","",
      f"Total ${e['total_earnings_usd']} · cair ${e['cair_usd']} · menunggu cair ${e['menunggu_cair_usd']} · "
      f"{e['total_klip']} klip · {e['total_views']} views · menunggu keputusan {e['menunggu_keputusan']}","",
      e["catatan"],""]
    for judul,rows in (("Per papan",e["per_papan"]),("Per campaign",e["per_campaign"]),("Per media",e["per_media"])):
        if rows:
            lines+=[f"### Earnings {judul.lower()}","","| Kelompok | Klip | Views | Earnings $ | Approved | Rejected |","|---|---:|---:|---:|---:|---:|"]
            lines+=[f"| {r['nama']} | {r['klip']} | {r['views']} | {r['earn_usd']} | {r['approved']} | {r['rejected']} |" for r in rows]+[""]
    if e["jadwal_cair"]:
        lines+=["### Jadwal cair","","| Campaign | Earnings $ | Jadwal cair |","|---|---:|---|"]
        lines+=[f"| {j['campaign']} | {j['earn_usd']} | {j['jadwal_cair']} |" for j in e["jadwal_cair"]]+[""]
    lines+=["## Akun","",f"Total akun tercatat: {ak['total_akun']}","",ak["catatan"],""]
    for m in MEDIA_AKUN:
        rows=[a for a in ak["akun"] if a["media"]==m]
        lines+=[f"### {m} ({len(rows)}) — {ATURAN_AKUN[m]}",""]
        if rows:
            lines+=["| Akun | Niche | Bahasa | Followers/subs | Status | Dibuat | Catatan |","|---|---|---|---:|---|---|---|"]
            lines+=[f"| {a['nama']} | {a['niche']} | {a['bahasa']} | {a['followers']} | {a['status']} | {a['dibuat']} | {a['catatan']} |" for a in rows]+[""]
        else: lines+=["- belum ada akun tercatat",""]
    lines+=[f"Rekomendasi struktur akun: {REKOMENDASI_AKUN}",""]
    if diff is not None:
        de,da=diff.get("earnings") or {},diff.get("akun") or {}
        lines+=["### Earnings berubah vs snapshot sebelumnya","",
          f"Total ${de.get('total',[0,0])[0]} → ${de.get('total',[0,0])[1]} ({de.get('total_berubah_usd',0):+}) · "
          f"cair baru ${de.get('cair_baru_usd',0)} · menunggu ${de.get('menunggu_cair',[0,0])[0]} → ${de.get('menunggu_cair',[0,0])[1]} · "
          f"submission baru {de.get('submission_baru',0)} · approved baru {de.get('approved_baru',0)} · rejected baru {de.get('rejected_baru',0)}",""]
        if de.get("per_papan"):
            lines+=["| Papan | Earnings sebelum $ | Earnings sekarang $ |","|---|---:|---:|"]
            lines+=[f"| {k} | {v[0]} | {v[1]} |" for k,v in de["per_papan"].items()]+[""]
        lines+=["### Akun berubah vs snapshot sebelumnya","",
          f"Total akun {da.get('total',[0,0])[0]} → {da.get('total',[0,0])[1]} · baru {len(da.get('akun_baru',[]))} · hilang {len(da.get('akun_hilang',[]))}",""]
        for r in da.get("followers_berubah",[]):
            lines.append(f"- {r['nama']} ({r['media']}): followers {r['followers'][0]} → {r['followers'][1]} ({r['followers_berubah']:+})")
        if da.get("followers_berubah"): lines.append("")
    return lines

# --- Tracking harian: diff snapshot vs snapshot sebelumnya ---
DIFF_FIELDS = ("cpm_usd","min_payout_usd","max_payout_usd","sisa_budget_usd","approved_count","creator_count","total_views","views_to_pay","expected_usd_per_clip","lolos")
def _key(h): return (h.get("papan"), h.get("id"))
def diff_snapshots(prev, curr):
    """Bandingkan dua hasil hunt(). Kunci campaign = (papan, id)."""
    lama = {_key(h): h for h in prev.get("semua", [])}
    baru_map = {_key(h): h for h in curr.get("semua", [])}
    ringkas = lambda h: {k: h.get(k) for k in ("papan","id","nama","url","bahasa_terdeteksi","cpm_usd","min_payout_usd","views_to_pay","expected_usd_per_clip","sisa_budget_usd","approved_count","creator_count","lolos")}
    baru = [ringkas(baru_map[k]) for k in baru_map if k not in lama]
    hilang = [ringkas(lama[k]) for k in lama if k not in baru_map]
    berubah, budget_menipis, celah_terisi = [], [], []
    for k in lama.keys() & baru_map.keys():
        a, b = lama[k], baru_map[k]
        # field yang baru muncul di snapshot baru (None -> nilai) bukan perubahan campaign
        delta = {}
        for f in DIFF_FIELDS:
            va, vb = a.get(f), b.get(f)
            if va is None or vb is None or va == vb: continue
            if isinstance(va,(int,float)) and isinstance(vb,(int,float)) and abs(vb-va) <= max(0.01, abs(va)*0.001): continue
            delta[f] = [va, vb]
        if delta:
            berubah.append({**ringkas(b), "delta": delta})
        sa, sb = a.get("sisa_budget_usd"), b.get("sisa_budget_usd")
        if isinstance(sa,(int,float)) and isinstance(sb,(int,float)) and sa > 0 and sb < sa and (sa-sb)/sa >= 0.2:
            budget_menipis.append({**ringkas(b), "budget_dari": sa, "budget_ke": sb, "turun_persen": round((sa-sb)/sa*100,1)})
        aa, ab = a.get("approved_count"), b.get("approved_count")
        ca, cb = a.get("creator_count"), b.get("creator_count")
        naik_ap = ab-aa if isinstance(aa,(int,float)) and isinstance(ab,(int,float)) else 0
        naik_cr = cb-ca if isinstance(ca,(int,float)) and isinstance(cb,(int,float)) else 0
        if naik_ap >= 10 or naik_cr >= 5:
            celah_terisi.append({**ringkas(b), "approved_naik": naik_ap, "creator_naik": naik_cr})
    # diff celah bahasa
    celah_lama = {g["bahasa"]: g for g in prev.get("celah_bahasa", [])}
    celah_baru = {g["bahasa"]: g for g in curr.get("celah_bahasa", [])}
    celah_diff = []
    for bahasa in sorted(set(celah_lama) | set(celah_baru)):
        a, b = celah_lama.get(bahasa, {}), celah_baru.get(bahasa, {})
        celah_diff.append({"bahasa": bahasa,
            "lolos": [a.get("lolos"), b.get("lolos")],
            "skor_celah": [a.get("skor_celah"), b.get("skor_celah")],
            "approved_per_campaign_lolos": [a.get("approved_per_campaign_lolos"), b.get("approved_per_campaign_lolos")],
            "creator_per_campaign_lolos": [a.get("creator_per_campaign_lolos"), b.get("creator_per_campaign_lolos")],
            "sisa_budget_usd": [a.get("sisa_budget_usd"), b.get("sisa_budget_usd")]})
    media_diff={}
    for dimensi in ("platform","format","kategori","durasi_min"):
        lama_m={g["kelompok"]:g for g in (prev.get("celah_media") or {}).get(dimensi,[])}
        baru_m={g["kelompok"]:g for g in (curr.get("celah_media") or {}).get(dimensi,[])}
        media_diff[dimensi]=[{"kelompok":k,"campaign":[lama_m.get(k,{}).get("campaign"),baru_m.get(k,{}).get("campaign")],
            "lolos":[lama_m.get(k,{}).get("lolos"),baru_m.get(k,{}).get("lolos")],
            "skor_celah":[lama_m.get(k,{}).get("skor_celah"),baru_m.get(k,{}).get("skor_celah")],
            "approved_per_campaign_lolos":[lama_m.get(k,{}).get("approved_per_campaign_lolos"),baru_m.get(k,{}).get("approved_per_campaign_lolos")],
            "creator_per_campaign_lolos":[lama_m.get(k,{}).get("creator_per_campaign_lolos"),baru_m.get(k,{}).get("creator_per_campaign_lolos")],
            "sisa_budget_usd":[lama_m.get(k,{}).get("sisa_budget_usd"),baru_m.get(k,{}).get("sisa_budget_usd")]} for k in sorted(set(lama_m)|set(baru_m))]
    urut = lambda xs: sorted(xs, key=lambda x: -(x.get("expected_usd_per_clip") or 0))
    return {"baru": urut(baru), "hilang": urut(hilang), "berubah": berubah,
            "budget_menipis": sorted(budget_menipis, key=lambda x: -x["turun_persen"]),
            "celah_mulai_terisi": sorted(celah_terisi, key=lambda x: -(x["approved_naik"]+x["creator_naik"])),
            "celah_bahasa": celah_diff, "celah_media": media_diff,
            "earnings": diff_earnings(prev.get("earnings"), curr.get("earnings")),
            "akun": diff_akun(prev.get("akun"), curr.get("akun")),
            "ringkasan_angka": {"total": [prev.get("total_unik"), curr.get("total_unik")],
                                "lolos": [prev.get("lolos"), curr.get("lolos")],
                                "baru": len(baru), "hilang": len(hilang), "berubah": len(berubah),
                                "budget_menipis": len(budget_menipis), "celah_mulai_terisi": len(celah_terisi)}}

def markdown_tracking(res, meta, diff, tanggal_sebelumnya):
    lines = [markdown(res, meta).rstrip(), "", f"## Tracking: diff vs {tanggal_sebelumnya}", ""]
    if diff is None:
        lines.append("Snapshot pertama (baseline) — belum ada pembanding.")
        lines += markdown_earnings_akun(res)
        return "\n".join(lines) + "\n"
    a = diff["ringkasan_angka"]
    lines += [f"Total {a['total'][0]} → {a['total'][1]} · lolos {a['lolos'][0]} → {a['lolos'][1]} · "
              f"baru {a['baru']} · hilang {a['hilang']} · berubah {a['berubah']} · "
              f"budget menipis ≥20% {a['budget_menipis']} · celah mulai terisi {a['celah_mulai_terisi']}", ""]
    def tabel(judul, rows, kolom):
        out = [f"### {judul} ({len(rows)})", ""]
        if not rows: return out + ["- tidak ada", ""]
        out += ["| Campaign | Papan | Bahasa | " + " | ".join(kolom) + " |",
                "|---|---|---|" + "---:|"*len(kolom)]
        for r in rows[:20]:
            out.append(f"| [{str(r.get('nama',''))[:50]}]({r.get('url','')}) | {r.get('papan')} | {r.get('bahasa_terdeteksi','')} | " +
                       " | ".join(str(r.get(k)) for k in kolom) + " |")
        return out + [""]
    lines += tabel("Campaign baru", diff["baru"], ["cpm_usd","views_to_pay","expected_usd_per_clip","sisa_budget_usd","approved_count"])
    lines += tabel("Campaign hilang", diff["hilang"], ["cpm_usd","views_to_pay","expected_usd_per_clip","sisa_budget_usd","approved_count"])
    lines += tabel("Budget menipis ≥20%", diff["budget_menipis"], ["budget_dari","budget_ke","turun_persen"])
    lines += tabel("Celah mulai terisi (approved +≥10 / creator +≥5)", diff["celah_mulai_terisi"], ["approved_naik","creator_naik","approved_count","creator_count"])
    lines += ["### Berubah payment/budget/status", ""]
    if not diff["berubah"]: lines += ["- tidak ada", ""]
    for r in diff["berubah"][:30]:
        delta = "; ".join(f"{f}: {v[0]} → {v[1]}" for f, v in r["delta"].items())
        lines.append(f"- [{str(r.get('nama',''))[:50]}]({r.get('url','')}) ({r.get('papan')}, {r.get('bahasa_terdeteksi','')}): {delta}")
    lines += ["", "### Celah bahasa (sebelum → sekarang)", "",
              "| Bahasa | Lolos | Skor celah | Approved/campaign | Creator/campaign | Sisa budget $ |",
              "|---|---|---|---|---|---|"]
    for g in diff["celah_bahasa"]:
        f = lambda v: " → ".join(str(round(x,2)) if isinstance(x,float) else str(x) for x in v)
        lines.append(f"| {g['bahasa']} | {f(g['lolos'])} | {f(g['skor_celah'])} | {f(g['approved_per_campaign_lolos'])} | {f(g['creator_per_campaign_lolos'])} | {f(g['sisa_budget_usd'])} |")
    for dimensi,judul in (("platform","Platform"),("format","Format"),("kategori","Kategori"),("durasi_min","Durasi minimum")):
        lines += ["", f"### Celah media {judul} (sebelum → sekarang)", "",
                  "| Kelompok | Campaign | Lolos | Skor celah | Approved/campaign | Creator/campaign | Sisa budget $ |",
                  "|---|---|---|---|---|---|---|"]
        for g in (diff.get("celah_media") or {}).get(dimensi,[]):
            f = lambda v: " → ".join(str(round(x,2)) if isinstance(x,float) else str(x) for x in v)
            lines.append(f"| {g['kelompok']} | {f(g['campaign'])} | {f(g['lolos'])} | {f(g['skor_celah'])} | {f(g['approved_per_campaign_lolos'])} | {f(g['creator_per_campaign_lolos'])} | {f(g['sisa_budget_usd'])} |")
    lines += markdown_earnings_akun(res, diff)
    return "\n".join(lines) + "\n"

def snapshot_sebelumnya(base_dir, tanggal):
    """Folder snapshot bertanggal < tanggal (atau <= bila --force-sameday dipakai pemanggil)."""
    if not os.path.isdir(base_dir): return None, None
    kandidat = sorted(d for d in os.listdir(base_dir)
                      if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) and d < tanggal
                      and os.path.isfile(os.path.join(base_dir, d, "hasil-normalisasi.json")))
    if not kandidat: return None, None
    t = kandidat[-1]
    d = json.load(open(os.path.join(base_dir, t, "hasil-normalisasi.json"), encoding="utf-8"))
    for kunci in ("earnings","akun"):  # snapshot lama: ambil file terpisah bila ada
        f = os.path.join(base_dir, t, kunci + ".json")
        if kunci not in d and os.path.isfile(f):
            d[kunci] = json.load(open(f, encoding="utf-8"))
    return t, d

def main(argv=None):
    ap=argparse.ArgumentParser(description="Campaign Hunter: discovery publik + shortlist + tracking harian [T].")
    ap.add_argument("--platform",default="tiktok"); ap.add_argument("--views-realistis",type=float,default=1000)
    ap.add_argument("--min-budget-usd",type=float,default=300)
    ap.add_argument("--out-dir",help="folder keluaran sekali jalan (tanpa tracking)")
    ap.add_argument("--tracking",action="store_true",help="simpan ke <base-dir>/<tanggal>/ + diff vs snapshot sebelumnya")
    ap.add_argument("--base-dir",default="campaign-hunter"); ap.add_argument("--tanggal",help="YYYY-MM-DD, default hari ini UTC")
    ap.add_argument("--ledger",help="ledger earnings lokal (default <base-dir>/ledger.json)")
    ap.add_argument("--akun",help="file akun lokal (default <base-dir>/akun.json)")
    a=ap.parse_args(argv)
    if not a.tracking and not a.out_dir: ap.error("--out-dir wajib, atau pakai --tracking")
    tanggal=a.tanggal or datetime.now(timezone.utc).date().isoformat()
    out_dir=os.path.join(a.base_dir,tanggal) if a.tracking else a.out_dir
    # pembanding dibaca SEBELUM snapshot hari ini ditulis (termasuk baseline hari sama)
    t_prev, prev = (snapshot_sebelumnya(a.base_dir,tanggal) if a.tracking else (None,None))
    if a.tracking and prev is None:
        base=os.path.join(a.base_dir,tanggal,"hasil-normalisasi.json")
        if os.path.isfile(base): t_prev, prev = tanggal+" (baseline)", json.load(open(base,encoding="utf-8"))
    os.makedirs(out_dir,exist_ok=True); a.out_dir=out_dir
    meta={"tanggal":tanggal,"diambil_pada":datetime.now(timezone.utc).isoformat()}
    try:
        cr,meta["content_rewards"],cr_pages=fetch_cr(); cl,meta["clipster"],cl_pages=fetch_clipster()
    except (urllib.error.URLError,ValueError) as e:
        print(f"GAGAL fetch: {e}",file=sys.stderr); return 1
    res=hunt(cr,cl,a.platform,a.views_realistis,a.min_budget_usd); res["meta"]=meta
    # snapshot campaign + earnings + akun hari itu (data lokal, tidak ikut repo)
    try:
        res["earnings"]=earnings_snapshot(a.ledger or os.path.join(a.base_dir,"ledger.json"))
        res["akun"]=akun_snapshot(a.akun or os.path.join(a.base_dir,"akun.json"))
    except (ValueError,OSError) as e:
        print(f"GAGAL membaca ledger/akun lokal: {e}",file=sys.stderr); return 1
    diff=diff_snapshots(prev,res) if prev is not None else None
    if diff is not None: res["tracking"]={"dibandingkan_dengan":t_prev,"diff":diff}
    json.dump({"content_rewards_pages":cr_pages,"clipster_pages":cl_pages},open(os.path.join(a.out_dir,"snapshot-mentah.json"),"w",encoding="utf-8"),ensure_ascii=False)
    json.dump(res,open(os.path.join(a.out_dir,"hasil-normalisasi.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    json.dump(res["earnings"],open(os.path.join(a.out_dir,"earnings.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    json.dump(res["akun"],open(os.path.join(a.out_dir,"akun.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    open(os.path.join(a.out_dir,"ringkasan.md"),"w",encoding="utf-8").write(markdown_tracking(res,meta,diff,t_prev) if a.tracking else markdown(res,meta))
    print(json.dumps({"meta":meta,"total_unik":res["total_unik"],"lolos":res["lolos"],"gugur_per_sebab":res["gugur_per_sebab"],"earnings_total_usd":res["earnings"]["total_earnings_usd"],"akun_total":res["akun"]["total_akun"],"tracking_diff":diff["ringkasan_angka"] if diff else None,"earnings_diff":diff["earnings"] if diff else None,"akun_diff":diff["akun"] if diff else None,"dibandingkan_dengan":t_prev},ensure_ascii=False,indent=1))
    for i,r in enumerate(res["shortlist"][:10],1):
        print(i,r["nama"][:50],r["papan"],"CPM",r["cpm_usd"],"min",r["min_payout_usd"],"v2p",r["views_to_pay"],"exp",r["expected_usd_per_clip"],"sisa",r["sisa_budget_usd"],"approved",r["approved_count"],r["label"])
    return 0

if __name__=="__main__": sys.exit(main())
