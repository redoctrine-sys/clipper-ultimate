#!/usr/bin/env python3
"""campaign_hunter.py — Campaign Hunter: discovery publik + validitas + shortlist + tracking harian ([T]).

Hanya membaca endpoint publik tanpa login/kredensial (lapisan/campaign/campaign-rewards.md §2):
Content Rewards (pagination nextCursor sampai null, dedupe per id), Clipster
(page=N sampai habis), dan CliperClip (HTML publik /campaign + detail, tanpa login). Tidak join/posting/submit. Saring §3, ranking §4:
urutan = EV bersih (v0.14.0; satu rumus di papan.ev_bersih: floor, approval, cap, fee, relay, geo, budget; tiap faktor ditampilkan).
expected_usd_per_clip = (totalViews/approved/1000)*CPM tetap ada sebagai angka BRUTO per klip approved; views-to-pay = min_payout/CPM*1000.
Status [T]: belum divalidasi produksi; keputusan mengambil campaign = Skipper.
"""
import argparse, datetime, json, os, re, sys, time, urllib.request, urllib.error
from urllib.parse import urlparse
from collections import Counter
from datetime import datetime, timedelta, timezone
import papan as papan_data

UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
CR_URL = "https://contentrewards.com/api/campaign/campaigns/discover?collapseGroups=false&limit=50&view=summary"
CLIPSTER_URL = "https://api.clipster.com/campaigns/public?page={page}&limit=50"
CLIPERCLIP_URL = "https://cliperclip.com/campaign"
CLIPPO_URL = "https://api.clippo.id/v1/campaigns?page={page}&limit=20"
AYOKLIP_URL = "https://ayoklip.com/misi"
CLIPPINGNET_URL = "https://clipping.net/c/discover"
SSEMBLE_URL = "https://www.ssemble.com/clip-rewards"
TRYBUZZER_URL = "https://www.trybuzzer.com/bounty"
VIRAL_URL = "https://viral.app/creators/ugc-jobs"
# Papan pantau: inventaris di balik akun/app menurut riset; hunter tetap mencoba
# fetch publiknya tiap run dan mencatat buktinya, tanpa akun dan tanpa endpoint karangan.
PAPAN_PANTAU = {
 "wefluence": "https://wefluence.id/kreator",
 "vues": "https://vues.app/",
 "game-of-creators": "https://www.gameofcreators.com/creators",
 "clipeamos": "https://www.clipeamos.com",
 "clippers-flow": "https://clippersflow.com/",
 "partipost": "https://partipost.com/",
 "cliphub": "https://cliphub.nl/clipping",
}
KURS_IDR_DEFAULT = 16000  # [T] kurs kasar untuk ranking lintas papan; mata uang asli tetap dicatat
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
        ada=lambda k,s: re.search(r"(?<!\w)"+re.escape(k)+r"(?!\w)",s) is not None if k.isascii() else k in s   # "usa" bukan bagian "thousand"
        v=sum(3 for k in katas if ada(k,t))+sum(6 for k in katas if ada(k,n))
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

def fetch_text(url, timeout=30, percobaan=3):
    galat = None
    for i in range(percobaan):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, r.read().decode("utf-8", "ignore")
        except Exception as e:  # server bisa memutus koneksi beruntun; coba lagi berjeda
            galat = e; time.sleep(1.5 * (i + 1))
    raise galat

def _teks_html(h):
    import html as _h
    t = re.sub(r"<script.*?</script>", " ", h, flags=re.S)
    t = re.sub(r"<style.*?</style>", " ", t, flags=re.S)
    t = _h.unescape(re.sub(r"<[^>]+>", "\n", t))
    return [l.strip() for l in t.splitlines() if l.strip()]

def _rp(x):
    """'Rp5.000'/'Rp500 rb'/'Rp5 jt'/'Rp26 juta+' -> rupiah angka, None bila gagal."""
    if x is None: return None
    t = str(x).casefold().replace("rp", "").strip()
    mult = 1
    for kata, m in (("juta", 1_000_000), ("jt", 1_000_000), ("ribu", 1_000), ("rb", 1_000)):
        if kata in t: mult = m; t = t.replace(kata, ""); break
    t = t.replace("+", "").strip().replace(".", "").replace(",", ".")
    try: return float(t) * mult
    except ValueError: return None

IKON_PLATFORM = (("M16.6 5.8", "tiktok"), ('<rect x="3" y="3" width="18"', "instagram"),
                 ("M21.6 7.2", "youtube"), ("M17.8 3h3.1", "x"))
def parse_cliperclip_detail(html_text, cid):
    """Detail publik /campaign/<id>: tarif, budget, platform (ikon), approved/views."""
    lines = _teks_html(html_text)
    est = re.search(r'data-est data-cpm="(\d+)" data-min="(\d+)" data-maks="(\d+)" data-bs="(\d+)"', html_text)
    cpm = float(est.group(1)) if est else None
    min_views = float(est.group(2)) if est else None
    maks_views = float(est.group(3)) if est else None
    sisa_rp = float(est.group(4)) if est else None
    def sesudah(label):
        return lines[lines.index(label) + 1] if label in lines and lines.index(label) + 1 < len(lines) else None
    brand = sesudah("/") or (lines[lines.index("Dibuka sejak") - 2] if "Dibuka sejak" in lines else "")
    nama = ""
    m = re.search(r"<title>(.*?): Rp[\d.]+/1\.000 Views", html_text)
    if m: nama = m.group(1)
    jenis = sesudah("Jenis") or ""
    akses = sesudah("Akses") or ""
    kategori = ""
    for i, l in enumerate(lines):
        if l == "Per 1.000 views" and i + 1 < len(lines): kategori = lines[i + 1]
    approved = views = None
    klip = sesudah("Klip disetujui")
    if klip:
        mm = re.match(r"([\d.]+)\s*·\s*([\d.]+) views", klip)
        if mm: approved, views = float(mm.group(1).replace(".", "")), float(mm.group(2).replace(".", ""))
    plat_bagian = html_text.split("<dt>Platform</dt>", 1)[-1].split("</dd>", 1)[0]
    platforms = [nama_p for tanda, nama_p in IKON_PLATFORM if tanda in plat_bagian]
    total_rp = None
    mb = re.search(r"dari (Rp[^<]+)</span>", html_text)
    if mb: total_rp = _rp(mb.group(1))
    return {"id": str(cid), "nama": nama, "brand": brand, "jenis": jenis, "akses": akses,
            "kategori": kategori, "cpm_rp": cpm, "min_views": min_views, "maks_views": maks_views,
            "sisa_budget_rp": sisa_rp, "total_budget_rp": total_rp, "platforms": platforms,
            "approved_count": approved, "total_views": views, "creator_count": None}

def fetch_cliperclip(fetch=fetch_text):
    """Daftar publik /campaign -> id unik -> detail tiap campaign. Tanpa login."""
    status, daftar = fetch(CLIPERCLIP_URL)
    ids = sorted({int(x) for x in re.findall(r'href="/campaign/(\d+)"', daftar)})
    items, statuses, mentah = [], [status], {"daftar": daftar, "detail": {}}
    for cid in ids:
        time.sleep(0.4)
        st, detail = fetch(f"https://cliperclip.com/campaign/{cid}")
        statuses.append(st); mentah["detail"][str(cid)] = detail
        items.append(parse_cliperclip_detail(detail, cid))
    return items, {"http_status": statuses, "halaman": 1 + len(ids), "mentah": len(items)}, mentah

def norm_cliperclip(it, platform, kurs_idr=KURS_IDR_DEFAULT):
    cpm_rp, min_views = it.get("cpm_rp"), it.get("min_views")
    sisa_rp = it.get("sisa_budget_rp")
    return {"papan":"cliperclip","id":it.get("id"),"nama":it.get("nama") or "","url":f"https://cliperclip.com/campaign/{it.get('id')}",
      "status":"active","aktif":True,"private":False,
      "platforms":it.get("platforms") or [],"platform_diterima":platform in (it.get("platforms") or []),
      "tipe_payout":"cpm",
      "mata_uang_asli":"IDR","kurs_idr_per_usd":kurs_idr,
      "cpm_asli_rp":cpm_rp,"min_payout_asli_rp":(cpm_rp*min_views/1000 if cpm_rp and min_views else None),
      "sisa_budget_asli_rp":sisa_rp,
      "cpm_usd":(cpm_rp/kurs_idr if cpm_rp else None),
      "min_payout_usd":(cpm_rp*min_views/1000/kurs_idr if cpm_rp and min_views else None),
      "max_payout_usd":(cpm_rp*it["maks_views"]/1000/kurs_idr if cpm_rp and it.get("maks_views") else None),
      "sisa_budget_usd":(sisa_rp/kurs_idr if sisa_rp is not None else None),
      "budget_progress_bps":(round((1-sisa_rp/it["total_budget_rp"])*10000) if sisa_rp is not None and it.get("total_budget_rp") else None),
      "total_views":it.get("total_views"),"approved_count":it.get("approved_count"),"creator_count":None,
      "butuh_aplikasi":str(it.get("akses","")).casefold() not in ("terbuka",""),
      "draft_first":False,"musik_sound_resmi":False,
      "kategori":[it.get("kategori"),it.get("jenis")],"min_followers":0,"geo":None,
      "payout_per_platform":{pl:{"cpm_usd":(cpm_rp/kurs_idr if cpm_rp else None),
        "min_payout_usd":(cpm_rp*min_views/1000/kurs_idr if cpm_rp and min_views else None)} for pl in (it.get("platforms") or [])},
      "durasi_min_detik":None,"tipe_mentah":it.get("jenis"),"niche":[],
      "teks":" ".join([str(it.get("nama") or ""),str(it.get("brand") or ""),str(it.get("kategori") or ""),
                       str(it.get("jenis") or ""),"indonesia bahasa indonesia"])}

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

# --- Klasifikasi niche [T]: akun disusun per klaster audiens, jadi ranking dikelompokkan
# per niche. Urutan bukti: niche papan (bila spesifik) -> kategori papan ->
# heuristik kata kunci nama+deskripsi+kategori. Sumbernya dicatat per campaign
# (niche_sumber) supaya tebakan tidak terbaca sebagai data papan.
NICHE_DARI_NICHE_PAPAN = {
 "MOVIES_AND_TV":"film/entertainment","MUSIC":"musik","GAMING":"gaming",
 "SPORTS":"olahraga","SOCCER":"olahraga","COMBAT_SPORTS":"olahraga",
 "FITNESS":"kesehatan/fitness","STREAMER":"streamer/live",
 "ANIME_AND_MANGA":"anime/kartun","CARTOON_EDITS":"anime/kartun",
 "MEMES":"komedi/meme","MOTIVATION":"motivasi","CARS_RACING":"otomotif",
 "CELEBS_FANCAMS":"film/entertainment","AI_EDITS":"teknologi/AI"}
NICHE_DARI_KATEGORI = {
 "music":"musik","sound campaign":"musik","entertainment":"film/entertainment",
 "gaming":"gaming","roblox":"gaming","mobile gaming":"gaming","sports":"olahraga",
 "technology":"teknologi/AI","ai tools":"teknologi/AI","finance":"keuangan/trading",
 "trading":"keuangan/trading","crypto":"keuangan/trading","beauty":"kecantikan/fashion",
 "fashion":"kecantikan/fashion","health & wellness":"kesehatan/fitness",
 "business":"bisnis","education":"edukasi","podcasts":"podcast/dialog",
 "podcast":"podcast/dialog","streamer":"streamer/live","products":"aplikasi/produk",
 "consumer brand":"aplikasi/produk","mobile app":"aplikasi/produk",
 "ios app":"aplikasi/produk","lifestyle":"lifestyle","personal brand":"personal brand",
 "ugc job":"UGC job","relationships & dating":"lifestyle","politics":"berita/politik",
 "comedy":"komedi/meme","anime":"anime/kartun","food":"makanan","pets":"hewan",
 "automotive":"otomotif","cars":"otomotif"}
NICHE_KATA = (
 ("film/entertainment", ("movie","film","trailer","cinema","series","episode","actor","actress","tv show","dokumenter","documentary")),
 ("anime/kartun", ("anime","manga","cartoon","kartun","animation","animasi")),
 ("musik", ("song","music","musik","lagu","album","singer","penyanyi","official sound","sound campaign")),
 ("gaming", ("gameplay","gaming","roblox","minecraft","fortnite","gta","esports","game ")),
 ("streamer/live", ("streamer","live stream","livestream","twitch","kick stream","live trading")),
 ("podcast/dialog", ("podcast","interview","talk show","wawancara")),
 ("olahraga", ("football","soccer","basketball","boxing","ufc","sepak bola","olahraga","sport")),
 ("keuangan/trading", ("trading","crypto","forex","stock","invest","saham","keuangan","finance","xauusd")),
 ("kecantikan/fashion", ("skincare","makeup","beauty","fashion","outfit","hair","rambut","kecantikan","cornrow")),
 ("kesehatan/fitness", ("fitness","gym","health","weight loss","kesehatan","workout")),
 ("teknologi/AI", ("ai tools","artificial intelligence","software","gadget","smartphone","teknologi"," ai ","app ")),
 ("bisnis", ("business","marketing","entrepreneur","bisnis","brand campaign")),
 ("edukasi", ("education","course","learn","edukasi","belajar","tutorial")),
 ("komedi/meme", ("comedy","funny","meme","komedi","lucu")),
 ("motivasi", ("motivation","motivasi","mindset","inspirasi")),
 ("otomotif", ("racing","otomotif","mobil","motorcycle")),
 ("makanan", ("food","recipe","restaurant","makanan","kuliner","masak")),
 ("hewan", (" pet "," pets"," dog "," dogs"," cat "," cats","hewan","kucing","anjing")),
 ("berita/politik", ("news","politics","berita","politik","election")),
 ("aplikasi/produk", ("application","aplikasi","product","produk")),
)
def klasifikasi_niche(c):
    """(niche_utama, sumber). Kategori generik/kosong (Other, Kategori-N,
    tidak diketahui, Clipping) jatuh ke heuristik teks [T]."""
    mentah=[str(n).upper() for n in (c.get("niche") or [])]
    spesifik=[NICHE_DARI_NICHE_PAPAN[n] for n in mentah if n in NICHE_DARI_NICHE_PAPAN]
    if spesifik and len(set(spesifik))<=2:
        return spesifik[0], "niche papan"
    for k in c.get("kategori") or []:
        if not k: continue
        kunci=str(k).replace("CAMPAIGN_CATEGORY_","").replace("CAMPAIGN_TYPE_","").strip().casefold()
        if kunci in NICHE_DARI_KATEGORI:
            # Entertainment generik: nama film/trailer menang agar niche akun jelas
            if kunci=="entertainment":
                txt=" "+c["teks"].casefold()+" "
                for niche,katas in NICHE_KATA[:4]:
                    if any(w in txt for w in katas): return niche, "heuristik teks [T]"
            return NICHE_DARI_KATEGORI[kunci], "kategori papan"
    txt=" "+c["teks"].casefold()+" "
    for niche,katas in NICHE_KATA:
        if any(w in txt for w in katas): return niche, "heuristik teks [T]"
    if spesifik: return spesifik[0], "niche papan (banyak, diambil pertama) [T]"
    return "umum/tidak diketahui", "tidak diketahui [T]"

def ranking_per_niche(hasil, top_per_niche=10):
    """Ranking campaign dikelompokkan per niche [T]: urutan niche menurut
    potensi (expected median didiskon kepadatan approved/campaign, gaya skor
    celah), campaign di dalam niche urut payment score."""
    grup={}
    for h in hasil:
        _tambah(grup,h.get("niche_utama") or "umum/tidak diketahui",h,h["lolos"],
                h.get("cpm_usd"),h.get("views_to_pay"),h.get("expected_usd_per_clip"))
    stats={g["kelompok"]:g for g in _grup_stats(grup)}
    urut=sorted(stats.values(),key=lambda g:(g["skor_celah"] is None,-(g["skor_celah"] or 0),-g["lolos"]))
    out=[]
    for i,g in enumerate(urut,1):
        top=sorted([h for h in hasil if h["lolos"] and (h.get("niche_utama") or "umum/tidak diketahui")==g["kelompok"]],
                   key=lambda r:(r["payment_score"] is None,-(r["payment_score"] or 0)))
        out.append({"peringkat":i,"niche":g["kelompok"],"campaign":g["campaign"],"lolos":g["lolos"],
          "approved_per_campaign_lolos":g["approved_per_campaign_lolos"],
          "creator_per_campaign_lolos":g["creator_per_campaign_lolos"],
          "cpm_median_lolos":g["cpm_median_lolos"],"expected_median_lolos":g["expected_median_lolos"],
          "views_to_pay_median_lolos":g["views_to_pay_median_lolos"],
          "sisa_budget_usd":round(g["sisa_budget_usd"],2),"skor_potensi":g["skor_celah"],
          "top":[{"papan":h["papan"],"id":h["id"],"nama":h["nama"],"url":h["url"],
                  "cpm_usd":h["cpm_usd"],"views_to_pay":h["views_to_pay"],
                  "expected_usd_per_clip":h["expected_usd_per_clip"],
                  "sisa_budget_usd":h["sisa_budget_usd"],"approved_count":h["approved_count"],
                  "creator_count":h["creator_count"],"payment_score":h["payment_score"],
                  "bahasa_terdeteksi":h["bahasa_terdeteksi"],"label":h["label"]}
                 for h in top[:top_per_niche]]})
    return out

def _pasang_ev(out):
    """Hitung ulang EV dari `ev_masukan` (dipakai evaluate, lalu lagi sesudah burn rate diketahui).
    payment_score = EV bersih x bobot platform terbaik campaign (YouTube 1,5x, TikTok 1,0x,
    Meta 0/diskip; papan.BOBOT_PLATFORM [T] n=2). ev_bersih_usd tetap EV tanpa bobot."""
    ev=papan_data.ev_bersih(**out["ev_masukan"])
    bobot, terbaik = papan_data.bobot_platform(out.get("platforms"))
    skor = round(ev["ev_usd"] * bobot, 4) if ev["ev_usd"] is not None else None
    out.update({"payment_score":skor,"ev_bersih_usd":ev["ev_usd"],"ev_faktor":ev["faktor"],"ev_asumsi":ev["asumsi"],
                "bobot_platform":bobot,"platform_bobot_terbaik":terbaik})
    return out

def _urut_ev(r): return (r["payment_score"] is None, -(r["payment_score"] or 0), r["views_to_pay"] or 0, -(r["sisa_budget_usd"] or 0))

def terapkan_burn(res, prev, hari):
    """Burn rate per campaign dari snapshot sebelumnya -> sisa hari budget -> EV + urutan dihitung ulang. hari = selisih snapshot (hari)."""
    if not prev or not hari or hari < 0.25: return res   # selisih <6 jam: burn rate cuma derau
    lama={_key(h):h for h in prev.get("semua",[])}
    for h in res["semua"]:
        a,b=(lama.get(_key(h)) or {}).get("sisa_budget_usd"),h.get("sisa_budget_usd")
        if not isinstance(a,(int,float)) or not isinstance(b,(int,float)) or b>a: continue   # tidak diketahui / budget ditambah
        burn=(a-b)/hari; h["burn_usd_per_hari"]=round(burn,2)
        h["sisa_hari_budget"]=round(b/burn,1) if burn>0 else None
        if h["sisa_hari_budget"] is not None and h.get("ev_masukan"): h["ev_masukan"]["hari_sisa"]=h["sisa_hari_budget"]; _pasang_ev(h)
    res["shortlist"]=sorted([h for h in res["semua"] if h["lolos"]],key=_urut_ev)
    res["ranking_niche"]=ranking_per_niche(res["semua"]); res["parameter"]["burn_dari_hari"]=round(hari,2)
    return res

def selisih_hari(prev, meta):
    """Selisih waktu dua snapshot dalam hari (diambil_pada; jatuh-balik ke tanggal). None bila tidak terbaca."""
    m=(prev or {}).get("meta") or {}
    for k in ("diambil_pada","tanggal"):
        try: return (datetime.fromisoformat(str(meta[k]))-datetime.fromisoformat(str(m[k]))).total_seconds()/86400
        except (KeyError,ValueError,TypeError): pass
    return None

DEFAULT_VIEWS_GATE=2000  # Skipper 28 Des 2026: ambang saring views-to-pay, longgar terbatas dari 1000
DEFAULT_VIEWS_MEDIAN_EV=papan_data.MEDIAN_VIEWS_EV  # 1000: asumsi median EV, TIDAK ikut dilonggarkan
DEFAULT_VIEWS_REALISTIS=DEFAULT_VIEWS_GATE  # alias lama = gate, bukan median EV
DEFAULT_MIN_BUDGET_USD=150  # Skipper 28 Des 2026: longgar terbatas dari $300

def evaluate(c, platform, views_realistis=DEFAULT_VIEWS_GATE, min_budget_usd=DEFAULT_MIN_BUDGET_USD, approval=None, geo_akun=None, views_gate=None, views_median_ev=DEFAULT_VIEWS_MEDIAN_EV):
    gate = views_gate if views_gate is not None else views_realistis  # views_realistis lama = gate saring
    alasan, label = [], []
    if not c["aktif"]: alasan.append("tidak aktif")
    if c["private"]: alasan.append("private")
    if not c["platform_diterima"]: alasan.append(f"platform {platform} tidak diterima/tidak ada payout")
    if c.get("platforms") and papan_data.bobot_platform(c["platforms"])[0] == 0:
        alasan.append("hanya platform Meta (Instagram/Facebook/Threads diskip pemilik, bobot 0)")
    txt = c["teks"].casefold()
    kena = papan_data.kena_terlarang(txt, BANNED)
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
    if vtp is not None and vtp > gate: alasan.append(f"views-to-pay > ambang saring {gate:.0f}")
    exp = None; tv, ap = c["total_views"], c["approved_count"]
    if isinstance(tv,(int,float)) and isinstance(ap,(int,float)) and ap>0 and isinstance(cpm,(int,float)):
        exp = tv/ap/1000*cpm
        if ap < SAMPEL_KECIL: label.append("sampel kecil tidak andal")
    else: label.append("expected tidak diketahui")
    if c["butuh_aplikasi"]: label.append("butuh keputusan Skipper (aplikasi)")
    if any(w in txt for w in UGC_WORDS): label.append("butuh keputusan Skipper (UGC wajah/suara)")
    if c["musik_sound_resmi"]: label.append("musik wajib sound resmi")
    if c["draft_first"]: label.append("draft-first")
    # v0.34.16: label ini antrean kerja, bukan izin masuk rekomendasi —
    # rekomendasi_hunter mengeluarkan budget belum terbukti >=$150.
    if c["sisa_budget_usd"] is None: label.append("budget tidak diketahui — wajib cek halaman campaign asli sebelum rekomendasi")
    # Langkah 8 geo: penalti EV hanya dari geo_rules resmi papan; syarat hasil tebakan
    # teks brief hanya label [T] belum dikonfirmasi, tidak mengurangi EV.
    geo=papan_data.geo_dari_aturan(c["geo"])
    geo_teks=None if geo else papan_data.geo_dari_teks(c["teks"])
    if c["geo"]: label.append("geo audience: "+geo_summary(c["geo"])+" (penalti EV, bukan saring negara asal)")
    elif geo_teks: label.append(f"geo audience: {geo_teks['min_persen']:g}% views {'/'.join(geo_teks['negara'])} (dari teks [T], belum dikonfirmasi: tidak mengurangi EV)")
    bps=c["budget_progress_bps"]
    if isinstance(bps,(int,float)) and papan_data.BUDGET_AMAN*100 < bps < BPS_TUTUP: label.append(f"budget {bps/100:.0f}% terpakai")
    if isinstance(c["min_followers"],(int,float)) and c["min_followers"]>0: label.append(f"min followers {int(c['min_followers'])}")
    out = {k:c[k] for k in ("papan","id","nama","url","status","platforms","kategori","cpm_usd","min_payout_usd","max_payout_usd","sisa_budget_usd","approved_count","total_views","creator_count")}
    if c.get("mata_uang_asli")=="IDR" and c.get("cpm_asli_rp") is not None: label.append(f"mata uang asli IDR (CPM Rp{c.get('cpm_asli_rp'):,.0f}; kurs [T] Rp{c.get('kurs_idr_per_usd'):,.0f}/USD)".replace(",","."))
    elif c.get("mata_uang_asli") and c.get("cpm_asli") is not None: label.append(f"mata uang asli {c['mata_uang_asli']} (CPM {c.get('cpm_asli')})")
    label.extend(c.get("label_tambahan") or [])
    out.update({"mata_uang_asli":c.get("mata_uang_asli"),"cpm_asli_rp":c.get("cpm_asli_rp"),
                "min_payout_asli_rp":c.get("min_payout_asli_rp"),"sisa_budget_asli_rp":c.get("sisa_budget_asli_rp"),
                "kurs_idr_per_usd":c.get("kurs_idr_per_usd"),"cpm_asli":c.get("cpm_asli"),
                "bayaran_asli":c.get("bayaran_asli"),"sumber_partner":c.get("sumber_partner"),
                "payout_per_platform":c.get("payout_per_platform") or {},"format_media":klasifikasi_format(c),
                "kategori_utama":kategori_utama(c),"durasi_min_detik":c.get("durasi_min_detik"),"niche":c.get("niche") or [],
                "niche_utama":klasifikasi_niche(c)[0],"niche_sumber":klasifikasi_niche(c)[1]})
    # v0.14.0: payment_score = EV bersih (papan.ev_bersih). Rumus lama tidak menghitung approval, cap, fee, geo.
    out["ev_masukan"]={"papan":c["papan"],"cpm":cpm if c["tipe_payout"] in (None,"cpm") else None,"views_to_pay":vtp,"views_median_ev":views_median_ev,"cap":c["max_payout_usd"],
                       "rata_views":tv/ap if exp is not None else None,"approved":ap,"approval":approval,"geo":geo,"geo_akun":geo_akun,
                       "terpakai_persen":bps/100 if isinstance(bps,(int,float)) else None,"hari_sisa":None}
    _pasang_ev(out)
    out.update({"burn_usd_per_hari":None,"sisa_hari_budget":None,"geo_syarat":geo,"geo_teks_belum_dikonfirmasi":geo_teks,
                "bahasa_terdeteksi":detect_bahasa(c["teks"], c["nama"]),"geo_info":geo_summary(c["geo"]) if c["geo"] else None,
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
def analisis_celah_media(hasil, views_realistis=DEFAULT_VIEWS_GATE):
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

# --- Papan tambahan (riset lapisan/hunter/hunter-sumber-lain.md, terpasang 23 Des 2026 [T]) ---
# Semua fetch publik tanpa login. Papan yang inventarisnya tidak terbaca publik
# dicatat buktinya di meta (HTTP/isi), bukan diisi angka karangan.

def _flight_text(html_text):
    """Gabung string flight Next.js (self.__next_f.push) menjadi teks JSON utuh."""
    out=[]
    for m in re.finditer(r'self\.__next_f\.push\(\[1,', html_text):
        try:
            s,_=json.JSONDecoder().raw_decode(html_text[m.end():]); out.append(s)
        except Exception: pass
    return "".join(out)

def _flight_array(html_text, kunci):
    f=_flight_text(html_text)
    i=f.find(f'"{kunci}":')
    if i<0: return None
    arr,_=json.JSONDecoder().raw_decode(f[i+len(kunci)+3:])
    return arr

def _dasar(papan,it,platform,nama,url,platforms,teks):
    return {"papan":papan,"id":it.get("id"),"nama":nama or "","url":url,
      "status":it.get("status"),"aktif":True,"private":False,
      "platforms":platforms,"platform_diterima":platform in platforms,
      "tipe_payout":"cpm","cpm_usd":None,"min_payout_usd":None,"max_payout_usd":None,
      "sisa_budget_usd":None,"budget_progress_bps":None,"total_views":None,
      "approved_count":None,"creator_count":None,"butuh_aplikasi":False,
      "draft_first":False,"musik_sound_resmi":False,"kategori":[],"min_followers":None,
      "geo":None,"payout_per_platform":{},"durasi_min_detik":None,"tipe_mentah":None,
      "niche":[],"teks":teks,"label_tambahan":[]}

def _rupiah(c,cpm_rp,min_views,sisa_rp,kurs_idr):
    c.update({"mata_uang_asli":"IDR","kurs_idr_per_usd":kurs_idr,"cpm_asli_rp":cpm_rp,
      "min_payout_asli_rp":(cpm_rp*min_views/1000 if cpm_rp and min_views else None),
      "sisa_budget_asli_rp":sisa_rp,
      "cpm_usd":(cpm_rp/kurs_idr if cpm_rp else None),
      "min_payout_usd":(cpm_rp*min_views/1000/kurs_idr if cpm_rp and min_views else None),
      "sisa_budget_usd":(sisa_rp/kurs_idr if sisa_rp is not None else None)})
    c["payout_per_platform"]={pl:{"cpm_usd":c["cpm_usd"],"min_payout_usd":c["min_payout_usd"]} for pl in c["platforms"]}
    return c

# Clippo (ID): API publik yang dipakai app.clippo.id/campaigns sendiri.
CLIPPO_PLATFORM={0:"tiktok",1:"instagram",2:"facebook",3:"threads",4:"youtube"}
def fetch_clippo(fetch=fetch_json, max_pages=50):
    items,statuses,pages=[],[],[]
    for page in range(1,max_pages+1):
        status,data=fetch(CLIPPO_URL.format(page=page)); statuses.append(status); pages.append(data)
        d=data.get("data") or {}; batch=d.get("data") or []
        items.extend(batch)
        if not batch or len(items)>=(d.get("total") or 0): break
    return items,{"http_status":statuses,"halaman":len(pages),"mentah":len(items)},pages

def norm_clippo(it,platform,kurs_idr=KURS_IDR_DEFAULT):
    plats=[CLIPPO_PLATFORM[p] for p in (it.get("platformSupported") or []) if p in CLIPPO_PLATFORM]
    rates={CLIPPO_PLATFORM[r["platform"]]:r.get("ratePerKView") for r in (it.get("campaignRates") or [])
           if r.get("platform") in CLIPPO_PLATFORM}
    cpm_rp=rates.get(platform) or it.get("ratePerKView")
    req=re.sub(r"<[^>]+>"," ",it.get("requirementsV2") or "")
    c=_dasar("clippo",it,platform,it.get("title"),f"https://app.clippo.id/campaigns/{it.get('id')}",plats,
             " ".join([str(it.get("title") or ""),req,"indonesia bahasa indonesia"]))
    c["private"]=bool(it.get("isPrivate")); c["creator_count"]=it.get("clippersJoinedCount")
    c["kategori"]=[f"kategori-{it.get('category')}"] if it.get("category") is not None else []
    if it.get("rewardPerVideo"): c["bayaran_asli"]=f"Rp{it['rewardPerVideo']:,}/video".replace(",",".")
    # API hanya memberi budgetPercentage, bukan budget rupiah/approved/views.
    c["label_tambahan"].append(f"sisa budget rupiah tidak tampil di API publik (budgetPercentage {it.get('budgetPercentage')}); approved/views tidak diketahui")
    _rupiah(c,cpm_rp,it.get("minSubmissionViews") or 1000,None,kurs_idr)
    c["payout_per_platform"]={pl:{"cpm_usd":(rp/kurs_idr if rp else None),
        "min_payout_usd":(rp*(it.get("minSubmissionViews") or 1000)/1000/kurs_idr if rp else None)}
        for pl,rp in rates.items()}
    return c

# Ssemble (global): liveCampaigns tertanam di halaman publik /clip-rewards.
def fetch_ssemble(fetch=fetch_text):
    status,body=fetch(SSEMBLE_URL)
    arr=_flight_array(body,"liveCampaigns") or []
    return arr,{"http_status":[status],"halaman":1,"mentah":len(arr),
                "catatan":"liveCampaigns dari halaman publik; source whop/promotefun = campaign partner, dedupe antar-papan berlaku"},body

def norm_ssemble(it,platform):
    plats=[str(p).casefold() for p in (it.get("socialPlatforms") or [])]
    # pricePerViewCents terbukti = sen per 1.000 views (judul "$1 CPM" -> 100).
    cpm=(it.get("pricePerViewCents") or 0)/100 or None
    sisa=None
    if it.get("totalBudgetCents") is not None:
        sisa=((it["totalBudgetCents"] or 0)-(it.get("budgetSpentCents") or 0))/100
    c=_dasar("ssemble",{**it,"id":it.get("externalId")},platform,it.get("title"),
             "https://www.ssemble.com/clip-rewards",plats,
             " ".join([str(it.get("title") or ""),str(it.get("creatorName") or ""),str(it.get("category") or "")]))
    c["aktif"]=str(it.get("status","")).casefold()=="active"
    c["cpm_usd"]=cpm; c["min_payout_usd"]=cpm  # klip wajib >=1.000 views (FAQ papan)
    c["sisa_budget_usd"]=sisa; c["creator_count"]=it.get("creatorsCount")
    c["total_views"]=(it.get("stats") or {}).get("viewCount")
    c["kategori"]=[it.get("category")]; c["sumber_partner"]=it.get("source")
    c["payout_per_platform"]={pl:{"cpm_usd":cpm,"min_payout_usd":cpm} for pl in plats}
    c["label_tambahan"].append("approved tidak tampil (expected tidak diketahui); min views 1.000, min tarik $10 akumulasi via Stripe")
    if it.get("source") not in (None,"ssemble"):
        c["label_tambahan"].append(f"campaign partner via {it.get('source')}; payout mengikuti papan asal")
    return c

# TryBuzzer (ID): initialCampaigns tertanam di halaman publik /bounty.
def fetch_trybuzzer(fetch=fetch_text):
    status,body=fetch(TRYBUZZER_URL)
    arr=_flight_array(body,"initialCampaigns") or []
    return arr,{"http_status":[status],"halaman":1,"mentah":len(arr),
                "catatan":"initialCampaigns dari halaman publik /bounty"},body

def norm_trybuzzer(it,platform,kurs_idr=KURS_IDR_DEFAULT):
    plats=[str(p).casefold() for p in (it.get("allowed_platforms") or [])]
    c=_dasar("trybuzzer",it,platform,it.get("title"),"https://www.trybuzzer.com/bounty",plats,
             " ".join([str(it.get("title") or ""),str(it.get("category") or "")," ".join(it.get("hashtags") or []),
                       "indonesia bahasa indonesia"]))
    c["aktif"]=str(it.get("status","")).casefold()=="active" and bool(it.get("accepting_submissions",True))
    c["private"]=bool(it.get("is_private")); c["butuh_aplikasi"]=bool(it.get("requires_application"))
    c["kategori"]=[it.get("category")]; c["min_followers"]=it.get("minimum_followers")
    sisa=it.get("total_budget")
    if sisa is not None and it.get("claimed_amount") is not None: sisa=sisa-it["claimed_amount"]
    if it.get("payout_type")=="pay_per_video" or not it.get("payment_per_1k_views"):
        c["tipe_payout"]="per_video"; c["bayaran_asli"]=f"Rp{(it.get('reward_amount') or 0):,}/video".replace(",",".")
        c["mata_uang_asli"]="IDR"; c["kurs_idr_per_usd"]=kurs_idr
        c["label_tambahan"].append("bayaran per video, bukan CPM; views-to-pay tidak terdefinisi")
    else:
        _rupiah(c,it.get("payment_per_1k_views"),it.get("min_views_for_payment") or it.get("minimum_views"),sisa,kurs_idr)
    c["label_tambahan"].append("approved/creator/views tidak tampil di daftar publik; potongan papan 20% [R riset] belum dikurangkan")
    return c

# AyoKlip (ID): kartu misi di halaman publik /misi (per video + bonus views).
AYOKLIP_STATUS_AKTIF=("terbuka",)
def parse_ayoklip(html_text):
    lines=_teks_html(html_text)
    slugs=re.findall(r'href="(/misi/[^"]+)"',html_text)
    items=[]; i=0
    while i < len(lines):
        if lines[i] in ("Bounty","Pesanan UGC","Kontes") and i+3 < len(lines) and any(
                k in lines[i+1].casefold() for k in ("terbuka","lewat","penuh","tidak aktif")):
            jenis,status,brand,judul=lines[i],lines[i+1],lines[i+2],lines[i+3]
            blok=lines[i:i+16]
            bayaran=None; bonus=None; sisa_slot=None; total_slot=None; plats=[]
            for j,l in enumerate(blok):
                if l in ("Bayaran","Hadiah juara 1") and j+1<len(blok): bayaran=_rp(blok[j+1])
                if l.startswith("Bonus views") and j+1<len(blok): bonus=_rp(blok[j+1])
                if l=="Sisa" and j+3<len(blok):
                    try: sisa_slot,total_slot=int(blok[j+1]),int(blok[j+3])
                    except ValueError: pass
                for nama_p,kunci in (("TikTok","tiktok"),("Instagram","instagram"),("YouTube","youtube")):
                    if nama_p in l and kunci not in plats: plats.append(kunci)
            slug=next((s for s in slugs if s.rsplit("/",1)[-1][:12] in re.sub(r"[^a-z0-9]+","-",judul.casefold())),None)
            items.append({"id":(slug or judul),"nama":judul,"brand":brand,"jenis":jenis,"status_teks":status,
                          "bayaran_rp":bayaran,"bonus_views_rp":bonus,"sisa_slot":sisa_slot,
                          "total_slot":total_slot,"platforms":plats,
                          "url":"https://ayoklip.com"+slug if slug else AYOKLIP_URL})
            i+=4; continue
        i+=1
    # dedupe per id/nama (kartu bisa muncul di dua bagian)
    unik={}
    for it in items: unik.setdefault(it["id"],it)
    return list(unik.values())

def fetch_ayoklip(fetch=fetch_text):
    status,body=fetch(AYOKLIP_URL)
    items=parse_ayoklip(body)
    return items,{"http_status":[status],"halaman":1,"mentah":len(items),
                  "catatan":"kartu misi halaman publik /misi; model per video + bonus views"},body

def norm_ayoklip(it,platform,kurs_idr=KURS_IDR_DEFAULT):
    aktif=str(it.get("status_teks","")).casefold() in AYOKLIP_STATUS_AKTIF or (it.get("sisa_slot") or 0)>0 and "lewat" not in str(it.get("status_teks","")).casefold() and "penuh" not in str(it.get("status_teks","")).casefold() and "tidak aktif" not in str(it.get("status_teks","")).casefold()
    c=_dasar("ayoklip",it,platform,it.get("nama"),it.get("url"),it.get("platforms") or [],
             " ".join([str(it.get("nama") or ""),str(it.get("brand") or ""),str(it.get("jenis") or ""),"indonesia bahasa indonesia"]))
    c["aktif"]=bool(aktif); c["status"]=it.get("status_teks")
    c["tipe_payout"]="per_video"; c["mata_uang_asli"]="IDR"; c["kurs_idr_per_usd"]=kurs_idr
    c["bayaran_asli"]=f"Rp{(it.get('bayaran_rp') or 0):,.0f}/video".replace(",",".")
    c["kategori"]=[it.get("jenis")]
    c["label_tambahan"].append(f"per video (bonus views s.d. Rp{(it.get('bonus_views_rp') or 0):,.0f}); slot {it.get('sisa_slot')}/{it.get('total_slot')}; status kartu: {it.get('status_teks')}".replace(",","."))
    return c

# viral.app (UGC job board): kartu job publik /creators/ugc-jobs.
VIRAL_PLATFORM=("tiktok","instagram","youtube","facebook","snapchat")
def parse_viral(html_text):
    lines=_teks_html(html_text)
    tautan={}
    for slug,judul in re.findall(r'href="(/creators/ugc-jobs/job/[^"]+)"[^>]*>([^<]+)</a>',html_text):
        tautan[judul.strip()]="https://viral.app"+slug
    items=[]
    for idx,l in enumerate(lines):
        if l not in tautan: continue
        sebelum=lines[max(0,idx-6):idx]; sesudah=lines[idx+1:idx+10]
        bayaran=" ".join(x for x in sebelum if re.search(r"[$€£]|per video|a month|Bonus",x))
        plats=[p for p in VIRAL_PLATFORM if p.title() in sesudah or p in [x.casefold() for x in sesudah]]
        lokasi=next((x for x in sesudah if "·" in x),"")
        items.append({"id":tautan[l].rsplit("/",1)[-1],"nama":l,"url":tautan[l],
                      "bayaran_teks":bayaran,"platforms":plats,"lokasi_bahasa":lokasi,
                      "jenis":sebelum[0] if sebelum else ""})
    unik={}
    for it in items: unik.setdefault(it["id"],it)
    return list(unik.values())

def fetch_viral(fetch=fetch_text):
    status,body=fetch(VIRAL_URL)
    items=parse_viral(body)
    return items,{"http_status":[status],"halaman":1,"mentah":len(items),
                  "catatan":"kartu job publik; model per video/bulanan UGC, bukan CPM clipping"},body

def norm_viral(it,platform):
    c=_dasar("viral-app",it,platform,it.get("nama"),it.get("url"),it.get("platforms") or [],
             " ".join([str(it.get("nama") or ""),str(it.get("lokasi_bahasa") or ""),"ugc"]))
    c["tipe_payout"]="per_video"; c["bayaran_asli"]=it.get("bayaran_teks") or "tidak tampil"
    c["kategori"]=["UGC job"]
    c["label_tambahan"].append(f"UGC job per video/bulanan ({it.get('bayaran_teks') or 'bayaran tidak terbaca'}); {it.get('lokasi_bahasa')}; brand tampil sesudah daftar")
    return c

# Clipping.net + papan pantau: coba fetch publik, catat bukti bila tidak terbaca.
class PapanTidakTerbaca(Exception):
    def __init__(self,bukti): super().__init__(bukti); self.bukti=bukti

def fetch_publik_saja(url,nama,fetch=fetch_text):
    """Fetch halaman publik papan pantau; tanpa kartu campaign terbaca = bukti, 0 item."""
    try:
        status,body=fetch(url,percobaan=1)
    except urllib.error.HTTPError as e:
        raise PapanTidakTerbaca(f"HTTP {e.code} di {url}")
    except Exception as e:
        raise PapanTidakTerbaca(f"{type(e).__name__}: {e} di {url}")
    if status!=200:
        raise PapanTidakTerbaca(f"HTTP {status} di {url}")
    teks=" ".join(_teks_html(body))[:220]
    raise PapanTidakTerbaca(f"HTTP 200 tapi inventaris campaign tidak terbaca tanpa login di {url}; isi awal: {teks!r}")

def fetch_clippingnet(fetch=fetch_text):
    return fetch_publik_saja(CLIPPINGNET_URL,"clipping-net",fetch)

NORM_PAPAN={"content-rewards":lambda it,pl: norm_cr(it,pl),
            "clipster":lambda it,pl: norm_clipster(it,pl),
            "cliperclip":norm_cliperclip,"clippo":norm_clippo,"ssemble":norm_ssemble,
            "trybuzzer":norm_trybuzzer,"ayoklip":norm_ayoklip,"viral-app":norm_viral}
PAPAN_RUPIAH={"cliperclip","clippo","trybuzzer","ayoklip"}

URUTAN_PAPAN = ("content-rewards","clipster","cliperclip","clippo","ssemble","trybuzzer",
                "ayoklip","viral-app","clipping-net","wefluence","vues","game-of-creators",
                "clipeamos","clippers-flow","partipost","cliphub")
def _nama_norm(nama):
    t=re.sub(r"\|\s*\$?[\d.,]+\s*cpm.*$","",str(nama or "").casefold())
    return re.sub(r"[^a-z0-9]+","",t)
def hunt(cr_items, clipster_items, platform="tiktok", views_realistis=DEFAULT_VIEWS_GATE, min_budget_usd=DEFAULT_MIN_BUDGET_USD, cliperclip_items=None, kurs_idr=KURS_IDR_DEFAULT, papan_items=None, approval=None, geo_akun=None, views_gate=None, views_median_ev=DEFAULT_VIEWS_MEDIAN_EV):
    gate = views_gate if views_gate is not None else views_realistis
    hasil, seen, nama_seen, duplikat = [], set(), {}, []
    sumber = {"content-rewards":cr_items,"clipster":clipster_items,"cliperclip":cliperclip_items or []}
    sumber.update(papan_items or {})
    for papan in URUTAN_PAPAN:
        norm = NORM_PAPAN.get(papan)
        if norm is None or papan not in sumber: continue
        for it in sumber[papan] or []:
            kunci_id=(papan,it.get("id") or it.get("externalId") or it.get("nama") or it.get("title"))
            if not isinstance(it,dict) or kunci_id in seen: continue
            seen.add(kunci_id)
            c = norm(it,platform,kurs_idr) if papan in PAPAN_RUPIAH else norm(it,platform)
            kunci_nama = _nama_norm(c.get("nama"))
            # dedupe antar-papan: campaign partner yang sama (mis. Ssemble/Whop vs
            # Content Rewards) hanya dihitung sekali, papan lebih awal menang.
            if kunci_nama and kunci_nama in nama_seen and nama_seen[kunci_nama] != papan:
                duplikat.append({"nama":c.get("nama"),"papan_dibuang":papan,"papan_dipakai":nama_seen[kunci_nama]})
                continue
            if kunci_nama: nama_seen.setdefault(kunci_nama,papan)
            hasil.append(evaluate(c,platform,gate,min_budget_usd,approval,geo_akun,views_median_ev=views_median_ev))
    shortlist = sorted([h for h in hasil if h["lolos"]], key=_urut_ev)
    sebab = Counter()
    for h in hasil:
        for a in h["alasan_gugur"]: sebab[a.split(" (")[0].split(":")[0]] += 1
    return {"parameter":{"platform":platform,"views_gate":gate,"views_median_ev":views_median_ev,"views_realistis":gate,"min_budget_usd":min_budget_usd,"approval":approval if approval is not None else papan_data.APPROVAL_PEMULA,"geo_akun":geo_akun or {},
             "kurs_idr_per_usd":kurs_idr,"catatan":"ambang [T]; kurs IDR/USD kasar [T] hanya untuk ranking lintas papan, mata uang asli dicatat; keputusan mengambil campaign = Skipper; tanpa join/posting/submit"},
            "total_unik":len(hasil),"lolos":len(shortlist),"gugur":len(hasil)-len(shortlist),
            "gugur_per_sebab":dict(sebab.most_common()),
            "per_papan":{p:{"total":sum(1 for h in hasil if h["papan"]==p),
                            "lolos":sum(1 for h in hasil if h["papan"]==p and h["lolos"])}
                         for p in URUTAN_PAPAN if any(h["papan"]==p for h in hasil)},
            "duplikat_antar_papan":duplikat,"bahasa_total":dict(Counter(h["bahasa_terdeteksi"] for h in hasil).most_common()),"bahasa_lolos":dict(Counter(h["bahasa_terdeteksi"] for h in shortlist).most_common()),"celah_bahasa":analisis_celah(hasil),"celah_media":analisis_celah_media(hasil,gate),"ranking_niche":ranking_per_niche(hasil),"shortlist":shortlist,"semua":hasil}

search = hunt  # alias lama

def markdown(res, meta):
    p=res["parameter"]; lines=[f"# Campaign Hunter — {meta['tanggal']}","[T] belum divalidasi produksi. Discovery publik tanpa login; tidak ada join/posting/submit.",
      f"Platform tujuan: {p['platform']} · ambang saring views-to-pay: {p.get('views_gate',p['views_realistis']):.0f} · median views EV: {p.get('views_median_ev',1000):.0f} · ambang sisa budget: ${p['min_budget_usd']:.0f}","",
      f"Total unik: {res['total_unik']} · lolos: {res['lolos']} · gugur: {res['gugur']}","Bahasa tidak disaring; bahasa_terdeteksi heuristik dari nama+deskripsi+guidelines [T].","",
      "## Per papan (total / lolos)",""]+[f"- {pp}: {v['total']} / {v['lolos']}" for pp,v in res.get("per_papan",{}).items()]+(
      [f"- duplikat antar-papan dibuang: {len(res['duplikat_antar_papan'])}"] if res.get("duplikat_antar_papan") else [])+["",
      "## Bahasa (total / lolos)",""]+[f"- {b}: {n} / {res.get('bahasa_lolos',{}).get(b,0)}" for b,n in res.get("bahasa_total",{}).items()]+["",
      "## Gugur per sebab",""]+[f"- {k}: {v}" for k,v in res["gugur_per_sebab"].items()]+["","## Shortlist teratas","",
      "Urut EV bersih per klip. Bruto = rata-rata per klip APPROVED sebelum fee/cap/approval, bukan perkiraan pendapatan.","",
      "| # | Campaign | Papan | Bahasa | CPM $ | Min $ | Views-to-pay | EV bersih $/klip | Bruto $/klip approved | Sisa budget $ | Burn $/hari | Sisa hari | Approved | Label |",
      "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    tt=lambda v: "tidak diketahui" if v is None else v
    for i,r in enumerate(res["shortlist"][:50],1):
        lines.append(f"| {i} | [{r['nama'][:60]}]({r['url']}) | {r['papan']} | {r.get('bahasa_terdeteksi','')} | {r['cpm_usd']} | {r['min_payout_usd']} | {r['views_to_pay']} | {tt(r.get('ev_bersih_usd'))} | {r['expected_usd_per_clip']} | {r['sisa_budget_usd']} | {tt(r.get('burn_usd_per_hari'))} | {tt(r.get('sisa_hari_budget'))} | {r['approved_count']} | {'; '.join(r['label'])} |")
    if res["shortlist"]:
        lines+=["","### Rincian EV bersih (20 teratas)",f"[T] approval {p.get('approval')}; % geo akun: {p.get('geo_akun') or 'belum terukur'}. Rumus dan matriks payout: lapisan/hunter/payout-papan.md.",""]
        for i,r in enumerate(res["shortlist"][:20],1):
            lines.append(f"{i}. {r['nama'][:60]}: {papan_data.teks_faktor(r.get('ev_faktor'))} = **{tt(r.get('ev_bersih_usd'))}**"+(f" — asumsi: {'; '.join(r['ev_asumsi'])}" if r.get("ev_asumsi") else ""))
        if len(res["shortlist"])>=3: lines+=["","Campaign cadangan bila #1 kehabisan budget: "+"; ".join(f"{r['nama'][:60]} ({r['papan']})" for r in res["shortlist"][1:3])]
    rn=res.get("ranking_niche") or []
    lines+=["","## Ranking per niche","[T] niche dari kategori/niche papan, sisanya heuristik teks; urutan niche menurut skor potensi (expected median didiskon kepadatan approved/campaign). Campaign di dalam niche urut EV bersih; skor potensi/celah masih dari expected BRUTO.","","| # | Niche | Campaign | Lolos | Approved/campaign | Creator/campaign | CPM median $ | Expected median $ | Views-to-pay median | Sisa budget $ | Skor potensi |","|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for g in rn:
        lines.append(f"| {g['peringkat']} | {g['niche']} | {g['campaign']} | {g['lolos']} | {g['approved_per_campaign_lolos']} | {g['creator_per_campaign_lolos']} | {g['cpm_median_lolos']} | {g['expected_median_lolos']} | {g['views_to_pay_median_lolos']} | {round(g['sisa_budget_usd'],2)} | {g['skor_potensi']} |")
    for g in rn[:12]:
        if not g["top"]: continue
        lines+=["",f"### Niche {g['peringkat']}. {g['niche']} — teratas ({g['lolos']} lolos)","","| # | Campaign | Papan | Bahasa | CPM $ | Views-to-pay | EV bersih $/klip | Bruto $/klip | Sisa budget $ | Approved | Label |","|---:|---|---|---|---:|---:|---:|---:|---:|---:|---|"]
        for i,r in enumerate(g["top"][:5],1):
            lines.append(f"| {i} | [{r['nama'][:55]}]({r['url']}) | {r['papan']} | {r['bahasa_terdeteksi']} | {r['cpm_usd']} | {r['views_to_pay']} | {tt(r['payment_score'])} | {r['expected_usd_per_clip']} | {r['sisa_budget_usd']} | {r['approved_count']} | {'; '.join(r['label'])} |")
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
 "tiktok":"Tanpa batas akun terpublikasi [S]; 1 email/nomor = 1 akun; satu akun satu bahasa multi-niche seklaster [K].",
 "youtube":"Banyak channel boleh; channel per bahasa/klaster [K]; jangan campur aset orisinal YPP.",
 "instagram":"Maks 10 login bersamaan, 1 email maks 5 akun [S]; akun per bahasa/klaster [K].",
 "facebook":"1 akun personal per orang [S]; klaster lewat Page per klaster [K], bukan akun kedua.",
 "x":"Maks 10 akun tujuan berbeda non-duplikatif [S]; rekomendasi maks 2-3 niche beda [K].",
}
REKOMENDASI_AKUN = ("Berjalan: 1 klaster Inggris hiburan. Rencana 6 akun TikTok: Inggris hiburan, Inggris edukasi/keuangan, "
  "Jerman, Belanda, Arab, Spanyol; Prancis watch. Facebook 1 personal + Page per klaster; X maks 2-3; tidak menggandakan "
  "klip yang sama antar akun. Tabel aktif: lapisan/campaign/setup-akun-clipper.md")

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
      "catatan":"Belum ada ledger earnings di mesin ini (campaign-hunter/ledger.json); earnings nol, bukan angka karangan. Catat manual lewat scripts/campaign/campaign_tracker.py [T]."}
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
DIFF_FIELDS = ("cpm_usd","min_payout_usd","max_payout_usd","sisa_budget_usd","approved_count","creator_count","total_views","views_to_pay","expected_usd_per_clip","ev_bersih_usd","lolos")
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
    niche_lama={g["niche"]:g for g in prev.get("ranking_niche",[])}
    niche_baru={g["niche"]:g for g in curr.get("ranking_niche",[])}
    niche_diff=[{"niche":k,"peringkat":[niche_lama.get(k,{}).get("peringkat"),niche_baru.get(k,{}).get("peringkat")],
        "campaign":[niche_lama.get(k,{}).get("campaign"),niche_baru.get(k,{}).get("campaign")],
        "lolos":[niche_lama.get(k,{}).get("lolos"),niche_baru.get(k,{}).get("lolos")],
        "skor_potensi":[niche_lama.get(k,{}).get("skor_potensi"),niche_baru.get(k,{}).get("skor_potensi")],
        "expected_median_lolos":[niche_lama.get(k,{}).get("expected_median_lolos"),niche_baru.get(k,{}).get("expected_median_lolos")],
        "approved_per_campaign_lolos":[niche_lama.get(k,{}).get("approved_per_campaign_lolos"),niche_baru.get(k,{}).get("approved_per_campaign_lolos")],
        "sisa_budget_usd":[niche_lama.get(k,{}).get("sisa_budget_usd"),niche_baru.get(k,{}).get("sisa_budget_usd")]}
        for k in sorted(set(niche_lama)|set(niche_baru),key=lambda k:(niche_baru.get(k,{}).get("peringkat") or 999))]
    urut = lambda xs: sorted(xs, key=lambda x: -(x.get("expected_usd_per_clip") or 0))
    return {"baru": urut(baru), "hilang": urut(hilang), "berubah": berubah,
            "budget_menipis": sorted(budget_menipis, key=lambda x: -x["turun_persen"]),
            "celah_mulai_terisi": sorted(celah_terisi, key=lambda x: -(x["approved_naik"]+x["creator_naik"])),
            "celah_bahasa": celah_diff, "celah_media": media_diff, "ranking_niche": niche_diff,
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
    lines += ["", "### Ranking niche (sebelum → sekarang)", "",
              "| Niche | Peringkat | Campaign | Lolos | Skor potensi | Expected median $ | Approved/campaign | Sisa budget $ |",
              "|---|---|---|---|---|---|---|---|"]
    for g in diff.get("ranking_niche",[]):
        f = lambda v: " → ".join(str(round(x,2)) if isinstance(x,float) else str(x) for x in v)
        lines.append(f"| {g['niche']} | {f(g['peringkat'])} | {f(g['campaign'])} | {f(g['lolos'])} | {f(g['skor_potensi'])} | {f(g['expected_median_lolos'])} | {f(g['approved_per_campaign_lolos'])} | {f(g['sisa_budget_usd'])} |")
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
    ap.add_argument("--platform",default="tiktok",choices=["tiktok","youtube"]); ap.add_argument("--views-gate",type=float,default=DEFAULT_VIEWS_GATE,help="ambang saring views-to-pay (bawaan 2000)"); ap.add_argument("--views-median-ev",type=float,default=DEFAULT_VIEWS_MEDIAN_EV,help="asumsi median views untuk EV (bawaan 1000, terpisah dari gate)"); ap.add_argument("--views-realistis",type=float,default=None,help="alias lama --views-gate")
    ap.add_argument("--min-budget-usd",type=float,default=DEFAULT_MIN_BUDGET_USD)
    ap.add_argument("--kurs-idr",type=float,default=KURS_IDR_DEFAULT,help="kurs kasar IDR/USD [T] untuk papan rupiah (CliperClip)")
    ap.add_argument("--out-dir",help="folder keluaran sekali jalan (tanpa tracking)")
    ap.add_argument("--tracking",action="store_true",help="simpan ke <base-dir>/<tanggal>/ + diff vs snapshot sebelumnya")
    ap.add_argument("--base-dir",default="campaign-hunter"); ap.add_argument("--tanggal",help="YYYY-MM-DD, default hari ini UTC")
    ap.add_argument("--ledger",help="ledger earnings lokal (default <base-dir>/ledger.json)")
    ap.add_argument("--akun",help="file akun lokal (default <base-dir>/akun.json)")
    ap.add_argument("--approval",type=float,help="approval kita sendiri 0-1 dari tracker (bawaan 0,03 = pemula [T])")
    ap.add_argument("--geo-akun",action="append",metavar="US=45",help="persen views akun kita per negara, dari tracker; boleh diulang")
    a=ap.parse_args(argv)
    _gate=a.views_realistis if a.views_realistis is not None else a.views_gate
    if _gate>DEFAULT_VIEWS_GATE or a.min_budget_usd<DEFAULT_MIN_BUDGET_USD:
        ap.error(f"ambang tidak boleh dilonggarkan dari aturan pemilik (views-to-pay maks {DEFAULT_VIEWS_GATE:.0f}, sisa budget min ${DEFAULT_MIN_BUDGET_USD:.0f})")
    try: geo_akun=papan_data.baca_geo_akun(a.geo_akun)
    except ValueError as e: ap.error(str(e))
    if a.approval is not None and not 0<=a.approval<=1: ap.error("--approval harus 0-1")
    if not a.tracking and not a.out_dir: ap.error("--out-dir wajib, atau pakai --tracking")
    tanggal=a.tanggal or datetime.now(timezone.utc).date().isoformat()
    out_dir=os.path.join(a.base_dir,tanggal) if a.tracking else a.out_dir
    # pembanding dibaca SEBELUM snapshot hari ini ditulis (termasuk baseline hari sama)
    t_prev, prev = (snapshot_sebelumnya(a.base_dir,tanggal) if a.tracking else (None,None))
    if a.tracking and prev is None:
        base=os.path.join(a.base_dir,tanggal,"hasil-normalisasi.json")
        if os.path.isfile(base): t_prev, prev = tanggal+" (baseline)", json.load(open(base,encoding="utf-8"))
    os.makedirs(out_dir,exist_ok=True); a.out_dir=out_dir
    meta={"tanggal":tanggal,"diambil_pada":datetime.now(timezone.utc).isoformat(),"papan":{}}
    # Semua papan kandidat diambil; kegagalan satu papan dicatat buktinya dan
    # tidak menggagalkan papan lain. Papan pantau yang inventarisnya di balik
    # akun menghasilkan 0 item + bukti, bukan angka karangan.
    pengambil=[("content-rewards",fetch_cr),("clipster",fetch_clipster),
               ("cliperclip",fetch_cliperclip),("clippo",fetch_clippo),
               ("ssemble",fetch_ssemble),("trybuzzer",fetch_trybuzzer),
               ("ayoklip",fetch_ayoklip),("viral-app",fetch_viral),
               ("clipping-net",fetch_clippingnet)]
    pengambil+=[(nama,(lambda url,nama: lambda: fetch_publik_saja(url,nama))(url,nama))
                for nama,url in PAPAN_PANTAU.items()]
    papan_items, mentah = {}, {}
    for nama,ambil in pengambil:
        try:
            items,info,raw=ambil()
            papan_items[nama]=items; mentah[nama]=raw
            meta["papan"][nama]={"status":"ok",**info}
        except PapanTidakTerbaca as e:
            papan_items[nama]=[]; mentah[nama]=None
            meta["papan"][nama]={"status":"tidak terbaca publik","mentah":0,"bukti":e.bukti}
        except Exception as e:
            papan_items[nama]=[]; mentah[nama]=None
            meta["papan"][nama]={"status":"gagal","mentah":0,"bukti":f"{type(e).__name__}: {e}"}
    meta["content_rewards"]=meta["papan"].get("content-rewards")
    meta["clipster"]=meta["papan"].get("clipster"); meta["cliperclip"]=meta["papan"].get("cliperclip")
    res=hunt(papan_items.get("content-rewards",[]),papan_items.get("clipster",[]),
             a.platform,a.views_realistis if a.views_realistis is not None else a.views_gate,a.min_budget_usd,views_median_ev=a.views_median_ev,
             cliperclip_items=papan_items.get("cliperclip",[]),kurs_idr=a.kurs_idr,
             papan_items={k:v for k,v in papan_items.items()
                          if k not in ("content-rewards","clipster","cliperclip")},approval=a.approval,geo_akun=geo_akun)
    res["meta"]=meta
    terapkan_burn(res,prev,selisih_hari(prev,meta))
    # snapshot campaign + earnings + akun hari itu (data lokal, tidak ikut repo)
    try:
        res["earnings"]=earnings_snapshot(a.ledger or os.path.join(a.base_dir,"ledger.json"))
        res["akun"]=akun_snapshot(a.akun or os.path.join(a.base_dir,"akun.json"))
    except (ValueError,OSError) as e:
        print(f"GAGAL membaca ledger/akun lokal: {e}",file=sys.stderr); return 1
    diff=diff_snapshots(prev,res) if prev is not None else None
    if diff is not None: res["tracking"]={"dibandingkan_dengan":t_prev,"diff":diff}
    json.dump({"papan":mentah,"content_rewards_pages":mentah.get("content-rewards"),
               "clipster_pages":mentah.get("clipster"),"cliperclip":mentah.get("cliperclip")},
              open(os.path.join(a.out_dir,"snapshot-mentah.json"),"w",encoding="utf-8"),ensure_ascii=False)
    json.dump(res,open(os.path.join(a.out_dir,"hasil-normalisasi.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    json.dump(res["earnings"],open(os.path.join(a.out_dir,"earnings.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    json.dump(res["akun"],open(os.path.join(a.out_dir,"akun.json"),"w",encoding="utf-8"),ensure_ascii=False,indent=1)
    open(os.path.join(a.out_dir,"ringkasan.md"),"w",encoding="utf-8").write(markdown_tracking(res,meta,diff,t_prev) if a.tracking else markdown(res,meta))
    print(json.dumps({"meta":meta,"per_papan":res.get("per_papan"),"duplikat_antar_papan":len(res.get("duplikat_antar_papan",[])),"total_unik":res["total_unik"],"lolos":res["lolos"],"gugur_per_sebab":res["gugur_per_sebab"],"earnings_total_usd":res["earnings"]["total_earnings_usd"],"akun_total":res["akun"]["total_akun"],"tracking_diff":diff["ringkasan_angka"] if diff else None,"earnings_diff":diff["earnings"] if diff else None,"akun_diff":diff["akun"] if diff else None,"dibandingkan_dengan":t_prev},ensure_ascii=False,indent=1))
    for i,r in enumerate(res["shortlist"][:10],1):
        print(i,r["nama"][:50],r["papan"],"CPM",r["cpm_usd"],"min",r["min_payout_usd"],"v2p",r["views_to_pay"],"EV",r["ev_bersih_usd"],"[",papan_data.teks_faktor(r["ev_faktor"]),"] bruto",r["expected_usd_per_clip"],"sisa hari",r["sisa_hari_budget"],"sisa",r["sisa_budget_usd"],"approved",r["approved_count"],r["label"])
    return 0

if __name__=="__main__": sys.exit(main())
