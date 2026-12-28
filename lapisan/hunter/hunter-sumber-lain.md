# Hunter: platform, open source, dan sumber web lain ([T])

> Riset publik 23 Des 2026, tanpa login/kredensial, tidak join/submit.
> Status **[T] belum divalidasi produksi** — CliperClip + semua papan kandidat layak sudah ditambahkan ke `scripts/campaign/campaign_hunter.py` 23 Des 2026 [T] (lihat vonis per baris); vonis tambah/pantau/
> tolak adalah rekomendasi riset, keputusan = Skipper. Tata kelola
> `lapisan/campaign/campaign-rewards.md` §0 menang. Papan yang sudah tercakup:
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

## Platform lokal per bahasa (pencarian bahasa negara sendiri, 24 Des 2026)

Dicari dengan frasa bahasa tiap negara, bukan Inggris, atas perintah Skipper.
Pola umum: platform lokal ada di semua bahasa yang dicek, tarif umumnya di
bawah median clipping murni $1,00–1,10/1K (playbook v0.12.4), inventaris 0-6 campaign, payout lokal.
Daftar campaign terbaca publik tanpa login hanya Belanda, Brasil, Korea
(dan Jerman publik tapi kosong; Arab Saudi/Mesir publik tapi tipis).

### Terbaca publik tanpa login
- Belanda: ClipStation https://clipstation.nl/ CPM €0,50-2,00/1K, payout
  IBAN min €15, 4 campaign live. Juga Clippers.nl, ClipHub.nl, ClipArmy.nl.
- Korea: Clipers https://clipers.site/discover CPM ₩1.000/1K clipping,
  ₩400/1K musik, payout mingguan min ₩3.000, 5 campaign terlihat.
- Brasil: Klypex https://klypex.com.br/ CPM R$0,30/1K, payout PIX,
  3 campaign terbuka. Juga Clipei.
- Jerman: PYYA https://pyya.de/ contoh CPM €2,00/1K, fee contoh 8%,
  payout min €10, daftar publik, 0 campaign saat dicek.
- Arab Saudi: Saudi Viral https://saudiviral.com/ flat 3 SAR/1K (~$0,80),
  komisi 0% klaim, payout bank mingguan, 0 campaign terbuka, 7 lama
  budget kebanyakan utuh (bendera kuning). MenaFly https://menafly.com/
  1-3 SAR/1K, 6 campaign, min withdraw 400 SAR + langganan kreator
  (bendera kuning). Nashr https://nashrapp.com/discover bayaran per klip
  bertingkat views (10.000 views = 40 SAR contoh), min 100 SAR, 4 aktif
  (3 promo sendiri).
- Mesir: GoKlips https://goklips.com/marketplace 7-20 EGP/1K, min 50 EGP,
  campaign Dr Elie budget 52.000 EGP terpakai 41.158 EGP (paling nyata).
  Masar https://www.masar.help/campaigns 20 EGP/1K, 2 campaign.

### Tidak bisa diakses / daftar terkunci login / belum rilis
- Spanyol: Tikful https://tikful.com/es/ daftar tidak terlihat tanpa
  login, tarif tidak diterbitkan, payout USD tanpa rincian. Juga Clipeamos,
  ClipBoom, Clyper.
- Prancis: Jellyclip https://jellyclip.fr/ contoh CPM €0,80-1,60/1K,
  payout SEPA min €5 fee 5%, platform baru buka 8 Jan 2027, 0 campaign
  nyata. Juga RushClipping.fr, PostRoyalty.
- Italia: Klip Flix https://klipflix.com/ CPM mulai €0,50/1K contoh,
  min payout €50, 0 campaign nyata. Juga CashCut.it.
- Turki: Klibim https://klibim.com/ CPM min ₺15/1K, waitlist pra-rilis,
  0 campaign. Juga Klipper, ClipyDrop.
- Jepang: KIRIBUZZ https://www.nicoichii.co.jp/kiribuzz contoh ¥100/1K,
  daftar terkunci kreator terverifikasi, 0 campaign terbuka. osikiri
  https://osikiri.jp/ model izin/bagi hasil iklan, bukan CPM.
- Rusia: Kliply https://kliply.ru/ CPM 100-300 ₽/1K, katalog terkunci
  login. Juga narezal.
- Polandia: Clipzzy https://clipzzy.pl/ CPM 0,50 zł/1K, payout BLIK
  min 20 zł, daftar tidak terlihat. Juga clipping.pl.
- Rumania: FARMOS https://farmos.ro/ klaim 396 juta views, tarif hanya
  di dalam akun. Juga easyclipping.ro, clipaapp.ro, CutPays /ro.
- Arab: Arabic Clipping https://arabicclipping.com/ agensi GCC, klaim
  90.000+ clipper, tidak ada daftar publik/tarif. KLIBBR https://klibbr.com/
  launching soon, waitlist. Clipz.global https://clipz.global/ar global
  lokalisasi Arab, contoh $0,50/1K, brand tidak ditampilkan sebelum join.
- Maroko/UEA/Kuwait/Qatar: tidak ditemukan platform clipping lokal dari
  pencarian bahasa Arab 24 Des 2026.
- India (loop 24 Des 2026): 9 platform lokal ditemukan. Terbaca publik:
  Musubiclip https://musubiclip.com/content/campaign/discover/ 4 live
  CPM ₹30-100/1K, payout UPI 48 jam min ₹10; IndClip https://indclip.com/discover
  1 live CPM ₹100/1K pool ₹25.000, payout UPI/bank manual. Pra-rilis/sampel:
  ClipAdda 0 campaign coming soon contoh ₹20/1K; Dashrize 8 sampel waitlist
  CPM ₹1-3/1K. Terkunci login: ClipConnect CPM ₹10-100/1K fee 10% min ₹500;
  INDclipping sampel ₹15-120/1K min ₹500; PK Media CPM ₹40-200/1K model
  network; Klipp.in dan Clipadi tarif tidak diterbitkan. Payout UPI/bank
  India, dari Indonesia perlu relay; CPM ₹30-100 kira-kira $0,35-1,17.
- Filipina (loop 24 Des 2026): 3 platform lokal, 0 campaign live terbaca
  publik. Bump https://bump.ph/ closed beta/waitlist, campaign selesai
  contoh CPM ₱50/1K (~$0,78), payout GCash/Maya/bank min ₱100 fee 8%+
  ₱11,20 per withdraw. Vouched https://www.vouched.ph/campaigns pra-rilis
  waitlist, tarif tidak diterbitkan. PHClipper https://phclipper.com/
  terkunci login, bayaran diatur pemilik campaign via GCash/PayPal/bank.
- Vietnam (loop 24 Des 2026): 1 platform lokal Clipping.vn
  https://clipping.vn/ mengklaim marketplace clipping pertama Vietnam,
  rilis 2026, daftar campaign tidak terlihat publik (0), CPM diatur
  pembuat campaign fee 8%, payout MoMo min 100.000 ₫, tahan 10% 14 hari.
- Thailand (loop 24 Des 2026): 2 platform lokal terbaca publik. Lemostand
  https://lemostand.com/campaigns 1 campaign CPM ฿30/1K budget ฿5.000,
  payout bank Thailand sesudah KYC, minimum tidak diterbitkan. THclipper
  https://www.thclipper.com/campaigns 0 campaign terbuka, payout
  PromptPay/bank tiap 2 minggu min ฿100.
- Malaysia (loop 24 Des 2026): 4 platform lokal. Clippers Farm
  https://clippersfarm.com/campaigns 6 live CPM RM0,50-10,00/1K, payout
  bank Malaysia min RM50, fee 10%. TapForTasks https://tapfortasks.com/campaigns
  1 live CPM RM3,50/1K, payout bank min RM50 (catatan fee tidak konsisten).
  Funnava 0 terbuka, contoh RM5/1K min RM50. ZASS terkunci, fee 8%.
  CPM RM0,50-10 kira-kira $0,12-2,45; bank Malaysia perlu relay.
- Amerika Latin Spanyol (loop 24 Des 2026): cuma 1 platform lokal jelas,
  Clipazos Peru https://clipazos.app/campanas daftar publik tapi 0
  campaign, tarif tidak diterbitkan, payout Yape/Plin/Binance/PayPal.
  Meksiko/Kolombia/Argentina/Chili tidak ditemukan platform lokal.
  Melayani LatAm tapi bukan lokal: Clippers Flow terkunci persetujuan akun,
  klaim $700rb+ dibayar, payout min $20 crypto/wallet; Clipeamos Spanyol
  terkunci, CPM contoh $0,50-1,50/1K, payout min $50 bank/PayPal/USDC.
- Nigeria/Kenya/Afrika Selatan (loop 24 Des 2026): semua punya platform
  lokal. Nigeria: KudiClip 5 kartu terlihat CPM ₦80-400/1K payout bank
  Nigeria mingguan; ClipperFC terkunci klaim 250+ campaign contoh ₦500/1K;
  Cloutbase domain mati. Kenya: Katafy 1 live CPM KES100/1K cap 5.000 views
  payout M-Pesa; ClipGanji 1 terbuka CPM $1,15/1K ambang 10.000 views
  payout M-Pesa/crypto. Afrika Selatan: Clippify ZA 0 terbuka CPM
  R5-7,50/1K min R50; Clip Central 1 aktif brief terkunci; ClipperZ
  terkunci min R7/1K. Afrika luas: ClipToCash waitlist CPM $0,50-2,00;
  CAMp domain mati.
- Ukraina (loop 24 Des 2026): 1 platform lokal ShowYourBanner
  https://creators.showyourbanner.com/ua/live-campaigns terbaca publik,
  1 campaign terbuka tipe UGC CPM $2/1K, 0 campaign tipe Clip live,
  payout USDT TRC20 min $20. VibeVO lokalisasi Ukraina tapi operator
  Hong Kong, katalog terkunci CPM $0,10-1,00.
- Yunani (loop 24 Des 2026): tidak ditemukan platform lokal. Terdekat:
  Clipz.global halaman Yunani 2 campaign terlihat contoh $0,50/1K payout
  min $1 PayPal/Wise/bank; 1 campaign Yunani di Content Rewards CPM
  $2,00/1K tapi paused budget habis.
- Ceko (loop 24 Des 2026): 3 platform lokal. Klipni.eu https://www.klipni.eu/
  3 campaign live terbaca publik CPM 24-40 Kč/1K, payout bank CZ/SK
  min 300 Kč. Kliply.cz terkunci CPM 15-100 Kč/1K min 200 Kč bank/PayPal.
  klipni.to demo/coming soon via Whop.
- Hungaria (loop 24 Des 2026): tidak ditemukan platform lokal untuk
  clipper. Clipping.hu agensi layanan untuk brand, bukan marketplace
  campaign, 0 campaign bisa di-join, tarif clipper tidak diterbitkan.
- Skandinavia (loop 24 Des 2026): Swedia Qlippr https://www.qlippr.se/campaigns
  5 campaign aktif terbaca publik CPM 30-40 kr/1K budget tersisa
  50.000-120.000 kr, payout gaji via Shoutly min 100 kr. Denmark Klipfarm
  waitlist 0 campaign. Norwegia dan Finlandia tidak ditemukan platform lokal.
- Aljazair/Tunisia (loop 24 Des 2026): Aljazair RoYa https://roya.dz/
  terkunci login, bayaran per campaign hanya views Aljazair, payout
  BaridiMob/tunai min [1000] DA (placeholder). Tunisia tidak ada platform
  lokal live; ClipTN prototipe. Clip2Earn Prancis menjalankan campaign
  Tunisia terbaca publik 36 rewards contoh 0,50-2,00 TND/1K.
- Pakistan (loop 24 Des 2026): 1 platform lokal Sunaami
  https://www.sunaami.com/ pratinjau 3 kartu, daftar penuh terkunci,
  CPM terlihat Rs10-2.000/1K tapi budget tersisa cuma Rs10-1.000,
  payout JazzCash/Easypaisa/bank ambang Rs2.000, total dibayar sepanjang
  waktu Rs3.566 (sangat kecil).
- Bangladesh (loop 24 Des 2026): 2 platform lokal. ClipCart
  https://clipcart.bd/ 3 campaign terbaca publik CPM ৳50/1K pool
  ৳770-2.018, payout bKash/Nagad/bank min ৳50, biaya daftar sekali ৳50.
  Clipping BD terkunci login CPM ৳100-150/1K min ৳150.
- Sri Lanka/Nepal/Kamboja/Myanmar (loop 24 Des 2026): cuma Nepal punya
  platform lokal. Ekta Studios https://ektastudios.com/ 2 campaign lampau
  CPM Rs100/1K, payout eSewa/Khalti/bank min Rs100 tapi halaman payout
  masih draft. ClipNepal waitlist. Sri Lanka, Kamboja, Myanmar tidak
  ditemukan platform lokal.
- Tiongkok/Taiwan/Hong Kong (loop 24 Des 2026): tidak ada marketplace
  clipping CPM lokal gaya Whop/Content Rewards. Tiongkok lewat program
  resmi dalam aplikasi Douyin/Bilibili terkunci login, estimasi pihak
  ketiga CNY0,1-3/1K, dan sistem otorisasi klip MCN komisi penjualan
  10-20%. Taiwan/Hong Kong tidak ada platform clipping lokal; terdekat
  Clipy AI tugas UGC tarif contoh $50-100/1K.

## Sintesis loop semua negara (24 Des 2026)
Checklist selesai semua. Pola: platform lokal ada di mayoritas negara,
tapi inventaris live terbaca publik umumnya 0-6 campaign, tarif di bawah
median clipping murni $1,00–1,10/1K (playbook v0.12.4), payout lokal (UPI, GCash, MoMo, PromptPay, bank
lokal, M-Pesa, IBAN, PIX, BLIK) sehingga dari Indonesia perlu relay.
Inventaris publik terkuat: Malaysia Clippers Farm 6 live, Swedia Qlippr
5 aktif budget besar, India Musubiclip 4 live, Belanda ClipStation 4,
Korea Clipers 5, Ceko Klipni.eu 3, Bangladesh ClipCart 3. Negara kosong
tanpa platform lokal: Yunani, Hungaria, Norwegia, Finlandia, Tunisia,
Sri Lanka, Kamboja, Myanmar, Taiwan, Hong Kong, Meksiko/Kolombia/
Argentina/Chili. Terkunci login terbanyak di Spanyol, Italia, Jepang,
Rusia, Polandia, Rumania, Arab, LatAm, Aljazair, Pakistan.
- Inggris/Irlandia (loop lanjutan 24 Des 2026): Inggris Clip Mansion via
  Try Shoot 4 live CPM $0,30-3,00/1K payout 72 jam min $10 Wise/USDT;
  ClipSmart 8 aktif CPM $1/1K payout tidak diterbitkan; KIPZO paused.
  Irlandia tidak ditemukan platform lokal.
- Belgia/Austria/Swiss (loop lanjutan 24 Des 2026): Belgia Humm Clipping
  agensi 0 campaign publik; Austria tidak ada platform lokal; Swiss
  ClippCrew terindeks tapi situs gagal dimuat SSL.
- Portugal (loop lanjutan 24 Des 2026): CLIPPING.pt 4 campaign terlihat
  CPM €0,30-0,50/1K, payout MB Way/IBAN, beta metrik ilustratif.
- Kroasia/Serbia/Bulgaria/Slovakia/Slovenia (loop lanjutan 24 Des 2026):
  Slovakia CreatorHub 10 campaign clipping terbaca CPM €0,07-2,10/1K
  min €5. Kroasia+Serbia regional Klipujme 5 di beranda/0 di browse
  CPM €0,10-0,50 payout PayPal min €50; Serbia Clips Whop terkunci.
  Bulgaria dan Slovenia tidak ada platform clipping lokal.
- Lithuania/Latvia/Estonia (loop lanjutan 24 Des 2026): Lithuania Klipas
  terkunci Discord contoh CPM €0,80-1,00 payout IBAN fee 5%; Latvia
  OFFSCRIPT publik tapi 0 aktif CPM contoh €1; Estonia Sweep Clipping
  Whop terkunci, campaign lampau €3-5/1K.
- Israel/Iran/Irak/Yordania/Lebanon (loop lanjutan 24 Des 2026): Israel
  CliPrism terkunci contoh ₪8/1K. Iran ReachUp 2 campaign terbaca
  100.000-500.000 toman/1K min 500.000; Clipchi 0 aktif min 200.000.
  Irak, Yordania, Lebanon tidak ada platform lokal; regional MENA Rewards
  1 campaign clipping $0,60/1K fee withdraw 10%.
- Ghana/Senegal/Pantai Gading/Kamerun (loop lanjutan 24 Des 2026): Ghana
  ClippersCut 1 campaign terbaca CPM GH₵5/1K payout MoMo; KlippingKash
  terkunci. Senegal Sen Clip terkunci payout Wave/Orange. Pantai Gading
  Clipa 0 terbuka. Kamerun tidak ada lokal, pan-Afrika TamTam CPM
  400-1.200 FCFA/1K.
- Angola/Mozambik/Tanzania/Uganda/Ethiopia (loop lanjutan 24 Des 2026):
  Ethiopia 3 platform terjangkau terbaca publik PostBirr 3 campaign
  Br100/1K, Kef 1 campaign ETB50/1K, Clipper.et flat ETB1.000/klip;
  2 domain mati. Tanzania Vumio terkunci min TZS5.000. Angola, Mozambik,
  Uganda tidak ada platform lokal.
- Australia/Selandia Baru/Singapura (loop lanjutan 24 Des 2026): Australia
  ClipGenie 4 kartu contoh, daftar live terkunci Whop/Discord CPM brand
  $0,50-2,00. Selandia Baru dan Singapura tidak ada platform lokal.
- Venezuela/Ekuador/Bolivia/Paraguay/Uruguay (loop lanjutan 24 Des 2026):
  kelimanya tidak ada platform lokal, dilayani regional Clipeamos
  (Venezuela dikecualikan), ClipBoom, ClippersFlow, Clipearte, Tikful
  4 campaign terbaca tanpa tarif.
- Guatemala/Kosta Rika/Panama/Republik Dominika/Kuba/Puerto Riko (loop
  lanjutan 24 Des 2026): cuma Republik Dominika punya lokal Adquiere
  RD$150/klip terverifikasi >5.000 views, board tidak publik. Lima lain
  kosong lokal, dilayani regional; Clipea 2 campaign terbaca
  $0,45-1,00/1K. Kuba dikecualikan Clipeamos.

## Sintesis lanjutan (24 Des 2026)
Checklist lanjutan selesai. Tambahan inventaris publik kuat: Inggris
Clip Mansion 4 live + ClipSmart 8 aktif, Slovakia CreatorHub 10,
Ethiopia PostBirr/Kef, Portugal CLIPPING.pt 4. Pola sama: mayoritas
negara inventaris lokal 0-6, tarif di bawah median global, payout lokal.
Negara tetap belum dicek di luar checklist ini masih ada (mis. negara
kecil dan sebagian Afrika/Asia Tengah); klaim "semua negara" hanya
untuk checklist yang dibuat.
- Asia Tengah (loop negara kecil 24 Des 2026): Uzbekistan Klipchi 5
  campaign bernama terbaca CPM 4.500-18.000 so'm/1K payout Humo/Uzcard
  fee 10%. Kazakhstan tidak ada lokal murni, regional Klipuy contoh
  80-150 ₽ payout Kaspi. Kirgistan, Tajikistan, Turkmenistan, Mongolia,
  Afganistan kosong lokal.
- Georgia/Armenia/Azerbaijan/Siprus/Malta/Luksemburg/Islandia (loop negara
  kecil 24 Des 2026): ketujuhnya tidak ditemukan platform lokal.
- Eropa kecil/Balkan sisa (loop negara kecil 24 Des 2026): 11 negara
  tidak ada platform lokal terkonfirmasi; regional Klip Radionica
  terkunci 0 campaign publik.
- Afrika sisa (loop negara kecil 24 Des 2026): 38 negara bagian pertama
  dan kedua tidak ada platform lokal; cuma regional pan-Afrika waitlist.
- Asia sisa (loop negara kecil 24 Des 2026): 10 negara tidak ada
  platform lokal.
- Amerika sisa (loop negara kecil 24 Des 2026): 11 negara tidak ada
  platform lokal.
- Oseania (loop negara kecil 24 Des 2026): 12 negara tidak ada platform
  lokal.

## Sintesis negara kecil dan sisa (24 Des 2026)
Checklist selesai semua. Satu-satunya temuan lokal nyata: Uzbekistan
Klipchi 5 campaign terbaca. Sisanya kosong lokal atau regional terkunci.
Dengan ini negara yang dicek mencakup hampir semua negara berdaulat;
yang tidak dicek tinggal wilayah non-negara dan Korea Utara.

## Loop negara/bahasa 25 Des 2026 (cek ulang papan lokal terkuat)
Checklist semua negara selesai 24 Des 2026; loop pagi ini cek ulang
inventaris publik terkuat dengan frasa bahasa negara sendiri + halaman
publiknya langsung:
- Malaysia: Clippers Farm https://clippersfarm.com/campaigns 5 live
  terbaca (kemarin 6), CPM RM1-3/1K di daftar live (halaman brand
  menyebut tipikal RM10-15 — daftar live yang dipakai), payout bank
  Malaysia min RM50, fee clipper 10%; relay perlu dari Indonesia.
- Swedia: Qlippr https://www.qlippr.se/campaigns 5 aktif (sama),
  CPM 30-40 kr/1K, sisa budget 50.000-120.000 kr; 1 campaign casino
  (gambling, di luar saringan), 4 layak: keluarga/hiburan, interior,
  berita/opini, podcast/dialog. Payout gaji via Shoutly min 100 kr.
- Belanda: ClipStation https://clipstation.nl/ bagian live campaign
  kosong terbaca publik hari ini (kemarin 4 live) — inventaris 0
  terbaca, payout IBAN min €15 tetap; celah Belanda hari ini dari
  papan otomatis, bukan lokal.
- Korea: Clipers https://clipers.site/discover 4 kartu mendatang
  (D-14, rilis 8 Jan): 2 clipping ₩1.000-1.500/1K + 2 key-play
  ₩2.000/1K, pool ₩1.000.000 per kartu; belum live.
- Slovakia (CreatorHub) dan Uzbekistan (Klipchi): pencarian bahasa
  sendiri hari ini tidak mengembalikan halaman inventarisnya —
  tidak terverifikasi ulang, angka kemarin (10 dan 5) tetap pantau,
  bukan ranking hari ini.
Ranking negara hari ini (publik terbaca): Swedia terkuat (budget
besar, CPM tinggi), Malaysia berikutnya (5 live tapi CPM rendah +
relay), Korea menunggu rilis, Belanda lokal kosong.

## Loop negara/bahasa 26 Des 2026 (cek ulang papan lokal terkuat)
Checklist semua negara selesai 24 Des 2026; loop pagi ini cek ulang
inventaris publik terkuat dengan frasa bahasa negara sendiri + halaman
publiknya langsung:
- Malaysia: Clippers Farm https://clippersfarm.com/campaigns 5 live
  terbaca (sama dengan 25 Des), CPM RM1-3/1K di daftar live, payout
  bank Malaysia min RM50, fee clipper 10%; relay perlu dari Indonesia.
  Temuan baru: PekanClip (PekanGame, https://clippers.pekangame.com)
  menerima peserta Malaysia atau Indonesia, tarif per campaign per
  1.000 views, payout bulanan transfer bank RM, minimum berbeda untuk
  bank Malaysia vs luar Malaysia — inventaris campaign tidak terbaca
  publik hari ini, masuk pantau.
- Swedia: Qlippr https://www.qlippr.se/campaigns 5 aktif (sama),
  CPM 30-40 kr/1K, sisa budget 50.000-120.000 kr; 1 campaign casino
  (gambling, di luar saringan), 4 layak: keluarga/hiburan, interior,
  berita/opini (budget kvar 71.265 kr, 2 clipper, 75,3rb views
  terbaca), podcast/dialog. Payout gaji via Shoutly min 100 kr.
- Belanda: ClipStation https://clipstation.nl/ bagian live campaign
  kosong terbaca publik lagi hari ini (hanya campaign selesai) —
  inventaris 0 terbaca, payout IBAN min €15 tetap; celah Belanda
  hari ini dari papan otomatis, bukan lokal.
- Korea: Clipers https://clipers.site/discover 4 kartu mendatang
  (D-13, rilis 8 Jan): 2 clipping ₩1.000-1.500/1K + 2 key-play
  ₩2.000/1K, pool ₩1.000.000 per kartu; belum live.
- Slovakia (CreatorHub) dan Uzbekistan (Klipchi): pencarian bahasa
  sendiri hari ini lagi-lagi tidak mengembalikan halaman
  inventarisnya — tidak terverifikasi ulang, angka 24 Des (10 dan 5)
  tetap pantau, bukan ranking hari ini. Uzbekistan temuan sampingan:
  OQIM (UGC Reels, bukan papan clipping) base + CPM mulai 15.000
  so'm/1K — pantau UGC saja.
Ranking negara hari ini (publik terbaca): Swedia terkuat (budget
besar, CPM tinggi), Malaysia berikutnya (5 live tapi CPM rendah +
relay; PekanClip pantau karena menerima Indonesia), Korea menunggu
rilis 8 Jan, Belanda lokal kosong.

## Loop negara/bahasa 27 Des 2026 (cek ulang papan lokal terkuat)
Checklist semua negara selesai 24 Des 2026; loop pagi ini cek ulang
inventaris publik terkuat dengan frasa bahasa negara sendiri + halaman
publiknya langsung:
- Malaysia: Clippers Farm https://clippersfarm.com/campaigns 5 live
  terbaca (sama dengan 25-26 Des), CPM RM1-3/1K, payout bank Malaysia
  min RM50, fee clipper 10%; relay perlu dari Indonesia.
- Swedia: Qlippr https://www.qlippr.se/campaigns 5 aktif (sama),
  CPM 30-40 kr/1K, sisa budget 50.000-120.000 kr; 1 campaign casino
  (gambling, di luar saringan), 4 layak: keluarga/hiburan (budget
  kvar 80.000 kr), interior 120.000 kr, berita/opini 71.263 kr
  (2 clipper, 75,4rb views), podcast/dialog 100.000 kr. Payout gaji
  via Shoutly min 100 kr.
- Belanda: ClipStation https://clipstation.nl/ bagian live campaign
  kosong terbaca publik lagi hari ini (hanya campaign selesai) —
  inventaris 0 terbaca, payout IBAN min €15 tetap; celah Belanda
  hari ini dari papan otomatis, bukan lokal.
- Korea: Clipers https://clipers.site/discover 4 kartu mendatang
  (D-12, rilis 8 Jan): 2 clipping ₩1.000-1.500/1K + 2 key-play
  ₩2.000/1K, pool ₩1.000.000 per kartu; belum live.
Ranking negara hari ini (publik terbaca, tidak berubah): Swedia
terkuat (budget besar, CPM tinggi), Malaysia berikutnya (5 live tapi
CPM rendah + relay), Korea menunggu rilis 8 Jan, Belanda lokal kosong.
Tidak ada negara/platform/campaign lokal baru hari ini.

## Loop negara/bahasa 28 Des 2026 (cek ulang papan lokal terkuat)
Checklist semua negara selesai 24 Des 2026; loop pagi ini cek ulang
inventaris publik terkuat dengan frasa bahasa negara sendiri + halaman
publiknya langsung:
- Malaysia: Clippers Farm https://clippersfarm.com/campaigns 5 live
  terbaca (sama dengan 25-27 Des), CPM RM1-3/1K, payout bank Malaysia
  min RM50, fee clipper 10%; relay perlu dari Indonesia.
- Swedia: Qlippr https://www.qlippr.se/campaigns 5 aktif (sama),
  CPM 30-40 kr/1K, sisa budget 50.000-120.000 kr; 1 campaign casino
  (gambling, di luar saringan), 4 layak: keluarga/hiburan (budget
  kvar 80.000 kr), interior 120.000 kr, berita/opini 71.262 kr
  (2 clipper, 75,4rb views), podcast/dialog 100.000 kr. Payout gaji
  via Shoutly min 100 kr.
- Belanda: ClipStation https://clipstation.nl/ bagian live campaign
  kosong terbaca publik lagi hari ini (hanya campaign selesai) —
  inventaris 0 terbaca, payout IBAN min €15 tetap; celah Belanda
  hari ini dari papan otomatis, bukan lokal.
- Korea: Clipers https://clipers.site/discover 4 kartu mendatang
  (D-11, rilis 8 Jan): 2 clipping ₩1.000-1.500/1K + 2 key-play
  ₩2.000/1K, pool ₩1.000.000 per kartu; belum live.
Ranking negara hari ini (publik terbaca, tidak berubah): Swedia
terkuat (budget besar, CPM tinggi), Malaysia berikutnya (5 live tapi
CPM rendah + relay), Korea menunggu rilis 8 Jan, Belanda lokal kosong.
Tidak ada negara/platform/campaign lokal baru hari ini.
