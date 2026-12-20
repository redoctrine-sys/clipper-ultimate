#!/usr/bin/env python3
"""test_k9.py v0.9.0 — uji K9 (naskah_to_clipper.py, k9_tools.py, render pan/still_fast). Data sintetis; tanpa berkas besar.
Mandiri:  python3 -I test_k9.py [--render]      Dipanggil juga dari selftest.py (`run(w, expect, render)`).
Uji NEGATIF dulu terbukti gagal sebelum perbaikan dipasang (prinsip 7 SKILL.md): tiap FAIL ledger/coverage punya kasus cacat yang HARUS tetap FAIL.
Uji ini membuktikan KODE bekerja; tidak membuktikan K9 layak produksi (itu butuh produksi nyata + G-HUMAN — K9 §12)."""
import copy, hashlib, json, os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import naskah_to_clipper as n2c
import k9_tools as k9
import qc_all
FIX = os.path.join(HERE, "..", "templates", "naskah-contoh-k9.md")

def sh(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode: raise RuntimeError("gagal: " + " ".join(map(str, cmd))[:200] + "\n" + p.stderr[-600:])
    return p

def sine(path, dur, hz=220):
    sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=f={hz}:d={dur:.3f}:r=24000", "-c:a", "pcm_s16le", path])

def good_ledger():
    sha = lambda x: hashlib.sha256(x.encode()).hexdigest()
    return {"aset": [
        {"id": "A1", "jenis": "still", "sumber_kelas": "publik_arsip", "sumber_url": "https://commons.wikimedia.org/wiki/File:Contoh.jpg", "halaman_lisensi_url": "https://commons.wikimedia.org/wiki/File:Contoh.jpg",
         "lisensi": "CC-BY-4.0", "tanggal_baca_lisensi": "2026-12-01", "atribusi_teks": "Foto: Contoh Pembuat, CC BY 4.0, via Wikimedia Commons", "berkas": "a1.jpg", "sha256": sha("a1"), "ai_generated": False},
        {"id": "A2", "jenis": "still", "sumber_kelas": "stock_gratis", "sumber_url": "https://www.pexels.com/photo/contoh-1/", "halaman_lisensi_url": "https://www.pexels.com/license/",
         "lisensi": "Pexels", "tanggal_baca_lisensi": "2026-12-01", "berkas": "a2.jpg", "sha256": sha("a2"), "ai_generated": False},
        {"id": "A3", "jenis": "still", "sumber_kelas": "ai", "lisensi": "AI-GENERATED", "berkas": "a3.png", "sha256": sha("a3"), "ai_generated": True,
         "ai": {"tool": "alat-gambar-ai-contoh", "tanggal": "2026-12-01", "realistis": False, "menggambarkan": "fiksi_atau_abstrak"}},
        {"id": "A4", "jenis": "still", "sumber_kelas": "buatan_sendiri", "lisensi": "buatan-sendiri", "berkas": "a4.png", "sha256": sha("a4"), "ai_generated": False},
    ]}

def run(w, expect, render=False):
    d = os.path.join(w, "k9"); os.makedirs(d, exist_ok=True)
    md = open(FIX, encoding="utf-8").read()
    # ---------------- naskah_to_clipper
    r = n2c.convert(md, None, gap=0.35, lead=0.5)
    rep, plan, sc, idx = r["konversi_laporan.json"], r["shot_plan.json"], r["script_cards.json"], r["naskah_index.json"]
    lines = r["naskah.txt"].rstrip("\n").split("\n")
    expect("K9 konversi: 7 ID -> 7 unit suara (format v2.1: tanpa [HENING] di teks; jeda sebagai tag)", (rep["n_id"], rep["n_unit_suara"]), (7, 7))
    expect("K9 konversi: naskah.txt = satu baris per unit, tanpa penanda [..] / (jeda)", len(lines) == 7 and not any("[" in x or "jeda" in x.lower() for x in lines), True)
    expect("K9 konversi: baris dialog D01 tanpa tanda kutip pembungkus", lines[4], "Naik sekarang, atau kapal itu tamat.")
    expect("K9 konversi: urutan unit + jeda S01 = 1,0 dtk dari tag jeda= di Catatan sutradara", ([u["unit"] for u in idx], idx[0]["jeda_sesudah_dtk"]), (["S01", "S02", "S03", "S04", "D01", "S05", "S06"], 1.0))
    g = sc["groups"]
    expect("K9 script_cards: offset berikut = offset + durasi + jeda + gap", abs(g[1]["offset"] - (g[0]["offset"] + 4.7 + 1.0 + 0.35)) < 1e-6, True)
    expect("K9 script_cards: semua grup timing=prop + audio vo/<unit>.wav + _estimasi", all(x["timing"] == "prop" and x["audio"] == f"vo/{x['_unit']}.wav" and x.get("_estimasi") for x in g), True)
    expect("K9 shot_plan: 3 chapter dengan judul dari peta beat", [c["judul"] for c in plan["chapters"]], ["Lampu yang padam", "Penjaga", "Fajar"])
    s02 = next(i for i in plan["ids"] if i["id"] == "S02")["shots"]
    expect("K9 shot_plan: fallback 'bila tidak' menempel pada shot (bukan shot baru)", len(s02) >= 1 and "diagram skematik" in s02[0].get("fallback", ""), True)
    s01 = next(i for i in plan["ids"] if i["id"] == "S01")["shots"]
    expect("K9 shot_plan: 'zoom pelan' = catatan gerak, bukan shot baru; jenis ai_image", (s01[0]["jenis"], s01[0].get("gerak_catatan")), ("ai_image", ["zoom pelan"]))
    expect("K9 shot_plan: shot menutup seluruh timeline tanpa celah", abs(plan["ids"][-1]["shots"][-1]["mulai_s"] + plan["ids"][-1]["shots"][-1]["durasi_s"] - plan["durasi_estimasi_s"]) < 0.01, True)
    s05 = next(i for i in plan["ids"] if i["id"] == "S05")["shots"]
    expect("K9 shot_plan: ID panjang (>8 dtk) dengan 1 niat visual -> >=2 shot + peringatan 'tambahkan visual'", len(s05) >= 2 and any("S05" in x and "tambahkan visual" in x for x in rep["peringatan"]), True)
    expect("K9 konversi: status TERKUNCI terbaca", rep["status_terkunci"], True)
    # ---- templat contoh harus lolos lint script-forge (naskah_cek.py) bila alatnya tersedia
    _nc = None
    for _cand in (os.environ.get("NASKAH_CEK"),
                  os.path.join(HERE, "..", "..", "..", "..", "custom-skills", "script-forge", "scripts", "naskah_cek.py"),
                  os.path.expanduser("~/workspace/custom-skills/script-forge/scripts/naskah_cek.py"),
                  os.path.join(HERE, "..", "..", "..", "..", "custom-skills", "pembentuk-naskah", "scripts", "naskah_cek.py"),
                  os.path.expanduser("~/workspace/custom-skills/pembentuk-naskah/scripts/naskah_cek.py")):
        if _cand and os.path.exists(_cand):
            _nc = _cand; break
    if _nc:
        _p = subprocess.run([sys.executable, "-I", _nc, "lint", FIX, "--bahasa", "id"], capture_output=True, text=True)
        _m = re.search(r"# temuan: (\d+)", _p.stdout)
        expect("K9 templat: lint naskah_cek.py pada templat contoh = 0 temuan (sintaks tag v2.1)", _m.group(1) if _m else _p.stdout[-80:], "0")
    else:
        expect("K9 templat: uji lint dilewati — naskah_cek.py (script-forge) tidak ditemukan", "SKIP", "SKIP")
    unl = md.replace("Status: TERKUNCI", "Status: BELUM terkunci").replace("Status akhir: TERKUNCI", "Status akhir: BELUM")
    try: n2c.convert(unl, None); got = "lolos"
    except n2c.NaskahError as e: got = "ditolak" if "BELUM TERKUNCI" in str(e) else str(e)
    expect("K9 NEGATIF naskah BELUM terkunci ditolak (gerbang masuk)", got, "ditolak")
    expect("K9 naskah BELUM terkunci + --allow-unlocked lolos dengan peringatan", any("BELUM terkunci" in x for x in n2c.convert(unl, None, allow_unlocked=True)["konversi_laporan.json"]["peringatan"]), True)
    try: n2c.convert(md.replace("| S02 | 1 |", "| S01 | 1 |"), None); got = "lolos"
    except n2c.NaskahError as e: got = "ID ganda" if "ID ganda" in str(e) else str(e)
    expect("K9 NEGATIF ID ganda ditolak", got, "ID ganda")
    try: n2c.convert(md.replace("| F4 | 7 | 3,0 |", "| F4 | 7 | 3,0 | x |"), None); got = "lolos"
    except n2c.NaskahError as e: got = "kolom" if "kolom" in str(e) else str(e)
    expect("K9 NEGATIF baris dengan jumlah kolom salah ditolak", got, "kolom")
    r2 = n2c.convert(md.replace("Penjaga menaiki seratus", "Penjaga menaiki sembilan puluh", 1), None)
    expect("K9 naskah bersih beda dari tabel -> peringatan (tabel kanon)", any("TIDAK sama" in x for x in r2["konversi_laporan.json"]["peringatan"]), True)
    # integrasi: CLI + VO sintetis terukur + pause_anchor + SRT + QC kartu
    out1 = os.path.join(d, "conv1"); vo = os.path.join(d, "vo"); os.makedirs(vo, exist_ok=True)
    p = subprocess.run([sys.executable, os.path.join(HERE, "naskah_to_clipper.py"), FIX, "--out", out1], capture_output=True, text=True)
    expect("K9 CLI naskah_to_clipper: rc 0, menulis 5 berkas", (p.returncode, sorted(os.listdir(out1))), (0, ["konversi_laporan.json", "naskah.txt", "naskah_index.json", "script_cards.json", "shot_plan.json"]))
    for u, dur in zip(r["naskah_index.json"], [4.7, 7.3, 2.6, 1.8, 3.0, 14.0, 4.7]): sine(os.path.join(vo, u["unit"] + ".wav"), dur)
    out2 = os.path.join(d, "conv2")
    p = subprocess.run([sys.executable, os.path.join(HERE, "naskah_to_clipper.py"), FIX, "--out", out2, "--vo-dir", vo], capture_output=True, text=True)
    pl2 = json.load(open(os.path.join(out2, "shot_plan.json"))); sc2 = json.load(open(os.path.join(out2, "script_cards.json")))
    expect("K9 --vo-dir: durasi TERUKUR dari wav (bukan estimasi)", (p.returncode, pl2["durasi_terukur"], any(x.get("_estimasi") for x in sc2["groups"])), (0, True, False))
    # TTS dapat diatur (tts_batch.py): TTS palsu = skrip Python yang menulis sinus sepanjang 0,4 dtk/kata (tanpa Helio, tanpa jaringan)
    fake = os.path.join(d, "fake_tts.py")
    open(fake, "w", encoding="utf-8").write("import sys, re, subprocess\na = sys.argv[1:]\nout = a[a.index('--out') + 1]\n"
        "txt = sys.stdin.read() if '--stdin' in a else open(a[a.index('--text-file') + 1], encoding='utf-8').read()\n"
        "n = len(re.findall(r'\\w+', txt))\nsubprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'lavfi', '-i', f'sine=f=200:d={n * 0.4:.2f}:r=24000', '-c:a', 'pcm_s16le', out], check=True)\n")
    tdir = os.path.join(d, "tts"); idxf = os.path.join(out1, "naskah_index.json")
    base = [sys.executable, os.path.join(HERE, "tts_batch.py"), "--index", idxf, "--out-dir", tdir, "--lang", "en"]
    p = subprocess.run(base + ["--tts-cmd-json", json.dumps([sys.executable, fake, "--out", "{out}", "--text-file", "{text_file}"])], capture_output=True, text=True)
    vu = json.load(open(os.path.join(tdir, "vo_ukur.json"))) if p.returncode == 0 else {}
    expect("K9 tts_batch --tts-cmd-json: 7 wav + vo_ukur.json (pace 2,5 kata/dtk dari fake 0,4 dtk/kata; < 20 unit = belum cukup kalibrasi)", (p.returncode, len([f for f in os.listdir(tdir) if f.endswith(".wav")]), vu.get("pace_kata_per_dtk"), vu.get("cukup_untuk_kalibrasi")), (0, 7, 2.5, False))
    env = dict(os.environ, CLIPPER_TTS_CMD_JSON=json.dumps([sys.executable, fake, "--out", "{out}", "--stdin"]))
    p = subprocess.run(base + ["--stdin", "--only", "S01,S02"], capture_output=True, text=True, env=env)
    expect("K9 tts_batch env CLIPPER_TTS_CMD_JSON + teks lewat stdin + --only", (p.returncode, "env CLIPPER_TTS_CMD_JSON" in p.stdout, len(json.load(open(os.path.join(tdir, "vo_ukur.json")))["unit"])), (0, True, 2))
    pj_tts = os.path.join(d, "pj_tts.json"); json.dump({"vo": {"tts_cmd": [sys.executable, fake, "--out", "{out}", "--text-file", "{text_file}"], "lang": "id"}}, open(pj_tts, "w"))
    env2 = {k: v for k, v in os.environ.items() if not k.startswith("CLIPPER_TTS")}
    p = subprocess.run(base + ["--project", pj_tts, "--only", "S01"], capture_output=True, text=True, env=env2)
    expect("K9 tts_batch project.json vo.tts_cmd dipakai (Helio hanya default terakhir)", (p.returncode, "project.json vo.tts_cmd" in p.stdout), (0, True))
    _h = n2c  # noqa
    import tts_batch as tb
    _old = tb.HELIO[0]; tb.HELIO[0] = os.path.join(d, "tidak-ada-tts")
    try:
        _a = type("A", (), {"tts_cmd": None, "tts_cmd_json": None, "stdin": False})()
        _env_bak = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith("CLIPPER_TTS")}
        got = tb.resolve_cmd(_a, None)[0]
    finally:
        tb.HELIO[0] = _old; os.environ.update(_env_bak)
    expect("K9 NEGATIF tts_batch: tanpa perintah & tanpa Helio -> None (berhenti jelas, tidak menebak)", got, None)
    p = subprocess.run(base + ["--tts-cmd-json", json.dumps([sys.executable, "-c", "import sys; sys.exit(3)"]), "--only", "S01"], capture_output=True, text=True)
    expect("K9 NEGATIF tts_batch: TTS gagal (rc 3) -> berhenti dengan pesan, rc != 0", (p.returncode != 0, "TTS gagal pada S01" in (p.stderr + p.stdout)), (True, True))
    cards = os.path.join(out2, "cards.json")
    p = subprocess.run([sys.executable, os.path.join(HERE, "pause_anchor.py"), "--script", os.path.join(out2, "script_cards.json"), "--out", cards], capture_output=True, text=True, cwd=d)
    expect("K9 script_cards.json diterima pause_anchor.py --script (rc 0)", p.returncode, 0)
    cj = json.load(open(cards)); cl = cj["cards"] if isinstance(cj, dict) else cj
    total = pl2["durasi_estimasi_s"]
    expect("K9 kartu hasil pause_anchor: 2-7 kata, urut, dalam durasi, lolos kartu_lint", (all(2 <= len(c["text"].split()) <= 7 for c in cl), cl[-1]["end"] <= total + 0.05, qc_all.check_cards(cl, [], total + 0.1)["status"]), (True, True, "PASS"))
    srt = k9.make_srt(cl); vtt = k9.make_srt(cl, vtt=True)
    expect("K9 SRT: nomor 1.., jam 'HH:MM:SS,mmm --> ...' dan baris maks 42 karakter", srt.startswith("1\n00:00:00,5") and " --> " in srt and all(len(x) <= 42 for x in srt.splitlines() if x and "-->" not in x and not x.isdigit()), True)
    expect("K9 VTT: header WEBVTT + titik desimal", vtt.startswith("WEBVTT\n\n00:00:00.5") or vtt.startswith("WEBVTT\n\n00:00:00."), True)
    txt, probs = k9.make_chapters(pl2)
    expect("K9 chapter: mulai 0:00, 3 bab", txt.splitlines()[0] == "0:00 Lampu yang padam" and len(txt.splitlines()) == 3, True)
    expect("K9 chapter: bab < 10 dtk atau < 3 bab ditandai masalah", bool(k9.make_chapters({"chapters": [{"bab": "1", "judul": "a", "mulai_s": 0, "akhir_s": 5}], "durasi_terukur": True})[1]), True)
    expect("K9 chapter: durasi estimasi -> peringatan 'hitung ulang dari video final'", any("ESTIMASI" in x for x in k9.make_chapters(plan)[1]), True)
    expect("K9 fmt chapter >1 jam memakai H:MM:SS", (k9.fmt_chap(65), k9.fmt_chap(3725)), ("1:05", "1:02:05"))
    # ---------------- ledger
    L = good_ledger(); res, summ = k9.check_ledger(L)
    expect("K9 ledger baik: lisensi/atribusi/sha PASS, tanpa pengungkapan AI (A3 non-realistis)", ({x["id"]: x["status"] for x in res}, summ["perlu_pengungkapan_ai"]), ({"lisensi_sumber_atribusi_sha": "PASS", "pengungkapan_ai_youtube": "PASS"}, False))
    expect("K9 ledger: atribusi CC-BY terekspor", summ["atribusi"], ["Foto: Contoh Pembuat, CC BY 4.0, via Wikimedia Commons"])
    def bad(mut, want_sub, name):
        l = copy.deepcopy(good_ledger()); mut(l); rs, _ = k9.check_ledger(l)
        x = next(i for i in rs if i["id"] == "lisensi_sumber_atribusi_sha")
        expect(f"K9 NEGATIF ledger: {name}", (x["status"], want_sub in x["detail"]), ("FAIL", True))
    bad(lambda l: l["aset"][1].update(sumber_url="https://www.youtube.com/watch?v=abc"), "DILARANG", "klip YouTube kreator lain")
    bad(lambda l: l["aset"][1].update(sumber_url="https://m.tiktok.com/@x/video/1"), "DILARANG", "subdomain TikTok")
    bad(lambda l: l["aset"][1].update(lisensi="CC-BY-NC-4.0"), "DITOLAK", "lisensi NC")
    bad(lambda l: l["aset"][1].update(lisensi="CC BY-ND 4.0"), "DITOLAK", "lisensi ND")
    bad(lambda l: l["aset"][1].update(lisensi="Fair use"), "DITOLAK", "'fair use'")
    bad(lambda l: l["aset"][1].update(lisensi="Lisensi-Rahasia"), "daftar putih", "lisensi tak dikenal")
    bad(lambda l: l["aset"][0].update(atribusi_teks=""), "butuh atribusi_teks", "CC-BY tanpa atribusi")
    bad(lambda l: l["aset"][0].update(sha256="xyz"), "sha256 tidak sah", "sha256 rusak")
    bad(lambda l: l["aset"][0].pop("halaman_lisensi_url"), "halaman_lisensi_url", "tanpa bukti halaman lisensi")
    bad(lambda l: l["aset"][2]["ai"].update(realistis=None), "ai.realistis", "AI tanpa keputusan realistis")
    bad(lambda l: l["aset"][2].update(ai_generated=False), "kelas ai", "kelas ai tapi bendera ai_generated salah")
    bad(lambda l: l["aset"][3].update(sumber_kelas="film_tv"), "tidak sah", "kelas sumber film/TV")
    l = good_ledger(); l["aset"][2]["ai"].update(realistis=True, menggambarkan="peristiwa_nyata"); rs, sm = k9.check_ledger(l)
    expect("K9 NEGATIF AI realistis tanpa label_layar = FAIL", next(i for i in rs if i["id"] == "lisensi_sumber_atribusi_sha")["status"], "FAIL")
    l["aset"][2]["ai"]["label_layar"] = "REKONSTRUKSI AI"; rs, sm = k9.check_ledger(l)
    expect("K9 AI realistis + label -> pengungkapan YouTube MANUAL (wajib set 'altered or synthetic')", (next(i for i in rs if i["id"] == "lisensi_sumber_atribusi_sha")["status"], next(i for i in rs if i["id"] == "pengungkapan_ai_youtube")["status"], sm["perlu_pengungkapan_ai"]), ("PASS", "MANUAL", True))
    # sha vs berkas
    root = os.path.join(d, "aset"); os.makedirs(root, exist_ok=True)
    open(os.path.join(root, "a1.jpg"), "wb").write(b"isi-a1"); l = good_ledger(); l["aset"][0]["sha256"] = hashlib.sha256(b"isi-a1").hexdigest()
    rs, _ = k9.check_ledger(l, root); st = next(i for i in rs if i["id"] == "lisensi_sumber_atribusi_sha")
    expect("K9 ledger: sha256 cocok dengan berkas -> tidak FAIL (berkas lain hilang = WARN)", st["status"], "WARN")
    l["aset"][0]["sha256"] = hashlib.sha256(b"lain").hexdigest(); rs, _ = k9.check_ledger(l, root)
    expect("K9 NEGATIF sha256 tidak cocok dengan berkas = FAIL", next(i for i in rs if i["id"] == "lisensi_sumber_atribusi_sha")["status"], "FAIL")
    rs, _ = k9.check_ledger(good_ledger(), None, good_ledger())
    expect("K9 variasi antar-video: aset sama 100% dengan video sebelumnya = WARN", next(i for i in rs if i["id"] == "variasi_antar_video")["status"], "WARN")
    # ---------------- coverage
    cv = {x["id"]: x["status"] for x in k9.check_coverage(plan, None, "skeleton")}
    expect("K9 coverage tahap skeleton: shot belum berisi aset/narasi_menambah = WARN (bukan FAIL)", (cv["shot_punya_aset"], cv["narasi_menambah_info"]), ("WARN", "WARN"))
    cv = {x["id"]: x["status"] for x in k9.check_coverage(plan, None, "final")}
    expect("K9 NEGATIF coverage tahap final: shot tanpa aset/narasi_menambah = FAIL", (cv["shot_punya_aset"], cv["narasi_menambah_info"]), ("FAIL", "FAIL"))
    full = copy.deepcopy(plan2 := pl2); full["hook_akhir_id"] = "S01"; full["premis_akhir_id"] = "S02"
    for it in full["ids"]:
        for k, shot in enumerate(it["shots"]): shot["aset"] = "A1"; shot["narasi_menambah"] = "angka dan sebab yang tidak terlihat di layar"
    for k, shot in enumerate([s for it in full["ids"] for s in it["shots"]]): shot["jenis"] = ["arsip", "grafis", "ai_image", "kartu_teks"][k % 4]
    led12 = {"aset": [dict(good_ledger()["aset"][0], id=f"A{i + 1}") for i in range(12)]}
    for k, shot in enumerate([s for it in full["ids"] for s in it["shots"]]): shot["aset"] = f"A{k + 1}"
    cv = {x["id"]: x["status"] for x in k9.check_coverage(full, led12, "final")}
    expect("K9 coverage lengkap: aset di ledger, narasi menambah info, narasi tak putus > 8 dtk -> semua PASS", cv, {"shot_punya_aset": "PASS", "narasi_menambah_info": "PASS", "hook_premis_waktu": "PASS", "tanpa_narasi_beruntun": "PASS", "variasi_dalam_video": "PASS", "aset_dipakai_ulang": "PASS"})
    late = copy.deepcopy(full); late["hook_akhir_id"] = "S05"; late["premis_akhir_id"] = "S05"
    expect("K9 NEGATIF hook selesai setelah 15 dtk / premis setelah 30 dtk = FAIL (hanya WAKTU; isi hook milik script-forge)", {x["id"]: x["status"] for x in k9.check_coverage(late, led12, "final")}["hook_premis_waktu"], "FAIL")
    nohp = copy.deepcopy(full); nohp["hook_akhir_id"] = None
    expect("K9 hook belum ditetapkan: skeleton = WARN, final = FAIL", ({x["id"]: x["status"] for x in k9.check_coverage(nohp, led12, "skeleton")}["hook_premis_waktu"], {x["id"]: x["status"] for x in k9.check_coverage(nohp, led12, "final")}["hook_premis_waktu"]), ("WARN", "FAIL"))
    dsc = copy.deepcopy(full); sh0 = dsc["ids"][0]["shots"][0]; sh0["narasi_menambah"] = sh0["niat_visual"]
    expect("K9 NEGATIF 'narasi_menambah' hanya mengulang niat visual (narasi mendeskripsikan gambar) = FAIL", {x["id"]: x["status"] for x in k9.check_coverage(dsc, led12, "final")}["narasi_menambah_info"], "FAIL")
    sil = copy.deepcopy(full)
    for it in sil["ids"]: it["vo"] = [v for v in it["vo"] if it["id"] != "S05"]      # buang narasi S05 (14 dtk) -> 14 dtk tanpa narasi
    expect("K9 NEGATIF visual tanpa narasi beruntun > 8 dtk = FAIL", {x["id"]: x["status"] for x in k9.check_coverage(sil, led12, "final")}["tanpa_narasi_beruntun"], "FAIL")
    mono = copy.deepcopy(full)
    for shot in [s for it in mono["ids"] for s in it["shots"]]: shot["jenis"] = "arsip"
    expect("K9 variasi dalam video: >5 shot berjenis sama beruntun = WARN", {x["id"]: x["status"] for x in k9.check_coverage(mono, led12, "final")}["variasi_dalam_video"], "WARN")
    bref = copy.deepcopy(full); bref["ids"][0]["shots"][0]["aset"] = "ZZZ"
    expect("K9 NEGATIF shot merujuk aset yang tidak ada di ledger = FAIL", {x["id"]: x["status"] for x in k9.check_coverage(bref, led12, "final")}["shot_punya_aset"], "FAIL")
    # ---------------- project builder
    prj, probs = k9.build_project(full, led12, "aset", sc2)
    expect("K9 build_project: 1920x1080/30fps/still_fast, segmen = shot, xfade kecuali segmen pertama, tanpa kartu burned-in", (prj["size"], prj["fps"], prj["still_fast"], len(prj["segments"]) == sum(len(i["shots"]) for i in full["ids"]), "transition_in" in prj["segments"][0], "transition_in" in prj["segments"][1], "cards" in prj, probs), ([1920, 1080], 30, True, True, False, True, False, []))
    expect("K9 build_project: loudness per-proyek = -16 LUFS / TP -1.5 (BUKAN lock #3), VO per unit di offset", (prj["loudness"]["I"], prj["loudness"]["TP"], len([i for i in prj["audio"]["items"] if i["role"] == "vo"])), (-16.0, -1.5, 7))
    import render as _rd
    tl_ = _rd.timeline(_rd.normalize(copy.deepcopy(prj)))
    expect("K9 build_project: total frame timeline = durasi plan x30 (±1) dan shot pertama mulai 0 (lead VO tidak menggeser gambar)", (abs(tl_[-1]["E"] - round(full["durasi_estimasi_s"] * 30)) <= 1, full["ids"][0]["shots"][0]["mulai_s"]), (True, 0.0))
    ch_ = _rd.chunk_cfgs(_rd.normalize(copy.deepcopy(prj)), 3); n_fr = sum(_rd.timeline(c_)[-1]["E"] for c_ in ch_)
    expect("K9 chunk_cfgs: jumlah frame semua kelompok = frame timeline global (potong keras tidak menggeser VO)", (len(ch_) > 1, n_fr), (True, tl_[-1]["E"]))
    bro = copy.deepcopy(full); bro["ids"][0]["shots"][0]["aset"] = "ZZZ"
    expect("K9 NEGATIF build_project: aset tak ada di ledger -> masalah dilaporkan", len(k9.build_project(bro, led12, "aset", sc2)[1]), 1)
    # ---------------- B1/B3 (perbaikan tahap 3 Sonnet, 2026-12-03): kontrak shots[] + gerak + hening
    sas = {"shots": [
        {"id": "SH01", "durasi": 4.0, "aset": "A1", "gerak": "kamera", "kelas": "ARSIP-STILL", "klaim_narasi": "klaim satu dua tiga"},
        {"id": "SH02", "durasi": 3.0, "aset": "A2", "gerak": "bangun", "kelas": "SKEMA", "klaim_narasi": "klaim empat lima enam"},
        {"id": "SH03", "durasi": 3.0, "aset": "A3", "gerak": "diam", "kelas": "PETA", "klaim_narasi": "klaim tujuh delapan sembilan"}],
        "target_durasi": 10.0}
    pj2, pb2 = k9.build_project(sas, led12, "aset", {"groups": []})
    expect("K9 B1 project membaca kontrak shots[] story-and-shots: 3 segmen (bukan 'OK 0 segmen')", (len(pj2["segments"]), pb2), (3, []))
    expect("K9 B1 gerak diteruskan ke segmen: kamera -> zoom Ken Burns; bangun -> reveal; diam -> still polos",
           ("zoom" in pj2["segments"][0], pj2["segments"][1].get("reveal"), ("zoom" in pj2["segments"][2] or "reveal" in pj2["segments"][2])), (True, True, False))
    expect("K9 B1 NEGATIF rencana kosong (shots: []): masalah keras, bukan sukses senyap",
           len(k9.build_project({"shots": []}, led12, "aset", {"groups": []})[1]) >= 1, True)
    expect("K9 B1 NEGATIF gerak tak dikenal ditolak (bukan dirender diam senyap)",
           len(k9.build_project({"shots": [dict(sas["shots"][0], gerak="terbang")]}, led12, "aset", {"groups": []})[1]), 1)
    expect("K9 B1 NEGATIF gerak kosong pada kontrak shots[] = masalah (kolom gerak wajib)",
           len(k9.build_project({"shots": [{kk: vv for kk, vv in sas["shots"][0].items() if kk != "gerak"}]}, led12, "aset", {"groups": []})[1]), 1)
    expect("K9 B1 NEGATIF gerak=isi pada aset still = masalah (isi bergerak butuh klip)",
           len(k9.build_project({"shots": [dict(sas["shots"][0], gerak="isi")]}, led12, "aset", {"groups": []})[1]), 1)
    _par = k9.build_project({"shots": [dict(sas["shots"][0], gerak="parallax", lapis=["A1", "A2"])]}, led12, "aset", {"groups": []})
    expect("K9 B1 parallax: tanpa lapis = masalah; dengan lapis -> segmen type parallax 2 lapis",
           (len(k9.build_project({"shots": [dict(sas["shots"][0], gerak="parallax")]}, led12, "aset", {"groups": []})[1]), _par[0]["segments"][0]["type"], len(_par[0]["segments"][0]["layers"]), _par[1]), (1, "parallax", 2, []))
    expect("K9 B1 coverage membaca kontrak shots[] (shot nyata, bukan PASS hampa); rencana kosong = FAIL rencana_kosong",
           ({x["id"]: x["status"] for x in k9.check_coverage(sas, led12, "skeleton")}["shot_punya_aset"],
            [(x["id"], x["status"]) for x in k9.check_coverage({"shots": []}, led12, "final")]), ("PASS", [("rencana_kosong", "FAIL")]))
    pj3, _ = k9.build_project(sas, led12, "aset", {"groups": []}, hening=[{"at": 2.0, "dur": 1.5}])
    expect("K9 B3 hening diteruskan build_project -> project.json (render.py menurunkannya pada master sesudah loudnorm)", pj3.get("hening"), [{"at": 2.0, "dur": 1.5}])
    _sas999 = json.loads(json.dumps(sas)); _sas999["target_durasi"] = 999.0
    pj4, _ = k9.build_project(_sas999, led12, "aset", {"groups": []}, music="m.wav")
    _mus4 = [i for i in pj4["audio"]["items"] if i["role"] == "music"][0]; _fo4 = pj4["audio"]["master"]["fade_out"]
    expect("K9 B1 total linimasa = jumlah durasi shot (target_durasi basi tidak dipakai; selisih dicatat; fade berakhir di ujung linimasa)",
           (abs(_mus4["dur"] - 10.0) < 1e-9, "_peringatan_total" in pj4, abs(_fo4["start"] + _fo4["dur"] - 10.0) < 1e-9), (True, True, True))
    # ---------------- qc_all --target-lufs / --duration-range (v0.9.0)
    wav = os.path.join(d, "t.wav"); sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "sine=f=440:r=48000:d=6", "-af", "volume=-3dB", "-c:a", "pcm_s16le", wav])
    vid = os.path.join(d, "t.mp4")
    sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=6", "-i", wav, "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", vid])
    got = lambda tgt: qc_all.check_loudness(vid, type("A", (), {"tol_lufs": 1.0, "tp_max": 0.0, "target_lufs": tgt})())
    I = got(-18)["bukti"]["I"]
    expect("K9 qc_all --target-lufs: sinyal terukur lolos pada target-nya sendiri, gagal pada target -18 (default tetap -18)", (got(round(I)).get("status") if abs(I - round(I)) <= 1 else "PASS", got(-18 if abs(I + 18) > 1 else -30)["status"]), ("PASS", "FAIL"))
    pj_ = os.path.join(d, "pj.json"); json.dump({"size": [1920, 1080]}, open(pj_, "w"))
    pr = subprocess.run([sys.executable, os.path.join(HERE, "qc_all.py"), "--video", vid, "--project", pj_, "--duration-range", "1,10", "--out", os.path.join(d, "q.json"), "--target-lufs", str(round(I)), "--tp-max", "0"], capture_output=True, text=True)
    cq = {c["id"]: c["status"] for c in json.load(open(os.path.join(d, "q.json")))["cek"]}
    expect("K9 qc_all tanpa brief: --duration-range -> durasi PASS; format 1920x1080 PASS", (cq["durasi"], cq["format"]), ("PASS", "PASS"))
    if render: run_render(d, expect)

def _px(path, n, x, y):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"select=eq(n\\,{n}),crop=2:2:{x}:{y}", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True)
    return tuple(p.stdout[:3]) if len(p.stdout) >= 3 else None

def run_render(d, expect):
    """Uji render: Ken Burns pan + still_fast identik dengan jalur lama. Kecil (640x360)."""
    cwd = os.getcwd(); rd = os.path.join(d, "render"); os.makedirs(rd, exist_ok=True); os.chdir(rd)
    try:
        sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=red:s=640x720:r=1:d=1", "-f", "lavfi", "-i", "color=c=blue:s=640x720:r=1:d=1", "-filter_complex", "[0][1]hstack", "-frames:v", "1", "split.png"])
        sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc2=s=1600x1000:r=1:d=1", "-frames:v", "1", "t.png"])
        def cfg(name, segs, fast=False):
            c = {"schema": 2, "out": f"{name}.mp4", "work": f"w_{name}", "size": [640, 360], "fps": 30, "segments": segs, "audio": {"items": []}, "loudness": {"I": -16, "TP": -1.5, "LRA": 11}}
            if fast: c["still_fast"] = True
            json.dump(c, open(f"{name}.json", "w")); return f"{name}.json"
        R = lambda cj, *x: subprocess.run([sys.executable, os.path.join(HERE, "render.py"), "--config", cj, *x], capture_output=True, text=True)
        def video_only(name, segs, fast=False):
            cj = cfg(name, segs, fast); p = R(cj, "--stage", "video"); return p, os.path.join(f"w_{name}", "video.mp4")
        # pan: kiri (merah) -> kanan (biru); zoom 2 memberi ruang geser
        pan = [{"type": "still", "src": "split.png", "dur": 2.0, "zoom": [2.0, 2.0], "focus": {"from": [0.0, 0.5], "to": [1.0, 0.5]}}]
        p, v = video_only("pan", pan)
        first, last = (_px(v, 0, 100, 180), _px(v, 59, 540, 180)) if p.returncode == 0 else (None, None)
        expect("K9 render Ken Burns PAN: frame awal sisi kiri MERAH, frame akhir sisi kanan BIRU", (p.returncode, bool(first and first[0] > 180 and first[2] < 90), bool(last and last[2] > 180 and last[0] < 90)), (0, True, True))
        m1, m2 = (_px(v, 30, 160, 180), _px(v, 30, 480, 180)) if p.returncode == 0 else (None, None)
        expect("K9 render PAN linear: frame tengah (30) sudah di tengah — batas merah/biru di x≈320 (kiri merah, kanan biru)", (bool(m1 and m1[0] > 180 and m1[2] < 90), bool(m2 and m2[2] > 180 and m2[0] < 90)), (True, True))
        # still_fast identik dengan jalur lama (zoom + pan + xfade)
        segs = [{"type": "still", "src": "t.png", "dur": 2.0, "zoom": [1.0, 1.15], "focus": [0.3, 0.6]},
                {"type": "still", "src": "t.png", "dur": 2.5, "zoom": [1.15, 1.15], "focus": {"from": [0.1, 0.5], "to": [0.9, 0.5]}, "transition_in": {"type": "fade", "dur": 0.5}}]
        p1, v1 = video_only("slow", segs, False); p2, v2 = video_only("fast", segs, True)
        def nfr(v): return int(subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v", "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", v], capture_output=True, text=True).stdout.strip() or 0)
        def psnr(a_, b_):
            e = subprocess.run(["ffmpeg", "-hide_banner", "-i", a_, "-i", b_, "-lavfi", "psnr", "-f", "null", "-"], capture_output=True, text=True).stderr
            m = re.search(r"average:([\d.]+|inf).*?min:([\d.]+|inf)", e); return (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)
        ps = psnr(v1, v2) if p1.returncode == p2.returncode == 0 else (0, 0)
        expect("K9 render still_fast = jalur lama: jumlah frame sama (120; xfade) dan PSNR rata-rata >= 50 dB / min >= 45 dB (x264 tidak deterministik, jadi bukan md5)", (p1.returncode, p2.returncode, nfr(v1), nfr(v2), ps[0] >= 50 and ps[1] >= 45), (0, 0, 120, 120, True))
        pp = R(cfg("pr", segs, True), "--print").stdout; pl = R(cfg("pr2", segs, False), "--print").stdout
        expect("K9 --print: still_fast memakai trim+loop (skala sekali); jalur lama tanpa loop (default tidak berubah)", ("trim=end_frame=1,scale=" in pp and "loop=loop=" in pp, "loop=loop=" not in pl and "trim=end_frame=1,scale=" not in pl), (True, True))
        tri = [{"type": "still", "src": "t.png", "dur": 2.0, "zoom": [1.0, 1.1], "focus": [0.5, 0.5]}] + \
              [{"type": "still", "src": "t.png", "dur": 2.5, "zoom": [1.1, 1.0], "focus": [0.5, 0.5], "transition_in": {"type": "fade", "dur": 0.5}} for _ in range(3)]
        pa, va = video_only("ch0", tri, True); cc = json.load(open("ch0.json")); cc.update(out="ch1.mp4", work="w_ch1", chunk_segments=2); json.dump(cc, open("ch1.json", "w"))
        pc = R("ch1.json", "--stage", "video")
        expect("K9 render chunk_segments=2: jumlah frame sama dengan render satu graf (potong keras di batas kelompok, panjang tetap)", (pa.returncode, pc.returncode, nfr(va), nfr(os.path.join("w_ch1", "video.mp4"))), (0, 0, 240, 240))
        cc.update(cards=[{"id": 1, "start": 0, "end": 1, "text": "a b"}], out="ch2.mp4", work="w_ch2"); json.dump(cc, open("ch2.json", "w")); pk = R("ch2.json", "--stage", "video")
        expect("K9 NEGATIF chunk_segments + kartu burned-in ditolak jelas", (pk.returncode != 0, "chunk_segments tidak mendukung kartu" in pk.stderr), (True, True))
        fixed = R(cfg("fx", [{"type": "still", "src": "t.png", "dur": 2.0, "zoom": [1.0, 1.1], "focus": [0.5, 0.5]}], False), "--print").stdout
        expect("K9 --print: focus tetap menghasilkan x='(iw-iw/zoom)*0.5' persis seperti sebelum v0.9.0", "(iw-iw/zoom)*0.5" in fixed and "(ih-ih/zoom)*0.5" in fixed and ":d=1:" in fixed, True)
        pz = R(cfg("pz", [{"type": "still", "src": "t.png", "dur": 2.0, "zoom": [1, 1], "focus": {"from": [0, 0.5], "to": [1, 0.5]}}]))
        expect("K9 NEGATIF preflight: pan dengan zoom 1 ditolak (rc 2)", (pz.returncode, "zoom > 1" in pz.stderr), (2, True))
        pb = R(cfg("pb", [{"type": "still", "src": "t.png", "dur": 2.0, "zoom": [1.2, 1.2], "focus": {"from": [0, 0.5], "to": [1.5, 0.5]}}]))
        expect("K9 NEGATIF preflight: focus di luar 0..1 ditolak (rc 2)", pb.returncode, 2)
    finally:
        os.chdir(cwd)

def main():
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("--render", action="store_true"); a = ap.parse_args()
    res = []
    def expect(name, got, want):
        ok = got == want; res.append(ok); print(("OK    " if ok else "SALAH ") + f"{name}: hasil={got} diharapkan={want}")
    w = tempfile.mkdtemp(prefix="k9_test_")
    try: run(w, expect, a.render)
    finally:
        import shutil; shutil.rmtree(w, ignore_errors=True)
    bad = res.count(False); print(f"\n{len(res) - bad}/{len(res)} sesuai" + ("" if not bad else f" — {bad} TIDAK SESUAI")); sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
