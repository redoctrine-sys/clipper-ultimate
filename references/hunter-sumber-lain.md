# Hunter: platform, open source, dan sumber web lain ([T])

> Riset publik 23 Des 2026, tanpa login/kredensial, tidak join/submit.
> Status **[T] belum divalidasi produksi** — CliperClip + semua papan kandidat layak sudah ditambahkan ke `scripts/campaign_hunter.py` 23 Des 2026 [T] (lihat vonis per baris); vonis tambah/pantau/
> tolak adalah rekomendasi riset, keputusan = Skipper. Tata kelola
> `campaign-rewards.md` §0 menang. Papan yang sudah tercakup:
> Content Rewards, Clipster, Vyro, Whop Bounties, konten.com,
> TernakKlip, Lynk [T] (`campaign-hunter.md` §1).
>
> Tanda bukti: **[R]** terverifikasi dari halaman resmi platform/repo
> pada hari riset; **[T]** klaim sekunder/README/agregator, belum
> diuji sendiri. Angka CPM/RPM agregator bukan tarif resmi platform.

## 1. Platform campaign lain

| Platform + URL | Model bayaran | Publik/API tanpa login? | Payout ke Indonesia | Vonis |
|---|---|---|---|---|
| **CliperClip** (ID) https://cliperclip.com/campaign | CPM Rp1.000–5.000/1rb views, 13 campaign live; juga per video + bonus; tanpa potongan clipper [R] | **Ya, terbaik**: /campaign ter-fetch utuh (brand, tarif, sisa budget %) [R] | Bank ID/e-wallet DANA/GoPay/OVO/ShopeePay; min Rp10rb pertama lalu Rp50rb; tahan 5 hari [R]; tanpa min followers | **TERPASANG [T] 23 Des 2026** — SSR publik, payout ID jelas; 13 campaign terambil, lihat campaign-hunter.md §1.6 |
| **Clippo** (ID) https://clippo.id/ | CPM per campaign, contoh Rp3.500/1rb, rentang Rp1.000–6.000 [T]; fee konversi tier 13%→0% + PPh 21 [T] | **Sebagian**: detail campaign ter-fetch publik (tarif, brief, platform) [R]; enumerasi daftar perlu strategi URL | Min tarik Rp100rb, KYC KTP+selfie, bank/e-wallet ID [T]; min 10 followers, klip ≥1.000 views | **TERPASANG [T] 23 Des 2026** — API publik api.clippo.id/v1/campaigns, 56 campaign terambil |
| **AyoKlip** (ID) https://ayoklip.com | Per video disetujui + bonus views; fee 5% [R/T] | **Ya**: halaman misi individual publik (slot, tenggat, platform) [R]; nominal tidak tampil di halaman yang dibuka | Rekening/e-wallet ID; min tarik Rp50rb vs Rp10rb — konflik sumber [T] | **TERPASANG [T] 23 Des 2026** — kartu /misi terbaca, 5 misi (semua selesai/penuh hari itu); per-video gugur gerbang CPM apa adanya |
| **CLIPPING / Clipping.net** (global) https://clipping.net/creators | CPM per 100rb views, umum $30–60/100rb ($0,30–0,60/1rb), rentang $0,10–3,00/1rb [T]; klip >1.000 views baru dihitung [R] | **Sebagian**: direktori publik disebut resmi (clipping.net/c/discover) [R], kartu campaign belum terbaca di fetch teks | PayPal/USDT/USDC per campaign [R]; tanpa bank ID; tanpa followers/lamaran | **DICOBA, TIDAK TERBACA 23 Des 2026** — /c/discover HTTP 429 Vercel Security Checkpoint; hunter mencatat bukti tiap run, tetap pantau |
| **Ssemble Clip Rewards** (global) https://www.ssemble.com | CPM per campaign, modus $1/1rb dari 901 campaign aktif (6 Des 2026); klip ≥1.000 views, payable 5 hari [R] | **Sebagian**: agregat tarif publik [R]; board di app; banyak campaign partner Content Rewards/Clipster [T] — risiko duplikasi | **Stripe min $10, Indonesia eksplisit termasuk 51 negara payout** [R]; klip wajib dibuat di editor Ssemble [R] | **TERPASANG [T] 23 Des 2026** — liveCampaigns publik 156, 130 duplikat nama persis Content Rewards dibuang dedupe antar-papan |
| TryBuzzer (ID) https://www.trybuzzer.com | CPM kebanyakan Rp3.000–10.000/1rb; potongan 20% + fee tarik [R] | Lemah: beranda hanya showcase 4 campaign [R]; daftar penuh di /bounty & app, submit wajib Discord [R] | E-wallet/bank ID, min Rp50rb [R]; tanpa min followers | **TERPASANG [T] 23 Des 2026** — initialCampaigns tertanam di /bounty publik, 184 campaign terambil |
| Wefluence (ID) https://wefluence.id/kreator | CPM clipping Rp1.000–17.000/1rb; fee tarik 5% [R/T] | Tidak terlihat daftar campaign publik; tarif terlihat sesudah daftar [R] | Bank ID, min Rp50rb (Rp20rb 30 hari pertama) [T] | PANTAU — dicoba fetch publik tiap run, inventaris tidak terbaca tanpa akun (bukti di meta snapshot) |
| Vues https://growthr.com/resources/vues-clipping/ | CPM per campaign, contoh $3/1rb [T] | Tidak: brief di app iOS [T] | Bank/USDC via Stripe; ToS: brand yang wajib bayar, Vues tidak memegang dana [T] | PANTAU — dicoba fetch publik tiap run, feed campaign di app, tidak terbaca; jaminan bayar lemah |
| viral.app (UGC job board) https://viral.app/docs/creators/faq | Per job: per video/CPM/gaji/bonus [R] | Sebagian: bayaran tampil sebelum daftar, nama brand sesudah [T] | Talentir 180+ negara, bank/PayPal/stablecoin [R]; campaign IDR tidak bisa via Talentir [R] | **TERPASANG [T] 23 Des 2026** — kartu job publik /creators/ugc-jobs, 107 job; per-video/bulanan, gugur gerbang CPM apa adanya |
| Game of Creators (India/global, versi ES) https://www.gameofcreators.com/creators | CPM/leaderboard pool/milestone/dual [R] | Lemah: browse sesudah daftar [R] | Min $5; luar India hanya crypto Solana/BSC [R] | PANTAU — dicoba fetch publik tiap run, inventaris di balik akun (/campaigns 404) |
| Clipeamos (Spanyol) https://www.clipeamos.com | CPM per campaign, contoh €0,60/1rb [T]; komisi clipper 0% [R] | Tidak terlihat daftar publik; campaign di app web | Min $50, transfer/PayPal/USDC Solana [R] | PANTAU — dicoba fetch publik tiap run, campaign di app sign-in; celah Spanyol nyata, hunter buta inventaris |
| Clippers Flow (Spanyol/LatAm) https://clippersflow.com/ | CPM mulai $1/1rb; komisi 7% terpotong di saldo [R] | Tidak: app + approval tim dulu [R/T] | Min $20 via Morse/Binance/USDC [R] | PANTAU — dicoba fetch publik tiap run, app login + approval; inventaris tidak terbaca |
| Partipost (Asia Tenggara) https://partipost.zendesk.com | Per post disetujui, kisaran $5–150 [T], bukan CPM views | Tidak: campaign hanya di app | Bank transfer min $5, fee 5% [R]; Indonesia pasar resmi [T] | PANTAU — dicoba fetch publik tiap run, campaign di app (zendesk 403); endorsement per post |
| contentmarkt (Jerman) https://contentmarkt.de/en/hilfe | CPM tetap per 1.000 views; fee 18% [R] | Tidak: tarif sesudah registrasi [T] | Min €10; model baru hanya alamat + pajak Jerman [R] | **TOLAK** untuk hunter ID — gerbang pajak/alamat DE |
| ClipHub (Belanda) https://cliphub.nl/clipping | CPM €0,75–5/1rb, rata-rata ±€1; maks ±€200–250/klip [R] | Tidak: campaign di balik akun [R] | **Hanya IBAN/SEPA**, tanpa PayPal/crypto [R] | **PANTAU via relay Payoneer** — SEPA-only, cair lewat IBAN virtual Payoneer (lihat Relay payout di bawah) |
| Noise/Kale/Infinite (per-view apps) | Per view | — | Wilayah US/Kanada/UK/Australia saja [T] | **TOLAK** — payout tidak menjangkau ID |
| Ombrie (DE) | Clipping | — | Clipper eksklusif DACH [R] | **TOLAK** — tertutup wilayah |
| Clipping.io | Tidak mempublikasikan tarif/minimum [T] | — | Tidak jelas | **TOLAK** — data tidak cukup untuk hunter |

Bacaan: tambahan termurah dan paling langsung adalah **CliperClip**
(daftar publik utuh), lalu **Clippo** (detail publik, perlu enumerasi
URL), lalu **Clipping.net/Ssemble** untuk inventaris global dengan
dedupe. Papan Spanyol (Clipeamos/Clippers Flow) mengonfirmasi celah
bahasa Spanyol itu pasar nyata, tapi inventarisnya app-only — hunter
tidak bisa membacanya tanpa akun, jadi tetap pantau. Papan Jerman/
Belanda justru tertutup payout/pajak untuk peserta Indonesia.

## 2. Open source

Tidak ditemukan scraper papan campaign open-source yang matang dan
terawat khusus Content Rewards/Clipster — discovery sendiri tetap
aset utama hunter. Yang bisa diserap: dataset pasar terbuka, kerangka
skor, library bahasa, pola ledger. Lisensi/bintang/commit
terverifikasi dari halaman repo 23 Des 2026; klaim fungsi README [T].

| Repo | Fungsi relevan | Lisensi | Aktivitas | Sadur/pakai |
|---|---|---|---|---|
| [ClippingAlpha/clipping-market-data](https://github.com/ClippingAlpha/clipping-market-data) | Arsip harian pasar clipping: ClipCPM Index (kuartil rate/1K per app & tipe), campaign aktif per bulan, snapshot JSON harian (budget left, niche, median budget-days) | **CC-BY-4.0** | 68 commit, update 22 Des 2026, Action harian | **Data boleh dipakai** dengan atribusi; skema + metode index boleh disadur. Pembanding eksternal celah niche/bahasa |
| [jasonc00person/gta6-clipping-machine](http://github.com/jasonc00person/gta6-clipping-machine) | Ranking campaign: `score = rate × room (budget left ÷ clippers) × floor (views-to-pay) × freshness × fit` [T] | **MIT** (font terpisah SIL OFL, jangan disalin) | 20 commit, 12★, Nov 2026 | Kode boleh dipakai; rumus ranking paling dekat dengan expected + views-to-pay hunter |
| [social-media-skills/ai-clipping-skill](https://github.com/social-media-skills/ai-clipping-skill) | Ledger submission/earnings, cek budget sebelum cut/post, payout per platform dgn minimum/cap/fee [T] | **MIT** | 1 commit, 48★, Nov 2026 | Kode boleh dipakai; pola ledger relevan untuk tracking earnings |
| [ragsdrake/clipping-skill](https://github.com/ragsdrake/clipping-skill) | `rank.py` dari scrape Content Rewards, `scan.py` flag country-gate & signup-trap di brief, `perf.py` cek payout bar 24 jam [T] | **MIT** | 1 commit, 0★ | Sadur idenya (scan brief untuk gate negara); kualitas tak teruji |
| [ClippingAlpha/awesome-clipping](https://github.com/ClippingAlpha/awesome-clipping) | Daftar kurasi platform + campaign finder + open data | **CC0-1.0** | 3 commit, update Okt 2026 | Bebas dipakai; daftar sumber discovery |
| [ClippingAlpha/clippingalpha-mcp](https://github.com/ClippingAlpha/clippingalpha-mcp) | Docs MCP hosted: search_campaigns, analytics, board_summary, Alpha Score (pay setelah fee, approval odds, budget runway) [T] | MIT untuk isi repo; layanan/data tunduk terms mereka | 3 commit | **Bukan kode** — hanya docs; MIT tidak memberi hak atas data/layanan. Inspirasi faktor ranking saja |
| [thenish444/ViralASAP](https://github.com/thenish444/ViralASAP/) | CLI intake Whop/Vyro, tracking aturan, submission tracker, ranker view velocity [T] | **MIT** | 1 commit, 0★ | Boleh dibaca idenya; klaim terlalu luas untuk 1 commit, jangan jadi fondasi |
| [pemistahl/lingua-py](https://github.com/pemistahl/lingua-py) | Deteksi bahasa teks pendek/campuran, 75 bahasa, akurat di frasa pendek | **Apache-2.0** | ±1.827★, rilis v2.2.0 Mar 2026 | **Library boleh dipakai**; kandidat mengganti heuristik `bahasa_terdeteksi` untuk judul 3–6 kata |
| [LlmKira/fast-langdetect](https://github.com/LlmKira/fast-langdetect) | Deteksi bahasa fastText lid.176, 176 bahasa, model lite offline [T klaim kecepatan] | **MIT** kode; **model CC BY-SA 3.0** | 327★, 16 release | Cadangan lingua; akurasi turun di teks sangat pendek; lisensi model terpisah |
| [streamlit/streamlit](https://github.com/streamlit/streamlit) | Framework dashboard lokal Python murni | **Apache-2.0** | 46.925★, sangat aktif | Pilihan bila dashboard naik kelas dari server stdlib sekarang |

Ditolak/hati-hati: **subuwithasuu/clipping-autopilot** — alert-nya
persis pola hunter tapi lisensi tidak terverifikasi; tanpa lisensi =
tidak boleh disalin, hanya amati perilaku publiknya.
**rishaan1402/opensource-clipping-autopilot** — discovery video
Creative Commons, bukan papan campaign; lisensi tak terkonfirmasi.

## 3. Web/sumber data pendukung

Bayaran campaign ≠ RPM platform. RPM organik berguna sebagai floor/
opportunity cost dan sanity check views-to-pay. TikTok/Meta/X tidak
menerbitkan tabel RPM resmi per negara — angka agregator [T].

| Sumber + URL | Data | Akses | Kegunaan hunter | Status |
|---|---|---|---|---|
| AIR Media-Tech Shorts RPM https://air.io/en/monetization/what-rpm-can-you-expect-from-shorts-in-2026 | Shorts RPM per negara penonton: US $0,328, DE $0,163, FR $0,102, BR $0,045, MX $0,040, IN $0,008 per 1K engaged views | Gratis, manual/scrape | Floor YouTube per bahasa: penonton Jerman ~4× Meksiko | Metodologi terverifikasi (channel partner AIR); angka sampel, bukan tarif resmi |
| Dynamoi YouTube RPM https://dynamoi.com/data/youtube-adsense-rpm | RPM 81 pasar: US $4,42, **NL $2,82**, DE $2,70, rata-rata $1,98/1K | Gratis, manual | Satu-satunya yang memuat Belanda eksplisit: celah NL bukan karena RPM rendah | [T] agregat, jumlah channel tidak diungkap |
| SRYTV TikTok pay by country https://www.srytv.com/2026/11/how-much-does-tiktok-pay-per-1000-views.html | Creator Rewards hanya 8 negara (US/UK/DE/FR/JP/KR/BR/MX); RPM tipikal US ~$0,85, DE ~$0,62, MX ~$0,30/1K qualified | Gratis, manual | **Kunci celah bahasa**: Spanyol & Belanda di luar program (tanpa floor organik), Jerman & Meksiko di dalam | [T] benchmark laporan kreator; TikTok tanpa tabel resmi |
| ShortStack IG/FB pay https://shortstack.tools/answers/how-much-does-instagram-reels-pay/ | IG tanpa revenue-share Reels; FB Content Monetization invite-only | Gratis, manual | Celah Facebook = akses invite-only, bukan CPM tinggi; ranking FB jangan dihukum RPM organik ~nol | Fakta program terverifikasi via rujukan Meta |
| X payout rates https://xpayoutcalculator.com/payout-rates/ | X tanpa rate resmi; program baru hanya qualified impressions Premium, konten original | Gratis, manual | Diskonto risiko originality campaign X; angka RPM lama tidak berlaku | [T] angka; basis qualified impressions konsisten |
| DataReportal https://datareportal.com/reports | Ad reach per platform per negara, demografi | Gratis headline; granular berbayar | Denominator views realistis per bahasa/platform | Kompilasi Kepios/GWI; ad reach ≠ MAU |
| Socialinsider benchmarks https://www.socialinsider.io/social-media-benchmarks | Engagement: TikTok 3,70%→2,50% Q3 2026, IG 0,48%, FB 0,15%, X 0,12% | Gratis ringkasan; dashboard berbayar | Koreksi celah Facebook: kompetisi sepi tapi distribusi per follower ~25× di bawah TikTok → diskon probabilitas views | Metodologi terverifikasi (198 jt post); formula antar-platform beda |
| TikTok Creative Center (pindah) https://socialdatamcp.com/blog/tiktok-creative-center-not-working | Tren sound/hashtag per negara kini di ads.tiktok.com, sebagian hilang/login | Manual login; API pihak ketiga berbayar [T] | Jangan janjikan feed tren otomatis gratis | Perpindahan terverifikasi |
| Buffer trending IG audio https://buffer.com/resources/trending-instagram-audio/ | Cara menemukan trending audio Reels | Manual di app; dashboard US-only | Sound Reels bahasa celah harus manual akun lokal | Panduan fitur terverifikasi |
| Pexels API https://help.pexels.com/hc/en-us/articles/360042327714-Does-Pexels-offer-an-API | API stok video gratis, lisensi tanpa atribusi | **API** gratis (limit [T]) | Tandai campaign stock-feasible; simpan bukti lisensi per klip | API terverifikasi resmi |
| Openverse API https://api.openverse.org/v1 | CC gambar+audio, filter commercial; **tidak ada video** | **API** gratis | Musik/sfx CC dengan atribusi terstruktur; CC BY-NC dilarang untuk campaign berbayar | [T] ringkasan; lisensi per item cek sendiri |
| Wikimedia Commons free video https://commons.wikimedia.org/wiki/Commons:Free_media_resources/Video/en | Direktori video bebas (Prelinger, NASA/ESO, dll) | Manual + Commons API | Footage arsip/edutainment; Prelinger tidak semua public domain | Direktori terverifikasi; lisensi per item |
| YouTube copyright tools https://support.google.com/youtube/answer/9245819 | Checks Content ID saat upload private/unlisted | Manual Studio | Cek originality pra-submit YouTube; bersih ≠ lisensi | Resmi Google |
| AudD https://audd.io | Fingerprint musik lintas platform | API berbayar, trial terbatas | Cek musik klip sebelum submit; ±$0,025/klip 60 dtk [T] masuk biaya expected | [T] klaim vendor; identifikasi saja, bukan status lisensi |

Ditolak: agregator RPM TikTok yang memberi angka untuk negara
non-program (TikNoMark/VidSaveTik/TokValue — saling bertentangan,
tanpa metodologi); CPM Facebook/Instagram blog lama yang mencampur
bonus Reels Play yang sudah dihentikan; asumsi Prelinger/Archive.org
= public domain semua; daftar trending sounds blog (basi, per negara
beda).

## 4. Implikasi untuk hunter

1. **Tambah papan termurah dulu**: CliperClip (publik utuh, terpasang [T] 23 Des 2026), Clippo
   (detail publik), AyoKlip (misi publik) — ketiganya Indonesia,
   payout bank/e-wallet lokal, tanpa followers. Lalu Clipping.net/
   Ssemble global dengan dedupe terhadap Content Rewards/Clipster.
2. **Benchmark eksternal**: dataset CC-BY ClippingAlpha sebagai
   pembanding median CPM/budget-days per niche, supaya celah bahasa/
   media hunter punya lawan ukur di luar snapshot sendiri.
3. **Bahasa**: lingua-py (Apache-2.0) kandidat mengganti heuristik
   kata kunci untuk judul pendek; Spanyol dipecah Spanyol vs
   Meksiko/LatAm dalam skor celah (floor TikTok beda), Jerman
   dipasang floor premium, Belanda premium harga tapi denominator
   views kecil.
4. **Facebook**: naikkan skor kompetisi, turunkan probabilitas
   views (engagement 0,15% + unoriginal dideproritaskan) — expected
   Facebook harus membawa faktor distribusi, bukan hanya $/1K.
5. **X**: diskonto risiko originality terbesar; jangan pakai RPM
   lama.
6. Semua penambahan tetap [T] sampai campaign nyata cair; endpoint
   papan baru wajib diuji fetch publik dulu sebelum masuk hunter,
   dan tidak ada login/join/submit otomatis (§0).

## Relay payout IBAN/SEPA (dikunci Skipper, 23 Des 2026)

Papan yang hanya membayar IBAN/SEPA (mis. ClipHub Belanda) **tidak mati total**
untuk peserta Indonesia: cairkan lewat relay rekening virtual **Payoneer** —
receiving account EUR lokal ber-IBAN SEPA atas nama sendiri, papan mentransfer
seperti ke rekening Eropa biasa, saldo ditarik ke bank Indonesia (biasanya
≤24 jam; biaya konversi ±2% [T]). Wise tidak diandalkan untuk ini: akun
multi-currency dan IBAN Eropa untuk alamat Indonesia dibatasi regulasi [T].
Syarat: IBAN atas nama yang sama dengan akun campaign. Vonis ClipHub berubah
dari TOLAK menjadi **PANTAU via relay Payoneer**; celah Belanda tetap dicatat
dengan potongan margin relay. Sumber: payoneer.com/receiving-accounts.

## Clipping.net via cloud browser (23 Des 2026)

Fetch script kena HTTP 429 Vercel Security Checkpoint, tetapi **cloud browser
tembus**: checkpoint lewat otomatis, direktori https://clipping.net/c/discover
terbuka tanpa login — 13 campaigns, 123 live bounties. Tarif per 100rb views:
umum $30–150/100rb ($0,30–1,50/1rb), tertinggi Brandon Joe Williams $150/100rb;
beberapa model pool (Kick Hispano $75.000 pool, Sketch $5.000 pool). Sisa budget
tidak tampil di kartu. Karena jalurnya browser, bukan endpoint script, papan ini
dicek manual/berkala lewat browser, bukan snapshot harian otomatis [T].
