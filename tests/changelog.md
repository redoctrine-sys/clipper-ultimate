# Changelog tests/

Perubahan uji. Naik: [changelog root](../changelog.md) · Folder: [README](README.md)

## v0.34.28 — 2 Jan 2027

- `test_posting_gate.py`: 6 uji negatif v0.34.28 (tanpa ketegangan, infrasound, banner penjelas, payoff tanpa masa menunggu, ancaman penuh frame-0, dampak grafis).

## v0.34.27 — 2 Jan 2027

- `test_posting_gate.py`: 6 uji negatif v0.34.27 (tanpa humor, laugh track, banner bocor punchline, humor kata lintas bahasa, tawa dipotong, humor tempelan produk).

## v0.34.26 — 2 Jan 2027

- `test_posting_gate.py`: 5 uji negatif v0.34.26 (tanpa sensorik, klaim besar, tanpa proses selesai, bunyi mulut hook tanpa alasan, bunyi khas telat) — terbukti TAHAN. Fixture `test_campaign_rules_check.py` memuat field baru sah.

## v0.34.25 — 1 Jan 2027

- `test_posting_gate.py`: 6 uji negatif v0.34.25 (tanpa taruhan_terukur, angka karangan, timer palsu, taruhan diam, reveal sebelum tampil, minta skor komentar) — terbukti TAHAN. Fixture `test_campaign_rules_check.py` memuat field baru sah.

## v0.34.24 — 1 Jan 2027

- `test_posting_gate.py`: 5 uji negatif v0.34.24 (VO penuh tanpa alasan, slideshow tanpa tuntutan brief, hening digital, zoom melawan isi, akhir ekor logo) — terbukti TAHAN. Fixture `test_campaign_rules_check.py` memuat field baru sah.

## v0.34.23 — 1 Jan 2027

- `test_posting_gate.py`: 9 uji negatif v0.34.23 (penanda orang <2, kata ganti beda tujuan, tatapan edukasi salah arah, laugh track stok, sedih tanpa ekspektasi, frame-0 objek bersaing, transkrip buta, prosodi tengah, ekspor generasi 2) — terbukti TAHAN. Fixture `test_campaign_rules_check.py` memuat field baru sah.

## v0.34.21 — 31 Des 2026

- `test_posting_gate.py`: 20 uji seleksi knowledge v0.34.21 (tanpa field, jangkar lewat 1 dtk, twist pembuka, tanpa CTA, CTA minta like, tanpa re-hook, loop panjang, momen jenuh, Part 2 lemah, karaoke tanpa brief, offset −400 ms, subtitle tidak center/zona UI, VO di atas lirik, submit lewat jendela, caption tanpa pertanyaan/minta like/kata kasar, delegasi + kelengkapan) — terbukti TAHAN di gerbang baru. Fixture `test_campaign_rules_check.py` memuat knowledge sah.

## v0.34.18 — 31 Des 2026

- `test_posting_gate.py`: 16 uji cover wajib v0.34.18 (tanpa cover TikTok/YouTube/Instagram, frame=payoff, teks 1/5 kata, kata kasar kuat, gap bukan pertanyaan, kontras tanpa rasio/<4,5:1, teks luar band 3:4, subjek kosong, checklist tanpa kategori cover, delegasi memuat/beda cover, kelengkapan tanpa cover) — terbukti gagal di kode lama. Fixture `test_campaign_rules_check.py` memuat cover + kategori checklist; sekalian perbaiki indentasi `base =` yang membuat file itu syntax error di HEAD, tanggal pengecualian masa depan, Meta tanpa pembukaan, dan rencana CLI kedaluwarsa (bom waktu lama).

## v0.34.16 — 31 Des 2026

- `test_rekomendasi_hunter.py`: regresi v0.34.16 budget None/teks/bool/$149,99 EV tertinggi tidak masuk YouTube/TikTok/gabungan (terbukti masuk/crash di kode lama), hitungan antrean cek, budget hasil cek halaman asli ≥$150 + bukti masuk, bukti sumber rusak tetap di luar; fixture bawaan kini budget terbukti. `test_campaign_rank.py`: flag antrean cek halaman asli.

## v0.34.15 — 31 Des 2026

- Uji regresi deep review v0.34.15 di test_posting_gate/test_campaign_rules_check/test_rekomendasi_hunter/test_papan; `test_dokumen.py` penjaga JSON kunci duplikat + whitelist `campaign-hunter/akun.json`; N3 flag gerbang lengkap.

## v0.34.14 — 31 Des 2026

- `test_posting_gate.py`: 9 uji owner-skip Meta v0.34.14 (Meta tanpa pembukaan TAHAN, TikTok+IG owner-skip LOLOS + kelengkapan LOLOS, owner-skip tanpa nama/non-Meta/checklist lolos/formulir Meta hadir/delegasi menyusut TAHAN); terbukti 8 gagal di versi lama sebelum perbaikan.

## v0.34.10 — 30 Des 2026

- `test_posting_gate.py`: uji plafon per platform — total 5 lintas platform dengan platform formulir baru 2 LOLOS, total 10 (5 YouTube + 5 TikTok) TAHAN, YouTube penuh 5 tapi TikTok baru 4 post TikTok ke-5 LOLOS, TikTok sudah 5 post ke-6 TAHAN.
- `test_rekomendasi_hunter.py`: uji perangkingan terpisah — daftar YouTube hanya penerima YouTube (TikTok-saja/Meta tidak masuk), daftar TikTok urut EV platform itu, campaign penerima keduanya ada di kedua daftar dengan field `platform`.

## v0.34.9 — 30 Des 2026

- `test_papan.py`: uji bobot platform (YouTube 1,5/TikTok 1,0/Meta 0, platform terbaik, Meta-saja 0, kosong netral, alias Shorts).

## v0.34.7 — 30 Des 2026

- `test_posting_gate.py`: uji ramp dicabut — akun baru 2 hari post ke-3 dan ke-5 LOLOS, total 5 post hari ini lintas platform/akun TAHAN, total 4 post ke-5 LOLOS, jeda tepat 30 menit LOLOS; 3 uji terbukti gagal di kode v0.34.6 sebelum perbaikan. Jeda 10 menit, post ketiga sejam, dan stop condition peringatan tetap TAHAN.

## v0.34.5 — 29 Des 2026

- `test_posting_gate.py`: uji checklist brief (tanpa checklist, brief tak diberikan/sha beda, 9 kategori hilang satu-satu, platform demand tanpa butir termasuk YouTube/Facebook, butir tahan/bukti klaim/tuntutan kosong, brief_path kosong, tidak_berlaku beralasan, delegasi memuat + menyusut checklist, kelengkapan sha brief beda); terbukti gagal di kode v0.34.4. `test_campaign_rules_check.py`: fixture checklist + CLI `--brief`.

## v0.34.4 — 29 Des 2026

- `test_posting_gate.py`: uji anti-ban + anti-lupa (tanpa izin/batch beda/platform tak terizin/nama kosong/izin telat, tanpa ledger, burst 8 post/15 menit, jeda 10 menit, post ketiga sejam, ramp akun baru 2/hari, akun lama 5/hari, delegasi generate + mismatch caption/sound/platform, tanpa delegasi/official sound, stop condition 5 status peringatan + peringatan sebelum izin baru, kelengkapan batch beda); terbukti gagal di kode v0.34.3 sebelum perbaikan. `test_campaign_rules_check.py`: fixture izin/ledger/delegasi + CLI `--ledger-posting`/`--delegasi`.

## v0.34.3 — 29 Des 2026

- `test_posting_gate.py`: uji demand platform (hilang, tidak memuat platform sendiri, menyusut dari aturan) + kelengkapan batch (lengkap, IG hilang, ganda, di luar demand, demand/sha beda); terbukti gagal di kode v0.34.2 sebelum perbaikan. `test_campaign_rules_check.py`: fixture gerbang memuat `platform_demand_brief`.

## v0.34.2 — 29 Des 2026

- `test_posting_gate.py`, `test_campaign_rules_check.py`: uji normalisasi platform (kapital, alias, spasi, platform tak dikenal) dan persen di akhir bukti; tiap uji baru terbukti gagal di kode v0.34.1.
- `test_dokumen.py`: cek baru, perintah `S/<script>.py` atau `{S}/<script>.py` di dokumen/manifest harus menunjuk script yang ada (menangkap path lama campaign_tracker.py tanpa folder kelompok di SKILL.md).

## v0.34.1 — 29 Des 2026

- Uji negatif N1/N2/N3/N5/N4/M6/geo di `test_campaign_rules_check.py`, `test_posting_gate.py`, `test_cek_manifest.py`, `test_campaign_hunter.py`, `test_campaign_rank.py`: tiap uji terbukti gagal di kode lama sebelum perbaikan dipasang.

## v0.34.0 — 29 Des 2026

- Folder baru: 24 berkas uji dari `scripts/` (22 script, `_testkit.py`, dan satu fixture) dikumpulkan di sini.
- `_jalur.py` baru: satu-satunya peta lokasi script untuk uji.
- `test_dokumen.py` baru: menjaga README, changelog, tautan, path, dan keutuhan riwayat.
- Isi pemeriksaan suite lama tidak berubah; yang berubah hanya cara mencari berkas.

## Riwayat sebelum v0.34.0

Tiap baris menautkan entri lengkapnya. Kolom berkas diisi dari berkas yang disebut entri atau berubah di commit versi itu, ditulis dengan letak sekarang.

| Versi | Tanggal | Perubahan | Berkas |
|---|---|---|---|
| [v0.33.13](../riwayat/v0.33.md#v03313--29-des-2026-branch-perbaikangerbang-review-29des-belum-merge) | 29 Des 2026 | Perbaikan review repo 29 Des langkah 1–11: gerbang fail-closed di kode | `selftest.py`, `test_brief_audit_ketat.py`, `test_campaign_rules_check.py`, `test_papan.py`, `test_posting_gate.py`, `test_qc_p0.py`, `test_taste.py` |
| [v0.33.4](../riwayat/v0.33.md#v0334--28-des-2026-perbaikan-review-sonnet-repo--patch-lock-dan-klaim-validasi-k1k10-tidak-berubah) | 28 Des 2026 | Perbaikan review Sonnet repo | `test_papan.py`, `test_rekomendasi_hunter.py` |
| [v0.33.3](../riwayat/v0.33.md#v0333--28-des-2026-rekomendasi-hunter-60-kandidat-pelonggaran-terbatas--pengisi-nichebahasa-lain--patch-lock-dan-klaim-validasi-k1k10-tidak-berubah) | 28 Des 2026 | Rekomendasi Hunter 60 kandidat: pelonggaran terbatas + pengisi niche/bahasa lain | `test_campaign_hunter.py` |
| [v0.30.0](../riwayat/v0.26-v0.32.md#v0300--28-des-2026-pengetatan-naskah-produkcampaign-generatif--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Pengetatan naskah produk/campaign generatif | `test_taste.py` |
| [v0.28.0](../riwayat/v0.26-v0.32.md#v0280--28-des-2026-payoff-utuhproses-beat-kontak-7a7c--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Payoff utuh/proses beat kontak §7a.7(c) | `selftest.py`, `test_campaign_rules_check.py`, `test_taste.py` |
| [v0.26.0](../riwayat/v0.26-v0.32.md#v0260--28-des-2026-napas-sambungan-7a7e--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Napas sambungan §7a.7(e) | `selftest.py`, `test_taste.py` |
| [v0.25.0](../riwayat/v0.19-v0.25.md#v0250--28-des-2026-pengetatan-7a7-reframereaksisebabselisih-sumber--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Pengetatan §7a.7 reframe/reaksi/sebab/selisih sumber | `selftest.py`, `test_taste.py` |
| [v0.24.1](../riwayat/v0.19-v0.25.md#v0241--28-des-2026-perbaikan-review-sonnet-tata-repo--patch-lock-dan-klaim-validasi-tidak-berubah) | 28 Des 2026 | Perbaikan review Sonnet tata repo | `test_cek_manifest.py` |
| [v0.24.0](../riwayat/v0.19-v0.25.md#v0240--28-des-2026-skor-empat-kanal-sesudah-render--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Skor empat kanal sesudah render | `test_taste.py` |
| [v0.23.4](../riwayat/v0.19-v0.25.md#v0234--28-des-2026-catatan-review-sonnet-ronde-3-loop-cloud-girl--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Catatan review Sonnet ronde-3 loop Cloud Girl | `test_campaign_rules_check.py`, `test_taste.py` |
| [v0.23.3](../riwayat/v0.19-v0.25.md#v0233--27-des-2026-catatan-review-sonnet-ronde-2-loop-cloud-girl--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Catatan review Sonnet ronde-2 loop Cloud Girl | `test_taste.py` |
| [v0.23.2](../riwayat/v0.19-v0.25.md#v0232--27-des-2026-catatan-review-sonnet-ronde-1-loop-cloud-girl--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Catatan review Sonnet ronde-1 loop Cloud Girl | `test_taste.py` |
| [v0.23.1](../riwayat/v0.19-v0.25.md#v0231--27-des-2026-peta-sambungan-pada-audio-menerus-audit-aturan-bertentangan--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Peta sambungan pada audio menerus, audit aturan bertentangan | `test_campaign_hunter.py`, `test_taste.py` |
| [v0.23.0](../riwayat/v0.19-v0.25.md#v0230--27-des-2026-suara-di-sambungan-peta-sambungan-katalog-dari-masalah--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Suara di sambungan, peta sambungan, katalog dari masalah | `fixtures/korpus_tujuh_klip.json` |
| [v0.22.0](../riwayat/v0.19-v0.25.md#v0220--27-des-2026-jl-cut-opsi-setara-bukan-teknik-baku--minor-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | J/L-cut opsi setara, bukan teknik baku | `test_taste.py` |
| [v0.21.0](../riwayat/v0.19-v0.25.md#v0210--27-des-2026-rasio-mengikuti-brieftarget-market--minor-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Rasio mengikuti brief/target market | `selftest.py` |
| [v0.20.0](../riwayat/v0.19-v0.25.md#v0200--27-des-2026-katalog-teknik-diperdalam-dari-artikel--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Katalog teknik diperdalam dari artikel | `test_taste.py` |
| [v0.19.0](../riwayat/v0.19-v0.25.md#v0190--27-des-2026-enam-aturan-kelengkapan-cerita--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Enam aturan kelengkapan cerita | `test_taste.py` |
| [v0.18.0](../riwayat/v0.13-v0.18.md#v0180--27-des-2026-laporan-sinyal-cut-presisi--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Laporan sinyal cut presisi | `test_cut_signals.py` |
| [v0.17.0](../riwayat/v0.13-v0.18.md#v0170--27-des-2026-leanscene-pendeteksi-utama-cut-engine--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | LeanScene pendeteksi utama cut engine | `test_shots_detect.py` |
| [v0.15.0](../riwayat/v0.13-v0.18.md#v0150--27-des-2026-sintesis-hook-sense--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Sintesis hook sense | `test_hook_kanal.py` |
| [v0.14.0](../riwayat/v0.13-v0.18.md#v0140--27-des-2026-prioritas-16-sintesis-review-keseluruhan--minor-keputusan-pemilik-menang-lock-lain-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Prioritas 1–6 sintesis review keseluruhan | `test_brief_audit_ketat.py`, `test_campaign_hunter.py`, `test_campaign_rules_check.py`, `test_campaign_tracker.py`, `test_papan.py`, `test_qc_p0.py`, `test_taste.py` |
| [v0.13.0](../riwayat/v0.13-v0.18.md#v0130--27-des-2026-editing-hook-cut-transisi-subtitle-bunyi-qc-retensi--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Editing: hook, cut, transisi, subtitle, bunyi, QC retensi | `selftest.py`, `test_taste.py` |
| [v0.12.6](../riwayat/v0.12.md#v0126--27-des-2026-qc-p0-kartu-yang-seharusnya-ada-kini-diperiksa--patch-satu-pengecualian-sempit-lock-56-disetujui-pemilik-lock-lain-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | QC P0: kartu yang SEHARUSNYA ada kini diperiksa | `selftest.py`, `test_qc_p0.py` |
| [v0.12.3](../riwayat/v0.12.md#v0123--22-des-2026-perbaikan-taste-dari-review-lensa-beegnyc-editing-taste--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 22 Des 2026 | Perbaikan taste dari review lensa beegnyc-editing-taste | `selftest.py`, `test_campaign_tracker.py` |
| [v0.12.2](../riwayat/v0.12.md#v0122--21-des-2026-alat-lokal-campaign--tambalan-fakta-operasional--atribusi--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 21 Des 2026 | Alat lokal campaign + tambalan fakta operasional + atribusi | `test_campaign_rank.py`, `test_campaign_rules_check.py`, `test_campaign_tracker.py`, `test_k9.py` |
| [v0.12.1](../riwayat/v0.12.md#v0121--20-des-2026-kode-v0115-yang-tertinggal-akhirnya-masuk-repo--patch) | 20 Des 2026 | Kode v0.11.5 yang tertinggal akhirnya masuk repo | `test_k9.py` |
| [v0.11.5](../riwayat/v0.9-v0.11.md#v0115--3-des-2026-sambungan-rencanarakit-story-and-shots--gerak--hening-di-mesin-k9--minor-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 3 Des 2026 | Sambungan rencana→rakit story-and-shots + gerak + hening di mesin K9 | `selftest.py`, `test_k9.py` |
| [v0.11.4](../riwayat/v0.9-v0.11.md#v0114--3-des-2026-perluasan-srt_timing-aturan-kartu-kartu_lint-ditegakkan-pada-sidecar--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 3 Des 2026 | Perluasan `srt_timing`: aturan kartu kartu_lint ditegakkan pada sidecar | `selftest.py` |
| [v0.11.3](../riwayat/v0.9-v0.11.md#v0113--3-des-2026-cek-timing-subtitle-sidecar-srt_timing-di-qc_all--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 3 Des 2026 | Cek timing subtitle sidecar `srt_timing` di qc_all | `selftest.py` |
| [v0.11.2](../riwayat/v0.9-v0.11.md#v0112--2-des-2026-nama-kanonik-script-forge--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 2 Des 2026 | Nama kanonik script-forge | `test_k9.py` |
| [v0.11.1](../riwayat/v0.9-v0.11.md#v0111--2-des-2026-templat-k9-dibetulkan-ke-sintaks-v21-sebenarnya--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 2 Des 2026 | Templat K9 dibetulkan ke sintaks v2.1 sebenarnya | `selftest.py`, `test_k9.py` |
| [v0.11.0](../riwayat/v0.9-v0.11.md#v0110--2-des-2026-jahitan-script-forge-diperbaiki--minor-kompatibel-mundur-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 2 Des 2026 | Jahitan script-forge diperbaiki | `selftest.py`, `test_k9.py`, `test_vod_tools.py` |
| [v0.10.0](../riwayat/v0.9-v0.11.md#v0100--2-des-2026-tiga-modul-sadur-konsep-autoclip-23--minor-kompatibel-mundur-semua-modul-opt-in-tidak-mengubah-lock-skillmd-maupun-klaim-validasi-k1k9) | 2 Des 2026 | Tiga modul sadur KONSEP AutoClip #23 | `selftest.py`, `test_caption_layout.py`, `test_k9.py`, `test_moment_score.py`, `test_speaker_crop.py`, `test_vod_tools.py` |
| [v0.9.0](../riwayat/v0.9-v0.11.md#v090--1-des-2026-k9-edutainmentdokumenter-youtube--kebersihan-repo--minor-kompatibel-mundur-tidak-mengubah-klaim-validasi-k1k8) | 1 Des 2026 | K9 Edutainment/dokumenter YouTube + kebersihan repo | `_testkit.py`, `k9_smoke.py`, `selftest.py`, `selftest_render.py`, `test_k9.py` |
| [v0.8.0](../riwayat/v0.1-v0.8.md#v080--25-nov-2026-fase-f11-jalur-landscape--minor-kemampuan-baru-kompatibel-mundur) | 25 Nov 2026 | Fase F11: jalur landscape | `selftest.py` |
| [v0.7.2](../riwayat/v0.1-v0.8.md#v072--25-nov-2026-fase-f4b4-laporan-f4b--lipatan-pelajaran-f4b-ke-resep-k7-dokumen-saja-tanpa-perubahan-kode) | 25 Nov 2026 | Fase F4b.4: laporan F4b + lipatan pelajaran F4b ke resep K7 | `selftest.py` |
| [v0.7.1](../riwayat/v0.1-v0.8.md#v071--25-nov-2026-fase-f58-putusan-review-opus-final-f57--koreksi-wajib-m1m6--10-nit-dokumen-saja-tanpa-perubahan-kode) | 25 Nov 2026 | Fase F5.8: putusan review Opus FINAL F5.7 + koreksi wajib M1–M6 + 10 nit | `selftest.py` |
| [v0.7.0](../riwayat/v0.1-v0.8.md#v070--24-nov-2026-fase-f109f109c-lembar-v3-diisi-penuh--override-klaim-oleh-user-dokumen-saja-tanpa-perubahan-kode) | 24 Nov 2026 | Fase F10.9/F10.9c: lembar V3 diisi penuh + override klaim oleh user | `selftest.py` |
| [v0.6.1](../riwayat/v0.1-v0.8.md#v061--24-nov-2026-fase-f108-putusan-review-opus-final-f10--koreksi-wajib-dokumen-saja-tanpa-perubahan-kode) | 24 Nov 2026 | Fase F10.8: putusan review Opus FINAL F10 + koreksi wajib | `selftest.py` |
| [v0.6.0](../riwayat/v0.1-v0.8.md#v060--23-nov-2026-merge-f910--k47-k3-tervalidasi-sebagian--resep-lengkap-k4k5k7--audit-k6-dokumen--kode-uji-tanpa-validasi-produksi-baru-tanpa-review-opus) | 23 Nov 2026 | Merge F9.10 + K47: K3 tervalidasi sebagian + resep lengkap K4/K5/K7 + audit K6; dokumen + kode uji, tanpa validasi produksi baru, tanpa review Opus | `selftest.py`, `selftest_render.py` |
| [v0.5.2-F9](../riwayat/v0.1-v0.8.md#v052-f9--23-nov-2026-fase-f9-validasi-k3-pada-vod-nyata-windah-gta-vi-lipatan-f910) | 23 Nov 2026 | Fase F9: validasi K3 pada VOD nyata Windah GTA VI; lipatan F9.10 | `selftest.py` |
| [v0.5.2-F8](../riwayat/v0.1-v0.8.md#v052-f8--23-nov-2026-batch-perbaikan-opus-final-f8-tanpa-claude) | 23 Nov 2026 | Batch perbaikan Opus FINAL F8 | `selftest.py` |
| [v0.5.1-F8](../riwayat/v0.1-v0.8.md#v051-f8--23-nov-2026-fase-f82f86-perbaikan-pasca-review-opus-final-f7-tanpa-claude) | 23 Nov 2026 | Fase F8.2–F8.6: perbaikan pasca-review Opus FINAL F7 | `selftest.py` |
| [v0.5.0-F6](../riwayat/v0.1-v0.8.md#v050-f6--22-nov-2026-fase-f6-perbaikan-kode--lipatan-dokumen-tanpa-claude) | 22 Nov 2026 | Fase F6: perbaikan kode + lipatan dokumen | `selftest.py`, `selftest_render.py` |
| [v0.4.2-fix-range](../riwayat/v0.1-v0.8.md#v042-fix-range--22-nov-2026-batch-perbaikan-renderpy-bug-range-full--k210-fail-format) | 22 Nov 2026 | Batch perbaikan render.py: bug range full / K2.10 FAIL format | `selftest_render.py` |
| [v0.4.0-draft](../riwayat/v0.1-v0.8.md#v040-draft--22-nov-2026-batch-d1d4-penutup-perbaikan-golden-ronde-3) | 22 Nov 2026 | Batch D1–D4, penutup perbaikan golden ronde 3 | `selftest.py`, `selftest_render.py` |
| [v0.3.0-draft](../riwayat/v0.1-v0.8.md#v030-draft--22-nov-2026-batch-c1c5-perbaikan-setelah-golden-ronde-2) | 22 Nov 2026 | Batch C1–C5, perbaikan setelah golden ronde 2 | `selftest.py` |
| [v0.2.0-draft](../riwayat/v0.1-v0.8.md#v020-draft--22-nov-2026-batch-a--b-perbaikan-setelah-golden-ronde-1) | 22 Nov 2026 | Batch A + B, perbaikan setelah golden ronde 1 | `selftest.py`, `selftest_render.py` |
