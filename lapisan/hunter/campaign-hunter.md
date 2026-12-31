# Campaign Hunter — mencari, menilai, dan men-tracking campaign harian ([T])

Hierarki: perintah pemilik > gerbang mesin > brief tertulis > dokumen; brief tidak pernah mengalahkan izin/rate limit/stop-on-warning/owner-skip Meta.

> Status **[T] belum terbukti cair**: campaign pertama sudah di-join
> 26 Des 2026 atas perintah Skipper; yang belum terbukti adalah payoutnya.
> Script Hunter membaca papan publik otomatis; papan ter-onboarding dibaca
> agen lewat sesi login yang sudah ada (§3.6), bukan oleh script. Hunter
> sendiri tidak join, tidak posting, tidak submit. Keputusan mengambil
> campaign = Skipper. Tata kelola `lapisan/campaign/campaign-rewards.md` §0 menang atas
> semua aturan di dokumen ini.
>
> Alat: `scripts/campaign/campaign_hunter.py` (uji fixture lokal:
> `tests/test_campaign_hunter.py`). Dokumen ini adalah cara kerja
> hunter; aturan bisnis lengkapnya di `lapisan/campaign/campaign-rewards.md` §0–§11.

## 1. Cara mencari campaign per papan

Prinsip umum: discovery hanya data publik, tanpa kredensial/cookie.
Fetch pakai Python `urllib` + User-Agent browser. Endpoint bisa
berubah/ditutup — bila gagal, laporkan apa adanya, jangan mengarang
penggantinya. Angka platform wajib diverifikasi ulang pada hari dipakai.

### 1.1 Content Rewards (papan utama, terotomatisasi)

- Daftar: `GET https://contentrewards.com/api/campaign/campaigns/discover?collapseGroups=false&limit=50&view=summary[&cursor=<pagination.nextCursor>]`
- Pagination: ikuti `pagination.nextCursor` sampai `null`; respons memuat
  duplikat antarhalaman, dedupe per `id`. Terverifikasi 23 Des 2026:
  16 halaman, 806 campaign, semua HTTP 200 (snapshot historis 23 Des 2026, bukan angka kini).
- Field penting: `platforms`, `payouts[{platform, rateCents,
  minPayoutCents, maxPayoutCents}]` (ambil entri platform tujuan; entri
  `perPost` bisa tanpa `rateCents` — baca dengan `.get()`),
  `budgetCents - metrics.budgetSpentCents` = sisa budget,
  `metrics.budgetProgressBps` (ada di dalam `metrics`, bukan level atas),
  `metrics.totalViews`, `metrics.approvedSubmissionCount`,
  `metrics.creatorCount`, `requiresApplication`, `payoutType`
  (`cpm`/`perPost`/`pool`), `status`, `private`, `categories`,
  `description`.
- Detail: `GET /api/campaign/campaigns/<id>` — model payout + fee dan
  `configuration.requirement.preApproval` (draft-first). Kegagalan yang
  diketahui: `configuration` **tidak muncul** di respons summary, jadi
  draft-first tidak bisa dideteksi dari daftar; hanya dari detail.
  Cek detail 30 teratas 23 Des 2026: payout daftar = detail 30/30,
  draft-first terdeteksi 1.
- Halaman campaign: `https://contentrewards.com/c/campaigns/<id>`.

### 1.2 Clipster (papan kedua, terotomatisasi)

- Daftar publik: `GET https://api.clipster.com/campaigns/public?page=N&limit=50`
  tanpa auth; berhenti saat batch kosong atau `total_campaigns_count`
  tercapai. Terverifikasi 23 Des 2026: 3 halaman, 117 campaign, HTTP 200.
- Field penting: `allowed_platforms` (enum `SOCIAL_MEDIA_PLATFORM_*`),
  `rate_per_one_thousand_views` (**string**, bukan angka),
  `minimum_views_for_earnings`, `minimum_followers`, `geo_rules`,
  `is_application_only`, `require_sound_usage`, `guidelines` (daftar
  objek `{kind, content}`), `statistics` (approved/views/creator).
- Kegagalan yang diketahui: **tidak ada field budget** — sisa budget
  Clipster tidak diketahui dan dilabeli begitu, bukan ditebak.
  `geo_rules` = ambang audiens per negara (info validitas), bukan
  larangan peserta; negara asal campaign tidak disaring.
- Detail: `GET https://api.clipster.com/campaigns/<id>` (brief/tautan
  footage ada di teks guideline).

### 1.3 Vyro (ekstraksi HTML, belum terotomatisasi di hunter)

- Tidak ada API publik; data campaign tertanam di halaman
  `https://vyro.com/campaigns`. Terverifikasi 23 Des 2026: 12 dari 17
  campaign terekstrak dari HTML publik (HTTP 200), CPM $0,75–2,10,
  `minViewsPerClip` 5.000, 7 berstatus locked.
- Ambang minimum ±5.000 views/post membuat akun kecil hampir tidak
  pernah cair — papan pantau saja (`lapisan/campaign/campaign-rewards.md` §1).

### 1.4 konten.com (papan Indonesia, ekstraksi publik, belum terotomatisasi di hunter)

- Terverifikasi 23 Des 2026: 78 campaign terbaca publik, CPM
  Rp1.500–15.000 per 1K views, 1 campaign CPP Rp10.000/post.
  Field terbaca: brand, kategori, CPM per platform, `minViews`,
  jumlah clipper, deadline, status.
- Ini jalur produksi kita yang sudah ada (brief → K1/K2/K7, submit
  ≤24 jam); hunter hanya mencatat pasarnya, tidak mengubah jalur itu.

### 1.5 TernakKlip (papan Indonesia, ekstraksi publik, belum terotomatisasi di hunter)

- Terverifikasi 23 Des 2026: 42 campaign unik dari halaman awal
  (`totalPages` 12, belum diambil semua), CPM Rp2.000–15.000 per 1K,
  9 campaign per-item Rp3.500. Field terbaca: client, model
  CPM/per-item, reward per platform, total/current prize,
  `min_threshold_views`, participants.

### 1.6 CliperClip (papan Indonesia, terotomatisasi [T])

- Terpasang 23 Des 2026 dari riset `hunter-sumber-lain.md`: daftar publik
  `GET https://cliperclip.com/campaign` (SSR, tanpa login) → id unik →
  detail publik `GET https://cliperclip.com/campaign/<id>` per campaign,
  berjeda + retry (server pernah memutus koneksi beruntun). Terverifikasi
  hari pemasangan: 13 campaign, semua HTTP 200.
- Field terbaca dari detail: nama, brand, jenis (Clipping/UGC/Logo),
  akses (Terbuka/Lewat lamaran → lamaran dilabeli butuh keputusan
  Skipper), kategori, tarif CPM rupiah (`data-cpm`), minimal/maksimal
  views per klip (`data-min`/`data-maks`), sisa budget rupiah persis
  (`data-bs`) dan total budget, platform dari ikon (TikTok/Instagram/
  YouTube/X), klip disetujui + total views. **Creator count tidak ada**
  di papan — dilabeli tidak diketahui, tidak dikarang. Bahasa dicatat
  indonesia (papan Indonesia).
- Mata uang asli IDR dicatat (`cpm_asli_rp`, `min_payout_asli_rp`,
  `sisa_budget_asli_rp`); konversi ke USD hanya untuk ranking lintas
  papan dengan kurs kasar [T] bawaan Rp16.000/USD (`--kurs-idr`).
  Min payout per klip = CPM × minimal views/1.000 (views-to-pay =
  minimal views, umumnya 1.000). Payout papan: bank/e-wallet ID, min
  tarik Rp10rb pertama lalu Rp50rb, tahan 5 hari [R riset] — belum
  divalidasi cair [T].
- Konsekuensi ambang: budget campaign CliperClip kecil (Rp500rb–Rp10jt);
  dengan ambang sisa budget bawaan $150 (dilonggarkan terbatas atas
  keputusan Skipper 28 Des 2026 dari $300), campaign berbudget kecil
  tetap banyak yang gugur. Itu dibaca apa adanya di laporan gugur per
  sebab, bukan ambangnya yang dilonggarkan lagi diam-diam.

### 1.7 Papan tambahan dari hunter-sumber-lain.md (terpasang 23 Des 2026 [T])

Semua papan kandidat layak dicoba fetch publiknya tiap run; kegagalan satu
papan dicatat buktinya di `meta.papan` snapshot dan tidak menggagalkan papan
lain. Dedupe antar-papan per nama campaign ternormalisasi (papan lebih awal
menang) — campaign partner yang sama hanya dihitung sekali.

- **Clippo** (ID): API publik yang dipakai `app.clippo.id/campaigns` sendiri,
  `GET https://api.clippo.id/v1/campaigns?page=N&limit=20` tanpa login.
  Terverifikasi 23 Des 2026: 56 campaign, HTTP 200. Field: `ratePerKView`
  rupiah + `campaignRates` per platform (enum 0 TikTok, 1 Instagram,
  2 Facebook, 3 Threads, 4 YouTube — dipetakan dari teks requirements),
  `minSubmissionViews`, `clippersJoinedCount`, `budgetPercentage`.
  Budget rupiah/approved/views tidak tampil — dilabeli tidak diketahui.
- **Ssemble** (global): `liveCampaigns` tertanam di halaman publik
  `https://www.ssemble.com/clip-rewards`. Terverifikasi: 156 campaign
  (5 ssemble, 150 whop, 1 promotefun). `pricePerViewCents` = sen per
  1.000 views; sisa budget = total − spent; min views 1.000, min tarik
  $10 akumulasi via Stripe (Indonesia termasuk). Approved tidak tampil.
  130 dari 156 adalah duplikat nama persis campaign Content Rewards
  (partner) dan dibuang dedupe antar-papan.
- **TryBuzzer** (ID): `initialCampaigns` tertanam di halaman publik
  `https://www.trybuzzer.com/bounty`. Terverifikasi: 184 campaign aktif
  (168 fixed_per_views CPM rupiah, 16 pay_per_video), `allowed_platforms`,
  `min_views_for_payment`, `total_budget`/`claimed_amount` (sering null).
  Approved/creator/views tidak tampil; potongan papan 20% [R] wajib
  dikurangkan dari CPM sebelum ranking (EV selalu bersih per papan).
- **AyoKlip** (ID): kartu misi halaman publik `https://ayoklip.com/misi`,
  model per video + bonus views. Terverifikasi: 5 misi, semuanya
  selesai/penuh/tidak aktif hari itu. Per-video bukan CPM, jadi gugur
  gerbang CPM hunter apa adanya dengan label bayarannya.
- **viral.app** (UGC job board): kartu job publik
  `https://viral.app/creators/ugc-jobs`. Terverifikasi: 107 job terbaca
  (bayaran per video/bulanan, platform, negara·bahasa; brand sesudah
  daftar). Bukan CPM clipping — masuk snapshot dengan labelnya, gugur
  gerbang CPM.
- **Clipping.net**: direktori publik `https://clipping.net/c/discover`
  membalas **HTTP 429 Vercel Security Checkpoint** 23 Des 2026 — tidak
  terbaca tanpa browser/login, 0 item, bukti dicatat tiap run. Tetap pantau.
- **Papan pantau** (Wefluence, Vues, Game of Creators, Clipeamos,
  Clippers Flow, Partipost, ClipHub): halaman publiknya HTTP 200 tapi
  inventaris campaign tidak terbaca tanpa login/app (Partipost zendesk
  403 Cloudflare; ClipHub `/campaigns` 404; marketplace viral.app
  redirect sign-in). Hunter mencoba fetch publiknya tiap run dan
  mencatat buktinya; 0 item sampai ada jalur publik. ClipHub tetap
  pantau via relay Payoneer (hunter-sumber-lain.md).
- **Ditolak tetap ditolak**: contentmarkt, Noise/Kale/Infinite, Ombrie,
  Clipping.io — tidak diambil, alasannya di hunter-sumber-lain.md.

### 1.8 Lynk ([T] — belum bisa)

- 23 Des 2026: 403 Cloudflare, campaign berada di dashboard login.
  Tidak diekstrak; login hanya atas perintah pemilik, Google dulu baru vault (§2.1, lock #13).
  Tetap [T] sampai ada jalur publik resmi atau keputusan Skipper.

## 2. Aturan-aturan

### 2.1 Tata kelola (menang atas semuanya, `lapisan/campaign/campaign-rewards.md` §0)

1. Tidak ada posting/submit otonom; hanya sesudah persetujuan eksplisit
   Skipper per batch/campaign (G-HUMAN lock #11).
2. Tidak menyimpan API key/kredensial dari chat ke file mana pun.
3. Tidak membuat akun/channel diam-diam. Login papan/akun dikerjakan agen atas perintah pemilik, Continue with Google dulu, vault hanya bila Google tidak ada/gagal, kelola tanpa konfirmasi berulang (lock #13); OTP telepon, CAPTCHA tak terlewati, dokumen identitas, persetujuan payout tetap tangan pemilik.
4. Campaign yang mensyaratkan aksi Skipper (link bio, join komunitas,
   aplikasi/interview, facecam/suara sendiri/UGC rekam HP) dilabeli
   **"butuh keputusan Skipper"** — bukan dijalankan, bukan ditolak
   diam-diam. Faceless UGC boleh masuk shortlist dengan labelnya.
5. Tidak ada botting/naikkan views, tidak posting klip yang sama di dua
   channel untuk campaign yang sama, tidak memalsukan earnings.
6. Volume mengikuti keputusan Skipper dan kapasitas produksi nyata.

### 2.2 Saring shortlist (urutan tetap, §3)

1. Status aktif, platform tujuan diterima, tidak private.
2. Sisa budget cukup berarti (ambang hunter bawaan **$150**, longgar
   terbatas keputusan Skipper 28 Des 2026 dari $300; budget hampir
   habis `budgetProgressBps ≥ 9800` gugur). **Budget tidak diketahui
   wajib dicari tahu dari halaman campaign asli sebelum masuk
   rekomendasi (keputusan Skipper 31 Des 2026)** — tidak cukup berlabel
   "budget tidak diketahui" dan tidak ditaruh di belakang yang
   terverifikasi. Label di shortlist Hunter/`campaign_rank.py` adalah
   antrean kerja: buka halaman campaign asli campaign itu (login
   Continue with Google dulu bila perlu), baca sisa budgetnya, isi
   `sisa_budget_usd` + `budget_sumber {url_halaman, dicek_pada, bukti}`
   (bukti = angka/kutipan yang terlihat di halaman), lalu jalankan
   ulang penyusun rekomendasi. Mesin `rekomendasi_hunter.py`
   mengeluarkan budget kosong/non-angka/<$150/bukti sumber rusak dan
   menghitungnya di `dikeluarkan_budget_tidak_diketahui`. Halaman asli
   pun tidak menampilkan budget, tidak bisa diakses, atau sisanya
   <$150 = campaign tetap di luar rekomendasi; slot diisi kandidat
   berikutnya yang budgetnya terbukti, kekurangan dilaporkan apa
   adanya — ambang tidak dilonggarkan demi angka 60.
3. Jenis clipping atau faceless UGC; UGC wajah/suara → label butuh
   keputusan Skipper.
4. Negara asal peserta **tidak disaring** (keputusan Skipper 23 Des
   2026). Tetapi **geo audiens wajib di brief** (mis. share views AS/Tier-1
   40–70%) adalah gerbang bayar: dicatat sebagai field terpisah dari negara
   peserta, masuk filter/penalti expected value, dan dilabeli di shortlist.
5. Bukan gambling/adult/propaganda (kata kunci terlarang di hunter);
   musik wajib sound resmi dilabeli khusus (lock #38–#44 tetap menang).
6. `requiresApplication`/aplikasi/interview → label butuh keputusan
   Skipper.
7. Baru sesudah lolos 1–6: ranking §2.3.

Gugur dihitung per sebab di setiap laporan, supaya saringan yang
terlalu ketat kelihatan angkanya.

### 2.3 Ranking payment (§4, wajib dua angka ini)

- **Gross conditional $/approved clip** = (`totalViews /
  approvedSubmissionCount` ÷ 1.000) × CPM — bruto kondisional bila approved,
  BUKAN expected value. Gerbang ranking = EV bersih kanonik payout-papan.md (bruto × floor × approval × geo × budget × (1−fee) × (1−relay));
  approval pemula 2–4%, fee per papan dikurangkan, geo audiens wajib
  dipenalti. Sampel kecil (approved < 20) dilabeli tidak andal dan
  didiskon di `payment_score`. Celah media (terutama Facebook) membawa
  faktor probabilitas distribusi/originality, bukan expected mentah.
- **Views-to-pay** = `min_payout ÷ CPM × 1.000`. Gate saring: harus ≤
  **2.000** (bawaan `--views-gate`, longgar terbatas keputusan Skipper
  28 Des 2026 dari 1.000). **Gate terpisah dari asumsi median EV:**
  median views untuk EV tetap **1.000** (`--views-median-ev`,
  `papan.MEDIAN_VIEWS_EV`) atau dari riwayat akun — pelonggaran gate
  tidak boleh ikut menaikkan EV/ranking campaign data-lemah (review
  Sonnet 28 Des 2026). Pelonggaran dua ambang saring hanya saringan
  kandidat Hunter; gerbang kelayakan sebelum produksi (playbook §2
  langkah 0) tidak ikut dilonggarkan.
- `payment_score` = EV bersih × **bobot platform** (keputusan pemilik
  30 Des 2026) [T]: **YouTube 1,5×, TikTok 1,0×, Meta
  (Instagram/Facebook/Threads) 0/diskip**. Campaign diranking dari
  platform daftar itu (YouTube+TikTok = 1,5; TikTok+Meta = 1,0; Meta
  saja gugur, tidak masuk rekomendasi); `ev_bersih_usd` tetap EV tanpa
  bobot supaya angka uangnya tidak terdistorsi. Dasar data akun kita
  n=2 pasangan klip sama 30 Des 2026 (Mumford YouTube 1.053 vs TikTok
  25 views; Mad Honey YouTube 280 vs TikTok 0) — sampel kecil, bobot
  dikunci konservatif 1,5× bukan rasio mentah 42×; tinjau ulang sesudah
  ≥10 pasangan klip sama YouTube–TikTok, bobot turun bila median
  rasionya menyusut. Mesin: `papan.BOBOT_PLATFORM`/`bobot_platform()`,
  dipakai Hunter, `campaign_rank.py`, dan `rekomendasi_hunter.py`.
  **Perangkingan terpisah per platform (keputusan pemilik 30 Des 2026
  malam: "Anggap 2 platform ini adalah perankingan berbeda aja. Jadi
  sort by platform"):** rekomendasi Hunter keluar sebagai **dua daftar
  terpisah, YouTube dan TikTok**, masing-masing 60 kandidat (§3.8) dari
  campaign yang menerima platform itu, diurut `payment_score` platform
  itu (EV bersih × bobot platform itu); campaign penerima keduanya boleh
  masuk kedua daftar; tidak ada daftar Meta (diskip). Mesin:
  `rekomendasi_hunter.susun_per_platform()`.
  Expected diutamakan, didiskon sampel kecil, dibonus sisa budget sehat
  dan views-to-pay rendah. CPM tinggi sendirian bukan alasan memilih.
- Shortlist per campaign memuat: papan, bahasa terdeteksi, CPM, min
  payout, views-to-pay, expected $/clip, sisa budget, approved, label.
  Keputusan mengambil campaign = Skipper.

### 2.4 Bahasa

CR dan Clipster tidak punya field bahasa (CR hanya `geoPriced`,
Clipster hanya `geo_rules`). Hunter mendeteksi `bahasa_terdeteksi`
secara heuristik dari nama+deskripsi+guidelines (kata kunci eksplisit,
aksara, kata fungsi) — [T], bisa salah, dan **bukan saringan**: semua
bahasa tetap masuk ranking payment.

## 3. Analisa potensi pasar: celah bahasa/negara dan celah media

Celah = payment oke tapi kepadatan persaingan rendah. Per bahasa
dihitung dari campaign yang lolos: jumlah campaign/lolos, approved dan
creator per campaign lolos, CPM median, expected median, views-to-pay
median, total sisa budget, dan `skor_celah` = expected median didiskon
approved/campaign. Bahasa sepi dengan expected belum terbukti
(approved = 0) ditandai terpisah — kosong bukan berarti menguntungkan.

### Baseline 23 Des 2026 (918 campaign unik, 290 lolos)

Distribusi bahasa total/lolos: inggris 720/224, tidak diketahui 90/31,
non-inggris eksplisit 19/4, prancis 18/4, spanyol 17/6, jerman 13/5,
portugis 12/4, arab 7/1, korea 6/3, italia 6/2, belanda 4/3,
indonesia 2/0, rusia 2/1, jepang 1/1, turki 1/1.

| Bahasa | Lolos | Approved/lolos | Creator/lolos | CPM median $ | Expected median $ | Skor celah | Bacaan |
|---|---:|---:|---:|---:|---:|---:|---|
| spanyol | 6 | 120,7 | 18,2 | 1,25 | 24,69 | 7,232 | celah terkuat |
| jerman | 5 | 131,0 | 31,2 | 2,0 | 18,65 | 5,151 | celah kuat |
| belanda | 3 | 3,3 | 2,7 | 4,7 | 3,40 | 3,192 | paling sepi relatif payment; views-to-pay median 213 |
| prancis | 4 | 61,5 | 9,2 | 1,4 | 4,85 | 2,176 | sepi, payment sedang |
| inggris | 224 | 317,3 | 53,4 | 1,5 | 5,21 | 0,709 | paling padat |
| italia/jepang/turki | 2/1/1 | 0 | 0 | 4,0/5,0/0,25 | belum terbukti | — | paling kosong, payment belum terbukti |
| indonesia | 0 | — | — | 1,0 | — | — | sepi tapi ambang tinggi: views-to-pay 2.000 dan 10.000 |

Bacaan baseline: Belanda, Spanyol, dan Jerman adalah celah potensial
(pembayaran oke, clipper masih sedikit); Inggris jenuh; Indonesia sepi
tapi ambang bayarnya tinggi untuk akun kecil. Ini potret satu hari
[T] — tracking harian (§4) yang membuktikan celah mana yang bertahan
dan mana yang mulai terisi.

### 3.1 Celah media (platform, format, kategori, durasi) — baseline 23 Des 2026

Selain bahasa, hunter mengelompokkan campaign yang sama per dimensi
media dengan skor celah yang sama gayanya (expected median didiskon
approved/campaign). Batasan data [T]: approved/creator adalah angka
level campaign — papan tidak memecahnya per platform, jadi kepadatan
platform dibaca sebagai kepadatan campaign yang menerima platform itu.
Format diklasifikasi heuristik dari kategori/niche/guidelines (musik >
UGC > gameplay > trailer/film > podcast/dialog > statis/slideshow >
clipping umum). Durasi minimum hanya Clipster yang menyediakan
(46/918 campaign; CR tidak diketahui [T]).

**Platform** (campaign menerima platform itu; lolos = gerbang payment
platform itu sendiri):

| Platform | Campaign | Lolos | Approved/campaign | Creator/campaign | CPM median $ | Expected median $ | Skor celah |
|---|---:|---:|---:|---:|---:|---:|---:|
| facebook | 59 | 16 | 48,6 | 15,4 | 2,0 | 10,62 | 5,386 |
| x | 173 | 50 | 246,8 | 38,6 | 2,0 | 6,70 | 1,129 |
| youtube | 492 | 149 | 208,9 | 41,6 | 1,65 | 4,63 | 0,894 |
| instagram | 704 | 246 | 318,0 | 49,6 | 1,5 | 6,13 | 0,833 |
| tiktok | 853 | 290 | 302,1 | 50,0 | 1,5 | 5,04 | 0,716 |

Facebook celah platform terkuat: campaign-nya sedikit yang menerima,
kepadatan jauh di bawah TikTok/Instagram, expected median tertinggi.
X berikutnya. TikTok paling padat.

**Format:**

| Format | Campaign | Lolos | Approved/campaign | Creator/campaign | CPM median $ | Expected median $ | Skor celah |
|---|---:|---:|---:|---:|---:|---:|---:|
| musik/sound resmi | 260 | 72 | 38,4 | 21,8 | 1,0 | 8,98 | 5,079 |
| UGC | 78 | 33 | 188,4 | 40,5 | 2,5 | 10,50 | 2,203 |
| clipping umum | 353 | 106 | 205,8 | 32,0 | 2,0 | 6,99 | 1,367 |
| trailer/film | 54 | 16 | 160,8 | 19,2 | 1,5 | 3,60 | 0,854 |
| statis/slideshow | 41 | 23 | 274,5 | 29,0 | 1,0 | 2,92 | 0,450 |
| podcast/dialog | 35 | 7 | 406,4 | 124,9 | 1,5 | 3,43 | 0,375 |
| gameplay | 97 | 33 | 1.366,1 | 192,7 | 1,5 | 2,86 | 0,101 |

Musik/sound resmi celah format terkuat (sepi relatif payment), tapi
sound resmi tidak bisa ditempel lewat API dan lagu komersial berisiko
Content ID — lock #38–#44 tetap menang, labelnya wajib. Gameplay
paling jenuh. Podcast/dialog padat creator.

**Kategori:** skor tertinggi kategori kecil (Crypto 4 campaign/2
lolos skor 55,8; Politics 2/2 skor 39,5; Relationships & Dating 4/2
skor 34,7; Education 6/2 skor 29,2; Sound Campaign 11/7 skor 23,1) —
sampel sangat kecil, expected belum andal, dibaca sebagai sinyal
untuk dipantau tracking, bukan kesimpulan. Kategori besar (Music,
Entertainment, Technology, Gaming) jauh lebih padat.

**Durasi minimum:** 872/918 tidak diketahui [T] (CR tidak
menyediakan); Clipster: 44 campaign <15 dtk (18 lolos, approved 0 —
expected belum terbukti), 2 campaign 15–30 dtk (0 lolos). Belum bisa
disimpulkan; tracking mengumpulkan datanya.

### 3.2 Ranking per niche (dikunci Skipper, 23 Des 2026)

Perangkingan campaign **dikelompokkan by niche** (dimensi analisis; akun = satu bahasa, multi-niche seklaster audiens).
Tiap campaign punya `niche_utama` + `niche_sumber`: niche papan bila
spesifik → kategori papan → heuristik kata kunci nama+deskripsi+kategori
[T] untuk kategori generik/kosong (Other, Kategori-N, tidak diketahui,
Clipping); yang tetap tidak terbaca = `umum/tidak diketahui`, tidak
ditebak. Entertainment generik dengan kata film/trailer di teks masuk
film/entertainment. `ranking_niche` di snapshot: urutan niche menurut
skor potensi (expected median didiskon kepadatan approved/campaign,
gaya skor celah), tiap niche memuat jumlah campaign, lolos, median
CPM/expected/views-to-pay, sisa budget, approved/creator per campaign
(kepadatan), dan campaign teratasnya urut payment score. Ringkasan
harian memuat tabel ranking niche + teratas per niche; diff harian
memuat perubahan peringkat/potensi niche sebelum → sekarang.

## 4. Protokol tracking harian

Tujuan: sekali sehari, potret pasar yang sama dengan cara yang sama,
lalu diff-nya dibaca sebagai sinyal — bukan sekadar daftar baru.

### 4.1 Menjalankan

```bash
python3 scripts/campaign/campaign_hunter.py --tracking --base-dir campaign-hunter \
  --platform tiktok --views-realistis 2000 --min-budget-usd 150
```

- Snapshot hari itu disimpan ke `campaign-hunter/<YYYY-MM-DD>/`:
  `snapshot-mentah.json` (respons papan apa adanya),
  `hasil-normalisasi.json` (normalisasi + shortlist + celah bahasa + celah media +
  earnings + akun + blok `tracking.diff`), `earnings.json` (ringkasan
  earnings hari itu), `akun.json` (ringkasan akun hari itu),
  `ringkasan.md` (laporan hari itu, memuat bagian Earnings dan Akun).
- Snapshot mencakup **campaign + earnings + akun**: earnings diringkas
  dari ledger lokal `campaign-hunter/ledger.json` (opsi `--ledger`;
  total, cair, menunggu + jadwal, per papan/campaign/media, submission
  per status, klip/views) dan akun dari `campaign-hunter/akun.json`
  (opsi `--akun`; nama, media, niche, bahasa, followers/subs, status,
  tanggal dibuat, catatan). Belum ada ledger/file akun = snapshot nol/
  kosong yang jujur dengan catatan cara mencatatnya, bukan angka
  karangan. Ledger data lokal mesin ini, tidak ikut repo
  (`.gitignore`); `campaign-hunter/akun.json` ikut repo atas izin
  Skipper 28 Des 2026.
- Parameter (platform, views realistis, ambang budget) dijaga sama
  antarhari; mengubahnya membuat diff tidak sebanding — bila diubah,
  catat di laporan hari itu.
- Baseline hari pertama = hasil 23 Des 2026 di
  `campaign-hunter/2026-12-23/` (ditanam dari run discovery hari itu,
  tanpa fetch ulang untuk baseline-nya).

### 4.2 Diff vs snapshot sebelumnya

Kunci campaign = (`papan`, `id`). Laporan hari itu memuat:

- **Campaign baru** dan **hilang** sejak snapshot sebelumnya.
- **Berubah payment/budget/status**: CPM, min/max payout, sisa budget,
  approved, creator, total views, views-to-pay, expected, lolos/gugur.
  Field yang baru muncul (None → nilai) bukan perubahan; selisih angka
  ≤0,1% dianggap derau.
- **Budget menipis**: sisa budget turun ≥20% dalam sehari — campaign
  yang mau habis, jangan mulai produksi di situ.
- **Celah mulai terisi**: approved naik ≥10 atau creator naik ≥5 dalam
  sehari — persaingan masuk; celah bahasa yang kemarin sepi bisa
  tertutup.
- **Celah bahasa**: per bahasa, lolos/skor celah/approved per
  campaign/creator per campaign/sisa budget, sebelum → sekarang.
- **Celah media**: per dimensi (platform/format/kategori/durasi
  minimum), campaign/lolos/skor celah/approved per campaign/creator
  per campaign/sisa budget, sebelum → sekarang.
- **Ranking niche**: peringkat, campaign, lolos, skor potensi,
  expected median, approved per campaign, sisa budget per niche,
  sebelum → sekarang.
- **Earnings berubah**: total berubah berapa, cair baru, menunggu
  cair sebelum → sekarang, submission baru/approved baru/rejected
  baru, earnings per papan sebelum → sekarang.
- **Akun berubah**: jumlah akun per media sebelum → sekarang, akun
  baru/hilang, followers berubah per akun dan per media.

### 4.3 Laporan ringkas harian

Satu `ringkasan.md` per hari berisi: total/lolos/gugur + gugur per
sebab, distribusi bahasa, shortlist teratas, ranking per niche
beserta teratas tiap niche, **rekomendasi 60 YouTube + 60 TikTok: 10 per kombinasi top 6 per daftar niche × bahasa + pengisi niche/bahasa lain bila top 6 kurang (§3.8)**,
lalu bagian
`## Tracking: diff vs <tanggal sebelumnya>` dengan tabel baru/hilang/
budget menipis/celah terisi, daftar berubah, tabel celah bahasa, tabel
celah media per dimensi, lalu bagian `## Earnings` dan `## Akun`
beserta perubahan keduanya vs snapshot sebelumnya.
Yang dilaporkan ke Skipper cukup: angka total/lolos, campaign baru
yang payment-nya oke, budget menipis di shortlist, dan celah bahasa
yang bergerak — keputusan tetap di Skipper, tidak ada join/submit
otomatis sesudah laporan.

### 4.4 Kejujuran data

- Snapshot mentah disimpan supaya angka laporan bisa diperiksa ulang.
- Papan yang gagal diambil hari itu dilaporkan gagal, bukan diisi
  angka kemarin.
- Expected $/clip dari sampel kecil tetap dilabeli tidak andal di
  semua laporan.
- Status seluruh hunter tetap [T] sampai ada campaign nyata yang
  dijalankan dan cair; tracking tidak mengubah klaim validasi.

### 4.5 Dashboard portabel

`dashboard/server.py` [T] menyajikan snapshot tracking mesin ini sebagai
dashboard lokal (`python3 dashboard/server.py` → http://127.0.0.1:8765,
pustaka standar saja, tanpa CDN/kredensial): ringkasan, shortlist
payment (filter per papan/niche/bahasa/media + pencarian + urut
kolom dengan klik judul), ringkasan celah bahasa/media/niche,
ranking per niche (klik niche menyaring shortlist), status papan
beserta keterbatasan data per papan dan bukti papan tidak terbaca,
celah bahasa, celah media, diff hari terakhir, tren
antar-snapshot (termasuk tren earnings dan jumlah akun per snapshot),
bagian **Earnings** dari ledger lokal
`campaign_tracker.py` (bawaan `campaign-hunter/ledger.json`, opsi
`--ledger`; endpoint `GET /api/earnings`): total, cair vs menunggu
cair + jadwalnya, per papan/campaign/media (media diturunkan dari
domain URL klip), status submission, tren per tanggal approve, dan tren earnings
antar-snapshot harian dari `earnings.json` tiap snapshot. Bagian
**Akun** dari file lokal `campaign-hunter/akun.json` (opsi `--akun`;
endpoint `GET /api/akun`): daftar akun per media (TikTok, YouTube,
Instagram, Facebook Page, X) dengan niche/bahasa/followers/status,
aturan ringkas per media dan rekomendasi struktur akun dari
`lapisan/campaign/aturan-akun-clipper.md`, tren jumlah akun antar-snapshot.
Belum ada ledger/file akun = nol/kosong jujur + cara mencatatnya,
bukan angka karangan dan bukan akun sungguhan yang dibuatkan. Repo
hanya membawa daftar akun+niche `campaign-hunter/akun.json` (izin
Skipper 28 Des 2026); data lain tidak: `campaign-hunter/*` selain
file itu, `campaign-search-*/`, `ledger.json`, `*-ledger.json`, dan
`akun.json` lain ada di `.gitignore`, jadi orang yang men-clone
mendapat kode dashboard + hunter, lalu datanya dibuat Hunter di mesin
mereka sendiri (keadaan kosong di dashboard menawarkan menjalankan
Hunter pertama kali). Cara jalan dan API lokal: `dashboard/README.md`.

Aturan akun per media (jumlah akun, niche, monetisasi, batas submit papan, rekomendasi struktur akun): `lapisan/campaign/aturan-akun-clipper.md` [T]. Setup akun agar audiens pas (satu akun satu bahasa multi-niche seklaster, email khusus, pemanasan, caption/jam posting target): `lapisan/campaign/setup-akun-clipper.md` [T]. Pola algoritme tiap media (sinyal ranking, tes audiens akun kecil, penekan distribusi, implikasi klip campaign): `lapisan/campaign/pola-algoritme-media.md` [T]. Platform/open source/sumber web lain di luar papan §1 (kandidat tambah/pantau/tolak, dataset pasar CC-BY, library bahasa, floor RPM per bahasa): `lapisan/hunter/hunter-sumber-lain.md` [T].

## Campaign pertama terpilih (23 Des 2026)

Skipper memilih **Cloud Girl Movie Clipping** (Content Rewards) sebagai
campaign pertama yang dijalankan. Snapshot pilihan 23 Des 2026: CPM $3,50,
views-to-pay ±714, sisa ±$18.152. **Pembaruan 26 Des 2026:** sudah join,
CPM $5,00, min payout $5 (views-to-pay 1.000), maks $750, sisa ±$14.957,
gerbang 40%+ views AS + engagement ≥0,20%. Paket jalan pertamanya — brief publik, audit, kebutuhan
akun/payout, rencana produksi — di `lapisan/campaign/campaign-pertama-cloud-girl.md`.
Pembaruan 27 Des 2026: klip pertama diposting+disubmit lalu submission dihapus pemilik; klip yang sama tidak bisa disubmit ulang, earnings $0. Posting/submit berikutnya hanya sesudah persetujuan Skipper.

### 3.3 Loop negara/bahasa harian (dikunci Skipper, 24 Des 2026)

Selain papan otomatis §1, Hunter menjalankan **loop negara/bahasa**
setiap pagi, satu loop = satu negara/kawasan:

1. Buat/perbarui checklist semua negara (hampir semua negara berdaulat,
   termasuk negara kecil; wilayah non-negara dan Korea Utara di luar
   lingkup).
2. Kerjakan 1 negara: cari platform dan campaign clipping berbayar
   lokal dengan frasa pencarian **dalam bahasa negara itu sendiri**,
   bukan Inggris (metode Skipper, 24 Des 2026).
3. Buat report per negara: platform ditemukan (nama, URL), daftar
   campaign terlihat tanpa login atau terkunci, tarif CPM per 1.000
   views, payout dan minimum withdraw, jumlah campaign terlihat.
   Negara tanpa platform lokal ditandai apa adanya.
4. Simpan dan sintesis ke `lapisan/hunter/hunter-sumber-lain.md`,
   dipisah yang terbaca publik dan yang tidak bisa diakses/terkunci
   login/belum rilis, lalu perbarui checklist, ganti negara berikutnya.

Checklist pertama selesai 24 Des 2026 (loop pertama, lanjutan, dan
negara kecil): pola umumnya platform lokal ada di mayoritas negara
besar, inventaris live terbaca publik 0-6 campaign, tarif di bawah
median clipping murni $1,00–1,10/1K (playbook v0.12.4), payout lokal sehingga dari Indonesia perlu
relay. Negara kecil hampir semua kosong lokal.

**Ranking loop negara:** sesudah loop pagi itu, campaign lokal yang
terbaca publik ikut diranking bersama shortlist papan otomatis:
dikelompokkan by niche (§3.2) dan by bahasa/negara, dengan angka
yang sama (CPM, views-to-pay bila terbaca, sisa budget bila terbaca,
jumlah campaign live, akses publik/terkunci, payout lokal/relay).
Yang terkunci login masuk daftar pantau, bukan ranking payment,
sampai inventarisnya terbaca. Diff harian memuat negara/platform
baru, campaign lokal baru/hilang, dan perubahan ranking negara.

**Shortlist ranking dua sumbu (dikunci Skipper, 24 Des 2026):**
ranking bisa di-shortlist menurut **jenis bahasa** dan juga **niche**.
Tiap laporan harian memuat shortlist teratas per bahasa dan shortlist
teratas per niche, dan kombinasi bahasa × niche bila datanya cukup —
campaign yang sama boleh muncul di kedua sumbu. Filter bahasa dan
niche juga tersedia di dashboard portabel (§4.5).

### 3.4 Summary saran struktur akun (snapshot historis 24 Des 2026)

**Struktur aktif kini (27 Des 2026) ada di `lapisan/campaign/setup-akun-clipper.md`: Arab masuk, Prancis turun watch.** Tabel di bawah arsip bacaan 24 Des, jangan disarankan ulang apa adanya.

Dari sebaran bahasa dan potensi cuan snapshot 24 Des 2026 (1.302
campaign unik, 359 lolos, sisa budget terbaca $1,91 juta, lolos
$588 ribu), struktur yang disarankan hari itu = **6 akun**, niche campur di
dalam klaster audiens berdekatan (satu akun satu bahasa, multi-niche
seklaster; strategi literatur, bukan hukum algoritme):

1. Inggris hiburan — film, musik, trailer. Pasar terbesar, paling padat.
2. Inggris keuangan/edukasi — edukasi niche teratas, keuangan CPM tinggi.
3. Spanyol — musik dan hiburan. Celah bahasa terkuat.
4. Jerman — aplikasi/produk dan edukasi.
5. Belanda — produk dan teknologi. Paling sepi, CPM tinggi,
   views-to-pay rendah.
6. Prancis — hiburan dan aplikasi. [historis 24 Des; kini watch]

Arab cadangan ketujuh bila pasokan bertahan. [historis; kini Arab masuk struktur aktif, lihat lapisan/campaign/setup-akun-clipper.md] Indonesia bukan 5 besar
cuan, tapi berguna sebagai papan payout lokal tanpa relay. Platform
login yang perlu dikejar 5-7 saja (Content Rewards utama, Clipster,
Ssemble, satu papan Indonesia, satu papan bahasa target; Vyro dan
TryBuzzer opsional); platform lokal negara lain dipantau loop pagi,
login hanya bila campaign-nya menang angka. Keputusan akhir struktur
akun = Skipper, sesudah pantauan bahasa 3 hari.


**Jumlah saran tidak dibatasi (Skipper, 24 Des 2026):** summary saran
mengikuti data hari itu — kalau angkanya mendukung 10 akun, sarankan
10; kalau cuma mendukung lebih sedikit, sarankan lebih sedikit. Angka
6 di atas adalah bacaan snapshot 24 Des 2026, bukan kuota tetap.

### 3.5 Summary kumulatif (Skipper, 26 Des 2026)

Setiap laporan harian Hunter wajib ditutup dengan **summary
kumulatif** sejak snapshot pertama, bukan hanya bacaan hari itu.
Isinya:

1. Tren total campaign unik, yang lolos, dan sisa budget (total dan
   yang lolos) dari snapshot pertama sampai hari ini, dengan selisih
   dan persen perubahannya.
2. Akumulasi diff antarhari: total campaign baru, hilang, berubah,
   budget menipis, dan celah mulai terisi.
3. Lintasan skor celah bahasa, ranking niche, dan celah media
   (platform dan format) hari demi hari — tandai mana yang **stabil**
   (bertahan di atas beberapa hari berturut-turut) dan mana yang
   **volatil** (naik-turun tajam, sampel kecil, pool cepat habis).
4. Earnings dan akun kumulatif: total cair, menunggu cair, submission
   approved/rejected, dan jumlah akun tercatat sejak awal.
5. Kesimpulan kumulatif: celah bahasa/niche/media mana yang terbukti
   persisten (layak jadi akun), mana yang hanya lonjakan sesaat, dan
   bagaimana itu mengubah summary saran struktur akun (§3.4).

Summary kumulatif dibaca dari snapshot tersimpan di
`campaign-hunter/<tanggal>/`, bukan dari ingatan. Angka hari pertama
adalah baseline; jangan menyebut tren sebelum ada minimal dua
snapshot.


### 3.6 Loop harian penuh termasuk papan perlu login (Skipper, 26 Des 2026)

Mulai 26 Des 2026 loop harian Hunter mencakup **semua flow**, bukan
hanya papan otomatis publik. Urutan harian tetap:

1. **Papan otomatis publik** (§1): snapshot, diff, ranking bahasa,
   niche, bahasa x niche, celah media.
2. **Loop negara/bahasa** (§3.3): satu negara satu loop, bahasa negara
   itu sendiri, checklist diperbarui.
3. **Papan perlu login yang sudah ter-onboarding**: inventarisnya
   dibaca ulang tiap hari dari sesi login yang sudah ada dan ikut
   diranking bersama papan otomatis, dengan label aksesnya. Daftar
   awal hasil onboarding 26 Des 2026: Content Rewards, Vyro,
   Clipster, Clipeamos, Game of Creators, Ssemble (cermin Content
   Rewards, jangan dobel hitung), ClipHub, Kliply.cz, Clipz.global,
   Tikful, Klip Flix, Kliply RU, PHClipper, Sunaami, INDclipping.
   Per papan dicatat: campaign hidup, CPM, sisa budget bila terbaca,
   platform, bahasa, syarat negara/audiens, payout dan apakah relnya
   sampai Indonesia, perubahan sejak kemarin.
4. **Papan terkunci yang belum bisa dimasuki** masuk daftar pantau
   dengan alasan mentoknya (nomor lokal, payout lokal, Discord,
   agensi/aplikasi, pre-launch, app down): Clipping.net, Arabic
   Clipping, Clipping.vn, RoYa, Clipping BD, ClipGenie, Klipp.in,
   ClipConnect, PK Media, Clipadi, Clippers Flow, FARMOS, Clipzzy.
   Dicoba lagi hanya bila ada perubahan nyata atau perintah Skipper,
   bukan diulang membabi buta tiap hari.
5. **Perangkingan ulang papan**: papan teranking menurut akses nyata
   dari Indonesia (inventaris hidup, CPM, payout sampai, syarat
   audiens), bukan hanya angka publik. Papan yang inventarisnya
   kering atau relnya mentok turun ke bawah garis eksekusi.
6. **Split pekerjaan** diperbarui dari ranking itu: setting akun
   utama media sosial, lengkapi profil papan, eksekusi campaign
   terpilih, akun bahasa berikutnya, dan pantauan. Split hari itu
   dilaporkan ringkas, bukan hanya daftar campaign.
7. **Rekomendasi 60 YouTube + 60 TikTok — 10 per kombinasi top 6 per daftar niche × bahasa,
   kekurangan top 6 ditutup pengisi niche/bahasa lain** (§3.8), **summary saran struktur
   akun** (§3.4, tanpa kuota), dan **summary kumulatif** (§3.5)
   menutup laporan.

Aturan login loop ini (Skipper, 26 Des 2026): selalu coba
**Continue with Google dulu**, baru vault/email-password bila Google
tidak ada atau gagal; jangan tampilkan kartu aman sebelum jalur
Google dicoba. Satu papan satu waktu. Berhenti dan laporkan bila
diminta nomor telepon negara setempat, payout lokal yang tidak
sampai Indonesia, verifikasi identitas/dokumen, atau join komunitas
Discord/Whop. Hunter tetap tidak join, tidak posting, tidak submit
tanpa keputusan Skipper; onboarding papan baru hanya atas perintah
Skipper. Kredensial tidak pernah ditulis ke file/repo/chat.

### 3.7 Loop warming & nurturing akun (Skipper, 26 Des 2026)

Selain loop Hunter §3.6, ada **task loop tambahan 4×/hari** (perintah
Skipper 26 Des 2026; pilihan operasi, bukan protokol terbukti — playbook:
tidak ada protokol warming resmi): account warming dan account nurturing
untuk semua akun media sosial klaster aktif. Tujuannya sinyal awal akun bersih dan feed penuh niche/bahasa
target sebelum dan selama posting klip campaign.

Aturan mainnya:

1. Satu platform satu sesi, bergiliran semua akun klaster aktif
   (awal: TikTok + YouTube (Meta diskip) klaster Inggris
   hiburan; akun bahasa berikutnya menyusul saat dibuat).
2. Hanya konten niche dan bahasa target akun itu. Tonton sampai
   selesai atau mayoritas, like seperlunya, simpan dan follow akun
   niche yang relevan, komentar singkat wajar sesekali dalam bahasa
   target.
3. Tanpa bot, tanpa follow massal, tanpa interaksi di luar
   niche/bahasa, tanpa posting klip campaign di loop ini.
4. Login selalu Continue with Google dulu, baru vault bila Google
   tidak ada atau gagal.
5. Setiap sesi dicatat di log warming lokal (tanggal, platform,
   aktivitas, catatan feed) dan diringkas di laporan harian: akun
   mana yang di-warming, feed sudah seberapa penuh niche target,
   followers berubah berapa.
6. Warming berhenti jadi fokus berdasar indikator (feed penuh niche/bahasa
   target, distribusi non-follower jalan, akun posting rutin), bukan
   kalender; nurturing lanjut ringan untuk menjaga sinyal niche.

### 3.8 Rekomendasi 60 YouTube + 60 TikTok terpisah: 10 per kombinasi top 6 per daftar + pengisi niche/bahasa lain (Skipper, 28 Des 2026; dikoreksi hari yang sama, dinaikkan 5→10, lalu kombinasi pelonggaran + pengisi)

Setiap laporan harian Hunter (§3.6, §4.3) wajib memuat
**60 kandidat per daftar platform (YouTube 60 + TikTok 60)**: dulu **10 campaign untuk tiap kombinasi
niche × bahasa di top 6 perangkingan** (target 6 × 10), lalu slot yang
masih kosong karena kombinasi top 6 kekurangan campaign ditutup
**pengisi dari niche dan/atau bahasa lain** di luar top 6. Keputusan
Skipper 28 Des 2026 memilih kombinasi keduanya: (a) saringan Hunter
dilonggarkan terbatas — sisa budget bawaan $300→**$150** dan
views-to-pay bawaan 1.000→**2.000** (§2.2–§2.3) — dan (b) sisa slot
menuju 60 diisi niche/bahasa lain. Pengisi berlabel jelas "pengisi di
luar top 6" dan **tidak** mengubah kekurangan kombinasi top 6 yang
tetap dilaporkan apa adanya. Jumlah 10 per kombinasi adalah stok pilihan,
disusun **terpisah per platform: daftar YouTube 60 kandidat dan daftar
TikTok 60 kandidat** (keputusan Skipper 30 Des 2026 malam, sort by
platform); target eksekusi posting maks 5 post/hari per platform,
total maks 10/hari (§3.8 butir 10). Ini rekomendasi pencarian dan urutan
produksi, bukan izin posting: Hunter tetap tidak join, tidak posting,
tidak submit tanpa keputusan Skipper (§2.1).

> **ATURAN MENGIKAT — rekomendasi campaign kombinasi (keputusan
> Skipper, 28 Des 2026).** Target rekomendasi harian adalah **60
> campaign kandidat**, dicapai dengan **kombinasi keduanya**, bukan
> salah satu saja:
>
> 1. **Longgarkan saringan Hunter secara terbatas:** sisa budget
>    minimum **$150** (sebelumnya $300) dan views-to-pay maksimum
>    **2.000 views** (sebelumnya 1.000). Hanya dua ambang ini yang
>    dilonggarkan; gerbang kelayakan sebelum produksi (playbook §2
>    langkah 0), saringan materi, dan QC **tidak** ikut dilonggarkan.
> 2. **Isi dulu top 6:** tiap kombinasi niche × bahasa di top 6
>    perangkingan mendapat **10 campaign berbeda** (6 × 10 = 60).
>    Kekurangan tiap kombinasi tetap dilaporkan apa adanya
>    (mis. "2 dari 10, kurang 8") dan tidak disamarkan.
> 3. **Tutup sisa slot dengan pengisi:** slot kosong menuju total 60
>    diisi campaign berbeda dari **niche dan/atau bahasa lain di
>    luar top 6**, lolos saringan longgar terbatas yang sama,
>    dicantumkan terpisah berlabel **"pengisi di luar top 6"**, dan
>    tidak dihitung sebagai isi kombinasi top 6 mana pun.
> 4. **Bila tetap kurang dari 60:** laporkan total apa adanya.
>    Ambang tidak dilonggarkan lagi dan gerbang tidak diturunkan
>    demi mencapai angka 60.
> 5. Pengulangan campaign yang sama maksimal **4 hari
>    berturut-turut** (butir 6), berlaku untuk isi top 6 maupun
>    pengisi; riwayat dicatat di `rekomendasi-harian.json`
>    (butir 7).

1. **Top 6 = enam klaster hasil perangkingan.** Kombinasi top 6
   diturunkan dari ranking per niche (§3.2) + celah bahasa (§3) dan
   disintesis jadi tabel keputusan aktif enam klaster di
   `lapisan/campaign/setup-akun-clipper.md` (satu akun satu bahasa, multi-niche dalam
   klaster audiens berdekatan). Tabel aktif kini (27 Des 2026):
   (1) hiburan × Inggris (film/entertainment + musik), (2)
   edukasi/keuangan × Inggris (edukasi + keuangan/trading), (3)
   aplikasi/edukasi × Jerman (aplikasi/produk + edukasi), (4)
   produk/teknologi × Belanda (aplikasi/produk + teknologi/AI), (5)
   hiburan/aplikasi × Arab (film/entertainment + aplikasi/produk),
   (6) musik/hiburan × Spanyol (musik + film/entertainment). Prancis
   watch, bukan top 6. Bila perangkingan harian berubah persisten,
   usulan perubahan top 6 dicatat di summary saran struktur akun
   (§3.4); tabel aktif hanya berubah atas keputusan Skipper, bukan
   diganti diam-diam oleh skor satu hari — skor kombinasi sampel
   kecil (1 campaign) tidak boleh mengalahkan perangkingan.
2. **Sepuluh per kombinasi top 6, campaign berbeda.** Untuk tiap
   kombinasi top 6, rekomendasikan **10 campaign yang berbeda** dari
   shortlist lolos §2.2–§2.3 (ambang longgar terbatas $150/2.000;
   budget tidak diketahui sudah dicari tahu di halaman campaign asli
   per §2.2 butir 2 — yang belum terbukti ≥$150 tidak masuk daftar ini
   maupun pengisi butir 3)
   yang `niche_utama`-nya masuk klaster itu dan bahasa targetnya
   bahasa klaster itu. Satu campaign satu slot per daftar; penerima YouTube+TikTok boleh masuk kedua daftar;
   campaign partner yang sama di papan lain (dedupe antar-papan §1.7)
   dihitung campaign yang sama. Kombinasi di luar top 6 hanya masuk
   sebagai pengisi butir 3, bukan rekomendasi utama kombinasi.
3. **Kekurangan top 6 ditutup pengisi menuju total 60.** Bila
   kombinasi top 6 hanya punya 1–9 campaign lolos, cantumkan
   semuanya dan tulis kekurangannya (mis. "2 dari 10, kurang 8").
   Sesudah keenam kombinasi diisi semampunya, slot kosong menuju
   total **60 kandidat per daftar** diisi campaign berbeda dari niche dan/atau
   bahasa lain di luar top 6, lolos saringan longgar terbatas yang
   sama (§2.2–§2.3), diurutkan EV bersih/payment score, sisa budget
   vs burn, dan floor views. Pengisi dicantumkan di bagian terpisah
   berlabel "pengisi di luar top 6" dengan niche, bahasa, dan akun
   tujuannya sendiri; ia tidak dihitung sebagai isi kombinasi top 6
   mana pun. Bila kolam pengisi pun kurang, total <60 dilaporkan apa
   adanya — ambang tidak dilonggarkan lagi dan gerbang kelayakan
   tidak diturunkan demi angka 60. **Surplus top 6 tidak menutup
   kekurangan:** campaign ke-11+ dari kombinasi top 6 yang berlebih
   bukan pengisi (pengisi hanya dari luar top 6), jadi total bisa
   <60 walau stok kombinasi berlebih ada — akibat aturan pengisi
   keputusan Skipper, ditulis apa adanya (review Sonnet 28 Des 2026).
4. **Isi baris rekomendasi.** Tiap baris memuat: peringkat top 6 +
   kombinasi niche × bahasa, urutan 1–10 di kombinasi itu, campaign +
   papan, `niche_utama` campaign itu, negara target bila terbaca
   (tidak terbaca = bahasa terdeteksi + "negara tidak diketahui",
   jangan mengarang negara; negara = target audiens, bukan negara
   asal peserta, §2.2 butir 4; syarat geo audiens brief dicatat
   terpisah), akun tujuan, CPM, views-to-pay, expected bersih, sisa
   budget + burn, status gerbang kelayakan, dan hitungan pengulangan
   (butir 6).
5. **Urutan di dalam kombinasi.** Dari shortlist lolos sesudah
   gerbang kelayakan (playbook §2 langkah 0) dan saringan materi,
   diurutkan EV bersih/payment score, sisa budget vs burn, dan
   floor views vs baseline akun; EV seri dimenangkan bukti gerbang
   yang lebih kuat. Campaign yang sudah terbukti gugur gerbang hari
   itu (pause, syarat akun tidak terpenuhi, UGC wajah untuk akun
   faceless, materi tidak akses) dikeluarkan dari slot dan dicatat
   alasannya, diganti urutan berikutnya di kombinasi yang sama.
   Angka yang tidak masuk akal (mis. CPM judul ≠ CPM data) wajib
   diverifikasi di sesi login sebelum masuk slot utama; sebelum
   terbukti, ia cadangan berlabel anomali — kecuali campaign itu
   satu-satunya isi kombinasi, maka tetap dicantumkan dengan label
   anomali + kekurangan kombinasinya, tidak disebut siap produksi.
6. **Pengulangan antarhari maksimal 4 kali.** Campaign yang sama
   dengan hari sebelumnya boleh direkomendasikan lagi di
   kombinasinya, tetapi maksimal **4 hari berturut-turut** masuk
   rekomendasi utama kombinasi itu (pengisi: daftar pengisi); hari
   ke-5 berturut-turut wajib diganti campaign lain di kombinasi yang
   sama (pengisi: pengisi berikutnya), walau EV-nya tertinggi, dan
   baru boleh masuk lagi sesudah minimal satu hari tidak
   direkomendasikan. Hitungan ditampilkan per baris:
   rentetan sampai hari ini (mis. "ke-3 dari maks 4") dan total
   hari pernah direkomendasikan. Di antara kandidat bernilai
   berdekatan, campaign baru menang atas pengulangan.
7. **Riwayat rekomendasi dicatat per kombinasi top 6 + pengisi.**
   Tiap hari 60+60 kandidat (dengan field platform) disimpan ke file lokal
   `campaign-hunter/rekomendasi-harian.json` (tanggal, jenis
   `top6`/`pengisi`, peringkat top 6 atau null untuk pengisi,
   klaster, niche, bahasa, urutan, `papan`, `id`,
   negara/bahasa target, status gerbang) supaya hitungan butir 6
   dibaca dari catatan, bukan ingatan. File ini data lokal mesin
   ini, tidak ikut repo (`.gitignore` menutup `campaign-hunter/*`
   kecuali `campaign-hunter/akun.json`).
   Hari tanpa laporan Hunter memutus rentetan berturut-turut.
   Koreksi lingkup di hari yang sama mengganti entri hari itu, bukan
   menumpuknya.
8. **Status gerbang jujur per baris.** Baris hanya disebut "siap
   produksi" bila enam gerbang kelayakan lolos dengan bukti hari
   itu. Sisanya berlabel **"belum terbukti"** beserta gerbang yang
   belum terbukti (mis. accepting sesi login, brief terkunci join,
   akun bahasa belum ada, aplikasi/UGC wajah butuh keputusan
   Skipper). Cadangan per kombinasi (urutan ke-11 dan seterusnya)
   dicantumkan ringkas supaya slot yang gugur saat pemeriksaan
   gerbang punya pengganti tanpa pencarian ulang.
9. **Penggantian slot.** Bila campaign top 6 gugur sesudah laporan
   (pause, budget habis, brief tidak cocok), penggantinya campaign
   berbeda berikutnya dari cadangan kombinasi top 6 yang sama; bila
   cadangan kombinasi itu habis, slotnya menjadi pengisi niche/bahasa
   lain berikutnya. Campaign pengisi yang gugur diganti pengisi
   berikutnya. Penggantian dicatat di riwayat hari itu dan hitungan
   pengulangan pengganti mengikuti butir 6.
10. **Maks posting 5 post/hari per platform, total maks 10/hari
    (Skipper, 30 Des 2026 malam: "Gapapa 10. Anggap 2 platform ini
    adalah perankingan berbeda aja. Jadi sort by platform";
    menggantikan maks 5/hari total pagi itu).** Rekomendasi 10 per
    kombinasi top 6 adalah stok pilihan per daftar platform
    (YouTube 60 + TikTok 60 kandidat terpisah); eksekusinya **maks
    5 post terposting + tersubmit per hari PER PLATFORM, total maks
    10/hari (YouTube 5 + TikTok 5)** dari kombinasi akun yang aktif
    (kini klaster Inggris hiburan; kombinasi tanpa akun belum bisa
    dieksekusi), ditegakkan mesin gerbang posting dari ledger tanpa
    ramp umur akun. Per platform itu klip berbeda, boleh dari
    campaign yang sama maksimal 2–3 klip per campaign per hari per
    platform dan hanya ke media yang brief izinkan (Meta di-skip
    keputusan 29 Des), bukan repost edit yang sama. Jeda minimum
    mesin 30 menit + maks 2/jam akun+platform sama dan
    stop-on-warning tetap, tanpa burst; jadwal batch boleh lebih
    longgar (antrean 30 Des berjeda 90 menit). Syarat ritme: stok
    siap minimum **20 klip** lolos QC + penilaian Skipper (2 hari
    cadangan); di bawah 10 stok, hari itu fokus produksi. Corong
    harian mengikuti hasil saring terukur (28 Des: ±11% kandidat
    lolos gerbang), dihitung per platform dari daftarnya sendiri:
    saring kandidat daftar platform itu → campaign lolos gerbang →
    produksi → maks 5 terposting per platform tersebar sepanjang
    hari, submit sesudah posting. Kekurangan ditutup stok; bila
    stok habis dan yang lolos gerbang kurang, hari itu <5 per
    platform dan dilaporkan apa adanya — gerbang kelayakan dan QC
    tidak diturunkan demi angka lima. Posting tetap keputusan
    Skipper per batch; Hunter tidak join/posting/submit otonom.
