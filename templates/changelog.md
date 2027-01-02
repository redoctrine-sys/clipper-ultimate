# Changelog templates/

Perubahan skema dan templat. Naik: [changelog root](../changelog.md) · Folder: [README](README.md)

## v0.34.28 — 2 Jan 2027

- `gerbang-posting.example.json` + `posting-checklist.md`: field v0.34.28 `ketegangan` dalam `knowledge_terpilih`.

## v0.34.27 — 2 Jan 2027

- `gerbang-posting.example.json` + `posting-checklist.md`: field v0.34.27 `humor` dalam `knowledge_terpilih`.

## v0.34.26 — 2 Jan 2027

- `gerbang-posting.example.json` + `posting-checklist.md`: field v0.34.26 `sensorik` dalam `knowledge_terpilih`.

## v0.34.25 — 1 Jan 2027

- `gerbang-posting.example.json` + `posting-checklist.md`: field v0.34.25 `taruhan_terukur` dalam `knowledge_terpilih`.

## v0.34.24 — 1 Jan 2027

- `gerbang-posting.example.json` + `posting-checklist.md`: field v0.34.24 beban_ucapan/subjek_perbuatan/jeda_payoff/zoom_isi/puncak_akhir dalam `knowledge_terpilih`.

## v0.34.23 — 1 Jan 2027

- `gerbang-posting.example.json` + `posting-checklist.md`: field v0.34.23 penanda_orang/kata_ganti/tatapan/reaksi_terdengar/arousal/frame0_objek/transkrip_buta/prosodi/ekspor dalam `knowledge_terpilih`.

## v0.34.21 — 31 Des 2026

- `gerbang-posting.example.json` + `posting-checklist.md`: blok `knowledge_terpilih` wajib (jangkar/twist/CTA/re-hook/loop/kejenuhan/Part 2/teks layar/audio bahasa/submit/kesesuaian) ditegakkan mesin; tanpa field sah TAHAN.

## v0.34.18 — 31 Des 2026

- `posting-checklist.md` + `gerbang-posting.example.json` + `checklist-brief.example.json`: cover/thumbnail WAJIB posting — blok `cover_thumbnail` per formulir platform + kategori checklist `cover_thumbnail`, empat pemicu kontras/wajah-subjek/curiosity gap/teks 2–4 kata, frame sebelum payoff, band tengah 3:4; tanpa cover sah TAHAN mesin.

## v0.34.15 — 31 Des 2026

- `gerbang-posting.example.json`: blok `geo_target` {negara, hashtag_lokal, jendela_wib} + `link_posting`/`status_posting` untuk kelengkapan.

## v0.34.14 — 31 Des 2026

- `posting-checklist.md`, `gerbang-posting.example.json`, `checklist-brief.example.json`: owner-skip Meta — demand utuh, `owner_skip_platform` eksplisit tanpa formulir/delegasi/link Meta, butir platform owner-skip `tidak_berlaku` beralasan owner-skip, posting Instagram/Meta hanya bila pemilik membuka Meta (`meta_dibuka_pemilik`).

## v0.34.11 — 30 Des 2026

- posting-checklist butir geo target: 1–2 hashtag lokal geo target brief dalam jatah 4–5 hashtag caption + jam posting jam aktif audiens geo target (jendela brief dikonversi WIB, dicatat formulir gerbang); geo tidak bisa dipaksa caption/hashtag, risiko %geo dicatat apa adanya; larangan eksplisit brief menang.

## v0.34.10 — 30 Des 2026

- `posting-checklist.md`, `gerbang-posting.example.json`, `ledger-posting.example.json`: rate limit diselaraskan perintah pemilik 30 Des 2026 malam — maks 5 post/hari PER PLATFORM, total maks 10/hari (YouTube 5 + TikTok 5), tanpa ramp umur akun; jeda min 30 menit + maks 2/jam + stop-on-warning tetap.

## v0.34.7 — 30 Des 2026

- `posting-checklist.md`, `gerbang-posting.example.json`, `ledger-posting.example.json`: rate limit diselaraskan perintah pemilik 30 Des 2026 — maks 5 post/hari TOTAL lintas platform/akun tanpa ramp umur akun; jeda min 30 menit + maks 2/jam + stop-on-warning tetap.

## v0.34.5 — 29 Des 2026

- `checklist-brief.example.json` baru: checklist based brief mendetail per butir (platform demand satu-satu + 9 kategori wajib) dari brief lengkap tersimpan workspace, wajib sebelum produksi/delegasi. `gerbang-posting.example.json` memuat blok `checklist_brief`; `posting-checklist.md` + README templat mencatat aturan tegasnya.

## v0.34.4 — 29 Des 2026

- `gerbang-posting.example.json`: field wajib `batch_id`, `izin_pemilik`, `akun`, `waktu_rencana_posting`, `official_sound` terstruktur + tata cara delegasi digenerate formulir. `ledger-posting.example.json` baru: ledger timestamp posting lokal untuk rate limit [T] + stop condition. `posting-checklist.md`: anti-ban + anti-lupa (default TAHAN, rate limit, delegasi dari formulir, stop di peringatan pertama).

## v0.34.3 — 29 Des 2026

- `gerbang-posting.example.json`: field wajib `platform_demand_brief` semua platform demand brief + penutup batch `--kelengkapan`. `posting-checklist.md`: kelengkapan platform demand brief — delegasi menyebut tiap platform, hitungan laporan klip × platform demand, platform belum terposting disebut belum bukan diam.

## v0.34.1 — 29 Des 2026

- `campaign-rules.example.json`: kunci `boleh_pengecualian` bawaan `false` (N1); `gerbang-posting.example.json`: bukti berangka/detik/kutipan (N2).

## v0.34.0 — 29 Des 2026

- Tidak ada berkas pindah; hanya rujukan path di dalam templat yang disesuaikan.

## Riwayat sebelum v0.34.0

Tiap baris menautkan entri lengkapnya. Kolom berkas diisi dari berkas yang disebut entri atau berubah di commit versi itu, ditulis dengan letak sekarang.

| Versi | Tanggal | Perubahan | Berkas |
|---|---|---|---|
| [v0.33.13](../riwayat/v0.33.md#v03313--29-des-2026-branch-perbaikangerbang-review-29des-belum-merge) | 29 Des 2026 | Perbaikan review repo 29 Des langkah 1–11: gerbang fail-closed di kode | `brief.schema.json`, `campaign-rules.example.json`, `gerbang-posting.example.json`, `posting-checklist.md` |
| [v0.33.12](../riwayat/v0.33.md#v03312--29-des-2026-dini-hari) | 29 Des 2026 | Gerbang posting tunggal fail-closed | `posting-checklist.md` |
| [v0.33.11](../riwayat/v0.33.md#v03311--29-des-2026-dini-hari) | 29 Des 2026 | Repo skill wajib dibaca + QC empat jalur sebelum lapor siap | `posting-checklist.md` |
| [v0.33.10](../riwayat/v0.33.md#v03310--28-des-2026-malam) | 28 Des 2026 | Catatan upload Instagram kualitas tertinggi | `posting-checklist.md` |
| [v0.33.9](../riwayat/v0.33.md#v0339--28-des-2026-malam) | 28 Des 2026 | Caption membantu algoritma (search + kategorisasi) | `posting-checklist.md` |
| [v0.33.8](../riwayat/v0.33.md#v0338--28-des-2026-malam) | 28 Des 2026 | Penyerapan aturan caption posting | `posting-checklist.md` |
| [v0.33.1](../riwayat/v0.33.md#v0331--28-des-2026-aturan-umum-source-video-di-atas-720p-semua-use-case--patch-lock-dan-klaim-validasi-k1k10-tidak-berubah) | 28 Des 2026 | Aturan umum: source video di atas 720p semua use case | `production-log.md` |
| [v0.30.0](../riwayat/v0.26-v0.32.md#v0300--28-des-2026-pengetatan-naskah-produkcampaign-generatif--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Pengetatan naskah produk/campaign generatif | `review-sheet.md` |
| [v0.28.0](../riwayat/v0.26-v0.32.md#v0280--28-des-2026-payoff-utuhproses-beat-kontak-7a7c--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Payoff utuh/proses beat kontak §7a.7(c) | `review-sheet.md` |
| [v0.26.0](../riwayat/v0.26-v0.32.md#v0260--28-des-2026-napas-sambungan-7a7e--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Napas sambungan §7a.7(e) | `decision-log.example.json`, `review-sheet.md` |
| [v0.25.0](../riwayat/v0.19-v0.25.md#v0250--28-des-2026-pengetatan-7a7-reframereaksisebabselisih-sumber--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Pengetatan §7a.7 reframe/reaksi/sebab/selisih sumber | `decision-log.example.json`, `review-sheet.md` |
| [v0.24.0](../riwayat/v0.19-v0.25.md#v0240--28-des-2026-skor-empat-kanal-sesudah-render--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Skor empat kanal sesudah render | `decision-log.example.json` |
| [v0.23.4](../riwayat/v0.19-v0.25.md#v0234--28-des-2026-catatan-review-sonnet-ronde-3-loop-cloud-girl--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Catatan review Sonnet ronde-3 loop Cloud Girl | `review-sheet.md` |
| [v0.23.0](../riwayat/v0.19-v0.25.md#v0230--27-des-2026-suara-di-sambungan-peta-sambungan-katalog-dari-masalah--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Suara di sambungan, peta sambungan, katalog dari masalah | `brief.schema.json` |
| [v0.22.0](../riwayat/v0.19-v0.25.md#v0220--27-des-2026-jl-cut-opsi-setara-bukan-teknik-baku--minor-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | J/L-cut opsi setara, bukan teknik baku | `decision-log.example.json` |
| [v0.21.0](../riwayat/v0.19-v0.25.md#v0210--27-des-2026-rasio-mengikuti-brieftarget-market--minor-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Rasio mengikuti brief/target market | `brief.schema.json`, `decision-log.example.json`, `project.example.json` |
| [v0.20.0](../riwayat/v0.19-v0.25.md#v0200--27-des-2026-katalog-teknik-diperdalam-dari-artikel--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Katalog teknik diperdalam dari artikel | `decision-log.example.json` |
| [v0.19.0](../riwayat/v0.19-v0.25.md#v0190--27-des-2026-enam-aturan-kelengkapan-cerita--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Enam aturan kelengkapan cerita | `decision-log.example.json` |
| [v0.13.0](../riwayat/v0.13-v0.18.md#v0130--27-des-2026-editing-hook-cut-transisi-subtitle-bunyi-qc-retensi--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Editing: hook, cut, transisi, subtitle, bunyi, QC retensi | `brief.schema.json`, `decision-log.example.json`, `production-log.md`, `project.example.json`, `review-sheet.md` |
| [v0.12.5](../riwayat/v0.12.md#v0125--26-des-2026-audit-rapih-repo-selaraskan-pertentangan-isi--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 26 Des 2026 | Audit rapih repo: selaraskan pertentangan isi | `brief.schema.json`, `naskah-contoh-k9.md`, `production.example.json` |
| [v0.12.3](../riwayat/v0.12.md#v0123--22-des-2026-perbaikan-taste-dari-review-lensa-beegnyc-editing-taste--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 22 Des 2026 | Perbaikan taste dari review lensa beegnyc-editing-taste | `brief.schema.json`, `production-log.md`, `review-sheet.md` |
| [v0.12.2](../riwayat/v0.12.md#v0122--21-des-2026-alat-lokal-campaign--tambalan-fakta-operasional--atribusi--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 21 Des 2026 | Alat lokal campaign + tambalan fakta operasional + atribusi | `campaign-rules.example.json` |
| [v0.12.0](../riwayat/v0.12.md#v0120--20-des-2026-lapisan-bisnis-campaign-berbayar-dari-clipping-rewards--minor-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 20 Des 2026 | Lapisan bisnis campaign berbayar dari clipping-rewards | `campaign-rules.example.json` |
| [v0.11.1](../riwayat/v0.9-v0.11.md#v0111--2-des-2026-templat-k9-dibetulkan-ke-sintaks-v21-sebenarnya--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 2 Des 2026 | Templat K9 dibetulkan ke sintaks v2.1 sebenarnya | `naskah-contoh-k9.md` |
| [v0.11.0](../riwayat/v0.9-v0.11.md#v0110--2-des-2026-jahitan-script-forge-diperbaiki--minor-kompatibel-mundur-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 2 Des 2026 | Jahitan script-forge diperbaiki | `naskah-contoh-k9.md` |
| [v0.9.0](../riwayat/v0.9-v0.11.md#v090--1-des-2026-k9-edutainmentdokumenter-youtube--kebersihan-repo--minor-kompatibel-mundur-tidak-mengubah-klaim-validasi-k1k8) | 1 Des 2026 | K9 Edutainment/dokumenter YouTube + kebersihan repo | `aset_ledger.example.json`, `brief.schema.json`, `naskah-contoh-k9.md`, `production-log.md`, `production.k9.example.json`, `project.example.json` |
| [v0.8.0](../riwayat/v0.1-v0.8.md#v080--25-nov-2026-fase-f11-jalur-landscape--minor-kemampuan-baru-kompatibel-mundur) | 25 Nov 2026 | Fase F11: jalur landscape | `brief.schema.json`, `production-log.md`, `project.example.json` |
| [v0.6.0](../riwayat/v0.1-v0.8.md#v060--23-nov-2026-merge-f910--k47-k3-tervalidasi-sebagian--resep-lengkap-k4k5k7--audit-k6-dokumen--kode-uji-tanpa-validasi-produksi-baru-tanpa-review-opus) | 23 Nov 2026 | Merge F9.10 + K47: K3 tervalidasi sebagian + resep lengkap K4/K5/K7 + audit K6; dokumen + kode uji, tanpa validasi produksi baru, tanpa review Opus | `brief.schema.json`, `production-log.md` |
| [v0.5.2-F8](../riwayat/v0.1-v0.8.md#v052-f8--23-nov-2026-batch-perbaikan-opus-final-f8-tanpa-claude) | 23 Nov 2026 | Batch perbaikan Opus FINAL F8 | `production-log.md` |
| [v0.5.1-F8](../riwayat/v0.1-v0.8.md#v051-f8--23-nov-2026-fase-f82f86-perbaikan-pasca-review-opus-final-f7-tanpa-claude) | 23 Nov 2026 | Fase F8.2–F8.6: perbaikan pasca-review Opus FINAL F7 | `brief.schema.json`, `production-log.md`, `production.example.json`, `project.example.json`, `review-sheet.md`, `serah-materi.md` |
| [v0.5.0-F6](../riwayat/v0.1-v0.8.md#v050-f6--22-nov-2026-fase-f6-perbaikan-kode--lipatan-dokumen-tanpa-claude) | 22 Nov 2026 | Fase F6: perbaikan kode + lipatan dokumen | `production-log.md` |
| [v0.4.1-doc](../riwayat/v0.1-v0.8.md#v041-doc--22-nov-2026-batch-dokumen-k3-tanpa-perubahan-kode) | 22 Nov 2026 | Batch dokumen K3 | `brief.schema.json`, `moments.example.json`, `production-log.md`, `review-sheet.md` |
| [v0.4.0-draft](../riwayat/v0.1-v0.8.md#v040-draft--22-nov-2026-batch-d1d4-penutup-perbaikan-golden-ronde-3) | 22 Nov 2026 | Batch D1–D4, penutup perbaikan golden ronde 3 | `cards.dialog.example.json`, `production-log.md`, `project.example.json`, `script.example.json` |
| [v0.3.0-draft](../riwayat/v0.1-v0.8.md#v030-draft--22-nov-2026-batch-c1c5-perbaikan-setelah-golden-ronde-2) | 22 Nov 2026 | Batch C1–C5, perbaikan setelah golden ronde 2 | `project.example.json`, `script.example.json` |
| [v0.2.0-draft](../riwayat/v0.1-v0.8.md#v020-draft--22-nov-2026-batch-a--b-perbaikan-setelah-golden-ronde-1) | 22 Nov 2026 | Batch A + B, perbaikan setelah golden ronde 1 | `brief.schema.json`, `production-log.md`, `project.example.json` |
