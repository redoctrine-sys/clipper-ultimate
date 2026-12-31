# Changelog lapisan/

Perubahan campaign berbayar dan Campaign Hunter. Naik: [changelog root](../changelog.md) · Folder: [README](README.md)

## v0.34.16 — 31 Des 2026

- `hunter/campaign-hunter.md` §2.2 butir 2 + §3.8 butir 2: budget tidak diketahui wajib dicari tahu dari halaman campaign asli (isi `sisa_budget_usd` + `budget_sumber {url_halaman, dicek_pada, bukti}`, jalankan ulang rekomendasi); halaman asli tidak menampilkan/tidak akses/<$150 = tetap di luar, slot kandidat berikutnya, kekurangan apa adanya. `campaign/campaign-rewards.md` angka berlaku diselaraskan.

## v0.34.15 — 31 Des 2026

- Hunter 60 YouTube + 60 TikTok terpisah diseragamkan (§3.8/judul/riwayat), skor per daftar platform, warming TikTok+YouTube; campaign-rewards angka berlaku + maks 2/jam; banner Meta/X diskip di aturan-akun/setup/pola-algoritme; manifest campaign kunci syarat duplikat digabung.

## v0.34.11 — 30 Des 2026

- playbook §5 aturan posting geo: 1–2 hashtag lokal geo target brief dalam jatah 4–5 hashtag caption + jam posting jam aktif audiens geo target (jendela brief dikonversi WIB, dicatat formulir gerbang); geo tidak bisa dipaksa caption/hashtag, risiko %geo dicatat apa adanya; larangan eksplisit brief menang.

## v0.34.10 — 30 Des 2026

- `hunter/campaign-hunter.md` §2.3 + §3.8: perangkingan terpisah per platform (daftar YouTube 60 + TikTok 60 kandidat sort by platform, Meta diskip) dan eksekusi maks 5 post/hari per platform total maks 10/hari (keputusan pemilik 30 Des 2026 malam), stok siap minimum 20; `campaign/campaign-rewards.md` + `campaign/playbook-clipper-sukses.md` diselaraskan.

## v0.34.9 — 30 Des 2026

- `hunter/campaign-hunter.md` §2.3: bobot platform perangkingan (YouTube 1,5×, TikTok 1,0×, Meta 0/diskip), dasar n=2 pasangan klip sama 30 Des 2026, tinjau ulang ≥10 pasangan.

## v0.34.7 — 30 Des 2026

- `hunter/campaign-hunter.md` §3.8 butir 10: target posting 10/hari (28 Des) diganti maks 5 post/hari TOTAL lintas platform/akun (keputusan pemilik 30 Des 2026), stok siap minimum 10, corong disesuaikan; `campaign/campaign-rewards.md` + `campaign/playbook-clipper-sukses.md` diselaraskan. Rekomendasi 60 kandidat (10 per kombinasi top 6 + pengisi) tidak berubah.

## v0.34.5 — 29 Des 2026

- `campaign/manifest.json`: perintah gerbang + pra-upload memuat `--brief brief-lengkap.md`, syarat S12 menyebut checklist brief mendetail, templat checklist brief terdaftar.

## v0.34.4 — 29 Des 2026

- `campaign/manifest.json`: perintah gerbang posting + pra-upload memuat `--ledger-posting` dan `--delegasi` (anti-ban + anti-lupa v0.34.4), syarat pintu S12 menyebut izin pemilik default TAHAN, rate limit [T], delegasi digenerate formulir, stop condition; templat ledger posting terdaftar.

## v0.34.1 — 29 Des 2026

- `campaign/campaign-rewards.md` + `campaign/manifest.json`: perintah pra-upload lengkap satu pintu termasuk `scripts/campaign/posting_gate.py`, versi disamakan (N3).

## v0.34.0 — 29 Des 2026

- Enam dokumen campaign pindah dari `references/` ke `campaign/`, tiga dokumen Hunter ke `hunter/`.
- `loop-negara-bahasa.md` pindah dari root ke `hunter/`.

## Riwayat sebelum v0.34.0

Tiap baris menautkan entri lengkapnya. Kolom berkas diisi dari berkas yang disebut entri atau berubah di commit versi itu, ditulis dengan letak sekarang.

| Versi | Tanggal | Perubahan | Berkas |
|---|---|---|---|
| [v0.33.7](../riwayat/v0.33.md#v0337--28-des-2026-malam) | 28 Des 2026 | Aturan musik: banner, lirik, potong di batas frasa | `campaign/playbook-clipper-sukses.md` |
| [v0.33.5](../riwayat/v0.33.md#v0335--28-des-2026-brief-lengkap--checklist--qc-wajib-sebelum-produksi--patch-lock-dan-klaim-validasi-k1k10-tidak-berubah) | 28 Des 2026 | Brief lengkap + checklist + QC wajib sebelum produksi | `campaign/playbook-clipper-sukses.md` |
| [v0.33.4](../riwayat/v0.33.md#v0334--28-des-2026-perbaikan-review-sonnet-repo--patch-lock-dan-klaim-validasi-k1k10-tidak-berubah) | 28 Des 2026 | Perbaikan review Sonnet repo | `campaign/campaign-rewards.md`, `hunter/manifest.json` |
| [v0.33.3](../riwayat/v0.33.md#v0333--28-des-2026-rekomendasi-hunter-60-kandidat-pelonggaran-terbatas--pengisi-nichebahasa-lain--patch-lock-dan-klaim-validasi-k1k10-tidak-berubah) | 28 Des 2026 | Rekomendasi Hunter 60 kandidat: pelonggaran terbatas + pengisi niche/bahasa lain | `campaign/setup-akun-clipper.md`, `hunter/campaign-hunter.md` |
| [v0.33.2](../riwayat/v0.33.md#v0332--28-des-2026-rekomendasi-hunter-10-per-kombinasi-top-6--target-posting-10hari--patch-lock-dan-klaim-validasi-k1k10-tidak-berubah) | 28 Des 2026 | Rekomendasi Hunter 10 per kombinasi top 6 + target posting 10/hari | `hunter/campaign-hunter.md` |
| [v0.33.1](../riwayat/v0.33.md#v0331--28-des-2026-aturan-umum-source-video-di-atas-720p-semua-use-case--patch-lock-dan-klaim-validasi-k1k10-tidak-berubah) | 28 Des 2026 | Aturan umum: source video di atas 720p semua use case | `campaign/setup-akun-clipper.md`, `hunter/campaign-hunter.md` |
| [v0.32.2](../riwayat/v0.26-v0.32.md#v0322--28-des-2026-koreksi-lingkup-rekomendasi-5-post-hanya-top-6-kombinasi-niche--bahasa--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Koreksi lingkup: rekomendasi 5 post hanya top 6 kombinasi niche × bahasa | `campaign/setup-akun-clipper.md`, `hunter/campaign-hunter.md` |
| [v0.32.1](../riwayat/v0.26-v0.32.md#v0321--28-des-2026-koreksi-rekomendasi-5-post-per-kombinasi-niche--bahasa--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Koreksi: rekomendasi 5 post per kombinasi niche × bahasa | `hunter/campaign-hunter.md` |
| [v0.32.0](../riwayat/v0.26-v0.32.md#v0320--28-des-2026-rekomendasi-5-post-harian-hunter-per-niche-dan-negara--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Rekomendasi 5 post harian Hunter per niche dan negara | `hunter/campaign-hunter.md` |
| [v0.31.0](../riwayat/v0.26-v0.32.md#v0310--28-des-2026-gerbang-kelayakan-sebelum-produksi-campaign--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Gerbang kelayakan sebelum produksi campaign | `campaign/playbook-clipper-sukses.md` |
| [v0.25.0](../riwayat/v0.19-v0.25.md#v0250--28-des-2026-pengetatan-7a7-reframereaksisebabselisih-sumber--minor-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 28 Des 2026 | Pengetatan §7a.7 reframe/reaksi/sebab/selisih sumber | `campaign/campaign-rewards.md` |
| [v0.23.1](../riwayat/v0.19-v0.25.md#v0231--27-des-2026-peta-sambungan-pada-audio-menerus-audit-aturan-bertentangan--patch-lock-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Peta sambungan pada audio menerus, audit aturan bertentangan | `campaign/campaign-rewards.md` |
| [v0.14.0](../riwayat/v0.13-v0.18.md#v0140--27-des-2026-prioritas-16-sintesis-review-keseluruhan--minor-keputusan-pemilik-menang-lock-lain-dan-klaim-validasi-k1k9-tidak-berubah) | 27 Des 2026 | Prioritas 1–6 sintesis review keseluruhan | `campaign/campaign-rewards.md`, `campaign/setup-akun-clipper.md`, `hunter/payout-papan.md` |
| [v0.12.5](../riwayat/v0.12.md#v0125--26-des-2026-audit-rapih-repo-selaraskan-pertentangan-isi--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 26 Des 2026 | Audit rapih repo: selaraskan pertentangan isi | `campaign/aturan-akun-clipper.md`, `campaign/campaign-pertama-cloud-girl.md`, `campaign/campaign-rewards.md`, `campaign/playbook-clipper-sukses.md`, `campaign/pola-algoritme-media.md`, `campaign/setup-akun-clipper.md`, `hunter/campaign-hunter.md`, `hunter/hunter-sumber-lain.md`, `hunter/loop-negara-bahasa.md` |
| [v0.12.4](../riwayat/v0.12.md#v0124--26-des-2026-playbook-clipper-sukses-dari-riset-127-sumber--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 26 Des 2026 | Playbook clipper sukses dari riset 127 sumber | `campaign/playbook-clipper-sukses.md` |
| [v0.12.2](../riwayat/v0.12.md#v0122--21-des-2026-alat-lokal-campaign--tambalan-fakta-operasional--atribusi--patch-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 21 Des 2026 | Alat lokal campaign + tambalan fakta operasional + atribusi | `campaign/campaign-rewards.md` |
| [v0.12.0](../riwayat/v0.12.md#v0120--20-des-2026-lapisan-bisnis-campaign-berbayar-dari-clipping-rewards--minor-tidak-mengubah-lock-maupun-klaim-validasi-k1k9) | 20 Des 2026 | Lapisan bisnis campaign berbayar dari clipping-rewards | `campaign/campaign-rewards.md` |
