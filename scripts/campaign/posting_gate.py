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
v0.34.18 cover/thumbnail WAJIB posting (perintah pemilik 31 Des 2026
"jadikan aturan wajib ketika melakukan posting"): tiap formulir TikTok/YouTube
(dan Meta bila dibuka pemilik) wajib cover_thumbnail terstruktur yang dipilih
SEBELUM posting — mode frame_dipilih/upload_cover, detik_frame < detik_payoff
(frame sesaat sebelum momen besar, payoff tidak dibocorkan), subjek wajah/objek
satu fokus, teks_cover 2-4 kata pendek tanpa kata kasar kuat, curiosity_gap
pertanyaan terbuka, bukti kontras berangka (rasio >=4,5:1), kotak subjek+teks
di band tengah 3:4 (y 240-1680 pada 1080x1920) di luar zona UI. Empat pemicu:
kontras tinggi, wajah/subjek berekspresi/jelas, curiosity gap, teks pendek
terbaca sekilas. Tanpa cover sah = TAHAN; delegasi memuat cover persis dan
instruksi memilihnya di editor cover platform sebelum publish; kelengkapan
batch menolak formulir tanpa cover sah. Kategori checklist_brief
cover_thumbnail wajib lolos ber-bukti. Brief yang melarang cover/teks cover =
campaign tidak memenuhi aturan wajib pemilik, jangan posting (bukan waiver).
v0.34.21 seleksi knowledge (perintah pemilik 31 Des 2026 "dari knowledge-nya
diseleksi, diperbaiki mana yang bertentangan dan mana yang bisa jadi gate"):
knowledge yang bentuknya terukur jadi gerbang mesin fail-closed field
knowledge_terpilih — jangkar keakraban <=1 dtk (ronde 19:56), twist paruh
akhir, CTA akhir eksplisit nyambung janji (bukan minta like/comment bait),
re-hook klip >25 dtk, loop hanya <=15 dtk, cek kejenuhan momen >=3 wajib
sudut baru, Part 2 hanya Part 1 >=2x median, teks layar polos default
(karaoke hanya brief menuntut) + offset subtitle |ms|<=150 + center +
zona aman + dwell, satu saluran bahasa (VO tidak di atas lirik, latar
berlirik di bawah VO/dialog ditolak), submit direncanakan di dalam jendela
papan (Content Rewards 30 menit terbukti menolak sesudahnya 31 Des),
kesesuaian kata kasar kuat tertulis ditolak juga di caption. Pengecualian
hanya larangan eksplisit brief yang dicatat beralasan; brief diam tidak
membatalkan. Knowledge selera/konteks tetap checklist manusia di
references/acuan-engagement.md §0b seleksi.
v0.34.24 ronde 1 Jan 13:56 peristiwa mengalahkan pembicara: beban ucapan
terhitung (<40 karakter mode peristiwa; >=40 hanya brief/dialog momen
beralasan), subjek perbuatan (bicara kamera/layar tanpa orang hanya
tuntutan brief), jeda terencana 0,5-1 dtk room tone sebelum payoff atau
masuk build official sound, arah zoom mengikuti isi, puncak jelas +
akhir mendarat di puncak/reaksi (bukan ekor penjelasan/logo). Posisi
puncak 70-80% TIDAK digerbang (belum terbukti).
v0.34.25 ronde 1 Jan 19:56 taruhan terukur bergerak: taruhan skor/
timer nyata/peringkat/harga/sisa percobaan/jarak target dari footage/
brief tampil <=3 dtk, berubah berdetik, reveal di klip sama, angka
karangan + timer palsu/reset ditolak, penanda bunyi perubahan sama/
bunyi sumber official; tanpa taruhan hanya alasan footage/brief
eksplisit (jangan karang angka). Timer/progress-bar sebagai hukum
retensi TIDAK digerbang (belum ada uji langsung klip pendek).
v0.34.15 deep review: status ledger tak dikenal = FAIL, handle dinormalkan
tanpa @, peringatan platform/akun mana pun menghentikan batch, waktu rencana
diikat ke sekarang (lewat >2 jam / >7 hari ke depan = FAIL) dan tanggal
harian dihitung WIB, izin wajib kutipan + nama pemilik sah, platform tak
dikenal/X/snapchat = FAIL, delegasi dibandingkan utuh, QC dicocokkan sha +
status FAIL/PENDING apa pun + skor 0-100 + visual/gabungan tidak boleh
tidak_berlaku, checklist non-geo tidak boleh tidak_berlaku, geo target
(hashtag lokal + jendela jam WIB) ditegakkan mesin bila rules mensyaratkan
geo, kelengkapan wajib link/status terposting per platform.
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
PLATFORM_POSTING_SAH = {"tiktok", "youtube"} | PLATFORM_META  # X/snapchat owner-skip; Meta hanya bila dibuka pemilik
PEMILIK_SAH = {"skipper", "pemilik", "ridho"}  # nama izin/owner-skip/meta-dibuka; ganti bila pemilik repo berganti
ZONA_HARIAN = datetime.timezone(datetime.timedelta(hours=7))  # WIB: tanggal plafon harian tidak bisa digeser zona pilihan pengisi
MODE_SOUND = {"official_terdengar", "official_dimute_audio_klip", "tanpa_official_brief"}
KATEGORI_CHECKLIST_BRIEF = ("platform_demand", "lane", "durasi", "sumber", "teks", "official_sound",
                            "caption_hashtag_tag", "geo_engagement", "larangan", "submit", "cover_thumbnail")
MODE_COVER = {"frame_dipilih", "upload_cover"}
KATA_KASAR_KUAT_COVER = {"fuck", "fucking", "shit", "bitch", "bastard", "asshole", "dick", "pussy", "nigger", "faggot"}
# v0.34.21 seleksi knowledge -> gerbang mesin (bentuk terukur saja; selera tetap manusia)
JENIS_JANGKAR = {"nama_dikenal", "wajah_ip", "bunyi_tanda_tangan", "format_akrab_niche", "tempat_dikenal"}
JENIS_CTA_AKHIR = {"follow_part2", "kirim_ke_orang", "rekap_nilai", "save_demo", "tonton_lanjutan_brief"}
JENIS_PENANDA_ORANG = {"kata_ganti_peserta", "tatapan_atau_pov", "reaksi_terdengar",
                       "konteks_nyata", "tangan_pov"}
JENIS_CAMPAIGN_TATAPAN = {"edukasi_aplikasi_fintech", "gaya_hidup_produk", "film_horor_thriller",
                          "musik_live", "dokumenter_bahaya", "lainnya"}
EMOSI_AROUSAL = {"kagum", "kemarahan", "kecemasan", "nilai_praktis", "sedih_relaks", "netral"}
POLA_MINTA_LIKE = re.compile(r"\b(like (this|if)|smash (that )?like|double tap|tap like|jangan lupa like|like dulu)\b", re.I)
POLA_COMMENT_BAIT = re.compile(r"\b(comment|komen|tag) (below|a friend|teman|di bawah)\b|\blet me know below\b", re.I)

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

def _cek_kanal_qc(g, qc, qc_dikecualikan, add, sha256=None):
    """Vektor+skor kanal formulir harus sama dengan laporan QC (N2 butir 2)."""
    if qc is None:
        if not qc_dikecualikan:
            add("FAIL", "kanal_qc", "laporan QC tidak diberikan: vektor kanal formulir tidak bisa dicocokkan (beri --qc qc_report.json)")
        return
    if sha256 and isinstance(qc, dict) and qc.get("video_sha256") != sha256:
        add("FAIL", "kanal_qc", "laporan QC milik file lain (video_sha256 QC != video yang diunggah)")
        return
    cek = qc.get("cek") if isinstance(qc, dict) else None
    if isinstance(cek, list):
        ids = [c.get("id") for c in cek if isinstance(c, dict)]
        if len(ids) != len(set(ids)) or any(not isinstance(c, dict) for c in cek):
            add("FAIL", "kanal_qc", "laporan QC memuat id cek ganda/entri rusak")
            return
        buruk_semua = [f"{c.get('id')}={c.get('status')}" for c in cek
                       if str(c.get("status") or "").strip().upper() in ("FAIL", "PENDING")]
        if buruk_semua:
            add("FAIL", "kanal_qc", "cek QC belum bersih: " + ", ".join(buruk_semua))
            return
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
        if not (isinstance(e.get("nama"), str) and e["nama"].strip().casefold() in PEMILIK_SAH):
            masalah.append(f"owner-skip {plat} nama pemilik tidak sah {sorted(PEMILIK_SAH)}")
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
    if not (isinstance(v.get("nama"), str) and v["nama"].strip().casefold() in PEMILIK_SAH):
        return None
    if _parse_waktu(v.get("waktu")) is None:
        return None
    if not (isinstance(v.get("kutipan"), str) and len(v["kutipan"].strip()) >= 8):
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
        "cover_thumbnail": copy.deepcopy(g.get("cover_thumbnail")) if isinstance(g.get("cover_thumbnail"), dict) else None,
        "knowledge_terpilih": copy.deepcopy(g.get("knowledge_terpilih")) if isinstance(g.get("knowledge_terpilih"), dict) else None,
        "instruksi": (
            f"Post HANYA ke {plat} akun {akun.get('handle')} pada {g.get('waktu_rencana_posting')}. "
            f"Caption persis: {g.get('caption')!r}. Official sound persis: {sound.get('nama')!r} "
            f"oleh {sound.get('artis')!r}, mode {sound.get('mode')!r}"
            + (f", url {sound.get('url')}" if sound.get("url") else "") +
            ". Platform demand brief batch ini: " + ", ".join(x for x in demand if x) +
            (". Owner-skip Meta (DILARANG posting, sudah dicatat pemilik): " +
             ", ".join(e["platform"] for e in _owner_skip_platform(g)[2]) if _owner_skip_platform(g)[2] else "") +
            ". Cover/thumbnail WAJIB dipilih di editor cover platform SEBELUM publish persis cover_thumbnail delegasi ini "
            f"(mode {(g.get('cover_thumbnail') or {}).get('mode')!r}, frame detik {(g.get('cover_thumbnail') or {}).get('detik_frame')!r}, "
            f"teks {(g.get('cover_thumbnail') or {}).get('teks_cover')!r}); cover bawaan platform tanpa memilih = DILARANG publish. "
            "Checklist brief mendetail terlampir di delegasi ini (checklist_brief): kerjakan/audit tiap butirnya, "
            "butir kosong/belum terbukti = berhenti. DILARANG mengganti caption/sound/platform, DILARANG posting platform lain dari delegasi ini, "
            "Sesudah publish SUBMIT link ke campaign di dalam jendela knowledge_terpilih.submit "
            f"({(g.get('knowledge_terpilih') or {}).get('submit')!r} menit sesudah posting); lewat jendela = views tidak terhitung, "
            "jangan tunda submit sesudah posting. "
            "DILARANG burst: satu post lalu berhenti. Peringatan platform apa pun "
            "(processing gagal/review/CAPTCHA/suspended) = STOP batch, catat di ledger, lapor; "
            "lanjut hanya dengan izin pemilik baru."),
    }

def _cek_izin_sound_delegasi(g, plat_form, add, delegasi, sekarang=None):
    """Izin pemilik (default TAHAN) + official sound terstruktur + delegasi cocok formulir.
    -> waktu_izin (datetime|None)"""
    rencana = _parse_waktu(g.get("waktu_rencana_posting"))
    if rencana is None:
        add("FAIL", "waktu_rencana_posting", "wajib ISO berzona waktu (mis. 2026-12-30T10:00:00+07:00) untuk rate limit")
    elif sekarang is not None and rencana < sekarang - datetime.timedelta(hours=2):
        add("FAIL", "waktu_rencana_posting", "rencana sudah lewat >2 jam: jadwal ulang + izin pemilik baru (vonis gerbang kedaluwarsa)")
    elif sekarang is not None and rencana > sekarang + datetime.timedelta(days=7):
        add("FAIL", "waktu_rencana_posting", "rencana >7 hari ke depan: cek gerbang ulang mendekati hari posting")
    izin = g.get("izin_pemilik") if isinstance(g.get("izin_pemilik"), dict) else None
    waktu_izin = _parse_waktu(izin.get("waktu")) if izin else None
    if not izin:
        add("FAIL", "izin_pemilik", "status posting DEFAULT TAHAN/dilarang: wajib izin_pemilik bernama bertanggal per batch+platform")
    else:
        masalah = []
        if not (isinstance(izin.get("nama"), str) and izin["nama"].strip().casefold() in PEMILIK_SAH):
            masalah.append(f"nama pemilik tidak sah {sorted(PEMILIK_SAH)}")
        if not (isinstance(izin.get("kutipan"), str) and len(izin["kutipan"].strip()) >= 8):
            masalah.append("kutipan izin pemilik wajib (>=8 karakter, kata pemilik apa adanya)")
        if waktu_izin and sekarang is not None and waktu_izin > sekarang:
            masalah.append("waktu izin di masa depan")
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
    elif sound["mode"] == "tanpa_official_brief" and not (isinstance(sound.get("alasan"), str) and len(sound["alasan"].strip()) >= 20):
        add("FAIL", "official_sound", "mode tanpa_official_brief wajib alasan brief eksplisit >=20 karakter")
    elif sound["mode"] != "tanpa_official_brief" and not all(
            isinstance(sound.get(k), str) and sound[k].strip() for k in ("nama", "artis", "url")):
        add("FAIL", "official_sound", "mode official wajib nama + artis + url official sound")
    else:
        add("PASS", "official_sound", f"{sound.get('nama')!r} mode {sound['mode']}")
    if not isinstance(delegasi, dict):
        add("FAIL", "delegasi", "delegasi wajib digenerate dari formulir (--buat-delegasi); teks bebas = DILARANG POSTING")
    else:
        mau = buat_delegasi(g)
        if delegasi != mau:
            beda = sorted(k for k in set(delegasi) | set(mau) if delegasi.get(k) != mau.get(k))
            add("FAIL", "delegasi", "delegasi beda dari hasil generate formulir pada: " + ", ".join(beda)
                + " (termasuk instruksi; teks bebas/kunci ekstra dilarang)")
        else:
            add("PASS", "delegasi", "delegasi utuh persis hasil generate formulir gerbang")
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
    handle = akun.get("handle").strip().casefold().lstrip("@") if isinstance(akun.get("handle"), str) else None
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
        akun_e = e.get("akun").strip().casefold().lstrip("@") if isinstance(e.get("akun"), str) else None
        waktu_e = _parse_waktu(e.get("waktu"))
        status = str(e.get("status") or "").strip().casefold().replace(" ", "_").replace("-", "_")
        if plat_e is None or not akun_e or waktu_e is None or status not in STATUS_POSTING | STATUS_PERINGATAN:
            rusak += 1; continue
        if status in STATUS_POSTING:
            semua_posting.append(waktu_e)  # plafon total 10/hari
            if plat_e == plat_form:
                platform_sama.append(waktu_e)  # plafon 5/hari per platform (lintas akun)
        if status in STATUS_PERINGATAN:
            peringatan.append((waktu_e, status))  # peringatan platform/akun mana pun = batch berhenti
        if plat_e != plat_form or akun_e != handle:
            continue
        if status in STATUS_POSTING:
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
    hari_rencana = rencana.astimezone(ZONA_HARIAN).date()
    hari_ini = sum(1 for t in semua_posting if t.astimezone(ZONA_HARIAN).date() == hari_rencana)
    hari_ini_platform = sum(1 for t in platform_sama if t.astimezone(ZONA_HARIAN).date() == hari_rencana)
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
        if not (isinstance(b.get("tuntutan"), str) and len(b["tuntutan"].strip()) >= 4):
            masalah.append(f"{label}: tuntutan brief kosong/terlalu pendek (checklist wajib based brief apa adanya)")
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
            elif kat != "geo_engagement":
                masalah.append(f"{label}: kategori {kat} tidak boleh tidak_berlaku (hanya geo_engagement/platform owner-skip)")
            elif not (isinstance(b.get("tidak_berlaku_alasan"), str) and len(b["tidak_berlaku_alasan"].strip()) >= 12):
                masalah.append(f"{label}: tidak_berlaku tanpa alasan brief >=12 karakter")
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

def _cek_geo_posting(g, caption, rules, add):
    """Geo target brief (v0.34.11) jadi mesin: rules.geo min>0 wajib geo_target
    formulir {negara, hashtag_lokal 1-2 ada di caption, jendela_wib [HH:MM,HH:MM]
    memuat jam rencana WIB} atau brief_menang kutipan brief eksplisit."""
    geo_rules = (rules or {}).get("geo") if isinstance(rules, dict) else None
    syarat = isinstance(geo_rules, dict) and _num(geo_rules.get("min_persen")) and geo_rules["min_persen"] > 0
    gt = g.get("geo_target") if isinstance(g.get("geo_target"), dict) else None
    if not syarat and not gt:
        return
    if gt and isinstance(gt.get("brief_menang"), str) and len(gt["brief_menang"].strip()) >= 20:
        add("PASS", "geo_posting", "brief eksplisit menang atas hashtag/jam geo: " + gt["brief_menang"].strip()[:80])
        return
    masalah = []
    if not gt:
        masalah.append("rules mensyaratkan geo tetapi formulir tanpa geo_target {negara, hashtag_lokal, jendela_wib}")
    else:
        if syarat and geo_rules.get("negara") and gt.get("negara") not in geo_rules["negara"]:
            masalah.append(f"geo_target.negara {gt.get('negara')!r} di luar rules.geo {geo_rules['negara']}")
        lokal = [t for t in (gt.get("hashtag_lokal") or []) if isinstance(t, str) and t.startswith("#")]
        if not 1 <= len(lokal) <= 2:
            masalah.append("hashtag_lokal wajib 1-2 hashtag geo target")
        cap_rendah = [t.casefold() for t in HASHTAG.findall(caption or "")]
        hilang = [t for t in lokal if t.casefold() not in cap_rendah]
        if hilang:
            masalah.append("hashtag lokal geo hilang dari caption: " + ", ".join(hilang))
        jendela = gt.get("jendela_wib")
        rencana = _parse_waktu(g.get("waktu_rencana_posting"))
        def _menit(x):
            m = re.fullmatch(r"(\d{1,2}):(\d{2})", str(x or ""))
            return int(m.group(1)) * 60 + int(m.group(2)) if m and int(m.group(1)) < 24 and int(m.group(2)) < 60 else None
        if not (isinstance(jendela, list) and len(jendela) == 2 and _menit(jendela[0]) is not None and _menit(jendela[1]) is not None):
            masalah.append("jendela_wib wajib [HH:MM, HH:MM] jam aktif audiens geo target (sudah dikonversi WIB)")
        elif rencana is not None:
            jam = rencana.astimezone(ZONA_HARIAN)
            menit = jam.hour * 60 + jam.minute
            a, b = _menit(jendela[0]), _menit(jendela[1])
            dalam = a <= menit <= b if a <= b else (menit >= a or menit <= b)
            if not dalam:
                masalah.append(f"rencana {jam:%H:%M} WIB di luar jendela geo {jendela[0]}-{jendela[1]} WIB")
    if masalah:
        add("FAIL", "geo_posting", "; ".join(masalah))
    else:
        add("PASS", "geo_posting", f"geo {gt.get('negara')} hashtag lokal {gt.get('hashtag_lokal')} jendela {gt.get('jendela_wib')} WIB")

def _masalah_cover(g, plat):
    """Cover/thumbnail wajib posting (v0.34.18): daftar masalah cover_thumbnail
    formulir untuk platform plat. Empat pemicu ditegakkan bentuknya: kontras
    berangka, wajah/subjek satu fokus, curiosity gap pertanyaan terbuka,
    teks 2-4 kata; frame sebelum payoff; band tengah 3:4."""
    if plat not in PLATFORM_POSTING_SAH:
        return []
    c = g.get("cover_thumbnail") if isinstance(g, dict) else None
    if not isinstance(c, dict):
        return ["cover_thumbnail wajib dipilih sebelum posting (perintah pemilik 31 Des 2026): "
                "tanpa cover sah = TAHAN"]
    masalah = []
    mode = c.get("mode")
    if mode not in MODE_COVER:
        masalah.append(f"cover mode {mode!r} tidak dikenal {sorted(MODE_COVER)}")
    if plat == "youtube" and mode == "upload_cover" and not (
            isinstance(c.get("bukti_custom_tersedia"), str) and bukti_sah(c["bukti_custom_tersedia"])):
        masalah.append("upload_cover YouTube Shorts wajib bukti_custom_tersedia berangka/kutipan "
                       "(custom thumbnail tergantung akun; tanpa bukti pakai frame_dipilih)")
    df, dp = c.get("detik_frame"), c.get("detik_payoff")
    if not (_num(df) and _num(dp) and 0 <= df < dp):
        masalah.append("detik_frame wajib angka >=0 dan < detik_payoff "
                       "(frame sesaat sebelum momen besar, payoff tidak dibocorkan)")
    if not (isinstance(c.get("subjek"), str) and len(c["subjek"].strip()) >= 8):
        masalah.append("subjek cover wajib satu wajah/objek fokus yang disebut eksplisit (>=8 karakter)")
    teks = c.get("teks_cover")
    kata = re.findall(r"[\w'’-]+", teks, re.UNICODE) if isinstance(teks, str) else []
    if not 2 <= len(kata) <= 4:
        masalah.append("teks_cover wajib 2-4 kata pendek terbaca sekilas di grid")
    if any(k.casefold() in KATA_KASAR_KUAT_COVER for k in kata):
        masalah.append("kata kasar kuat dilarang tertulis di cover (plafon kesesuaian)")
    gap = c.get("curiosity_gap")
    if not (isinstance(gap, str) and len(gap.strip()) >= 12 and "?" in gap):
        masalah.append("curiosity_gap wajib pertanyaan terbuka >=12 karakter ber-'?' "
                       "(taruhan terlihat, hasil ditahan)")
    kontras = c.get("bukti_kontras")
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*:\s*1\b", kontras) if isinstance(kontras, str) else None
    if not m or float(m.group(1).replace(",", ".")) < 4.5:
        masalah.append("bukti_kontras wajib rasio terukur >=4,5:1 (mis. 'teks putih outline hitam 7,2:1')")
    for kunci in ("kotak_subjek_y_px", "kotak_teks_y_px"):
        kotak = c.get(kunci)
        if not (isinstance(kotak, list) and len(kotak) == 2 and all(_num(x) for x in kotak)
                and 240 <= kotak[0] < kotak[1] <= 1680):
            masalah.append(f"{kunci} wajib [atas, bawah] px di band tengah 3:4 (240-1680 pada 1080x1920, "
                           "crop grid + zona UI aman)")
    if not bukti_sah(c.get("bukti")):
        masalah.append("bukti cover wajib angka/detik/kutipan (mis. frame 0:07 dipilih, grid preview dicek)")
    return masalah

def _cek_cover(g, plat, add):
    masalah = _masalah_cover(g, plat)
    if masalah:
        add("FAIL", "cover_thumbnail", "; ".join(masalah))
    elif plat in PLATFORM_POSTING_SAH:
        c = g["cover_thumbnail"]
        add("PASS", "cover_thumbnail",
            f"{c['mode']} frame {c['detik_frame']:g} dtk < payoff {c['detik_payoff']:g} dtk, "
            f"teks {c['teks_cover']!r}, subjek {c['subjek'].strip()[:40]!r}")


def _alasan_brief(x):
    return isinstance(x, str) and len(x.strip()) >= 20

def _masalah_knowledge(g, probe=None):
    """Seleksi knowledge v0.34.21: hanya yang bentuknya terukur ditegakkan mesin.
    Tanpa field sah = TAHAN; pengecualian hanya larangan eksplisit brief beralasan."""
    k = g.get("knowledge_terpilih") if isinstance(g, dict) else None
    if not isinstance(k, dict):
        return ["knowledge_terpilih wajib (seleksi knowledge v0.34.21): tanpa bukti "
                "jangkar/CTA/teks/audio/submit terukur = TAHAN"]
    m = []
    dur = k.get("durasi_detik")
    if not (_num(dur) and dur > 0):
        m.append("durasi_detik wajib angka >0 (acuan re-hook/loop/twist/CTA)")
        dur = None
    j = k.get("jangkar_keakraban") if isinstance(k.get("jangkar_keakraban"), dict) else {}
    if j.get("jenis") not in JENIS_JANGKAR or not (_num(j.get("detik")) and 0 <= j["detik"] <= 1.0) \
            or not bukti_sah(j.get("bukti")):
        m.append("jangkar_keakraban wajib {jenis nama_dikenal|wajah_ip|bunyi_tanda_tangan|"
                 "format_akrab_niche|tempat_dikenal, detik <=1, bukti berangka/kutipan} "
                 "(keakraban dulu, ronde 19:56; tanpa jangkar = risiko cold-start)")
    tw = k.get("twist_paruh_akhir") if isinstance(k.get("twist_paruh_akhir"), dict) else {}
    if not _alasan_brief(tw.get("tidak_berlaku_alasan_brief")):
        if not (isinstance(tw.get("teks"), str) and len(tw["teks"].strip()) >= 12
                and _num(tw.get("detik")) and dur and dur / 2 < tw["detik"] < dur):
            m.append("twist_paruh_akhir wajib {teks >=12 karakter, detik di paruh akhir klip} "
                     "atau tidak_berlaku_alasan_brief eksplisit (kebaruan kemudian, bukan di pembuka)")
    cta = k.get("cta_akhir") if isinstance(k.get("cta_akhir"), dict) else {}
    if not _alasan_brief(cta.get("tidak_berlaku_alasan_brief")):
        teks_cta = cta.get("teks") if isinstance(cta.get("teks"), str) else ""
        if cta.get("jenis") not in JENIS_CTA_AKHIR or len(teks_cta.strip()) < 8 \
                or not (_num(cta.get("detik")) and dur and dur - max(6.0, 0.3 * dur) <= cta["detik"] < dur):
            m.append("cta_akhir wajib {jenis follow_part2|kirim_ke_orang|rekap_nilai|save_demo|"
                     "tonton_lanjutan_brief, teks, detik di akhir klip} atau larangan eksplisit brief "
                     "(views tidak otomatis jadi engagement, data kita 1,3K views = 1 like)")
        if POLA_MINTA_LIKE.search(teks_cta) or POLA_COMMENT_BAIT.search(teks_cta):
            m.append("cta_akhir dilarang minta like/comment bait (terukur -60% likes / -8% views)")
    if dur and dur > 25 and not _alasan_brief(k.get("rehook_tidak_berlaku_alasan_brief")):
        rh = k.get("rehook_detik")
        if not (_num(rh) and 12 <= rh <= 20):
            m.append("klip >25 dtk wajib rehook_detik 12-20 (loop terbuka ditutup/dipertajam di tengah)")
    if k.get("varian_loop") is True and dur and dur > 15:
        m.append("varian_loop hanya klip aksi tunggal <=15 dtk (loop rate runtuh seiring durasi)")
    kj = k.get("cek_kejenuhan") if isinstance(k.get("cek_kejenuhan"), dict) else {}
    if not (_num(kj.get("jumlah_klip_sama")) and kj["jumlah_klip_sama"] >= 0 and bukti_sah(kj.get("bukti"))):
        m.append("cek_kejenuhan wajib {jumlah_klip_sama angka, bukti search hashtag/judul berangka}")
    elif kj["jumlah_klip_sama"] >= 3 and not (isinstance(kj.get("sudut_baru"), str)
                                              and len(kj["sudut_baru"].strip()) >= 12):
        m.append("momen jenuh >=3 klip sama wajib sudut_baru berarti (bukan ganti caption/border)")
    p2 = k.get("part2") if isinstance(k.get("part2"), dict) else {}
    if p2.get("is_part2") is True and not (_num(p2.get("kelipatan_median_part1"))
                                           and p2["kelipatan_median_part1"] >= 2):
        m.append("Part 2 hanya bila Part 1 >=2x median akun (di bawah itu terukur 0,36x)")
    tl = k.get("teks_layar") if isinstance(k.get("teks_layar"), dict) else {}
    mode_teks = tl.get("mode_subtitle")
    if mode_teks not in ("polos", "karaoke_brief", "tanpa_subtitle"):
        m.append("teks_layar.mode_subtitle wajib polos|karaoke_brief|tanpa_subtitle "
                 "(polos default; karaoke kalah di populasi 0,61x)")
    elif mode_teks == "karaoke_brief" and not _alasan_brief(tl.get("alasan_brief")):
        m.append("karaoke hanya bila brief menuntut (alasan_brief eksplisit); lirik K10 tetap wajib, gaya tampilnya polos")
    elif mode_teks == "tanpa_subtitle" and not _alasan_brief(tl.get("alasan_brief")):
        m.append("tanpa_subtitle wajib alasan_brief eksplisit (subtitle +5-12% watch time)")
    if mode_teks in ("polos", "karaoke_brief"):
        off = tl.get("offset_subtitle_ms")
        if not (_num(off) and abs(off) <= 150):
            m.append("offset_subtitle_ms wajib terukur |offset| <=150 ms (teks dini membocorkan punchline)")
        lebar = (probe or {}).get("lebar") or 1080
        cx = tl.get("subtitle_center_x_px")
        if not (_num(cx) and abs(cx - lebar / 2) <= max(10, 0.01 * lebar)):
            m.append(f"subtitle_center_x_px wajib center terukur ({lebar/2:g} +-10 px pada lebar {lebar})")
        tinggi = (probe or {}).get("tinggi") or 1920
        base = tl.get("subtitle_baseline_y_px")
        if not (_num(base) and 1220 * tinggi / 1920 <= base <= 1440 * tinggi / 1920):
            m.append("subtitle_baseline_y_px wajib zona aman UI 1220-1440 pada 1080x1920 (diskala tinggi)")
        dwell = tl.get("dwell_detik_per_baris")
        if not (_num(dwell) and dwell >= 1.2):
            m.append("dwell_detik_per_baris wajib >=1,2 dtk opasitas penuh")
        kon = tl.get("bukti_kontras_teks")
        mk = re.search(r"(\d+(?:[.,]\d+)?)\s*:\s*1\b", kon) if isinstance(kon, str) else None
        if not mk or float(mk.group(1).replace(",", ".")) < 4.5:
            m.append("bukti_kontras_teks wajib rasio lokal terburuk >=4,5:1")
    ab = k.get("audio_bahasa") if isinstance(k.get("audio_bahasa"), dict) else {}
    if ab.get("musik_latar") not in ("instrumental", "berlirik", "tanpa_musik_latar", "official_sound_utama"):
        m.append("audio_bahasa.musik_latar wajib instrumental|berlirik|tanpa_musik_latar|official_sound_utama")
    if ab.get("vo_di_atas_lirik") is not False:
        m.append("audio_bahasa.vo_di_atas_lirik wajib false (satu saluran bahasa per momen)")
    if ab.get("musik_latar") == "berlirik" and ab.get("ada_vo_atau_dialog") is True:
        m.append("musik latar berlirik di bawah VO/dialog ditolak (lirik = ucapan pesaing); pakai instrumental")
    sb = k.get("submit") if isinstance(k.get("submit"), dict) else {}
    if not (_num(sb.get("jendela_menit")) and sb["jendela_menit"] > 0
            and _num(sb.get("rencana_menit_sesudah_posting"))
            and 0 <= sb["rencana_menit_sesudah_posting"] <= sb["jendela_menit"]):
        m.append("submit wajib {jendela_menit papan/brief, rencana_menit_sesudah_posting <= jendela} "
                 "(Content Rewards 30 menit: lewat = tidak bisa submit, terbukti 31 Des)")
    # v0.34.23 ronde 1 Jan 01:56 dikenali sebagai orang, bukan iklan
    po = k.get("penanda_orang") if isinstance(k.get("penanda_orang"), list) else []
    jenis_po = {x.get("jenis") for x in po if isinstance(x, dict)
                and x.get("jenis") in JENIS_PENANDA_ORANG and bukti_sah(x.get("bukti"))}
    if len(jenis_po) < 2 and not _alasan_brief(k.get("penanda_orang_tidak_berlaku_alasan_brief")):
        m.append("penanda_orang wajib >=2 jenis berbeda ber-bukti {kata_ganti_peserta|"
                 "tatapan_atau_pov|reaksi_terdengar|konteks_nyata|tangan_pov} "
                 "(faceless tetap; <2 = terbaca iklan/agregator, ronde 1 Jan 01:56)")
    kg = k.get("kata_ganti") if isinstance(k.get("kata_ganti"), dict) else {}
    teks_kg = kg.get("teks") if isinstance(kg.get("teks"), str) else ""
    if kg.get("tujuan") == "you_keterlibatan":
        if not re.search(r"\b(you|your|yours)\b", teks_kg, re.I):
            m.append("kata_ganti you_keterlibatan wajib teks memuat you/your (you=komentar/keterlibatan)")
    elif kg.get("tujuan") == "i_share":
        if not re.search(r"\b(i|my|mine)\b", teks_kg, re.I):
            m.append("kata_ganti i_share wajib teks memuat I/my (I=kepemilikan/share, n=887)")
    elif not _alasan_brief(kg.get("tidak_berlaku_alasan_brief")):
        m.append("kata_ganti wajib {tujuan you_keterlibatan|i_share, teks persis} "
                 "atau larangan eksplisit brief; jangan campur dua tujuan dalam satu caption")
    tt2 = k.get("tatapan") if isinstance(k.get("tatapan"), dict) else {}
    jenis_c = tt2.get("jenis_campaign"); arah = tt2.get("arah")
    if jenis_c not in JENIS_CAMPAIGN_TATAPAN or arah not in (
            "langsung_kamera", "pov_bukti", "tidak_langsung", "tanpa_wajah") \
            or not bukti_sah(tt2.get("bukti")):
        m.append("tatapan wajib {jenis_campaign, arah langsung_kamera|pov_bukti|tidak_langsung|"
                 "tanpa_wajah, bukti detik} (arah dipilih per jenis, ronde 1 Jan 01:56)")
    elif jenis_c == "edukasi_aplikasi_fintech" and arah not in ("langsung_kamera", "pov_bukti") \
            and not _alasan_brief(tt2.get("tidak_berlaku_alasan_brief")):
        m.append("edukasi/aplikasi/fintech wajib tatapan langsung/POV bukti di pembuka "
                 "(+59% view-rate 3 dtk contoh edukasi) atau larangan eksplisit brief")
    elif jenis_c == "gaya_hidup_produk" and arah != "tidak_langsung" \
            and not _alasan_brief(tt2.get("tidak_berlaku_alasan_brief")):
        m.append("gaya hidup/produk wajib tatapan tidak langsung menikmati produk "
                 "(+44% CTR contoh produk) atau larangan eksplisit brief")
    if tt2.get("wajah_sangat_dekat_mengancam") is True and jenis_c != "film_horor_thriller":
        m.append("wajah sangat dekat + tatapan langsung mengancam hanya horor/thriller "
                 "(menukar likeability dengan ancaman)")
    rt = k.get("reaksi_terdengar") if isinstance(k.get("reaksi_terdengar"), dict) else {}
    if rt.get("laugh_track_stok") is not False:
        m.append("reaksi_terdengar.laugh_track_stok wajib false (tawa posed separuh efek; "
                 "yang bekerja spontan in-group +15-20%)")
    if rt.get("ada") is True:
        if not (_num(rt.get("detik")) and dur and 0 <= rt["detik"] < dur and bukti_sah(rt.get("bukti"))):
            m.append("reaksi_terdengar ada=true wajib detik + bukti gasp/tawa/teriakan asli")
    elif not _alasan_brief(rt.get("tidak_berlaku_alasan_brief")):
        m.append("reaksi_terdengar wajib ada=true berdetik, atau tidak_berlaku_alasan_brief "
                 "(jenis tanpa reaksi komedi/film); reaksi senyap membuang jalur paling menular")
    ar = k.get("arousal") if isinstance(k.get("arousal"), dict) else {}
    if ar.get("emosi") not in EMOSI_AROUSAL or not bukti_sah(ar.get("bukti")):
        m.append("arousal wajib {emosi kagum|kemarahan|kecemasan|nilai_praktis|sedih_relaks|"
                 "netral, bukti} (share digerakkan arousal, bukan valensi)")
    elif ar["emosi"] in ("kagum", "kemarahan", "kecemasan"):
        if not (_num(ar.get("detik_dibayar")) and dur and 0 < ar["detik_dibayar"] < dur):
            m.append("hook arousal tinggi wajib detik_dibayar payoff (tidak dibayar = "
                     "ditagih sinyal kepuasan/not interested)")
    elif ar["emosi"] == "sedih_relaks" and ar.get("ekspektasi_metrik") != "likes_save_bukan_share":
        m.append("emosi sedih_relaks wajib ekspektasi_metrik likes_save_bukan_share "
                 "(kesedihan -16% peluang share)")
    # v0.34.23 ronde 1 Jan 07:56 kompleksitas/prosodi/file sajian
    f0 = k.get("frame0_objek") if isinstance(k.get("frame0_objek"), dict) else {}
    if f0.get("jumlah_objek_bersaing") != 1 or f0.get("elemen_grafis_objek_kedua") is not False \
            or not bukti_sah(f0.get("bukti")):
        m.append("frame0_objek wajib {jumlah_objek_bersaing 1, elemen_grafis_objek_kedua false, "
                 "bukti frame-0} (objek bersaing negatif 880 iklan; latar tekstur boleh kaya)")
    if f0.get("campaign_produk") is True and f0.get("wajah_besar_saat_bukti_produk") is not False:
        m.append("campaign produk wajib wajah_besar_saat_bukti_produk false "
                 "(wajah +0,121 likes tapi -0,360 perhatian produk)")
    tb = k.get("transkrip_buta") if isinstance(k.get("transkrip_buta"), dict) else {}
    if tb.get("dibaca_utuh") is not True or not bukti_sah(tb.get("bukti")):
        m.append("transkrip_buta wajib {dibaca_utuh true, bukti skor/catatan tanpa gambar} "
                 "(transkrip utuh memilih hit 70% vs judul 56%)")
    if not (isinstance(tb.get("entitas_spesifik"), str) and len(tb["entitas_spesifik"].strip()) >= 3) \
            and not _alasan_brief(tb.get("tidak_berlaku_alasan_brief")):
        m.append("transkrip_buta.entitas_spesifik wajib nama alat/entitas/masalah spesifik "
                 "di overlay/judul (43% vs 24%) atau larangan eksplisit brief")
    if not (_num(tb.get("frasa_kasual_template_per_1000")) and tb["frasa_kasual_template_per_1000"] >= 0):
        m.append("transkrip_buta.frasa_kasual_template_per_1000 wajib angka terhitung "
                 "(satu-satunya dari 94 ukuran yang bertahan: hit +-8 vs 9,5)")
    pr2 = k.get("prosodi") if isinstance(k.get("prosodi"), dict) else {}
    if pr2.get("register") not in ("tenang_rendah", "hidup_tinggi", "tengah_brief", "tanpa_vo") \
            or not bukti_sah(pr2.get("bukti")):
        m.append("prosodi wajib {register tenang_rendah|hidup_tinggi|tengah_brief|tanpa_vo, bukti} "
                 "(prosodi bentuk U: tengah datar yang kalah, 40.742 observasi)")
    elif pr2["register"] == "tengah_brief" and not _alasan_brief(pr2.get("alasan_brief")):
        m.append("prosodi tengah hanya bila suara dikunci brief (alasan_brief eksplisit); "
                 "TTS tengah netral bukan pilihan bebas")
    if pr2.get("lapisan_kasar_konstan") is not False:
        m.append("prosodi.lapisan_kasar_konstan wajib false (brightness/ZCR rata-rata negatif, "
                 "varians mengikuti isi yang positif)")
    eks = k.get("ekspor") if isinstance(k.get("ekspor"), dict) else {}
    if eks.get("generasi_ekspor") != 1:
        m.append("ekspor.generasi_ekspor wajib 1 dari master (re-encode 5 generasi "
                 "PSNR 41,57->37,50 dB; jangan ekspor ulang hasil ekspor)")
    if not (_num(eks.get("bitrate_mbps")) and 0 < eks["bitrate_mbps"] <= 20):
        m.append("ekspor.bitrate_mbps wajib angka <=20 tercatat (median sajian TikTok "
                 "1,1 Mbit/s; bitrate raksasa tidak sampai penonton)")
    if eks.get("rencana_cek_versi_sajian") is not True:
        m.append("ekspor.rencana_cek_versi_sajian wajib true (cek resolusi/bitrate yang "
                 "disajikan platform sesudah posting, bukan hanya file ekspor)")

    # v0.34.24 ronde 1 Jan 13:56 peristiwa mengalahkan pembicara
    bu = k.get("beban_ucapan") if isinstance(k.get("beban_ucapan"), dict) else {}
    kar = bu.get("karakter_ucapan")
    if not (_num(kar) and kar >= 0 and bukti_sah(bu.get("bukti"))):
        m.append("beban_ucapan wajib {karakter_ucapan terhitung, bukti transkrip} "
                 "(ucapan <40 karakter median 123 rb vs bicara terus 68 rb, 176.367 TikTok [T])")
    elif kar >= 40 and not _alasan_brief(bu.get("alasan_brief_atau_dialog")):
        m.append("ucapan >=40 karakter wajib alasan_brief_atau_dialog eksplisit "
                 "(VO penuh konfigurasi kalah jangkauan; brief menang dicatat risiko)")
    sp = k.get("subjek_perbuatan") if isinstance(k.get("subjek_perbuatan"), dict) else {}
    if sp.get("jenis") not in ("orang_berbuat", "kerumunan_beraksi", "tangan_pov",
                               "hewan_beraksi", "objek_peristiwa", "bicara_kamera",
                               "layar_tanpa_orang") or not bukti_sah(sp.get("bukti")):
        m.append("subjek_perbuatan wajib {jenis orang_berbuat|kerumunan_beraksi|tangan_pov|"
                 "hewan_beraksi|objek_peristiwa|bicara_kamera|layar_tanpa_orang, bukti frame-0} "
                 "(orang berbuat 1,80x vs bicara kamera 0,75x, 38.872 TikTok [T])")
    elif sp["jenis"] in ("bicara_kamera", "layar_tanpa_orang") \
            and not _alasan_brief(sp.get("alasan_brief")):
        m.append("subjek bicara_kamera/layar_tanpa_orang hanya tuntutan eksplisit brief "
                 "(slideshow statis konfigurasi terlemah; brief menang dicatat risiko)")
    jp = k.get("jeda_payoff") if isinstance(k.get("jeda_payoff"), dict) else {}
    if jp.get("mode") == "jeda_terencana":
        if not (_num(jp.get("detik_mulai")) and _num(jp.get("durasi_detik"))
                and 0.5 <= jp["durasi_detik"] <= 1.0 and jp.get("room_tone") is True
                and jp.get("hening_digital") is False
                and _num(jp.get("detik_payoff")) and dur
                and jp["detik_mulai"] + jp["durasi_detik"] <= jp["detik_payoff"] < dur
                and bukti_sah(jp.get("bukti"))):
            m.append("jeda_terencana wajib {detik_mulai, durasi 0,5-1 dtk, room_tone true, "
                     "hening_digital false, detik_payoff sesudah jeda, bukti waveform}")
    elif jp.get("mode") == "masuk_build_official":
        if not bukti_sah(jp.get("bukti")):
            m.append("masuk_build_official wajib bukti titik masuk segmen di build, bukan tepat di drop")
    elif not _alasan_brief(jp.get("tidak_berlaku_alasan_brief")):
        m.append("jeda_payoff wajib mode jeda_terencana|masuk_build_official ber-bukti "
                 "atau tidak_berlaku_alasan_brief (antisipasi terpisah dari payoff)")
    zi = k.get("zoom_isi") if isinstance(k.get("zoom_isi"), dict) else {}
    pasangan_zoom = {("aksi_bukti", "zoom_in"), ("tempat_suasana", "zoom_out")}
    if zi.get("arah") == "tanpa_zoom":
        if not bukti_sah(zi.get("bukti")):
            m.append("zoom_isi tanpa_zoom wajib bukti (zoom asal bergerak dihapus)")
    elif (zi.get("isi"), zi.get("arah")) not in pasangan_zoom \
            and not _alasan_brief(zi.get("alasan_brief")):
        m.append("zoom_isi wajib isi aksi_bukti->zoom_in / tempat_suasana->zoom_out ber-bukti "
                 "atau alasan_brief (arah zoom mengikuti isi, 5 studi [T])")
    elif not bukti_sah(zi.get("bukti")):
        m.append("zoom_isi wajib bukti arah + isi")
    pa = k.get("puncak_akhir") if isinstance(k.get("puncak_akhir"), dict) else {}
    if not (_num(pa.get("detik_puncak")) and dur and 0 < pa["detik_puncak"] < dur
            and bukti_sah(pa.get("bukti_puncak"))):
        m.append("puncak_akhir wajib {detik_puncak, bukti_puncak momen terkuat} "
                 "(penonton mengingat puncak+akhir, bukan rata-rata)")
    if pa.get("akhir_jenis") not in ("puncak", "reaksi_payoff", "reaksi_payoff_dengan_cta"):
        m.append("puncak_akhir.akhir_jenis wajib puncak|reaksi_payoff|reaksi_payoff_dengan_cta "
                 "(ekor penjelasan/logo sesudah puncak ditolak; CTA menempel reaksi)")
    elif not (_num(pa.get("detik_akhir")) and dur and dur - 2.0 <= pa["detik_akhir"] < dur):
        m.append("puncak_akhir.detik_akhir wajib di 2 dtk terakhir klip")

    # v0.34.25 ronde 1 Jan 19:56 taruhan terukur yang bergerak
    tt3 = k.get("taruhan_terukur") if isinstance(k.get("taruhan_terukur"), dict) else {}
    if tt3.get("angka_karangan") is not False or tt3.get("timer_palsu") is not False:
        m.append("taruhan_terukur.angka_karangan + timer_palsu wajib false "
                 "(presisi hanya sah dari footage/brief; timer reset = dark pattern)")
    if tt3.get("mode") == "tanpa_taruhan":
        if not _alasan_brief(tt3.get("alasan_tanpa_taruhan")):
            m.append("tanpa_taruhan wajib alasan_tanpa_taruhan eksplisit footage/brief "
                     "(tidak ada skor/harga/peringkat asli; jangan karang angka demi penghitung)")
    elif tt3.get("mode") == "ada_taruhan":
        nilai_awal = tt3.get("nilai_awal") if isinstance(tt3.get("nilai_awal"), str) else ""
        if tt3.get("jenis") not in ("skor", "timer_nyata", "peringkat", "harga",
                                    "sisa_percobaan", "jarak_target") \
                or not re.search(r"\d", nilai_awal) \
                or tt3.get("sumber") not in ("footage", "brief", "layar_asli") \
                or not bukti_sah(tt3.get("bukti_asal")):
            m.append("ada_taruhan wajib {jenis skor|timer_nyata|peringkat|harga|"
                     "sisa_percobaan|jarak_target, nilai_awal berangka, sumber "
                     "footage|brief|layar_asli, bukti_asal} (angka presisi asli, bukan superlatif)")
        tampil = tt3.get("detik_tampil"); reveal = tt3.get("detik_reveal")
        if not (_num(tampil) and 0 <= tampil <= 3.0 and _num(reveal) and dur
                and tampil < reveal < dur):
            m.append("taruhan wajib detik_tampil <=3 dan detik_reveal sesudahnya di klip sama "
                     "(tebakan dibayar di klip ini, bukan Part 2/komentar)")
        if tt3.get("jenis") == "timer_nyata" and tt3.get("deadline_nyata") is not True:
            m.append("timer_nyata wajib deadline_nyata true dari adegan/brief "
                     "(kelangkaan waktu d=0,31 niat beli saja; timer hiasan ditolak)")
        if not isinstance(tt3.get("keadaan_awal_bergerak"), bool) \
                or not bukti_sah(tt3.get("bukti_keadaan_awal")):
            m.append("taruhan wajib keadaan_awal_bergerak bool + bukti_keadaan_awal "
                     "(endowed progress dicatat; mulai 0-0 sah hanya tercatat sadar)")
        ubah = tt3.get("perubahan") if isinstance(tt3.get("perubahan"), list) else []
        ubah_sah = [x for x in ubah if isinstance(x, dict) and _num(x.get("detik"))
                    and dur and 0 < x["detik"] < dur
                    and isinstance(x.get("nilai"), str) and re.search(r"\d", x["nilai"])]
        if not ubah_sah:
            m.append("taruhan wajib perubahan >=1 {detik, nilai berangka} "
                     "(angka diam = klaim; yang bergerak alasan bertahan)")
        elif dur and dur > 15 and not any(dur / 3 <= x["detik"] <= 2 * dur / 3 for x in ubah_sah) \
                and not _alasan_brief(tt3.get("alasan_tanpa_anak_tangga_tengah")):
            m.append("klip >15 dtk wajib satu perubahan di sepertiga tengah atau alasan eksplisit "
                     "(titik tengah zona bahaya goal-gradient; pecah anak tangga terukur)")
        pb = tt3.get("penanda_bunyi") if isinstance(tt3.get("penanda_bunyi"), dict) else {}
        if pb.get("mode") not in ("penanda_sama", "bunyi_sumber_official",
                                  "brief_larang_audio_tambahan") or not bukti_sah(pb.get("bukti")):
            m.append("penanda_bunyi wajib {mode penanda_sama|bunyi_sumber_official|"
                     "brief_larang_audio_tambahan, bukti} (perubahan keadaan terdengar; "
                     "official sound terkunci jangan ditimpa)")
        if tt3.get("caption_tebakan") is True and tt3.get("minta_skor_komentar") is not False:
            m.append("caption tebakan wajib minta_skor_komentar false "
                     "(prediksi diikat taruhan + reveal klip sama, bukan comment bait)")
    else:
        m.append("taruhan_terukur wajib mode ada_taruhan|tanpa_taruhan ber-bukti "
                 "(seleksi segmen ronde 19:56; tanpa deklarasi = TAHAN)")
    # v0.34.26 ronde 2 Jan 01:56 klip sensorik ASMR
    sn = k.get("sensorik") if isinstance(k.get("sensorik"), dict) else {}
    if sn.get("klaim_besar") is not False:
        m.append("sensorik.klaim_besar wajib false (klaim besar 4,8% tembus 2x; "
                 "hook janji proses/nama tekstur konkret)")
    if sn.get("mode") == "tanpa_sensorik":
        if not _alasan_brief(sn.get("alasan_tanpa_sensorik")):
            m.append("tanpa_sensorik wajib alasan_tanpa_sensorik eksplisit footage/brief "
                     "(tidak ada bunyi khas + proses berubah; jangan paksa format sensorik)")
    elif sn.get("mode") == "ada_sensorik":
        if sn.get("bunyi_jenis") not in ("klik", "potong", "tuang", "pecah", "dengung",
                                         "manipulasi_objek") \
                or not bukti_sah(sn.get("bukti_bunyi")) \
                or not (_num(sn.get("detik_bunyi")) and 0 <= sn["detik_bunyi"] <= 1.0):
            m.append("ada_sensorik wajib {bunyi_jenis klik|potong|tuang|pecah|dengung|"
                     "manipulasi_objek, detik_bunyi <=1, bukti_bunyi} "
                     "(satu bunyi khas dinamai di detik pertama)")
        if sn.get("frame0_jenis") not in ("tekstur_closeup", "tangan_bergerak") \
                or not bukti_sah(sn.get("bukti_frame0")):
            m.append("sensorik frame-0 wajib tekstur_closeup|tangan_bergerak ber-bukti "
                     "(34,6% tembus 2x vs bicara kamera 11,8%; bukan logo)")
        if sn.get("hook_teks_jenis") not in ("janji_proses", "nama_tekstur") \
                or not bukti_sah(sn.get("bukti_hook_teks")):
            m.append("hook teks sensorik wajib janji_proses|nama_tekstur ber-bukti "
                     "(39,1% tembus 2x vs klaim besar 4,8%)")
        if sn.get("proses_selesai_jenis") not in ("penuh", "terpotong", "pecah_terakhir",
                                                 "tugas_selesai") \
                or not (_num(sn.get("detik_proses_selesai")) and dur
                        and sn.get("detik_bunyi", 0) < sn["detik_proses_selesai"] < dur) \
                or not bukti_sah(sn.get("bukti_proses_selesai")):
            m.append("sensorik wajib proses selesai terlihat {jenis penuh|terpotong|"
                     "pecah_terakhir|tugas_selesai, detik di klip sama, bukti} "
                     "(pegang-putar/tapping tanpa tujuan = demo 1,03x ditolak)")
        if sn.get("bunyi_mulut_hook") is True and not _alasan_brief(sn.get("alasan_bunyi_mulut")):
            m.append("bunyi mulut/kunyah hook hanya niche makanan pilihan sadar beralasan "
                     "(pemicu ASMR terlemah 20%, misofonia +-18% populasi)")
        if sn.get("musik_latar_mode") not in ("diturunkan", "dimatikan",
                                              "official_terkunci", "brief_mengatur") \
                or not bukti_sah(sn.get("bukti_musik_latar")):
            m.append("musik latar sensorik wajib mode diturunkan|dimatikan|"
                     "official_terkunci|brief_mengatur ber-bukti "
                     "(bunyi khas dominan; official terkunci jangan ditimpa)")
    else:
        m.append("sensorik wajib mode ada_sensorik|tanpa_sensorik ber-bukti "
                 "(seleksi segmen ronde 01:56; tanpa deklarasi = TAHAN)")
    # v0.34.27 ronde 2 Jan 07:56 humor dan tawa
    hm = k.get("humor") if isinstance(k.get("humor"), dict) else {}
    if hm.get("laugh_track_buatan") is not False:
        m.append("humor.laugh_track_buatan wajib false (tawa posed +10% lab, "
                 "melemah bila ketahuan, nol di uji Scrubs; tawa asli +15-20%)")
    if hm.get("banner_bocorkan_punchline") is not False:
        m.append("humor.banner_bocorkan_punchline wajib false (kata punchline tepat "
                 "sebelum momen menurunkan penilaian lucu; banner menyebut situasi)")
    if hm.get("mode") == "tanpa_humor":
        if not _alasan_brief(hm.get("alasan_tanpa_humor")):
            m.append("tanpa_humor wajib alasan_tanpa_humor eksplisit footage/brief "
                     "(momen bukan humor; jangan paksa lelucon tempelan)")
    elif hm.get("mode") == "ada_humor":
        if hm.get("jenis") not in ("fisik", "status_reversal", "kata",
                                   "dialog_cepat", "deadpan") \
                or not bukti_sah(hm.get("bukti_jenis")):
            m.append("ada_humor wajib {jenis fisik|status_reversal|kata|dialog_cepat|"
                     "deadpan, bukti_jenis}")
        if hm.get("jenis") in ("kata", "dialog_cepat", "deadpan") \
                and hm.get("bahasa_akun_sama_sumber") is not True:
            m.append("humor kata/dialog cepat/deadpan hanya akun bahasa sumber "
                     "(subtitle tidak menyelamatkan; fisik/status reversal yang lintas bahasa)")
        if not bukti_sah(hm.get("norma_dilanggar")) \
                or not bukti_sah(hm.get("alasan_aman")):
            m.append("ada_humor wajib {norma_dilanggar, alasan_aman} ber-bukti "
                     "(benign violation: melanggar norma tapi terasa aman)")
        if hm.get("tawa_asli_mode") not in ("dipertahankan", "tidak_ada_di_footage",
                                            "brief_mengatur") \
                or not bukti_sah(hm.get("bukti_tawa_asli")):
            m.append("tawa asli wajib mode dipertahankan|tidak_ada_di_footage|"
                     "brief_mengatur ber-bukti (jangan potong tawa asli demi durasi)")
        if hm.get("tawa_asli_mode") == "dipertahankan" and not (
                _num(hm.get("detik_punchline")) and _num(hm.get("detik_tawa_selesai"))
                and dur and 0 <= hm["detik_punchline"] < hm["detik_tawa_selesai"] <= dur):
            m.append("tawa dipertahankan wajib detik_punchline < detik_tawa_selesai "
                     "di dalam durasi klip")
        if hm.get("timing_diutak_atik") is not False:
            m.append("humor.timing_diutak_atik wajib false (jeda pra-punchline "
                     "200-1800 ms tidak mengubah penilaian lucu; potong batas luar saja)")
        if hm.get("produk_mode") not in ("bukan_produk", "lelucon_masalah_produk",
                                         "lelucon_hasil_produk", "brief_mengatur") \
                or not bukti_sah(hm.get("bukti_produk_mode")):
            m.append("humor produk wajib mode bukan_produk|lelucon_masalah_produk|"
                     "lelucon_hasil_produk|brief_mengatur ber-bukti "
                     "(attention r=0,416 tapi kredibilitas/ingatan brand turun bila tempelan)")
    else:
        m.append("humor wajib mode ada_humor|tanpa_humor ber-bukti "
                 "(seleksi segmen ronde 07:56; tanpa deklarasi = TAHAN)")

    # v0.34.28 ronde 2 Jan 13:56 ketegangan dan horor
    tg = k.get("ketegangan") if isinstance(k.get("ketegangan"), dict) else {}
    if tg.get("infrasound_buatan") is not False:
        m.append("ketegangan.infrasound_buatan wajib false (bukti lore, speaker HP "
                 "tidak mereproduksi <20Hz; drone sub-bass buatan ditolak)")
    if tg.get("banner_penjelas_adegan") is not False:
        m.append("ketegangan.banner_penjelas_adegan wajib false (teks horor pemenang "
                 "dilema personal atau tanpa teks; banner penjelas di tengah kalah)")
    if tg.get("dampak_grafis_jualan") is not False:
        m.append("ketegangan.dampak_grafis_jualan wajib false (kecemasan diteruskan "
                 "+21% share, jijik tidak signifikan; jual masa menunggu)")
    if tg.get("mode") == "tanpa_ketegangan":
        if not _alasan_brief(tg.get("alasan_tanpa_ketegangan")):
            m.append("tanpa_ketegangan wajib alasan eksplisit footage/brief "
                     "(momen bukan horor/bahaya; jangan paksa jumpscare)")
    elif tg.get("mode") == "ada_ketegangan":
        mulai, payoff = tg.get("detik_masa_menunggu_mulai"), tg.get("detik_payoff")
        if not (_num(mulai) and _num(payoff) and dur and 0 <= mulai < payoff < dur
                and payoff - mulai >= 2.0 and bukti_sah(tg.get("bukti_masa_menunggu"))):
            m.append("ada_ketegangan wajib masa menunggu >=2 dtk sebelum detik_payoff "
                     "ber-bukti (suspense berkelanjutan yang menahan, bukan jumpscare)")
        if tg.get("frame0_jenis") not in ("wajah_takut_tatapan_keluar", "ruang_gelap_negatif",
                                          "ancaman_belum_terlihat", "brief_mengatur") \
                or not bukti_sah(tg.get("bukti_frame0")):
            m.append("frame-0 ketegangan wajib wajah_takut_tatapan_keluar|ruang_gelap_"
                     "negatif|ancaman_belum_terlihat|brief_mengatur ber-bukti "
                     "(ancaman penuh-terang frame-0 = payoff tanpa ketegangan)")
        if tg.get("teks_mode") not in ("dilema_personal", "tanpa_teks_penjelasan",
                                       "brief_mewajibkan_teks") \
                or not bukti_sah(tg.get("bukti_teks_mode")):
            m.append("teks ketegangan wajib dilema_personal|tanpa_teks_penjelasan|"
                     "brief_mewajibkan_teks ber-bukti (dua kutub pemenang format)")
        if tg.get("audio_mode") not in ("lingkungan_ke_hening", "official_terkunci",
                                        "brief_mengatur") \
                or not bukti_sah(tg.get("bukti_audio_mode")):
            m.append("audio ketegangan wajib lingkungan_ke_hening|official_terkunci|"
                     "brief_mengatur ber-bukti (bunyi lingkungan dipindai, tipis ke "
                     "nyaris-hening, satu stinger asli; official terkunci jangan ditimpa)")
    else:
        m.append("ketegangan wajib mode ada_ketegangan|tanpa_ketegangan ber-bukti "
                 "(seleksi segmen ronde 13:56; tanpa deklarasi = TAHAN)")
    ks = k.get("kesesuaian") if isinstance(k.get("kesesuaian"), dict) else {}
    if ks.get("kata_kasar_kuat_tertulis") is not False:
        m.append("kesesuaian.kata_kasar_kuat_tertulis wajib false (overlay/banner/judul/caption/cover)")
    if ks.get("grafis_sugestif_teregulasi") is True and not bukti_sah(ks.get("catatan_plafon")):
        m.append("grafis/sugestif/teregulasi wajib catatan_plafon berangka sadar (breakout turun, bukan diam)")
    return m

def _cek_knowledge(g, probe, add):
    masalah = _masalah_knowledge(g, probe)
    if masalah:
        add("FAIL", "knowledge_terpilih", "; ".join(masalah))
    else:
        k = g["knowledge_terpilih"]
        add("PASS", "knowledge_terpilih",
            f"jangkar {k['jangkar_keakraban']['jenis']} {k['jangkar_keakraban']['detik']:g} dtk, "
            f"submit rencana {k['submit']['rencana_menit_sesudah_posting']:g}/"
            f"{k['submit']['jendela_menit']:g} menit, durasi {k['durasi_detik']:g} dtk")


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
    if len({json.dumps(ent, sort_keys=True) for _, _, ent in skips}) != 1:
        add("FAIL", "kelengkapan_platform", "owner_skip_platform beda antar formulir (wajib identik penuh)"); return out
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
    if len(brief_shas) != 1 or not all(isinstance(x, str) and re.fullmatch(r"[0-9a-fA-F]{64}", x) for x in brief_shas):
        add("FAIL", "kelengkapan_platform", "brief_sha256 checklist beda/hilang antar formulir (brief tidak sama)")
        return out
    for g in formulir:
        plat_g = normal_platform(g.get("platform"))[0]
        izin_g = g.get("izin_pemilik") if isinstance(g.get("izin_pemilik"), dict) else {}
        plat_izin_g = {normal_platform(x)[0] for x in (izin_g.get("platform") or [])} - {None}
        if not (isinstance(izin_g.get("nama"), str) and izin_g["nama"].strip().casefold() in PEMILIK_SAH
                and _parse_waktu(izin_g.get("waktu")) is not None
                and isinstance(izin_g.get("kutipan"), str) and len(izin_g["kutipan"].strip()) >= 8
                and plat_g in plat_izin_g):
            add("FAIL", "kelengkapan_platform", f"formulir {plat_g} izin pemilik tidak lengkap/sah"); return out
        masalah_knowledge = _masalah_knowledge(g)
        if masalah_knowledge:
            add("FAIL", "kelengkapan_platform",
                f"formulir {plat_g} knowledge_terpilih tidak sah: " + "; ".join(masalah_knowledge)); return out
        masalah_cover = _masalah_cover(g, plat_g)
        if masalah_cover:
            add("FAIL", "kelengkapan_platform",
                f"formulir {plat_g} cover_thumbnail tidak sah: " + "; ".join(masalah_cover)); return out
        if plat_g in PLATFORM_META and plat_g not in (_meta_dibuka_platform(g) or set()):
            add("FAIL", "kelengkapan_platform", f"formulir Meta {plat_g} tanpa meta_dibuka_pemilik"); return out
        if not (isinstance(g.get("link_posting"), str) and g["link_posting"].strip().startswith("https://")
                and str(g.get("status_posting") or "").strip().casefold() in STATUS_POSTING):
            add("FAIL", "kelengkapan_platform",
                f"formulir {plat_g} belum memuat link_posting https + status_posting terposting: batch belum selesai")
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
                qc_dikecualikan=False, ledger_posting=None, delegasi=None, brief_sha256=None,
                sekarang=None, brief_path=None):
    sekarang = sekarang or datetime.datetime.now(datetime.timezone.utc)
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
    if plat_efektif and plat_efektif not in PLATFORM_POSTING_SAH:
        add("FAIL", "platform_dikenal",
            f"platform {plat_efektif!r} tidak sah untuk posting (sah: {sorted(PLATFORM_POSTING_SAH)}; "
            "X/snapchat owner-skip, typo platform = TAHAN)")
    demand = _demand_platform(g)
    if demand is None:
        add("FAIL", "platform_demand_brief",
            "wajib daftar semua platform demand brief klip ini (mis. [\"tiktok\", \"instagram\"]); tanpa itu platform bisa kelupaan")
    elif plat_form and plat_form not in demand:
        add("FAIL", "platform_demand_brief", f"platform formulir {plat_form} tidak ada di demand {sorted(demand)}")
    else:
        aturan = (rules or {}).get("platforms") if isinstance(rules, dict) else None
        if rules is not None and not (isinstance(aturan, list) and aturan
                                      and all(normal_platform(x)[0] for x in aturan)):
            add("FAIL", "platform_demand_brief", "rules.platforms wajib daftar platform sah non-kosong")
        elif isinstance(aturan, list) and aturan:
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
        token_wajib = []
        if isinstance(rules, dict):  # N2 butir 3: hashtag wajib dari aturan, bukan hanya formulir
            for kunci in ("caption_must", "text_must", "must_text"):
                wajib += [t for t in (rules.get(kunci) or []) if isinstance(t, str) and t.startswith("#")]
                token_wajib += [t for t in (rules.get(kunci) or []) if isinstance(t, str) and t.strip() and not t.startswith("#")]
        token_hilang = [t for t in token_wajib if t.casefold() not in cap.casefold()]
        wajib = list({t.casefold(): t for t in wajib}.values())
        miss = [t for t in wajib if t.casefold() not in rendah]
        rentang = _jumlah_hashtag_sah(rules)
        if rentang is None:
            add("FAIL", "caption", "hashtag_jumlah_brief di berkas aturan tidak sah (angka, [min,maks], atau {min,maks})")
        elif not rentang[0] <= len(tags) <= rentang[1]:
            add("FAIL", "caption", f"{len(tags)} hashtag, wajib {rentang[0]}–{rentang[1]} spesifik"
                + (" (hashtag_jumlah_brief)" if rentang != (4, 5) else ""))
        elif len(set(rendah)) != len(rendah):
            add("FAIL", "caption", "hashtag ganda dilarang")
        elif any(t[1:].startswith(("fyp", "viral")) for t in rendah):
            add("FAIL", "caption", "#fyp/#viral (termasuk varian) dilarang acuan engagement")
        elif token_hilang:
            add("FAIL", "caption", "token caption_must brief hilang: " + ", ".join(token_hilang))
        elif miss:
            add("FAIL", "caption", "hashtag wajib brief hilang: " + ", ".join(miss))
        elif len(tags) > 5 and rentang[1] <= 5:
            add("FAIL", "caption", f"{len(tags)} hashtag >5 (IG maks 5 sejak Des 2025; nilai hashtag satuan persen)")
        elif any(w.casefold() in KATA_KASAR_KUAT_COVER
                 for w in re.findall(r"[\w'’-]+", cap, re.UNICODE)):
            add("FAIL", "caption", "kata kasar kuat tertulis di caption dilarang (plafon kesesuaian)")
        elif POLA_MINTA_LIKE.search(cap):
            add("FAIL", "caption", "caption dilarang minta like (terukur -60% likes)")
        elif POLA_COMMENT_BAIT.search(cap):
            add("FAIL", "caption", "caption dilarang comment/tag bait (terukur -8% views)")
        elif "?" not in cap and not re.search(r"\b(send|share|kirim|tag) (this|it|to|ke)\b", cap, re.I) \
                and not _alasan_brief(g.get("caption_tanpa_pertanyaan_alasan_brief")):
            add("FAIL", "caption", "caption wajib satu pertanyaan spesifik atau prompt kirim "
                                   "(+26,19% komentar) kecuali larangan eksplisit brief dicatat")
        else:
            add("PASS", "caption", f"persis, {len(tags)} hashtag, wajib brief ada, pertanyaan/prompt ada")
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
        if v == "tidak_berlaku" and nama in ("visual", "gabungan"):
            add("FAIL", f"kanal_{nama}", "visual/gabungan tidak boleh tidak_berlaku: wajib dinilai")
        elif v == "tidak_berlaku" and isinstance(e.get("tidak_berlaku_alasan"), str) and len(e["tidak_berlaku_alasan"].strip()) >= 12:
            add("PASS", f"kanal_{nama}", "tidak_berlaku beralasan")
        elif v != "lolos":
            add("FAIL", f"kanal_{nama}", f"vonis {v!r}: belum_dinilai/tahan = TAHAN")
        elif not _num(skor) or not 60 <= skor <= 100:
            add("FAIL", f"kanal_{nama}", f"skor {skor!r} di luar 60-100")
        else:
            add("PASS", f"kanal_{nama}", f"lolos {skor:g}")
    _cek_kanal_qc(g, qc, qc_dikecualikan, add, sha256)
    _cek_checklist_brief(g, demand, add, brief_sha256, owner_skip)
    if brief_path:
        cb_path = ((g.get("checklist_brief") or {}).get("brief_path")
                   if isinstance(g.get("checklist_brief"), dict) else None)
        if not (isinstance(cb_path, str) and os.path.basename(cb_path) == os.path.basename(str(brief_path))):
            add("FAIL", "checklist_brief", "brief_path checklist tidak cocok berkas --brief yang dicocokkan sha")
    _cek_geo_posting(g, caption, rules, add)
    _cek_cover(g, plat_form, add)
    _cek_knowledge(g, probe, add)
    waktu_izin, rencana = _cek_izin_sound_delegasi(g, plat_form, add, delegasi, sekarang)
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
    if not a.platform or not a.rules:
        ap.error("--platform dan --rules wajib mode gerbang (demand/hashtag/geo tidak boleh dicek tanpa aturan)")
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
                      ledger_posting=ledger_posting, delegasi=delegasi, brief_sha256=brief_sha,
                      brief_path=a.brief)
    for s, n, d in res: print(f"{s:4} {n}" + (f": {d}" if d else ""))
    v = verdict(res); print(f"VONIS GERBANG: {v}" + ("" if v == "LOLOS" else " — DILARANG POSTING"))
    if a.out:
        json.dump({"vonis": v, "hasil": [{"status": s, "cek": n, "detail": d} for s, n, d in res]},
                  open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0 if v == "LOLOS" else 1

if __name__ == "__main__":
    sys.exit(main())
