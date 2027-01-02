#!/usr/bin/env python3
"""test_posting_gate.py — gerbang posting tunggal jadi mesin (T4 review 29 Des). Tanpa jaringan."""
import copy, datetime, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import _jalur
import posting_gate as G

FAILS = []
def expect(nama, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" (dapat {got!r}, mau {want!r})"))
    if not ok: FAILS.append(nama)

CAP = "Hong Kong live moment — which voice hits harder? #TheWeeknd #fayewong #HongKong #LivePerformance"
SHA = "a" * 64
PROBE = {"lebar": 1080, "tinggi": 1920, "fps": 30.0, "bitrate_kbps": 8500}

def gerbang_ok():
    return {"platform": "instagram", "platform_demand_brief": ["tiktok", "instagram"], "video_sha256": SHA, "caption": CAP,
            "batch_id": "batch-2026-12-30-a",
            "izin_pemilik": {"nama": "Skipper", "waktu": "2026-12-30T08:00:00+07:00",
                             "batch": "batch-2026-12-30-a", "platform": ["tiktok", "instagram"],
                             "kutipan": "post batch ini"},
            "meta_dibuka_pemilik": {"nama": "Skipper", "waktu": "2026-12-30T07:00:00+07:00",
                             "platform": ["instagram"], "kutipan": "Meta dibuka lagi untuk batch ini"},
            "owner_skip_platform": [],
            "akun": {"handle": "@richyclipster", "tanggal_dibuat": "2026-11-01"},
            "link_posting": "https://example.invalid/post/1", "status_posting": "terposting",
            "waktu_rencana_posting": "2026-12-30T10:00:00+07:00",
            "checklist_brief": {"brief_path": "produksi/uji/brief-lengkap.md", "brief_sha256": "c" * 64,
                "butir": [
                    {"id": "platform_tiktok", "kategori": "platform_demand", "platform": "tiktok",
                     "tuntutan": "post TikTok", "vonis": "lolos", "bukti": "formulir tiktok ada 1 dari 2"},
                    {"id": "platform_instagram", "kategori": "platform_demand", "platform": "instagram",
                     "tuntutan": "post Instagram", "vonis": "lolos", "bukti": "formulir instagram ada 2 dari 2"},
                    {"id": "lane", "kategori": "lane", "tuntutan": "lane live performance",
                     "vonis": "lolos", "bukti": "frame 0:02 panggung live"},
                    {"id": "durasi", "kategori": "durasi", "tuntutan": "12-60 dtk",
                     "vonis": "lolos", "bukti": "ffprobe 34,5 dtk"},
                    {"id": "sumber", "kategori": "sumber", "tuntutan": "footage Dropbox resmi saja",
                     "vonis": "lolos", "bukti": "sumber Dropbox 1920x1080"},
                    {"id": "teks", "kategori": "teks", "tuntutan": "banner judul-penyanyi + lirik",
                     "vonis": "lolos", "bukti": "banner terbaca frame 0:01"},
                    {"id": "sound", "kategori": "official_sound", "tuntutan": "official sound dimute, audio klip terdengar",
                     "vonis": "lolos", "bukti": "mode official_dimute_audio_klip 0 dtk"},
                    {"id": "caption", "kategori": "caption_hashtag_tag", "tuntutan": "#TheWeeknd #fayewong",
                     "vonis": "lolos", "bukti": "caption 4/4 hashtag wajib ada"},
                    {"id": "geo", "kategori": "geo_engagement", "tuntutan": "mayoritas Tier 1, engagement >1%",
                     "vonis": "lolos", "bukti": "risiko geo tercatat 40% syarat"},
                    {"id": "larangan", "kategori": "larangan", "tuntutan": "tanpa boost/collab/spam",
                     "vonis": "lolos", "bukti": "0/2 boost collab"},
                    {"id": "submit", "kategori": "submit", "tuntutan": "submit sesudah post, simpan 30 hari",
                     "vonis": "lolos", "bukti": "submit dalam 1 jam"},
                    {"id": "cover", "kategori": "cover_thumbnail",
                     "tuntutan": "cover wajib dipilih sebelum posting: kontras, subjek, curiosity gap, teks 2-4 kata",
                     "vonis": "lolos", "bukti": "frame 0:07 cover, teks 3 kata, kontras 7,2:1"}]},
            "cover_thumbnail": {"mode": "frame_dipilih", "detik_frame": 7.0, "detik_payoff": 18.0,
                              "subjek": "wajah penyanyi berekspresi kaget", "teks_cover": "Suara siapa menang?",
                              "curiosity_gap": "Dua suara live, siapa yang menang?",
                              "bukti_kontras": "teks putih outline hitam 7,2:1 di frame cover",
                              "kotak_subjek_y_px": [420, 1180], "kotak_teks_y_px": [1240, 1420],
                              "bukti": "frame 0:07 dipilih, grid preview 3:4 dicek"},
            "knowledge_terpilih": {"durasi_detik": 34.5,
                "jangkar_keakraban": {"jenis": "nama_dikenal", "detik": 0.0,
                    "bukti": "overlay \"Hong Kong — The Weeknd\" frame 0:00"},
                "twist_paruh_akhir": {"teks": "suara kedua masuk membalik harmoni", "detik": 26.0},
                "cta_akhir": {"jenis": "kirim_ke_orang", "teks": "Send this to a Weeknd fan", "detik": 31.0},
                "rehook_detik": 15.0, "varian_loop": False,
                "cek_kejenuhan": {"jumlah_klip_sama": 1, "bukti": "search hashtag: 1 dari 20 klip momen sama"},
                "part2": {"is_part2": False},
                "teks_layar": {"mode_subtitle": "polos", "offset_subtitle_ms": 40,
                    "subtitle_center_x_px": 540, "subtitle_baseline_y_px": 1330,
                    "dwell_detik_per_baris": 1.6, "bukti_kontras_teks": "putih outline hitam 7,2:1"},
                "audio_bahasa": {"musik_latar": "official_sound_utama", "vo_di_atas_lirik": False,
                    "ada_vo_atau_dialog": False},
                "submit": {"jendela_menit": 30, "rencana_menit_sesudah_posting": 5},
                "penanda_orang": [{"jenis": "kata_ganti_peserta", "bukti": "you di overlay 0:01"},
                                  {"jenis": "reaksi_terdengar", "bukti": "gasp crowd 0:18"}],
                "kata_ganti": {"tujuan": "you_keterlibatan", "teks": "would you climb?"},
                "tatapan": {"jenis_campaign": "musik_live", "arah": "tidak_langsung",
                            "wajah_sangat_dekat_mengancam": False, "bukti": "tatapan penonton 0:02"},
                "reaksi_terdengar": {"ada": True, "detik": 18.0, "laugh_track_stok": False,
                                     "bukti": "teriakan crowd asli 0:18"},
                "arousal": {"emosi": "kagum", "detik_dibayar": 20.0, "bukti": "drop 0:20"},
                "frame0_objek": {"jumlah_objek_bersaing": 1, "elemen_grafis_objek_kedua": False,
                                 "campaign_produk": False, "wajah_besar_saat_bukti_produk": False,
                                 "bukti": "frame-0 satu subjek 0:00"},
                "transkrip_buta": {"dibaca_utuh": True, "entitas_spesifik": "The Weeknd",
                                   "frasa_kasual_template_per_1000": 0,
                                   "bukti": "skor transkrip buta 7/10"},
                "prosodi": {"register": "hidup_tinggi", "lapisan_kasar_konstan": False,
                            "bukti": "register hidup, intensitas naik 0:18"},
                "ekspor": {"generasi_ekspor": 1, "bitrate_mbps": 10,
                           "rencana_cek_versi_sajian": True},
                                "beban_ucapan": {"karakter_ucapan": 0, "bukti": "tanpa ucapan, lirik official 0:00"},
                "subjek_perbuatan": {"jenis": "kerumunan_beraksi", "bukti": "crowd beraksi 0:00"},
                "jeda_payoff": {"mode": "masuk_build_official", "bukti": "masuk segmen di build 0:12, drop 0:20"},
                "zoom_isi": {"isi": "aksi_bukti", "arah": "zoom_in", "bukti": "zoom-in ke penyanyi 0:15"},
                "puncak_akhir": {"detik_puncak": 20.0, "bukti_puncak": "drop + teriakan 0:20",
                                 "akhir_jenis": "reaksi_payoff_dengan_cta", "detik_akhir": 33.0},
"taruhan_terukur": {"mode": "ada_taruhan", "jenis": "skor", "nilai_awal": "2-1",
                                     "sumber": "footage", "bukti_asal": "skor 2-1 di layar 0:01",
                                     "detik_tampil": 1.0, "detik_reveal": 26.0,
                                     "keadaan_awal_bergerak": True, "bukti_keadaan_awal": "mulai skor 2-1 bukan 0-0",
                                     "perubahan": [{"detik": 15.0, "nilai": "2-2"}],
                                     "penanda_bunyi": {"mode": "bunyi_sumber_official", "bukti": "sorakan skor 0:15"},
                                     "caption_tebakan": True, "minta_skor_komentar": False,
                                     "angka_karangan": False, "timer_palsu": False},
                "sensorik": {"mode": "tanpa_sensorik", "klaim_besar": False,
                                     "alasan_tanpa_sensorik": "footage musik live brief, tanpa proses sensorik berubah"},
                "humor": {"mode": "tanpa_humor", "laugh_track_buatan": False,
                          "banner_bocorkan_punchline": False,
                          "alasan_tanpa_humor": "footage musik live brief, momen bukan humor"},
                "ketegangan": {"mode": "tanpa_ketegangan", "infrasound_buatan": False,
                               "banner_penjelas_adegan": False, "dampak_grafis_jualan": False,
                               "alasan_tanpa_ketegangan": "footage musik live brief, momen bukan horor"},
                "kesesuaian": {"kata_kasar_kuat_tertulis": False, "grafis_sugestif_teregulasi": False}},
            "official_sound": {"nama": "Hong Kong", "artis": "The Weeknd ft. Faye Wong",
                               "mode": "official_dimute_audio_klip",
                               "url": "https://www.instagram.com/reels/audio/1402379988262389/"},
            "hashtag_wajib": ["#TheWeeknd", "#fayewong"],
            "butir": {str(i): {"vonis": "lolos", "bukti": f"bukti butir {i} tercatat 12,4 dtk"} for i in range(1, 9)},
            "ffprobe": dict(PROBE),
            "kanal": {k: {"vonis": "lolos", "skor": 72} for k in ("naskah", "audio", "visual", "gabungan")}}

def qc_ok(skor=72):
    vektor = {k: "lolos" for k in ("naskah", "audio", "visual", "gabungan")}
    bukti = {"vektor": dict(vektor), "skor_kanal": {k: skor for k in vektor}}
    return {"video_sha256": SHA, "cek": [
        {"id": "format", "status": "PASS", "detail": "ok", "bukti": {}},
        {"id": "kanal_lengkap", "status": "PASS", "detail": "empat kanal lengkap", "bukti": dict(bukti)},
        {"id": "kanal_gagal", "status": "PASS", "detail": "tidak ada kanal tahan", "bukti": dict(bukti)}]}

def vonis(g, sha=SHA, cap=CAP, probe=None, qc="__bawaan__", platform="instagram", rules=None,
          ledger="__bawaan__", delegasi="__bawaan__", brief_sha="__bawaan__"):
    pr = PROBE if probe is None else probe
    kw = {}
    if ledger != "__tanpa__":
        kw["ledger_posting"] = [] if ledger == "__bawaan__" else ledger
    if delegasi != "__tanpa__":
        buat = getattr(G, "buat_delegasi", None)
        kw["delegasi"] = buat(g) if (delegasi == "__bawaan__" and buat) else (None if delegasi == "__bawaan__" else delegasi)
    if brief_sha != "__tanpa__":
        kw["brief_sha256"] = "c" * 64 if brief_sha == "__bawaan__" else brief_sha
    try:
        kw.setdefault("sekarang", datetime.datetime(2026, 12, 30, 9, 0,
                      tzinfo=datetime.timezone(datetime.timedelta(hours=7))))
        return G.verdict(G.cek_gerbang(g, sha, cap, pr, qc=qc_ok() if qc == "__bawaan__" else qc,
                                       platform=platform, rules=rules, **kw))
    except TypeError:
        return "ERROR"

def main():
    expect("gerbang lengkap -> LOLOS", vonis(gerbang_ok()), "LOLOS")
    g = gerbang_ok(); g["butir"]["1"]["bukti"] = ""
    expect("bukti kosong -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["butir"]["3"]["vonis"] = "tahan"
    expect("butir tahan -> TAHAN", vonis(g), "TAHAN")
    expect("caption beda satu karakter -> TAHAN", vonis(gerbang_ok(), cap=CAP + "!"), "TAHAN")
    expect("sha256 beda -> TAHAN", vonis(gerbang_ok(), sha="b" * 64), "TAHAN")
    g = gerbang_ok(); g["kanal"]["audio"] = {"vonis": "belum_dinilai"}
    expect("kanal belum_dinilai -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["kanal"]["visual"]["skor"] = 55
    expect("kanal skor <60 -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["caption"] = CAP + " #fyp"; 
    expect("hashtag #fyp -> TAHAN", vonis(g, cap=g["caption"]), "TAHAN")
    g = gerbang_ok(); g["caption"] = "Singkat #TheWeeknd #fayewong"
    expect("hashtag <4 -> TAHAN", vonis(g, cap=g["caption"]), "TAHAN")
    g = gerbang_ok(); g["hashtag_wajib"] = ["#WajibBrief"]
    expect("hashtag wajib brief hilang -> TAHAN", vonis(g), "TAHAN")
    expect("ffprobe tidak cocok file -> TAHAN", vonis(gerbang_ok(), probe=dict(PROBE, lebar=720)), "TAHAN")
    g = gerbang_ok(); g["ffprobe"] = {"lebar": 1080, "tinggi": 1920}
    expect("angka ffprobe butir 4 tidak lengkap -> TAHAN", vonis(g), "TAHAN")
    # T6: profil encode ig_tinggi + ambang bitrate gerbang
    import render
    ig = render.encode_args({"encode": {"profil": "ig_tinggi"}})
    expect("T6 profil ig_tinggi CRF18 slow maxrate12M", ("-crf" in ig and ig[ig.index("-crf") + 1] == "18"
           and ig[ig.index("-preset") + 1] == "slow" and ig[ig.index("-maxrate") + 1] == "12M"), True)
    bawaan = render.encode_args({})
    expect("T6 bawaan tidak berubah 3200k veryfast", (bawaan[bawaan.index("-b:v") + 1], bawaan[bawaan.index("-preset") + 1]), ("3200k", "veryfast"))
    g = gerbang_ok(); g["bitrate_min_kbps"] = 6000; g["ffprobe"]["bitrate_kbps"] = 3200
    expect("T6 bitrate di bawah ambang IG -> TAHAN", vonis(g, probe=dict(PROBE, bitrate_kbps=3200)), "TAHAN")

    # N2 langkah 2 (lanjutan 29 Des): formulir tidak menilai dirinya sendiri.
    for bukti in ("sudah dicek", "sesuai brief", "ok aman beres sekali"):
        g = gerbang_ok(); g["butir"]["1"]["bukti"] = bukti
        expect(f"NEGATIF N2 bukti klaim {bukti!r} -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["butir"]["1"]["bukti"] = 'caption persis "Hong Kong live moment" ditempel'
    expect("N2 bukti kutipan teks -> LOLOS", vonis(g), "LOLOS")
    q = qc_ok(); q["cek"][1]["status"] = "PENDING"
    expect("NEGATIF N2 formulir kanal lolos 72 tetapi QC kanal_lengkap PENDING -> TAHAN", vonis(gerbang_ok(), qc=q), "TAHAN")
    q = {"video_sha256": SHA, "cek": [{"id": "format", "status": "PASS", "detail": "ok", "bukti": {}}]}
    expect("NEGATIF N2 laporan QC tanpa cek kanal -> TAHAN", vonis(gerbang_ok(), qc=q), "TAHAN")
    expect("NEGATIF N2 tanpa laporan QC -> TAHAN", vonis(gerbang_ok(), qc=None), "TAHAN")
    q = qc_ok(); q["cek"][1]["bukti"]["vektor"]["naskah"] = "tidak_berlaku"; q["cek"][2]["bukti"]["vektor"]["naskah"] = "tidak_berlaku"
    expect("NEGATIF N2 vektor kanal formulir beda dari QC -> TAHAN", vonis(gerbang_ok(), qc=q), "TAHAN")
    expect("NEGATIF N2 skor kanal formulir 72 beda dari QC 80 -> TAHAN", vonis(gerbang_ok(), qc=qc_ok(skor=80)), "TAHAN")
    g = gerbang_ok(); g["hashtag_wajib"] = []
    expect("NEGATIF N2 hashtag wajib dari caption_must aturan hilang di caption -> TAHAN",
           vonis(g, rules={"caption_must": ["#Brand"]}), "TAHAN")
    expect("NEGATIF N2 hashtag wajib dari text_must aturan hilang di caption -> TAHAN",
           vonis(g, rules={"platforms": ["tiktok", "instagram"], "text_must": ["#Brand", "@merek"]}), "TAHAN")
    expect("N2 hashtag wajib aturan ada di caption -> LOLOS",
           vonis(g, rules={"platforms": ["tiktok", "instagram"], "caption_must": ["#TheWeeknd"]}), "LOLOS")
    g = gerbang_ok(); g.pop("bitrate_min_kbps", None); g["ffprobe"]["bitrate_kbps"] = 3200
    expect("NEGATIF N2 formulir tanpa bitrate_min, IG 3200 kbps -> TAHAN (ambang kode 6000)",
           vonis(g, probe=dict(PROBE, bitrate_kbps=3200)), "TAHAN")
    g["bitrate_min_kbps"] = 3000
    expect("NEGATIF N2 formulir menurunkan ambang bitrate IG -> tetap TAHAN",
           vonis(g, probe=dict(PROBE, bitrate_kbps=3200)), "TAHAN")
    g = gerbang_ok(); g["platform"] = "tiktok"
    expect("NEGATIF N2 formulir platform tiktok dipakai untuk instagram -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g.pop("platform")
    expect("NEGATIF N2 formulir tanpa platform -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["caption"] = "Momen live? #TheWeeknd #fayewong"
    expect("N2 hashtag_jumlah_brief=2 mengalahkan hitungan 4-5 -> LOLOS",
           vonis(g, cap=g["caption"], rules={"platforms": ["tiktok", "instagram"], "hashtag_jumlah_brief": 2}), "LOLOS")
    # N4 langkah 6: baris baru di akhir berkas caption bukan beda caption.
    expect("N4 caption berkas berakhir \\n -> LOLOS", vonis(gerbang_ok(), cap=CAP + "\n"), "LOLOS")
    g = gerbang_ok(); g["caption"] = CAP + "\n"
    expect("N4 caption formulir berakhir \\n, berkas tanpa -> LOLOS", vonis(g), "LOLOS")
    expect("NEGATIF N4 caption beda spasi sebelum \\n tetap TAHAN", vonis(gerbang_ok(), cap=CAP + " \n"), "TAHAN")
    expect("NEGATIF N4 caption beda satu karakter di tengah tetap TAHAN",
           vonis(gerbang_ok(), cap=CAP.replace("voice", "voicf") + "\n"), "TAHAN")
    import taste_check as _tc
    _log = {"kanal": {k: {"vonis": "tidak_berlaku", "tidak_berlaku_alasan": "alasan cukup panjang"}
                      for k in ("naskah", "audio", "visual", "gabungan")}}
    _hasil = _tc.cek_kanal_lengkap(_log)
    expect("N2 taste_check mengeluarkan vektor+skor_kanal ke laporan QC",
           (_hasil["status"], sorted(_hasil["bukti"]["vektor"]), sorted(_hasil["bukti"]["skor_kanal"])),
           ("PASS", ["audio", "gabungan", "naskah", "visual"], ["audio", "gabungan", "naskah", "visual"]))
    # v0.34.2: nama platform dinormalkan satu fungsi bersama (huruf besar/kecil, spasi, alias).
    LOW = dict(PROBE, bitrate_kbps=3046)
    def g_low(nama):
        g = gerbang_ok(); g["platform"] = nama; g["ffprobe"] = dict(LOW); return g
    expect("v0.34.2 'Instagram' kapital + 3046 kbps -> TAHAN (ambang IG berlaku)", vonis(g_low("Instagram"), probe=LOW, platform="Instagram"), "TAHAN")
    expect("v0.34.2 alias 'reels' + 3046 kbps -> TAHAN", vonis(g_low("reels"), probe=LOW, platform="reels"), "TAHAN")
    expect("v0.34.2 '  IG  Reels ' + 3046 kbps -> TAHAN", vonis(g_low("  IG  Reels "), probe=LOW, platform="instagram"), "TAHAN")
    g = gerbang_ok(); g["platform"] = "Instagram"
    expect("v0.34.2 formulir 'Instagram' untuk --platform instagram -> LOLOS (bukan beda platform)", vonis(g, platform="instagram"), "LOLOS")
    g = gerbang_ok(); g["platform"] = "YouTube Shorts"; g["platform_demand_brief"] = ["youtube"]; g["izin_pemilik"]["platform"] = ["youtube"]; g["ffprobe"] = dict(PROBE)
    g["checklist_brief"]["butir"].append({"id": "platform_youtube", "kategori": "platform_demand", "platform": "youtube",
        "tuntutan": "post YouTube Shorts", "vonis": "lolos", "bukti": "formulir youtube ada 1 dari 1"})
    expect("v0.34.2 formulir 'YouTube Shorts' untuk --platform youtube -> LOLOS", vonis(g, platform="youtube"), "LOLOS")
    g = gerbang_ok(); g["platform"] = "tiktok"
    expect("v0.34.2 formulir tiktok untuk 'Instagram' tetap TAHAN", vonis(g, platform="Instagram"), "TAHAN")
    g = gerbang_ok(); g["platform"] = "linkedin"; g["platform_demand_brief"] = ["linkedin"]; g["izin_pemilik"]["platform"] = ["linkedin"]
    g["checklist_brief"]["butir"].append({"id": "platform_linkedin", "kategori": "platform_demand", "platform": "linkedin",
        "tuntutan": "post LinkedIn", "vonis": "lolos", "bukti": "formulir linkedin ada 1 dari 1"})
    res = G.cek_gerbang(g, SHA, CAP, PROBE, qc=qc_ok(), platform="LinkedIn",
                        sekarang=datetime.datetime(2026, 12, 30, 9, 0,
                        tzinfo=datetime.timezone(datetime.timedelta(hours=7))))
    expect("v0.34.15 platform tak dikenal -> FAIL platform_dikenal (bukan WARN)",
           any(s == "FAIL" and n == "platform_dikenal" for s, n, _ in res), True)
    expect("v0.34.2 normal_platform: kapital/spasi/alias", [G.normal_platform(x) for x in ("Instagram", " ig reels", "YT Shorts", "TikTok", "linkedin")],
           [("instagram", True), ("instagram", True), ("youtube", True), ("tiktok", True), ("linkedin", False)])
    # v0.34.2: persen di akhir teks atau sebelum spasi diterima sebagai angka bersatuan.
    expect("v0.34.2 bukti_sah '... 100%' di akhir teks -> True", G.bukti_sah("caption cocok 100%"), True)
    expect("v0.34.2 bukti_sah '98,5 % lolos' (spasi sesudah %) -> True", G.bukti_sah("audit brief 98,5 % lolos"), True)
    expect("v0.34.2 bukti_sah klaim tanpa angka tetap False", G.bukti_sah("sudah dicek semua aman"), False)
    expect("v0.34.2 bukti_sah 'pct%x' tetap butuh angka", G.bukti_sah("sesuai brief %x"), False)
    # v0.34.3: demand platform brief wajib terdaftar; batch tidak boleh tutup dengan platform hilang (IG kelupaan 29 Des).
    g = gerbang_ok(); g.pop("platform_demand_brief")
    expect("v0.34.3 formulir tanpa platform_demand_brief -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["platform_demand_brief"] = ["tiktok"]
    expect("v0.34.3 demand tidak memuat platform formulir sendiri -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok()
    expect("v0.34.3 demand formulir menyusut dari platforms aturan -> TAHAN",
           vonis(g, rules={"platforms": ["tiktok", "instagram", "youtube"]}), "TAHAN")
    expect("v0.34.3 demand cocok platforms aturan (alias) -> LOLOS",
           vonis(gerbang_ok(), rules={"platforms": ["TikTok", "IG Reels"]}), "LOLOS")
    ig = gerbang_ok(); tt = gerbang_ok(); tt["platform"] = "tiktok"
    expect("v0.34.3 kelengkapan tiktok+instagram lengkap -> LOLOS",
           G.verdict(G.cek_kelengkapan_platform([tt, ig])), "LOLOS")
    expect("v0.34.3 kelengkapan IG hilang (kasus 29 Des) -> TAHAN",
           G.verdict(G.cek_kelengkapan_platform([tt])), "TAHAN")
    expect("v0.34.3 kelengkapan formulir ganda platform sama -> TAHAN",
           G.verdict(G.cek_kelengkapan_platform([tt, tt, ig])), "TAHAN")
    yt = gerbang_ok(); yt["platform"] = "youtube"
    expect("v0.34.3 kelengkapan platform di luar demand -> TAHAN",
           G.verdict(G.cek_kelengkapan_platform([tt, ig, yt])), "TAHAN")
    ig2 = gerbang_ok(); ig2["platform_demand_brief"] = ["instagram"]
    expect("v0.34.3 kelengkapan demand beda antar formulir -> TAHAN",
           G.verdict(G.cek_kelengkapan_platform([tt, ig2])), "TAHAN")
    ig3 = gerbang_ok(); ig3["video_sha256"] = "b" * 64
    expect("v0.34.3 kelengkapan sha video beda antar formulir -> TAHAN",
           G.verdict(G.cek_kelengkapan_platform([tt, ig3])), "TAHAN")

    # v0.34.4 anti-ban + anti-lupa (IG disabled 29 Des: 9 reel burst): izin pemilik,
    # rate limit ledger, delegasi dari formulir, stop condition. Ambang [T].
    def entri(waktu, status="terposting", platform="instagram", akun="@richyclipster"):
        return {"platform": platform, "akun": akun, "waktu": waktu, "status": status}
    g = gerbang_ok(); g.pop("izin_pemilik")
    expect("v0.34.4 tanpa izin pemilik (default TAHAN) -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["izin_pemilik"]["batch"] = "batch-lain"
    expect("v0.34.4 izin batch beda -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["izin_pemilik"]["platform"] = ["tiktok"]
    expect("v0.34.4 izin tidak memuat platform formulir -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["izin_pemilik"]["nama"] = "  "
    expect("v0.34.4 izin tanpa nama pemilik -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["izin_pemilik"]["waktu"] = "2026-12-30T11:00:00+07:00"
    expect("v0.34.4 izin sesudah waktu rencana -> TAHAN", vonis(g), "TAHAN")
    expect("v0.34.4 tanpa ledger posting -> TAHAN", vonis(gerbang_ok(), ledger="__tanpa__"), "TAHAN")
    burst = [entri(f"2026-12-30T09:{45 + i * 2:02d}:00+07:00") for i in range(8)]
    expect("v0.34.4 burst 8 post/15 menit (kasus IG 29 Des) -> TAHAN", vonis(gerbang_ok(), ledger=burst), "TAHAN")
    expect("v0.34.4 jeda 10 menit dari post terakhir -> TAHAN",
           vonis(gerbang_ok(), ledger=[entri("2026-12-30T09:50:00+07:00")]), "TAHAN")
    g = gerbang_ok(); g["waktu_rencana_posting"] = "2026-12-30T10:01:00+07:00"
    expect("v0.34.4 post ketiga dalam 1 jam -> TAHAN",
           vonis(g, ledger=[entri("2026-12-30T09:02:00+07:00"), entri("2026-12-30T09:32:00+07:00")]), "TAHAN")
    # v0.34.7 (perintah pemilik 30 Des 2026): ramp akun baru dicabut, plafon
    # 5 post/hari TOTAL lintas platform/akun; jeda 30 menit + maks 2/jam +
    # stop-on-warning tetap.
    g = gerbang_ok(); g["akun"]["tanggal_dibuat"] = "2026-12-28"
    dua = [entri("2026-12-30T07:00:00+07:00"), entri("2026-12-30T08:00:00+07:00")]
    expect("v0.34.7 akun baru 2 hari sudah 2 post hari ini, post ke-3 -> LOLOS", vonis(g, ledger=dua), "LOLOS")
    empat = [entri(f"2026-12-30T0{5 + i}:00:00+07:00") for i in range(4)]
    expect("v0.34.7 akun baru sudah 4 post hari ini, post ke-5 -> LOLOS", vonis(g, ledger=empat), "LOLOS")
    lima = [entri(f"2026-12-30T0{5 + i}:00:00+07:00") for i in range(5)]
    expect("v0.34.7 sudah 5 post hari ini, post ke-6 -> TAHAN", vonis(gerbang_ok(), ledger=lima), "TAHAN")
    total_lima = [entri("2026-12-30T05:00:00+07:00"), entri("2026-12-30T06:00:00+07:00"),
                  entri("2026-12-30T07:00:00+07:00", platform="tiktok", akun="@richeez11"),
                  entri("2026-12-30T08:00:00+07:00", platform="youtube", akun="@richyclipster"),
                  entri("2026-12-30T09:00:00+07:00", platform="facebook", akun="@lain")]
    expect("v0.34.10 total 5 post hari ini lintas platform, platform formulir baru 2 -> LOLOS (5 per platform)",
           vonis(gerbang_ok(), ledger=total_lima), "LOLOS")
    expect("v0.34.7 total 4 post hari ini lintas platform/akun, post ke-5 -> LOLOS",
           vonis(gerbang_ok(), ledger=total_lima[:4]), "LOLOS")
    expect("v0.34.7 jeda tepat 30 menit tetap LOLOS",
           vonis(gerbang_ok(), ledger=[entri("2026-12-30T09:30:00+07:00")]), "LOLOS")
    # v0.34.10: maks 5/hari PER PLATFORM, total maks 10 (YouTube 5 + TikTok 5)
    sepuluh = [entri(f"2026-12-30T0{i}:00:00+07:00", platform="youtube", akun="@richyclipster") for i in range(5)] + \
              [entri(f"2026-12-30T0{i}:30:00+07:00", platform="tiktok", akun="@richeez11") for i in range(5)]
    expect("v0.34.10 total 10 post hari ini (5 YouTube + 5 TikTok) -> TAHAN",
           vonis(gerbang_ok(), ledger=sepuluh), "TAHAN")
    gt = gerbang_ok(); gt["platform"] = "tiktok"
    expect("v0.34.10 YouTube sudah 5, TikTok baru 4, post TikTok ke-5 -> LOLOS",
           vonis(gt, platform="tiktok", ledger=sepuluh[:9]), "LOLOS")
    expect("v0.34.10 TikTok sudah 5 hari ini, post TikTok ke-6 -> TAHAN",
           vonis(gt, platform="tiktok", ledger=sepuluh[5:]), "TAHAN")
    expect("v0.34.7 ledger platform/akun lain belum capai plafon -> LOLOS",
           vonis(gerbang_ok(), ledger=[entri("2026-12-30T09:50:00+07:00", platform="tiktok"),
                                        entri("2026-12-30T09:55:00+07:00", akun="@lain")]), "LOLOS")
    buat = getattr(G, "buat_delegasi", None)
    d = buat(gerbang_ok()) if buat else {}
    expect("v0.34.4 delegasi digenerate dari formulir (caption/sound/platform persis)",
           (d.get("caption"), (d.get("official_sound") or {}).get("nama"), d.get("platform"),
            d.get("platform_demand_brief")), (CAP, "Hong Kong", "instagram", ["tiktok", "instagram"]))
    for kunci, nilai in (("caption", CAP + "!"), ("platform", "tiktok")):
        dd = copy.deepcopy(d); dd[kunci] = nilai
        expect(f"v0.34.4 delegasi {kunci} beda dari formulir -> TAHAN", vonis(gerbang_ok(), delegasi=dd), "TAHAN")
    dd = copy.deepcopy(d); dd.setdefault("official_sound", {})["nama"] = "WOKE UP"
    expect("v0.34.4 delegasi sound beda (salah lagu 29 Des) -> TAHAN", vonis(gerbang_ok(), delegasi=dd), "TAHAN")
    expect("v0.34.4 tanpa delegasi -> TAHAN", vonis(gerbang_ok(), delegasi="__tanpa__"), "TAHAN")
    g = gerbang_ok(); g.pop("official_sound")
    expect("v0.34.4 formulir tanpa official_sound -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["official_sound"]["mode"] = "bebas"
    expect("v0.34.4 mode official sound tidak dikenal -> TAHAN", vonis(g), "TAHAN")
    for st in ("processing_gagal", "review", "captcha", "suspended", "disabled"):
        expect(f"v0.34.4 peringatan {st} sesudah izin -> batch berhenti TAHAN",
               vonis(gerbang_ok(), ledger=[entri("2026-12-30T09:00:00+07:00", status=st)]), "TAHAN")
    expect("v0.34.4 peringatan sebelum izin baru pemilik -> LOLOS",
           vonis(gerbang_ok(), ledger=[entri("2026-12-30T07:00:00+07:00", status="captcha")]), "LOLOS")
    tt = gerbang_ok(); tt["platform"] = "tiktok"; ig = gerbang_ok()
    ig["izin_pemilik"] = dict(ig["izin_pemilik"], batch="batch-lain"); ig["batch_id"] = "batch-lain"
    expect("v0.34.4 kelengkapan izin/batch beda antar formulir -> TAHAN",
           G.verdict(G.cek_kelengkapan_platform([tt, ig])), "TAHAN")

    # v0.34.5 checklist brief mendetail wajib: brief tersimpan + butir per kategori,
    # platform demand satu-satu, audit bukti per butir, kosong = TAHAN.
    g = gerbang_ok(); g.pop("checklist_brief")
    expect("v0.34.5 tanpa checklist brief -> TAHAN", vonis(g), "TAHAN")
    expect("v0.34.5 brief lengkap tidak diberikan untuk dicocokkan sha -> TAHAN",
           vonis(gerbang_ok(), brief_sha="__tanpa__"), "TAHAN")
    expect("v0.34.5 sha brief beda dari checklist -> TAHAN", vonis(gerbang_ok(), brief_sha="d" * 64), "TAHAN")
    for kat in ("lane", "durasi", "sumber", "teks", "official_sound", "caption_hashtag_tag",
                "geo_engagement", "larangan", "submit"):
        g = gerbang_ok()
        g["checklist_brief"]["butir"] = [b for b in g["checklist_brief"]["butir"] if b["kategori"] != kat]
        expect(f"v0.34.5 checklist tanpa kategori {kat} -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok()
    g["checklist_brief"]["butir"] = [b for b in g["checklist_brief"]["butir"] if b.get("platform") != "instagram"]
    expect("v0.34.5 platform demand instagram tanpa butir sendiri -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["platform_demand_brief"] = ["tiktok", "instagram", "youtube", "facebook"]
    g["izin_pemilik"]["platform"] = ["tiktok", "instagram", "youtube", "facebook"]
    expect("v0.34.5 demand youtube+facebook tanpa butir platform -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["checklist_brief"]["butir"][2]["vonis"] = "tahan"
    expect("v0.34.5 butir checklist tahan -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["checklist_brief"]["butir"][2]["bukti"] = "sudah dicek"
    expect("v0.34.5 butir checklist bukti klaim -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["checklist_brief"]["butir"][2]["tuntutan"] = ""
    expect("v0.34.5 butir checklist tanpa tuntutan brief -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["checklist_brief"]["brief_path"] = ""
    expect("v0.34.5 brief lengkap tanpa path tersimpan workspace -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok()
    for b in g["checklist_brief"]["butir"]:
        if b["kategori"] == "geo_engagement":
            b.update(vonis="tidak_berlaku", bukti="", tidak_berlaku_alasan="brief tidak mensyaratkan geo")
    expect("v0.34.5 butir tidak_berlaku beralasan -> LOLOS", vonis(g), "LOLOS")
    d = G.buat_delegasi(gerbang_ok()) if getattr(G, "buat_delegasi", None) else {}
    expect("v0.34.5 delegasi memuat checklist brief + path/sha brief",
           ((d.get("checklist_brief") or {}).get("brief_path"),
            len((d.get("checklist_brief") or {}).get("butir") or [])), ("produksi/uji/brief-lengkap.md", 12))
    dd = copy.deepcopy(d); dd["checklist_brief"]["butir"] = dd["checklist_brief"]["butir"][:3]
    expect("v0.34.5 delegasi checklist menyusut dari formulir -> TAHAN", vonis(gerbang_ok(), delegasi=dd), "TAHAN")
    tt = gerbang_ok(); tt["platform"] = "tiktok"; ig = gerbang_ok()
    ig["checklist_brief"] = copy.deepcopy(ig["checklist_brief"]); ig["checklist_brief"]["brief_sha256"] = "d" * 64
    expect("v0.34.5 kelengkapan sha brief beda antar formulir -> TAHAN",
           G.verdict(G.cek_kelengkapan_platform([tt, ig])), "TAHAN")
    # v0.34.14 owner-skip Meta: demand brief tetap utuh, platform Meta yang
    # diskip pemilik dicatat eksplisit dan tidak menuntut formulir/link;
    # posting Meta hanya bila pemilik membuka Meta secara eksplisit.
    g = gerbang_ok(); g.pop("meta_dibuka_pemilik")
    expect("v0.34.14 posting Instagram tanpa Meta dibuka pemilik -> TAHAN", vonis(g), "TAHAN")
    def tt_owner_skip():
        g = gerbang_ok(); g["platform"] = "tiktok"; g.pop("meta_dibuka_pemilik")
        g["owner_skip_platform"] = [{"platform": "instagram", "nama": "Skipper",
            "waktu": "2026-12-29T20:00:00+07:00", "alasan": "skip campaign Meta",
            "kutipan": "Yaudah skip campaign dari meta"}]
        for b in g["checklist_brief"]["butir"]:
            if b.get("platform") == "instagram":
                b.update(vonis="tidak_berlaku", bukti="",
                         tidak_berlaku_alasan="owner-skip Meta oleh Skipper 2026-12-29")
        return g
    expect("v0.34.14 TikTok lolos, Instagram owner-skip tercatat -> LOLOS",
           vonis(tt_owner_skip(), platform="tiktok"), "LOLOS")
    expect("v0.34.14 kelengkapan demand TikTok+IG, IG owner-skip -> LOLOS tanpa formulir IG",
           G.verdict(G.cek_kelengkapan_platform([tt_owner_skip()])), "LOLOS")
    g = tt_owner_skip(); g["owner_skip_platform"][0].pop("nama")
    expect("v0.34.14 owner-skip tanpa nama pemilik -> TAHAN", vonis(g, platform="tiktok"), "TAHAN")
    g = tt_owner_skip(); g["owner_skip_platform"] = [dict(g["owner_skip_platform"][0], platform="youtube")]
    expect("v0.34.14 owner-skip platform non-Meta -> TAHAN", vonis(g, platform="tiktok"), "TAHAN")
    g = tt_owner_skip()
    for b in g["checklist_brief"]["butir"]:
        if b.get("platform") == "instagram":
            b.update(vonis="lolos", bukti="formulir instagram ada 2 dari 2")
    expect("v0.34.14 checklist IG lolos padahal owner-skip -> TAHAN", vonis(g, platform="tiktok"), "TAHAN")
    ig = gerbang_ok()
    expect("v0.34.14 kelengkapan formulir IG hadir padahal owner-skip -> TAHAN",
           G.verdict(G.cek_kelengkapan_platform([tt_owner_skip(), ig])), "TAHAN")
    d = G.buat_delegasi(tt_owner_skip())
    expect("v0.34.14 delegasi memuat owner-skip Instagram",
           [x.get("platform") for x in d.get("owner_skip_platform") or []], ["instagram"])
    dd = copy.deepcopy(d); dd["owner_skip_platform"] = []
    expect("v0.34.14 delegasi owner-skip menyusut dari formulir -> TAHAN",
           vonis(tt_owner_skip(), platform="tiktok", delegasi=dd), "TAHAN")
    # v0.34.15 deep review: celah gerbang ditutup mesin
    def entri(waktu, platform="instagram", akun="@richyclipster", status="terposting"):
        return {"platform": platform, "akun": akun, "waktu": waktu, "status": status}
    expect("v0.34.15 status ledger tak dikenal -> TAHAN",
           vonis(gerbang_ok(), ledger=[entri("2026-12-30T09:55:00+07:00", status="posted")]), "TAHAN")
    expect("v0.34.15 handle ledger tanpa @ tetap terhitung jeda -> TAHAN",
           vonis(gerbang_ok(), ledger=[entri("2026-12-30T09:55:00+07:00", akun="richyclipster")]), "TAHAN")
    expect("v0.34.15 peringatan platform lain sesudah izin menghentikan batch -> TAHAN",
           vonis(gerbang_ok(), ledger=[entri("2026-12-30T09:00:00+07:00", platform="tiktok", status="suspended")]), "TAHAN")
    g = gerbang_ok(); g["waktu_rencana_posting"] = "2026-12-28T10:00:00+07:00"
    expect("v0.34.15 rencana lampau -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["izin_pemilik"].pop("kutipan")
    expect("v0.34.15 izin tanpa kutipan -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["izin_pemilik"]["nama"] = "BukanPemilik"
    expect("v0.34.15 izin nama bukan pemilik sah -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["platform"] = "x"; g["platform_demand_brief"] = ["x"]; g["izin_pemilik"]["platform"] = ["x"]
    g["checklist_brief"]["butir"].append({"id": "platform_x", "kategori": "platform_demand", "platform": "x",
        "tuntutan": "post X", "vonis": "lolos", "bukti": "formulir x ada 1 dari 1"})
    expect("v0.34.15 posting X owner-skip -> TAHAN", vonis(g, platform="x"), "TAHAN")
    q = qc_ok(); q["video_sha256"] = "b" * 64
    expect("v0.34.15 QC sha file lain -> TAHAN", vonis(gerbang_ok(), qc=q), "TAHAN")
    q = qc_ok(); q["cek"].append({"id": "format", "status": "FAIL"})
    expect("v0.34.15 QC cek ganda/FAIL lain -> TAHAN", vonis(gerbang_ok(), qc=q), "TAHAN")
    g = gerbang_ok(); g["kanal"]["visual"] = {"vonis": "tidak_berlaku", "tidak_berlaku_alasan": "alasan panjang sekali"}
    expect("v0.34.15 kanal visual tidak_berlaku -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["kanal"]["audio"]["skor"] = 999
    expect("v0.34.15 skor kanal >100 -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok()
    for b in g["checklist_brief"]["butir"]:
        if b["kategori"] == "lane":
            b.update(vonis="tidak_berlaku", bukti="", tidak_berlaku_alasan="alasan panjang sekali")
    expect("v0.34.15 checklist lane tidak_berlaku -> TAHAN", vonis(g), "TAHAN")
    d = G.buat_delegasi(gerbang_ok()); d["instruksi"] = "POST BURST KE MANA SAJA"
    expect("v0.34.15 delegasi instruksi diubah -> TAHAN", vonis(gerbang_ok(), delegasi=d), "TAHAN")
    g = gerbang_ok(); g["caption"] = CAP + " #HongKong"
    expect("v0.34.15 hashtag ganda -> TAHAN", vonis(g, cap=g["caption"]), "TAHAN")
    g = gerbang_ok(); g["caption"] = "Momen live — suara mana? #TheWeeknd #fayewong #fyp2026 #LivePerformance"
    expect("v0.34.15 varian #fyp2026 -> TAHAN", vonis(g, cap=g["caption"]), "TAHAN")
    rules_geo = {"platforms": ["tiktok", "instagram"], "geo": {"negara": ["US"], "min_persen": 40}}
    expect("v0.34.15 rules geo tanpa geo_target -> TAHAN", vonis(gerbang_ok(), rules=rules_geo), "TAHAN")
    g = gerbang_ok(); g["caption"] = "Hong Kong live — which voice? #TheWeeknd #fayewong #usa #LivePerformance"
    g["geo_target"] = {"negara": "US", "hashtag_lokal": ["#usa"], "jendela_wib": ["09:00", "11:00"]}
    expect("v0.34.15 geo hashtag lokal + jendela WIB cocok -> LOLOS",
           vonis(g, cap=g["caption"], rules=rules_geo), "LOLOS")
    g["geo_target"]["jendela_wib"] = ["20:00", "22:00"]
    expect("v0.34.15 rencana di luar jendela geo -> TAHAN",
           vonis(g, cap=g["caption"], rules=rules_geo), "TAHAN")
    tt = gerbang_ok(); tt["platform"] = "tiktok"; tt.pop("link_posting")
    expect("v0.34.15 kelengkapan tanpa link terposting -> TAHAN",
           G.verdict(G.cek_kelengkapan_platform([tt, gerbang_ok()])), "TAHAN")

    # v0.34.18 cover/thumbnail WAJIB posting (perintah pemilik 31 Des 2026)
    g = gerbang_ok(); g.pop("cover_thumbnail")
    expect("v0.34.18 tanpa cover_thumbnail -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["platform"] = "tiktok"; g.pop("cover_thumbnail")
    expect("v0.34.18 TikTok tanpa cover -> TAHAN", vonis(g, platform="tiktok"), "TAHAN")
    g = gerbang_ok(); g["platform"] = "youtube"; g["platform_demand_brief"] = ["youtube"]
    g["izin_pemilik"]["platform"] = ["youtube"]; g.pop("cover_thumbnail")
    g["checklist_brief"]["butir"].append({"id": "platform_youtube", "kategori": "platform_demand",
        "platform": "youtube", "tuntutan": "post YouTube", "vonis": "lolos",
        "bukti": "formulir youtube ada 1 dari 1"})
    expect("v0.34.18 YouTube tanpa cover -> TAHAN", vonis(g, platform="youtube"), "TAHAN")
    g = gerbang_ok(); g["cover_thumbnail"]["detik_frame"] = 18.0
    expect("v0.34.18 frame cover = payoff (bocor) -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["cover_thumbnail"]["teks_cover"] = "Satu"
    expect("v0.34.18 teks cover 1 kata -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["cover_thumbnail"]["teks_cover"] = "Lima kata di cover ini"
    expect("v0.34.18 teks cover 5 kata -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["cover_thumbnail"]["teks_cover"] = "What the fuck?"
    expect("v0.34.18 kata kasar kuat di cover -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["cover_thumbnail"]["curiosity_gap"] = "hasilnya sudah jelas"
    expect("v0.34.18 curiosity gap bukan pertanyaan terbuka -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["cover_thumbnail"]["bukti_kontras"] = "kontrasnya bagus sekali"
    expect("v0.34.18 bukti kontras tanpa rasio -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["cover_thumbnail"]["bukti_kontras"] = "teks abu di latar ramai 2,1:1"
    expect("v0.34.18 kontras cover <4,5:1 -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["cover_thumbnail"]["kotak_teks_y_px"] = [1500, 1800]
    expect("v0.34.18 teks cover di luar band tengah 3:4 -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["cover_thumbnail"]["subjek"] = ""
    expect("v0.34.18 subjek cover kosong -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok()
    g["checklist_brief"]["butir"] = [b for b in g["checklist_brief"]["butir"]
                                     if b["kategori"] != "cover_thumbnail"]
    expect("v0.34.18 checklist tanpa kategori cover_thumbnail -> TAHAN", vonis(g), "TAHAN")
    d = G.buat_delegasi(gerbang_ok())
    expect("v0.34.18 delegasi memuat cover_thumbnail + instruksi memilih",
           ((d.get("cover_thumbnail") or {}).get("teks_cover"),
            "Cover/thumbnail WAJIB dipilih" in d.get("instruksi", "")),
           ("Suara siapa menang?", True))
    dd = copy.deepcopy(d); dd["cover_thumbnail"]["detik_frame"] = 99.0
    expect("v0.34.18 delegasi cover beda dari formulir -> TAHAN",
           vonis(gerbang_ok(), delegasi=dd), "TAHAN")
    tt = gerbang_ok(); tt["platform"] = "tiktok"; tt.pop("cover_thumbnail")
    expect("v0.34.18 kelengkapan formulir TikTok tanpa cover -> TAHAN",
           G.verdict(G.cek_kelengkapan_platform([tt, gerbang_ok()])), "TAHAN")

    # v0.34.21 seleksi knowledge -> gerbang mesin
    g = gerbang_ok(); g.pop("knowledge_terpilih")
    expect("v0.34.21 tanpa knowledge_terpilih -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["jangkar_keakraban"]["detik"] = 2.5
    expect("v0.34.21 jangkar lewat 1 dtk -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["twist_paruh_akhir"]["detik"] = 3.0
    expect("v0.34.21 twist di pembuka -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["cta_akhir"] = {}
    expect("v0.34.21 tanpa CTA akhir -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["cta_akhir"]["teks"] = "Like this if you agree"
    expect("v0.34.21 CTA minta like -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["rehook_detik"] = None
    expect("v0.34.21 klip >25 dtk tanpa re-hook -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["varian_loop"] = True
    expect("v0.34.21 loop klip 34,5 dtk -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["cek_kejenuhan"]["jumlah_klip_sama"] = 5
    expect("v0.34.21 momen jenuh >=3 tanpa sudut baru -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["part2"] = {"is_part2": True, "kelipatan_median_part1": 0.4}
    expect("v0.34.21 Part 2 dari Part 1 lemah -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["teks_layar"]["mode_subtitle"] = "karaoke_brief"
    expect("v0.34.21 karaoke tanpa tuntutan brief -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["teks_layar"]["offset_subtitle_ms"] = -400
    expect("v0.34.21 offset subtitle -400 ms -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["teks_layar"]["subtitle_center_x_px"] = 430
    expect("v0.34.21 subtitle tidak center -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["teks_layar"]["subtitle_baseline_y_px"] = 1700
    expect("v0.34.21 subtitle di zona UI bawah -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["audio_bahasa"] = {"musik_latar": "berlirik",
        "vo_di_atas_lirik": True, "ada_vo_atau_dialog": True}
    expect("v0.34.21 VO di atas lirik -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["submit"]["rencana_menit_sesudah_posting"] = 240
    expect("v0.34.21 rencana submit lewat jendela 30 menit -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["caption"] = "Hong Kong live moment #TheWeeknd #fayewong #HongKong #LivePerformance"
    expect("v0.34.21 caption tanpa pertanyaan/prompt -> TAHAN", vonis(g, cap=g["caption"]), "TAHAN")
    g = gerbang_ok(); g["caption"] = CAP + " like this"
    expect("v0.34.21 caption minta like -> TAHAN", vonis(g, cap=g["caption"]), "TAHAN")
    g = gerbang_ok(); g["caption"] = "What the fuck is this? #TheWeeknd #fayewong #HongKong #LivePerformance"
    expect("v0.34.21 kata kasar kuat di caption -> TAHAN", vonis(g, cap=g["caption"]), "TAHAN")
    d = G.buat_delegasi(gerbang_ok())
    expect("v0.34.21 delegasi memuat knowledge + instruksi submit jendela",
           ((d.get("knowledge_terpilih") or {}).get("submit", {}).get("jendela_menit"),
            "SUBMIT link ke campaign di dalam jendela" in d.get("instruksi", "")), (30, True))
    tt = gerbang_ok(); tt["platform"] = "tiktok"; tt.pop("knowledge_terpilih")
    expect("v0.34.21 kelengkapan tanpa knowledge -> TAHAN",
           G.verdict(G.cek_kelengkapan_platform([tt, gerbang_ok()])), "TAHAN")

    # v0.34.23 ronde 1 Jan 01:56 + 07:56 seleksi gerbang
    g = gerbang_ok(); g["knowledge_terpilih"]["penanda_orang"] = g["knowledge_terpilih"]["penanda_orang"][:1]
    expect("v0.34.23 penanda orang <2 -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["kata_ganti"] = {"tujuan": "i_share", "teks": "would you climb?"}
    expect("v0.34.23 kata ganti tujuan/teks beda -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["tatapan"] = {"jenis_campaign": "edukasi_aplikasi_fintech",
        "arah": "tidak_langsung", "wajah_sangat_dekat_mengancam": False, "bukti": "tatapan samping 0:02"}
    expect("v0.34.23 tatapan edukasi tidak langsung -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["reaksi_terdengar"]["laugh_track_stok"] = True
    expect("v0.34.23 laugh track stok -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["arousal"] = {"emosi": "sedih_relaks", "bukti": "lagu sedih 0:10"}
    expect("v0.34.23 sedih tanpa ekspektasi likes/save -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["frame0_objek"]["jumlah_objek_bersaing"] = 3
    expect("v0.34.23 frame-0 objek bersaing -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["transkrip_buta"]["dibaca_utuh"] = False
    expect("v0.34.23 transkrip buta tidak dibaca -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["prosodi"]["register"] = "tengah_brief"
    expect("v0.34.23 prosodi tengah tanpa kunci brief -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["ekspor"]["generasi_ekspor"] = 2
    expect("v0.34.23 ekspor ulang generasi 2 -> TAHAN", vonis(g), "TAHAN")
    # v0.34.24 ronde 1 Jan 13:56 peristiwa mengalahkan pembicara
    g = gerbang_ok(); g["knowledge_terpilih"]["beban_ucapan"] = {"karakter_ucapan": 180, "bukti": "VO penuh 180 karakter"}
    expect("v0.34.24 VO penuh tanpa alasan -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["subjek_perbuatan"] = {"jenis": "layar_tanpa_orang", "bukti": "slideshow statis 0:00"}
    expect("v0.34.24 slideshow tanpa tuntutan brief -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["jeda_payoff"] = {"mode": "jeda_terencana", "detik_mulai": 19.9,
        "durasi_detik": 0.8, "room_tone": False, "hening_digital": True, "detik_payoff": 20.0, "bukti": "hening digital 0:19,9"}
    expect("v0.34.24 hening digital bukan jeda terencana -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["zoom_isi"] = {"isi": "aksi_bukti", "arah": "zoom_out", "bukti": "zoom-out aksi 0:15"}
    expect("v0.34.24 zoom melawan isi -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["puncak_akhir"]["akhir_jenis"] = "ekor_logo"
    expect("v0.34.24 akhir ekor logo -> TAHAN", vonis(g), "TAHAN")
    # v0.34.25 ronde 1 Jan 19:56 taruhan terukur bergerak
    g = gerbang_ok(); g["knowledge_terpilih"].pop("taruhan_terukur")
    expect("v0.34.25 tanpa taruhan_terukur -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["taruhan_terukur"]["angka_karangan"] = True
    expect("v0.34.25 angka karangan -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); tt=g["knowledge_terpilih"]["taruhan_terukur"]; tt["jenis"]="timer_nyata"; tt["timer_palsu"]=True
    expect("v0.34.25 timer palsu -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["taruhan_terukur"]["perubahan"] = []
    expect("v0.34.25 taruhan diam tanpa perubahan -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["taruhan_terukur"]["detik_reveal"] = 0.5
    expect("v0.34.25 reveal sebelum taruhan tampil -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["taruhan_terukur"]["minta_skor_komentar"] = True
    expect("v0.34.25 tebakan minta skor komentar -> TAHAN", vonis(g), "TAHAN")
    # v0.34.26 ronde 2 Jan 01:56 klip sensorik
    g = gerbang_ok(); g["knowledge_terpilih"].pop("sensorik")
    expect("v0.34.26 tanpa sensorik -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["sensorik"]["klaim_besar"] = True
    expect("v0.34.26 klaim besar sensorik -> TAHAN", vonis(g), "TAHAN")
    sn_ok = {"mode": "ada_sensorik", "klaim_besar": False, "bunyi_jenis": "pecah",
             "detik_bunyi": 0.0, "bukti_bunyi": "bunyi pecah balon 0:00",
             "frame0_jenis": "tekstur_closeup", "bukti_frame0": "close-up balon 0:00",
             "hook_teks_jenis": "janji_proses", "bukti_hook_teks": "watch it fill",
             "proses_selesai_jenis": "pecah_terakhir", "detik_proses_selesai": 20.0,
             "bukti_proses_selesai": "balon terakhir pecah 0:20",
             "bunyi_mulut_hook": False, "musik_latar_mode": "dimatikan",
             "bukti_musik_latar": "tanpa musik latar"}
    g = gerbang_ok(); s=dict(sn_ok); s["proses_selesai_jenis"]="pegang_putar"; g["knowledge_terpilih"]["sensorik"]=s
    expect("v0.34.26 sensorik tanpa proses selesai -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); s=dict(sn_ok); s["bunyi_mulut_hook"]=True; g["knowledge_terpilih"]["sensorik"]=s
    expect("v0.34.26 bunyi mulut hook tanpa alasan -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); s=dict(sn_ok); s["detik_bunyi"]=5.0; g["knowledge_terpilih"]["sensorik"]=s
    expect("v0.34.26 bunyi khas telat -> TAHAN", vonis(g), "TAHAN")
    # v0.34.27 ronde 2 Jan 07:56 humor
    g = gerbang_ok(); g["knowledge_terpilih"].pop("humor")
    expect("v0.34.27 tanpa humor -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["humor"]["laugh_track_buatan"] = True
    expect("v0.34.27 laugh track buatan -> TAHAN", vonis(g), "TAHAN")
    hm_ok = {"mode": "ada_humor", "laugh_track_buatan": False,
             "banner_bocorkan_punchline": False, "jenis": "fisik",
             "bukti_jenis": "tari minimarket 0:02", "bahasa_akun_sama_sumber": True,
             "norma_dilanggar": "menari di depan kasir", "alasan_aman": "tidak ada korban",
             "tawa_asli_mode": "dipertahankan", "bukti_tawa_asli": "kasir tertawa 0:18-0:21",
             "detik_punchline": 18.0, "detik_tawa_selesai": 21.0,
             "timing_diutak_atik": False, "produk_mode": "bukan_produk",
             "bukti_produk_mode": "klip film, humor produknya"}
    g = gerbang_ok(); h=dict(hm_ok); h["banner_bocorkan_punchline"]=True; g["knowledge_terpilih"]["humor"]=h
    expect("v0.34.27 banner bocorkan punchline -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); h=dict(hm_ok); h["jenis"]="kata"; h["bahasa_akun_sama_sumber"]=False; g["knowledge_terpilih"]["humor"]=h
    expect("v0.34.27 humor kata lintas bahasa -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); h=dict(hm_ok); h["detik_tawa_selesai"]=17.0; g["knowledge_terpilih"]["humor"]=h
    expect("v0.34.27 tawa dipotong sebelum punchline -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); h=dict(hm_ok); h["produk_mode"]="tempelan"; g["knowledge_terpilih"]["humor"]=h
    expect("v0.34.27 humor tempelan produk -> TAHAN", vonis(g), "TAHAN")
    # v0.34.28 ronde 2 Jan 13:56 ketegangan
    g = gerbang_ok(); g["knowledge_terpilih"].pop("ketegangan")
    expect("v0.34.28 tanpa ketegangan -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["knowledge_terpilih"]["ketegangan"]["infrasound_buatan"] = True
    expect("v0.34.28 infrasound buatan -> TAHAN", vonis(g), "TAHAN")
    tg_ok = {"mode": "ada_ketegangan", "infrasound_buatan": False,
             "banner_penjelas_adegan": False, "dampak_grafis_jualan": False,
             "detik_masa_menunggu_mulai": 0.0, "detik_payoff": 14.0,
             "bukti_masa_menunggu": "senter ruang gelap 0:00-0:14",
             "frame0_jenis": "wajah_takut_tatapan_keluar", "bukti_frame0": "tatapan keluar 0:00",
             "teks_mode": "dilema_personal", "bukti_teks_mode": "imagine your phone 3:07",
             "audio_mode": "lingkungan_ke_hening", "bukti_audio_mode": "room tone menipis 0:12"}
    g = gerbang_ok(); t=dict(tg_ok); t["banner_penjelas_adegan"]=True; g["knowledge_terpilih"]["ketegangan"]=t
    expect("v0.34.28 banner penjelas adegan -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); t=dict(tg_ok); t["detik_payoff"]=1.0; g["knowledge_terpilih"]["ketegangan"]=t
    expect("v0.34.28 payoff tanpa masa menunggu -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); t=dict(tg_ok); t["frame0_jenis"]="monster_penuh_frame"; g["knowledge_terpilih"]["ketegangan"]=t
    expect("v0.34.28 ancaman penuh frame-0 -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); t=dict(tg_ok); t["dampak_grafis_jualan"]=True; g["knowledge_terpilih"]["ketegangan"]=t
    expect("v0.34.28 dampak grafis jualan -> TAHAN", vonis(g), "TAHAN")
    print("\nSEMUA PASS" if not FAILS else f"\n{len(FAILS)} GAGAL: {FAILS}")
    return 1 if FAILS else 0

if __name__ == "__main__":
    sys.exit(main())
