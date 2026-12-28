#!/usr/bin/env python3
"""test_qc_p0.py — regresi QC P0 (v0.12.6): lane kartu, hook_frame0, celah_kartu, cakupan_ucapan, kartu_sumber, --cards hilang, skema brief.
    python3 test_qc_p0.py [--lama DIR]
Tiap kasus dijalankan lewat CLI yang SAMA terhadap dua versi: baru (folder ini) dan LAMA. Versi lama = --lama DIR (berisi qc_all.py +
brief_audit.py) atau, bawaan, commit LAMA_COMMIT dari git. Beda commit itu dengan v0.12.5 hanya default --tp-max, dan uji ini menulis
--tp-max -3.5 eksplisit. Tanpa git/commit itu, pembuktian versi lama ditulis LEWAT (bukan lulus).
Waktu kartu kasus `klip3`/`klip4` = waktu kartu cacat produksi 27 Des 2026 sebelum revisi; teksnya netral. Video sintetis 18 dtk.
Semua kasus memakai video yang sama, jadi keluaran ffmpeg/ffprobe ASLI disimpan per perintah dan blok CLI qc_all (`__main__`) dijalankan lewat runpy;
tiga kasus kunci juga dijalankan sebagai proses CLI penuh dan kode keluarnya harus sama."""
import argparse, contextlib, io, json, os, re, runpy, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import _jalur; KODE = os.path.dirname(_jalur.S("qc_all.py"))
import _testkit, brief_audit, qc_all

LAMA_COMMIT = "9d2d98d"
D, END = 18.0, 16.0          # durasi video uji; end card mulai 16,0 (segmen terakhir)
IN = 0.4                     # src_in audio: waktu sumber = waktu final + 0,4 (menguji pemetaan)
FONT = _testkit.find_font()
STYLE = {"font": FONT, "size": 46, "title_size": 54, "wrap": 28, "boxborderw": 20, "y": "h-280", "line_spacing": 8}

def sub(i, s, e, text="kata yang diucapkan", **k): return dict({"id": i, "kind": "caption", "text": text, "start": s, "end": e}, **k)
def hook(s=0.0, e=2.8, **k):
    h = {"id": 1, "kind": "title", "lane": "hook", "text": "POLISI TIDAK BISA MENANGKAP DIA HARI INI", "lines": ["POLISI TIDAK BISA", "MENANGKAP DIA", "HARI INI"], "start": s, "end": e,
         "size": 72, "y": "300", "boxborderw": 28, "spoken": False, "sumber_klaim": "adegan kejar-kejaran, footage 5,9–13 dtk"}
    h.update(k); return {a: b for a, b in h.items() if b is not None}
def deret(iv, i0=2): return [sub(i0 + n, s, e) for n, (s, e) in enumerate(iv)]
def rapat(a, b, n=1.96):
    """Kartu berurutan celah 0,04 dari a sampai b."""
    out, t = [], a
    while b - t > n + 1.1: out.append((round(t, 2), round(t + n, 2))); t += n + 0.04
    return out + [(round(t, 2), b)]
def asr(iv, geser=0.0): return [{"start": s + IN + geser, "end": e + IN, "text": " dengar", "words": [{"w": " dengar", "s": s + IN + geser, "e": e + IN, "p": 0.6}]} for s, e in iv]

KLIP3 = [(0.2, 2.14), (2.18, 4.1), (5.1, 6.8), (12.5, 14.2), (14.85, 16.0)]                              # celah 6,80–12,50; kartu pertama 0,20
KLIP4 = [(0.1, 2.88), (2.92, 3.96), (4.0, 5.0), (5.04, 6.2), (6.24, 7.3), (15.0, 16.0)]                    # celah 7,30–15,00 (asli s.d. 15,50)
HOOK_ON, PENUH = {"hook": {"overlay_wajib": True}}, {"subtitle": {"cakupan": "penuh"}}
SEMUA = dict(HOOK_ON, **PENUH)
def celah(a, b, jenis="instrumental", reason="jeda lagu tanpa lirik, didengar ulang"): return {"check": "celah_kartu", "from": a, "to": b, "jenis": jenis, "reason": reason}

def kasus():
    """(nama, baru: exit, {id: status}, lama: exit, opsi). Tiap kasus negatif mengisolasi satu cek: semua cek lain yang disebut harus tetap hijau."""
    penuh = deret(rapat(0.0, 16.0)); solo = [hook(0.0, 1.9)] + deret(rapat(1.94, 16.0)); U = [(1.94, 16.0)]
    def lubang(a, b): return deret(rapat(0.0, a)) + deret(rapat(b, 16.0), 50)
    H0 = lambda **k: [hook(0.0, 1.9, **k)] + solo[1:]
    K = []; add = lambda n, ex, st, old, **o: K.append((n, ex, st, old, o))
    # --- kontrol positif
    add("KONTROL hook + subtitle bersamaan, lane beda, kotak terpisah", 0, {"kartu_lint": "PASS", "hook_frame0": "PASS", "celah_kartu": "PASS", "cakupan_ucapan": "PASS", "kartu_sumber": "PASS"}, 1, brief=SEMUA, cards=[hook()] + penuh)
    add("KONTROL celah instrumental 1,4s (di bawah ambang)", 0, {"celah_kartu": "PASS", "cakupan_ucapan": "PASS"}, 0, brief=PENUH, cards=lubang(11.1, 12.5), ucap=[(0, 11.1), (12.5, 16)])
    add("KONTROL celah instrumental 5,0s terdeklarasi", 0, {"celah_kartu": "WARN", "cakupan_ucapan": "PASS"}, 0, brief=PENUH, cards=lubang(6.0, 11.0), ucap=[(0, 6), (11, 16)], exc=[celah(6.0, 11.0)])
    add("KONTROL celah aksi 2,2s terdeklarasi", 0, {"celah_kartu": "WARN", "cakupan_ucapan": "PASS"}, 0, brief=PENUH, cards=lubang(6.0, 8.2), ucap=[(0, 6), (8.2, 16)], exc=[celah(6.0, 8.2, "aksi", "kejar-kejaran tanpa dialog")])
    add("KONTROL project lama tanpa kunci baru: celah lebar hanya WARN", 0, {"kartu_lint": "PASS", "celah_kartu": "WARN", "hook_frame0": "WARN"}, 0, brief={}, cards=deret(KLIP3))
    # --- hook_frame0
    add("klip 3: kartu pertama 0,20s, tanpa hook", 1, {"hook_frame0": "FAIL", "kartu_lint": "PASS"}, 0, brief=HOOK_ON, cards=deret(KLIP3))
    add("klip 4: hook 0,10s menyamar caption tanpa lane", 1, {"hook_frame0": "FAIL", "kartu_lint": "PASS"}, 0, brief=HOOK_ON, cards=deret(KLIP4))
    add("klip 2: frame 0 hanya subtitle dialog", 1, {"hook_frame0": "FAIL", "kartu_lint": "PASS"}, 0, brief=HOOK_ON, cards=penuh)
    add("hook diminta lewat project, bukan brief", 1, {"hook_frame0": "FAIL"}, 0, brief={}, pj=HOOK_ON, cards=penuh)
    add("hook mulai 0,10s", 1, {"hook_frame0": "FAIL", "kartu_lint": "PASS"}, 0, brief=HOOK_ON, cards=[hook(0.1, 1.9)] + solo[1:])
    add("hook durasi 1,2s", 1, {"hook_frame0": "FAIL"}, 0, brief=HOOK_ON, cards=[hook(0.0, 1.2, kind="caption", text="POLISI TIDAK BISA MENANGKAPNYA", lines=None, spoken=None)] + solo[1:], teks5=True)
    add("hook 1,26x subtitle", 1, {"hook_frame0": "FAIL", "kartu_lint": "PASS"}, 0, brief=HOOK_ON, cards=H0(size=58))
    add("hook 4 kata", 1, {"hook_frame0": "FAIL"}, 0, brief=HOOK_ON, cards=H0(text="POLISI TIDAK BISA MENANGKAPNYA", lines=["POLISI TIDAK", "BISA MENANGKAPNYA"]))
    add("hook 10 kata", 1, {"hook_frame0": "FAIL"}, 0, brief=HOOK_ON, cards=H0(text="a b c d e f g h i j", lines=["a b c d e", "f g h i j"]))
    add("hook tak diucapkan tanpa sumber_klaim", 1, {"hook_frame0": "FAIL"}, 0, brief=HOOK_ON, cards=H0(sumber_klaim=None))
    add("hook tak diucapkan memakai tanda kutip", 1, {"hook_frame0": "FAIL"}, 0, brief=HOOK_ON, cards=H0(text='"POLISI TIDAK BISA MENANGKAPNYA HARI INI"'))
    add("KONTROL hook sah tanpa subtitle bersamaan", 0, {"hook_frame0": "PASS", "kartu_lint": "PASS"}, 0, brief=HOOK_ON, cards=solo)
    # --- kartu_lint per lane + kartu_sumber (lama juga FAIL di dua kasus pertama: aturan lama tidak dilonggarkan)
    add("dua subtitle tumpang-tindih tetap FAIL", 1, {"kartu_lint": "FAIL"}, 1, brief={}, cards=[sub(2, 0, 2), sub(3, 1.5, 4)])
    add("kotak hook beririsan dengan subtitle", 1, {"kartu_lint": "FAIL", "hook_frame0": "PASS"}, 1, brief=HOOK_ON, cards=[hook(y="h-330")] + penuh)
    add("berkas QC membuang hook yang dirender", 1, {"kartu_sumber": "FAIL"}, 0, brief={}, cards=penuh, dirender=[hook()] + penuh)
    # --- celah_kartu
    add("klip 3: celah 6,80–12,50, kedua ASR kosong", 1, {"celah_kartu": "FAIL", "cakupan_ucapan": "PASS"}, 0, brief=PENUH, cards=deret(KLIP3), ucap=[])
    add("klip 4: celah 7,30–15,00, kedua ASR kosong", 1, {"celah_kartu": "FAIL", "cakupan_ucapan": "PASS"}, 0, brief=PENUH, cards=deret(KLIP4), ucap=[])
    add("alasan 'ASR tak sepakat' -> PENDING", 2, {"celah_kartu": "PENDING"}, 0, brief=PENUH, cards=lubang(6.0, 11.0), ucap=[], exc=[celah(6.0, 11.0, reason="kata tidak dikartukan, kedua ASR tak sepakat")])
    add("deklarasi tanpa reason", 1, {"celah_kartu": "FAIL"}, 0, brief=PENUH, cards=lubang(6.0, 11.0), ucap=[], exc=[celah(6.0, 11.0, reason="")])
    add("deklarasi jenis tak dikenal", 1, {"celah_kartu": "FAIL"}, 0, brief=PENUH, cards=lubang(6.0, 11.0), ucap=[], exc=[celah(6.0, 11.0, "lainnya")])
    add("deklarasi borongan 0–18s", 1, {"celah_kartu": "FAIL"}, 0, brief=PENUH, cards=lubang(6.0, 11.0), ucap=[], exc=[celah(0, 18)])
    add("end_card palsu di tengah segmen", 1, {"celah_kartu": "FAIL"}, 0, brief=PENUH, cards=deret(rapat(0, 13.5)), ucap=[], pj={"end_card": {"from": 13.6}})
    # --- cakupan_ucapan
    add("celah 1,6s berisi ucapan 1,0s", 1, {"cakupan_ucapan": "FAIL", "celah_kartu": "PASS"}, 0, brief=PENUH, cards=lubang(6.0, 7.6), ucap=[(0, 6), (6.3, 7.3), (7.6, 16)])
    add("KONTROL ucapan lepas 0,5s", 0, {"cakupan_ucapan": "PASS"}, 0, brief=PENUH, cards=lubang(6.0, 7.6), ucap=[(0, 6), (6.5, 7.0), (7.6, 16)])
    add("hanya SATU dari dua ASR mendengar ucapan", 1, {"cakupan_ucapan": "FAIL", "celah_kartu": "PASS"}, 0, brief=PENUH, cards=lubang(6.0, 7.6), ucap=[(0, 6), (7.6, 16)], ucap2=[(0, 6), (6.3, 7.3), (7.6, 16)])
    add("celah dideklarasikan instrumental padahal ASR mendengar ucapan", 1, {"cakupan_ucapan": "FAIL", "celah_kartu": "WARN"}, 0, brief=PENUH, cards=deret([(0, 2.14), (2.18, 4.1), (4.14, 6.8), (12.5, 14.2), (14.24, 16)]), ucap=[(0, 6.8), (7.4, 11.1), (12.5, 16)], exc=[celah(6.8, 12.5)])
    add("transkrip_qc tidak ada", 1, {"cakupan_ucapan": "FAIL", "celah_kartu": "PASS"}, 0, brief=PENUH, cards=penuh, tq=None)
    add("berkas transkrip hilang", 1, {"cakupan_ucapan": "FAIL"}, 0, brief=PENUH, cards=penuh, tq=["asr_a.json", "tidak-ada.json"])
    add("hanya satu berkas ASR", 1, {"cakupan_ucapan": "FAIL"}, 0, brief=PENUH, cards=penuh, tq=["asr_a.json"])
    add("berkas ASR yang sama dipakai dua kali", 1, {"cakupan_ucapan": "FAIL"}, 0, brief=PENUH, cards=penuh, tq=["asr_a.json", "asr_a.json"])
    add("transkrip turunan kartu (waktu + teks identik)", 1, {"cakupan_ucapan": "FAIL"}, 0, brief=PENUH, cards=penuh, tq=["asr_a.json", "turunan.json"])
    add("cards.json dipakai sebagai transkrip", 1, {"cakupan_ucapan": "FAIL"}, 0, brief=PENUH, cards=penuh, tq=["asr_a.json", "cards.json"])
    # --- --cards tidak diberikan
    add("brief meminta kartu, --cards tidak ada", 1, {"kartu_lint": "FAIL", "hook_frame0": "FAIL", "celah_kartu": "FAIL"}, 0, brief=SEMUA, cards=None, dirender=penuh)
    add("butir brief auto=kartu_lint, --cards tidak ada", 1, {"kartu_lint": "FAIL"}, 0, brief={"manual_items": [{"id": "M1", "requirement": "subtitle", "auto": "kartu_lint"}]}, cards=None)
    add("KONTROL brief tidak meminta kartu, --cards tidak ada", 0, {"kartu_lint": "WARN"}, 0, brief={}, cards=None, dirender=penuh)
    return K

def siapkan(w, n, o):
    d = os.path.join(w, f"k{n:02d}"); os.makedirs(d); J = lambda nama, x: json.dump(x, open(os.path.join(d, nama), "w", encoding="utf-8"), ensure_ascii=False)
    cards = o["cards"]
    if o.get("teks5"): cards = [dict(cards[0], text="POLISI TIDAK BISA MENANGKAPNYA LAGI", sumber_klaim="adegan 5,9–13 dtk")] + cards[1:]
    J("brief.json", dict(_testkit.mini_brief(), **o["brief"]))
    ucap = o.get("ucap", [(0.0, 16.0)]); J("asr_a.json", asr(ucap)); J("asr_b.json", asr(o.get("ucap2", ucap), 0.03))
    dirender = o.get("dirender", cards)
    if dirender is not None: J("cards.json", {"cards": dirender})
    if cards is not None: J("cards-qc.json", {"cards": cards})
    J("turunan.json", [{"start": c["start"] + IN, "end": c["end"] + IN, "text": c["text"]} for c in cards or []])
    pj = {"size": [1080, 1920], "style": STYLE, "qc_exceptions": o.get("exc", []), "end_card": {"from": END},
          "segments": [{"type": "clip", "src": "a.mp4", "dur": END}, {"type": "clip", "src": "b.mp4", "dur": D - END}],
          "audio": {"items": [{"role": "source", "src": "a.mp4", "src_in": IN, "at": 0, "dur": END}, {"role": "source", "src": "b.mp4", "src_in": 5, "at": END, "dur": D - END}]}}
    if dirender is not None: pj["cards"] = "cards.json"
    # T3 review 29 Des: project tanpa decision log = PENDING; fixture kontrol memakai log templat lengkap
    _log = json.load(open(os.path.join(HERE, "..", "templates", "decision-log.example.json"), encoding="utf-8"))
    pj["decision_log"] = {k: v for k, v in _log.items() if k != "_contoh"}
    tq = o.get("tq", ["asr_a.json", "asr_b.json"])
    if tq: pj["transkrip_qc"] = [{"src": "a.mp4", "berkas": tq}]
    pj.update(o.get("pj", {})); J("project.json", pj); return d, cards is not None

def ambil_lama(w, dari=None):
    """Folder berisi qc_all.py + brief_audit.py versi lama, atau None."""
    if dari: return os.path.abspath(dari)
    d = os.path.join(w, "lama"); os.makedirs(d)
    for f in ("qc_all.py", "brief_audit.py", "render.py"):
        try: p = subprocess.run(["git", "-C", HERE, "show", f"{LAMA_COMMIT}:scripts/{f}"], capture_output=True)
        except OSError: return None
        if p.returncode: return None
        open(os.path.join(d, f), "wb").write(p.stdout)
    return d

def video(w):
    """Video uji 18 dtk h264+aac 1080x1920, -18 LUFS."""
    out = os.path.join(w, "p0.mp4"); gain = 0.0
    for _ in range(2):   # putaran 1 mengukur loudness, putaran 2 mengoreksi
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=0x4060A0:s=1080x1920:r=30:d={D}", "-f", "lavfi", "-i", f"sine=f=440:r=48000:d={D}",
                        "-af", f"aformat=channel_layouts=stereo,volume={gain:.2f}dB", "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-shortest", out], check=True)
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", out, "-af", "ebur128", "-vn", "-f", "null", "-"], capture_output=True, text=True).stderr)
        if gain: break
        gain = -18.0 - float(m[-1])
    return out

def run(w, expect, skip, lama_dir=None):
    if not FONT: return skip("QC P0 v0.12.6", "font tidak ditemukan")
    w = os.path.join(w, "qc_p0"); os.makedirs(w); vid = video(w); lama = ambil_lama(w, lama_dir); K = kasus()
    if not lama: skip("QC P0: pembuktian versi lama", f"commit {LAMA_COMMIT} tidak bisa dibaca dari git (pakai --lama DIR)")
    siap = [siapkan(w, n, k[4]) for n, k in enumerate(K)]
    simpan, asli = dict(), subprocess.run
    def run_simpan(cmd, *x, **k):   # hanya analisis media (perintah identik -> hasil identik); selain itu jalan biasa
        if cmd[0] not in ("ffmpeg", "ffprobe"): return asli(cmd, *x, **k)
        if tuple(cmd) not in simpan: simpan[tuple(cmd)] = asli(cmd, *x, **k)
        return simpan[tuple(cmd)]
    def argumen(n, tag):
        d, ada = siap[n]; P = lambda f: os.path.join(d, f)
        return ["--video", vid, "--brief", P("brief.json"), "--project", P("project.json"), "--exceptions", P("project.json"), "--tp-max", "-3.5", "--out", P(f"qc_{tag}.json")] + (["--cards", P("cards-qc.json")] if ada else [])
    def qc(n, sk, tag):
        argv, jalur, out = sys.argv, list(sys.path), os.path.join(siap[n][0], f"qc_{tag}.json"); sys.argv = ["qc_all.py"] + argumen(n, tag); sys.path.insert(0, sk); subprocess.run = run_simpan; rc = 0
        try:
            with contextlib.redirect_stdout(io.StringIO()): runpy.run_path(os.path.join(sk, "qc_all.py"), run_name="__main__")
        except SystemExit as e: rc = e.code
        except Exception as e: return "CRASH", {"galat": {"status": "CRASH", "detail": repr(e)}}
        finally: sys.argv, subprocess.run = argv, asli; sys.path[:] = jalur
        return rc, {c["id"]: c for c in json.load(open(out, encoding="utf-8"))["cek"]}
    versi = [(KODE, "baru")] + ([(lama, "lama")] if lama else [])
    hasil = {(n, t): qc(n, sk, t) for sk, t in versi for n in range(len(K))}
    penuh_cli = [(i, sk, t) for i, x in enumerate(K) if x[0].startswith(("KONTROL hook + subtitle", "klip 3: celah", "alasan 'ASR")) for sk, t in versi]
    with ThreadPoolExecutor(2) as ex: rcs = list(ex.map(lambda j: asli([sys.executable, os.path.join(j[1], "qc_all.py")] + argumen(j[0], "cli_" + j[2]), capture_output=True).returncode, penuh_cli))
    expect(f"P0 {len(rcs)} proses CLI penuh = hasil runpy", rcs, [hasil[(i, t)][0] for i, _, t in penuh_cli])
    for n, (nama, rc, st, rc_lama, _) in enumerate(K):
        got, cek = hasil[(n, "baru")]
        expect(f"P0 baru | {nama}", (got, {k: cek.get(k, {}).get("status") for k in st}), (rc, st))
        if got != rc or any(cek.get(k, {}).get("status") != v for k, v in st.items()): print("       ", [(k, c["status"], c["detail"][:300]) for k, c in cek.items() if c["status"] in ("FAIL", "PENDING", "CRASH")])
        if lama: expect(f"P0 LAMA | {nama}", hasil[(n, "lama")][0], rc_lama)
    # --- brief_audit: kunci `text`, auto boolean, ending string (bentuk brief klip 2–4)
    d = os.path.join(w, "audit"); os.makedirs(d); J = lambda nama, x: json.dump(x, open(os.path.join(d, nama), "w"))
    J("buruk.json", dict(_testkit.mini_brief(), ending="end_card_brief", manual_items=[{"id": "B1", "text": "Hanya footage resmi", "auto": False}]))
    def audit(sk, brief, qcf=None):
        return subprocess.run([sys.executable, os.path.join(sk, "brief_audit.py"), "--brief", brief, "--out", "a"] + (["--qc", qcf] if qcf else []), capture_output=True, text=True, cwd=d)
    p = audit(KODE, "buruk.json")
    expect("P0 baru | brief_audit butir `text`: exit 3, pesan skema, tanpa traceback, tanpa laporan", (p.returncode, all(x in p.stderr for x in ("requirement", "`text`", "`auto`", "`ending`", "B1")), "Traceback" in p.stderr, os.path.exists(os.path.join(d, "a.json"))), (3, True, False, False))
    if lama: p = audit(lama, "buruk.json"); expect("P0 LAMA | brief_audit butir `text`: KeyError", "KeyError: 'requirement'" in p.stderr, True)
    J("baik.json", dict(_testkit.mini_brief(), **SEMUA, manual_items=[{"id": "B1", "requirement": "hook", "auto": "hook_frame0"}]))
    baris = lambda: {r["id"]: r["hasil"] for r in json.load(open(os.path.join(d, "a.json"), encoding="utf-8"))["item"]}
    if audit(KODE, "baik.json").returncode in (1, 2): b = baris(); expect("P0 baru | brief_audit: cek diminta tetapi tak ada di qc_report -> PENDING", (b.get("B1"), b.get("AUTO-celah_kartu"), b.get("AUTO-cakupan_ucapan")), ("PENDING",) * 3)
    audit(KODE, "baik.json", os.path.join(siap[0][0], "qc_baru.json")); b = baris()
    expect("P0 baru | brief_audit membaca hasil cek baru dari qc_report", (b.get("B1"), b.get("AUTO-celah_kartu"), b.get("AUTO-cakupan_ucapan"), b.get("AUTO-kartu_sumber")), ("PASS",) * 4)
    skema = json.load(open(os.path.join(HERE, "..", "templates", "brief.schema.json"), encoding="utf-8"))["properties"]
    expect("P0 baru | daftar auto brief_audit = enum skema", sorted(brief_audit.AUTO_IDS), sorted(skema["manual_items"]["items"]["properties"]["auto"]["enum"]))
    # --- unit: format ASR, pola alasan, hook terucap di sub_voice_check
    J("wcpp.json", {"transcription": [{"offsets": {"from": 1000, "to": 1500}, "text": " halo"}, {"offsets": {"from": 2000, "to": 4000}, "text": " [Music]"}]})
    J("fw.json", {"segments": [{"start": 1, "end": 2, "text": "a b", "words": [{"word": "a", "start": 1, "end": 1.4}, {"word": "b", "start": 1.5, "end": 2}]}]})
    expect("P0 baru | asr_baca: whisper.cpp ([Music] dibuang) + faster-whisper/stable-ts", (qc_all.asr_baca(os.path.join(d, "wcpp.json"))[0], qc_all.asr_baca(os.path.join(d, "fw.json"))[0]), ([(1.0, 1.5)], [(1.0, 1.4), (1.5, 2.0)]))
    ragu = lambda t: bool(qc_all._ASR_RAGU.search(t))
    expect("P0 baru | alasan ASR ragu dikenali; alasan sah yang menyebut ASR tidak", ([ragu(t) for t in ("ASR tak sepakat", "lirik belum pasti", "whisper tiny dan base berbeda", "kata [T]")], [ragu(t) for t in ("instrumental, kedua ASR kosong", "aksi jelas tanpa dialog", "hold reaksi")]), ([True] * 4, [False] * 3))
    J("svc.json", {"cards": [hook(spoken=True, text="KALIMAT INI TIDAK PERNAH DIUCAPKAN", lines=None), sub(2, 0, 2, "halo semua orang")]}); open(os.path.join(d, "naskah.txt"), "w").write("halo semua orang")
    svc = lambda: subprocess.run([sys.executable, _jalur.S("sub_voice_check.py"), "--cards", "svc.json", "--script", "naskah.txt"], capture_output=True, text=True, cwd=d).returncode
    a = svc(); J("svc.json", {"cards": [hook(), sub(2, 0, 2, "halo semua orang")]})
    expect("P0 baru | sub_voice_check: hook spoken:true palsu FAIL; hook spoken:false dilewati", (a, svc()), (1, 0))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--lama", help="folder skrip versi lama (qc_all.py, brief_audit.py, render.py)"); a = ap.parse_args(); res, lewat = [], []
    def expect(name, got, want): res.append(got == want); print(("OK    " if got == want else "SALAH ") + f"{name}: hasil={got}" + ("" if got == want else f" diharapkan={want}"))
    def skip(name, why): lewat.append(name); print(f"LEWAT {name}: {why}")
    with tempfile.TemporaryDirectory(prefix="qc_p0_") as w: run(w, expect, skip, a.lama)
    print(f"\n{sum(res)}/{len(res)} sesuai" + (f" · LEWAT: {lewat}" if lewat else "")); sys.exit(0 if res and all(res) else 1)

if __name__ == "__main__": main()
