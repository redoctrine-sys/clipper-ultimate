#!/usr/bin/env python3
"""Dashboard portabel Campaign Hunter [T] — server lokal, pustaka standar saja.

Clone repo -> jalankan di mesin sendiri:
    python3 dashboard/server.py            # http://127.0.0.1:8765
    python3 dashboard/server.py --port 9000 --data-dir campaign-hunter

Data yang ditampilkan adalah snapshot tracking di <data-dir>/<YYYY-MM-DD>/
milik mesin ini (hasil scripts/campaign/campaign_hunter.py --tracking) plus bagian
Earnings dari ledger lokal scripts/campaign/campaign_tracker.py (bawaan
<data-dir>/ledger.json, bisa diganti --ledger). Repo tidak membawa data
siapa pun: folder data dan ledger masuk .gitignore. Bila belum ada
snapshot/earnings, dashboard menampilkan keadaan kosong yang jujur dan
cara mengisinya. Tanpa kredensial/login; Hunter hanya discovery publik.
Tidak join/posting/submit; earnings dicatat manual lewat campaign_tracker.
"""
import argparse, json, os, re, subprocess, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

HUNTER = {"running": False, "started_at": None, "finished_at": None,
          "returncode": None, "output_tail": ""}
HUNTER_LOCK = threading.Lock()


def list_snapshots(data_dir):
    if not os.path.isdir(data_dir):
        return []
    out = []
    for name in sorted(os.listdir(data_dir)):
        if DATE_RE.match(name) and os.path.isfile(
                os.path.join(data_dir, name, "hasil-normalisasi.json")):
            out.append(name)
    return out


def load_snapshot(data_dir, tanggal):
    path = os.path.join(data_dir, tanggal, "hasil-normalisasi.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def trim_campaign(c):
    keys = ("papan", "id", "nama", "url", "status", "platforms", "cpm_usd",
            "min_payout_usd", "max_payout_usd", "sisa_budget_usd",
            "approved_count", "creator_count", "total_views",
            "format_media", "kategori_utama", "niche_utama", "niche_sumber", "bahasa_terdeteksi",
            "payment_score", "views_to_pay", "expected_usd_per_clip",
            "mata_uang_asli", "cpm_asli_rp", "min_payout_asli_rp", "sisa_budget_asli_rp", "cpm_asli", "bayaran_asli", "sumber_partner",
            "label", "lolos", "delta")
    return {k: c.get(k) for k in keys if k in c}



# Keterbatasan data per papan [T]: ditampilkan apa adanya di dashboard supaya
# angka yang tidak tampil di papan tidak terbaca sebagai nol/aman.
KETERBATASAN_PAPAN = {
    "content-rewards": "budget/approved/creator tampil; brief lengkap di balik join",
    "clipster": "sisa budget tidak tampil di API publik (label budget tidak diketahui)",
    "cliperclip": "creator tidak tampil; budget rupiah tampil, kurs [T] hanya ranking",
    "clippo": "budget rupiah + approved + views tidak tampil (hanya budgetPercentage); lolos = gerbang CPM/views-to-pay saja",
    "ssemble": "approved tidak tampil (expected tidak diketahui); campaign partner didedupe antar-papan",
    "trybuzzer": "approved/creator/views tidak tampil; potongan papan 20% belum dikurangkan",
    "ayoklip": "model per video + bonus views, bukan CPM; slot/status kartu apa adanya",
    "viral-app": "UGC job per video/bulanan, bukan CPM clipping; brand tampil sesudah daftar",
    "clipping-net": "fetch script kena checkpoint; terbaca lewat cloud browser manual, bukan snapshot otomatis",
}

def papan_info(d):
    """Status tiap papan run ini: terambil, total/lolos, keterbatasan, bukti
    papan tidak terbaca."""
    meta_papan = ((d.get("meta") or {}).get("papan") or {})
    per_papan = d.get("per_papan") or {}
    rows = []
    for nama in sorted(set(meta_papan) | set(per_papan) | set(KETERBATASAN_PAPAN)):
        info = meta_papan.get(nama) or {}
        pp = per_papan.get(nama) or {}
        rows.append({"papan": nama, "status": info.get("status") or ("ok" if pp else "tidak ada di run ini"),
                     "terambil": info.get("mentah"), "total": pp.get("total", 0),
                     "lolos": pp.get("lolos", 0),
                     "keterbatasan": KETERBATASAN_PAPAN.get(nama, "inventaris di balik akun/app; hunter mencoba fetch publik tiap run"),
                     "bukti": info.get("bukti") or info.get("catatan")})
    return rows

def dashboard_payload(data_dir, tanggal):
    d = load_snapshot(data_dir, tanggal)
    diff = (d.get("tracking") or {}).get("diff") or {}
    return {
        "tanggal": tanggal,
        "parameter": d.get("parameter"),
        "meta": d.get("meta"),
        "total_unik": d.get("total_unik"),
        "lolos": d.get("lolos"),
        "gugur": d.get("gugur"),
        "gugur_per_sebab": d.get("gugur_per_sebab"),
        "bahasa_total": d.get("bahasa_total"),
        "bahasa_lolos": d.get("bahasa_lolos"),
        "shortlist": [trim_campaign(c) for c in d.get("shortlist", [])],
        "celah_bahasa": d.get("celah_bahasa", []),
        "celah_media": d.get("celah_media", {}),
        "ranking_niche": d.get("ranking_niche", []),
        "per_papan": d.get("per_papan", {}),
        "papan_info": papan_info(d),
        "tracking": {
            "dibandingkan_dengan": (d.get("tracking") or {}).get("dibandingkan_dengan"),
            "ringkasan_angka": diff.get("ringkasan_angka"),
            "baru": [trim_campaign(c) for c in diff.get("baru", [])],
            "hilang": [trim_campaign(c) for c in diff.get("hilang", [])],
            "berubah": [trim_campaign(c) for c in diff.get("berubah", [])],
            "budget_menipis": [trim_campaign(c) for c in diff.get("budget_menipis", [])],
            "ranking_niche": diff.get("ranking_niche", []),
            "celah_mulai_terisi": [trim_campaign(c) for c in diff.get("celah_mulai_terisi", [])],
        },
    }


def snapshot_bagian(data_dir, tanggal, kunci):
    """Bagian earnings/akun snapshot tanggal itu: dari hasil-normalisasi,
    atau file terpisah earnings.json/akun.json di folder snapshot."""
    try:
        d = load_snapshot(data_dir, tanggal)
        if isinstance(d.get(kunci), dict):
            return d[kunci]
    except (OSError, ValueError):
        pass
    path = os.path.join(data_dir, tanggal, kunci + ".json")
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return None
    return None


def tren_payload(data_dir):
    rows = []
    for tanggal in list_snapshots(data_dir):
        try:
            d = load_snapshot(data_dir, tanggal)
        except (OSError, ValueError):
            continue
        e = snapshot_bagian(data_dir, tanggal, "earnings") or {}
        ak = snapshot_bagian(data_dir, tanggal, "akun") or {}
        rows.append({"tanggal": tanggal, "total_unik": d.get("total_unik"),
                     "lolos": d.get("lolos"), "gugur": d.get("gugur"),
                     "earnings_total_usd": e.get("total_earnings_usd"),
                     "earnings_cair_usd": e.get("cair_usd"),
                     "earnings_menunggu_usd": e.get("menunggu_cair_usd"),
                     "akun_total": ak.get("total_akun")})
    return rows


def tren_earnings_snapshot(data_dir):
    """Tren earnings antar-snapshot harian (bukan hanya ledger berjalan)."""
    rows = []
    for tanggal in list_snapshots(data_dir):
        e = snapshot_bagian(data_dir, tanggal, "earnings")
        if e is None:
            continue
        rows.append({"tanggal": tanggal,
                     "total_earnings_usd": e.get("total_earnings_usd", 0),
                     "cair_usd": e.get("cair_usd", 0),
                     "menunggu_cair_usd": e.get("menunggu_cair_usd", 0),
                     "total_klip": e.get("total_klip", 0),
                     "total_views": e.get("total_views", 0)})
    return rows


# --- Earnings: ledger lokal campaign_tracker (dicatat manual, [T]) ---
MEDIA_DARI_HOST = (("tiktok.", "tiktok"), ("youtube.", "youtube"),
                   ("youtu.be", "youtube"), ("instagram.", "instagram"),
                   ("facebook.", "facebook"), ("fb.watch", "facebook"),
                   ("x.com", "x"), ("twitter.", "x"))
STATUS_KLIP = ("belum_submit", "pending", "tracking", "review_required",
               "approved", "rejected", "deleted", "paid")


def media_dari_url(url):
    """Media/platform tayang diturunkan dari domain URL klip (ledger
    campaign_tracker tidak menyimpan field media; platform di ledger =
    papan campaign). Tidak dikenal -> 'tidak diketahui', tidak ditebak."""
    host = (urlparse(str(url or "")).hostname or "").lower()
    for kunci, media in MEDIA_DARI_HOST:
        if kunci in host:
            return media
    return "tidak diketahui"


def _grup_earnings(klip, kunci):
    agg = {}
    for k in klip:
        nama = kunci(k) or "tidak diketahui"
        a = agg.setdefault(nama, {"nama": nama, "klip": 0, "views": 0,
                                  "earn_usd": 0.0, "approved": 0, "rejected": 0})
        a["klip"] += 1
        a["views"] += k.get("views") or 0
        a["earn_usd"] = round(a["earn_usd"] + (k.get("earn_usd") or 0), 4)
        a["approved"] += k.get("status") in ("approved", "paid")
        a["rejected"] += k.get("status") == "rejected"
    return sorted(agg.values(), key=lambda a: -a["earn_usd"])


def earnings_payload(ledger_path, data_dir=None):
    """Ringkasan earnings dari ledger lokal; kosong = nol jujur + cara mencatat."""
    kosong = {
        "ada_ledger": False, "ledger_path": os.path.abspath(ledger_path),
        "total_klip": 0, "total_views": 0, "total_earnings_usd": 0.0,
        "cair_usd": 0.0, "menunggu_cair_usd": 0.0, "earn_status_lain_usd": 0.0,
        "per_papan": [], "per_campaign": [], "per_media": [],
        "per_status": {st: 0 for st in STATUS_KLIP},
        "menunggu_keputusan": 0, "jadwal_cair": [], "tren": [],
        "tren_snapshot": tren_earnings_snapshot(data_dir) if data_dir else [],
        "catatan": ("Belum ada earnings tercatat di mesin ini. Catat manual "
                    "lewat scripts/campaign/campaign_tracker.py (add -> submit -> "
                    "status -> views -> earn); earnings $0 sampai views "
                    "minimum terlewati dan campaign menyetujui [T]."),
    }
    if not os.path.isfile(ledger_path):
        return kosong
    with open(ledger_path, encoding="utf-8") as f:
        led = json.load(f)
    klip = led.get("klip") if isinstance(led, dict) else None
    if not isinstance(klip, list):
        raise ValueError("ledger rusak: kunci `klip` (daftar) tidak ada")
    if not klip:
        kosong["ada_ledger"] = True
        return kosong
    import datetime
    atur = led.get("pengaturan") or {}
    earn_days = atur.get("earn_days", 7); hold_days = atur.get("hold_days", 3)
    per_status = {st: 0 for st in STATUS_KLIP}
    jadwal, tren_harian = [], {}
    for k in klip:
        if k.get("status") in per_status:
            per_status[k["status"]] += 1
        earn = k.get("earn_usd") or 0
        tanggal = str(k.get("approved_at") or k.get("posted_at") or "")[:10]
        if earn and DATE_RE.match(tanggal):
            tren_harian[tanggal] = round(tren_harian.get(tanggal, 0) + earn, 4)
        if k.get("status") == "approved" and k.get("approved_at"):
            try:
                cair = (datetime.datetime.fromisoformat(str(k["approved_at"]))
                        + datetime.timedelta(days=earn_days + hold_days)).date()
                jadwal.append({"klip_id": k.get("id"), "campaign": k.get("campaign"),
                               "earn_usd": earn, "jadwal_cair": str(cair)})
            except ValueError:
                pass
    tren, kumulatif = [], 0.0
    for tanggal in sorted(tren_harian):
        kumulatif = round(kumulatif + tren_harian[tanggal], 4)
        tren.append({"tanggal": tanggal, "earn_usd": tren_harian[tanggal],
                     "kumulatif_usd": kumulatif})
    total = round(sum(k.get("earn_usd") or 0 for k in klip), 4)
    cair = round(sum(k.get("earn_usd") or 0 for k in klip
                     if k.get("status") == "paid"), 4)
    menunggu = round(sum(k.get("earn_usd") or 0 for k in klip
                         if k.get("status") == "approved"), 4)
    return {
        "ada_ledger": True, "ledger_path": os.path.abspath(ledger_path),
        "total_klip": len(klip),
        "total_views": sum(k.get("views") or 0 for k in klip),
        "total_earnings_usd": total, "cair_usd": cair,
        "menunggu_cair_usd": menunggu,
        "earn_status_lain_usd": round(total - cair - menunggu, 4),
        "per_papan": _grup_earnings(klip, lambda k: k.get("platform")),
        "per_campaign": _grup_earnings(klip, lambda k: k.get("campaign")),
        "per_media": _grup_earnings(klip, lambda k: media_dari_url(k.get("url"))),
        "per_status": per_status,
        "menunggu_keputusan": sum(per_status[s] for s in
                                  ("pending", "tracking", "review_required")),
        "jadwal_cair": sorted(jadwal, key=lambda j: j["jadwal_cair"]),
        "tren": tren,
        "tren_snapshot": tren_earnings_snapshot(data_dir) if data_dir else [],
        "catatan": ("Earnings dari ledger lokal campaign_tracker (catatan "
                    "manual, bukan data platform otomatis) [T]. Papan = "
                    "field platform ledger; media diturunkan dari domain "
                    "URL klip. Tren per tanggal approve (atau tayang bila "
                    "belum approve). Jadwal cair = approve + earn "
                    f"{earn_days} hari + hold {hold_days} hari [T]."),
    }


# --- Akun clipper lokal (dicatat manual, tidak ikut repo) ---
MEDIA_AKUN = ("tiktok", "youtube", "instagram", "facebook", "x")
ATURAN_AKUN = {
    "tiktok": "Tanpa batas akun terpublikasi [S]; 1 email/nomor = 1 akun; satu akun satu bahasa multi-niche seklaster [K].",
    "youtube": "Banyak channel boleh; channel per bahasa/klaster [K]; jangan campur aset orisinal YPP.",
    "instagram": "Maks 10 login bersamaan, 1 email maks 5 akun [S]; akun per bahasa/klaster [K].",
    "facebook": "1 akun personal per orang [S]; klaster lewat Page per klaster [K], bukan akun kedua.",
    "x": "Maks 10 akun tujuan berbeda non-duplikatif [S]; rekomendasi maks 2-3 niche beda [K].",
}
REKOMENDASI_AKUN = ("Mulai 1 akun per media untuk klaster pertama di tabel aktif lapisan/campaign/setup-akun-clipper.md; "
    "Facebook 1 personal + Page per klaster; X maks 2-3; akun kedua hanya untuk bahasa/klaster "
    "kedua yang terbukti, bukan menggandakan klip sama. Urutan: TikTok, Facebook Page, "
    "Instagram, YouTube, X terakhir. (lapisan/campaign/aturan-akun-clipper.md [T])")


def akun_payload(akun_path, data_dir=None):
    """Daftar akun clipper lokal per media; kosong = jujur + cara mencatat."""
    kosong = {"ada_file": False, "akun_path": os.path.abspath(akun_path),
              "total_akun": 0, "per_media": {m: 0 for m in MEDIA_AKUN},
              "followers_per_media": {m: 0 for m in MEDIA_AKUN}, "akun": [],
              "aturan": ATURAN_AKUN, "rekomendasi": REKOMENDASI_AKUN,
              "tren_snapshot": tren_akun_snapshot(data_dir) if data_dir else [],
              "catatan": ("Belum ada akun tercatat di mesin ini. Buat file akun lokal "
                          "(bawaan campaign-hunter/akun.json, tidak ikut repo) berisi "
                          '{"akun":[{"nama":"@...","media":"tiktok","niche":"...",'
                          '"bahasa":"spanyol","followers":0,"status":"aktif",'
                          '"dibuat":"YYYY-MM-DD","catatan":""}]}; media: '
                          "tiktok/youtube/instagram/facebook/x (facebook = Page). "
                          "Jangan catat kata sandi/token.")}
    if not os.path.isfile(akun_path):
        return kosong
    with open(akun_path, encoding="utf-8") as f:
        data = json.load(f)
    daftar = data.get("akun") if isinstance(data, dict) else data
    if not isinstance(daftar, list):
        raise ValueError("akun.json rusak: kunci `akun` (daftar) tidak ada")
    akun = []
    for a in daftar:
        if not isinstance(a, dict):
            continue
        akun.append({"nama": a.get("nama") or "",
                     "media": str(a.get("media") or "tidak diketahui").casefold(),
                     "niche": a.get("niche") or "", "bahasa": a.get("bahasa") or "",
                     "followers": a.get("followers") if isinstance(a.get("followers"), (int, float)) else None,
                     "status": a.get("status") or "", "dibuat": a.get("dibuat") or "",
                     "catatan": a.get("catatan") or ""})
    per_media = {m: 0 for m in MEDIA_AKUN}; fol = {m: 0 for m in MEDIA_AKUN}
    for a in akun:
        per_media[a["media"]] = per_media.get(a["media"], 0) + 1
        if isinstance(a["followers"], (int, float)):
            fol[a["media"]] = fol.get(a["media"], 0) + a["followers"]
    return {"ada_file": True, "akun_path": os.path.abspath(akun_path),
            "total_akun": len(akun), "per_media": per_media,
            "followers_per_media": fol, "akun": akun,
            "aturan": ATURAN_AKUN, "rekomendasi": REKOMENDASI_AKUN,
            "tren_snapshot": tren_akun_snapshot(data_dir) if data_dir else [],
            "catatan": ("Akun dicatat manual di file lokal (tidak ikut repo) [T]; "
                        "followers apa adanya dari catatan, bukan data platform otomatis.")}


def tren_akun_snapshot(data_dir):
    rows = []
    for tanggal in list_snapshots(data_dir):
        ak = snapshot_bagian(data_dir, tanggal, "akun")
        if ak is None:
            continue
        rows.append({"tanggal": tanggal, "total_akun": ak.get("total_akun", 0),
                     "per_media": ak.get("per_media", {}),
                     "followers_per_media": ak.get("followers_per_media", {})})
    return rows


def run_hunter(data_dir):
    """Jalankan Hunter tracking di mesin ini (thread terpisah)."""
    import datetime
    with HUNTER_LOCK:
        if HUNTER["running"]:
            return False
        HUNTER.update(running=True, returncode=None, output_tail="",
                      started_at=datetime.datetime.now().isoformat(timespec="seconds"),
                      finished_at=None)
    def worker():
        cmd = [sys.executable, os.path.join(REPO, "scripts", "campaign", "campaign_hunter.py"),
               "--tracking", "--base-dir", os.path.abspath(data_dir),
               "--platform", "tiktok"]  # gate/median/budget ikut bawaan Hunter (2000/1000/$150)
        try:
            p = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True,
                               timeout=1800)
            tail = (p.stdout + "\n" + p.stderr).strip()[-3000:]
            rc = p.returncode
        except Exception as e:  # dilaporkan apa adanya ke dashboard
            tail, rc = f"GAGAL menjalankan Hunter: {e}", 1
        with HUNTER_LOCK:
            HUNTER.update(running=False, returncode=rc, output_tail=tail,
                          finished_at=datetime.datetime.now().isoformat(timespec="seconds"))
    threading.Thread(target=worker, daemon=True).start()
    return True


PAGE = r"""<!DOCTYPE html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Campaign Hunter — Dashboard [T]</title>
<style>
:root{--bg:#0f1419;--card:#1a222c;--line:#2a3644;--tx:#e6edf3;--mut:#8b98a5;--acc:#f0b429;--ok:#3fb950;--bad:#f85149}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:14px/1.5 system-ui,sans-serif}
header{padding:16px 20px;border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:12px;align-items:center}
h1{font-size:19px;margin:0}.tag{color:var(--acc);border:1px solid var(--acc);border-radius:4px;padding:0 6px;font-size:12px}
main{padding:16px 20px;max-width:1400px;margin:auto}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin-bottom:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px}
.card b{font-size:24px;display:block}.card span{color:var(--mut)}
section{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:14px;margin-bottom:16px;overflow-x:auto}
h2{font-size:16px;margin:0 0 10px}h3{font-size:14px;margin:14px 0 6px;color:var(--acc)}
table{border-collapse:collapse;width:100%;white-space:nowrap}
th,td{padding:5px 8px;border-bottom:1px solid var(--line);text-align:right}
th:first-child,td:first-child{text-align:left}th{color:var(--mut);font-weight:600}
a{color:#58a6ff;text-decoration:none}a:hover{text-decoration:underline}
button{background:var(--acc);color:#111;border:0;border-radius:6px;padding:8px 14px;font-weight:700;cursor:pointer}
button:disabled{opacity:.5;cursor:wait}
select,input{background:#0d1117;color:var(--tx);border:1px solid var(--line);border-radius:6px;padding:6px 8px}
.label{color:var(--acc);font-size:12px}.mut{color:var(--mut)}.empty{text-align:center;padding:48px 16px}
pre{background:#0d1117;padding:10px;border-radius:6px;overflow:auto;max-height:220px;text-align:left}
.row{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:10px}
</style></head><body>
<header><h1>🎯 Campaign Hunter</h1><span class="tag">[T] belum divalidasi produksi</span>
<span class="mut" id="meta"></span><span style="flex:1"></span>
<label class="mut">Snapshot <select id="tanggal"></select></label>
<button id="run">Jalankan Hunter</button></header>
<main id="app"><p class="mut">Memuat…</p></main>
<script>
const $=s=>document.querySelector(s);
const fmt=(v,d=2)=>v==null?"—":Number(v).toLocaleString("id-ID",{maximumFractionDigits:d,minimumFractionDigits:0});
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let DATA=null, sortKey="payment_score", sortDir=-1;

async function api(path,opt){const r=await fetch(path,opt);if(!r.ok)throw new Error(path+" -> "+r.status);return r.json()}

function table(cols,rows){
  return "<table><thead><tr>"+cols.map(c=>"<th>"+esc(c[1])+"</th>").join("")+"</tr></thead><tbody>"+
   rows.map(r=>"<tr>"+cols.map(c=>"<td>"+c[2](r)+"</td>").join("")+"</tr>").join("")+"</tbody></table>";
}
const celahCols=[["kelompok","Kelompok",r=>esc(r.kelompok??r.bahasa)],
 ["campaign","Campaign",r=>fmt(r.campaign,0)],["lolos","Lolos",r=>fmt(r.lolos,0)],
 ["approved_per_campaign_lolos","Approved/camp",r=>fmt(r.approved_per_campaign_lolos,1)],
 ["creator_per_campaign_lolos","Creator/camp",r=>fmt(r.creator_per_campaign_lolos,1)],
 ["cpm_median_lolos","CPM median $",r=>fmt(r.cpm_median_lolos)],
 ["expected_median_lolos","Expected median $",r=>fmt(r.expected_median_lolos)],
 ["views_to_pay_median_lolos","Views-to-pay median",r=>fmt(r.views_to_pay_median_lolos,0)],
 ["sisa_budget_usd","Sisa budget $",r=>fmt(r.sisa_budget_usd,0)],
 ["skor_celah","Skor celah",r=>fmt(r.skor_celah,3)]];

function earningsSection(e){
  const grupCols=[["nama","Kelompok",r=>esc(r.nama)],["klip","Klip",r=>fmt(r.klip,0)],
    ["views","Views",r=>fmt(r.views,0)],["earn_usd","Earnings $",r=>fmt(r.earn_usd)],
    ["approved","Approved",r=>fmt(r.approved,0)],["rejected","Rejected",r=>fmt(r.rejected,0)]];
  let h=`<section><h2>Earnings</h2><div class="cards">
    <div class="card"><b>$${fmt(e.total_earnings_usd)}</b><span>total earnings</span></div>
    <div class="card"><b>$${fmt(e.cair_usd)}</b><span>sudah cair (paid)</span></div>
    <div class="card"><b>$${fmt(e.menunggu_cair_usd)}</b><span>menunggu cair (approved)</span></div>
    <div class="card"><b>${fmt(e.total_klip,0)}</b><span>klip tercatat</span></div>
    <div class="card"><b>${fmt(e.total_views,0)}</b><span>total views</span></div>
    <div class="card"><b>${fmt(e.menunggu_keputusan,0)}</b><span>menunggu keputusan</span></div></div>`;
  if(!e.total_klip){
    h+=`<p class="mut">${esc(e.catatan)}</p>
    <pre>python3 scripts/campaign/campaign_tracker.py --ledger campaign-hunter/ledger.json add \\
  --campaign &lt;nama-campaign&gt; --platform content-rewards \\
  --channel &lt;channel&gt; --url &lt;url-klip&gt; --posted-at 2026-12-23T20:00
python3 scripts/campaign/campaign_tracker.py --ledger campaign-hunter/ledger.json submit --id 1
python3 scripts/campaign/campaign_tracker.py --ledger campaign-hunter/ledger.json status --id 1 --set approved
python3 scripts/campaign/campaign_tracker.py --ledger campaign-hunter/ledger.json views --id 1 --views 5000
python3 scripts/campaign/campaign_tracker.py --ledger campaign-hunter/ledger.json earn --id 1 --usd 12.50</pre>`;
  }else{
    const st=e.per_status||{};
    h+=`<h3>Submission per status</h3><p class="mut">${Object.entries(st)
      .map(([k,v])=>esc(k)+": "+fmt(v,0)).join(" · ")}</p>`;
    h+=`<h3>Per papan</h3>${table(grupCols,e.per_papan||[])}`;
    h+=`<h3>Per campaign</h3>${table(grupCols,e.per_campaign||[])}`;
    h+=`<h3>Per media</h3>${table(grupCols,e.per_media||[])}`;
    if((e.jadwal_cair||[]).length)h+=`<h3>Menunggu cair</h3>${table(
      [["campaign","Campaign",r=>esc(r.campaign)],["earn_usd","Earnings $",r=>fmt(r.earn_usd)],
       ["jadwal_cair","Jadwal cair ±",r=>esc(r.jadwal_cair)]],e.jadwal_cair)}`;
    if((e.tren_snapshot||[]).length)h+=`<h3>Tren earnings antar-snapshot harian</h3>${table(
      [["tanggal","Tanggal",r=>esc(r.tanggal)],["total_earnings_usd","Total $",r=>fmt(r.total_earnings_usd)],
       ["cair_usd","Cair $",r=>fmt(r.cair_usd)],["menunggu_cair_usd","Menunggu $",r=>fmt(r.menunggu_cair_usd)],
       ["total_klip","Klip",r=>fmt(r.total_klip,0)]],e.tren_snapshot)}`;
    if((e.tren||[]).length)h+=`<h3>Tren earnings</h3>${table(
      [["tanggal","Tanggal",r=>esc(r.tanggal)],["earn_usd","Earnings $",r=>fmt(r.earn_usd)],
       ["kumulatif_usd","Kumulatif $",r=>fmt(r.kumulatif_usd)]],e.tren)}`;
    if(e.earn_status_lain_usd)h+=`<p class="label">Periksa: $${fmt(e.earn_status_lain_usd)} tercatat pada status selain approved/paid.</p>`;
    h+=`<p class="mut">${esc(e.catatan)}</p>`;
  }
  return h+"</section>";
}
async function loadEarnings(){
  const el=$("#earnings"); if(!el)return;
  try{el.innerHTML=earningsSection(await api("/api/earnings"))}
  catch(err){el.innerHTML="<section><h2>Earnings</h2><p>Gagal memuat: "+esc(err.message)+"</p></section>"}
}

function akunSection(a){
  let h=`<section><h2>Akun</h2><div class="cards">
    <div class="card"><b>${fmt(a.total_akun,0)}</b><span>akun tercatat</span></div>`+
    ["tiktok","youtube","instagram","facebook","x"].map(m=>
      `<div class="card"><b>${fmt((a.per_media||{})[m],0)}</b><span>${m==="facebook"?"facebook (Page)":m}</span></div>`).join("")+"</div>";
  if(!a.total_akun){
    h+=`<p class="mut">${esc(a.catatan)}</p>
    <pre>cat &gt; campaign-hunter/akun.json &lt;&lt;'JSON'
{"akun":[{"nama":"@akunku","media":"tiktok","niche":"film","bahasa":"spanyol",
"followers":0,"status":"aktif","dibuat":"2026-12-23","catatan":""}]}
JSON</pre>`;
  }else{
    for(const m of ["tiktok","youtube","instagram","facebook","x"]){
      const rows=(a.akun||[]).filter(x=>x.media===m);
      h+=`<h3>${m==="facebook"?"facebook (Page)":m} (${rows.length})</h3>
        <p class="mut">${esc((a.aturan||{})[m]||"")}</p>`+
        (rows.length?table([["nama","Akun",r=>esc(r.nama)],["niche","Niche",r=>esc(r.niche)],
          ["bahasa","Bahasa",r=>esc(r.bahasa)],["followers","Followers/subs",r=>fmt(r.followers,0)],
          ["status","Status",r=>esc(r.status)],["dibuat","Dibuat",r=>esc(r.dibuat)],
          ["catatan","Catatan",r=>esc(r.catatan)]],rows):`<p class="mut">belum ada akun tercatat</p>`);
    }
    if((a.tren_snapshot||[]).length>1)h+=`<h3>Tren akun antar-snapshot</h3>${table(
      [["tanggal","Tanggal",r=>esc(r.tanggal)],["total_akun","Total akun",r=>fmt(r.total_akun,0)]],
      a.tren_snapshot)}`;
    h+=`<p class="mut">${esc(a.catatan)}</p>`;
  }
  h+=`<h3>Aturan ringkas per media</h3>`+["tiktok","youtube","instagram","facebook","x"]
    .map(m=>`<p class="mut"><b>${m==="facebook"?"facebook (Page)":m}</b>: ${esc((a.aturan||{})[m]||"")}</p>`).join("");
  h+=`<p class="mut">Rekomendasi struktur akun: ${esc(a.rekomendasi||"")}</p>`;
  return h+"</section>";
}
async function loadAkun(){
  const el=$("#akun"); if(!el)return;
  try{el.innerHTML=akunSection(await api("/api/akun"))}
  catch(err){el.innerHTML="<section><h2>Akun</h2><p>Gagal memuat: "+esc(err.message)+"</p></section>"}
}

function render(){
  const d=DATA, app=$("#app");
  if(!d){app.innerHTML=`<section class="empty"><h2>Belum ada data di mesin ini</h2>
    <p class="mut">Repo ini tidak membawa data siapa pun. Jalankan Hunter pertama kali
    untuk mengambil campaign publik (tanpa login) dan membuat snapshot lokalmu.</p>
    <p><button id="run2">Jalankan Hunter pertama kali</button></p>
    <p class="mut">atau dari terminal: <code>python3 scripts/campaign/campaign_hunter.py --tracking --base-dir campaign-hunter</code></p>
    <div id="hunter-status"></div></section><div id="earnings"></div><div id="akun"></div>`;
    $("#run2").onclick=startHunter; loadEarnings(); loadAkun(); return;}
  $("#meta").textContent="snapshot "+d.tanggal+(d.meta?.diambil_pada?" · diambil "+d.meta.diambil_pada:"")+
    " · platform "+(d.parameter?.platform??"")+" · views realistis "+fmt(d.parameter?.views_realistis,0);
  const t=d.tracking||{}, ra=t.ringkasan_angka||{};
  let h=`<div class="cards">
    <div class="card"><b>${fmt(d.total_unik,0)}</b><span>total campaign unik</span></div>
    <div class="card"><b>${fmt(d.lolos,0)}</b><span>lolos saring</span></div>
    <div class="card"><b>${fmt(d.gugur,0)}</b><span>gugur</span></div>
    <div class="card"><b>${fmt(ra.baru,0)}</b><span>baru vs sebelumnya</span></div>
    <div class="card"><b>${fmt(ra.hilang,0)}</b><span>hilang</span></div>
    <div class="card"><b>${fmt(ra.budget_menipis,0)}</b><span>budget menipis</span></div></div>
    <div id="earnings"><section><h2>Earnings</h2><p class="mut">memuat…</p></section></div>
    <div id="akun"><section><h2>Akun</h2><p class="mut">memuat…</p></section></div>`;
  const uniq=(f)=>[...new Set((d.shortlist||[]).flatMap(f).filter(Boolean))].sort();
  const opsi=(id,label,vals)=>`<label class="mut">${label} <select id="${id}"><option value="">semua</option>${vals.map(v=>`<option>${esc(v)}</option>`).join("")}</select></label>`;
  h+=`<section><h2>Shortlist payment teratas</h2><div class="row">
    <input id="q" placeholder="cari nama campaign…">
    ${opsi("f-papan","papan",uniq(r=>[r.papan]))}
    ${opsi("f-niche","niche",uniq(r=>[r.niche_utama]))}
    ${opsi("f-bahasa","bahasa",uniq(r=>[r.bahasa_terdeteksi]))}
    ${opsi("f-media","media",uniq(r=>r.platforms||[]))}
    <label class="mut">urut <select id="sort">
      ${[["payment_score","payment score"],["expected_usd_per_clip","expected $/clip"],["cpm_usd","CPM"],["views_to_pay","views-to-pay"],["sisa_budget_usd","sisa budget"],["approved_count","approved"]]
        .map(([v,l])=>`<option value="${v}"${v===sortKey?" selected":""}>${l}</option>`).join("")}
    </select></label><span class="mut" id="count"></span></div><div id="shortlist"></div></section>`;
  const rn=d.ranking_niche||[];
  const top3=(rows,nama)=>rows.slice(0,3).map(g=>`${esc(nama(g))} (skor ${fmt(g.skor_celah??g.skor_potensi,2)}, ${fmt(g.lolos,0)} lolos)`).join(" · ")||"—";
  h+=`<section><h2>Ringkasan celah</h2>
    <p><b>Bahasa:</b> ${top3(d.celah_bahasa||[],g=>g.bahasa)}</p>
    <p><b>Media (platform):</b> ${top3((d.celah_media||{}).platform||[],g=>g.kelompok)}</p>
    <p><b>Format:</b> ${top3((d.celah_media||{}).format||[],g=>g.kelompok)}</p>
    <p><b>Niche:</b> ${top3(rn,g=>g.niche)}</p>
    <p class="mut">Skor = expected median didiskon kepadatan approved/campaign [T]. Sepi + berbayar = celah; sampel kecil tetap tidak andal.</p></section>`;
  h+=`<section><h2>Ranking per niche</h2><p class="mut">Urutan niche menurut skor potensi; klik niche untuk menyaring shortlist. Niche dari kategori/niche papan, sisanya heuristik teks [T].</p>`+
    table([["peringkat","#",r=>fmt(r.peringkat,0)],
      ["niche","Niche",r=>`<a href="#" data-niche="${esc(r.niche)}">${esc(r.niche)}</a>`],
      ["campaign","Campaign",r=>fmt(r.campaign,0)],["lolos","Lolos",r=>fmt(r.lolos,0)],
      ["approved_per_campaign_lolos","Approved/camp",r=>fmt(r.approved_per_campaign_lolos,1)],
      ["creator_per_campaign_lolos","Creator/camp",r=>fmt(r.creator_per_campaign_lolos,1)],
      ["cpm_median_lolos","CPM median $",r=>fmt(r.cpm_median_lolos)],
      ["expected_median_lolos","Expected median $",r=>fmt(r.expected_median_lolos)],
      ["views_to_pay_median_lolos","Views-to-pay median",r=>fmt(r.views_to_pay_median_lolos,0)],
      ["sisa_budget_usd","Sisa budget $",r=>fmt(r.sisa_budget_usd,0)],
      ["skor_potensi","Skor potensi",r=>fmt(r.skor_potensi,3)],
      ["top","Teratas di niche",r=>(r.top||[]).slice(0,3).map(x=>esc(x.nama)).join(" · ")||"—"]],rn)+
    rn.filter(g=>(g.top||[]).length).slice(0,8).map(g=>`<h3>${fmt(g.peringkat,0)}. ${esc(g.niche)} — teratas</h3>`+
      table([["nama","Campaign",r=>`<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.nama)}</a>`],
        ["papan","Papan",r=>esc(r.papan)],["cpm_usd","CPM $",r=>fmt(r.cpm_usd)],
        ["views_to_pay","Views-to-pay",r=>fmt(r.views_to_pay,0)],
        ["expected_usd_per_clip","Expected $/clip",r=>fmt(r.expected_usd_per_clip)],
        ["sisa_budget_usd","Sisa budget $",r=>fmt(r.sisa_budget_usd,0)],
        ["approved_count","Approved",r=>fmt(r.approved_count,0)]],g.top.slice(0,5))).join("")+"</section>";
  h+=`<section><h2>Papan: status &amp; keterbatasan data</h2>`+
    table([["papan","Papan",r=>esc(r.papan)],["status","Status",r=>esc(r.status)],
      ["terambil","Terambil",r=>fmt(r.terambil,0)],["total","Total",r=>fmt(r.total,0)],
      ["lolos","Lolos",r=>fmt(r.lolos,0)],
      ["keterbatasan","Keterbatasan",r=>esc(r.keterbatasan)],
      ["bukti","Bukti/catatan",r=>esc(r.bukti||"—")]],d.papan_info||[])+"</section>";
  h+=`<section><h2>Celah bahasa</h2>${table(celahCols,d.celah_bahasa||[])}</section>`;
  const cm=d.celah_media||{};
  h+=`<section><h2>Celah media</h2>`;
  for(const dim of ["platform","format","kategori","durasi_min"]){
    const rows=(cm[dim]||[]).slice(0,15);
    if(rows.length)h+=`<h3>${esc(dim)}</h3>${table(celahCols,rows)}`;
  }
  if(cm.catatan)h+=`<p class="mut">${esc(cm.catatan)}</p>`;
  h+=`</section>`;
  h+=`<section><h2>Diff vs ${esc(t.dibandingkan_dengan??"—")}</h2>`;
  const diffCols=[["nama","Campaign",r=>`<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.nama)}</a>`],
    ["papan","Papan",r=>esc(r.papan)],["cpm_usd","CPM $",r=>fmt(r.cpm_usd)],
    ["views_to_pay","Views-to-pay",r=>fmt(r.views_to_pay,0)],
    ["expected_usd_per_clip","Expected $",r=>fmt(r.expected_usd_per_clip)],
    ["sisa_budget_usd","Sisa budget $",r=>fmt(r.sisa_budget_usd,0)],
    ["approved_count","Approved",r=>fmt(r.approved_count,0)],
    ["bahasa_terdeteksi","Bahasa",r=>esc(r.bahasa_terdeteksi)]];
  for(const [key,judul] of [["baru","Campaign baru"],["hilang","Hilang"],["budget_menipis","Budget menipis ≥20%"],["celah_mulai_terisi","Celah mulai terisi"],["berubah","Berubah payment/budget"]]){
    const rows=t[key]||[];
    h+=`<h3>${judul} (${rows.length})</h3>`+(rows.length?table(diffCols,rows.slice(0,30)):`<p class="mut">tidak ada</p>`);
  }
  h+=`</section><section><h2>Tren antar-snapshot</h2><div id="tren" class="mut">memuat…</div></section>`;
  h+=`<section><h2>Gugur per sebab</h2>${table([["sebab","Sebab",r=>esc(r[0])],["n","Jumlah",r=>fmt(r[1],0)]],
      Object.entries(d.gugur_per_sebab||{}).sort((a,b)=>b[1]-a[1]))}</section>`;
  app.innerHTML=h;
  loadEarnings(); loadAkun();
  const draw=()=>{
    const q=($("#q").value||"").toLowerCase();
    const fp=$("#f-papan").value,fn=$("#f-niche").value,fb=$("#f-bahasa").value,fm=$("#f-media").value;
    let rows=(d.shortlist||[]).filter(r=>(!q||[r.nama,r.bahasa_terdeteksi,r.format_media,r.kategori_utama,r.niche_utama,r.papan]
      .join(" ").toLowerCase().includes(q))&&(!fp||r.papan===fp)&&(!fn||r.niche_utama===fn)
      &&(!fb||r.bahasa_terdeteksi===fb)&&(!fm||(r.platforms||[]).includes(fm)));
    rows.sort((a,b)=>sortDir*((a[sortKey]??-1)-(b[sortKey]??-1)));
    $("#count").textContent=rows.length+" campaign";
    $("#shortlist").innerHTML=table([
      ["nama","Campaign",r=>`<a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.nama)}</a>`+
        ((r.label||[]).length?` <span class="label">${esc(r.label.join("; "))}</span>`:"")],
      ["papan","Papan",r=>esc(r.papan)],["cpm_usd","CPM $",r=>fmt(r.cpm_usd)],
      ["cpm_asli_rp","CPM asli",r=>r.mata_uang_asli?esc(r.mata_uang_asli)+" "+fmt(r.cpm_asli_rp??r.cpm_asli,0):(r.bayaran_asli?esc(r.bayaran_asli):"—")],
      ["min_payout_usd","Min $",r=>fmt(r.min_payout_usd)],
      ["views_to_pay","Views-to-pay",r=>fmt(r.views_to_pay,0)],
      ["expected_usd_per_clip","Expected $/clip",r=>fmt(r.expected_usd_per_clip)],
      ["sisa_budget_usd","Sisa budget $",r=>fmt(r.sisa_budget_usd,0)],
      ["approved_count","Approved",r=>fmt(r.approved_count,0)],
      ["bahasa_terdeteksi","Bahasa",r=>esc(r.bahasa_terdeteksi)],
      ["niche_utama","Niche",r=>esc(r.niche_utama||"—")],
      ["format_media","Format",r=>esc(r.format_media)]],rows.slice(0,100));
    document.querySelectorAll("#shortlist th").forEach((th,i)=>{
      const keys=["nama","papan","cpm_usd","cpm_asli_rp","min_payout_usd","views_to_pay","expected_usd_per_clip","sisa_budget_usd","approved_count","bahasa_terdeteksi","niche_utama","format_media"];
      th.style.cursor="pointer"; th.title="klik untuk urut";
      th.onclick=()=>{const k=keys[i]; if(sortKey===k)sortDir=-sortDir; else{sortKey=k;sortDir=(k==="views_to_pay"||k==="nama")?1:-1} draw()};
    });
  };
  $("#q").oninput=draw; $("#sort").onchange=e=>{sortKey=e.target.value;sortDir=sortKey==="views_to_pay"?1:-1;draw()};
  for(const id of ["f-papan","f-niche","f-bahasa","f-media"]) $("#"+id).onchange=draw;
  document.querySelectorAll("[data-niche]").forEach(a=>a.onclick=e=>{e.preventDefault();$("#f-niche").value=a.dataset.niche;draw();$("#shortlist").scrollIntoView()});
  draw();
  api("/api/tren").then(rows=>{
    $("#tren").innerHTML=rows.length>1?table([["tanggal","Tanggal",r=>esc(r.tanggal)],
      ["total_unik","Total",r=>fmt(r.total_unik,0)],["lolos","Lolos",r=>fmt(r.lolos,0)],
      ["gugur","Gugur",r=>fmt(r.gugur,0)],["earnings_total_usd","Earnings $",r=>fmt(r.earnings_total_usd)],
      ["akun_total","Akun",r=>fmt(r.akun_total,0)]],rows)
      :`<p class="mut">Baru satu snapshot (${rows.length}). Tren muncul setelah tracking hari berikutnya.</p>`;
  }).catch(e=>{$("#tren").textContent="gagal memuat tren: "+e.message});
}

async function load(tanggal){
  const st=await api("/api/status");
  const sel=$("#tanggal");
  sel.innerHTML=st.snapshots.map(s=>`<option${s===tanggal?" selected":""}>${s}</option>`).join("");
  if(!st.snapshots.length){DATA=null;render();return}
  DATA=await api("/api/data?tanggal="+encodeURIComponent(tanggal||st.latest));
  sel.value=DATA.tanggal; render();
}
async function startHunter(){
  const btn=$("#run"); btn.disabled=true; btn.textContent="Hunter jalan…";
  try{await api("/api/hunter/run",{method:"POST"})}catch(e){}
  const poll=setInterval(async()=>{
    const s=await api("/api/hunter/status").catch(()=>null);
    if(s&&!s.running){clearInterval(poll);btn.disabled=false;btn.textContent="Jalankan Hunter";
      if(s.returncode!==0)alert("Hunter gagal (rc "+s.returncode+").\n"+(s.output_tail||""));
      load();}
  },2000);
}
$("#run").onclick=startHunter;
$("#tanggal").onchange=e=>load(e.target.value);
load().catch(e=>{$("#app").innerHTML="<p>Gagal memuat: "+esc(e.message)+"</p>"});
</script></body></html>
"""


def make_handler(data_dir, ledger_path=None, akun_path=None):
    if ledger_path is None:
        ledger_path = os.path.join(data_dir, "ledger.json")
    if akun_path is None:
        akun_path = os.path.join(data_dir, "akun.json")
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def _send(self, code, body, ctype="application/json; charset=utf-8"):
            raw = body if isinstance(body, bytes) else body.encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _json(self, obj, code=200):
            self._send(code, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            u = urlparse(self.path)
            try:
                if u.path in ("/", "/index.html"):
                    self._send(200, PAGE, "text/html; charset=utf-8")
                elif u.path == "/api/status":
                    snaps = list_snapshots(data_dir)
                    self._json({"snapshots": snaps,
                                "latest": snaps[-1] if snaps else None,
                                "data_dir": os.path.abspath(data_dir),
                                "ledger_path": os.path.abspath(ledger_path),
                                "akun_path": os.path.abspath(akun_path),
                                "hunter": HUNTER})
                elif u.path == "/api/data":
                    snaps = list_snapshots(data_dir)
                    tanggal = (parse_qs(u.query).get("tanggal") or [None])[0]
                    if tanggal is None:
                        tanggal = snaps[-1] if snaps else None
                    if tanggal not in snaps:
                        self._json({"error": "snapshot tidak ditemukan",
                                    "snapshots": snaps}, 404)
                    else:
                        self._json(dashboard_payload(data_dir, tanggal))
                elif u.path == "/api/earnings":
                    self._json(earnings_payload(ledger_path, data_dir))
                elif u.path == "/api/akun":
                    self._json(akun_payload(akun_path, data_dir))
                elif u.path == "/api/tren":
                    self._json(tren_payload(data_dir))
                elif u.path == "/api/hunter/status":
                    self._json(HUNTER)
                else:
                    self._json({"error": "tidak ditemukan"}, 404)
            except Exception as e:
                self._json({"error": str(e)}, 500)

        def do_POST(self):
            # M7 review 29 Des: tolak POST dari Origin/Host asing (CSRF halaman web lain)
            origin = self.headers.get("Origin") or ""
            host = (self.headers.get("Host") or "").split(":")[0]
            origin_host = urlparse(origin).hostname if origin else None
            if host not in ("127.0.0.1", "localhost") or (origin and origin_host not in ("127.0.0.1", "localhost")):
                self._json({"error": "Origin/Host asing ditolak"}, 403); return
            if urlparse(self.path).path == "/api/hunter/run":
                started = run_hunter(data_dir)
                self._json({"started": started, "hunter": HUNTER},
                           202 if started else 409)
            else:
                self._json({"error": "tidak ditemukan"}, 404)
    return Handler


def main(argv=None):
    ap = argparse.ArgumentParser(description="Dashboard portabel Campaign Hunter [T] (server lokal).")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--data-dir", default=os.path.join(REPO, "campaign-hunter"),
                    help="folder snapshot tracking mesin ini (default: <repo>/campaign-hunter)")
    ap.add_argument("--akun", default=None,
                    help="file akun clipper lokal "
                         "(default: <data-dir>/akun.json; tidak ikut repo)")
    ap.add_argument("--ledger", default=None,
                    help="ledger earnings campaign_tracker lokal "
                         "(default: <data-dir>/ledger.json; tidak ikut repo)")
    a = ap.parse_args(argv)
    ledger = a.ledger or os.path.join(a.data_dir, "ledger.json")
    akun = a.akun or os.path.join(a.data_dir, "akun.json")
    server = ThreadingHTTPServer((a.host, a.port), make_handler(a.data_dir, ledger, akun))
    snaps = list_snapshots(a.data_dir)
    print(f"Campaign Hunter dashboard: http://{a.host}:{a.port}")
    print(f"akun lokal: {os.path.abspath(akun)}"
          f"{'' if os.path.isfile(akun) else ' (belum ada — bagian Akun kosong)'}")
    print(f"ledger earnings: {os.path.abspath(ledger)}"
          f"{'' if os.path.isfile(ledger) else ' (belum ada — earnings kosong)'}")
    print(f"data: {os.path.abspath(a.data_dir)} "
          f"({len(snaps)} snapshot{', terakhir ' + snaps[-1] if snaps else ' — kosong, jalankan Hunter dari dashboard'})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
