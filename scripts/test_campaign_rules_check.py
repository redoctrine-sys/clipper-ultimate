#!/usr/bin/env python3
"""test_campaign_rules_check.py — uji campaign_rules_check.py (v0.12.2). Fixture sintetis; tanpa jaringan.
Cara pakai: python3 test_campaign_rules_check.py   (exit 1 bila ada FAIL)."""
import copy, datetime, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import campaign_rules_check as crc

FAILS = []
TODAY = datetime.date(2026, 12, 21)


def expect(nama, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" (dapat {got!r}, mau {want!r})"))
    if not ok:
        FAILS.append(nama)


def rules_ok():
    return {
        "campaign": {"butuh_aksi_user": [], "cpm_usd": 1.2, "deadline": "2027-01-31", "expected_usd_per_clip": 3.0,
                     "id": "c-001", "min_payout_usd": 1, "nama": "Contoh Fiktif", "platform": "content-rewards",
                     "sisa_budget_usd": 800, "status_terakhir_dicek": "aktif", "tanggal_cek": "2026-12-21",
                     "url": "https://example.invalid/c/c-001", "views_to_pay": 900},
        "channel_tujuan": "ch-uji", "dur_min_s": 30, "dur_max_s": 60, "hook_maks_persen": 20,
        "manual": [{"butir": "logo tampil", "cara_verifikasi": "lihat frame", "id": "logo_tampil"}],
        "max_per_day": 2, "must_spoken": ["nama produk"], "must_text": ["#iklan"], "penolakan": [],
        "platforms": ["youtube"], "rules_ack": {},
        "spec_must": {"end_card": None, "larangan_ai_voice": False, "logo": None, "watermark": None},
        "submit_deadline_jam_setelah_tayang": 24, "submit_mode": "tempel_url",
        "text_banned": ["gratis"], "text_must": ["#Promo", "@merek"], "text_must_case_sensitive": ["BRAND"],
    }


ACK = {"logo_tampil": {"diverifikasi": True, "bukti": "frame 12,4 dtk dilihat, logo tampil penuh"}}


def clip_ok():
    return {"durasi_s": 45.0, "platform": "youtube", "judul": "Cerita BRAND seru #iklan",
            "caption": "Lihat #promo bersama @merek", "ucapan": "Halo, ini Nama Produk! baru.", "hook_s": 5.0,
            "submit_hari_ini": 0, "ack": copy.deepcopy(ACK)}


def run(rules, clip=None, tahap="pra-upload", **kw):
    return crc.check_rules(rules, clip, TODAY, tahap, **kw)


def fails(res):
    return {n for s, n, _ in res if s == "FAIL"}


def main():
    # --- jalur positif ---
    expect("lolos penuh (positif)", (crc.verdict(run(rules_ok(), clip_ok())), fails(run(rules_ok(), clip_ok()))), ("LOLOS", set()))
    expect("tahap produksi hanya berkas: lolos + WARN tahap", (crc.verdict(run(rules_ok(), None, "produksi")), any(n == "tahap" for _, n, _ in run(rules_ok(), None, "produksi"))), ("LOLOS", True))

    # --- campaign tanpa berkas / rusak (fail-closed) ---
    expect("rules=None -> DITAHAN", (crc.verdict(run(None, clip_ok())), fails(run(None))), ("DITAHAN", {"berkas_aturan"}))
    expect("bukan campaign-rules -> DITAHAN", fails(run({"x": 1}, clip_ok())), {"berkas_aturan"})
    ex = json.load(open(os.path.join(HERE, "..", "templates", "campaign-rules.example.json"), encoding="utf-8"))
    r = run(ex, clip_ok())
    expect("templat contoh apa adanya -> DITAHAN karena belum diisi", ("templat_belum_diisi" in fails(r), crc.verdict(r)), (True, "DITAHAN"))

    # --- status/deadline/budget ---
    for nama, mut, kunci in [
        ("status jeda", lambda r: r["campaign"].update(status_terakhir_dicek="jeda"), "campaign.status"),
        ("status selesai", lambda r: r["campaign"].update(status_terakhir_dicek="selesai"), "campaign.status"),
        ("deadline lewat", lambda r: r["campaign"].update(deadline="2026-12-20"), "campaign.deadline"),
        ("deadline tak terbaca", lambda r: r["campaign"].update(deadline="besok"), "campaign.deadline"),
        ("budget 0", lambda r: r["campaign"].update(sisa_budget_usd=0), "campaign.sisa_budget_usd"),
        ("tanggal_cek basi", lambda r: r["campaign"].update(tanggal_cek="2026-12-18"), "campaign.tanggal_cek"),
        ("tanggal_cek di masa depan", lambda r: r["campaign"].update(tanggal_cek="2026-12-25"), "campaign.tanggal_cek"),
        ("platform campaign tak dikenal", lambda r: r["campaign"].update(platform="entah"), "campaign.platform"),
        ("id kosong", lambda r: r["campaign"].update(id=""), "campaign.id"),
        ("submit_mode salah", lambda r: r.update(submit_mode="auto_submit"), "aturan.submit_mode"),
        ("durasi tak sah (min>max)", lambda r: r.update(dur_min_s=90), "aturan.durasi"),
        ("platforms kosong", lambda r: r.update(platforms=[]), "aturan.platforms"),
        ("text_must bukan daftar", lambda r: r.update(text_must="#Promo"), "aturan.text_must"),
        ("butuh_aksi_user tanpa keputusan", lambda r: r["campaign"].update(butuh_aksi_user=["join Discord"]), "campaign.butuh_aksi_user"),
    ]:
        rr = rules_ok(); mut(rr)
        res = run(rr, clip_ok())
        expect("NEGATIF " + nama, (kunci in fails(res), crc.verdict(res)), (True, "DITAHAN"))
    rr = rules_ok(); rr["campaign"]["butuh_aksi_user"] = ["join Discord"]
    expect("butuh_aksi_user + --skipper-putuskan -> lolos dengan WARN", (crc.verdict(run(rr, clip_ok(), skipper_putuskan=True)), any(s == "WARN" and n == "campaign.butuh_aksi_user" for s, n, _ in run(rr, clip_ok(), skipper_putuskan=True))), ("LOLOS", True))
    rr = rules_ok(); rr["campaign"]["tanggal_cek"] = "2026-12-18"
    expect("tanggal_cek 3 hari lalu lolos bila --max-umur-cek-hari 3", crc.verdict(run(rr, clip_ok(), max_umur_cek_hari=3)), "LOLOS")

    # --- durasi klip ---
    for d, want in [(29.99, "DITAHAN"), (30.0, "LOLOS"), (60.0, "LOLOS"), (60.01, "DITAHAN"), (None, "DITAHAN")]:
        c = clip_ok(); c["durasi_s"] = d
        expect(f"durasi {d} -> {want}", crc.verdict(run(rules_ok(), c)), want)

    # --- teks wajib / terlarang ---
    cases = [
        ("teks_wajib hilang (@merek)", {"caption": "Lihat #promo"}, "teks_wajib"),
        ("#iklan wajib via must_text hilang", {"judul": "Cerita BRAND seru", "caption": "#promo @merek"}, "teks_wajib"),
        ("case-sensitive: 'brand' huruf kecil tidak cukup", {"judul": "Cerita brand #iklan"}, "teks_wajib"),
        ("token menempel tidak dihitung (#promos != #promo)", {"caption": "Lihat #promos bersama @merek"}, "teks_wajib"),
        ("teks terlarang (substring, tak peduli huruf besar)", {"caption": "Lihat #promo @merek GRATIS ongkir"}, "teks_terlarang"),
        ("tanpa judul dan caption", {"judul": None, "caption": None}, "klip.teks"),
    ]
    for nama, upd, kunci in cases:
        c = clip_ok(); c.update(upd)
        expect("NEGATIF " + nama, kunci in fails(run(rules_ok(), c)), True)
    c = clip_ok(); c.update(judul="Cerita BRAND #IKLAN", caption="#PROMO dari @MEREK")
    expect("teks wajib tak peduli huruf besar (kecuali yang case-sensitive)", fails(run(rules_ok(), c)), set())

    # --- ucapan wajib ---
    c = clip_ok(); c["ucapan"] = "ini ucapan lain"
    expect("NEGATIF must_spoken tidak terucap", "ucapan_wajib" in fails(run(rules_ok(), c)), True)
    c = clip_ok(); c["ucapan"] = None
    expect("NEGATIF must_spoken tanpa transkrip = ditahan (tidak diketahui)", "ucapan_wajib" in fails(run(rules_ok(), c)), True)
    c = clip_ok(); c["ucapan"] = "Nama,   produk — kami!"
    expect("must_spoken: tanda baca/spasi dinormalkan", "ucapan_wajib" in fails(run(rules_ok(), c)), False)

    # --- platform, hook, kuota ---
    c = clip_ok(); c["platform"] = "tiktok"
    expect("NEGATIF platform bukan tujuan", "klip.platform" in fails(run(rules_ok(), c)), True)
    c = clip_ok(); c["platform"] = None
    expect("NEGATIF platform tidak diberikan", "klip.platform" in fails(run(rules_ok(), c)), True)
    c = clip_ok(); c["hook_s"] = 9.5  # 21,1% dari 45
    expect("NEGATIF hook > 20%", "hook" in fails(run(rules_ok(), c)), True)
    c = clip_ok(); c["hook_s"] = None
    expect("NEGATIF hook tidak diketahui = ditahan", "hook" in fails(run(rules_ok(), c)), True)
    c = clip_ok(); c["submit_hari_ini"] = 2
    expect("NEGATIF kuota harian tercapai", "kuota_harian" in fails(run(rules_ok(), c)), True)
    c = clip_ok(); c["submit_hari_ini"] = None
    expect("NEGATIF kuota harian tidak diketahui = ditahan", "kuota_harian" in fails(run(rules_ok(), c)), True)
    rr = rules_ok(); rr["max_per_day"] = 0; c = clip_ok(); c["submit_hari_ini"] = None
    expect("max_per_day 0 = tak ada batas diset", "kuota_harian" in fails(run(rr, c)), False)

    # --- ack manual (tidak pernah ack buta) ---
    for nama, ack in [
        ("ack kosong", {}),
        ("ack buta (true polos)", {"logo_tampil": True}),
        ("ack tanpa bukti", {"logo_tampil": {"diverifikasi": True}}),
        ("ack bukti terlalu pendek", {"logo_tampil": {"diverifikasi": True, "bukti": "ok"}}),
        ("ack diverifikasi false", {"logo_tampil": {"diverifikasi": False, "bukti": "frame dilihat, logo tampil"}}),
        ("ack diverifikasi string 'true'", {"logo_tampil": {"diverifikasi": "true", "bukti": "frame dilihat, logo tampil"}}),
    ]:
        c = clip_ok(); c["ack"] = ack
        expect("NEGATIF " + nama, "ack_manual" in fails(run(rules_ok(), c)), True)
    c = clip_ok(); c["ack"] = None  # jatuh ke rules_ack di berkas aturan
    rr = rules_ok(); rr["rules_ack"] = copy.deepcopy(ACK)
    expect("ack dibaca dari rules_ack berkas bila data klip tak membawa", fails(run(rr, c)), set())
    c = clip_ok(); c["ack"]["id_asing"] = {"diverifikasi": True, "bukti": "tidak ada butir ini"}
    res = run(rules_ok(), c)
    expect("ack id tak dikenal -> WARN, bukan FAIL", (fails(res), any(n == "ack_tak_dikenal" for _, n, _ in res)), (set(), True))
    rr = rules_ok(); rr["spec_must"]["logo"] = "pojok kanan atas"
    expect("NEGATIF spec_must aktif tanpa ack spec_logo", "ack_manual" in fails(run(rr, clip_ok())), True)
    c = clip_ok(); c["ack"]["spec_logo"] = {"diverifikasi": True, "bukti": "logo pojok kanan atas terlihat di frame 3 dtk"}
    expect("spec_must aktif + ack spec_logo -> lolos", fails(run(rr, c)), set())
    rr = rules_ok(); rr["manual"] = [{"butir": "x"}]
    expect("NEGATIF butir manual tanpa id", "manual" in fails(run(rr, clip_ok())), True)

    # --- v0.14.0: papan, "tidak diketahui", geo/engagement, jendela submit, caption, QC final ---
    st = lambda rr, nama, c=None, tahap="pra-upload": next((s for s, n, _ in run(rr, c or clip_ok(), tahap) if n == nama), None)
    import papan
    tolak = []
    for p in papan.PAPAN:
        rr = rules_ok(); rr["campaign"]["platform"] = p
        if crc.verdict(run(rr, clip_ok())) != "LOLOS": tolak.append(p)
    expect("semua papan yang dikenal Hunter diterima", tolak, [])
    rr = rules_ok(); rr["campaign"].update(deadline="tidak diketahui", sisa_budget_usd="tidak diketahui")
    expect("KONTROL deadline + budget 'tidak diketahui' -> WARN, tetap lolos", (st(rr, "campaign.deadline"), st(rr, "campaign.sisa_budget_usd"), crc.verdict(run(rr, clip_ok()))), ("WARN", "WARN", "LOLOS"))
    rr = rules_ok(); rr["campaign"].update(deadline="entah", sisa_budget_usd="entah")
    expect("NEGATIF nilai ngawur tetap FAIL", (st(rr, "campaign.deadline"), st(rr, "campaign.sisa_budget_usd")), ("FAIL", "FAIL"))
    US = {"negara": ["US"], "min_persen": 40}
    for nama, geo, akun, want in [("terpenuhi", US, 45, ("PASS", "PASS")), ("di bawah syarat", US, 12, ("PASS", "FAIL")), ("akun belum terukur", US, None, ("PASS", "WARN")),
                                  ("tidak diketahui", "tidak diketahui", None, ("WARN", None)), ("tanpa syarat", {"negara": [], "min_persen": 0}, None, ("PASS", None)),
                                  ("bentuk salah", {"negara": "US", "min_persen": 40}, 45, ("FAIL", None)), ("persen 140", {"negara": ["US"], "min_persen": 140}, 45, ("FAIL", None)),
                                  ("negara tanpa ambang", {"negara": ["US"], "min_persen": 0}, 45, ("FAIL", None))]:
        rr = dict(rules_ok(), geo=geo); c = dict(clip_ok(), geo_persen=akun)
        expect(f"geo {nama}", (st(rr, "aturan.geo", c), st(rr, "klip.geo", c)), want)
    for nama, eng, akun, want in [("terpenuhi", 0.2, 0.31, ("PASS", "PASS")), ("di bawah syarat", 0.2, 0.1, ("PASS", "FAIL")), ("belum terukur", 0.2, None, ("PASS", "WARN")), ("nilai salah", "tinggi", 1, ("FAIL", None))]:
        rr = dict(rules_ok(), engagement_min_persen=eng); c = dict(clip_ok(), engagement_pct=akun)
        expect(f"engagement {nama}", (st(rr, "aturan.engagement", c), st(rr, "klip.engagement", c)), want)
    def jendela(p, v):
        rr = rules_ok(); rr["campaign"]["platform"] = p; rr["submit_deadline_jam_setelah_tayang"] = v
        return st(rr, "aturan.jendela_submit"), crc.jendela_submit_menit(rr)[0]
    expect("jendela submit: terpendek menang; konflik WARN; papan tak diketahui WARN; 0/teks FAIL",
           [jendela("content-rewards", 24), jendela("content-rewards", 0.5), jendela("clipster", None), jendela("vyro", "tidak diketahui"), jendela("vyro", 0), jendela("clipster", "cepat")],
           [("WARN", 30), ("PASS", 30), ("PASS", 1440), ("WARN", None), ("FAIL", None), ("FAIL", None)])
    rr = dict(rules_ok(), caption_must=["#ad", "@merek"])
    for nama, cap, want in [("utuh", "Lihat #promo #ad bersama @merek.", "PASS"), ("#adventure bukan #ad", "Lihat #promo #adventure @merek", "FAIL"), ("@merek.id bukan @merek", "#promo #ad @merek.id", "FAIL")]:
        expect("caption_must " + nama, st(rr, "caption_wajib", dict(clip_ok(), caption=cap)), want)
    expect("NEGATIF caption_must hanya ada di judul", st(rr, "caption_wajib", dict(clip_ok(), judul="BRAND #iklan #ad @merek", caption="#promo")), "FAIL")
    qc = lambda sha="a" * 64, s="PASS", mbps=3.4: {"video_sha256": sha, "cek": [{"id": "format", "status": s}, {"id": "bitrate", "status": "WARN", "bukti": {"mbps": mbps}}]}
    rr = dict(rules_ok(), wajib_qc=True); C = lambda **k: dict(clip_ok(), **dict({"video_sha256": "a" * 64}, **k))
    for nama, c, want in [("sha cocok, bersih", C(qc=qc()), "PASS"), ("laporan milik file lain", C(qc=qc("b" * 64)), "FAIL"), ("laporan tanpa sha", C(qc=qc(None)), "FAIL"), ("masih PENDING", C(qc=qc(s="PENDING")), "FAIL"),
                          ("ada FAIL", C(qc=qc(s="FAIL")), "FAIL"), ("laporan rusak", C(qc={}), "FAIL"), ("video tak diberikan", C(qc=qc(), video_sha256=None), "FAIL"), ("wajib_qc tanpa laporan", C(), "FAIL")]:
        expect("qc_final " + nama, st(rr, "qc_final", c), want)
    expect("KONTROL tanpa wajib_qc, tanpa laporan -> WARN terlihat", st(rules_ok(), "qc_final"), "WARN")
    # v0.23.4: brief_audit PENDING -> DITAHAN (Sonnet ronde-3)
    au = lambda hasil: {"item": [{"id": "AUTO-t_dengar", "hasil": hasil}, {"id": "C1", "hasil": "PASS"}]}
    expect("brief_audit PENDING/FAIL -> DITAHAN; bersih PASS; tanpa laporan WARN; wajib tanpa laporan FAIL",
           [st(rules_ok(), "brief_audit", dict(clip_ok(), brief_audit=au(h))) for h in ("PENDING", "FAIL", "PASS")]
           + [st(rules_ok(), "brief_audit"), st(dict(rules_ok(), wajib_brief_audit=True), "brief_audit")],
           ["FAIL", "FAIL", "PASS", "WARN", "FAIL"])
    expect("brief_audit PENDING menahan vonis pra-upload", crc.verdict(run(rules_ok(), dict(clip_ok(), brief_audit=au("PENDING")))), "DITAHAN")
    rr = dict(rules_ok(), bitrate_min_kbps=3000)
    expect("bitrate brief: 3.400 PASS, 2.500 FAIL, tak terukur FAIL", [st(rr, "bitrate_min", C(qc=qc(mbps=m))) for m in (3.4, 2.5, None)], ["PASS", "FAIL", "FAIL"])

    # --- CLI end-to-end (berkas nyata di tmp; tanpa jaringan) ---
    w = tempfile.mkdtemp(prefix="crc_test_")
    try:
        rp = os.path.join(w, "campaign-rules.json"); json.dump(rules_ok(), open(rp, "w"))
        ap = os.path.join(w, "ack.json"); json.dump({"rules_ack": ACK}, open(ap, "w"))
        cp = os.path.join(w, "caption.txt"); open(cp, "w").write("Lihat #promo bersama @merek")
        tp = os.path.join(w, "tr.json"); json.dump({"transcription": [{"text": "Halo, ini"}, {"text": "nama produk kami"}]}, open(tp, "w"))
        base = [sys.executable, os.path.join(HERE, "campaign_rules_check.py"), "--today", "2026-12-21"]
        full = base + ["--rules", rp, "--duration", "45", "--title", "Cerita BRAND seru #iklan", "--caption", cp,
                       "--platform", "youtube", "--transcript", tp, "--hook-s", "5", "--submit-hari-ini", "0", "--ack", ap]
        p = subprocess.run(full, capture_output=True, text=True)
        expect("CLI lolos penuh -> rc 0", (p.returncode, "VONIS: LOLOS" in p.stdout), (0, True))
        p = subprocess.run(full[:-2], capture_output=True, text=True)  # tanpa --ack
        expect("CLI tanpa ack -> rc 1", (p.returncode, "ack_manual" in p.stdout), (1, True))
        p = subprocess.run(base + ["--rules", os.path.join(w, "tidak-ada.json")], capture_output=True, text=True)
        expect("CLI berkas aturan hilang -> rc 1 + pesan jelas", (p.returncode, "tanpa berkas aturan" in p.stdout, "DITAHAN" in p.stdout), (1, True, True))
        p = subprocess.run(base, capture_output=True, text=True)
        expect("CLI tanpa --rules -> rc 1 (ditahan, bukan crash)", (p.returncode, "DITAHAN" in p.stdout), (1, True))
        bad = os.path.join(w, "rusak.json"); open(bad, "w").write("{bukan json")
        p = subprocess.run(base + ["--rules", bad], capture_output=True, text=True)
        expect("CLI berkas JSON rusak -> rc 1", (p.returncode, "rusak" in p.stdout), (1, True))
        p = subprocess.run(base + ["--rules", rp, "--tahap", "produksi"], capture_output=True, text=True)
        expect("CLI --tahap produksi -> rc 0", p.returncode, 0)
        outp = os.path.join(w, "lap.json")
        subprocess.run(full + ["--out", outp], capture_output=True, text=True)
        expect("CLI --out menulis laporan JSON", json.load(open(outp))["vonis"], "LOLOS")
        if shutil.which("ffmpeg") and shutil.which("ffprobe"):
            import _testkit
            vp = os.path.join(w, "k.mp4"); _testkit.make_av(vp, size="320x568", dur=3)
            p = subprocess.run(base + ["--rules", rp, "--video", vp, "--title", "x"], capture_output=True, text=True)
            expect("CLI durasi dari ffprobe: 3 dtk < 30 -> FAIL klip.durasi", "FAIL klip.durasi" in p.stdout, True)
            qp = os.path.join(w, "qc.json"); json.dump(qc(crc.sha256_berkas(vp)), open(qp, "w"))
            p = subprocess.run(full + ["--video", vp, "--qc", qp], capture_output=True, text=True)
            expect("CLI --qc sha256 file nyata cocok -> rc 0", (p.returncode, "PASS qc_final" in p.stdout), (0, True))
            open(vp, "ab").write(b"x")
            p = subprocess.run(full + ["--video", vp, "--qc", qp], capture_output=True, text=True)
            expect("CLI --qc: video berubah sesudah QC -> rc 1", (p.returncode, "milik file lain" in p.stdout), (1, True))
        else:
            print("SKIP uji ffprobe (ffmpeg tidak ada)")
    finally:
        shutil.rmtree(w, ignore_errors=True)

    n_fail = len(FAILS)
    print("\nSEMUA PASS" if not n_fail else f"\n{n_fail} GAGAL: {FAILS}")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
