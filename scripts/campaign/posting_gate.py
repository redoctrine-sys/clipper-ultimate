#!/usr/bin/env python3
"""posting_gate.py — gerbang posting tunggal ditegakkan mesin (T4 review 29 Des 2026).

Formulir JSON per klip × per platform (templates/gerbang-posting.example.json), 8 butir
templates/posting-checklist.md. Fail-closed: butir/bukti kosong, sha256 beda, caption tidak
persis, hashtag bukan 4–5 / ada #fyp/#viral / wajib brief hilang, angka ffprobe butir 4 tidak
cocok file, kanal empat jalur belum_dinilai/tahan/skor<60 = TAHAN (exit 1).
N2 lanjutan 29 Des: formulir tidak menilai dirinya sendiri — bukti butir wajib angka/detik/
kutipan (klaim "sudah dicek" ditolak), vektor+skor kanal dicocokkan ke kanal_lengkap/
kanal_gagal PASS di laporan QC (--qc), hashtag wajib juga dari berkas aturan (--rules:
caption_must + text_must berawalan #; hashtag_jumlah_brief mengalahkan hitungan 4–5),
ambang bitrate minimum per platform di kode (formulir hanya boleh menaikkan), dan
platform formulir wajib ada serta sama dengan --platform.
v0.34.3 (IG kelupaan 29 Des 2026, delegasi hanya TikTok): formulir wajib memuat
platform_demand_brief = SEMUA platform yang dituntut brief untuk klip itu (TikTok ya
TikTok, Instagram ya IG); demand tidak boleh menyusut dari platforms berkas aturan.
Batch hanya boleh ditutup sesudah --kelengkapan membuktikan satu formulir per platform
demand (tidak ada yang hilang, tidak ganda, sha+demand sama antar formulir).
v0.34.4 anti-ban + anti-lupa (IG @richyclipster disabled permanen 29 Des 2026 sesudah
9 reel burst ±15 menit via Business Suite; pemilik: "Kamu kularang posting mulai
sekarang"): status posting DEFAULT TAHAN — formulir wajib izin_pemilik bernama
bertanggal per batch+platform; rate limit mesin dari ledger timestamp posting lokal
(jeda/maks per jam/maks per hari ramp akun baru, ambang [T] bukan angka resmi
platform); delegasi posting digenerate dari formulir (--buat-delegasi) dan dicocokkan
mesin (caption/official sound/platform beda = FAIL); peringatan platform di ledger
(processing gagal/review/CAPTCHA/suspended/disabled) sesudah izin = batch berhenti,
lanjut wajib izin pemilik baru. Tanpa izin/ledger/delegasi = FAIL.
v0.34.7 ramp dicabut (perintah pemilik 30 Des 2026: "Gapapa 5 post perhari"):
plafon maks 5 post/hari TOTAL lintas platform/akun dari ledger, tanpa ramp umur
akun; jeda minimum 30 menit + maks 2/jam akun+platform sama dan stop-on-warning
tetap. Antrean berjeda 90 menit hari itu adalah jadwal batch, bukan ambang mesin.
v0.34.10 plafon per platform (perintah pemilik 30 Des 2026 malam: "Gapapa 10.
Anggap 2 platform ini adalah perankingan berbeda aja. Jadi sort by platform"):
maks 5 post/hari PER PLATFORM, total maks 10/hari (YouTube 5 + TikTok 5);
jeda minimum 30 menit + maks 2/jam akun+platform sama, stop-on-warning, dan
skip Meta tetap.
v0.34.5 checklist brief mendetail (perintah pemilik): brief LENGKAP wajib tersimpan
di workspace (brief_path + brief_sha256 dicocokkan berkas --brief), checklist per
butir brief wajib sebelum produksi/delegasi — kategori platform_demand (satu butir
per platform demand, termasuk YouTube/Facebook bila dituntut), lane, durasi, sumber,
teks, official_sound, caption_hashtag_tag, geo_engagement, larangan, submit — tiap
butir tuntutan brief + vonis + bukti audit file final; kosong/belum terbukti = TAHAN.
Delegasi memuat checklist itu; delegasi tanpa checklist brief tidak sah.
v0.34.14 owner-skip Meta (perbaikan konflik checklist vs keputusan pemilik
29 Des 2026 "skip campaign dari meta"): platform_demand_brief tetap memuat
SEMUA demand brief apa adanya, tetapi platform Meta (Instagram/Facebook/
Threads) boleh ditutup dengan owner_skip_platform eksplisit {platform, nama,
waktu, alasan/kutipan} — tanpa formulir/delegasi/link platform itu, dan
kelengkapan batch menghitung demand dikurangi owner-skip. Owner-skip hanya
untuk Meta, wajib sama di semua formulir klip, butir checklist platform itu
wajib tidak_berlaku beralasan owner-skip (bukan diam-diam hilang, bukan
lolos). Sebaliknya formulir posting platform Meta hanya sah bila
meta_dibuka_pemilik {nama, waktu, platform, kutipan} membuktikan pemilik
membalikkan keputusan skip Meta untuk platform itu; izin posting biasa
tidak cukup.
  python3 posting_gate.py --gerbang gerbang-posting-instagram.json --video final.mp4 \\
      --caption caption.txt --platform instagram --qc qc_report.json --rules campaign-rules.json
"""
import argparse, copy, datetime, hashlib, json, os, re, subprocess, sys
from papan import normal_platform, PLATFORM_POSTING  # v0.34.2: satu normalisasi platform bersama

KANAL = ("naskah", "audio", "visual", "gabungan")
HASHTAG = re.compile(r"#[\w]+", re.UNICODE)
BITRATE_MIN_KBPS = {"instagram": 6000}  # [T] T6/N2; Langkah 4 uji unggah nyata tertunda, angka belum dikunci hasil Reel
# v0.34.4 rate limit anti-burst [T]: ambang kehati-hatian kita, BUKAN angka resmi platform mana pun.
JEDA_MIN_MENIT = 30          # [T] jeda minimum antarpost akun+platform sama (tidak dilonggarkan)
MAKS_PER_JAM = 2             # [T] maks post akun+platform sama dalam jendela 60 menit
MAKS_PER_HARI_PER_PLATFORM = 5  # perintah pemilik 30 Des 2026 malam: maks 5 post/hari PER PLATFORM
MAKS_PER_HARI_TOTAL = 10        # total maks 10/hari (YouTube 5 + TikTok 5), tanpa ramp umur akun
STATUS_POSTING = {"terposting", "terjadwal", "processing", "published", "scheduled"}
STATUS_PERINGATAN = {"processing_gagal", "review", "captcha", "suspended", "disabled",
                     "peringatan", "under_review", "content_review"}
PLATFORM_META = {"instagram", "facebook", "threads"}  # owner-skip bawaan pemilik 29 Des 2026
MODE_SOUND = {"official_terdengar", "official_dimute_audio_klip", "tanpa_official_brief"}
KATEGORI_CHECKLIST_BRIEF = ("platform_demand", "lane", "durasi", "sumber", "teks", "official_sound",
                            "caption_hashtag_tag", "geo_engagement", "larangan", "submit")

def _num(x): return isinstance(x, (int, float)) and not isinstance(x, bool)

# Bukti sah (N2 butir 1, dipakai juga ack manual Langkah 7): wajib detik, angka
# dengan satuan, kutipan teks, atau URL https. Frasa klaim saja tidak cukup.
_BUKTI_POLOS = (
    r"https://\S+",
    r"[\"“][^\"”]{2,}[\"”]",
    r"\b\d{1,2}:\d{2}(?::\d{2})?\b",
    r"\d+(?:[.,]\d+)?\s*(?:(?:dtk|detik|frame|fps|kbps|mbps|px|views?|kata|butir|skor|menit|jam)\b|%)",  # v0.34.2: % tanpa \b (\b sesudah % tak pernah cocok di akhir teks/sebelum spasi)
    r"\b(?:frame|detik|dtk|skor\w*|butir)\s*\d+(?:[.,]\d+)?",
    r"\d+\s*[x×]\s*\d+",
    r"\d+\s*(?:/|dari)\s*\d+",
)
BUKTI_SAH_RE = re.compile("|".join(_BUKTI_POLOS), re.IGNORECASE)

def bukti_sah(bukti):
    """True bila bukti memuat angka/detik/kutipan/URL, bukan hanya klaim.
    BATAS (v0.34.2): ini cek BENTUK, bukan kebenaran. "ok 3 detik" atau "sudah dicek 0:03" lolos
    karena memuat angka bersatuan/detik; mesin tidak bisa tahu angkanya benar. Daftar frasa terlarang
    sengaja tidak ditambah (mudah diakali dan menolak bukti sah). Kebenaran bukti = tanggung jawab
    pengisi + G-HUMAN."""
    return isinstance(bukti, str) and len(bukti.strip()) >= 8 and bool(BUKTI_SAH_RE.search(bukti))

def probe_video(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height,r_frame_rate,bit_rate:format=bit_rate",
                        "-of", "json", path], capture_output=True, text=True, timeout=60)
    d = json.loads(p.stdout); st = (d.get("streams") or [{}])[0]
    fps = st.get("r_frame_rate", "0/1")
    try:
        a, b = fps.split("/"); fps = float(a) / float(b) if float(b) else 0.0
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    br = st.get("bit_rate") or (d.get("format") or {}).get("bit_rate")
    return {"lebar": st.get("width"), "tinggi": st.get("height"), "fps": round(fps, 3),
            "bitrate_kbps": round(int(br) / 1000) if br else None}

def sha256_berkas(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def _jumlah_hashtag_sah(rules):
    """(min, maks) hashtag dari hashtag_jumlah_brief aturan, atau (4, 5) bawaan.
    Bentuk sah: angka bulat (persis), [min, maks], atau {"min":..,"maks":..}. Salah bentuk -> None."""
    v = (rules or {}).get("hashtag_jumlah_brief")
    if v is None:
        return 4, 5
    if isinstance(v, int) and not isinstance(v, bool) and v >= 0:
        return v, v
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, int) and not isinstance(x, bool) for x in v) \
            and 0 <= v[0] <= v[1]:
        return v[0], v[1]
    if isinstance(v, dict) and isinstance(v.get("min"), int) and isinstance(v.get("maks"), int) \
            and 0 <= v["min"] <= v["maks"]:
        return v["min"], v["maks"]
    return None

def _cek_kanal_qc(g, qc, qc_dikecualikan, add):
    """Vektor+skor kanal formulir harus sama dengan laporan QC (N2 butir 2)."""
    if qc is None:
        if not qc_dikecualikan:
            add("FAIL", "kanal_qc", "laporan QC tidak diberikan: vektor kanal formulir tidak bisa dicocokkan (beri --qc qc_report.json)")
        return
    cek = qc.get("cek") if isinstance(qc, dict) else None
    entri = {c.get("id"): c for c in cek if isinstance(c, dict)} if isinstance(cek, list) else {}
    buruk = [f"{cid}={entri[cid].get('status')}" if cid in entri else f"{cid} tidak ada"
             for cid in ("kanal_lengkap", "kanal_gagal")
             if (entri.get(cid) or {}).get("status") != "PASS"]
    if buruk:
        add("FAIL", "kanal_qc", "cek kanal laporan QC belum PASS: " + ", ".join(buruk) + " (ulangi qc_all sampai empat jalur dinilai)")
        return
    bukti = (entri["kanal_lengkap"].get("bukti") or {})
    vektor, skor_qc = bukti.get("vektor"), bukti.get("skor_kanal")
    if not isinstance(vektor, dict) or not isinstance(skor_qc, dict):
        add("FAIL", "kanal_qc", "laporan QC tanpa vektor/skor kanal (versi lama): ulangi qc_all pada file final")
        return
    kanal = g.get("kanal") if isinstance(g.get("kanal"), dict) else {}
    beda = []
    for nama in KANAL:
        e = kanal.get(nama) if isinstance(kanal.get(nama), dict) else {}
        if e.get("vonis") != vektor.get(nama):
            beda.append(f"{nama} vonis formulir {e.get('vonis')!r} != QC {vektor.get(nama)!r}")
        sf, sq = e.get("skor"), skor_qc.get(nama)
        if _num(sf) or _num(sq):
            if not (_num(sf) and _num(sq) and sf == sq):
                beda.append(f"{nama} skor formulir {sf!r} != QC {sq!r}")
    if beda:
        add("FAIL", "kanal_qc", "kanal formulir beda dari laporan QC: " + "; ".join(beda))
    else:
        add("PASS", "kanal_qc", "vektor+skor kanal cocok laporan QC (kanal_lengkap/kanal_gagal PASS)")

def _demand_platform(g):
    """Set platform demand brief ternormalkan, atau None bila field hilang/salah bentuk."""
    v = g.get("platform_demand_brief") if isinstance(g, dict) else None
    if not isinstance(v, list) or not v:
        return None
    out = set()
    for x in v:
        n, _ = normal_platform(x)
        if n is None:
            return None
        out.add(n)
    return out

def _owner_skip_platform(g):
    """(set platform owner-skip, daftar masalah, entri ternormalkan).
    Field boleh absen/kosong; bila ada wajib daftar entri Meta eksplisit
    {platform, nama, waktu ISO berzona, alasan atau kutipan}."""
    v = g.get("owner_skip_platform") if isinstance(g, dict) else None
    if v is None:
        return set(), [], []
    if not isinstance(v, list):
        return set(), ["owner_skip_platform wajib daftar entri {platform, nama, waktu, alasan}"], []
    out, masalah, entri = set(), [], []
    for i, e in enumerate(v):
        if not isinstance(e, dict):
            masalah.append(f"owner_skip_platform[{i}] rusak"); continue
        plat, _ = normal_platform(e.get("platform"))
        if plat is None:
            masalah.append(f"owner_skip_platform[{i}] platform tidak dikenal"); continue
        if plat not in PLATFORM_META:
            masalah.append(f"owner-skip {plat} ditolak: jalur owner-skip hanya platform Meta "
                           f"{sorted(PLATFORM_META)} (demand non-Meta tidak boleh menyusut)")
            continue
        if plat in out:
            masalah.append(f"owner-skip {plat} ganda"); continue
        if not (isinstance(e.get("nama"), str) and e["nama"].strip()):
            masalah.append(f"owner-skip {plat} tanpa nama pemilik")
        if _parse_waktu(e.get("waktu")) is None:
            masalah.append(f"owner-skip {plat} waktu bukan ISO berzona waktu")
        if not any(isinstance(e.get(k), str) and e[k].strip() for k in ("alasan", "kutipan")):
            masalah.append(f"owner-skip {plat} tanpa alasan/kutipan pemilik")
        out.add(plat)
        entri.append({"platform": plat, "nama": e.get("nama"), "waktu": e.get("waktu"),
                      "alasan": e.get("alasan"), "kutipan": e.get("kutipan")})
    return out, masalah, entri

def _meta_dibuka_platform(g):
    """Set platform Meta yang dibuka eksplisit pemilik, atau None bila catatan tidak sah."""
    v = g.get("meta_dibuka_pemilik") if isinstance(g, dict) else None
    if not isinstance(v, dict):
        return None
    if not (isinstance(v.get("nama"), str) and v["nama"].strip()):
        return None
    if _parse_waktu(v.get("waktu")) is None:
        return None
    if not (isinstance(v.get("kutipan"), str) and v["kutipan"].strip()):
        return None
    plats = {normal_platform(x)[0] for x in (v.get("platform") or [])} - {None}
    return plats & PLATFORM_META

def _parse_waktu(v):
    """ISO datetime berzona waktu -> datetime aware, selain itu None."""
    if not isinstance(v, str) or not v.strip():
        return None
    try:
        d = datetime.datetime.fromisoformat(v.strip().replace("Z", "+00:00"))
    except ValueError:
        return None
    return d if d.tzinfo is not None else None

def _parse_tanggal(v):
    if not isinstance(v, str):
        return None
    try:
        return datetime.date.fromisoformat(v.strip()[:10])
    except ValueError:
        return None

def buat_delegasi(g):
    """Delegasi posting DIGENERATE dari formulir gerbang (v0.34.4), bukan teks bebas.
    Caption/official sound/platform/batch/sha disalin persis; pelaksana tidak mengarang."""
    g = g if isinstance(g, dict) else {}
    plat, _ = normal_platform(g.get("platform"))
    demand = [normal_platform(x)[0] for x in (g.get("platform_demand_brief") or [])]
    sound = copy.deepcopy(g.get("official_sound")) if isinstance(g.get("official_sound"), dict) else {}
    izin = g.get("izin_pemilik") if isinstance(g.get("izin_pemilik"), dict) else {}
    akun = g.get("akun") if isinstance(g.get("akun"), dict) else {}
    return {
        "jenis": "delegasi_posting_dari_gerbang",
        "batch_id": g.get("batch_id"),
        "platform": plat,
        "platform_demand_brief": [x for x in demand if x],
        "owner_skip_platform": _owner_skip_platform(g)[2],
        "akun": akun.get("handle"),
        "video_sha256": g.get("video_sha256"),
        "caption": g.get("caption"),
        "official_sound": sound,
        "waktu_rencana_posting": g.get("waktu_rencana_posting"),
        "izin_pemilik": {"nama": izin.get("nama"), "waktu": izin.get("waktu"), "batch": izin.get("batch")},
        "checklist_brief": copy.deepcopy(g.get("checklist_brief")) if isinstance(g.get("checklist_brief"), dict) else None,
        "instruksi": (
            f"Post HANYA ke {plat} akun {akun.get('handle')} pada {g.get('waktu_rencana_posting')}. "
            f"Caption persis: {g.get('caption')!r}. Official sound persis: {sound.get('nama')!r} "
            f"oleh {sound.get('artis')!r}, mode {sound.get('mode')!r}"
            + (f", url {sound.get('url')}" if sound.get("url") else "") +
            ". Platform demand brief batch ini: " + ", ".join(x for x in demand if x) +
            (". Owner-skip Meta (DILARANG posting, sudah dicatat pemilik): " +
             ", ".join(e["platform"] for e in _owner_skip_platform(g)[2]) if _owner_skip_platform(g)[2] else "") +
            ". Checklist brief mendetail terlampir di delegasi ini (checklist_brief): kerjakan/audit tiap butirnya, "
            "butir kosong/belum terbukti = berhenti. DILARANG mengganti caption/sound/platform, DILARANG posting platform lain dari delegasi ini, "
            "DILARANG burst: satu post lalu berhenti. Peringatan platform apa pun "
            "(processing gagal/review/CAPTCHA/suspended) = STOP batch, catat di ledger, lapor; "
            "lanjut hanya dengan izin pemilik baru."),
    }

def _cek_izin_sound_delegasi(g, plat_form, add, delegasi):
    """Izin pemilik (default TAHAN) + official sound terstruktur + delegasi cocok formulir.
    -> waktu_izin (datetime|None)"""
    rencana = _parse_waktu(g.get("waktu_rencana_posting"))
    if rencana is None:
        add("FAIL", "waktu_rencana_posting", "wajib ISO berzona waktu (mis. 2026-12-30T10:00:00+07:00) untuk rate limit")
    izin = g.get("izin_pemilik") if isinstance(g.get("izin_pemilik"), dict) else None
    waktu_izin = _parse_waktu(izin.get("waktu")) if izin else None
    if not izin:
        add("FAIL", "izin_pemilik", "status posting DEFAULT TAHAN/dilarang: wajib izin_pemilik bernama bertanggal per batch+platform")
    else:
        masalah = []
        if not (isinstance(izin.get("nama"), str) and izin["nama"].strip()):
            masalah.append("nama pemilik kosong")
        if waktu_izin is None:
            masalah.append("waktu izin bukan ISO berzona waktu")
        if not g.get("batch_id") or izin.get("batch") != g.get("batch_id"):
            masalah.append(f"batch izin {izin.get('batch')!r} != batch_id formulir {g.get('batch_id')!r}")
        plat_izin = {normal_platform(x)[0] for x in (izin.get("platform") or [])} - {None}
        if plat_form and plat_form not in plat_izin:
            masalah.append(f"izin platform {sorted(plat_izin)} tidak memuat {plat_form}")
        if waktu_izin and rencana and waktu_izin > rencana:
            masalah.append("izin diberikan sesudah waktu rencana posting")
        if masalah:
            add("FAIL", "izin_pemilik", "; ".join(masalah))
        else:
            add("PASS", "izin_pemilik", f"{izin['nama'].strip()} {izin['waktu']} batch {izin['batch']} platform {sorted(plat_izin)}")
    sound = g.get("official_sound") if isinstance(g.get("official_sound"), dict) else None
    if not sound:
        add("FAIL", "official_sound", "wajib terstruktur {nama, artis, mode, url}: delegasi tidak boleh menebak sound")
    elif sound.get("mode") not in MODE_SOUND:
        add("FAIL", "official_sound", f"mode {sound.get('mode')!r} tidak dikenal {sorted(MODE_SOUND)}")
    elif sound["mode"] == "tanpa_official_brief" and not (isinstance(sound.get("alasan"), str) and sound["alasan"].strip()):
        add("FAIL", "official_sound", "mode tanpa_official_brief wajib alasan brief eksplisit")
    elif sound["mode"] != "tanpa_official_brief" and not (isinstance(sound.get("nama"), str) and sound["nama"].strip()):
        add("FAIL", "official_sound", "nama official sound kosong")
    else:
        add("PASS", "official_sound", f"{sound.get('nama')!r} mode {sound['mode']}")
    if not isinstance(delegasi, dict):
        add("FAIL", "delegasi", "delegasi wajib digenerate dari formulir (--buat-delegasi); teks bebas = DILARANG POSTING")
    else:
        mau = buat_delegasi(g)
        beda = []
        for kunci in ("batch_id", "platform", "akun", "video_sha256", "caption", "waktu_rencana_posting"):
            if delegasi.get(kunci) != mau[kunci]:
                beda.append(f"{kunci} delegasi {delegasi.get(kunci)!r} != formulir {mau[kunci]!r}")
        if {normal_platform(x)[0] for x in (delegasi.get("platform_demand_brief") or [])} != set(mau["platform_demand_brief"]):
            beda.append("platform_demand_brief delegasi beda dari formulir")
        if delegasi.get("owner_skip_platform") != mau["owner_skip_platform"]:
            beda.append("owner_skip_platform delegasi beda/menyusut dari formulir")
        ds = delegasi.get("official_sound") if isinstance(delegasi.get("official_sound"), dict) else {}
        for kunci in ("nama", "artis", "mode", "url"):
            if ds.get(kunci) != mau["official_sound"].get(kunci):
                beda.append(f"official_sound.{kunci} delegasi {ds.get(kunci)!r} != formulir {mau['official_sound'].get(kunci)!r}")
        if delegasi.get("checklist_brief") != mau["checklist_brief"]:
            beda.append("checklist_brief delegasi beda/menyusut dari formulir (delegasi tanpa checklist brief tidak sah)")
        if beda:
            add("FAIL", "delegasi", "; ".join(beda))
        else:
            add("PASS", "delegasi", "caption/sound/platform/batch/sha persis formulir gerbang")
    return waktu_izin, rencana

def _cek_rate_stop(g, plat_form, add, ledger_posting, waktu_izin, rencana):
    """Rate limit [T] + stop condition dari ledger timestamp posting lokal (v0.34.4)."""
    if ledger_posting is None:
        add("FAIL", "rate_limit", "ledger timestamp posting lokal wajib (--ledger-posting): tanpa ledger burst tidak terbukti aman")
        add("FAIL", "stop_condition", "ledger tidak ada: peringatan platform tidak bisa dicek")
        return
    entri = ledger_posting
    if isinstance(entri, dict):
        entri = entri.get("posting") or entri.get("entri") or entri.get("klip")
    if not isinstance(entri, list):
        add("FAIL", "rate_limit", "ledger posting harus daftar entri {platform, akun, waktu, status}")
        add("FAIL", "stop_condition", "ledger posting rusak")
        return
    akun = g.get("akun") if isinstance(g.get("akun"), dict) else {}
    handle = akun.get("handle").strip().casefold() if isinstance(akun.get("handle"), str) else None
    lahir = _parse_tanggal(akun.get("tanggal_dibuat"))
    if not handle or lahir is None:
        add("FAIL", "rate_limit", "formulir wajib akun {handle, tanggal_dibuat} untuk rate limit + stop condition")
        return
    if rencana is None:
        add("FAIL", "rate_limit", "waktu_rencana_posting tidak sah: rate limit tidak bisa dihitung")
        return
    umur = (rencana.date() - lahir).days
    if umur < 0:
        add("FAIL", "rate_limit", "tanggal_dibuat akun sesudah waktu rencana posting")
        return
    sama, semua_posting, platform_sama, rusak, peringatan = [], [], [], 0, []
    for e in entri:
        if not isinstance(e, dict):
            rusak += 1; continue
        plat_e, _ = normal_platform(e.get("platform"))
        akun_e = e.get("akun").strip().casefold() if isinstance(e.get("akun"), str) else None
        waktu_e = _parse_waktu(e.get("waktu"))
        status = str(e.get("status") or "").strip().casefold().replace(" ", "_").replace("-", "_")
        if plat_e is None or not akun_e or waktu_e is None or not status:
            rusak += 1; continue
        if status in STATUS_POSTING:
            semua_posting.append(waktu_e)  # plafon total 10/hari
            if plat_e == plat_form:
                platform_sama.append(waktu_e)  # plafon 5/hari per platform (lintas akun)
        if plat_e != plat_form or akun_e != handle:
            continue
        if status in STATUS_PERINGATAN:
            peringatan.append((waktu_e, status))
        elif status in STATUS_POSTING:
            sama.append(waktu_e)
    if rusak:
        add("FAIL", "rate_limit", f"{rusak} entri ledger rusak/tidak lengkap: fail-closed")
        return
    masalah = []
    if sama:
        jeda = min(abs((rencana - t).total_seconds()) / 60 for t in sama)
        if jeda < JEDA_MIN_MENIT:
            masalah.append(f"jeda {jeda:.0f} menit < minimum {JEDA_MIN_MENIT} menit [T] dari post akun+platform sama")
    sejam = sum(1 for t in sama if abs((rencana - t).total_seconds()) < 3600)
    if sejam >= MAKS_PER_JAM:
        masalah.append(f"{sejam} post dalam jendela 60 menit, maks {MAKS_PER_JAM} [T] (burst ditolak)")
    hari_ini = sum(1 for t in semua_posting if t.astimezone(rencana.tzinfo).date() == rencana.date())
    hari_ini_platform = sum(1 for t in platform_sama if t.astimezone(rencana.tzinfo).date() == rencana.date())
    if hari_ini_platform >= MAKS_PER_HARI_PER_PLATFORM:
        masalah.append(f"sudah {hari_ini_platform} post {plat_form} hari ini, maks {MAKS_PER_HARI_PER_PLATFORM}/hari per platform (perintah pemilik 30 Des 2026)")
    if hari_ini >= MAKS_PER_HARI_TOTAL:
        masalah.append(f"sudah {hari_ini} post TOTAL hari ini, maks {MAKS_PER_HARI_TOTAL}/hari total (perintah pemilik 30 Des 2026)")
    if masalah:
        add("FAIL", "rate_limit", "; ".join(masalah))
    else:
        add("PASS", "rate_limit",
            f"{plat_form} {hari_ini_platform}/{MAKS_PER_HARI_PER_PLATFORM} post hari ini per platform, total {hari_ini}/{MAKS_PER_HARI_TOTAL} (akun umur {umur} hari, tanpa ramp), {sejam}/{MAKS_PER_JAM} per jam akun+platform sama, jeda min {JEDA_MIN_MENIT} menit [T]")
    sesudah = [(t, st) for t, st in peringatan if waktu_izin is None or t > waktu_izin]
    if sesudah:
        t, st = max(sesudah)
        add("FAIL", "stop_condition",
            f"peringatan platform {st} {t.isoformat()} sesudah izin: batch BERHENTI, lanjut wajib izin pemilik baru")
    else:
        add("PASS", "stop_condition", "tidak ada peringatan platform sesudah izin pemilik")

def _cek_checklist_brief(g, demand, add, brief_sha256, owner_skip=frozenset()):
    """Checklist brief mendetail fail-closed (v0.34.5): brief lengkap tersimpan +
    butir per kategori + satu butir per platform demand + audit bukti per butir."""
    cb = g.get("checklist_brief") if isinstance(g.get("checklist_brief"), dict) else None
    if not cb:
        add("FAIL", "checklist_brief",
            "wajib checklist based brief mendetail sebelum produksi/delegasi; tanpa checklist delegasi tidak sah")
        return
    masalah = []
    if not (isinstance(cb.get("brief_path"), str) and cb["brief_path"].strip()):
        masalah.append("brief_path kosong: brief lengkap wajib tersimpan di workspace")
    sha_cb = cb.get("brief_sha256")
    if not (isinstance(sha_cb, str) and re.fullmatch(r"[0-9a-fA-F]{64}", sha_cb or "")):
        masalah.append("brief_sha256 checklist bukan sha256 sah")
    elif not brief_sha256:
        masalah.append("berkas brief lengkap tidak diberikan (--brief): sha tidak bisa dicocokkan")
    elif sha_cb.casefold() != str(brief_sha256).casefold():
        masalah.append("sha256 brief lengkap beda dari checklist (brief berubah/belum tersimpan apa adanya)")
    butir = cb.get("butir") if isinstance(cb.get("butir"), list) else None
    if not butir:
        masalah.append("butir checklist kosong")
        butir = []
    kategori_ada, platform_ada, id_ada = set(), set(), set()
    for i, b in enumerate(butir):
        if not isinstance(b, dict):
            masalah.append(f"butir[{i}] rusak"); continue
        kat, bid = b.get("kategori"), b.get("id")
        label = bid or f"butir[{i}]"
        if kat not in KATEGORI_CHECKLIST_BRIEF:
            masalah.append(f"{label}: kategori {kat!r} tidak dikenal"); continue
        kategori_ada.add(kat)
        if not (isinstance(bid, str) and bid.strip()):
            masalah.append(f"{label}: id kosong")
        elif bid in id_ada:
            masalah.append(f"{label}: id ganda")
        id_ada.add(bid)
        if not (isinstance(b.get("tuntutan"), str) and b["tuntutan"].strip()):
            masalah.append(f"{label}: tuntutan brief kosong (checklist wajib based brief apa adanya)")
        if kat == "platform_demand":
            plat_b, _ = normal_platform(b.get("platform"))
            if plat_b is None:
                masalah.append(f"{label}: butir platform_demand wajib field platform")
            else:
                platform_ada.add(plat_b)
        plat_butir = normal_platform(b.get("platform"))[0] if kat == "platform_demand" else None
        if plat_butir in owner_skip:
            alasan = b.get("tidak_berlaku_alasan") if isinstance(b.get("tidak_berlaku_alasan"), str) else ""
            if b.get("vonis") != "tidak_berlaku" or not any(
                    k in alasan.casefold() for k in ("owner-skip", "diskip pemilik", "skip pemilik")):
                masalah.append(f"{label}: platform owner-skip wajib vonis tidak_berlaku "
                               "beralasan owner-skip pemilik (bukan lolos, bukan diam)")
        elif b.get("vonis") == "tidak_berlaku":
            if kat == "platform_demand":
                masalah.append(f"{label}: platform demand non-owner-skip tidak boleh tidak_berlaku")
            elif not (isinstance(b.get("tidak_berlaku_alasan"), str) and b["tidak_berlaku_alasan"].strip()):
                masalah.append(f"{label}: tidak_berlaku tanpa alasan brief")
        elif b.get("vonis") != "lolos":
            masalah.append(f"{label}: vonis {b.get('vonis')!r} bukan lolos (belum terbukti = TAHAN)")
        elif not bukti_sah(b.get("bukti")):
            masalah.append(f"{label}: bukti audit file final wajib angka/detik/kutipan")
    hilang_kat = [k for k in KATEGORI_CHECKLIST_BRIEF if k not in kategori_ada]
    if hilang_kat:
        masalah.append("kategori checklist hilang: " + ", ".join(hilang_kat))
    if demand:
        hilang_plat = sorted(demand - platform_ada)
        if hilang_plat:
            masalah.append("platform demand tanpa butir checklist sendiri: " + ", ".join(hilang_plat))
    if masalah:
        add("FAIL", "checklist_brief", "; ".join(masalah))
    else:
        add("PASS", "checklist_brief",
            f"{len(butir)} butir, {len(kategori_ada)}/{len(KATEGORI_CHECKLIST_BRIEF)} kategori, "
            f"platform {sorted(platform_ada)}, brief {cb['brief_path']} sha cocok")

def cek_kelengkapan_platform(formulir):
    """Penutup batch per klip: satu formulir per platform demand brief, tidak kurang/lebih.
    Semua formulir wajib sha video sama dan demand sama. -> [(status, nama, detail)]"""
    out = []
    def add(st, nama, det=""): out.append((st, nama, det))
    if not isinstance(formulir, list) or not formulir or not all(isinstance(g, dict) for g in formulir):
        add("FAIL", "kelengkapan_platform", "daftar formulir kosong/rusak: batch belum bisa ditutup"); return out
    demands = [_demand_platform(g) for g in formulir]
    if any(d is None for d in demands):
        add("FAIL", "kelengkapan_platform", "ada formulir tanpa platform_demand_brief sah"); return out
    if len({frozenset(d) for d in demands}) != 1:
        add("FAIL", "kelengkapan_platform", "platform_demand_brief beda antar formulir: " +
            "; ".join(",".join(sorted(d)) for d in demands)); return out
    demand = demands[0]
    skips = [_owner_skip_platform(g) for g in formulir]
    skip_masalah = [m for _, ms, _ in skips for m in ms]
    if skip_masalah:
        add("FAIL", "kelengkapan_platform", "; ".join(skip_masalah)); return out
    if len({frozenset(sk) for sk, _, _ in skips}) != 1:
        add("FAIL", "kelengkapan_platform", "owner_skip_platform beda antar formulir: " +
            "; ".join(",".join(sorted(sk)) or "-" for sk, _, _ in skips)); return out
    owner_skip = skips[0][0]
    if not owner_skip <= demand:
        add("FAIL", "kelengkapan_platform",
            f"owner-skip {sorted(owner_skip - demand)} di luar demand brief {sorted(demand)}"); return out
    wajib_formulir = demand - owner_skip
    shas = {g.get("video_sha256") for g in formulir}
    if len(shas) != 1 or None in shas or "" in shas:
        add("FAIL", "kelengkapan_platform", "video_sha256 beda/hilang antar formulir (bukan satu klip)"); return out
    batch = {g.get("batch_id") for g in formulir}
    izin_batch = {(g.get("izin_pemilik") or {}).get("batch") if isinstance(g.get("izin_pemilik"), dict) else None
                  for g in formulir}
    if len(batch) != 1 or None in batch or "" in batch or izin_batch != batch:
        add("FAIL", "kelengkapan_platform",
            f"batch_id/izin batch beda atau hilang antar formulir: batch {sorted(str(x) for x in batch)}, izin {sorted(str(x) for x in izin_batch)}")
        return out
    brief_shas = {(g.get("checklist_brief") or {}).get("brief_sha256")
                  if isinstance(g.get("checklist_brief"), dict) else None for g in formulir}
    if len(brief_shas) != 1 or None in brief_shas or "" in brief_shas:
        add("FAIL", "kelengkapan_platform", "brief_sha256 checklist beda/hilang antar formulir (brief tidak sama)")
        return out
    plats = [normal_platform(g.get("platform"))[0] for g in formulir]
    if None in plats:
        add("FAIL", "kelengkapan_platform", "ada formulir tanpa platform"); return out
    ganda = sorted({x for x in plats if plats.count(x) > 1})
    hilang = sorted(wajib_formulir - set(plats)); lebih = sorted(set(plats) - wajib_formulir)
    if ganda:
        add("FAIL", "kelengkapan_platform", "formulir ganda platform: " + ", ".join(ganda))
    if hilang:
        add("FAIL", "kelengkapan_platform", "platform demand brief (di luar owner-skip) belum ada formulirnya: " + ", ".join(hilang) +
            " — batch BELUM selesai, jangan lapor terposting penuh")
    if lebih:
        add("FAIL", "kelengkapan_platform", "formulir platform di luar demand/owner-skip: " + ", ".join(lebih))
    if not (ganda or hilang or lebih):
        add("PASS", "kelengkapan_platform",
            f"{len(plats)}/{len(wajib_formulir)} platform wajib formulir lengkap: " +
            ", ".join(sorted(wajib_formulir)) +
            (f"; owner-skip Meta tercatat: {', '.join(sorted(owner_skip))}" if owner_skip else ""))
    return out

def cek_gerbang(g, sha256=None, caption=None, probe=None, qc=None, platform=None, rules=None,
                qc_dikecualikan=False, ledger_posting=None, delegasi=None, brief_sha256=None):
    """-> [(status, nama, detail)] PASS|FAIL|WARN (WARN tidak menahan; v0.34.2: platform tak dikenal). probe = dict probe_video() file yang diunggah.
    qc = laporan qc_all; platform = platform tujuan; rules = berkas aturan campaign."""
    out = []
    def add(st, nama, det=""): out.append((st, nama, det))
    if not isinstance(g, dict):
        add("FAIL", "gerbang", "formulir gerbang hilang/rusak: DILARANG POSTING"); return out
    plat_form, form_dikenal = normal_platform(g.get("platform"))
    plat_tuju, tuju_dikenal = normal_platform(platform)
    if plat_form is None:
        add("FAIL", "platform", "platform formulir wajib ada")
    elif plat_tuju and plat_form != plat_tuju:
        add("FAIL", "platform", f"formulir untuk {g.get('platform')!r} ({plat_form}) dipakai untuk {platform!r} ({plat_tuju})")
    else:
        add("PASS", "platform", plat_form)
    plat_efektif = plat_tuju or plat_form
    if plat_efektif and not (tuju_dikenal if plat_tuju else form_dikenal):
        # v0.34.2: platform di luar daftar tidak punya ambang bitrate bawaan; tandai, jangan diam.
        add("WARN", "platform_dikenal", f"platform {plat_efektif!r} tidak dikenal ({', '.join(PLATFORM_POSTING)}): ambang bitrate platform tidak berlaku, cek manual")
    demand = _demand_platform(g)
    if demand is None:
        add("FAIL", "platform_demand_brief",
            "wajib daftar semua platform demand brief klip ini (mis. [\"tiktok\", \"instagram\"]); tanpa itu platform bisa kelupaan")
    elif plat_form and plat_form not in demand:
        add("FAIL", "platform_demand_brief", f"platform formulir {plat_form} tidak ada di demand {sorted(demand)}")
    else:
        aturan = (rules or {}).get("platforms") if isinstance(rules, dict) else None
        if isinstance(aturan, list) and aturan:
            set_aturan = {normal_platform(x)[0] for x in aturan} - {None}
            if set_aturan and set_aturan != demand:
                add("FAIL", "platform_demand_brief",
                    f"demand formulir {sorted(demand)} != platforms aturan {sorted(set_aturan)} (demand tidak boleh menyusut)")
            else:
                add("PASS", "platform_demand_brief", ", ".join(sorted(demand)) + " cocok platforms aturan")
        else:
            add("PASS", "platform_demand_brief", ", ".join(sorted(demand)))
    owner_skip, skip_masalah, _ = _owner_skip_platform(g)
    if skip_masalah:
        add("FAIL", "owner_skip_platform", "; ".join(skip_masalah))
    elif demand and not owner_skip <= demand:
        add("FAIL", "owner_skip_platform",
            f"owner-skip {sorted(owner_skip - demand)} di luar demand brief {sorted(demand)}")
    elif plat_form and plat_form in owner_skip:
        add("FAIL", "owner_skip_platform",
            f"formulir posting {plat_form} padahal platform itu owner-skip")
    elif owner_skip:
        add("PASS", "owner_skip_platform",
            "owner-skip Meta tercatat eksplisit: " + ", ".join(sorted(owner_skip)) +
            " (tanpa formulir/delegasi/link platform itu)")
    if plat_form in PLATFORM_META:
        dibuka = _meta_dibuka_platform(g)
        if not dibuka or plat_form not in dibuka:
            add("FAIL", "meta_skip",
                f"campaign Meta diskip atas keputusan pemilik: posting {plat_form} hanya sah bila "
                "meta_dibuka_pemilik {nama, waktu, platform, kutipan} membuktikan pemilik membalikkan "
                "keputusan skip Meta untuk platform itu (izin posting biasa tidak cukup)")
        else:
            add("PASS", "meta_skip", f"Meta dibuka eksplisit pemilik untuk {plat_form}")
    butir = g.get("butir") if isinstance(g.get("butir"), dict) else {}
    for i in range(1, 9):
        b = butir.get(str(i)) if isinstance(butir.get(str(i)), dict) else {}
        bukti = b.get("bukti")
        if b.get("vonis") != "lolos":
            add("FAIL", f"butir_{i}", f"vonis {b.get('vonis')!r} bukan lolos")
        elif not bukti_sah(bukti):
            add("FAIL", f"butir_{i}", "bukti wajib memuat angka/detik/kutipan (klaim 'sudah dicek'/'sesuai brief'/'ok'/'aman'/'beres' tanpa itu = DILARANG POSTING)")
        else:
            add("PASS", f"butir_{i}", bukti.strip()[:80])
    if not g.get("video_sha256") or not sha256:
        add("FAIL", "video_sha256", "sha256 formulir/file tidak ada")
    elif g["video_sha256"] != sha256:
        add("FAIL", "video_sha256", "formulir milik file lain")
    else:
        add("PASS", "video_sha256", sha256[:12] + "… cocok")
    cap_g, cap = g.get("caption"), caption
    if not isinstance(cap_g, str) or cap is None:
        add("FAIL", "caption", "caption formulir/file caption tidak ada")
    elif cap_g.rstrip("\n") != cap.rstrip("\n"):  # N4: baris baru akhir berkas bukan beda; spasi/karakter lain tetap persis
        add("FAIL", "caption", "caption tidak persis sama dengan formulir butir 1")
    else:
        tags = HASHTAG.findall(cap)
        rendah = [t.casefold() for t in tags]
        wajib = [t for t in (g.get("hashtag_wajib") or []) if isinstance(t, str) and t.startswith("#")]
        if isinstance(rules, dict):  # N2 butir 3: hashtag wajib dari aturan, bukan hanya formulir
            for kunci in ("caption_must", "text_must", "must_text"):
                wajib += [t for t in (rules.get(kunci) or []) if isinstance(t, str) and t.startswith("#")]
        wajib = list({t.casefold(): t for t in wajib}.values())
        miss = [t for t in wajib if t.casefold() not in rendah]
        rentang = _jumlah_hashtag_sah(rules)
        if rentang is None:
            add("FAIL", "caption", "hashtag_jumlah_brief di berkas aturan tidak sah (angka, [min,maks], atau {min,maks})")
        elif not rentang[0] <= len(tags) <= rentang[1]:
            add("FAIL", "caption", f"{len(tags)} hashtag, wajib {rentang[0]}–{rentang[1]} spesifik"
                + (" (hashtag_jumlah_brief)" if rentang != (4, 5) else ""))
        elif "#fyp" in rendah or "#viral" in rendah:
            add("FAIL", "caption", "#fyp/#viral dilarang acuan engagement")
        elif miss:
            add("FAIL", "caption", "hashtag wajib brief hilang: " + ", ".join(miss))
        else:
            add("PASS", "caption", f"persis, {len(tags)} hashtag, wajib brief ada")
    fp = g.get("ffprobe") if isinstance(g.get("ffprobe"), dict) else {}
    if not all(_num(fp.get(k)) for k in ("lebar", "tinggi", "fps", "bitrate_kbps")):
        add("FAIL", "ffprobe", "butir 4 wajib angka lebar/tinggi/fps/bitrate_kbps")
    elif not isinstance(probe, dict):
        add("FAIL", "ffprobe", "probe file tidak diberikan")
    elif (fp["lebar"] != probe.get("lebar") or fp["tinggi"] != probe.get("tinggi")
          or abs(fp["fps"] - (probe.get("fps") or 0)) > 0.1
          or abs(fp["bitrate_kbps"] - (probe.get("bitrate_kbps") or 0)) > max(50, 0.05 * fp["bitrate_kbps"])):
        add("FAIL", "ffprobe", f"angka formulir {fp} tidak cocok file {probe}")
    else:
        # N2 butir 4: ambang bitrate per platform di kode; formulir hanya boleh menaikkan.
        min_form = g.get("bitrate_min_kbps")
        if min_form is not None and not _num(min_form):
            add("FAIL", "ffprobe", f"bitrate_min_kbps formulir {min_form!r} tidak sah")
        else:
            min_br = max(BITRATE_MIN_KBPS.get(plat_efektif, 0), min_form or 0)
            if min_br and (probe.get("bitrate_kbps") or 0) < min_br:
                add("FAIL", "ffprobe", f"bitrate {probe.get('bitrate_kbps')} kbps < ambang {min_br:g} kbps ({plat_efektif})")
            else:
                add("PASS", "ffprobe", f"{probe['lebar']}x{probe['tinggi']} {probe['fps']:g}fps {probe['bitrate_kbps']} kbps cocok")
    kanal = g.get("kanal") if isinstance(g.get("kanal"), dict) else {}
    for nama in KANAL:
        e = kanal.get(nama) if isinstance(kanal.get(nama), dict) else {}
        v, skor = e.get("vonis"), e.get("skor")
        if v == "tidak_berlaku" and isinstance(e.get("tidak_berlaku_alasan"), str) and e["tidak_berlaku_alasan"].strip():
            add("PASS", f"kanal_{nama}", "tidak_berlaku beralasan")
        elif v != "lolos":
            add("FAIL", f"kanal_{nama}", f"vonis {v!r}: belum_dinilai/tahan = TAHAN")
        elif not _num(skor) or skor < 60:
            add("FAIL", f"kanal_{nama}", f"skor {skor!r} < 60")
        else:
            add("PASS", f"kanal_{nama}", f"lolos {skor:g}")
    _cek_kanal_qc(g, qc, qc_dikecualikan, add)
    _cek_checklist_brief(g, demand, add, brief_sha256, owner_skip)
    waktu_izin, rencana = _cek_izin_sound_delegasi(g, plat_form, add, delegasi)
    _cek_rate_stop(g, plat_form, add, ledger_posting, waktu_izin, rencana)
    return out

def verdict(res):
    return "TAHAN" if any(s == "FAIL" for s, _, _ in res) else "LOLOS"

def main(argv=None):
    ap = argparse.ArgumentParser(description="Gerbang posting tunggal fail-closed (T4/N2).")
    ap.add_argument("--gerbang"); ap.add_argument("--video")
    ap.add_argument("--kelengkapan", nargs="+", metavar="FORMULIR",
                    help="mode penutup batch: semua gerbang-posting-<platform>.json satu klip; exit 0 hanya bila tiap platform demand brief di luar owner-skip Meta ada tepat satu formulir")
    ap.add_argument("--caption", help="berkas teks caption ATAU teks langsung")
    ap.add_argument("--platform", help="platform tujuan; wajib sama dengan platform formulir")
    ap.add_argument("--qc", help="qc_report.json dari qc_all; vektor+skor kanal dicocokkan ke formulir")
    ap.add_argument("--rules", help="campaign-rules.json; hashtag wajib + hashtag_jumlah_brief dari aturan")
    ap.add_argument("--ledger-posting", help="ledger timestamp posting lokal JSON (rate limit + stop condition v0.34.4)")
    ap.add_argument("--delegasi", help="delegasi JSON hasil --buat-delegasi; dicocokkan mesin ke formulir")
    ap.add_argument("--brief", help="berkas brief lengkap tersimpan workspace; sha256 dicocokkan checklist_brief (v0.34.5)")
    ap.add_argument("--buat-delegasi", metavar="FORMULIR",
                    help="generate delegasi posting dari formulir gerbang (bukan teks bebas), tulis ke --out/stdout")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.buat_delegasi:
        try: g = json.load(open(a.buat_delegasi, encoding="utf-8"))
        except (ValueError, OSError) as e:
            print(f"FAIL delegasi: formulir tidak terbaca: {e}"); return 1
        teks = json.dumps(buat_delegasi(g), ensure_ascii=False, indent=1)
        if a.out:
            open(a.out, "w", encoding="utf-8").write(teks + "\n"); print(f"delegasi ditulis: {a.out}")
        else:
            print(teks)
        return 0
    if a.kelengkapan:
        formulir = []
        for path in a.kelengkapan:
            try: formulir.append(json.load(open(path, encoding="utf-8")))
            except (ValueError, OSError) as e: formulir.append(None); print(f"FAIL kelengkapan_platform: {path}: {e}")
        res = cek_kelengkapan_platform(formulir)
        for s, n, d in res: print(f"{s:4} {n}" + (f": {d}" if d else ""))
        v = verdict(res); print(f"VONIS KELENGKAPAN PLATFORM: {v}" + ("" if v == "LOLOS" else " — batch BELUM selesai"))
        return 0 if v == "LOLOS" else 1
    if not a.gerbang or not a.video:
        ap.error("--gerbang dan --video wajib (atau pakai --kelengkapan)")
    try: g = json.load(open(a.gerbang, encoding="utf-8"))
    except (ValueError, OSError) as e: g = None; print(f"FAIL gerbang: {e}")
    cap = None
    if a.caption is not None:
        cap = open(a.caption, encoding="utf-8").read() if os.path.isfile(a.caption) else a.caption
    sha = sha256_berkas(a.video) if os.path.isfile(a.video) else None
    probe = probe_video(a.video) if sha else None
    qc = rules = None
    if a.qc:
        try: qc = json.load(open(a.qc, encoding="utf-8"))
        except (ValueError, OSError): qc = {}
    if a.rules:
        try: rules = json.load(open(a.rules, encoding="utf-8"))
        except (ValueError, OSError): rules = {}
    ledger_posting = delegasi = None
    if a.ledger_posting:
        try: ledger_posting = json.load(open(a.ledger_posting, encoding="utf-8"))
        except (ValueError, OSError): ledger_posting = {"rusak": True}
    if a.delegasi:
        try: delegasi = json.load(open(a.delegasi, encoding="utf-8"))
        except (ValueError, OSError): delegasi = {}
    brief_sha = sha256_berkas(a.brief) if a.brief and os.path.isfile(a.brief) else None
    res = cek_gerbang(g, sha, cap, probe, qc=qc, platform=a.platform, rules=rules,
                      ledger_posting=ledger_posting, delegasi=delegasi, brief_sha256=brief_sha)
    for s, n, d in res: print(f"{s:4} {n}" + (f": {d}" if d else ""))
    v = verdict(res); print(f"VONIS GERBANG: {v}" + ("" if v == "LOLOS" else " — DILARANG POSTING"))
    if a.out:
        json.dump({"vonis": v, "hasil": [{"status": s, "cek": n, "detail": d} for s, n, d in res]},
                  open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0 if v == "LOLOS" else 1

if __name__ == "__main__":
    sys.exit(main())
