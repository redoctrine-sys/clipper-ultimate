#!/usr/bin/env python3
"""papan.py — data papan campaign + SATU rumus EV bersih (v0.14.0 [T]). Tanpa jaringan, tanpa akun.

Dipakai campaign_hunter (ranking), campaign_rank (ranking), campaign_rules_check (nama papan, jendela submit), campaign_tracker (jendela submit).
Sumber angka: lapisan/campaign/campaign-rewards.md §1, lapisan/hunter/campaign-hunter.md §1, lapisan/hunter/hunter-sumber-lain.md, lapisan/campaign/aturan-akun-clipper.md. `None` = TIDAK DIKETAHUI:
ditampilkan begitu, tidak pernah diisi tebakan. Semua angka [T]; cek ulang di halaman papan pada hari dipakai.

EV bersih per klip (USD), semua faktor ikut dilaporkan:
  bruto   = min(max(views, views_to_pay) ÷ 1.000 × CPM, cap)  # bersyarat lewat floor (M1)
  EV      = bruto × lewat_floor × approval × geo × budget × (1 − fee) × (1 − relay)
  python3 papan.py             matriks payout
  python3 papan.py --markdown  tabel untuk lapisan/hunter/payout-papan.md (uji menuntut dokumen = keluaran ini)
"""
import re, sys

TAK_TAHU = "tidak diketahui"
# N5 keputusan pemilik 29 Des 2026: "tidak diketahui" deadline/budget = FAIL di gerbang;
# "memang tidak ada" dinyatakan eksplisit dengan nilai khusus ini + bukti di berkas aturan.
TANPA_DEADLINE = "tanpa deadline"
TANPA_BATAS = "tanpa batas"

# v0.34.2: SATU normalisasi nama platform tujuan posting, dipakai posting_gate dan campaign_rules_check.
# Huruf besar/kecil, spasi/garis bawah/strip, dan alias format (reels, shorts) jadi satu nama kanonik,
# supaya ambang dan pencocokan per platform tidak lepas karena ejaan. Nama di luar daftar dikembalikan
# apa adanya (huruf kecil) dengan dikenal=False, dan pemanggil wajib menandainya, bukan diam.
PLATFORM_POSTING = ("tiktok", "instagram", "youtube", "facebook", "threads", "snapchat", "x")
ALIAS_PLATFORM = {"ig": "instagram", "reels": "instagram", "reel": "instagram", "instagram reels": "instagram",
                  "ig reels": "instagram", "instagram reel": "instagram", "shorts": "youtube", "yt": "youtube",
                  "youtube shorts": "youtube", "yt shorts": "youtube", "fb": "facebook", "facebook reels": "facebook",
                  "twitter": "x", "tik tok": "tiktok"}


def normal_platform(nama):
    """-> (nama_kanonik|None, dikenal). None bila kosong/bukan teks."""
    if not isinstance(nama, str) or not nama.strip(): return None, False
    k = " ".join(re.split(r"[\s_-]+", nama.strip().casefold()))
    k = ALIAS_PLATFORM.get(k, k)
    return k, k in PLATFORM_POSTING
def bobot_platform(platforms):
    """-> (bobot, platform_terbaik|None). Campaign diranking dari platform terbaiknya:
    YouTube+TikTok = 1,5 (YouTube), TikTok+Meta = 1,0 (TikTok), Meta saja = 0 (diskip).
    Meta = 0; platform tak dikenal (termasuk "meta"/X) = 0/diskip; daftar kosong = 1,0 netral."""
    terbaik, bobot = None, None
    for p in platforms or []:
        nama, _ = normal_platform(p) if isinstance(p, str) else (None, False)
        if nama is None: continue
        b = BOBOT_PLATFORM.get(nama, 0.0)
        if bobot is None or b > bobot: terbaik, bobot = nama, b
    return (1.0, None) if bobot is None else (bobot, terbaik)


APPROVAL_PEMULA = 0.03      # tengah rentang teramati 2–4% (playbook §2) [T]; ganti dengan approval sendiri begitu ada data
FEE_TAK_TAHU = 0.10         # asumsi [A] saat fee papan tidak diketahui; selalu ditulis di `asumsi`
RELAY_PERSEN = 2.0          # margin relay ±2% [T]
GEO_TAK_TAHU = 0.5          # campaign mensyaratkan % negara, tetapi % akun kita belum terukur [A]
BUDGET_TAK_TAHU = 0.5       # sisa/persentase budget tidak tampil di papan [A]
BUDGET_AMAN, BUDGET_HENTI = 80.0, 98.0   # persen terpakai: ≤80 aman, ≥98 berhenti (playbook §2)
HARI_SETTLE = 7             # hari sampai klip kita dinilai; budget yang habis lebih cepat = peluang turun [T]
SAMPEL_KECIL = 20           # approved < 20: rata-rata views campaign tidak dipakai
BOBOT_PLATFORM = {"youtube": 1.5, "tiktok": 1.0, "instagram": 0.0, "facebook": 0.0, "threads": 0.0}
# Bobot platform perangkingan Hunter (keputusan pemilik 30 Des 2026) [T]: YouTube 1,5x,
# TikTok 1,0x, Meta (IG/Facebook/Threads) 0/diskip. Dasar data akun kita n=2 pasangan klip
# sama (Mumford YT 1.053 vs TikTok 25 views; Mad Honey YT 280 vs TikTok 0) — sampel kecil,
# bobot dikunci konservatif 1,5x bukan rasio mentah; tinjau ulang sesudah >=10 pasangan.
PLATFORM_META = ("instagram", "facebook", "threads")
MEDIAN_VIEWS_EV = 1000      # asumsi median views kita untuk EV; TERPISAH dari ambang saring views-to-pay (gate 2.000) — pelonggaran gate tidak boleh menaikkan EV (review Sonnet 28 Des 2026)
TIER1 = ("US", "GB", "CA", "AU", "NZ")


def _p(fee=None, minimum=None, kyc=None, rel=None, relay=False, submit=None, submit_ket=None, catatan=""):
    return {"fee_persen": fee, "minimum": minimum, "kyc": kyc, "rel": rel, "relay": relay,
            "submit_menit": submit, "submit_ket": submit_ket, "catatan": catatan}


PAPAN = {
    "content-rewards": _p(10, "$1", "mungkin diminta saat payout pertama [T]; nama harus sama", "Whop → bank/PayPal/wallet, Indonesia termasuk", submit=30, submit_ket="±30 menit [T]", catatan="fee: laporan lain 7%; tahan ±7 + 3 hari"),
    "clipster": _p(5, "±$50", None, "transfer IDR menurut sumber [T]", submit=1440, submit_ket="≤24 jam [R]", catatan="engagement min 0,2% [S]"),
    "cliperclip": _p(0, "Rp10rb, lalu Rp50rb", None, "bank/e-wallet Indonesia", catatan="tahan 5 hari"),
    "clippo": _p(13, "Rp100rb", "KTP + selfie [T]", "bank/e-wallet Indonesia", catatan="fee tier 13%→0%, dipakai tier awal; PPh 21 belum dihitung"),
    "ssemble": _p(None, "$10", None, "Stripe, Indonesia didukung", catatan="wajib editor Ssemble; campaign partner mengikuti papan asal"),
    "trybuzzer": _p(20, "Rp50rb", None, "bank/e-wallet Indonesia", catatan="ada fee tarik tambahan, besarnya tidak diketahui; submit lewat Discord"),
    "ayoklip": _p(5, "Rp10rb atau Rp50rb (sumber berbeda)", None, "rekening/e-wallet Indonesia", catatan="bayaran per video, bukan CPM"),
    "viral-app": _p(None, None, None, "Talentir: bank/PayPal/stablecoin", catatan="UGC per video/bulanan"),
    "clipping-net": _p(None, None, None, "PayPal/USDT/USDC"),
    "wefluence": _p(5, "Rp50rb (Rp20rb 30 hari pertama) [T]", None, "bank Indonesia"),
    "vues": _p(None, None, None, "Stripe bank/USDC", catatan="papan tidak memegang dana brand"),
    "game-of-creators": _p(None, "$5", None, "kripto untuk luar India"),
    "clipeamos": _p(0, "$50", None, "transfer/PayPal/USDC"),
    "clippers-flow": _p(7, "$20", None, "Morse/Binance/USDC"),
    "partipost": _p(5, "$5", None, "transfer bank, Indonesia pasar resmi [T]", catatan="per post, bukan CPM"),
    "cliphub": _p(None, None, "nama IBAN harus sama dengan akun", "IBAN/SEPA saja → relay Payoneer", relay=True),
    "vyro": _p(None, None, None, "lewat Whop", catatan="floor ±5.000 views/post"),
    "whop-bounties": _p(None, None, None, "Whop", catatan="bayaran tetap per klip"),
    "konten.com": _p(None, None, None, None, submit=1440, submit_ket="≤24 jam [D]", catatan="tayang ≥5 hari"),
    "ternakklip": _p(), "lynk": _p(catatan="di balik login"),
    "kliply-cz": _p(None, "200 Kč", None, "bank/PayPal"), "clipz-global": _p(), "tikful": _p(), "klip-flix": _p(), "kliply-ru": _p(),
    "phclipper": _p(), "sunaami": _p(), "indclipping": _p(None, "₹500", None, None),
}


def jendela_submit(papan):
    """Menit dari tayang sampai batas submit, atau None bila tidak diketahui."""
    return (PAPAN.get(papan) or {}).get("submit_menit")


# ---------- kata terlarang ----------
def kena_terlarang(teks, kata):
    """Kata terlarang yang muncul. `young adult` (genre) dan `Judith` bukan pelanggaran; kata lain tetap substring (konservatif)."""
    t = re.sub(r"\b(?:young|new)[\s-]+adults?\b", " ", str(teks).casefold())
    utuh = {"adult": r"(?<!\w)adults?(?!\w)", "judi": r"(?<!\w)judi(?!\w)"}
    return [w for w in kata if (re.search(utuh[w], t) if w in utuh else w in t)]


# ---------- syarat geo ----------
# US/UK harus huruf besar ("follow us" bukan negara); nama lain tak peduli huruf besar.
_NEGARA = {"US": r"U\.?S\.?A?|(?i:united states|american?)", "GB": r"U\.?K|(?i:united kingdom|britain|british)", "CA": r"(?i:canad(?:a|ian))",
           "AU": r"(?i:australian?)", "DE": r"(?i:germany?)", "NL": r"(?i:netherlands|dutch)", "ES": r"(?i:spain)", "FR": r"(?i:france|french)"}


def geo_dari_teks(teks):
    """Syarat '% views dari negara X' di teks brief -> {negara, min_persen} | None. Heuristik [T]: hanya pola 'NN% ... negara' dalam satu frasa. Langkah 8: hasil tebakan teks ini hanya label [T] belum dikonfirmasi — tidak mengurangi EV; penalti EV hanya dari geo_dari_aturan (geo_rules resmi papan)."""
    hasil = []
    for m in re.finditer(r"(\d{1,3})\s?%\s?\+?((?:[^.;\n%]|\.(?=\w)){0,60})", str(teks)):
        n, ekor = int(m.group(1)), m.group(2)
        if not 0 < n <= 100 or not re.search(r"view|audience|traffic|follower", ekor, re.I): continue
        neg = list(TIER1) if re.search(r"tier[\s-]?(?:1|one)\b", ekor, re.I) else [k for k, p in _NEGARA.items() if re.search(rf"(?<!\w)(?:{p})(?!\w)", ekor)]
        if neg: hasil.append({"negara": neg, "min_persen": n})
    return max(hasil, key=lambda g: g["min_persen"]) if hasil else None


def geo_dari_aturan(rules):
    """geo_rules Clipster (daftar {label, countries, operator, threshold}) -> syarat MINIMUM terberat | None. Batas maksimum (lte) diabaikan."""
    hasil = []
    for g in rules if isinstance(rules, list) else []:
        if not isinstance(g, dict) or re.search(r"lt|<|max|less", str(g.get("operator") or "").casefold()): continue
        try: n = float(g.get("threshold"))
        except (TypeError, ValueError): continue
        if n > 0: hasil.append({"negara": [str(x).upper() for x in g.get("countries") or []] or [str(g.get("label"))], "min_persen": n})
    return max(hasil, key=lambda g: g["min_persen"]) if hasil else None


# ---------- EV ----------
def _n(x): return isinstance(x, (int, float)) and not isinstance(x, bool)


def faktor_geo(geo, geo_akun):
    """(faktor, asumsi|None). geo_akun = {"US": 45.0, ...} persen views akun kita per negara."""
    if not geo: return 1.0, None
    kenal = [geo_akun[k] for k in geo["negara"] if k in (geo_akun or {})]
    label = f"{geo['min_persen']:g}% {'/'.join(geo['negara'])}"
    if not kenal: return GEO_TAK_TAHU, f"syarat geo {label}, % akun belum terukur (dipakai {GEO_TAK_TAHU:g})"
    return (1.0 if sum(kenal) >= geo["min_persen"] else 0.0), None  # M2: di bawah syarat = FAIL, bayaran 0


def faktor_budget(terpakai_persen=None, hari_sisa=None):
    """Peluang budget masih ada saat klip dinilai: 1 sampai 80% terpakai, turun lurus ke 0 di 98%; dibatasi hari_sisa ÷ HARI_SETTLE."""
    f, asumsi = [], None
    if _n(terpakai_persen): f.append(max(0.0, min(1.0, (BUDGET_HENTI - terpakai_persen) / (BUDGET_HENTI - BUDGET_AMAN))))
    if _n(hari_sisa): f.append(max(0.0, min(1.0, hari_sisa / HARI_SETTLE)))
    if not f: f, asumsi = [BUDGET_TAK_TAHU], f"persentase budget terpakai tidak diketahui (dipakai {BUDGET_TAK_TAHU:g})"
    return min(f), asumsi


def ev_bersih(papan, cpm, views_to_pay, cap=None, rata_views=None, approved=None, approval=None,
              geo=None, geo_akun=None, terpakai_persen=None, hari_sisa=None, views_median_ev=None):
    """-> {"ev_usd": angka|None, "faktor": {...}, "asumsi": [...]}. CPM/floor tidak diketahui -> None, bukan 0.
    Median EV = views_median_ev (bawaan MEDIAN_VIEWS_EV=1000), BUKAN ambang saring views-to-pay.
    views_realistis di hunter/rank = ambang saring (gate); nama itu tidak dipakai di sini (M8/lainnya)."""
    median = views_median_ev if views_median_ev is not None else MEDIAN_VIEWS_EV
    if not (_n(cpm) and cpm > 0 and _n(views_to_pay) and _n(median) and median > 0):
        return {"ev_usd": None, "faktor": None, "asumsi": ["CPM atau views-to-pay tidak diketahui: EV tidak dihitung"]}
    a = []
    if _n(rata_views) and _n(approved) and approved >= SAMPEL_KECIL:
        views = min(rata_views, median * 4)  # M3 [T]: rata-rata didominasi juara dibatasi median kita x4
        if views < rata_views: a.append(f"rata-rata views campaign {rata_views:.0f} dibatasi median EV x4 = {views:.0f}")
    else:
        views = median; a.append(f"rata-rata views campaign tidak andal/tidak ada: dipakai median views EV kita {median:.0f} (terpisah dari ambang saring)")
    bruto = max(views, views_to_pay) / 1000 * cpm  # M1: bayaran bersyarat lewat floor, dikali peluang lewat_floor
    if _n(cap) and cap > 0: bruto = min(bruto, cap)
    else: a.append("cap payout tidak diketahui")
    floor = 1 / (1 + views_to_pay / median)   # [T] median kita = views_median_ev, ekor panjang: floor = median -> 50%
    if approval is None: approval = APPROVAL_PEMULA; a.append(f"approval pemula {APPROVAL_PEMULA:.0%}")
    info = PAPAN.get(papan) or _p(); fee = info["fee_persen"]
    if fee is None: a.append(f"fee papan tidak diketahui (dipakai {FEE_TAK_TAHU:.0%})")
    fee = FEE_TAK_TAHU if fee is None else fee / 100
    relay = RELAY_PERSEN / 100 if info["relay"] else 0.0
    g, ag = faktor_geo(geo, geo_akun); b, ab = faktor_budget(terpakai_persen, hari_sisa); a += [x for x in (ag, ab) if x]
    f = {"views": round(views), "bruto_usd": round(bruto, 4), "lewat_floor": round(floor, 3), "approval": approval, "geo": round(g, 3),
         "budget": round(b, 3), "fee": round(fee, 4), "relay": relay}
    return {"ev_usd": round(bruto * floor * approval * g * b * (1 - fee) * (1 - relay), 4), "faktor": f, "asumsi": a}


def teks_faktor(f):
    """Satu baris yang bisa dihitung ulang dengan tangan."""
    if not f: return "tidak dihitung"
    return (f"${f['bruto_usd']:g} ({f['views']} views) × floor {f['lewat_floor']:g} × approval {f['approval']:g} × geo {f['geo']:g} × budget {f['budget']:g}"
            f" × fee {1 - f['fee']:g}" + (f" × relay {1 - f['relay']:g}" if f["relay"] else ""))


def baca_geo_akun(daftar):
    """['US=45', 'GB=10'] -> {"US": 45.0, "GB": 10.0}."""
    out = {}
    for x in daftar or []:
        m = re.fullmatch(r"([A-Za-z]{2})=(\d+(?:\.\d+)?)", x.strip())
        if not m or not 0 <= float(m.group(2)) <= 100: raise ValueError(f"geo akun harus KODE=PERSEN (mis. US=45), dapat {x!r}")
        out[m.group(1).upper()] = float(m.group(2))
    return out


def matriks():
    t = lambda x: TAK_TAHU if x is None else str(x)
    return [(k, TAK_TAHU if v["fee_persen"] is None else f"{v['fee_persen']}%", t(v["minimum"]), t(v["kyc"]), t(v["rel"]),
             f"ya, ±{RELAY_PERSEN:g}% [T]" if v["relay"] else (TAK_TAHU if v["rel"] is None else "tidak"), t(v["submit_ket"]), v["catatan"] or "—") for k, v in PAPAN.items()]


def markdown_matriks():
    return "\n".join(["| Papan | Fee | Minimum tarik | KYC / nama | Jalur cair | Relay | Jendela submit | Catatan |", "|---|---|---|---|---|---|---|---|"] +
                     ["| " + " | ".join(r) + " |" for r in matriks()])


if __name__ == "__main__":
    if "--markdown" in sys.argv: print(markdown_matriks())
    else:
        for r in matriks(): print(f"{r[0]:17} fee {r[1]:16} min {r[2]:36} relay {r[5]:16} submit {r[6]}")
