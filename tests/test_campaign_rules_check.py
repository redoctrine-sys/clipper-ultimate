#!/usr/bin/env python3
"""test_campaign_rules_check.py — uji campaign_rules_check.py (v0.12.2). Fixture sintetis; tanpa jaringan.
Cara pakai: python3 test_campaign_rules_check.py   (exit 1 bila ada FAIL)."""
import copy, datetime, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); import _jalur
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
                     "sisa_budget_usd": 800, "budget_terpakai_persen": 40, "status_terakhir_dicek": "aktif", "tanggal_cek": "2026-12-21",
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
    # T1/T5 review 29 Des: pra-upload wajib video (sha) + laporan QC + brief_audit bersih
    return {"durasi_s": 45.0, "platform": "youtube", "judul": "Cerita BRAND seru #iklan",
            "caption": "Cerita seru? Lihat #promo #iklan #film #musik bersama @merek", "ucapan": "Halo, ini Nama Produk! baru.", "hook_s": 5.0,
            "submit_hari_ini": 0, "ack": copy.deepcopy(ACK), "video_sha256": "a" * 64,
            "qc": {"video_sha256": "a" * 64, "cek": [{"id": "format", "status": "PASS"},
                   {"id": "kanal_lengkap", "status": "PASS", "bukti": {"vektor": {k: "lolos" for k in ("naskah", "audio", "visual", "gabungan")}, "skor_kanal": {k: 72 for k in ("naskah", "audio", "visual", "gabungan")}}},
                   {"id": "kanal_gagal", "status": "PASS", "bukti": {"vektor": {k: "lolos" for k in ("naskah", "audio", "visual", "gabungan")}, "skor_kanal": {k: 72 for k in ("naskah", "audio", "visual", "gabungan")}}}]},
            "brief_audit": {"item": [{"id": "C1", "hasil": "PASS"}]},
            "ledger": {"grup": {"g1": {"pending_cap": 5}}, "klip": []}, "grup": "g1",
            "probe": {"lebar": 1080, "tinggi": 1920, "fps": 30.0, "bitrate_kbps": 8500},
            "ledger_posting": [], "brief_sha256": "c" * 64, "sekarang": datetime.datetime(2026, 12, 30, 9, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=7))),
            "gerbang": {"platform": "youtube", "platform_demand_brief": ["youtube"], "video_sha256": "a" * 64,
                        "batch_id": "batch-uji", "izin_pemilik": {"nama": "Skipper", "waktu": "2026-12-30T08:00:00+07:00",
                        "batch": "batch-uji", "platform": ["youtube"], "kutipan": "post batch ini"},
                        "akun": {"handle": "@richyclipster", "tanggal_dibuat": "2026-11-01"},
                        "waktu_rencana_posting": "2026-12-30T10:00:00+07:00",
                        "official_sound": {"nama": "Lagu Uji", "artis": "Artis Uji", "mode": "official_terdengar", "url": "https://example.invalid/audio/1"},
                        "checklist_brief": {"brief_path": "produksi/uji/brief-lengkap.md", "brief_sha256": "c" * 64,
                                            "butir": [{'id': 'platform_youtube', 'kategori': 'platform_demand', 'platform': 'youtube', 'tuntutan': 'post YouTube', 'vonis': 'lolos', 'bukti': 'formulir youtube 1 dari 1'}, {'id': 'lane', 'kategori': 'lane', 'tuntutan': 'lane uji', 'vonis': 'lolos', 'bukti': 'frame 0:02 lane'}, {'id': 'durasi', 'kategori': 'durasi', 'tuntutan': '30-60 dtk', 'vonis': 'lolos', 'bukti': 'ffprobe 45 dtk'}, {'id': 'sumber', 'kategori': 'sumber', 'tuntutan': 'sumber resmi', 'vonis': 'lolos', 'bukti': 'sumber 1920x1080'}, {'id': 'teks', 'kategori': 'teks', 'tuntutan': 'teks wajib', 'vonis': 'lolos', 'bukti': 'teks frame 0:01'}, {'id': 'official_sound', 'kategori': 'official_sound', 'tuntutan': 'official sound', 'vonis': 'lolos', 'bukti': 'mode official_terdengar 0 dtk'}, {'id': 'caption_hashtag_tag', 'kategori': 'caption_hashtag_tag', 'tuntutan': '#promo @merek', 'vonis': 'lolos', 'bukti': 'caption 4/4 hashtag'}, {'id': 'geo_engagement', 'kategori': 'geo_engagement', 'tuntutan': 'geo uji', 'vonis': 'lolos', 'bukti': 'geo 40% syarat'}, {'id': 'larangan', 'kategori': 'larangan', 'tuntutan': 'tanpa spam', 'vonis': 'lolos', 'bukti': '0/2 spam boost'}, {'id': 'submit', 'kategori': 'submit', 'tuntutan': 'submit sesudah post', 'vonis': 'lolos', 'bukti': 'submit 1 jam'}, {'id': 'cover', 'kategori': 'cover_thumbnail', 'tuntutan': 'cover wajib dipilih sebelum posting', 'vonis': 'lolos', 'bukti': 'frame 0:07 cover teks 3 kata'}]},
                        "cover_thumbnail": {"mode": "frame_dipilih", "detik_frame": 7.0, "detik_payoff": 30.0,
                                            "subjek": "produk besar di tengah frame", "teks_cover": "Berhasil atau gagal?",
                                            "curiosity_gap": "Produk ini berhasil atau gagal?",
                                            "bukti_kontras": "teks putih outline hitam 7,2:1",
                                            "kotak_subjek_y_px": [420, 1180], "kotak_teks_y_px": [1240, 1420],
                                            "bukti": "frame 0:07 dipilih, grid preview dicek"},
                        "knowledge_terpilih": {"durasi_detik": 45.0,
                            "jangkar_keakraban": {"jenis": "format_akrab_niche", "detik": 0.0, "bukti": "format demo frame 0:00"},
                            "twist_paruh_akhir": {"teks": "hasil akhir membalik dugaan awal", "detik": 35.0},
                            "cta_akhir": {"jenis": "save_demo", "teks": "Save this demo for later", "detik": 41.0},
                            "rehook_detik": 15.0, "varian_loop": False,
                            "cek_kejenuhan": {"jumlah_klip_sama": 0, "bukti": "search hashtag: 0 dari 20 klip sama"},
                            "part2": {"is_part2": False},
                            "teks_layar": {"mode_subtitle": "polos", "offset_subtitle_ms": 30,
                                "subtitle_center_x_px": 540, "subtitle_baseline_y_px": 1330,
                                "dwell_detik_per_baris": 1.6, "bukti_kontras_teks": "putih outline hitam 7,2:1"},
                            "audio_bahasa": {"musik_latar": "instrumental", "vo_di_atas_lirik": False,
                                "ada_vo_atau_dialog": True},
                            "submit": {"jendela_menit": 30, "rencana_menit_sesudah_posting": 5},
                            "penanda_orang": [{"jenis": "kata_ganti_peserta", "bukti": "your di overlay 0:01"},
                                              {"jenis": "tangan_pov", "bukti": "tangan POV demo 0:03"}],
                            "kata_ganti": {"tujuan": "you_keterlibatan", "teks": "your demo works?"},
                            "tatapan": {"jenis_campaign": "edukasi_aplikasi_fintech", "arah": "pov_bukti",
                                        "wajah_sangat_dekat_mengancam": False, "bukti": "POV bukti produk 0:02"},
                            "reaksi_terdengar": {"ada": False, "laugh_track_stok": False,
                                "tidak_berlaku_alasan_brief": "brief demo aplikasi tanpa segmen reaksi komedi/film"},
                            "arousal": {"emosi": "nilai_praktis", "bukti": "hasil demo 0:35"},
                            "frame0_objek": {"jumlah_objek_bersaing": 1, "elemen_grafis_objek_kedua": False,
                                             "campaign_produk": True, "wajah_besar_saat_bukti_produk": False,
                                             "bukti": "frame-0 produk satu objek 0:00"},
                            "transkrip_buta": {"dibaca_utuh": True, "entitas_spesifik": "demo aplikasi",
                                               "frasa_kasual_template_per_1000": 0,
                                               "bukti": "skor transkrip buta 7/10"},
                            "prosodi": {"register": "hidup_tinggi", "lapisan_kasar_konstan": False,
                                        "bukti": "register hidup naik 0:35"},
                            "ekspor": {"generasi_ekspor": 1, "bitrate_mbps": 8.5,
                                       "rencana_cek_versi_sajian": True},
                                                        "beban_ucapan": {"karakter_ucapan": 32, "bukti": "transkrip VO 32 karakter 0:00-0:03"},
                            "subjek_perbuatan": {"jenis": "tangan_pov", "bukti": "tangan memakai aplikasi 0:00"},
                            "jeda_payoff": {"mode": "jeda_terencana", "detik_mulai": 34.2, "durasi_detik": 0.8,
                                            "room_tone": True, "hening_digital": False, "detik_payoff": 35.0,
                                            "bukti": "waveform room tone 0:34,2-35,0"},
                            "zoom_isi": {"isi": "aksi_bukti", "arah": "zoom_in", "bukti": "zoom-in hasil demo 0:35"},
                            "puncak_akhir": {"detik_puncak": 35.0, "bukti_puncak": "hasil demo berubah 0:35",
                                             "akhir_jenis": "reaksi_payoff_dengan_cta", "detik_akhir": 43.5},
"taruhan_terukur": {"mode": "ada_taruhan", "jenis": "jarak_target", "nilai_awal": "3 dari 5 method",
                                             "sumber": "brief", "bukti_asal": "brief 5 method, mulai method 3",
                                             "detik_tampil": 1.0, "detik_reveal": 35.0,
                                             "keadaan_awal_bergerak": True, "bukti_keadaan_awal": "mulai 3/5 bukan 0/5",
                                             "perubahan": [{"detik": 20.0, "nilai": "4 dari 5 method"}],
                                             "penanda_bunyi": {"mode": "penanda_sama", "bukti": "klik tally 0:20 dan 0:35"},
                                             "caption_tebakan": False, "minta_skor_komentar": False,
                                             "angka_karangan": False, "timer_palsu": False},
"sensorik": {"mode": "tanpa_sensorik", "klaim_besar": False,
                                     "alasan_tanpa_sensorik": "slideshow brief aplikasi, tanpa bunyi khas proses berubah"},
                "kesesuaian": {"kata_kasar_kuat_tertulis": False, "grafis_sugestif_teregulasi": False}},
                        "caption": "Cerita seru? Lihat #promo #iklan #film #musik bersama @merek",
                        "hashtag_wajib": ["#promo"],
                        "ffprobe": {"lebar": 1080, "tinggi": 1920, "fps": 30.0, "bitrate_kbps": 8500},
                        "butir": {str(i): {"vonis": "lolos", "bukti": f"bukti butir {i} 12,4 dtk"} for i in range(1, 9)},
                        "kanal": {k: {"vonis": "lolos", "skor": 72} for k in ("naskah", "audio", "visual", "gabungan")}}}


_clip_ok_asli = clip_ok
def clip_ok():
    c = _clip_ok_asli()
    import posting_gate as _pg
    c["delegasi"] = _pg.buat_delegasi(c["gerbang"])
    return c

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
    c = clip_ok(); c.update(judul="Cerita BRAND #IKLAN", caption="SERU? #PROMO #IKLAN #FILM #MUSIK dari @MEREK"); c["gerbang"]["caption"] = c["caption"]
    import posting_gate as _pgx; c["delegasi"] = _pgx.buat_delegasi(c["gerbang"])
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
        ("M6 ack bukti klaim tanpa detik/angka/tautan", {"logo_tampil": {"diverifikasi": True, "bukti": "sudah dicek ok"}}),
        ("M6 ack bukti 'sudah dicek ok.jpg'", {"logo_tampil": {"diverifikasi": True, "bukti": "sudah dicek ok.jpg"}}),
        ("M6 ack bukti 'sesuai brief.ok'", {"logo_tampil": {"diverifikasi": True, "bukti": "sesuai brief.ok"}}),
    ]:
        c = clip_ok(); c["ack"] = ack
        expect("NEGATIF " + nama, "ack_manual" in fails(run(rules_ok(), c)), True)
    c = clip_ok(); c["ack"] = {"logo_tampil": {"diverifikasi": True, "bukti": "logo terlihat 0:03-0:28, frame 84"}}
    expect("M6 ack bukti detik+frame -> lolos", "ack_manual" in fails(run(rules_ok(), c)), False)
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

    expect("M5 teks terlarang di kartu video -> DITAHAN",
           "teks_terlarang" in fails(run(rules_ok(), dict(clip_ok(), teks_kartu="promo GRATIS hari ini"))), True)
    expect("M5 teks terlarang di ucapan -> DITAHAN",
           "teks_terlarang" in fails(run(rules_ok(), dict(clip_ok(), ucapan="nama produk gratis untuk semua"))), True)

    # --- v0.14.0: papan, "tidak diketahui", geo/engagement, jendela submit, caption, QC final ---
    st = lambda rr, nama, c=None, tahap="pra-upload": next((s for s, n, _ in run(rr, c or clip_ok(), tahap) if n == nama), None)
    import papan
    tolak = []
    for p in papan.PAPAN:
        rr = rules_ok(); rr["campaign"]["platform"] = p
        if crc.verdict(run(rr, clip_ok())) != "LOLOS": tolak.append(p)
    expect("semua papan yang dikenal Hunter diterima", tolak, [])
    rr = rules_ok(); rr["campaign"].update(deadline="tidak diketahui", sisa_budget_usd="tidak diketahui")
    expect("N5 deadline + budget 'tidak diketahui' -> FAIL DITAHAN (keputusan pemilik 29 Des 2026, dulu WARN)",
           (st(rr, "campaign.deadline"), st(rr, "campaign.sisa_budget_usd"), crc.verdict(run(rr, clip_ok()))), ("FAIL", "FAIL", "DITAHAN"))

    # N5 langkah 5: bedakan "tidak diketahui" (FAIL) dari "memang tidak ada" (eksplisit + bukti).
    for nama, mut, kunci in [
        ("deadline kosong", lambda r: r["campaign"].pop("deadline"), "campaign.deadline"),
        ("sisa_budget kosong", lambda r: r["campaign"].pop("sisa_budget_usd"), "campaign.sisa_budget_usd"),
        ("budget_terpakai_persen tidak ada", lambda r: r["campaign"].pop("budget_terpakai_persen"), "campaign.budget_terpakai_persen"),
        ("budget_terpakai_persen tidak diketahui", lambda r: r["campaign"].update(budget_terpakai_persen="tidak diketahui"), "campaign.budget_terpakai_persen"),
        ("tanpa deadline tanpa bukti", lambda r: r["campaign"].update(deadline="tanpa deadline"), "campaign.deadline"),
        ("tanpa batas budget tanpa bukti", lambda r: r["campaign"].update(sisa_budget_usd="tanpa batas", budget_terpakai_persen="tanpa batas"), "campaign.sisa_budget_usd"),
        ("budget_terpakai tanpa batas tetapi sisa angka", lambda r: r["campaign"].update(budget_terpakai_persen="tanpa batas"), "campaign.budget_terpakai_persen"),
    ]:
        rr = rules_ok(); mut(rr); res = run(rr, clip_ok())
        expect("NEGATIF N5 " + nama + " -> DITAHAN", (kunci in fails(res), crc.verdict(res)), (True, "DITAHAN"))
    rr = rules_ok(); rr["campaign"].update(
        deadline="tanpa deadline", bukti_tanpa_deadline="halaman campaign: 'no end date, rolling submissions'",
        sisa_budget_usd="tanpa batas", budget_terpakai_persen="tanpa batas",
        bukti_tanpa_batas_budget="halaman campaign: 'unlimited budget for approved clips'")
    expect("N5 tanpa deadline/batas eksplisit + bukti -> LOLOS dengan catatan",
           (crc.verdict(run(rr, clip_ok())), st(rr, "campaign.deadline"), st(rr, "campaign.sisa_budget_usd"),
            st(rr, "campaign.budget_terpakai_persen")), ("LOLOS", "PASS", "PASS", "PASS"))
    rr = rules_ok(); rr["campaign"].pop("budget_terpakai_persen"); rr["campaign"]["total_budget_usd"] = 2000
    expect("N5 persen terpakai dihitung dari sisa+total budget -> LOLOS",
           (crc.verdict(run(rr, clip_ok())), st(rr, "campaign.budget_terpakai_persen")), ("LOLOS", "PASS"))
    expect("N5 kontrol positif tanggal valid + sisa 500 + terpakai 40 -> LOLOS",
           crc.verdict(run(dict(rules_ok(), campaign=dict(rules_ok()["campaign"], sisa_budget_usd=500)), clip_ok())), "LOLOS")
    rr = rules_ok(); rr["campaign"].update(deadline="entah", sisa_budget_usd="entah")
    expect("NEGATIF nilai ngawur tetap FAIL", (st(rr, "campaign.deadline"), st(rr, "campaign.sisa_budget_usd")), ("FAIL", "FAIL"))
    US = {"negara": ["US"], "min_persen": 40}
    for nama, geo, akun, want in [("terpenuhi", US, 45, ("PASS", "PASS")), ("di bawah syarat", US, 12, ("PASS", "FAIL")), ("akun belum terukur", US, None, ("PASS", "FAIL")),
                                  ("tidak diketahui", "tidak diketahui", None, ("WARN", None)), ("tanpa syarat", {"negara": [], "min_persen": 0}, None, ("PASS", None)),
                                  ("bentuk salah", {"negara": "US", "min_persen": 40}, 45, ("FAIL", None)), ("persen 140", {"negara": ["US"], "min_persen": 140}, 45, ("FAIL", None)),
                                  ("negara tanpa ambang", {"negara": ["US"], "min_persen": 0}, 45, ("FAIL", None))]:
        rr = dict(rules_ok(), geo=geo); c = dict(clip_ok(), geo_persen=akun)
        expect(f"geo {nama}", (st(rr, "aturan.geo", c), st(rr, "klip.geo", c)), want)
    for nama, eng, akun, want in [("terpenuhi", 0.2, 0.31, ("PASS", "PASS")), ("di bawah syarat", 0.2, 0.1, ("PASS", "FAIL")), ("belum terukur", 0.2, None, ("PASS", "FAIL")), ("nilai salah", "tinggi", 1, ("FAIL", None))]:
        rr = dict(rules_ok(), engagement_min_persen=eng); c = dict(clip_ok(), engagement_pct=akun)
        expect(f"engagement {nama}", (st(rr, "aturan.engagement", c), st(rr, "klip.engagement", c)), want)
    rr = dict(rules_ok(), geo=ex.get("geo"), engagement_min_persen=ex.get("engagement_min_persen"))
    expect("Langkah8 aturan dari templat: geo/engagement tanpa syarat, tanpa WARN aturan.geo",
           (st(rr, "aturan.geo"), st(rr, "aturan.engagement")), ("PASS", "PASS"))
    def c_geo():
        c = clip_ok(); c["geo_risiko_diterima"] = "Ridho 2026-12-20: akun baru, pemilik terima risiko geo"
        c["caption"] += " #usa"; c["gerbang"]["caption"] = c["caption"]
        c["gerbang"]["geo_target"] = {"negara": "US", "hashtag_lokal": ["#usa"], "jendela_wib": ["09:00", "11:00"]}
        import posting_gate as _pgg; c["delegasi"] = _pgg.buat_delegasi(c["gerbang"])
        return c
    expect("T2/N1 geo belum terukur + --geo-risiko-diterima izin bernama bertanggal -> WARN lolos",
           (st(dict(rules_ok(), geo=US, boleh_pengecualian=True), "klip.geo", c_geo()),
            crc.verdict(run(dict(rules_ok(), geo=US, boleh_pengecualian=True), c_geo()))), ("WARN", "LOLOS"))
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
    _kanal_bukti = {"vektor": {k: "lolos" for k in ("naskah", "audio", "visual", "gabungan")},
                    "skor_kanal": {k: 72 for k in ("naskah", "audio", "visual", "gabungan")}}
    qc = lambda sha="a" * 64, s="PASS", mbps=3.4: {"video_sha256": sha, "cek": [{"id": "format", "status": s}, {"id": "bitrate", "status": "WARN", "bukti": {"mbps": mbps}},
                   {"id": "kanal_lengkap", "status": "PASS", "bukti": dict(_kanal_bukti)}, {"id": "kanal_gagal", "status": "PASS", "bukti": dict(_kanal_bukti)}]}
    rr = dict(rules_ok(), wajib_qc=True); C = lambda **k: dict(clip_ok(), **dict({"video_sha256": "a" * 64}, **k))
    for nama, c, want in [("sha cocok, bersih", C(qc=qc()), "PASS"), ("laporan milik file lain", C(qc=qc("b" * 64)), "FAIL"), ("laporan tanpa sha", C(qc=qc(None)), "FAIL"), ("masih PENDING", C(qc=qc(s="PENDING")), "FAIL"),
                          ("ada FAIL", C(qc=qc(s="FAIL")), "FAIL"), ("laporan rusak", C(qc={}), "FAIL"), ("video tak diberikan", C(qc=qc(), video_sha256=None), "FAIL"), ("wajib_qc tanpa laporan", C(qc=None), "FAIL")]:
        expect("qc_final " + nama, st(rr, "qc_final", c), want)
    expect("T1 tanpa --qc -> FAIL walau wajib_qc tidak disetel", st(rules_ok(), "qc_final", dict(clip_ok(), qc=None)), "FAIL")
    expect("T1/N1 --tanpa-qc izin bernama bertanggal -> WARN tercatat, vonis lolos",
           (st(dict(rules_ok(), boleh_pengecualian=True), "qc_final", dict(clip_ok(), qc=None, tanpa_qc="Ridho 2026-12-20: QC manual di PC, file sama")), crc.verdict(run(dict(rules_ok(), boleh_pengecualian=True), dict(clip_ok(), qc=None, tanpa_qc="Ridho 2026-12-20: QC manual di PC, file sama")))), ("WARN", "LOLOS"))
    expect("T5 tanpa video -> DITAHAN", crc.verdict(run(rules_ok(), dict(clip_ok(), video_sha256=None))), "DITAHAN")
    expect("T5 durasi diketik beda dari probe -> DITAHAN",
           crc.verdict(run(rules_ok(), dict(clip_ok(), durasi_ketik=45.0, durasi_probe=30.0))), "DITAHAN")
    # v0.23.4: brief_audit PENDING -> DITAHAN (Sonnet ronde-3)
    au = lambda hasil: {"item": [{"id": "AUTO-t_dengar", "hasil": hasil}, {"id": "C1", "hasil": "PASS"}]}
    expect("T1/N1 brief_audit PENDING/FAIL -> DITAHAN; bersih PASS; tanpa laporan FAIL; --tanpa-brief-audit izin sah WARN",
           [st(rules_ok(), "brief_audit", dict(clip_ok(), brief_audit=au(h))) for h in ("PENDING", "FAIL", "PASS")]
           + [st(rules_ok(), "brief_audit", dict(clip_ok(), brief_audit=None)),
              st(dict(rules_ok(), boleh_pengecualian=True), "brief_audit", dict(clip_ok(), brief_audit=None, tanpa_brief_audit="Ridho 2026-12-20: audit manual pemilik, file sama"))],
           ["FAIL", "FAIL", "PASS", "FAIL", "WARN"])

    # N1 langkah 1 (lanjutan 29 Des): flag pengecualian tidak berlaku tanpa boleh_pengecualian=true
    # di berkas aturan, dan alasan wajib "<Nama> YYYY-MM-DD: <alasan>" >= 20 karakter.
    IZIN = "Ridho 2026-12-20: QC manual di PC, file sama"
    for nama, rr, c in [
        ("tanpa-qc 'x' aturan bawaan", rules_ok(), dict(clip_ok(), qc=None, tanpa_qc="x")),
        ("tanpa-qc 'x' boleh_pengecualian=true", dict(rules_ok(), boleh_pengecualian=True), dict(clip_ok(), qc=None, tanpa_qc="x")),
        ("tanpa-qc izin sah tetapi boleh_pengecualian=false", rules_ok(), dict(clip_ok(), qc=None, tanpa_qc=IZIN)),
        ("tanpa-brief-audit 'x' aturan bawaan", rules_ok(), dict(clip_ok(), brief_audit=None, tanpa_brief_audit="x")),
        ("tanpa-brief-audit 'x' boleh_pengecualian=true", dict(rules_ok(), boleh_pengecualian=True), dict(clip_ok(), brief_audit=None, tanpa_brief_audit="x")),
        ("geo-risiko 'x' aturan bawaan", dict(rules_ok(), geo=US), dict(clip_ok(), geo_persen=None, geo_risiko_diterima="x")),
        ("geo-risiko 'x' boleh_pengecualian=true", dict(rules_ok(), geo=US, boleh_pengecualian=True), dict(clip_ok(), geo_persen=None, geo_risiko_diterima="x")),
        ("engagement-risiko 'x' aturan bawaan", dict(rules_ok(), engagement_min_persen=0.2), dict(clip_ok(), engagement_pct=None, geo_risiko_diterima="x")),
        ("tanpa-qc tanpa nama pemberi izin", dict(rules_ok(), boleh_pengecualian=True), dict(clip_ok(), qc=None, tanpa_qc="2026-12-29: alasan cukup panjang sekali")),
        ("tanpa-qc tanggal bukan YYYY-MM-DD", dict(rules_ok(), boleh_pengecualian=True), dict(clip_ok(), qc=None, tanpa_qc="Ridho 29-12-2026: QC manual di PC, file sama")),
        ("tanpa-qc alasan <20 karakter", dict(rules_ok(), boleh_pengecualian=True), dict(clip_ok(), qc=None, tanpa_qc="Ridho 2026-12-29: x")),
    ]:
        res = run(rr, c)
        expect("NEGATIF N1 " + nama + " -> DITAHAN pengecualian_tidak_sah",
               (crc.verdict(res), "pengecualian_tidak_sah" in fails(res)), ("DITAHAN", True))
    expect("N1 tanpa-brief-audit izin sah -> LOLOS WARN",
           crc.verdict(run(dict(rules_ok(), boleh_pengecualian=True),
                           dict(clip_ok(), brief_audit=None, tanpa_brief_audit="Ridho 2026-12-20: audit manual pemilik, file sama"))), "LOLOS")
    expect("brief_audit PENDING menahan vonis pra-upload", crc.verdict(run(rules_ok(), dict(clip_ok(), brief_audit=au("PENDING")))), "DITAHAN")
    rr = dict(rules_ok(), bitrate_min_kbps=3000)
    expect("bitrate brief: 3.400 PASS, 2.500 FAIL, tak terukur FAIL", [st(rr, "bitrate_min", C(qc=qc(mbps=m))) for m in (3.4, 2.5, None)], ["PASS", "FAIL", "FAIL"])

    # N2 langkah 2: gerbang dicocokkan mesin ke platform/QC/aturan, bukan kata formulir sendiri.
    c = clip_ok(); c["gerbang"]["platform"] = "tiktok"
    expect("NEGATIF N2 formulir gerbang tiktok untuk platform youtube -> DITAHAN",
           crc.verdict(run(rules_ok(), c)), "DITAHAN")
    c = clip_ok(); c["gerbang"].pop("platform")
    expect("NEGATIF N2 formulir gerbang tanpa platform -> DITAHAN", crc.verdict(run(rules_ok(), c)), "DITAHAN")
    c = clip_ok(); c["qc"] = {"video_sha256": "a" * 64, "cek": [{"id": "format", "status": "PASS"}]}
    expect("NEGATIF N2 laporan QC tanpa cek kanal -> DITAHAN", crc.verdict(run(rules_ok(), c)), "DITAHAN")
    rr = rules_ok(); rr["text_must"] = ["#Brand", "@merek"]
    c = clip_ok(); c["judul"] = "Cerita BRAND seru #iklan #Brand"; c["gerbang"]["hashtag_wajib"] = []
    expect("NEGATIF N2 hashtag wajib aturan hanya di judul, tidak di caption -> DITAHAN",
           crc.verdict(run(rr, c)), "DITAHAN")
    c = clip_ok(); c["gerbang"]["butir"]["2"]["bukti"] = "sudah dicek"
    expect("NEGATIF N2 bukti butir gerbang klaim 'sudah dicek' -> DITAHAN", crc.verdict(run(rules_ok(), c)), "DITAHAN")

    # v0.34.2: nama platform dinormalkan (aturan, --platform, formulir) dan platform tak dikenal ditandai.
    def ig(nama_aturan, nama_klip, nama_form, kbps):
        rr = rules_ok(); rr["platforms"] = [nama_aturan]
        c = clip_ok(); c["platform"] = nama_klip; c["gerbang"]["platform"] = nama_form; c["gerbang"]["platform_demand_brief"] = [nama_aturan]
        c["probe"]["bitrate_kbps"] = kbps; c["gerbang"]["ffprobe"]["bitrate_kbps"] = kbps
        c["gerbang"]["izin_pemilik"]["platform"] = [nama_aturan]
        c["gerbang"]["checklist_brief"]["butir"].append(
            {"id": "platform_aturan", "kategori": "platform_demand", "platform": nama_aturan,
             "tuntutan": "post " + nama_aturan, "vonis": "lolos", "bukti": "formulir platform 1 dari 1"})
        c["gerbang"]["meta_dibuka_pemilik"] = {"nama": "Skipper", "waktu": "2026-12-30T07:00:00+07:00",
            "platform": [nama_aturan], "kutipan": "Meta dibuka lagi untuk batch ini"}
        import posting_gate as _pgy; c["delegasi"] = _pgy.buat_delegasi(c["gerbang"])
        return rr, c
    rr, c = ig("Instagram", "Instagram", "Instagram", 3046)
    expect("v0.34.2 'Instagram' kapital semua + 3046 kbps -> DITAHAN (ambang IG)", crc.verdict(run(rr, c)), "DITAHAN")
    rr, c = ig("Instagram", "instagram", "IG", 8500)
    expect("v0.34.2 aturan 'Instagram', --platform instagram, formulir 'IG', 8500 kbps -> LOLOS", crc.verdict(run(rr, c)), "LOLOS")
    rr, c = ig("LinkedIn", "linkedin", "linkedin", 8500)
    r_ld = run(rr, c)
    expect("v0.34.15 platform tak dikenal -> FAIL klip.platform",
           any(s == "FAIL" and n == "klip.platform" for s, n, _ in r_ld), True)

    # T8 review 29 Des: pending cap, budget terpakai, draft-first
    led = lambda cap, n=0: {"grup": {"g1": {"pending_cap": cap}}, "klip": [{"grup": "g1", "status": "pending"}] * n}
    expect("T8 batas pending tidak diketahui -> DITAHAN", crc.verdict(run(rules_ok(), dict(clip_ok(), ledger=led(None)))), "DITAHAN")
    expect("T8 pending penuh -> DITAHAN", crc.verdict(run(rules_ok(), dict(clip_ok(), ledger=led(2, 2)))), "DITAHAN")
    expect("T8 tanpa ledger/grup -> DITAHAN", crc.verdict(run(rules_ok(), dict(clip_ok(), ledger=None, grup=None))), "DITAHAN")
    rr = rules_ok(); rr["campaign"]["budget_terpakai_persen"] = 98
    expect("T8 budget terpakai 98% -> DITAHAN", crc.verdict(run(rr, clip_ok())), "DITAHAN")
    rr = rules_ok(); rr["campaign"]["pre_approval"] = True
    expect("T8 draft-first tanpa draft-id -> DITAHAN; dengan draft-id lolos",
           (crc.verdict(run(rr, clip_ok())), crc.verdict(run(rr, dict(clip_ok(), draft_id="d-1")))), ("DITAHAN", "LOLOS"))

    # v0.34.15: status varian huruf, pengecualian masa depan, brief-audit sha
    c = clip_ok(); c["qc"]["cek"][0]["status"] = "fail"
    expect("v0.34.15 QC status 'fail' huruf kecil -> DITAHAN", crc.verdict(run(rules_ok(), c)), "DITAHAN")
    c = clip_ok(); c["brief_audit"] = {"item": [{"id": "C1", "hasil": "pending "}]}
    expect("v0.34.15 brief_audit hasil 'pending ' -> DITAHAN", crc.verdict(run(rules_ok(), c)), "DITAHAN")
    c = clip_ok(); c["brief_audit"] = {"item": [{"id": "C1", "hasil": "PASS"}],
                                       "masukan": {"brief_sha256": "d" * 64}}
    expect("v0.34.15 brief_audit masukan brief sha beda -> DITAHAN", crc.verdict(run(rules_ok(), c)), "DITAHAN")
    expect("v0.34.15 pengecualian tanggal masa depan tidak sah",
           crc.pengecualian_sah({"boleh_pengecualian": True},
               "Skipper 2999-01-01: alasan pengecualian panjang", TODAY)[0], False)
    rr = rules_ok(); rr["text_must"] = [123]
    expect("v0.34.15 text_must non-string -> DITAHAN", "aturan.text_must" in fails(run(rr, clip_ok())), True)
    # --- CLI end-to-end (berkas nyata di tmp; tanpa jaringan) ---
    w = tempfile.mkdtemp(prefix="crc_test_")
    try:
        rp = os.path.join(w, "campaign-rules.json"); json.dump(rules_ok(), open(rp, "w"))
        ap = os.path.join(w, "ack.json"); json.dump({"rules_ack": ACK}, open(ap, "w"))
        cp = os.path.join(w, "caption.txt"); open(cp, "w").write("Cerita seru? Lihat #promo #iklan #film #musik bersama @merek")
        tp = os.path.join(w, "tr.json"); json.dump({"transcription": [{"text": "Halo, ini"}, {"text": "nama produk kami"}]}, open(tp, "w"))
        os.environ["CLIPPER_UJI"] = "1"
        base = [sys.executable, _jalur.S("campaign_rules_check.py"), "--today", "2026-12-21"]
        full = base + ["--rules", rp, "--duration", "45", "--title", "Cerita BRAND seru #iklan", "--caption", cp,
                       "--platform", "youtube", "--transcript", tp, "--hook-s", "5", "--submit-hari-ini", "0", "--ack", ap]
        p = subprocess.run(full, capture_output=True, text=True)
        expect("T1/T5 reproduksi review: --duration tanpa video/QC/audit -> DITAHAN rc 1", (p.returncode, "VONIS: DITAHAN" in p.stdout), (1, True))
        p = subprocess.run(full[:-2], capture_output=True, text=True)  # tanpa --ack
        expect("CLI tanpa ack -> rc 1", (p.returncode, "ack_manual" in p.stdout), (1, True))
        p = subprocess.run(base + ["--rules", os.path.join(w, "tidak-ada.json")], capture_output=True, text=True)
        expect("CLI berkas aturan hilang -> rc 1 + pesan jelas", (p.returncode, "tanpa berkas aturan" in p.stdout, "DITAHAN" in p.stdout), (1, True, True))
        p = subprocess.run(base, capture_output=True, text=True)
        expect("CLI tanpa --rules -> rc 1 (ditahan, bukan crash)", (p.returncode, "DITAHAN" in p.stdout), (1, True))
        bad = os.path.join(w, "rusak.json"); open(bad, "w").write("{bukan json")
        p = subprocess.run(base + ["--rules", bad], capture_output=True, text=True)
        expect("CLI berkas JSON rusak -> rc 1", (p.returncode, "rusak" in p.stdout), (1, True))
        ackbad = os.path.join(w, "ack-rusak.json"); open(ackbad, "w").write("{bukan json")
        outbad = os.path.join(w, "lap-ack.json")
        p = subprocess.run(full + ["--ack", ackbad, "--out", outbad], capture_output=True, text=True)
        expect("M4 CLI --ack rusak -> DITAHAN tanpa traceback, --out tetap tertulis",
               (p.returncode, "ack_rusak" in p.stdout, "Traceback" in p.stderr, json.load(open(outbad))["vonis"]), (1, True, False, "DITAHAN"))
        p = subprocess.run(base + ["--rules", rp, "--tahap", "produksi"], capture_output=True, text=True)
        expect("CLI --tahap produksi -> rc 0", p.returncode, 0)
        outp = os.path.join(w, "lap.json")
        subprocess.run(full + ["--out", outp], capture_output=True, text=True)
        expect("CLI --out menulis laporan JSON vonis DITAHAN", json.load(open(outp))["vonis"], "DITAHAN")
        if shutil.which("ffmpeg") and shutil.which("ffprobe"):
            import _testkit
            vp = os.path.join(w, "k.mp4"); _testkit.make_av(vp, size="320x568", dur=3)
            p = subprocess.run(base + ["--rules", rp, "--video", vp, "--title", "x"], capture_output=True, text=True)
            expect("CLI durasi dari ffprobe: 3 dtk < 30 -> FAIL klip.durasi", "FAIL klip.durasi" in p.stdout, True)
            qp = os.path.join(w, "qc.json"); json.dump(qc(crc.sha256_berkas(vp)), open(qp, "w"))
            aup = os.path.join(w, "au.json"); json.dump({"item": [{"id": "C1", "hasil": "PASS"}]}, open(aup, "w"))
            ledp = os.path.join(w, "ledger.json"); json.dump({"grup": {"g1": {"pending_cap": 5}}, "klip": []}, open(ledp, "w"))
            import posting_gate as _pg
            gdoc = copy.deepcopy(clip_ok()["gerbang"]); gdoc["video_sha256"] = crc.sha256_berkas(vp); gdoc["ffprobe"] = _pg.probe_video(vp); gdoc["knowledge_terpilih"]["teks_layar"]["subtitle_center_x_px"] = gdoc["ffprobe"]["lebar"]/2; gdoc["knowledge_terpilih"]["teks_layar"]["subtitle_baseline_y_px"] = 1330*gdoc["ffprobe"]["tinggi"]/1920
            gp = os.path.join(w, "gerbang.json"); json.dump(gdoc, open(gp, "w"))
            lpp = os.path.join(w, "ledger-posting.json"); json.dump([], open(lpp, "w"))
            brp = os.path.join(w, "brief-lengkap.md"); open(brp, "w").write("brief lengkap uji\n")
            gdoc["checklist_brief"]["brief_sha256"] = crc.sha256_berkas(brp)
            _now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=7)))
            gdoc["waktu_rencana_posting"] = (_now + datetime.timedelta(hours=1)).isoformat()
            gdoc["izin_pemilik"]["waktu"] = _now.isoformat()
            json.dump(gdoc, open(gp, "w"))
            dp = os.path.join(w, "delegasi.json"); json.dump(_pg.buat_delegasi(gdoc), open(dp, "w"))
            rr3 = rules_ok(); rr3["dur_min_s"] = 1
            rp3 = os.path.join(w, "rules3.json"); json.dump(rr3, open(rp3, "w"))
            full3 = [x if x != rp else rp3 for x in full]
            p = subprocess.run(full3 + ["--video", vp, "--qc", qp, "--brief-audit", aup, "--ledger", ledp, "--grup", "g1", "--gerbang", gp, "--ledger-posting", lpp, "--delegasi", dp, "--brief", brp], capture_output=True, text=True)
            expect("T5 CLI --duration 45 beda probe 3 dtk -> DITAHAN", (p.returncode, "durasi_ketik" in p.stdout), (1, True))
            full3 = [x for x in full3 if x not in ("--duration", "45")]
            full3[full3.index("--hook-s") + 1] = "0.5"
            p = subprocess.run(full3 + ["--video", vp, "--qc", qp, "--brief-audit", aup, "--ledger", ledp, "--grup", "g1", "--gerbang", gp, "--ledger-posting", lpp, "--delegasi", dp, "--brief", brp], capture_output=True, text=True)
            expect("CLI --qc sha256 file nyata cocok + audit bersih -> rc 0", (p.returncode, "PASS qc_final" in p.stdout), (0, True))
            open(vp, "ab").write(b"x")
            p = subprocess.run(full3 + ["--video", vp, "--qc", qp, "--brief-audit", aup, "--ledger", ledp, "--grup", "g1", "--gerbang", gp, "--ledger-posting", lpp, "--delegasi", dp, "--brief", brp], capture_output=True, text=True)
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
