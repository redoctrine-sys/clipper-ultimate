# Changelog scripts/

Perubahan script produksi. Naik: [changelog root](../changelog.md) · Folder: [README](README.md)

## v0.34.28 — 2 Jan 2027

- `campaign/posting_gate.py`: gerbang `knowledge_terpilih` diperluas v0.34.28 — `ketegangan` mode ada/tanpa beralasan, infrasound buatan + banner penjelas + dampak grafis ditolak, masa menunggu berdetik, frame-0, teks kutub, audio lingkungan ke hening.

## v0.34.27 — 2 Jan 2027

- `campaign/posting_gate.py`: gerbang `knowledge_terpilih` diperluas v0.34.27 — `humor` mode ada/tanpa beralasan, laugh track buatan + banner bocor punchline ditolak, jenis + bahasa akun, benign violation ber-bukti, tawa asli berdetik, timing tidak diutak-atik, mode produk.

## v0.34.26 — 2 Jan 2027

- `campaign/posting_gate.py`: gerbang `knowledge_terpilih` diperluas v0.34.26 — `sensorik` mode ada/tanpa beralasan, bunyi khas dinamai ≤1 dtk, frame-0 tekstur close-up/tangan bergerak, hook janji proses/nama tekstur, klaim besar ditolak, proses selesai terlihat di klip sama, bunyi mulut hook hanya niche makanan sadar, musik latar mode tercatat.

## v0.34.25 — 1 Jan 2027

- `campaign/posting_gate.py`: gerbang `knowledge_terpilih` diperluas v0.34.25 — `taruhan_terukur` mode ada/tanpa beralasan, angka asli bersumber footage/brief/layar, tampil ≤3 dtk, perubahan berdetik + anak tangga tengah klip >15 dtk, reveal klip sama, angka karangan/timer palsu ditolak, penanda bunyi perubahan. Timer/progress-bar tidak digerbang sebagai hukum retensi.

## v0.34.24 — 1 Jan 2027

- `campaign/posting_gate.py`: gerbang `knowledge_terpilih` diperluas v0.34.24 — beban ucapan terhitung (≥40 wajib alasan brief/dialog), subjek perbuatan (bicara kamera/layar tanpa orang hanya tuntutan brief), jeda terencana 0,5–1 dtk room tone sebelum payoff atau masuk build official sound (hening digital ditolak), zoom mengikuti isi, puncak berdetik + akhir puncak/reaksi di 2 dtk terakhir (ekor logo/penjelasan ditolak). Posisi puncak 70–80% tidak digerbang.

## v0.34.23 — 1 Jan 2027

- `campaign/posting_gate.py`: gerbang `knowledge_terpilih` diperluas v0.34.23 — penanda orang ≥2 jenis ber-bukti, kata ganti you/I sesuai tujuan, tatapan per jenis campaign (dekat-mengancam hanya horor), reaksi terdengar berdetik + laugh track stok ditolak, arousal + detik_dibayar (sedih wajib ekspektasi likes/save), frame-0 satu objek bersaing + produk wajah kecil saat bukti, transkrip buta + entitas spesifik + frasa template terhitung, register prosodi ujung U (tengah hanya kunci brief) + lapisan kasar konstan ditolak, ekspor generasi 1 + bitrate tercatat + rencana cek versi sajian. Pengecualian hanya larangan eksplisit brief.

## v0.34.22 — 31 Des 2026

- `render-qc/taste_check.py`: `marker_penunjuk` dikenal daftar `TEKNIK` (catatan decision log tidak lagi WARN tidak dikenal) dan masuk `TEKNIK_EFEK` — brief melarang efek tambahan = FAIL bila dipakai, sama seperti speed_ramp/freeze_frame.

## v0.34.21 — 31 Des 2026

- `campaign/posting_gate.py`: seleksi knowledge jadi gerbang mesin fail-closed field `knowledge_terpilih` — jangkar keakraban ≤1 dtk, twist paruh akhir, CTA akhir eksplisit (minta like/comment bait ditolak), re-hook 12–20 dtk klip >25 dtk, loop hanya ≤15 dtk, cek kejenuhan ≥3 wajib sudut baru, Part 2 hanya Part 1 ≥2× median, teks layar polos (karaoke hanya tuntutan brief) + offset subtitle |ms|≤150 + center terukur + baseline zona aman + dwell ≥1,2 dtk + kontras ≥4,5:1, satu saluran bahasa (VO di atas lirik / latar berlirik di bawah VO-dialog ditolak), submit rencana ≤ jendela papan (Content Rewards 30 menit), kesesuaian kata kasar tertulis ditolak; caption wajib pertanyaan/prompt kirim, tanpa minta like/comment bait/kata kasar kuat, hashtag maks 5. Delegasi memuat knowledge + instruksi submit dalam jendela; `--kelengkapan` menolak tanpa knowledge sah. Pengecualian hanya larangan eksplisit brief beralasan.

## v0.34.18 — 31 Des 2026

- `campaign/posting_gate.py`: cover/thumbnail WAJIB posting (perintah pemilik 31 Des 2026) — `_masalah_cover()` fail-closed per formulir TikTok/YouTube/Meta-terbuka: mode frame_dipilih/upload_cover (upload YouTube wajib bukti custom tersedia), detik_frame < detik_payoff, subjek fokus, teks_cover 2–4 kata tanpa kata kasar kuat, curiosity_gap pertanyaan terbuka, bukti_kontras rasio ≥4,5:1, kotak subjek/teks band tengah 3:4 y 240–1680, bukti berangka; kategori checklist_brief `cover_thumbnail` wajib; delegasi memuat cover persis + instruksi memilih di editor cover sebelum publish; `--kelengkapan` menolak formulir tanpa cover sah.

## v0.34.16 — 31 Des 2026

- `campaign/rekomendasi_hunter.py`: budget tak diketahui tidak lagi masuk rekomendasi berlabel/di belakang terverifikasi (perintah pemilik 31 Des 2026) — `_budget_terbukti()` wajib angka ≥$150, kosong/non-angka/bool/<$150 dikeluarkan dan dihitung `dikeluarkan_budget_tidak_diketahui` (antrean cek halaman campaign asli); `budget_sumber {url_halaman, dicek_pada, bukti}` hasil cek halaman asli divalidasi utuh dan terbawa di baris rekomendasi. `campaign_hunter.py`/`campaign_rank.py`: label/flag budget tak diketahui jadi instruksi antrean cek halaman asli, bukan izin masuk rekomendasi.

## v0.34.15 — 31 Des 2026

- Deep review v0.34.15: `posting_gate.py` status ledger tak dikenal FAIL, handle tanpa @, peringatan platform/akun mana pun menghentikan batch, rencana lewat >2 jam/>7 hari FAIL + tanggal harian WIB, izin kutipan+nama pemilik sah, platform tak dikenal/X/snapchat FAIL, delegasi utuh, QC sha/duplikat/status/skor 60-100 + visual/gabungan wajib dinilai, checklist non-geo wajib lolos, geo_target hashtag lokal+jendela WIB, kelengkapan link/status terposting + owner-skip identik + Meta dibuka; `campaign_rules_check.py` status varian FAIL, brief-audit sha brief, pengecualian nama sah/tanggal tidak masa depan, `--today` hanya uji; `brief_audit.py` evidence berangka, override waiver pemilik, kanal tidak ditutup manual; `rekomendasi_hunter.py` payout/views-to-pay per platform, budget tak diketahui di belakang terverifikasi, `--riwayat` wajib + tulis bawaan; `papan.py` bobot tak dikenal 0; `campaign_hunter.py` --platform youtube/tiktok + ambang tidak dilonggarkan.

## v0.34.14 — 31 Des 2026

- `campaign/posting_gate.py`: jalur owner-skip Meta ditegakkan mesin — `owner_skip_platform` {platform, nama, waktu, alasan/kutipan} hanya Meta, wajib subset demand + sama antar formulir, kelengkapan menghitung demand dikurangi owner-skip, butir checklist platform owner-skip wajib `tidak_berlaku` beralasan owner-skip, delegasi memuat + dicocokkan owner-skip; formulir platform Meta FAIL tanpa `meta_dibuka_pemilik` {nama, waktu, platform, kutipan}.

## v0.34.10 — 30 Des 2026

- `campaign/posting_gate.py`: plafon harian jadi per platform atas perintah pemilik 30 Des 2026 malam ("Gapapa 10. Anggap 2 platform ini adalah perankingan berbeda aja. Jadi sort by platform"): `MAKS_PER_HARI_PER_PLATFORM = 5` dihitung dari entri ledger platform formulir hari itu (lintas akun), `MAKS_PER_HARI_TOTAL = 10` (YouTube 5 + TikTok 5). Jeda minimum 30 menit + maks 2/jam akun+platform sama, stop-on-warning, tanpa ramp tidak dilonggarkan.
- `campaign/rekomendasi_hunter.py`: perangkingan terpisah per platform — `susun_per_platform()` keluar daftar YouTube dan TikTok masing-masing 60 kandidat (10 per kombinasi top 6 + pengisi) hanya dari campaign penerima platform itu, urut payment_score platform itu (EV × bobot YouTube 1,5×/TikTok 1,0×); campaign penerima keduanya boleh di kedua daftar; tidak ada daftar Meta. Baris + riwayat memuat `platform`, batas pengulangan 4 hari dihitung per platform (riwayat lama tanpa platform berlaku semua).

## v0.34.9 — 30 Des 2026

- `campaign/papan.py`: `BOBOT_PLATFORM` + `bobot_platform()` (platform terbaik campaign; Meta saja 0). `campaign_hunter.py`: `payment_score` = EV × bobot, Meta-saja gugur. `campaign_rank.py` + `rekomendasi_hunter.py`: urut `payment_score`, bobot 0 tidak direkomendasikan.

## v0.34.7 — 30 Des 2026

- `campaign/posting_gate.py`: ramp akun baru v0.34.4 (2/3/5 per hari per platform menurut umur) dicabut atas perintah pemilik 30 Des 2026 ("Gapapa 5 post perhari"). Plafon baru `MAKS_PER_HARI_TOTAL = 5`: maks 5 post/hari TOTAL lintas platform/akun dihitung dari semua entri posting ledger hari itu. Jeda minimum 30 menit + maks 2/jam akun+platform sama [T] dan stop-on-warning tidak dilonggarkan; jeda 90 menit antrean hari itu jadwal batch, bukan ambang mesin.

## v0.34.5 — 29 Des 2026

- `campaign/posting_gate.py`: checklist brief mendetail fail-closed — formulir wajib `checklist_brief` {brief_path tersimpan workspace, brief_sha256 dicocokkan berkas `--brief`, butir[]}: kategori wajib platform_demand + lane, durasi, sumber, teks, official_sound, caption_hashtag_tag, geo_engagement, larangan, submit; satu butir platform_demand per platform demand brief (termasuk YouTube/Facebook); tiap butir tuntutan brief apa adanya + vonis lolos ber-bukti audit (angka/detik/kutipan) atau tidak_berlaku beralasan; kosong/tahan/kategori hilang = TAHAN. Delegasi memuat checklist yang sama persis, delegasi tanpa/menyusut checklist = FAIL. `--kelengkapan` menolak sha brief beda antar formulir.
- `campaign/campaign_rules_check.py`: pra-upload meneruskan `--brief` (sha brief lengkap) ke gerbang posting.

## v0.34.4 — 29 Des 2026

- `campaign/posting_gate.py`: anti-ban + anti-lupa fail-closed. Status posting default TAHAN: formulir wajib `izin_pemilik` {nama, waktu ISO berzona, batch = `batch_id`, platform memuat platform formulir, tidak sesudah waktu rencana}; `official_sound` terstruktur {nama, artis, mode, url}; delegasi posting digenerate dari formulir (`buat_delegasi()` / `--buat-delegasi`) dan wajib dicocokkan (`--delegasi`: caption/sound/platform/demand/batch/sha beda = FAIL, teks bebas ditolak). Rate limit mesin [T] dari ledger timestamp posting lokal (`--ledger-posting`): jeda minimum 30 menit, maks 2/jam, maks/hari per platform ramp akun baru (<14 hari 2, 14–29 hari 3, ≥30 hari 5) — ambang kehati-hatian kita, bukan angka resmi platform; burst 9 reel/15 menit (IG disabled 29 Des) ditolak sebelum upload. Stop condition: entri ledger peringatan (processing_gagal/review/captcha/suspended/disabled) akun+platform sama sesudah waktu izin = FAIL batch berhenti, lanjut wajib izin pemilik baru. Tanpa izin/ledger/delegasi = FAIL. `--kelengkapan` juga menolak batch/izin beda antar formulir.
- `campaign/campaign_rules_check.py`: pra-upload meneruskan `--ledger-posting` + `--delegasi` ke gerbang posting.

## v0.34.3 — 29 Des 2026

- `campaign/posting_gate.py`: formulir wajib `platform_demand_brief` (semua platform demand brief klip itu, memuat platform formulir sendiri, tidak menyusut dari `platforms` berkas aturan); mode penutup batch `--kelengkapan gerbang-posting-*.json` + `cek_kelengkapan_platform()` fail-closed — platform demand hilang (kasus IG 29 Des), formulir ganda, platform di luar demand, demand/sha beda antar formulir = TAHAN, batch belum selesai.

## v0.34.2 — 29 Des 2026

- `campaign/papan.py`: `normal_platform()` + `PLATFORM_POSTING`/`ALIAS_PLATFORM`, satu normalisasi nama platform (huruf besar/kecil, spasi/garis bawah/strip, alias reels/shorts/ig/yt/fb/twitter).
- `campaign/posting_gate.py`: platform formulir dan `--platform` dicocokkan setelah dinormalkan, ambang bitrate memakai nama kanonik (`"Instagram"`/`"reels"` tidak lagi lepas dari ambang 6000 kbps); platform tak dikenal = baris WARN `platform_dikenal`. `bukti_sah()`: angka persen di akhir teks atau sebelum spasi diterima; docstring mencatat batasnya (cek bentuk, bukan kebenaran). Ambang 6000 kbps dan 4–5 hashtag tidak diubah.
- `campaign/campaign_rules_check.py`: `--platform` dan `platforms` campaign dicocokkan setelah dinormalkan; platform tak dikenal = WARN `klip.platform_dikenal`.

## v0.34.1 — 29 Des 2026

- `campaign/campaign_rules_check.py`: flag pengecualian hanya berlaku bila `boleh_pengecualian: true` dan alasan `<Nama> YYYY-MM-DD: <alasan>` ≥20 karakter (N1); deadline/budget "tidak diketahui"/kosong = FAIL, tanpa batas hanya eksplisit ber-bukti (N5); bukti ack memakai `bukti_sah()` bersama (M6); geo templat tanpa syarat, tebakan teks label tidak mengurangi EV (geo).
- `campaign/posting_gate.py`: bukti butir wajib angka/detik/kutipan/URL, kanal dicocokkan laporan QC, hashtag dari aturan, ambang bitrate minimum per platform di kode (instagram 6000 [T], unggah Reel pengunci tertunda), platform wajib cocok (N2); caption newline di akhir tidak ditolak (N4).
- `campaign/campaign_hunter.py`, `campaign/campaign_rank.py`, `campaign/papan.py`: penyesuaian geo templat/EV.
- `render-qc/taste_check.py`: penyesuaian N2.

## v0.34.0 — 29 Des 2026

- 23 script produksi pindah ke empat kelompok: `render-qc/`, `materi/`, `campaign/`, `k9/`. Script satu kelompok hanya mengimpor script di folder yang sama.
- `cek_manifest.py` dan `env_check.py` tetap di `scripts/`, jadi perintah pintunya tidak berubah.
- `cek_manifest.py`: katalog memeriksa `scripts/` beserta subfolder dan `tests/`; field baru `jalur` wajib sama dengan letak berkas di disk.
- `materi/speaker_crop.py`: jalur model bawaan disesuaikan satu tingkat. Logika, ambang, dan keluaran script lain tidak berubah.
- 24 berkas uji keluar dari folder ini ke [tests/](../tests/README.md).

## Riwayat sebelum v0.34.0

Tiap baris menautkan entri lengkapnya. Kolom berkas diisi dari berkas yang disebut entri atau berubah di commit versi itu, ditulis dengan letak sekarang.

| Versi | Tanggal | Perubahan | Berkas |
|---|---|---|---|
| [v0.33.13](../riwayat/v0.33.md#v03313--29-des-2026-branch-perbaikangerbang-review-29des-belum-merge) | 29 Des 2026 | Perbaikan review repo 29 Des langkah 1–11: gerbang fail-closed di kode | `campaign/campaign_rank.py`, `campaign/campaign_rules_check.py`, `campaign/papan.py`, `campaign/posting_gate.py`, `render-qc/brief_audit.py`, `render-qc/qc_all.py`, `render-qc/render.py`, `render-qc/taste_check.py` |
| [v0.33.4](../riwayat/v0.33.md#v0334--28-des-2026-perbaikan-review-sonnet-repo--patch-lock-dan-klaim-validasi-k1k10-tidak-berubah) | 28 Des 2026 | Perbaikan review Sonnet repo | `campaign/campaign_hunter.py`, `campaign/campaign_rank.py`, `campaign/papan.py`, `campaign/rekomendasi_hunter.py`, `cek_manifest.py` |
| [v0.33.3](../riwayat/v0.33.md#v0333--28-des-2026-rekomendasi-hunter-60-kandidat-pelonggaran-terbatas--pengisi-nichebahasa-lain--patch-lock-dan-klaim-validasi-k1k10-tidak-berubah) | 28 Des 2026 | Rekomendasi Hunter 60 kandidat: pelonggaran terbatas + pengisi niche/bahasa lain | `campaign/campaign_hunter.py` |
| [v0.33.1](../riwayat/v0.33.md#v0331--28-des-2026-aturan-umum-source-video-di-atas-720p-semua-use-case--patch-lock-dan-klaim-validasi-k1k10-tidak-berubah) | 28 Des 2026 | Aturan umum: source video di atas 720p semua use case | `cek_manifest.py` |
| [v0.33.0](../riwayat/v0.33.md#v0330--28-des-2026-use-case-baru-k10-klip-musikmv-campaign--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Use case baru K10 klip musik/MV campaign | `cek_manifest.py` |
| [v0.30.0](../riwayat/v0.26-v0.32.md#v0300--28-des-2026-pengetatan-naskah-produkcampaign-generatif--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Pengetatan naskah produk/campaign generatif | `render-qc/taste_check.py` |
| [v0.28.0](../riwayat/v0.26-v0.32.md#v0280--28-des-2026-payoff-utuhproses-beat-kontak-7a7c--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Payoff utuh/proses beat kontak §7a.7(c) | `cek_manifest.py`, `render-qc/qc_all.py`, `render-qc/taste_check.py` |
| [v0.27.0](../riwayat/v0.26-v0.32.md#v0270--28-des-2026-sebab-dua-arah--ritme-potong-7a7cf--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Sebab dua arah + ritme potong §7a.7(c)/(f) | `render-qc/taste_check.py` |
| [v0.26.0](../riwayat/v0.26-v0.32.md#v0260--28-des-2026-napas-sambungan-7a7e--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Napas sambungan §7a.7(e) | `cek_manifest.py`, `render-qc/qc_all.py`, `render-qc/taste_check.py` |
| [v0.25.0](../riwayat/v0.19-v0.25.md#v0250--28-des-2026-pengetatan-7a7-reframereaksisebabselisih-sumber--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Pengetatan §7a.7 reframe/reaksi/sebab/selisih sumber | `cek_manifest.py`, `render-qc/taste_check.py` |
| [v0.24.1](../riwayat/v0.19-v0.25.md#v0241--28-des-2026-perbaikan-review-sonnet-tata-repo--patch-lock-dan-klaim-validasi-tidak-berubah) | 28 Des 2026 | Perbaikan review Sonnet tata repo | `campaign/campaign_rank.py`, `k9/tts_batch.py`, `materi/cut_signals.py`, `materi/shots_detect.py`, `materi/speaker_crop.py`, `render-qc/pause_anchor.py`, `render-qc/qc_all.py`, `render-qc/taste_check.py` |
| [v0.24.0](../riwayat/v0.19-v0.25.md#v0240--28-des-2026-skor-empat-kanal-sesudah-render--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Skor empat kanal sesudah render | `render-qc/taste_check.py` |
| [v0.23.4](../riwayat/v0.19-v0.25.md#v0234--28-des-2026-catatan-review-sonnet-ronde-3-loop-cloud-girl--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Catatan review Sonnet ronde-3 loop Cloud Girl | `campaign/campaign_rules_check.py`, `render-qc/brief_audit.py`, `render-qc/taste_check.py` |
| [v0.23.3](../riwayat/v0.19-v0.25.md#v0233--27-des-2026-catatan-review-sonnet-ronde-2-loop-cloud-girl--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Catatan review Sonnet ronde-2 loop Cloud Girl | `render-qc/taste_check.py` |
| [v0.23.2](../riwayat/v0.19-v0.25.md#v0232--27-des-2026-catatan-review-sonnet-ronde-1-loop-cloud-girl--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Catatan review Sonnet ronde-1 loop Cloud Girl | `render-qc/taste_check.py` |
| [v0.23.1](../riwayat/v0.19-v0.25.md#v0231--27-des-2026-peta-sambungan-pada-audio-menerus-audit-aturan-bertentangan--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Peta sambungan pada audio menerus, audit aturan bertentangan | `campaign/campaign_hunter.py` |
| [v0.23.0](../riwayat/v0.19-v0.25.md#v0230--27-des-2026-suara-di-sambungan-peta-sambungan-katalog-dari-masalah--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Suara di sambungan, peta sambungan, katalog dari masalah | `render-qc/render.py`, `render-qc/taste_check.py` |
| [v0.22.0](../riwayat/v0.19-v0.25.md#v0220--27-des-2026-jl-cut-opsi-setara-bukan-teknik-baku--minor-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | J/L-cut opsi setara, bukan teknik baku | `render-qc/taste_check.py` |
| [v0.21.0](../riwayat/v0.19-v0.25.md#v0210--27-des-2026-rasio-mengikuti-brieftarget-market--minor-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Rasio mengikuti brief/target market | `render-qc/brief_audit.py`, `render-qc/qc_all.py`, `render-qc/taste_check.py` |
| [v0.20.0](../riwayat/v0.19-v0.25.md#v0200--27-des-2026-katalog-teknik-diperdalam-dari-artikel--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Katalog teknik diperdalam dari artikel | `render-qc/taste_check.py` |
| [v0.19.0](../riwayat/v0.19-v0.25.md#v0190--27-des-2026-enam-aturan-kelengkapan-cerita--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Enam aturan kelengkapan cerita | `render-qc/taste_check.py` |
| [v0.18.0](../riwayat/v0.13-v0.18.md#v0180--27-des-2026-laporan-sinyal-cut-presisi--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Laporan sinyal cut presisi | `materi/cut_signals.py` |
| [v0.17.0](../riwayat/v0.13-v0.18.md#v0170--27-des-2026-leanscene-pendeteksi-utama-cut-engine--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | LeanScene pendeteksi utama cut engine | `materi/shots_detect.py` |
| [v0.16.0](../riwayat/v0.13-v0.18.md#v0160--27-des-2026-pendeteksi-batas-shot-gabungan--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Pendeteksi batas shot gabungan | `materi/shots_detect.py` |
| [v0.15.0](../riwayat/v0.13-v0.18.md#v0150--27-des-2026-sintesis-hook-sense--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Sintesis hook sense | `render-qc/taste_check.py` |
| [v0.14.0](../riwayat/v0.13-v0.18.md#v0140--27-des-2026-prioritas-16-sintesis-review-keseluruhan--minor-keputusan-pemilik-menang-lock-lain-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Prioritas 1–6 sintesis review keseluruhan | `campaign/campaign_rank.py`, `campaign/papan.py` |
| [v0.13.0](../riwayat/v0.13-v0.18.md#v0130--27-des-2026-editing-hook-cut-transisi-subtitle-bunyi-qc-retensi--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Editing: hook, cut, transisi, subtitle, bunyi, QC retensi | `render-qc/brief_audit.py`, `render-qc/qc_all.py`, `render-qc/taste_check.py` |
| [v0.12.6](../riwayat/v0.12.md#v0126--27-des-2026-qc-p0-kartu-yang-seharusnya-ada-kini-diperiksa--patch-satu-pengecualian-sempit-lock-56-disetujui-pemilik-lock-lain-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | QC P0: kartu yang SEHARUSNYA ada kini diperiksa | `render-qc/brief_audit.py`, `render-qc/qc_all.py`, `render-qc/sub_voice_check.py` |
| [v0.12.5](../riwayat/v0.12.md#v0125--26-des-2026-audit-rapih-repo-selaraskan-pertentangan-isi--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 26 Des 2026 | Audit rapih repo: selaraskan pertentangan isi | `render-qc/caption_layout.py`, `render-qc/pause_anchor.py`, `render-qc/qc_all.py` |
| [v0.12.3](../riwayat/v0.12.md#v0123--22-des-2026-perbaikan-taste-dari-review-lensa-beegnyc-editing-taste--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 22 Des 2026 | Perbaikan taste dari review lensa beegnyc-editing-taste | `campaign/campaign_tracker.py`, `render-qc/brief_audit.py` |
| [v0.12.2](../riwayat/v0.12.md#v0122--21-des-2026-alat-lokal-campaign--tambalan-fakta-operasional--atribusi--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 21 Des 2026 | Alat lokal campaign + tambalan fakta operasional + atribusi | `campaign/campaign_rank.py`, `campaign/campaign_rules_check.py`, `campaign/campaign_tracker.py` |
| [v0.12.1](../riwayat/v0.12.md#v0121--20-des-2026-kode-v0115-yang-tertinggal-akhirnya-masuk-repo--patch) | 20 Des 2026 | Kode v0.11.5 yang tertinggal akhirnya masuk repo | `k9/k9_tools.py`, `render-qc/render.py` |
| [v0.11.5](../riwayat/v0.9-v0.11.md#v0115--3-des-2026-sambungan-rencanarakit-story-and-shots--gerak--hening-di-mesin-k9--minor-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 3 Des 2026 | Sambungan rencana→rakit story-and-shots + gerak + hening di mesin K9 | `k9/k9_tools.py`, `render-qc/render.py` |
| [v0.11.4](../riwayat/v0.9-v0.11.md#v0114--3-des-2026-perluasan-srt_timing-aturan-kartu-kartu_lint-ditegakkan-pada-sidecar--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 3 Des 2026 | Perluasan `srt_timing`: aturan kartu kartu_lint ditegakkan pada sidecar | `render-qc/qc_all.py` |
| [v0.11.3](../riwayat/v0.9-v0.11.md#v0113--3-des-2026-cek-timing-subtitle-sidecar-srt_timing-di-qc_all--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 3 Des 2026 | Cek timing subtitle sidecar `srt_timing` di qc_all | `render-qc/qc_all.py` |
| [v0.11.0](../riwayat/v0.9-v0.11.md#v0110--2-des-2026-jahitan-script-forge-diperbaiki--minor-kompatibel-mundur-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 2 Des 2026 | Jahitan script-forge diperbaiki | `k9/naskah_to_clipper.py`, `materi/moment_score.py`, `materi/speaker_crop.py`, `materi/vod_chunks.py`, `materi/vod_signals.py`, `render-qc/caption_layout.py` |
| [v0.10.1](../riwayat/v0.9-v0.11.md#v0101--2-des-2026-perapian-readme--patch-dokumentasi-saja-tidak-mengubah-skillmd-lock-maupun-klaim-validasi) | 2 Des 2026 | Perapian README | `materi/moment_score.py`, `materi/speaker_crop.py`, `render-qc/caption_layout.py` |
| [v0.10.0](../riwayat/v0.9-v0.11.md#v0100--2-des-2026-tiga-modul-sadur-konsep-autoclip-23--minor-kompatibel-mundur-semua-modul-opt-in-tidak-mengubah-lock-skillmd-maupun-klaim-validasi-k1k9) | 2 Des 2026 | Tiga modul sadur KONSEP AutoClip #23 | `env_check.py`, `materi/moment_score.py`, `materi/speaker_crop.py`, `render-qc/caption_layout.py`, `render-qc/pause_anchor.py`, `render-qc/render.py`, `render-qc/sub_voice_check.py` |
| [v0.9.0](../riwayat/v0.9-v0.11.md#v090--1-des-2026-k9-edutainmentdokumenter-youtube--kebersihan-repo--minor-kompatibel-mundur-tidak-mengubah-klaim-validasi-k1k8) | 1 Des 2026 | K9 Edutainment/dokumenter YouTube + kebersihan repo | `env_check.py`, `k9/k9_tools.py`, `k9/naskah_to_clipper.py`, `k9/tts_batch.py`, `materi/vod_chunks.py`, `render-qc/pause_anchor.py`, `render-qc/qc_all.py`, `render-qc/render.py` |
| [v0.8.0](../riwayat/v0.1-v0.8.md#v080--25-nov-2026-fase-f11-jalur-landscape--minor-kemampuan-baru-kompatibel-mundur) | 25 Nov 2026 | Fase F11: jalur landscape | `render-qc/brief_audit.py`, `render-qc/qc_all.py` |
| [Perapian redaksional pasca-final](../riwayat/v0.1-v0.8.md#perapian-redaksional-pasca-final--25-nov-2026-audit-sonnet-project-clipper) | 25 Nov 2026 | audit Sonnet, Project clipper | `render-qc/render.py` |
| [v0.7.2](../riwayat/v0.1-v0.8.md#v072--25-nov-2026-fase-f4b4-laporan-f4b--lipatan-pelajaran-f4b-ke-resep-k7-dokumen-saja-tanpa-perubahan-kode) | 25 Nov 2026 | Fase F4b.4: laporan F4b + lipatan pelajaran F4b ke resep K7 | `render-qc/brief_audit.py`, `render-qc/qc_all.py` |
| [v0.7.1](../riwayat/v0.1-v0.8.md#v071--25-nov-2026-fase-f58-putusan-review-opus-final-f57--koreksi-wajib-m1m6--10-nit-dokumen-saja-tanpa-perubahan-kode) | 25 Nov 2026 | Fase F5.8: putusan review Opus FINAL F5.7 + koreksi wajib M1–M6 + 10 nit | `render-qc/brief_audit.py`, `render-qc/qc_all.py` |
| [v0.7.0](../riwayat/v0.1-v0.8.md#v070--24-nov-2026-fase-f109f109c-lembar-v3-diisi-penuh--override-klaim-oleh-user-dokumen-saja-tanpa-perubahan-kode) | 24 Nov 2026 | Fase F10.9/F10.9c: lembar V3 diisi penuh + override klaim oleh user | `render-qc/brief_audit.py`, `render-qc/qc_all.py` |
| [v0.6.1](../riwayat/v0.1-v0.8.md#v061--24-nov-2026-fase-f108-putusan-review-opus-final-f10--koreksi-wajib-dokumen-saja-tanpa-perubahan-kode) | 24 Nov 2026 | Fase F10.8: putusan review Opus FINAL F10 + koreksi wajib | `render-qc/brief_audit.py`, `render-qc/qc_all.py` |
| [v0.6.0](../riwayat/v0.1-v0.8.md#v060--23-nov-2026-merge-f910--k47-k3-tervalidasi-sebagian--resep-lengkap-k4k5k7--audit-k6-dokumen--kode-uji-tanpa-validasi-produksi-baru-tanpa-review-opus) | 23 Nov 2026 | Merge F9.10 + K47: K3 tervalidasi sebagian + resep lengkap K4/K5/K7 + audit K6; dokumen + kode uji, tanpa validasi produksi baru, tanpa review Opus | `render-qc/brief_audit.py`, `render-qc/render.py`, `render-qc/sub_voice_check.py` |
| [v0.5.2-F9](../riwayat/v0.1-v0.8.md#v052-f9--23-nov-2026-fase-f9-validasi-k3-pada-vod-nyata-windah-gta-vi-lipatan-f910) | 23 Nov 2026 | Fase F9: validasi K3 pada VOD nyata Windah GTA VI; lipatan F9.10 | `render-qc/brief_audit.py`, `render-qc/qc_all.py`, `render-qc/sub_voice_check.py` |
| [v0.5.2-F8](../riwayat/v0.1-v0.8.md#v052-f8--23-nov-2026-batch-perbaikan-opus-final-f8-tanpa-claude) | 23 Nov 2026 | Batch perbaikan Opus FINAL F8 | `render-qc/brief_audit.py`, `render-qc/qc_all.py`, `render-qc/sub_voice_check.py` |
| [v0.5.1-F8](../riwayat/v0.1-v0.8.md#v051-f8--23-nov-2026-fase-f82f86-perbaikan-pasca-review-opus-final-f7-tanpa-claude) | 23 Nov 2026 | Fase F8.2–F8.6: perbaikan pasca-review Opus FINAL F7 | `render-qc/brief_audit.py`, `render-qc/pause_anchor.py`, `render-qc/qc_all.py`, `render-qc/render.py`, `render-qc/sub_voice_check.py` |
| [v0.5.0-F6](../riwayat/v0.1-v0.8.md#v050-f6--22-nov-2026-fase-f6-perbaikan-kode--lipatan-dokumen-tanpa-claude) | 22 Nov 2026 | Fase F6: perbaikan kode + lipatan dokumen | `env_check.py`, `render-qc/brief_audit.py`, `render-qc/pause_anchor.py`, `render-qc/qc_all.py`, `render-qc/render.py`, `render-qc/sub_voice_check.py` |
| [v0.4.2-fix-range](../riwayat/v0.1-v0.8.md#v042-fix-range--22-nov-2026-batch-perbaikan-renderpy-bug-range-full--k210-fail-format) | 22 Nov 2026 | Batch perbaikan render.py: bug range full / K2.10 FAIL format | `render-qc/render.py` |
| [v0.4.1-doc](../riwayat/v0.1-v0.8.md#v041-doc--22-nov-2026-batch-dokumen-k3-tanpa-perubahan-kode) | 22 Nov 2026 | Batch dokumen K3 | `render-qc/qc_all.py` |
| [v0.4.0-draft](../riwayat/v0.1-v0.8.md#v040-draft--22-nov-2026-batch-d1d4-penutup-perbaikan-golden-ronde-3) | 22 Nov 2026 | Batch D1–D4, penutup perbaikan golden ronde 3 | `render-qc/pause_anchor.py`, `render-qc/render.py` |
| [v0.3.0-draft](../riwayat/v0.1-v0.8.md#v030-draft--22-nov-2026-batch-c1c5-perbaikan-setelah-golden-ronde-2) | 22 Nov 2026 | Batch C1–C5, perbaikan setelah golden ronde 2 | `render-qc/pause_anchor.py`, `render-qc/qc_all.py`, `render-qc/render.py`, `render-qc/sub_voice_check.py` |
| [v0.2.0-draft](../riwayat/v0.1-v0.8.md#v020-draft--22-nov-2026-batch-a--b-perbaikan-setelah-golden-ronde-1) | 22 Nov 2026 | Batch A + B, perbaikan setelah golden ronde 1 | `env_check.py`, `render-qc/brief_audit.py`, `render-qc/pause_anchor.py`, `render-qc/qc_all.py`, `render-qc/render.py`, `render-qc/sub_voice_check.py` |
| [v0.1.0-draft](../riwayat/v0.1-v0.8.md#v010-draft--22-nov-2026-f0f2) | 22 Nov 2026 | F0–F2 | `env_check.py` |
