#!/usr/bin/env python3
"""taste_check.py — cek dan alat bantu EDITING (hook, cut, transisi, subtitle, bunyi, retensi, skor empat kanal) — v0.28.0 [T].
Aturan + rujukan: references/editing-hook-cut-transisi.md. Dipanggil qc_all.py (bila --project ada); bukan pipeline kedua.

STATUS HASIL. Cek taste = PASS/WARN; pengecualian penahan: kanal_lengkap/kanal_gagal/decision_log hilang = PENDING (T3 review 29 Des). Dua cek bukan taste melainkan larangan BRIEF, dan FAIL hanya bila
brief menyatakannya: `prohibitions.audio_tambahan: true` -> `audio_tambahan`; `prohibitions.efek_tambahan: true` -> `efek_tambahan`.
Aturan taste naik ke FAIL hanya dengan >=3 pasangan kontras diterima/ditolak + kontrol positif yang tetap lolos.

Pakai:
  taste_check.py cek     --project project.json [--brief brief.json] [--cards cards.json] [--video draft.mp4] [--out taste.json]
  taste_check.py ukur    --ref a.mp4 --ref b.mp4 [--format-lain c.mp4] [--klip draft.mp4] [--ambang 0.3] [--out ukur.json]
  taste_check.py lembar  --video draft.mp4 --out lembar.jpg [--n N]         contact sheet penuh 1 fps termasuk end card + daftar detiknya
  taste_check.py tonton  --video draft.mp4 --out-dir uji/                   salinan mute + audio-only untuk uji tonton
  taste_check.py penggal --asr transkrip.json [--ambang 0.30 0.60]          bandingkan pemenggalan kartu A/B (KANDIDAT, bukan cards.json)
Decision log: project.json kunci `decision_log` (berkas relatif ke project, atau objek); bentuk: templates/decision-log.example.json."""
import argparse, array, hashlib, json, math, os, re, statistics, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import qc_all
from render import parse_color

chk, lane_of, _num = qc_all.chk, qc_all.lane_of, qc_all._num
FPS = 30.0
SKOR_HOOK = ("janji_dibayar", "terbaca_mute", "pertanyaan_spesifik", "konteks_minimum", "gerak_frame0")   # masing-masing 0–2
FAKTOR = ("movement", "rhythm", "story", "emotion")
JENIS_HENING = ("diegetik", "menarik_perhatian", "sebelum_bunyi_penting", "subjektif", "teredam")
KELAS_BOCOR = ("kosong", "berulang", "membingungkan", "datar")
MODE_TONTON = ("normal", "mute", "audio_only", "frame_beku", "contact_sheet")
KANDIDAT_MIN = 3          # lock #34: tiga pembuka
MATCH_PUSAT, MATCH_ARAH = 0.02, 15.0   # beegnyc 07 [opini editor]: beda pusat ≤2% lebar frame, arah ≤15°
KECEPATAN = (0.8, 1.25)   # beegnyc 08 [sintesis]: rasio kecepatan masuk÷keluar
LAGU_TOL = 2 / FPS        # beegnyc 37 [usulan uji]: aksi ≤2 frame dari aksen
KONTRAS_MIN = 4.5
# [T] hook_piksel: fraksi piksel sewarna teks (jarak RGB <= JARAK; warna tak dikenal -> luma >= TERANG) di kotak hook frame 0.
# Diukur video sintetis 27 Des 2026 (kartu hook 2 baris size 48 + kotak): ter-render 14% (latar gelap) – 27% (latar putih);
# kosong polos 0% (gelap) / 100% (putih). MIN menangkap tidak-ter-render/terpotong habis; di atas MAKS latar menyatu warna teks,
# goresan teks tidak bisa dibuktikan dari piksel. Belum dikalibrasi ke footage nyata -> WARN/PASS saja, tidak pernah FAIL.
HOOK_PIKSEL_MIN, HOOK_PIKSEL_MAKS, HOOK_PIKSEL_JARAK, HOOK_PIKSEL_TERANG = 0.01, 0.50, 80, 200
HENING_DB, HENING_MIN = -50, 0.5
BEKU_MIN = 0.5
KATA_TEPI = 0.08          # potongan sedalam ini di dalam kata (menurut ≥2 ASR) = kata terpotong
KONTRAS_NAIK = 3
# [T] v0.15.0 rubrik hook tiga kanal 0-100 (references/editing-hook-cut-transisi.md §2a): bobot usulan, belum dikalibrasi retensi.
KANAL_MAKS = {"seen": 35, "said": 30, "text": 20, "selaras": 15}
KANAL_MIN = {"seen": 12, "said": 10, "text": 8, "selaras": 8}   # di bawah ini kanal dianggap kosong/lemah -> WARN
HOOK_TOTAL_MIN = 55   # pita: <55 miss, 55-74 sedang, >=75 kuat [T]
# [T] v0.19.0 kelengkapan cerita (references/editing-hook-cut-transisi.md §3c, masukan pemilik 27 Des 2026 atas 4 klip Cloud Girl v0.18):
PREMIS_SAMPAI = 3.0   # premis tokoh+taruhan terbaca dalam 3 dtk pertama
NAPAS_END_CARD = 0.25 # napas audio-visual sebelum end card bersuara
TAHAN_REAKSI = 0.3    # §7a.7(b): di bawah ini TAHAN reaksi payoff
REAKSI_WARN = 1.0     # §7a.7(b) [T, satu contoh]: 0,3-<1,0 WARN wajib alasan+bukti emosi selesai
SELISIH_CATAT = 1.0   # §7a.7(d): selisih sumber di atas ini wajib catatan selisih_sumber
NAPAS_SAMBUNGAN = 0.30  # §7a.7(e) [T, satu contoh pemilik klip-4 revisi verdict]: jeda antar kalimat dari sumber tak menerus
JL_OFFSET = (0.1, 1.0)  # besar offset J/L-cut [T]; tanda: J negatif, L positif
TEKNIK = ("match_cut", "cutaway_reaksi", "insert_shot", "parallel_cut", "speed_ramp", "freeze_frame", "crossfade_audio", "cold_open_flashback", "smash_cut", "jump_cut", "whip_pan", "motivated_cut", "eyeline_match", "action_match", "sound_bridge", "j_cut", "l_cut", "marker_penunjuk")  # v0.34.22: marker bulatan merah penunjuk subjek, perintah pemilik  # v0.23.0: J/L setara di blok teknik (blok jl_cut lama tetap dibaca)
# [T] v0.23.0 sambungan audio dan peta sambungan. Belum dikalibrasi ke penonton; semuanya WARN.
LUBANG_DB = 20.0        # dip sedalam ini di sambungan = lubang
LUBANG_MIN = 0.01       # dtk minimal di bawah ambang (model data); fade anti-klik 10-20 md tidak dihitung
CELAH_TOL = 0.005       # selisih pembulatan at+dur antar item yang masih dianggap menempel
TUMPUK_MIN = 0.05       # dua kata bertimpa lebih dari ini = bertumpuk
OVERLAP_PANJANG = 0.5   # tanpa ASR, overlap dua suara berbeda lebih dari ini = dengar ulang
LOMPATAN_BESAR = 20.0   # lompatan maju di sumber yang sama; kalibrasi n=1 (cacat 25,4 dtk)
TEKNIK_EFEK = ("speed_ramp", "freeze_frame", "marker_penunjuk")  # efek visual: kalah oleh prohibitions.efek_tambahan
FREEZE_MAKS = 1.0  # freeze frame singkat [T]
# [T] v0.24.0 skor empat kanal sesudah render (references/editing-hook-cut-transisi.md §7a; usul Sonnet disetujui pemilik
# 28 Des 2026): naskah/audio/visual/gabungan, tiap kanal 0-100 dari empat butir @25, lolos >=60 tanpa veto,
# TANPA skor total/bobot antar kanal, vonis klip = kanal terburuk (vektor). Visual divonis per segmen;
# veto = segmen menerus >=0,5 dtk yang tidak menyampaikan apa-apa (di luar end card), contoh klip-1 ronde-4
# 21,9-22,6 dtk. Mesin hanya menandai kandidat segmen; penilai memvonis dengan bukti frame. Semua WARN.
KANAL4 = ("naskah", "audio", "visual", "gabungan")
KANAL4_BUTIR = {"naskah": ("premis", "rantai_sebab", "payoff", "berdiri_sendiri"),
                "audio": ("jelas", "sambungan", "energi", "pembicara_dikenali"),
                "visual": ("subjek_terbaca", "ada_peristiwa", "sebab_terlihat", "tanpa_ulangan"),
                "gabungan": ("gambar_ucapan", "timing", "teks_terbaca", "judul_payoff")}
KANAL4_MIN = 60
KANAL4_VONIS = ("lolos", "tahan", "belum_dinilai", "tidak_berlaku")
VETO_VISUAL_MIN = 0.5   # segmen visual gagal menerus selama ini = veto [T]
ENTROPI_POLOS = 0.35    # entropi frame ternormalisasi serendah ini = bidang polos [T]
ENTROPI_TURUN = 0.15    # atau turun sejauh ini di bawah median klip [T, klip-1 ronde-4: median 0,88, 22,0-22,5 dtk 0,71/0,53/0,71]
ENTROPI_FPS = 4
# px pada 1080x1920. Angka dari dua repo skill, BUKAN dokumen resmi platform; nama platform memakai gabungan terketat
# sampai dikalibrasi dengan tangkapan layar asli.
AREA = {"gabungan": dict(atas=270, bawah=480, kanan=173, kiri=60), "claude-shorts": dict(atas=154, bawah=480, kanan=173, kiri=0),
        "reel-skills": dict(atas=269, bawah=384, kanan=60, kiri=60)}
AREA.update({p: AREA["gabungan"] for p in ("tiktok", "instagram", "youtube_shorts", "facebook")})

def _d(x): return x if isinstance(x, dict) else {}
def _l(x): return [y for y in x if isinstance(y, dict)] if isinstance(x, list) else []
def _isi(x, n=8): return isinstance(x, str) and len(x.strip()) >= n and not x.strip().startswith("<")   # `<...>` = penampung templat
def _titik(p): return isinstance(p, (list, tuple)) and len(p) == 2 and all(_num(v) for v in p)
def _ring(r, n=5): return "; ".join(r[:n]) + (f"; … +{len(r) - n} lagi" if len(r) > n else "")
def _vonis(cid, buruk, baik, **ev): return chk(cid, "WARN" if buruk else "PASS", "[T] " + (_ring(buruk) if buruk else baik), temuan=buruk, **ev)
def _vonis_kanal(cid, buruk, baik, **ev):
    # Review 29 Des T3: empat jalur adalah cek PENAHAN, bukan taste WARN. belum_dinilai/tahan/blok hilang
    # = PENDING -> qc_all exit 2 -> brief_audit/campaign gate menahan. PASS hanya bila lengkap & lolos.
    return chk(cid, "PENDING" if buruk else "PASS", "[T] " + (_ring(buruk) if buruk else baik), temuan=buruk, **ev)

def is_k9(pj, brief): return bool(pj.get("chunk_segments") or pj.get("still_fast")) or _d(_d(brief).get("campaign")).get("kasus") == "K9"

def batas_segmen(pj):
    """[(detik final, transition_in|None, indeks segmen)] tiap sambungan. Sambungan yang sumbernya bersambung (tidak ada potongan) dibuang."""
    out, t, segs = [], 0.0, pj.get("segments") or []
    dur = lambda g: g["dur"] if "dur" in g else g.get("end", 0) - g.get("start", 0)
    awal = lambda g: g.get("src_in", g.get("start", 0))
    for k, g in enumerate(segs):
        tr = g.get("transition_in") if k else None
        if k:
            p = segs[k - 1]; t -= _d(tr).get("dur", 0)
            menyambung = not tr and g.get("src") and g.get("src") == p.get("src") and p.get("type") == "clip" and abs(awal(p) + dur(p) - awal(g)) <= 1 / FPS
            if not menyambung: out.append((round(t, 3), tr, k))
        t += dur(g)
    return out

def muat_log(pj, pj_dir):
    """-> (log|None, galat|None)."""
    v = pj.get("decision_log")
    if v is None: return None, None
    if isinstance(v, dict): return v, None
    q = next((q for q in (os.path.join(pj_dir, str(v)), str(v)) if os.path.isfile(q)), None)
    if not q: return None, f"berkas decision log tidak ditemukan: {v}"
    try: j = json.load(open(q, encoding="utf-8"))
    except ValueError as e: return None, f"decision log bukan JSON sah: {e}"
    return (j, None) if isinstance(j, dict) else (None, "decision log harus objek JSON")

# ------------------------------------------------------------------ larangan brief (boleh FAIL)
def cek_audio_tambahan(pj, brief):
    tegak = _d(_d(brief).get("prohibitions")).get("audio_tambahan") is True; items = _l(_d(pj.get("audio")).get("items"))
    tambah = [f"{it.get('role')}: {os.path.basename(str(it.get('src')))} @ {it.get('at', 0)}s" for it in items if it.get("role", "source") != "source"]
    if tambah:
        return chk("audio_tambahan", "FAIL" if tegak else "WARN", ("brief melarang audio tambahan: " if tegak else "audio di luar sumber; pastikan brief mengizinkan (larangan belum dinyatakan di brief.json): ") + _ring(tambah), aktif=tegak, tambahan=tambah)
    if tegak:   # role=source bukan bukti: berkas audio yang tak pernah tampil sebagai gambar harus terdaftar resmi
        kenal = {os.path.normpath(str(s.get("src"))) for s in _l(pj.get("segments"))} | {os.path.normpath(str(b)) for b in _d(brief.get("footage")).get("berkas_resmi") or []}
        asing = sorted({str(it.get("src")) for it in items if os.path.normpath(str(it.get("src"))) not in kenal})
        if asing: return chk("audio_tambahan", "WARN", f"audio role=source dari berkas yang tidak dipakai sebagai gambar dan tidak ada di footage.berkas_resmi: {asing}", aktif=True, asing=asing)
    return chk("audio_tambahan", "PASS", "semua audio dari sumber (role=source)", aktif=tegak)

def cek_efek_tambahan(pj, brief):
    tegak = _d(_d(brief).get("prohibitions")).get("efek_tambahan") is True; ada = []
    for t, tr, k in batas_segmen(pj):
        if tr: ada.append(f"transisi {tr.get('type', 'fade')} @ {t:.2f}s")
    for k, s in enumerate(_l(pj.get("segments"))):
        if s.get("type") == "parallax" or s.get("reveal"): ada.append(f"segmen {k}: {'parallax' if s.get('type') == 'parallax' else 'reveal'}")
    ec, tahan = _d(pj.get("end_card")).get("from"), []
    for k, (s, t) in enumerate(zip(_l(pj.get("segments")), mulai_segmen(pj))):
        if s.get("type") != "freeze": continue
        (tahan if _num(ec) and t >= ec - 1 / FPS else ada).append(f"segmen {k}: freeze @ {t:.2f}s")
    if ada and tegak: return chk("efek_tambahan", "FAIL", "brief melarang efek/transisi tambahan: " + _ring(ada), aktif=True, efek=ada)
    if tahan and tegak and not ada: return chk("efek_tambahan", "WARN", "[T] freeze di end card (tahan frame judul, lock #27) sementara brief melarang efek; pastikan brief mengizinkan: " + _ring(tahan), aktif=True, efek=tahan)
    ada += tahan
    return chk("efek_tambahan", "PASS", "tidak ada efek tambahan" if not ada else f"{len(ada)} efek; brief tidak melarang (alasannya dinilai di `sambungan`)", aktif=tegak, efek=ada)

# ------------------------------------------------------------------ taste (PASS/WARN)
def cek_hook(log, cards, t_end):
    h, bad = _d(log.get("hook")), []; kand = _l(h.get("kandidat")); pay = _d(h.get("payoff"))
    if not _isi(pay.get("kalimat")) or not (_num(pay.get("mulai")) and _num(pay.get("selesai"))): bad.append("payoff belum ditulis (kalimat + mulai + selesai, detik final); tulis payoff dulu baru pembuka")
    elif not 0 <= pay["mulai"] < pay["selesai"] <= t_end + 1 / FPS: bad.append(f"payoff {pay['mulai']}–{pay['selesai']}s tidak selesai sebelum end card/akhir ({t_end:.2f}s)")
    if len(kand) < KANDIDAT_MIN: bad.append(f"{len(kand)} kandidat hook (min {KANDIDAT_MIN}, lock #34)")
    nilai = {}
    for n, k in enumerate(kand):
        lab = str(k.get("id", n + 1)); s = _d(k.get("skor"))
        if any(not _num(s.get(x)) or not 0 <= s[x] <= 2 for x in SKOR_HOOK): bad.append(f"kandidat {lab}: skor 0–2 belum lengkap ({', '.join(SKOR_HOOK)})")
        else: nilai[n] = sum(s[x] for x in SKOR_HOOK)
        if k.get("putusan") not in ("pilih", "tolak") or not _isi(k.get("alasan")): bad.append(f"kandidat {lab}: putusan pilih/tolak + alasan wajib")
    pilih = [n for n, k in enumerate(kand) if k.get("putusan") == "pilih"]
    if kand and len(pilih) != 1: bad.append(f"{len(pilih)} kandidat berstatus pilih (harus tepat 1)")
    if len(pilih) == 1:
        k = kand[pilih[0]]
        if k.get("makna_utuh") is not True: bad.append("hook terpilih: makna_utuh belum true (potongan tidak mengubah makna dialog)")
        if _d(k.get("skor")).get("janji_dibayar") == 0 or _d(k.get("skor")).get("terbaca_mute") == 0: bad.append("hook terpilih bernilai 0 pada janji_dibayar/terbaca_mute")
        if pilih[0] in nilai and nilai[pilih[0]] < max(nilai.values()) and not _isi(k.get("alasan_kalah_skor")): bad.append(f"hook terpilih skor {nilai[pilih[0]]} < tertinggi {max(nilai.values())} tanpa alasan_kalah_skor")
        kartu = min((c for c in cards or [] if lane_of(c) == "hook"), key=lambda c: c["start"], default=None)
        if kartu and k.get("overlay") and qc_all._nk(k["overlay"]) != qc_all._nk(kartu["text"]): bad.append(f"overlay di log {k['overlay']!r} beda dari kartu hook {kartu['text']!r}")
    alasan=[str(k.get("alasan_kalah_skor") or k.get("alasan") or "").strip().lower() for k in kand if k.get("putusan")=="tolak"]
    alasan=[a for a in alasan if len(a)>=8]
    if len(alasan)>=2 and len(set(alasan))<len(alasan): bad.append("alasan tolak/alasan_kalah_skor identik antar kandidat: isian templat, tulis alasan nyata per kandidat [T, review Sonnet ronde-2]")
    rantai = _l(h.get("rantai_pertanyaan"))
    if not rantai: bad.append("rantai pertanyaan kosong")
    for n, q in enumerate(rantai):
        if not (_isi(q.get("pertanyaan"), 5) and _num(q.get("dibuka")) and _num(q.get("dibayar"))): bad.append(f"pertanyaan {n + 1}: isi pertanyaan + dibuka + dibayar (detik)")
        elif not q["dibuka"] < q["dibayar"] <= t_end + 1 / FPS: bad.append(f"pertanyaan {n + 1}: dibuka {q['dibuka']}s, dibayar {q['dibayar']}s (harus sesudah dibuka dan sebelum {t_end:.2f}s)")
    return _vonis("hook_kandidat", bad, f"{len(kand)} kandidat, 1 terpilih, {len(rantai)} pertanyaan dibayar", skor=nilai)

def cek_hook_kanal(log):
    """Rubrik tiga kanal Seen/Said/Text + penyelarasan janji (§2a). Skor diisi penilai di decision log;
    mesin memeriksa kelengkapan, kanal kosong/lemah, dan total. Hanya WARN, tidak pernah FAIL [T]."""
    kand = _l(_d(log.get("hook")).get("kandidat")); bad = []; total = {}
    for n, k in enumerate(kand):
        lab = str(k.get("id", n + 1)); sk = _d(k.get("skor_kanal")); janji = _d(k.get("janji_kanal"))
        if any(not _num(sk.get(x)) or not 0 <= sk[x] <= KANAL_MAKS[x] for x in KANAL_MAKS):
            bad.append(f"kandidat {lab}: skor_kanal belum lengkap (seen/35, said/30, text/20, selaras/15)"); continue
        total[n] = sum(sk[x] for x in KANAL_MAKS)
        for x in ("seen", "said", "text"):
            if not _isi(janji.get(x), 5): bad.append(f"kandidat {lab}: janji_kanal.{x} kosong (tulis janji kanal itu dalam satu frasa)")
    pilih = [n for n, k in enumerate(kand) if k.get("putusan") == "pilih"]
    if len(pilih) == 1 and pilih[0] in total:
        sk = _d(kand[pilih[0]].get("skor_kanal"))
        for x, mn in KANAL_MIN.items():
            if sk[x] < mn: bad.append(f"hook terpilih: kanal {x} {sk[x]}/{KANAL_MAKS[x]} di bawah {mn} (kanal kosong/lemah)")
        if total[pilih[0]] < HOOK_TOTAL_MIN: bad.append(f"hook terpilih: total tiga kanal {total[pilih[0]]}/100 di bawah {HOOK_TOTAL_MIN} (pita miss [T])")
        if total[pilih[0]] < max(total.values()) and not _isi(kand[pilih[0]].get("alasan_kalah_skor")):
            bad.append(f"hook terpilih total {total[pilih[0]]} < tertinggi {max(total.values())} tanpa alasan_kalah_skor")
    baik = f"hook terpilih total tiga kanal {total.get(pilih[0]) if len(pilih)==1 else '-'}/100, semua kandidat berskor kanal" if total else "belum ada skor kanal"
    return _vonis("hook_kanal", bad, baik, total=total)

def _arah(a, b): return abs((a - b + 180) % 360 - 180)

def cek_sambungan(log, pj):
    batas, entri, bad = batas_segmen(pj), _l(log.get("sambungan")), []; dipakai = set()
    for t, tr, _ in batas:
        i = next((i for i, x in enumerate(entri) if i not in dipakai and _num(x.get("di")) and abs(x["di"] - t) <= 2 / FPS), None)
        if i is None: bad.append(f"{t:.2f}s ({'transisi ' + str(tr.get('type', 'fade')) if tr else 'cut'}): tidak tercatat"); continue
        dipakai.add(i); x = entri[i]; jenis = str(x.get("jenis") or "").lower(); lab = f"{t:.2f}s"
        if not _isi(x.get("alasan")): bad.append(f"{lab}: tanpa alasan")
        if tr and not _isi(x.get("uji_tanpa")): bad.append(f"{lab}: transisi {tr.get('type', 'fade')} tanpa hasil uji_tanpa (default clean cut)")
        if tr and jenis in ("cut", "match_cut"): bad.append(f"{lab}: log menulis {jenis} padahal project memakai transisi")
        if not (_titik(x.get("mata_a")) and _titik(x.get("mata_b"))): bad.append(f"{lab}: mata_a/mata_b (titik perhatian x,y 0–1 di frame terakhir A dan pertama B) belum diisi")
        elif jenis == "match_cut":
            geser = math.dist(x["mata_a"], x["mata_b"])
            if geser > MATCH_PUSAT + 1e-9: bad.append(f"{lab}: match cut beda pusat {geser:.1%} > {MATCH_PUSAT:.0%}")
            if not (_num(x.get("arah_a")) and _num(x.get("arah_b"))): bad.append(f"{lab}: match cut tanpa arah_a/arah_b (derajat)")
            elif _arah(x["arah_a"], x["arah_b"]) > MATCH_ARAH: bad.append(f"{lab}: match cut beda arah {_arah(x['arah_a'], x['arah_b']):.0f}° > {MATCH_ARAH:.0f}°")
        if _num(x.get("rasio_kecepatan")) and not KECEPATAN[0] <= x["rasio_kecepatan"] <= KECEPATAN[1]: bad.append(f"{lab}: rasio kecepatan {x['rasio_kecepatan']} di luar {KECEPATAN[0]}–{KECEPATAN[1]}")
        if x.get("ragu") is True:
            uji = [f for f in x.get("kandidat_frame") or [] if _num(f)] if isinstance(x.get("kandidat_frame"), list) else []
            if len({f for f in uji if f}) < 2 or not _num(x.get("dipilih_frame")): bad.append(f"{lab}: sambungan ragu butuh ≥2 kandidat geser (mis. ±6/±12 frame) + dipilih_frame")
            if x.get("faktor_kalah") not in FAKTOR: bad.append(f"{lab}: faktor_kalah harus salah satu {'/'.join(FAKTOR)}")
        if x.get("lagu") is True:
            f = x.get("frasa_s")
            if not _num(f): bad.append(f"{lab}: potong di lagu tanpa frasa_s (detik akhir frasa/downbeat)")
            elif abs(f - t) > LAGU_TOL + 1e-3: bad.append(f"{lab}: potong {abs(f - t) * FPS:.0f} frame dari akhir frasa/downbeat {f}s (maks 2)")
    for i, x in enumerate(entri):
        if i not in dipakai: bad.append(f"entri log di {x.get('di')}s tidak cocok dengan sambungan project")
    mata=[(tuple(x["mata_a"]),tuple(x["mata_b"])) for x in entri if _titik(x.get("mata_a")) and _titik(x.get("mata_b"))]
    if len(mata)>=3 and len(set(mata))==1: bad.append(f"mata_a/mata_b identik {mata[0]} di semua {len(mata)} sambungan: audit arah mata isian templat, ukur titik perhatian tiap frame A/B [T, review Sonnet ronde-2]")
    return _vonis("sambungan", bad, f"{len(batas)} sambungan beralasan", jumlah=len(batas))

def cek_kelengkapan(log, pj, t_end, d, brief=None, cards=None, video=None):
    """Enam aturan kelengkapan cerita §3c [T]: bridge judul, premis awal, transisi end card,
    sebab-akibat tiap sambungan, durasi mengikuti cerita, tahan reaksi payoff. Hanya WARN."""
    k = _d(log.get("kelengkapan")); out = []
    def na(x): return _isi(_d(x).get("tidak_berlaku_alasan"))
    b = _d(k.get("bridge_judul")); bad = []
    if not na(b):
        if not (_isi(b.get("beat")) and _isi(b.get("pengenal"), 3) and _num(b.get("mulai")) and _num(b.get("selesai"))):
            bad.append("bridge_judul belum dicatat (beat + pengenal tokoh/judul + mulai + selesai sebelum end card; atau tidak_berlaku_alasan untuk bukan campaign film)")
        elif not 0 <= b["mulai"] < b["selesai"] <= t_end + 1 / FPS:
            bad.append(f"beat bridge {b['mulai']}–{b['selesai']}s tidak selesai sebelum end card ({t_end:.2f}s)")
        elif b["selesai"] <= 3.0 and not _isi(b.get("bukti_pencarian")):
            bad.append("bridge hanya overlay awal tanpa bukti_pencarian beat resmi berlogo/berjudul antara payoff dan end card (overlay awal boleh bridge awal per pemilik; beat resmi kedua dicari dulu, overlay kedua bukan kewajiban)")
    out.append(_vonis("bridge_judul", bad, "beat pengenal tokoh/judul tercatat sebelum end card" if not na(b) else "tidak berlaku: " + b["tidak_berlaku_alasan"]))
    pr = _d(k.get("premis")); bad = []
    if not (_isi(pr.get("tokoh"), 3) and _isi(pr.get("taruhan")) and _num(pr.get("terbaca_sampai"))):
        bad.append("premis belum dicatat (tokoh + taruhan + terbaca_sampai detik)")
    elif not 0 < pr["terbaca_sampai"] <= PREMIS_SAMPAI + 1 / FPS:
        bad.append(f"premis baru terbaca {pr['terbaca_sampai']}s (maks {PREMIS_SAMPAI:.0f}s pertama: siapa tokohnya dan apa taruhannya, baru hook)")
    elif not _isi(pr.get("bukti")):
        bad.append("premis tanpa bukti per butir (frame/kata ASR/kartu + detik); narator premis harus terlihat/disebut jati dirinya")
    out.append(_vonis("premis_awal", bad, f"premis tokoh+taruhan terbaca ≤{PREMIS_SAMPAI:.0f}s"))
    ec = _d(k.get("end_card")); bad = []; ada_end = t_end < d - 1 / FPS
    if ada_end and not na(ec):
        if not (_isi(ec.get("cara")) and _num(ec.get("napas_dtk"))):
            bad.append("transisi end card belum dicatat (cara napas audio-visual + napas_dtk)")
        elif ec["napas_dtk"] < NAPAS_END_CARD - 1e-9:
            bad.append(f"napas sebelum end card {ec['napas_dtk']}s < {NAPAS_END_CARD}s [T]: end card bersuara jangan mengejutkan, jangan potong tengah energi adegan")
        lewat = [c for c in (cards or []) if lane_of(c) == "subtitle" and _num(c.get("end")) and c["end"] > t_end + 1 / FPS]
        if lewat: bad.append(f"kartu subtitle melewati end_card.from {t_end:.2f}s: " + ", ".join(f"#{c.get('id')} selesai {c['end']:.2f}s" for c in lewat) + " (napas diukur akhir kata/kartu terakhir, crossfade tidak dihitung)")
        if video:
            db=rms_db(video, hop=0.1)
            if db:
                import math as _m
                energi=lambda a,b: (lambda w: 10*_m.log10(sum(10**(v/10) for v in w)/len(w)) if w else None)(db[max(0,int(a*10)):int(b*10)])
                sebelum, sesudah = energi(t_end-2.5, t_end-0.5), energi(t_end, t_end+1.0)
                if sebelum is not None and sesudah is not None and sesudah > sebelum + 1.0:
                    bad.append(f"loudness 1 dtk sesudah end_card.from {sesudah:.1f} dBFS lebih keras dari 2 dtk sebelum napas {sebelum:.1f} dBFS: energi harus turun terukur sesudah end card juga, bukan dip lalu melonjak [T, review Sonnet ronde-2 klip-3 +17,5 dB]")
    elif not ada_end and not na(ec) and not _isi(ec.get("cara")):
        bad.append("tidak ada end card terdeteksi; catat tidak_berlaku_alasan atau cara transisi penutup")
    out.append(_vonis("transisi_end_card", bad, "napas sebelum end card tercatat" if ada_end and not na(ec) else "tidak berlaku/penutup tercatat"))
    entri = _l(log.get("sambungan")); bad = [f"sambungan {x.get('di')}s sebab_akibat kosong/tanpa detik bukti X→Y terlihat-terdengar" for x in entri if not _isi(x.get("sebab_akibat")) or not any(ch.isdigit() for ch in str(x.get("sebab_akibat")))]
    # §7a.7(c) [T v0.25.0]: entri templat dihitung kosong. Teks yang sama antar sambungan
    # (angka detik dibuang) atau frasa generik tanpa kejadian konkret bukan rantai sebab.
    def _norm_sebab(t): return re.sub(r"[^a-z ]+", " ", re.sub(r"\d+([.,]\d+)?", " ", str(t or "").lower())).split()
    GENERIK = ("beat sebelumnya selesai", "beat berikut terjadi", "karena beat sebelumnya", "maka beat berikut", "adegan berikut terjadi")
    for sumber, daftar in (("sambungan", entri), ("rantai_sebab", _l(log.get("rantai_sebab")))):
        teks = [" ".join(_norm_sebab(x.get("sebab_akibat"))) for x in daftar]
        for t in sorted({t for t in teks if len(t) >= 20 and teks.count(t) >= 2}):
            bad.append(f"{sumber}: sebab_akibat berulang/templat {teks.count(t)}x ({t[:60]}…): entri templat dihitung kosong, tulis kejadian konkret per shot dari render (§7a.7(c))")
        for x, t in zip(daftar, teks):
            if any(g in t for g in GENERIK):
                bad.append(f"{sumber} {x.get('di', x.get('beat', '?'))}: sebab_akibat frasa templat generik tanpa kejadian konkret, dihitung kosong (§7a.7(c))")
    if not entri and batas_segmen(pj): bad.append("tidak ada entri sambungan; rantai sebab-akibat belum dicatat")
    out.append(_vonis("sebab_akibat", bad, f"{len(entri)} sambungan punya sebab-akibat", jumlah=len(entri)))
    du = _d(k.get("durasi")); bad = [] if _isi(du.get("alasan")) else ["alasan durasi belum dicatat: durasi mengikuti kelengkapan cerita (premis, bridge, sebab, payoff, reaksi muat), bukan target pendek"]
    out.append(_vonis("durasi_cerita", bad, "durasi dipilih dari kelengkapan cerita"))
    rx = _d(k.get("reaksi_payoff")); pay = _d(_d(log.get("hook")).get("payoff")); bad = []
    if not na(rx):
        if not (_isi(rx.get("tokoh"), 3) and _num(rx.get("mulai")) and _num(rx.get("selesai"))):
            bad.append("reaksi payoff belum dicatat (tokoh lain + mulai + selesai; atau tidak_berlaku_alasan bila materi tak punya reaksi)")
        else:
            lama = rx["selesai"] - rx["mulai"]
            if lama < TAHAN_REAKSI - 1e-9: bad.append(f"reaksi payoff terbaca {lama:.2f}s < {TAHAN_REAKSI}s [T §7a.7(b)]: TAHAN posting, tahan gerak reaksi asli agar momen selesai")
            elif lama < REAKSI_WARN - 1e-9 and not (_isi(rx.get("alasan")) and _isi(rx.get("bukti_emosi_selesai") or rx.get("bukti"))):
                bad.append(f"reaksi payoff terbaca {lama:.2f}s di pita WARN §7a.7(b) (<{REAKSI_WARN}s [T]): wajib alasan + bukti_emosi_selesai (ekspresi mencapai puncak dan bertahan); tanpa itu TAHAN")
            if _num(pay.get("mulai")) and rx["mulai"] < pay["mulai"] - 1 / FPS: bad.append(f"reaksi mulai {rx['mulai']}s sebelum payoff mulai {pay['mulai']}s")
            if rx["selesai"] > t_end + 1 / FPS: bad.append(f"reaksi selesai {rx['selesai']}s sesudah end card mulai {t_end:.2f}s")
    out.append(_vonis("reaksi_payoff", bad, "reaksi tokoh lain sesudah payoff ditahan" if not na(rx) else "tidak berlaku: " + rx["tidak_berlaku_alasan"]))
    dipakai = klaim_jl(log); bad = []
    tegak = _d(_d(brief).get("prohibitions")).get("jl_cut") is True
    if dipakai and tegak:
        out.append(chk("jl_cut", "FAIL", "brief melarang J/L-cut (prohibitions.jl_cut) tetapi decision log memakainya", aktif=True, jumlah=len(dipakai)))
    else:
        for x in dipakai:
            lab = f"J/L-cut {x.get('di')}s"
            if x.get("jenis") not in ("j_cut", "l_cut") or not _num(x.get("di")) or not _num(x.get("offset_dtk")) or not _isi(x.get("tujuan")):
                bad.append(f"{lab}: jenis j_cut/l_cut + di + offset_dtk + tujuan wajib"); continue
            if x["jenis"] == "j_cut" and x["offset_dtk"] >= 0: bad.append(f"{lab}: j_cut offset harus negatif (suara masuk sebelum gambar)")
            if x["jenis"] == "l_cut" and x["offset_dtk"] <= 0: bad.append(f"{lab}: l_cut offset harus positif (suara bertahan sesudah gambar)")
            if not JL_OFFSET[0] - 1e-9 <= abs(x["offset_dtk"]) <= JL_OFFSET[1] + 1e-9: bad.append(f"{lab}: besar offset {abs(x['offset_dtk'])}s di luar {JL_OFFSET[0]}–{JL_OFFSET[1]}s [T]")
            if x.get("sumber_sama") is not True or not _isi(str(x.get("sumber") or ""), 3): bad.append(f"{lab}: sumber berkas resmi yang sama wajib (sumber + sumber_sama true)")
            if x.get("makna_utuh") is not True: bad.append(f"{lab}: makna_utuh belum true (makna dialog tidak boleh berubah)")
        out.append(_vonis("jl_cut", bad, f"{len(dipakai)} J/L-cut dari materi resmi tercatat" if dipakai else "J/L-cut tidak dipakai (opsi setara, bukan kewajiban)", jumlah=len(dipakai)))
    tk = _l(_d(log.get("teknik")).get("dipakai")); bad = []; larang = _d(_d(brief).get("prohibitions"))
    dilarang = [x for x in tk if x.get("teknik") in (larang.get("teknik") or []) or (larang.get("efek_tambahan") is True and x.get("teknik") in TEKNIK_EFEK)]
    if dilarang:
        out.append(chk("teknik", "FAIL", "brief melarang teknik ini: " + _ring([str(x.get("teknik")) for x in dilarang]), aktif=True, jumlah=len(tk)))
    else:
        for x in tk:
            lab = f"teknik {x.get('teknik')} {x.get('di')}s"
            if x.get("teknik") not in TEKNIK: bad.append(f"{lab}: tidak dikenal (katalog §3e: {'/'.join(TEKNIK)})"); continue
            if not (_num(x.get("di")) and _isi(x.get("alasan"))): bad.append(f"{lab}: di + alasan when-to-use wajib")
            if x.get("sumber_sama") is not True: bad.append(f"{lab}: hanya materi resmi yang sama (sumber_sama true)")
            if x.get("makna_utuh") is not True: bad.append(f"{lab}: makna_utuh belum true")
            if x["teknik"] == "speed_ramp" and x.get("di_dialog") is not False: bad.append(f"{lab}: speed ramp hanya di luar dialog/lagu (di_dialog false)")
            if x["teknik"] == "freeze_frame" and not (_num(x.get("durasi_dtk")) and 0 < x["durasi_dtk"] <= FREEZE_MAKS): bad.append(f"{lab}: freeze singkat butuh durasi_dtk ≤{FREEZE_MAKS}s [T]")
            if x["teknik"] == "whip_pan" and x.get("dari_footage") is not True: bad.append(f"{lab}: whip pan hanya yang sudah ada di footage resmi (dari_footage true), bukan blur buatan")
            if x["teknik"] == "cold_open_flashback" and not (_num(x.get("kembali_di")) and _num(x.get("di")) and x["kembali_di"] > x["di"]): bad.append(f"{lab}: flashback butuh kembali_di sesudah cold open")
            if x["teknik"] == "speed_ramp": bad.append(f"{lab}: nonaktif, render.py belum mendukung speed ramp (lampiran §3e)")
            if not (_isi(x.get("masalah")) and _isi(x.get("kalah"), 3) and _num(x.get("biaya_dtk"))): bad.append(f"{lab}: masalah + kalah (pembanding yang ditolak) + biaya_dtk wajib (§3e)")
        out.append(_vonis("teknik", bad, f"{len(tk)} teknik opsi tercatat" if tk else "tidak ada teknik opsi; clean cut", jumlah=len(tk)))
    return out



def cek_bukti_beat(log, pj_dir="."):
    """Tiap beat rantai_sebab + payoff wajib berkas frame final penuh; tanpa itu TIDAK TERVERIFIKASI [T, Sonnet ronde-2]."""
    bad=[]; pay=_d(_d(log.get("hook")).get("payoff")); rantai=_l(log.get("rantai_sebab"))
    if not rantai: bad.append("rantai_sebab kosong: beat sebab-akibat + bukti_frame wajib (frame final penuh per beat)")
    vh=str(log.get("video_sha256") or "")
    for lab,x in [("payoff",pay)]+[(f"beat {x.get('beat','?')}",x) for x in rantai]:
        f=x.get("bukti_frame")
        if not _isi(str(f or ""),3): bad.append(f"{lab}: tanpa bukti_frame, status TIDAK TERVERIFIKASI")
        elif not os.path.isfile(os.path.join(pj_dir,str(f))): bad.append(f"{lab}: bukti_frame {f} tidak ada di disk, status TIDAK TERVERIFIKASI")
        if vh and str(x.get("video_sha256") or "") != vh:
            bad.append(f"{lab}: video_sha256 bukti frame tidak cocok dengan render final ({vh[:12]}…), status TIDAK TERVERIFIKASI")
    return _vonis("bukti_beat", bad, f"{len(rantai)} beat + payoff berbukti frame final", jumlah=len(rantai))

def cek_naskah_produk(log):
    """Klip produk/generatif [T v0.30.0, references/naskah-produk.md §1/§6/§9]. Hanya WARN.
    Aktif bila decision log `produk: true`. Mesin membaca field klaim/bukti_produk dan
    veto yang diabaikan; tidak membuktikan produknya asli (vonis mata atas segmen bukti).
    Label generatif/ilustrasi tidak menggantikan segmen bukti input->hasil asli/reference."""
    if log.get("produk") is not True:
        return chk("naskah_produk", "PASS", "bukan klip produk (produk != true), tidak berlaku", aktif=False)
    bad=[]; klaim=_l(log.get("klaim")); bp=_d(log.get("bukti_produk")); kanal=_kanal4(log)
    if not klaim: bad.append("klaim[] kosong: tabel baris klaim wajib (baris_vo, kutipan_sumber verbatim, status)")
    for i,x in enumerate(klaim,1):
        if not (_isi(x.get("baris_vo"),3) and _isi(x.get("kutipan_sumber"),3) and x.get("status") in ("PASS","PASS-satu-sumber","NON-FACT","UNVERIFIED")):
            bad.append(f"klaim #{i}: baris_vo + kutipan_sumber verbatim + status PASS/PASS-satu-sumber/NON-FACT/UNVERIFIED wajib")
        if x.get("status")=="UNVERIFIED": bad.append(f"klaim #{i}: UNVERIFIED tidak boleh masuk naskah")
        if x.get("lebih_kuat_dari_sumber") is True:
            bad.append(f"klaim #{i}: klaim lebih kuat dari sumber = veto kanal naskah (naskah-produk §1)"
                       + ("; tetapi vonis naskah lolos" if _d(kanal.get("naskah")).get("vonis")=="lolos" else ""))
    seg=_l(bp.get("segmen")); peng=_d(bp.get("pengecualian"))
    bukti=[x for x in seg if x.get("jenis") in ("produk_asli","reference_resmi") and x.get("input_hasil") is True
           and _num(x.get("dari")) and _num(x.get("sampai")) and x["sampai"]>x["dari"]]
    jalan = peng.get("brief_izinkan_ilustrasi") is True or _isi(peng.get("pemilik_terima_tertulis"))
    if not bukti and not jalan:
        bad.append("bukti_produk: tanpa segmen input->hasil produk_asli/reference_resmi berdetik = TAHAN veto kanal visual; "
                   "generatif/ilustrasi berlabel bukan pengganti (pengecualian hanya brief eksplisit/pemilik tertulis)"
                   + ("; tetapi vonis visual lolos" if _d(kanal.get("visual")).get("vonis")=="lolos" else ""))
    vh=str(log.get("video_sha256") or "")
    for x in seg:
        if vh and _isi(str(x.get("bukti_frame") or ""),3) and str(x.get("video_sha256") or "") != vh:
            bad.append(f"bukti_produk segmen {x.get('dari')}-{x.get('sampai')}s: video_sha256 bukti frame tidak cocok render final, TIDAK TERVERIFIKASI")
    gaya=_d(bp.get("gaya_visual")); st=gaya.get("status")
    if st=="belum_dinilai": bad.append("gaya_visual belum_dinilai = TAHAN sampai pemilik menilai 2-3 frame contoh")
    elif st=="ditolak_pemilik": bad.append("gaya_visual ditolak_pemilik: tetap ditolak sampai pemilik mengubahnya tertulis")
    elif st=="dinilai_pemilik" and not [x for x in (gaya.get("frame_contoh") or []) if _isi(str(x),3)]: bad.append("gaya_visual dinilai_pemilik tanpa frame_contoh yang dinilai")
    elif st not in (None,"dinilai_pemilik"): bad.append(f"gaya_visual.status {st!r} tidak dikenal (belum_dinilai/dinilai_pemilik/ditolak_pemilik)")
    return _vonis("naskah_produk", bad, f"{len(klaim)} baris klaim, {len(bukti)} segmen bukti produk input->hasil", klaim=len(klaim), bukti=len(bukti))

def cek_log(log, t_end):
    """Uji tonton, kelas bocor, sebelum/sesudah, A/B subtitle, pasangan kontras."""
    bad = ["log masih salinan templat (kunci _contoh); isi ulang lalu hapus kuncinya"] if log.get("_contoh") else []; u = _d(log.get("uji_tonton"))
    for m in MODE_TONTON:
        x = _d(u.get(m))
        if x.get("hasil") not in ("lulus", "gagal", "N/A") or not _isi(x.get("temuan")): bad.append(f"uji tonton {m} belum diisi (hasil + temuan)")
        elif x["hasil"] == "gagal": bad.append(f"uji tonton {m} GAGAL: {x['temuan']}")
    if str(u.get("penilai") or "").strip().lower() not in ("agen", "agent", "user", "pemilik") or str(u.get("penilai")).startswith("<"): bad.append("uji_tonton.penilai: isi agen atau user (uji internal, bukan uji tonton dingin)")
    for x in _l(log.get("bocor")):
        if x.get("kelas") not in KELAS_BOCOR or not (_num(x.get("dari")) and _num(x.get("sampai"))) or not _isi(x.get("tindakan")): bad.append(f"bocor {x.get('dari')}–{x.get('sampai')}: kelas {'/'.join(KELAS_BOCOR)} + tindakan wajib")
    if not isinstance(log.get("bocor"), list): bad.append("peta bocor belum diisi (daftar kosong = sudah diperiksa, tidak ada)")
    for n, x in enumerate(_l(log.get("sebelum_sesudah"))):
        if not all(_isi(x.get(k), 3) for k in ("tuas", "sebelum", "sesudah", "alasan")): bad.append(f"putaran {x.get('putaran', n + 1)}: tuas/sebelum/sesudah/alasan wajib")
    ab = log.get("ab_subtitle")
    if ab is not None and (_d(ab).get("dipilih") not in ("a", "b") or not _isi(_d(ab).get("alasan"))): bad.append("ab_subtitle: dipilih a/b + alasan")
    n = {}
    for x in _l(log.get("pasangan_kontras")):
        if all(_isi(x.get(k), 3) for k in ("aturan", "diterima", "ditolak", "beda_satu_hal", "penilai")): n[x["aturan"]] = n.get(x["aturan"], 0) + 1
        else: bad.append(f"pasangan kontras {x.get('aturan')!r} belum lengkap (diterima, ditolak, beda_satu_hal, penilai)")
    siap = [a for a, v in n.items() if v >= KONTRAS_NAIK]
    return _vonis("log_taste", bad, "uji tonton, bocor, dan perubahan tercatat" + (f"; ≥{KONTRAS_NAIK} pasangan kontras, boleh DIUSULKAN naik gerbang: {siap}" if siap else ""), pasangan=n)

def cek_area(cards, pj, brief):
    # v0.21.0: area aman mengikuti rasio/ukuran target. Preset (px pada 1080x1920) diskala proporsional
    # ke canvas target (atas/bawah x H/1920, kiri/kanan x W/1080) [T]; nilai objek eksplisit = px canvas target apa adanya.
    W, H = (pj.get("size") or [1080, 1920])[:2]
    cfg = pj.get("area_aman", _d(brief).get("area_aman")); nama = cfg if isinstance(cfg, str) else _d(cfg).get("preset", "gabungan"); bad = []
    if nama not in AREA: bad.append(f"preset {nama!r} tidak dikenal, memakai gabungan")
    a = dict(AREA.get(nama, AREA["gabungan"]))
    a = {k: round(v * (H / 1920 if k in ("atas", "bawah") else W / 1080)) for k, v in a.items()}
    a.update({k: v for k, v in _d(cfg).items() if k in a and _num(v)}); st = _d(pj.get("style")); font = st.get("font") or os.environ.get("CAPTION_FONT")
    luar = {"atas": [], "bawah": [], "sisi": []}
    for c in cards:
        box = qc_all.card_box_y(c, st, H); pad = c.get("boxborderw", st.get("boxborderw", 20)) if st.get("box", True) else 0
        w = max(qc_all.line_width(ln, qc_all.card_size(c, st), font)[0] for ln in c.get("lines") or qc_all._render_wrap(c["text"], st.get("wrap", 28)))
        if box is None: bad.append(f"#{c.get('id')}: ekspresi y tak bisa dihitung"); continue
        for sisi, lebih in (("atas", a["atas"] - (box[0] + pad)), ("bawah", (box[1] - pad) - (H - a["bawah"])), ("sisi", max((W + w) / 2 - (W - a["kanan"]), a["kiri"] - (W - w) / 2))):
            if lebih > 1: luar[sisi].append((lebih, c.get("id")))
    for sisi, r in luar.items():
        if r: bad.append(f"{len(r)}/{len(cards)} kartu melewati area aman {sisi} (terjauh {max(r)[0]:.0f}px, #{max(r)[1]})")
    return _vonis("area_aman", bad, f"{len(cards)} kartu di dalam preset {nama}", preset=nama, batas=a)

def _lum(rgb):
    f = lambda v: v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(rgb[0] / 255) + 0.7152 * f(rgb[1] / 255) + 0.0722 * f(rgb[2] / 255)
def kontras(a, b): a, b = sorted((_lum(a), _lum(b)), reverse=True); return (a + 0.05) / (b + 0.05)

def cek_kontras(cards, pj, video, d, maks=30):
    """Warna teks vs latar NYATA di file final: strip padding tepat di atas baris pertama (latar + kotak, tanpa huruf). Garis tepi huruf tidak dihitung."""
    st = _d(pj.get("style")); W, H = (pj.get("size") or [1080, 1920])[:2]; teks = parse_color(st.get("color", "white")); font = st.get("font") or os.environ.get("CAPTION_FONT")
    if any(c.get("keywords") for c in cards): return chk("kontras_teks", "WARN", "[T] TIDAK DIPERIKSA — kartu ASS (keywords): geometri kotak berbeda, cek mata", aktif=False)
    if teks is None: return chk("kontras_teks", "WARN", f"[T] TIDAK DIPERIKSA — warna teks {st.get('color')!r} tak dikenal", aktif=False)
    bad, terendah, gagal = [], None, 0; pilih = cards if len(cards) <= maks else [cards[round(i * (len(cards) - 1) / (maks - 1))] for i in range(maks)]
    def ukur_kartu(c):   # -> daftar rasio; [] = tak terukur
        box = qc_all.card_box_y(c, st, H); ada = st.get("box", True); pad = c.get("boxborderw", st.get("boxborderw", 20)) if ada else 0
        if box is None: return []
        y = box[0] + pad; y0, y1 = (y - pad + 3, y - 3) if ada and pad >= 10 else (y - 18, y - 6)
        w = min(max(qc_all.line_width(ln, qc_all.card_size(c, st), font)[0] for ln in c.get("lines") or qc_all._render_wrap(c["text"], st.get("wrap", 28))), W)
        y0, h, wi = max(int(y0), 0), max(int(y1 - y0), 4), max(int(w) // 2 * 2, 16); rasio = []
        for f in (0.2, 0.8):
            t = min(c["start"] + f * (c["end"] - c["start"]), d - 0.05)
            p = subprocess.run(["ffmpeg", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-vf", f"crop={wi}:{h}:{int((W - wi) / 2)}:{y0}:exact=1,scale={max(wi // 8, 4)}:{max(h // 4, 1)}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
            px = p.stdout
            if p.returncode == 0 and len(px) >= 3: rasio += [kontras(teks[:3], px[i:i + 3]) for i in range(0, len(px) - 2, 3)]
        return rasio
    with ThreadPoolExecutor(max(1, min(3, (os.cpu_count() or 2) - 1))) as ex: hasil = list(ex.map(ukur_kartu, pilih))
    for c, rasio in zip(pilih, hasil):
        if not rasio: gagal += 1; continue
        r = sorted(rasio)[len(rasio) // 10]; terendah = r if terendah is None else min(terendah, r)   # persentil 10: bagian latar terburuk
        if r < KONTRAS_MIN: bad.append(f"#{c.get('id')} {r:.1f}:1")
    if gagal: bad.append(f"{gagal} kartu tidak bisa diukur")
    return _vonis("kontras_teks", [f"kontras < {KONTRAS_MIN}:1 atau tak terukur: " + _ring(bad, 8)] if bad else [], f"{len(pilih)} kartu ≥ {KONTRAS_MIN}:1 (terendah {terendah or 0:.1f}:1)", terendah=None if terendah is None else round(terendah, 2), diperiksa=len(pilih))

def cek_hook_piksel(cards, pj, video):
    """Piksel frame 0 di kotak kartu lane hook pertama (geometri area_aman/kontras_teks: card_box_y + lebar baris terpanjang
    terpusat + padding kotak). hook_frame0 di qc_all hanya membaca data kartu; ini membuktikan ada goresan sewarna teks di
    frame 0 file final. PASS bukan bukti teks terbaca (latar ramai bisa ikut terhitung) — itu tetap G-HUMAN."""
    hooks = sorted((c for c in cards or [] if lane_of(c) == "hook"), key=lambda c: c.get("start", 0))
    if not hooks: return chk("hook_piksel", "WARN", "[T] TIDAK DIPERIKSA — tidak ada kartu lane hook", aktif=False)
    if not video or not os.path.isfile(str(video)): return chk("hook_piksel", "WARN", f"[T] TIDAK DIPERIKSA — video tidak ada/tidak terbaca: {video}", aktif=False)
    c, st = hooks[0], _d(_d(pj).get("style")); W, H = (_d(pj).get("size") or [1080, 1920])[:2]; font = st.get("font") or os.environ.get("CAPTION_FONT")
    box = qc_all.card_box_y(c, st, H)
    if box is None: return chk("hook_piksel", "WARN", f"[T] TIDAK DIPERIKSA — #{c.get('id')}: ekspresi y tak bisa dihitung", aktif=False)
    pad = c.get("boxborderw", st.get("boxborderw", 20)) if st.get("box", True) else 0
    w = max(qc_all.line_width(ln, qc_all.card_size(c, st), font)[0] for ln in c.get("lines") or qc_all._render_wrap(c["text"], st.get("wrap", 28)))
    xi, yi = int(max((W - w) / 2 - pad, 0)), int(max(box[0], 0)); wi, hi = int(min((W + w) / 2 + pad, W)) - xi, int(min(box[1], H)) - yi
    ev = dict(kartu=c.get("id"), kotak=[xi, yi, wi, hi], ambang=[HOOK_PIKSEL_MIN, HOOK_PIKSEL_MAKS])
    if wi < 8 or hi < 8: return _vonis("hook_piksel", [f"kotak hook #{c.get('id')} (hampir) seluruhnya di luar frame {W}x{H}: teks terpotong habis"], "", **ev)
    try: p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-frames:v", "1", "-vf", f"crop={wi}:{hi}:{xi}:{yi}:exact=1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    except OSError as e: return chk("hook_piksel", "WARN", f"[T] TIDAK DIPERIKSA — frame 0 tidak bisa diambil ({e})", aktif=False, **ev)
    px, total = p.stdout, len(p.stdout) // 3
    if p.returncode or total < wi * hi * 0.9: return chk("hook_piksel", "WARN", "[T] TIDAK DIPERIKSA — video tidak terbaca (frame 0 gagal diambil)", aktif=False, **ev)
    teks = parse_color(st.get("color", "white"))
    n = sum(1 for i in range(0, total * 3, 3) if math.dist(px[i:i + 3], teks[:3]) <= HOOK_PIKSEL_JARAK) if teks else \
        sum(1 for i in range(0, total * 3, 3) if 0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2] >= HOOK_PIKSEL_TERANG)
    fraksi = n / total; ev.update(piksel_teks=n, piksel_total=total, fraksi=round(fraksi, 4))
    bad = [f"kotak hook frame 0 nyaris kosong: piksel warna teks {fraksi:.2%} < {HOOK_PIKSEL_MIN:.0%} — teks hook #{c.get('id')} (mulai {c.get('start')}s) tidak ter-render/terpotong habis di frame 0; cek frame 0 dengan mata"] if fraksi < HOOK_PIKSEL_MIN else \
          [f"kotak hook frame 0 {fraksi:.0%} piksel warna teks (> {HOOK_PIKSEL_MAKS:.0%}): latar menyatu dengan warna teks, goresan teks tidak bisa dibuktikan dari piksel; cek mata + kontras_teks"] if fraksi > HOOK_PIKSEL_MAKS else []
    return _vonis("hook_piksel", bad, f"frame 0: {fraksi:.1%} piksel warna teks di kotak hook #{c.get('id')} (ambang {HOOK_PIKSEL_MIN:.0%}–{HOOK_PIKSEL_MAKS:.0%})", **ev)

def cek_sinyal(cards):
    """Satu sinyal, satu ide: overlay tidak mengulang subtitle yang tampil bersamaan; maks satu kata kunci berwarna per kartu."""
    bad = []; subs = [c for c in cards if lane_of(c) == "subtitle"]
    for h in (c for c in cards if lane_of(c) == "hook"):
        a = set(qc_all._nk(h["text"]).split())
        for c in subs:
            b = set(qc_all._nk(c["text"]).split())
            if min(h["end"], c["end"]) - max(h["start"], c["start"]) > 1e-3 and a and b and len(a & b) / min(len(a), len(b)) >= 0.6: bad.append(f"overlay #{h.get('id')} mengulang subtitle #{c.get('id')} yang tampil bersamaan")
    for c in cards:
        kw = c.get("keywords"); n = 1 if isinstance(kw, str) else len(kw or [])
        if n > 1: bad.append(f"#{c.get('id')}: {n} kata kunci berwarna (satu sinyal per kartu)")
    return _vonis("sinyal_tunggal", bad, "tidak ada sinyal ganda")

def cek_potong_kata(pj, pj_dir):
    """Tepi item audio sumber yang jatuh DI DALAM kata menurut ≥2 berkas ASR (project transkrip_qc). Waktu ASR kasar: WARN = dengar ulang."""
    tq = {os.path.normpath(str(x.get("src"))): x for x in _l(pj.get("transkrip_qc"))}; bad, cek, tanpa = [], 0, set()
    items = sorted((it for it in _l(_d(pj.get("audio")).get("items")) if it.get("role", "source") == "source"), key=lambda it: it.get("at", 0))
    ujung = lambda it: it.get("src_in", 0) + (it.get("dur") or 0)
    for n, it in enumerate(items):
        x = tq.get(os.path.normpath(str(it.get("src")))); kata = []
        for f in (x or {}).get("berkas") or []:
            q = next((q for q in (os.path.join(pj_dir, str(f)), str(f)) if os.path.isfile(q)), None)
            try: iv = [(s, e) for s, e in qc_all.asr_baca(q)[0] if e - s <= 1.5] if q else []   # segmen kalimat bukan kata
            except (ValueError, OSError): iv = []
            if iv: kata.append(iv)
        if len(kata) < 2: tanpa.add(os.path.basename(str(it.get("src")))); continue
        geser = x.get("mulai", 0); sama = lambda o: o is not None and o.get("src") == it.get("src")
        prev, nxt = (items[n - 1] if n else None), (items[n + 1] if n + 1 < len(items) else None); tepi = []
        if not (sama(prev) and abs(ujung(prev) - it.get("src_in", 0)) <= 1 / FPS): tepi.append(("awal", it.get("src_in", 0), it.get("at", 0)))
        if it.get("dur") and not (sama(nxt) and abs(nxt.get("src_in", 0) - ujung(it)) <= 1 / FPS): tepi.append(("akhir", ujung(it), it.get("at", 0) + it["dur"]))
        for nama, t, final in tepi:
            cek += 1
            if sum(any(s + KATA_TEPI < t - geser < e - KATA_TEPI for s, e in iv) for iv in kata) >= 2: bad.append(f"{nama} potongan @ {final:.2f}s (sumber {t:.2f}s) di tengah kata")
    if not cek: return chk("potong_kata", "WARN", "[T] TIDAK DIPERIKSA — butuh transkrip_qc ber-waktu kata dari 2 ASR" + (f": {sorted(tanpa)}" if tanpa else ""), aktif=False)
    if tanpa: bad.append(f"tanpa waktu kata dari 2 ASR, tidak diperiksa: {sorted(tanpa)}")
    return _vonis("potong_kata", bad, f"{cek} tepi potongan audio di luar kata")

def _rentang(video, af, pola, d, video_filter=False):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vf" if video_filter else "-af", af, "-an" if video_filter else "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr
    out, s = [], None
    for m in re.finditer(pola + r"_(start|end): *(-?[\d.]+)", err):
        if m.group(1) == "start": s = max(float(m.group(2)), 0.0)
        elif s is not None: out.append((s, float(m.group(2)))); s = None
    return out + ([(s, d)] if s is not None else [])

def cek_hening(video, log, d):
    sp = [(s, e) for s, e in _rentang(video, f"silencedetect=n={HENING_DB}dB:d={HENING_MIN}", "silence", d) if e - s >= HENING_MIN - 1e-3]; bad = []; lama = None
    for s, e in sp:
        x = next((x for x in _l(_d(log).get("hening")) if _num(x.get("dari")) and _num(x.get("sampai")) and x["dari"] - 0.2 <= s and e <= x["sampai"] + 0.2), None)
        if not x or x.get("jenis") not in JENIS_HENING or not _isi(x.get("alasan")): bad.append(f"hening {s:.2f}–{e:.2f}s tanpa jenis ({'/'.join(JENIS_HENING)}) + alasan"); lama = None; continue
        if x["jenis"] == lama: bad.append(f"hening {s:.2f}–{e:.2f}s: jenis {lama} dipakai dua kali berturut-turut")
        lama = x["jenis"]
    return _vonis("hening_jenis", bad, f"{len(sp)} hening ≥{HENING_MIN}s, semua berjenis" if sp else f"tidak ada hening ≥{HENING_MIN}s di bawah {HENING_DB} dB", rentang=sp)

def cek_beku(video, pj, exc, d):
    """Gambar beku ≥0,5s yang tidak berasal dari segmen still/freeze/color, end card, atau deklarasi qc_exceptions check=frame_beku."""
    izin, t = [(x["from"], x["to"]) for x in _l(exc) if x.get("check") == "frame_beku" and _isi(x.get("reason")) and _num(x.get("from")) and _num(x.get("to"))], 0.0
    ec = _d(pj.get("end_card")).get("from")
    if _num(ec): izin.append((ec, d))
    for k, g in enumerate(_l(pj.get("segments"))):
        t -= _d(g.get("transition_in")).get("dur", 0) if k else 0; n = g["dur"] if "dur" in g else g.get("end", 0) - g.get("start", 0)
        if g.get("type") in ("still", "freeze", "color"): izin.append((t, t + n))
        t += n
    sisa = [(s, e) for s, e in qc_all.kurang_iv(_rentang(video, f"freezedetect=n=0.001:d={BEKU_MIN}", "freeze", d, True), [(a - 0.05, b + 0.05) for a, b in izin]) if e - s >= BEKU_MIN - 0.05]
    return _vonis("frame_beku", [f"gambar beku {s:.2f}–{e:.2f}s tak dideklarasikan" for s, e in sisa], "tidak ada gambar beku tak terdeklarasi", rentang=sisa)

# ------------------------------------------------------------------ v0.23.0: peta sambungan dan suara di sambungan
def _dur(g): return g["dur"] if "dur" in g else g.get("end", 0) - g.get("start", 0)

def mulai_segmen(pj):
    """Detik final awal tiap segmen (transisi mengurangi)."""
    out, t = [], 0.0
    for k, g in enumerate(_l(pj.get("segments"))):
        if k: t -= _d(g.get("transition_in")).get("dur", 0)
        out.append(round(t, 3)); t += _dur(g)
    return out

def item_sumber(pj):
    return sorted((it for it in _l(_d(pj.get("audio")).get("items")) if it.get("role", "source") == "source"), key=lambda it: it.get("at", 0))

def _akhir(it): return it.get("at", 0) + it["dur"] if _num(it.get("dur")) else math.inf
def _delta(it): return it.get("src_in", 0) - it.get("at", 0)

def sambungan_audio(pj):
    """[(item keluar, item masuk, akhir keluar)] tiap pergantian item audio sumber."""
    out, prev = [], None
    for it in item_sumber(pj):
        if prev is not None and _akhir(prev) < math.inf: out.append((prev, it, _akhir(prev)))
        if prev is None or _akhir(it) >= _akhir(prev): prev = it
    return out

def peta_sambungan(pj):
    """Fakta tiap batas antar segmen, dari data project saja: lompatan sumber, urutan mundur, offset J/L NYATA
    (segments vs audio.items; negatif = J, positif = L; keduanya sekaligus = silang/crossfade), tinggi crop berganti."""
    segs, mulai = _l(pj.get("segments")), mulai_segmen(pj); items = item_sumber(pj); out = []
    ec = _d(pj.get("end_card")).get("from"); tol = 2 / FPS
    src_in = lambda g: g.get("src_in", g.get("start", 0))
    selaras = lambda it, g, t: it.get("src") == g.get("src") and abs(_delta(it) - (src_in(g) - t)) <= tol
    for k in range(1, len(segs)):
        a, b, T = segs[k - 1], segs[k], mulai[k]
        x = dict(di=T, segmen=k, sumber_sama=bool(a.get("src")) and a.get("src") == b.get("src"), lompatan=None, mundur=False, offsets=[], bingkai=None,
                 end_card=_num(ec) and T >= ec - 1 / FPS, potong=True, audio_menerus=False)
        if x["sumber_sama"] and a.get("type") == "clip" and b.get("type") == "clip":
            loncat = round(src_in(b) - (src_in(a) + _dur(a)), 3); x["lompatan"] = loncat
            x["potong"] = bool(b.get("transition_in")) or abs(loncat) > 1 / FPS
            x["mundur"] = src_in(b) < src_in(a)
        ha, hb = (_d(g.get("crop")).get("h") if g.get("mode", "crop") == "crop" else None for g in (a, b))
        if x["sumber_sama"] and _num(ha) and _num(hb) and abs(ha - hb) > 0.02 * max(ha, hb): x["bingkai"] = (ha, hb)
        # satu item audio yang tidak mengikuti gambar b menutup seluruh b: gambarnya saja yang meloncat, suaranya tidak
        x["audio_menerus"] = any(it.get("at", 0) < T - tol and _akhir(it) >= T + _dur(b) - tol and not selaras(it, b, T) for it in items)
        if x["potong"]:
            for it in items:
                if selaras(it, a, mulai[k - 1]) and it.get("at", 0) < T - tol and T + tol < _akhir(it) < math.inf: x["offsets"].append(round(_akhir(it) - T, 3))
                elif selaras(it, b, T) and it.get("at", 0) < T - tol and _akhir(it) > T + tol: x["offsets"].append(round(it.get("at", 0) - T, 3))
        out.append(x)
    return out

def klaim_jl(log):
    """Klaim J/L dari blok lama `jl_cut` DAN blok `teknik` (j_cut/l_cut): setara."""
    tk = [dict(x, jenis=x["teknik"], tujuan=x.get("tujuan") or x.get("alasan")) for x in _l(_d(_d(log).get("teknik")).get("dipakai")) if x.get("teknik") in ("j_cut", "l_cut")]
    return _l(_d(_d(log).get("jl_cut")).get("dipakai")) + tk

def selisih_segmen(pj):
    """Per segmen clip: selisih (src_in-mulai) gambar vs audio sumber sama yang DOMINAN (overlap terpanjang).
    Positif = gambar mendahului suara (L), negatif = suara mendahului gambar (J). [T v0.23.4, Sonnet ronde-3:
    klip-1 meleset 0,7 dtk dan klip-3 0,5 dtk menetap lolos karena peta lama hanya melihat tepi sambungan.]"""
    segs, mulai, items, out = _l(pj.get("segments")), mulai_segmen(pj), item_sumber(pj), []
    for g, T in zip(segs, mulai):
        if g.get("type", "clip") != "clip" or not g.get("src") or not _num(g.get("src_in", g.get("start"))): continue
        akhir = T + _dur(g); dom = None
        for it in items:
            if it.get("src") != g.get("src"): continue
            ov = min(akhir, _akhir(it)) - max(T, it.get("at", 0))
            if ov > 0 and (dom is None or ov > dom[0]): dom = (ov, it)
        if dom is None: continue
        ov, it = dom; sel = round((g.get("src_in", g.get("start", 0)) - T) - _delta(it), 3)
        # montase/insert disengaja: audio menerus menutup segmen penuh tanpa tepi audio di dalam segmen
        menerus = it.get("at", 0) <= T + 1 / FPS and _akhir(it) >= akhir - 1 / FPS
        out.append(dict(di=round(T, 3), sampai=round(akhir, 3), selisih=sel, overlap=round(ov, 3),
                        audio_at=it.get("at", 0), audio_sampai=round(_akhir(it), 3), audio_menerus=bool(menerus)))
    return out

def cek_templat_lintas(daftar):
    """Log lintas klip bukan templat [T v0.23.4, Sonnet ronde-3]. daftar=[(nama, log, manual_audit|None)].
    WARN saja: skor_kanal kandidat ditolak identik antar klip, alasan identik antar klip,
    lompatan_alasan menyalin alasan, bukti manual/ack identik antar butir. Skor nyata boleh kebetulan sama
    untuk kandidat TERPILIH; yang ditandai pola ditolak yang identik di >=2 klip."""
    bad = []
    def kumpul(fn):
        m = {}
        for nama, log, man in daftar:
            for kunci, nilai in fn(_d(log), man):
                if nilai: m.setdefault(kunci, {}).setdefault(nilai, []).append(nama)
        return m
    for kunci, nilai_map in kumpul(lambda log, man: [(f"skor_kanal {k.get('id')}", tuple(_d(k.get("skor_kanal")).get(x) for x in ("seen", "said", "text", "selaras")))
            for k in _l(_d(log.get("hook")).get("kandidat")) if k.get("putusan") == "tolak" and _d(k.get("skor_kanal"))]).items():
        for nilai, klip in nilai_map.items():
            if len(set(klip)) >= 2: bad.append(f"{kunci} kandidat ditolak identik {nilai} di {sorted(set(klip))}: skor kandidat nyata beda per klip, bukan templat")
    for kunci, nilai_map in kumpul(lambda log, man: [(f"alasan {k.get('id')}", str(k.get("alasan_kalah_skor") or k.get("alasan") or "").strip().lower())
            for k in _l(_d(log.get("hook")).get("kandidat")) if k.get("putusan") == "tolak"]).items():
        for nilai, klip in nilai_map.items():
            if len(nilai) >= 8 and len(set(klip)) >= 2: bad.append(f"{kunci} identik antar klip {sorted(set(klip))}: alasan nyata per klip")
    for nama, log, man in daftar:
        for e in _l(_d(log).get("sambungan")):
            a, la = str(e.get("alasan") or "").strip().lower(), str(e.get("lompatan_alasan") or "").strip().lower()
            if la and la == a: bad.append(f"{nama} sambungan {e.get('di')}s: lompatan_alasan menyalin alasan")
            if la and any(la == str(k.get("pembuka") or "").strip().lower() for k in _l(_d(_d(log).get("hook")).get("kandidat"))):
                bad.append(f"{nama} sambungan {e.get('di')}s: lompatan_alasan menyalin pembuka kandidat")
        bukti = [str(v.get("bukti") or v.get("evidence") or "").strip().lower() for v in (man.values() if isinstance(man, dict) else []) if isinstance(v, dict)]
        bukti = [b for b in bukti if len(b) >= 20]
        if len(bukti) >= 2 and len(set(bukti)) < len(bukti): bad.append(f"{nama}: bukti manual identik antar butir audit")
    return _vonis("templat_lintas_klip", bad, f"{len(daftar)} klip: skor/alasan/bukti tidak templat lintas klip")

def cek_disposisi_warn(cek, teks_review):
    """Tiap WARN QC wajib disposisi tertulis di review sheet [T v0.23.4]. Disposisi = baris memuat id cek
    dan kata disposisi/keputusan (diterima/diperbaiki/ditahan/PENDING + alasan). WARN saja."""
    bad = []
    for c in cek or []:
        if not isinstance(c, dict) or c.get("status") != "WARN": continue
        cid = str(c.get("id") or "")
        baris = [b for b in str(teks_review or "").splitlines() if cid and cid in b]
        if not any(re.search(r"disposisi|diterima|diperbaiki|ditahan|pending|keputusan", b, re.I) and len(b.strip()) >= len(cid) + 20 for b in baris):
            bad.append(f"WARN {cid} tanpa disposisi tertulis di review sheet")
    return _vonis("disposisi_warn", bad, "semua WARN QC berdisposisi tertulis di review sheet")

def cek_peta(pj, log, brief):
    """Klaim decision log vs data project + lompatan sumber besar + bingkai berganti. Hanya WARN."""
    peta = peta_sambungan(pj); bad = []; log = _d(log); dekat = lambda t, di, tol=2 / FPS: _num(di) and abs(t - di) <= tol
    overlap = [(n.get("at", 0), e) for p, n, e in sambungan_audio(pj) if e - n.get("at", 0) > CELAH_TOL]
    for x in klaim_jl(log):
        if x.get("jenis") not in ("j_cut", "l_cut") or not _num(x.get("di")) or not _num(x.get("offset_dtk")): continue   # kelengkapan dinilai `jl_cut`
        c = next((c for c in peta if dekat(c["di"], x["di"])), None)
        sama = [o for o in (c or {}).get("offsets", []) if (o < 0) == (x["jenis"] == "j_cut")]
        if not any(abs(o - x["offset_dtk"]) <= JL_OFFSET[0] + 1e-9 for o in sama):
            bad.append(f"log mengklaim {x['jenis']} {x['offset_dtk']:+}s @ {x['di']}s tetapi data project: " + (f"offset {c['offsets']}" if c else "tidak ada batas gambar di situ"))
    for x in _l(_d(log.get("teknik")).get("dipakai")):
        t, di = x.get("teknik"), x.get("di")
        if not _num(di): continue
        if t == "cold_open_flashback": ok = any(c["mundur"] for c in peta)
        elif t == "jump_cut": ok = any(dekat(c["di"], di) and c["sumber_sama"] and (c["lompatan"] or 0) > 1 / FPS for c in peta)
        elif t == "freeze_frame": ok = any(g.get("type") == "freeze" and s - 2 / FPS <= di <= s + _dur(g) + 2 / FPS for g, s in zip(_l(pj.get("segments")), mulai_segmen(pj)))
        elif t == "crossfade_audio": ok = any(a - 0.5 <= di <= b + 0.5 for a, b in overlap)
        elif t == "sound_bridge": ok = any(a - 0.5 <= di <= b + 0.5 for a, b in overlap) or any(dekat(c["di"], di, 0.5) and c["offsets"] for c in peta)
        else: continue
        if not ok: bad.append(f"log mengklaim {t} @ {di}s tetapi data project tidak menunjukkannya")
    entri = _l(log.get("sambungan"))
    for c in peta:
        if (c["lompatan"] or 0) >= LOMPATAN_BESAR and not c["end_card"] and not c["audio_menerus"] and not any(dekat(c["di"], e.get("di")) and _isi(e.get("lompatan_alasan")) for e in entri):
            bad.append(f"{c['di']:.2f}s: sumber meloncat {c['lompatan']:.1f}s; cek sebab yang hilang, atau tulis lompatan_alasan di entri sambungan")
    ganti = [c for c in peta if c["bingkai"]]
    if ganti: bad.append("tinggi crop berganti di " + ", ".join(f"{c['di']:.2f}s ({c['bingkai'][0]}->{c['bingkai'][1]})" for c in ganti) + ": bingkai bisa terlihat berkedip")
    if _d(_d(brief).get("prohibitions")).get("jl_cut") is True and any(len(c["offsets"]) == 1 and abs(c["offsets"][0]) >= JL_OFFSET[0] for c in peta):
        bad.append("brief melarang J/L-cut tetapi audio.items memuat offset J/L")
    klaim=[x for x in klaim_jl(log) if _num(x.get("di")) and _num(x.get("offset_dtk"))]
    for c in peta:
        if c["audio_menerus"]: offsets=[]
        else:
            # overlap crossfade pendek <=0,2 dtk ber-fade (§6.6) bukan split edit J/L
            fades=any((it.get("fade_out") or it.get("fade_in")) for it in item_sumber(pj) if abs(_akhir(it)-c["di"])<=0.25 or abs(it.get("at",0)-c["di"])<=0.25)
            offsets=[o for o in c["offsets"] if not (abs(o)<=0.2+1e-9 and fades)]
        for o in offsets:
            if abs(o) > 1.0 + 1e-9: bad.append(f"{c['di']:.2f}s: selisih audio-gambar {o:+.2f}s > 1,0s = J/L-cut apa pun label tekniknya, WARN keras wajib cek bibir pembicara terlihat [T, Sonnet ronde-2 klip-2 geser 2,38s]")
            elif abs(o) >= 0.1 - 1e-9 and not any(abs(x["di"]-c["di"])<=2/FPS and abs(x["offset_dtk"]-o)<=0.1+1e-9 for x in klaim):
                bad.append(f"{c['di']:.2f}s: selisih audio-gambar {o:+.2f}s >= 0,1s adalah J/L-cut apa pun label tekniknya; catat j_cut/l_cut offset jujur di log [T, Sonnet ronde-2]")
        if c["audio_menerus"] and c["lompatan"] is not None and 0.1-1e-9 <= abs(c["lompatan"]) <= 1.0+1e-9 and not any(abs(x["di"]-c["di"])<=2/FPS and abs(abs(x["offset_dtk"])-abs(c["lompatan"]))<=0.1+1e-9 for x in klaim):
            bad.append(f"{c['di']:.2f}s: gambar meloncat {c['lompatan']:+.2f}s di atas audio menerus = selisih audio-gambar J/L menetap sesudah titik ini; teks alasan tidak menghapusnya, catat j_cut/l_cut offset+rentang jujur atau sinkronkan [T v0.23.4]")
    # per segmen vs audio dominan: menangkap selisih menetap yang tepinya tidak selaras sisi mana pun (klip-1/3 ronde-3)
    sel_seg = selisih_segmen(pj)
    # §7a.7(d) [T v0.25.0]: selisih sumber >1,0 wajib catatan; montase/insert audio menerus
    # tidak lagi membungkam (celah selisih 17 dtk klip-4). Catatan sah: entri selisih_sumber
    # (rentang menutup segmen + alasan), atau teknik insert/montase ber-rentang+alasan yang
    # menutup segmen. Label teknik saja tidak cukup. J/L sah <=1,0 tidak tersentuh butir ini.
    def _rentang_menutup(r, dari, sampai):
        return isinstance(r, (list, tuple)) and len(r) == 2 and all(_num(v) for v in r) and r[0] <= dari + 0.1 and r[1] >= sampai - 0.1
    catatan_selisih = [x for x in _l(log.get("selisih_sumber")) if _isi(x.get("alasan"))]
    catatan_selisih += [x for x in _l(_d(log.get("teknik")).get("dipakai"))
                        if x.get("teknik") in ("insert_shot", "parallel_cut", "cutaway_reaksi") and _isi(x.get("alasan"))]
    for s in sel_seg:
        if abs(s["selisih"]) > SELISIH_CATAT + 1e-9 and s["overlap"] > 0.1:
            if not any(_rentang_menutup(x.get("rentang"), s["di"], s["sampai"]) for x in catatan_selisih):
                bad.append(f"segmen {s['di']:.2f}–{s['sampai']:.2f}s: selisih sumber suara-gambar {s['selisih']:+.2f}s > {SELISIH_CATAT}s tanpa catatan selisih_sumber (rentang + alasan ucapan tetap milik adegan yang tampak) §7a.7(d); montase/insert audio menerus tidak membungkam, label teknik saja tidak cukup")
            continue
        if abs(s["selisih"]) < 0.1 - 1e-9 or s["overlap"] <= 1.0: continue
        jujur = any(abs(x["offset_dtk"] - s["selisih"]) <= 0.1 + 1e-9 and s["di"] - 0.1 <= x["di"] <= s["sampai"] for x in klaim)
        if jujur and abs(s["selisih"]) <= 1.0: continue
        bad.append(f"segmen {s['di']:.2f}–{s['sampai']:.2f}s: gambar {'mendahului' if s['selisih'] > 0 else 'tertinggal dari'} suara {abs(s['selisih']):.2f}s menetap {s['overlap']:.2f}s vs audio dominan sumber sama"
                   + (" >1,0s WARN keras wajib cek bibir" if abs(s["selisih"]) > 1.0 else "") + "; sinkronkan atau catat J/L offset+rentang jujur terukur, teks alasan tidak menghapus [T v0.23.4, Sonnet ronde-3]")
    mundur = [c["di"] for c in peta if c["mundur"]]
    return _vonis("peta_sambungan", bad, f"{len(peta)} batas segmen; klaim log cocok dengan data" + (f"; urutan mundur @ {mundur}" if mundur else ""), peta=peta, selisih_segmen=sel_seg)

def _level(items, t):
    """Perkiraan level gabungan di detik t (1 = satu suara penuh), dari at/dur/fade/gain; isi suara tidak diketahui."""
    q = 0.0
    for it in items:
        s, e, fi, fo = it.get("at", 0), _akhir(it), it.get("fade_in") or 0, it.get("fade_out") or 0
        if t < s - 1e-9 or t >= e + (0 if fo else CELAH_TOL): continue
        a = 10 ** ((it.get("gain_db") or 0) / 20)
        if fi and t < s + fi: a *= max(t - s, 0) / fi
        if fo and t > e - fo: a *= max(e - t, 0) / fo
        q += a * a
    return math.sqrt(q)

def lubang_data(pj):
    """[(detik, pesan)] sambungan yang menurut data audio.items jatuh >= LUBANG_DB."""
    semua_item, out, batas = _l(_d(pj.get("audio")).get("items")), [], 10 ** (-LUBANG_DB / 20)
    for p, n, e in sambungan_audio(pj):
        a = n.get("at", 0); lo = min(e - (p.get("fade_out") or 0), a); hi = max(e, a + (n.get("fade_in") or 0))
        sunyi = sum(_level(semua_item, lo + i / 1000) <= batas for i in range(int(round((hi - lo) * 1000)) + 1)) / 1000
        if sunyi < LUBANG_MIN: continue
        menerus = p.get("src") == n.get("src") and abs(p.get("src_in", 0) + p["dur"] - n.get("src_in", 0)) <= 1 / FPS and abs(e - a) <= 1 / FPS
        t = round((e + a) / 2, 3)
        out.append((t, f"{t:.2f}s: " + ("sumber menerus dipecah fade-out+fade-in; jadikan satu item" if menerus else "suara jatuh tanpa overlap; pakai overlap pendek")))
    return out

def rms_db(video, hop=0.01, sr=8000):
    """Level dBFS per jendela `hop` dari audio berkas hasil; None bila tidak terbaca."""
    try: p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"], capture_output=True)
    except OSError: return None
    if p.returncode or len(p.stdout) < sr: return None
    x = array.array("h", p.stdout[:len(p.stdout) // 2 * 2])
    if sys.byteorder == "big": x.byteswap()
    n = int(sr * hop)
    return [10 * math.log10(sum(v * v for v in x[i:i + n]) / n / 32768 ** 2 + 1e-12) for i in range(0, len(x) - n + 1, n)]

def dip_db(db, t, hop=0.01):
    """Kedalaman dip (dB) di sekitar t terhadap level di kedua sisinya; dua jendela berurutan. None = tak terukur."""
    iv = lambda a, b: db[max(int(round(a / hop)), 0):max(int(round(b / hop)), 0)]
    kiri, kanan, tengah = iv(t - 0.6, t - 0.2), iv(t + 0.2, t + 0.6), iv(t - 0.2, t + 0.2)
    if not kiri or not kanan or len(tengah) < 2: return None
    acuan = min(statistics.median(kiri), statistics.median(kanan))
    if acuan < HENING_DB: return None   # sekitarnya sudah sunyi: bukan lubang di sambungan
    return acuan - min(max(a, b) for a, b in zip(tengah, tengah[1:]))

def cek_lubang_audio(pj, log, video=None, exc=()):
    """Lubang >= LUBANG_DB di sambungan: dari data audio.items dan/atau waveform hasil. Hening terdeklarasi dikecualikan. Hanya WARN."""
    izin = [(x["dari"], x["sampai"]) for x in _l(_d(log).get("hening")) if _num(x.get("dari")) and _num(x.get("sampai")) and x.get("jenis") in JENIS_HENING and _isi(x.get("alasan"))]
    izin += [(x["at"], x["at"] + x["dur"]) for x in _l(pj.get("hening")) if _num(x.get("at")) and _num(x.get("dur"))]
    izin += [(x["from"], x["to"]) for x in _l(exc) if x.get("check") == "lubang_audio" and _isi(x.get("reason")) and _num(x.get("from")) and _num(x.get("to"))]
    boleh = lambda t: any(a - 0.2 <= t <= b + 0.2 for a, b in izin)
    sj = sambungan_audio(pj); titik = [round((e + n.get("at", 0)) / 2, 3) for _, n, e in sj] if item_sumber(pj) else [t for t, _, _ in batas_segmen(pj)]
    data = [(t, m) for t, m in lubang_data(pj) if not boleh(t)]; gel = []; db = rms_db(video) if video and titik else None
    for t in titik if db else []:
        v = dip_db(db, t)
        if v is not None and v >= LUBANG_DB and not boleh(t): gel.append((t, f"{t:.2f}s: dip {v:.0f} dB di waveform hasil"))
    if not titik: return chk("lubang_audio", "PASS", "[T] tidak ada sambungan audio", lubang=[], data=[], waveform=[])
    return _vonis("lubang_audio", [m for _, m in data + gel], f"{len(titik)} sambungan tanpa lubang ≥{LUBANG_DB:.0f} dB ({'data + waveform' if db else 'data project saja'})",
                  lubang=sorted({t for t, _ in data + gel}), data=[t for t, _ in data], waveform=[t for t, _ in gel])

def cek_napas_sambungan(pj, pj_dir="."):
    """Napas antar kalimat di sambungan yang kita buat [T v0.26.0 §7a.7(e)]. Hanya WARN.
    Untuk tiap pergantian item audio sumber yang TIDAK menerus (berkas beda, atau delta
    sumber beda >1 frame — label montase/insert/J/L tidak mengecualikan), jeda diukur
    dari akhir kata terakhir kalimat keluar ke awal kata pertama kalimat masuk, waktu
    kata dua ASR (transkrip_qc) dipetakan lewat audio.items; kartu/catatan log bukan
    bukti dan lama crossfade bukan napas. WARN bila >=2 ASR sepakat jeda <0,30 dtk
    (termasuk negatif = kalimat bertumpuk) dan tidak ada L-cut reaksi yang sah: batas
    gambar >=0,30 dtk sebelum kalimat masuk mulai, kalimat keluar selesai di atas
    gambar reaksi itu, dan tidak ada tumpang tindih ucapan. Tanpa dua ASR yang bisa
    dipetakan di kedua sisi, sambungan itu TIDAK DIPERIKSA (disebut di pesan), bukan lolos diam-diam."""
    tq = {os.path.normpath(str(x.get("src"))): x for x in _l(pj.get("transkrip_qc"))}
    def kata_per_asr(it):
        x = tq.get(os.path.normpath(str(it.get("src")))); out = []
        for f in (x or {}).get("berkas") or []:
            q = next((q for q in (os.path.join(pj_dir, str(f)), str(f)) if os.path.isfile(q)), None)
            try: iv = qc_all.asr_baca(q)[0] if q else None
            except (ValueError, OSError): iv = None
            if iv is None: continue
            geser = it.get("at", 0) - it.get("src_in", 0) + x.get("mulai", 0)
            out.append([(s + geser, e + geser) for s, e in iv if e - s <= 1.5
                        and e + geser > it.get("at", 0) - 0.05 and s + geser < _akhir(it) + 0.05])
        return out
    batas_gambar = [t for t, _, _ in batas_segmen(pj)]
    bad, n, tanpa = [], 0, 0
    for p, q, e in sambungan_audio(pj):
        if p.get("src") == q.get("src") and abs(_delta(p) - _delta(q)) <= 1 / FPS: continue  # sumber menerus: jeda alami, bukan sambungan kita
        ka, kb = kata_per_asr(p), kata_per_asr(q)
        jeda = []
        for i in range(min(len(ka), len(kb))):
            keluar = [w for w in ka[i] if w[0] < e and w[1] <= e + 0.35]  # kata terakhir bisa selesai sesudah item berakhir (fade/L-cut)
            masuk = [w for w in kb[i] if w[0] >= q.get("at", 0) - 0.05]  # ekor kata sebelum src_in bukan kalimat masuk
            if keluar and masuk: jeda.append((masuk[0][0] - keluar[-1][1], keluar[-1][1], masuk[0][0]))
        if len(jeda) < 2: tanpa += 1; continue
        n += 1
        sempit = [j for j in jeda if j[0] < NAPAS_SAMBUNGAN - 1e-9]
        if len(sempit) < 2: continue
        # L-cut reaksi sah: gambar sudah berganti >=0,30 dtk sebelum kalimat masuk,
        # kalimat keluar selesai di atas gambar itu, ucapan tidak bertumpuk.
        if all(j[0] >= -1e-9 and any(t <= j[2] - NAPAS_SAMBUNGAN + 1e-9 and t <= j[1] + 1e-9 for t in batas_gambar) for j in sempit): continue
        g = min(j[0] for j in jeda)
        bad.append(f"{q.get('at', 0):.2f}s: jeda antar kalimat {g:+.2f}s < {NAPAS_SAMBUNGAN:.2f}s di sambungan sumber tak menerus "
                   f"(akhir kata keluar {min(j[1] for j in jeda):.2f}s, awal kata masuk {min(j[2] for j in jeda):.2f}s, dua ASR sepakat) §7a.7(e); "
                   "beri napas/reaksi asli atau L-cut reaksi, crossfade dan kartu bukan napas")
    return _vonis("napas_sambungan", bad,
                  f"{n} sambungan antar kalimat bernapas >={NAPAS_SAMBUNGAN:.2f}s atau L-cut reaksi sah"
                  + (f" ({tanpa} sambungan tanpa dua ASR terpetakan, tidak diperiksa)" if tanpa else ""),
                  diperiksa=n, tanpa_asr=tanpa)


def cek_perintah_aksi(log):
    """Perintah tanpa eksekusi terlihat [T v0.27.0 §7a.7(c) dua arah]. Hanya WARN.
    Mesin hanya mengukur entri pemicu tercatat di rantai_sebab dan jendelanya
    (aksi mulai -0,2 s/d +1,0 dtk dari kata kunci, terbaca >=0,5 dtk, bukti frame);
    apakah itu benar aksinya/subjeknya tetap vonis mata. Tanpa entri pemicu bukan lolos."""
    entri=[x for x in _l(_d(log).get("rantai_sebab")) if isinstance(x,dict) and x.get("pemicu")]
    bad=[]
    for x in entri:
        pm=_d(x.get("pemicu")); mulai,selesai,aksi=pm.get("mulai"),pm.get("selesai"),x.get("aksi_mulai_dtk")
        jalan=x.get("jalan_sah")
        if not (_num(mulai) and _num(selesai)): bad.append(f"pemicu {pm.get('kata','?')}: detik kata kunci dua ASR belum tercatat (§7a.7(c))"); continue
        if jalan in ("ditolak","ditunda","luar_frame","cold_open"):
            if not _isi(x.get("bukti_frame"),3): bad.append(f"pemicu {pm.get('kata')} jalan sah {jalan} tanpa bukti_frame (§7a.7(c))")
            continue
        if not _num(aksi): bad.append(f"pemicu {pm.get('kata')} {mulai:.2f}-{selesai:.2f}s: aksi_mulai_dtk kosong, perintah tanpa eksekusi tercatat (§7a.7(c))"); continue
        if aksi < mulai-0.2-1e-9 or aksi > selesai+1.0+1e-9:
            bad.append(f"pemicu {pm.get('kata')} {mulai:.2f}-{selesai:.2f}s: aksi mulai {aksi:.2f}s di luar jendela -0,2/+1,0 dtk (§7a.7(c))")
        if _num(x.get("aksi_terbaca_dtk")) and x["aksi_terbaca_dtk"] < 0.5-1e-9:
            bad.append(f"pemicu {pm.get('kata')}: aksi terbaca {x['aksi_terbaca_dtk']:.2f}s < 0,5s (§7a.7(c))")
        if not _isi(x.get("bukti_frame"),3): bad.append(f"pemicu {pm.get('kata')}: tanpa bukti_frame, TIDAK TERVERIFIKASI (§7a.7(c))")
        if not _isi(x.get("subjek"),3): bad.append(f"pemicu {pm.get('kata')}: subjek yang diperintah belum tercatat (§7a.7(c))")
    return _vonis("perintah_aksi", bad, f"{len(entri)} pemicu perintah/janji/penunjuk dibayar eksekusi dalam jendela" if entri else "tidak ada entri pemicu tercatat, tidak diperiksa bukan lolos", pemicu=len(entri))

def cek_ritme_shot(log):
    """Ritme potong terbaca [T v0.27.0 §7a.7(f)]. Hanya WARN.
    Membaca daftar shot tercatat ritme_shot.shot [{dari,sampai,info_baru?,montase?}]
    yang dihitung termasuk cut bawaan sumber; durasi segmen project bukan shot.
    Tanpa daftar disebut tidak diperiksa, bukan lolos."""
    rs=_d(_d(log).get("ritme_shot")); shot=[x for x in _l(rs.get("shot")) if isinstance(x,dict) and _num(x.get("dari")) and _num(x.get("sampai"))]
    if not shot: return _vonis("ritme_shot", [], "daftar shot ritme_shot.shot kosong, tidak diperiksa bukan lolos (§7a.7(f))", shot=0)
    bad=[]; dur=[x["sampai"]-x["dari"] for x in shot]
    for x,d in zip(shot,dur):
        if d < 0.25-1e-9 and not x.get("kilatan_disengaja"):
            bad.append(f"shot {x['dari']:.2f}-{x['sampai']:.2f}s {d:.2f}s <0,25s kilatan/potongan yatim (§7a.7(f)1)")
        elif d < 1.0-1e-9 and x.get("info_baru") and not x.get("montase"):
            bad.append(f"shot {x['dari']:.2f}-{x['sampai']:.2f}s {d:.2f}s <1,0s membawa informasi baru, wajib bukti terbaca (§7a.7(f)2)")
    run=0
    for d in dur+[9]:
        run=run+1 if d<1.0 else 0
        if run==2: bad.append("deret shot <1,0s berurutan dinilai satu gugus (§7a.7(f)4)")
    import statistics as _st
    return _vonis("ritme_shot", bad, f"{len(shot)} shot ASL {sum(dur)/len(dur):.2f}s median {_st.median(dur):.2f}s", shot=len(shot), asl=round(sum(dur)/len(dur),2))

def cek_payoff_utuh(log, pj, pj_dir="."):
    """Payoff utuh/proses beat kontak [T v0.28.0 §7a.7(c)]. Hanya WARN.
    Mesin hanya mengukur: kelengkapan entri inventaris_beat, cakupan rentang sumber
    beat di segments project, bukti_detik di dalam rentang_final, status uji mundur,
    dan berkas bukti_strip beat kontak ada. Mesin TIDAK membuktikan kontak/tangan/
    keterbacaan — itu vonis mata atas strip >=8 fps. Tanpa inventaris bukan lolos."""
    inv=_l(_d(log).get("inventaris_beat"))
    if not inv: return _vonis("payoff_utuh", [], "inventaris_beat kosong, tidak diperiksa bukan lolos (§7a.7(c) proses beat)", beat=0)
    segs=_l(_d(pj).get("segments")); bad=[]; ids=set(); cakupan={}
    JALAN=("elipsis_transit","awal_tidak_ada","payoff_diganti_pemilik","redundan")
    for x in inv:
        lab=str(x.get("id") or "?")
        if lab in ids: bad.append(f"beat {lab}: id inventaris ganda")
        ids.add(lab)
        for k in ("pelaku","aksi","sasaran"):
            if not _isi(x.get(k),3): bad.append(f"beat {lab}: {k} belum tercatat (satu pelaku, satu aksi, satu sasaran)")
        sm=_d(x.get("sumber")); dari,sampai=sm.get("dari"),sm.get("sampai")
        jalan=x.get("jalan_sah")
        if jalan is not None and jalan not in JALAN: bad.append(f"beat {lab}: jalan_sah {jalan!r} tidak dikenal ({'/'.join(JALAN)})")
        if jalan and not _isi(x.get("alasan")): bad.append(f"beat {lab}: jalan_sah {jalan} tanpa alasan tertulis")
        if not (_num(dari) and _num(sampai) and sampai>dari):
            bad.append(f"beat {lab}: sumber {{berkas,dari,sampai}} belum lengkap")
        else:
            berkas=os.path.basename(str(sm.get("berkas") or ""))
            iv=[]
            for g in segs:
                if g.get("type")!="clip" or os.path.basename(str(g.get("src") or ""))!=berkas: continue
                a=g.get("src_in",g.get("start",0)); iv.append((a,a+_dur(g)))
            tutup=0.0; cur=dari
            for a,b in sorted(iv):
                if b<=cur: continue
                if a>cur: break
                cur=min(b,sampai); tutup=cur-dari
                if cur>=sampai: break
            # cakupan total (boleh dari beberapa segmen) untuk angka laporan
            total=sum(max(0.0,min(b,sampai)-max(a,dari)) for a,b in iv)
            pct=100.0*min(total,sampai-dari)/(sampai-dari); cakupan[lab]=round(pct,1)
            if pct<100.0-1e-6 and not jalan:
                bad.append(f"beat {lab}: cakupan sumber {dari}-{sampai}s hanya {pct:.0f}% di segments (kehilangan {(sampai-dari)-min(total,sampai-dari):.3f}s sumber); shot pembawa beat tidak boleh dibuang/dipotong demi ritme/durasi (§7a.7(c))")
        rf=x.get("rentang_final"); bd=x.get("bukti_detik")
        if not (isinstance(rf,(list,tuple)) and len(rf)==2 and all(_num(v) for v in rf) and rf[0]<rf[1]):
            bad.append(f"beat {lab}: rentang_final [dari,sampai] detik final belum tercatat")
        elif not _num(bd):
            bad.append(f"beat {lab}: bukti_detik belum tercatat (field tersendiri, nama berkas tidak dipercaya)")
        elif not rf[0]-1/FPS <= bd <= rf[1]+1/FPS:
            bad.append(f"beat {lab}: bukti_detik {bd}s di luar rentang_final {rf[0]}-{rf[1]}s: bukti salah waktu, tidak menunjukkan klaim beat")
        if x.get("kontak") is True:
            st=x.get("bukti_strip")
            if not _isi(str(st or ""),3): bad.append(f"beat kontak {lab}: tanpa bukti_strip >=8 fps render final; satu frame hanya keadaan (§7a.7(c))")
            elif not os.path.isfile(os.path.join(pj_dir,str(st))): bad.append(f"beat kontak {lab}: bukti_strip {st} tidak ada di disk, TIDAK TERVERIFIKASI")
        stt=x.get("status_uji_mundur")
        if stt not in ("utuh","berkurang","hilang","diganti"):
            bad.append(f"beat {lab}: status_uji_mundur belum divonis vs versi terbaik (utuh/berkurang/hilang/diganti)")
        elif stt in ("berkurang","hilang") and not jalan:
            bad.append(f"beat {lab}: uji mundur {stt} vs versi terbaik = TAHAN editorial (§7a.7(c)); hanya pemilik menerima tertulis")
    return _vonis("payoff_utuh", bad, f"{len(inv)} beat inventaris cakupan sumber penuh, bukti_detik di rentang, uji mundur utuh/diganti sah (kontak tetap vonis mata atas strip)", beat=len(inv), cakupan=cakupan)

def cek_kata_tumpuk(pj, pj_dir="."):
    """Pasangan cek lubang: overlap tidak boleh membuat dua ucapan bertabrakan. ASR bila ada; tanpa ASR, overlap panjang = dengar ulang."""
    tq = {os.path.normpath(str(x.get("src"))): x for x in _l(pj.get("transkrip_qc"))}; bad, tanpa, n_ov = [], 0, 0
    def kata(it, a, b):   # satu daftar per berkas ASR, dalam detik final, dibatasi jendela overlap
        x = tq.get(os.path.normpath(str(it.get("src")))); out = []
        for f in (x or {}).get("berkas") or []:
            q = next((q for q in (os.path.join(pj_dir, str(f)), str(f)) if os.path.isfile(q)), None)
            try: iv = qc_all.asr_baca(q)[0] if q else None
            except (ValueError, OSError): iv = None
            if iv is None: continue
            geser = it.get("at", 0) - it.get("src_in", 0) + x.get("mulai", 0)
            out.append([(max(s + geser, a), min(e + geser, b)) for s, e in iv if e - s <= 1.5 and min(e + geser, b) > max(s + geser, a)])
        return out
    for p, n, e in sambungan_audio(pj):
        a = n.get("at", 0); b = min(e, _akhir(n))
        if b - a <= CELAH_TOL or (p.get("src") == n.get("src") and abs(_delta(p) - _delta(n)) <= 2 / FPS): continue
        n_ov += 1; ka, kb = kata(p, a, b), kata(n, a, b)
        if not ka or not kb:
            tanpa += 1
            if b - a > OVERLAP_PANJANG: bad.append(f"{a:.2f}–{b:.2f}s: dua suara berbeda bertumpuk {b - a:.2f}s tanpa ASR; dengar ulang")
            continue
        sepakat = sum(any(min(u[1], v[1]) - max(u[0], v[0]) > TUMPUK_MIN for u in i for v in j) for i, j in zip(ka, kb))
        if sepakat >= min(2, len(ka), len(kb)): bad.append(f"{a:.2f}–{b:.2f}s: kata bertumpuk di overlap")
    return _vonis("kata_tumpuk", bad, f"{n_ov} overlap, tidak ada kata bertumpuk" + (f" ({tanpa} overlap pendek tanpa ASR, tidak diperiksa)" if tanpa else ""), overlap=n_ov, tanpa_asr=tanpa)

# ------------------------------------------------------------------ v0.24.0: skor empat kanal (§7a)
def _kanal4(log): return _d(_d(log).get("kanal"))

def vektor_kanal(log):
    """Vektor vonis empat kanal untuk laporan; TIDAK ada skor total. belum_dinilai != lolos."""
    k = _kanal4(log); out = {}
    for nama in KANAL4:
        e = _d(k.get(nama)); v = e.get("vonis")
        out[nama] = v if v in KANAL4_VONIS else "belum_dinilai"
    return out

def skor_kanal(log):
    """Skor per kanal untuk laporan (N2: posting_gate mencocokkannya ke formulir gerbang)."""
    k = _kanal4(log)
    return {nama: _d(k.get(nama)).get("skor") for nama in KANAL4}

def cek_kanal_lengkap(log):
    """Blok `kanal` decision log lengkap dan konsisten [T v0.24.0 §7a]. PENDING menahan (T3 review 29 Des).
    Tiap kanal: vonis lolos/tahan/belum_dinilai/tidak_berlaku(+alasan); lolos/tahan wajib skor 0-100,
    empat butir @25 yang jumlahnya = skor, penilai, sampel, bukti; visual wajib bukti frame.
    Skor <60 tidak boleh vonis lolos; tahan pada skor >=60 wajib veto/alasan tertulis. Skor total dilarang."""
    k = _kanal4(log); bad = []
    if not k: return _vonis_kanal("kanal_lengkap", ["blok kanal empat kanal belum ada di decision log (§7a: naskah/audio/visual/gabungan, tanpa skor total)"], "", vektor=vektor_kanal(log), skor_kanal=skor_kanal(log))
    if any(x in k for x in ("total", "skor_total", "rata_rata")): bad.append("kanal memuat skor total/rata-rata: dilarang, vonis klip mengikuti kanal terburuk sebagai vektor (§7a)")
    for nama in KANAL4:
        e = _d(k.get(nama)); v = e.get("vonis")
        if v not in KANAL4_VONIS:
            bad.append(f"kanal {nama}: vonis belum diisi/sah (lolos/tahan/belum_dinilai/tidak_berlaku)"); continue
        if v == "belum_dinilai":
            bad.append(f"kanal {nama}: belum_dinilai tidak sama dengan lolos"); continue
        if v == "tidak_berlaku":
            if not _isi(e.get("tidak_berlaku_alasan")): bad.append(f"kanal {nama}: tidak_berlaku tanpa alasan tertulis")
            continue
        skor, butir = e.get("skor"), _d(e.get("butir"))
        # tanpa_angka: vonis sah tanpa skor karangan, mis. audio lolos atas telinga pemilik
        # atau tahan veto mesin sebelum didengar (review Sonnet 28 Des 2026); bukti tetap wajib di bawah.
        tanpa_angka = e.get("tanpa_angka") is True and not _num(skor)
        if not tanpa_angka and (not _num(skor) or not 0 <= skor <= 100): bad.append(f"kanal {nama}: skor 0-100 belum diisi")
        nilai = [butir.get(b) for b in KANAL4_BUTIR[nama]]
        if tanpa_angka:
            pass
        elif not all(_num(x) and 0 <= x <= 25 for x in nilai):
            bad.append(f"kanal {nama}: empat butir @25 belum lengkap ({'/'.join(KANAL4_BUTIR[nama])})")
        elif _num(skor) and abs(sum(nilai) - skor) > 1:
            bad.append(f"kanal {nama}: jumlah butir {sum(nilai):g} != skor {skor:g}")
        if _num(skor) and skor < KANAL4_MIN and v == "lolos":
            bad.append(f"kanal {nama}: skor {skor:g} < {KANAL4_MIN} tetapi vonis lolos")
        if _num(skor) and skor >= KANAL4_MIN and v == "tahan" and not (e.get("veto") is True or _isi(e.get("veto_alasan")) or _isi(e.get("alasan_tahan"))):
            bad.append(f"kanal {nama}: skor {skor:g} >= {KANAL4_MIN} tetapi tahan tanpa veto/alasan tertulis")
        if not _isi(e.get("penilai"), 3): bad.append(f"kanal {nama}: penilai belum dicatat")
        if not _isi(e.get("sampel")): bad.append(f"kanal {nama}: sampel yang dinilai belum dicatat (mis. render bersih, transkrip, audio-only)")
        if nama == "visual":
            gagal = _l(e.get("segmen_gagal"))
            if not (_isi(e.get("bukti_frame"), 3) or any(_isi(g.get("bukti_frame"), 3) for g in gagal)):
                bad.append("kanal visual: vonis tanpa bukti frame (bukti_frame kanal atau per segmen_gagal)")
            for g in gagal:
                if not (_num(g.get("dari")) and _num(g.get("sampai")) and g["sampai"] > g["dari"] and _isi(g.get("alasan")) and _isi(g.get("bukti_frame"), 3)):
                    bad.append(f"kanal visual: segmen_gagal {g.get('dari')}-{g.get('sampai')}s belum lengkap (dari/sampai/alasan/bukti_frame)")
        elif not _isi(e.get("bukti")):
            bad.append(f"kanal {nama}: bukti penilaian belum dicatat")
    return _vonis_kanal("kanal_lengkap", bad, "empat kanal lengkap: " + " / ".join(f"{n} {vektor_kanal(log)[n]}" for n in KANAL4), vektor=vektor_kanal(log), skor_kanal=skor_kanal(log))

def cek_kanal_gagal(log):
    """Kanal tahan / veto yang diabaikan [T v0.24.0 §7a]. PENDING menahan mesin (T3); vonis TAHAN menahan posting
    secara editorial walau bukan FAIL mesin. Kanal tahan wajib disposisi tertulis."""
    k = _kanal4(log); bad = []
    for nama in KANAL4:
        e = _d(k.get(nama)); v = e.get("vonis")
        if v == "tahan":
            bad.append(f"kanal {nama} TAHAN (skor {e.get('skor')}): vonis klip mengikuti kanal terburuk"
                       + ("" if _isi(e.get("disposisi")) else "; disposisi belum tertulis"))
        elif v == "lolos" and e.get("veto") is True:
            bad.append(f"kanal {nama}: veto tercatat tetapi vonis lolos")
    vis = _d(k.get("visual"))
    for g in _l(vis.get("segmen_gagal")):
        if _num(g.get("dari")) and _num(g.get("sampai")) and g["sampai"] - g["dari"] >= VETO_VISUAL_MIN - 1e-9 and vis.get("vonis") == "lolos":
            bad.append(f"kanal visual: segmen gagal {g['dari']:.1f}-{g['sampai']:.1f}s >= {VETO_VISUAL_MIN} dtk = veto, tetapi vonis lolos")
    return _vonis_kanal("kanal_gagal", bad, "tidak ada kanal tahan/veto: " + " / ".join(f"{n} {vektor_kanal(log)[n]}" for n in KANAL4), vektor=vektor_kanal(log), skor_kanal=skor_kanal(log))

def _entropi_frame(video, fps=ENTROPI_FPS, lebar=72):
    """Entropi ternormalisasi (0-1) per sampel frame abu-abu; [] bila video tidak terbaca.
    Hanya penanda kandidat bidang polos, bukan vonis: blur saja tidak bisa dipakai (langit kosong tajam)."""
    try:
        p = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(video), "-an",
                            "-vf", f"fps={fps},scale={lebar}:-2,format=gray", "-f", "rawvideo", "-"], capture_output=True)
        q = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                            "-of", "csv=p=0", str(video)], capture_output=True, text=True)
        w0, h0 = (float(x) for x in q.stdout.strip().split(",")[:2]); tinggi = max(2, round(lebar * h0 / w0 / 2) * 2)
    except (OSError, ValueError): return []
    ukuran = lebar * tinggi; data = p.stdout; out = []
    for i in range(0, len(data) - ukuran + 1, ukuran):
        hist = [0] * 256
        for b in data[i:i + ukuran]: hist[b] += 1
        out.append(-sum((c / ukuran) * math.log2(c / ukuran) for c in hist if c) / 8)
    return out

def kandidat_segmen_visual(pj, video=None, t_end=None):
    """Kandidat segmen visual yang wajib dilihat penilai [T v0.24.0 §7a]; mesin menandai, manusia memvonis.
    Sumber: rentang sumber dipakai ulang (gambar sama tayang dua kali), shot sangat pendek (<0,5 dtk),
    dan rentang entropi rendah menerus >=0,5 dtk di luar end card dan segmen freeze/still/color."""
    segs, mulai, out = _l(pj.get("segments")), mulai_segmen(pj), []
    rentang = []
    for g, T in zip(segs, mulai):
        if g.get("type", "clip") != "clip" or not g.get("src") or not _num(g.get("src_in", g.get("start"))): continue
        s = g.get("src_in", g.get("start", 0)); rentang.append((g["src"], s, s + _dur(g), T))
        if _dur(g) < VETO_VISUAL_MIN - 1e-9 and (t_end is None or T < t_end):
            out.append(dict(dari=round(T, 3), sampai=round(T + _dur(g), 3), jenis="shot_pendek",
                            sinyal=f"shot {_dur(g):.2f} dtk < {VETO_VISUAL_MIN} dtk"))
    for i, (src, s, e, T) in enumerate(rentang):
        for src2, s2, e2, T2 in rentang[:i]:
            if src != src2: continue
            ov = min(e, e2) - max(s, s2)
            if ov > 1 / FPS:
                dari = T + max(s, s2) - s
                out.append(dict(dari=round(dari, 3), sampai=round(dari + ov, 3), jenis="sumber_ganda",
                                sinyal=f"rentang sumber {src} {max(s, s2):.1f}-{min(e, e2):.1f}s sudah tayang di {T2 + max(s, s2) - s2:.1f}s"))
    if video:
        ent = _entropi_frame(video); langkah = 1 / ENTROPI_FPS
        rendah_ambang = lambda x: x <= ENTROPI_POLOS or x <= statistics.median(ent) - ENTROPI_TURUN
        bebas = [(T, T + _dur(g)) for g, T in zip(segs, mulai) if g.get("type") in ("freeze", "still", "color")]
        rendah = [i for i, x in enumerate(ent) if rendah_ambang(x)
                  and (t_end is None or i * langkah < t_end)
                  and not any(a - langkah < i * langkah < b for a, b in bebas)]
        run = []
        for i in rendah + [None]:
            if run and (i is None or i != run[-1] + 1):
                dari, sampai = run[0] * langkah, (run[-1] + 1) * langkah
                if sampai - dari >= VETO_VISUAL_MIN - 1e-9:
                    out.append(dict(dari=round(dari, 3), sampai=round(sampai, 3), jenis="entropi_rendah",
                                    sinyal=f"entropi rendah/turun menerus (min {min(ent[i] for i in run):.2f}, median klip {statistics.median(ent):.2f}); bidang polos/subjek hilang?"))
                run = []
            if i is not None: run.append(i)
    return sorted(out, key=lambda x: (x["dari"], x["sampai"], x["jenis"]))

def cek_segmen_visual(pj, log, video=None, t_end=None):
    """Kandidat mesin yang belum dilihat penilai [T v0.24.0 §7a]. Hanya WARN.
    Kandidat dianggap dilihat bila bertumpang dengan segmen_gagal atau kandidat_dilihat
    (dari/sampai + putusan/alasan + bukti_frame) di blok kanal.visual."""
    kandidat = kandidat_segmen_visual(pj, video, t_end)
    vis = _d(_kanal4(log).get("visual"))
    dilihat = [g for g in _l(vis.get("segmen_gagal")) if _num(g.get("dari")) and _num(g.get("sampai"))]
    dilihat += [g for g in _l(vis.get("kandidat_dilihat")) if _num(g.get("dari")) and _num(g.get("sampai"))
                and _isi(g.get("putusan") or g.get("alasan")) and _isi(g.get("bukti_frame"), 3)]
    bad = [f"kandidat {c['jenis']} {c['dari']:.2f}-{c['sampai']:.2f}s belum dilihat penilai ({c['sinyal']}); lihat frame penuh, vonis di segmen_gagal/kandidat_dilihat + bukti_frame"
           for c in kandidat if not any(min(c["sampai"], g["sampai"]) - max(c["dari"], g["dari"]) > 0 for g in dilihat)]
    return _vonis("segmen_visual", bad, f"{len(kandidat)} kandidat segmen visual semuanya sudah dilihat penilai", kandidat=kandidat)

def semua(pj, brief, cards, pj_dir=".", video=None, d=None, exc=()):
    """Semua baris laporan. pj None -> satu baris WARN."""
    if pj is None: return [chk("taste", "WARN", "[T] TIDAK DIPERIKSA — cek editing butuh --project", aktif=False)]
    cards = cards or []; d = d or sum(g["dur"] if "dur" in g else g.get("end", 0) - g.get("start", 0) for g in _l(pj.get("segments"))) - sum(_d(g.get("transition_in")).get("dur", 0) for g in _l(pj.get("segments"))[1:])
    t_end = qc_all.end_card_start(cards, pj, d)[0]; r = [cek_audio_tambahan(pj, brief), cek_efek_tambahan(pj, brief)]
    log, galat = muat_log(pj, pj_dir)
    if is_k9(pj, brief): r.append(chk("decision_log", "PASS", "tidak berlaku: K9 (hook dan naskah milik script-forge; transisi milik rencana shot)", aktif=False))
    elif log is None: r.append(chk("decision_log", "PENDING", "[T] " + (galat or "TIDAK ADA — hook, sambungan, uji tonton, dan bocor belum tercatat (project.json `decision_log`, templates/decision-log.example.json)"), aktif=False))
    else: r += [cek_hook(log, cards, t_end), cek_hook_kanal(log), cek_sambungan(log, pj), cek_bukti_beat(log, pj_dir)] + cek_kelengkapan(log, pj, t_end, d, brief, cards, video) + [cek_log(log, t_end), cek_naskah_produk(log), cek_kanal_lengkap(log), cek_kanal_gagal(log), cek_segmen_visual(pj, log, video, t_end)]
    if cards: r += [cek_area(cards, pj, brief), cek_sinyal(cards)]
    r.append(cek_potong_kata(pj, pj_dir))
    if not is_k9(pj, brief): r.append(cek_peta(pj, log, brief))
    r += [cek_lubang_audio(pj, log, video, exc), cek_kata_tumpuk(pj, pj_dir), cek_napas_sambungan(pj, pj_dir)]
    if log is not None and not is_k9(pj, brief): r += [cek_perintah_aksi(log), cek_ritme_shot(log), cek_payoff_utuh(log, pj, pj_dir)]
    if video:
        if cards: r.append(cek_kontras(cards, pj, video, d))
        r.append(cek_hook_piksel(cards, pj, video))
        r += [cek_hening(video, log, d), cek_beku(video, pj, exc, d)]
    return r

# ------------------------------------------------------------------ alat bantu
def durasi(video): return float(qc_all.probe(video)["format"]["duration"])
def durasi_gambar(video):
    """Durasi aliran VIDEO; audio AAC sering lebih panjang, dan frame sesudah gambar habis tidak ada."""
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=duration", "-of", "csv=p=0", video], capture_output=True, text=True)
    try: return float(p.stdout.strip().split(",")[0])
    except ValueError: return durasi(video)   # wadah tanpa durasi per aliran (mis. mkv)

def potongan(video, ambang=0.3):
    """Detik ganti shot menurut skor scene ffmpeg. Perkiraan: dissolve lambat bisa lolos, kilatan bisa terhitung."""
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", "-i", video, "-vf", f"select='gt(scene,{ambang})',metadata=print:file=-", "-an", "-f", "null", "-"], capture_output=True, text=True)
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", p.stdout)]

def statistik(video, ambang=0.3):
    d, pot, pakai = durasi_gambar(video), potongan(video, ambang), ambang
    if not pot and ambang > 0.1: pot, pakai = potongan(video, 0.1), 0.1   # prosedur S2/F7-4
    b = [0.0] + [t for t in pot if 0.04 < t < d - 0.04] + [d]; s = [y - x for x, y in zip(b, b[1:])]
    babak = [[y for x, y in zip(b, s) if d * i / 3 <= x < d * (i + 1) / 3] for i in range(3)]
    return {"berkas": os.path.basename(video), "sha256": hashlib.sha256(open(video, "rb").read()).hexdigest(), "durasi": round(d, 2), "shot": len(s), "asl": round(d / len(s), 2), "median": round(statistics.median(s), 2),
            "terpanjang": round(max(s), 2), "persen_di_bawah_1s": round(100 * sum(x < 1 for x in s) / len(s), 1), "median_per_babak": [round(statistics.median(x), 2) if x else None for x in babak], "ambang_scene": pakai}

def ukur(ref, lain=(), klip=None, ambang=0.3):
    R = [statistik(v, ambang) for v in ref]; unik = len({x["sha256"] for x in R}); K = ("asl", "median", "persen_di_bawah_1s")
    h = {"aturan_hitung": "shot = rentang antar skor scene > ambang; kartu judul dan end card ikut dihitung; kecepatan putar 1x; verifikasi mata wajib", "referensi": R, "format_lain": [statistik(v, ambang) for v in lain], "gerbang": False}
    if unik < 2: return dict(h, kalibrasi=None, catatan=f"BELUM SAH: {unik} referensi unik, butuh ≥2 seformat; angka hanya pengamatan")
    rentang = {k: [min(x[k] for x in R), max(x[k] for x in R)] for k in K}; h.update(kalibrasi=rentang, catatan="alat kalibrasi pacing, BUKAN gerbang; klip di luar rentang = bahan tanya, bukan cacat")
    if h["format_lain"]: h["pembeda_format"] = {k: all(not rentang[k][0] <= x[k] <= rentang[k][1] for x in h["format_lain"]) for k in K}   # False: pola juga ada di format lain
    if klip: s = statistik(klip, ambang); h["klip"] = s; h["posisi_klip"] = {k: "di bawah" if s[k] < rentang[k][0] else "di atas" if s[k] > rentang[k][1] else "di dalam" for k in K}
    return h

def detik_lembar(d, pot, n):
    """n detik: awal, sesudah tiap potongan, akhir; sisanya mengisi celah terlebar. Potongan terlalu banyak -> dipilih merata."""
    wajib = sorted({0.0, round(d - 0.1, 3)} | {round(t + 0.1, 3) for t in pot if t + 0.1 < d - 0.1})
    if len(wajib) > n: return [wajib[round(i * (len(wajib) - 1) / (n - 1))] for i in range(n)]
    while len(wajib) < n: i = max(range(len(wajib) - 1), key=lambda i: wajib[i + 1] - wajib[i]); wajib.insert(i + 1, round((wajib[i] + wajib[i + 1]) / 2, 3))
    return wajib

def lembar(video, out, n=None):
    d=durasi_gambar(video)
    if n is None: n=min(60, int(d)+2)  # contact sheet penuh 1 fps termasuk end card [T, Sonnet ronde-2]
    if not 12 <= n <= 60: sys.exit("--n harus 12–60 (default: penuh 1 fps termasuk end card)")
    ts = detik_lembar(durasi_gambar(video), potongan(video), n); f = sorted({round(t * 30) for t in ts}); kol = 6
    vf = f"fps=30,select='{'+'.join(f'eq(n,{x})' for x in f)}',scale=240:-2,tile={kol}x{math.ceil(len(f) / kol)}:padding=6:color=gray"
    p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vf", vf, "-frames:v", "1", "-fps_mode", "vfr", "-q:v", "3", out], capture_output=True, text=True)
    if p.returncode: sys.exit("contact sheet gagal: " + p.stderr[-400:])
    return [x / 30 for x in f]

def tonton(video, folder):
    os.makedirs(folder, exist_ok=True); m, a = os.path.join(folder, "uji-mute.mp4"), os.path.join(folder, "uji-audio-only.m4a")
    for out, buang in ((m, "-an"), (a, "-vn")):
        p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, buang, "-c", "copy", out], capture_output=True, text=True)
        if p.returncode: sys.exit(f"gagal menulis {out}: {p.stderr[-300:]}")
    return m, a

def kata_asr(path):
    j = json.load(open(path, encoding="utf-8")); rows = next((j[k] for k in ("segments", "words") if k in j), []) if isinstance(j, dict) else j; out = []
    for r in _l(rows):
        for w in r.get("words") or [r]:
            s, e, t = w.get("start", w.get("s")), w.get("end", w.get("e")), str(w.get("word", w.get("w", w.get("text", "")))).strip()
            if _num(s) and _num(e) and t: out.append((s, e, t))
    if not out or any(len(t.split()) > 1 for _, _, t in out): raise ValueError("butuh JSON ASR ber-waktu per KATA")
    return sorted(out)

def penggal(kata, ambang, maks=7):
    """Kelompokkan kata: putus di jeda ≥ ambang atau sesudah 7 kata (lock #4)."""
    g = [[kata[0]]]
    for a, b in zip(kata, kata[1:]):
        if b[0] - a[1] >= ambang - 1e-9 or len(g[-1]) >= maks: g.append([])
        g[-1].append(b)
    return [(x[0][0], x[-1][1], " ".join(w[2] for w in x)) for x in g]

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    p = sp.add_parser("cek"); p.add_argument("--project", required=True); p.add_argument("--brief"); p.add_argument("--cards"); p.add_argument("--video"); p.add_argument("--out")
    p = sp.add_parser("ukur"); p.add_argument("--ref", action="append", required=True); p.add_argument("--format-lain", action="append", default=[]); p.add_argument("--klip"); p.add_argument("--ambang", type=float, default=0.3); p.add_argument("--out")
    p = sp.add_parser("lembar"); p.add_argument("--video", required=True); p.add_argument("--out", required=True); p.add_argument("--n", type=int, default=None, help="default penuh 1 fps termasuk end card")
    p = sp.add_parser("tonton"); p.add_argument("--video", required=True); p.add_argument("--out-dir", required=True)
    p = sp.add_parser("penggal"); p.add_argument("--asr", required=True); p.add_argument("--ambang", type=float, nargs=2, default=[0.30, 0.60]); p.add_argument("--out")
    p = sp.add_parser("templat-lintas"); p.add_argument("--log", action="append", required=True); p.add_argument("--manual", action="append", default=[]); p.add_argument("--out")
    p = sp.add_parser("disposisi"); p.add_argument("--qc", required=True); p.add_argument("--review-sheet", required=True); p.add_argument("--out")
    a = ap.parse_args(); L = lambda f: json.load(open(f, encoding="utf-8")) if f else None; hasil = None; rc = 0
    if a.cmd == "cek":
        pj, cj = L(a.project), L(a.cards); cards = cj["cards"] if isinstance(cj, dict) else cj
        hasil = semua(pj, L(a.brief), cards, os.path.dirname(os.path.abspath(a.project)), a.video, durasi(a.video) if a.video else None, pj.get("qc_exceptions") or [])
        for x in hasil: print(f"{x['status']:<6} {x['id']:<16} {x['detail']}")
        rc = int(any(x["status"] == "FAIL" for x in hasil))
    elif a.cmd == "ukur": hasil = ukur(a.ref, a.format_lain, a.klip, a.ambang); print(json.dumps(hasil, ensure_ascii=False, indent=1))
    elif a.cmd == "lembar": print("frame (kiri→kanan, atas→bawah): " + " ".join(f"{i + 1}={t:.2f}s" for i, t in enumerate(lembar(a.video, a.out, a.n))))
    elif a.cmd == "tonton": print("\n".join(tonton(a.video, a.out_dir)))
    elif a.cmd == "templat-lintas":
        mans = [L(f) for f in a.manual] + [None] * len(a.log)
        hasil = cek_templat_lintas([(os.path.basename(os.path.dirname(os.path.abspath(f))) or f, L(f), mans[i]) for i, f in enumerate(a.log)])
        print(f"{hasil['status']:<6} {hasil['id']:<16} {hasil['detail']}"); rc = int(hasil["status"] == "WARN")
    elif a.cmd == "disposisi":
        q = L(a.qc); cek = q.get("cek") if isinstance(q, dict) else q
        hasil = cek_disposisi_warn(cek, open(a.review_sheet, encoding="utf-8").read())
        print(f"{hasil['status']:<6} {hasil['id']:<16} {hasil['detail']}"); rc = int(hasil["status"] == "WARN")
    else:
        try: kata = kata_asr(a.asr)
        except ValueError as e: sys.exit(f"penggal: {e}")
        hasil = {"catatan": "KANDIDAT batas dari ASR mentah; kartu tetap disusun dari jeda yang didengar (lock #4)"}
        for nama, x in zip("ab", a.ambang):
            g = penggal(kata, x); hasil[nama] = {"ambang": x, "kartu": len(g), "satu_kata": sum(len(t.split()) == 1 for _, _, t in g), "di_bawah_1s": sum(e - s < 1 for s, e, _ in g), "daftar": [[round(s, 2), round(e, 2), t] for s, e, t in g]}
            print(f"{nama.upper()} jeda ≥{x}s: {len(g)} kartu, {hasil[nama]['satu_kata']} satu kata, {hasil[nama]['di_bawah_1s']} < 1,0s")
        print(hasil["catatan"])
    if getattr(a, "out", None) and hasil is not None: json.dump(hasil, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(rc)

if __name__ == "__main__": main()
