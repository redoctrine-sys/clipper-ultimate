# Paket jalan pertama — Cloud Girl Movie Clipping [T]

> Disiapkan 23 Des 2026 malam. Status **[T] belum terbukti cair**.
> **Pembaruan 26 Des 2026 (mengalahkan angka snapshot di bawah):** campaign
> sudah di-join atas perintah Skipper; CPM naik jadi **$5,00/1k**, min payout
> **$5** (views-to-pay **1.000 views**), maks **$750/klip** (cap di 150.000
> views), sisa budget ±$14.957 saat join, gerbang brief: **40%+ views dari AS**
> dan **engagement ≥0,20%**, caption wajib #CloudGirl, hanya footage Drive
> resmi, end card utuh. Angka $3,50/714 views/$18.152 di bawah adalah snapshot
> 23 Des 2026, bukan gerbang aktif.
> **Status kini 28 Des 2026:** sudah join; klip pertama diposting+disubmit
> 27 Des lalu submission dihapus pemilik sore itu juga — klip yang sama tidak
> bisa disubmit ulang. Empat klip pengganti diposting ke TikTok dan
> disubmit 28 Des 2026 atas perintah Skipper, status Pending (belum
> approved/rejected, gerbang 40%+ views AS belum terbukti). Login/akun
> dikelola agen atas perintah pemilik (Google dulu baru vault, lock #13);
> posting/submit berikutnya hanya sesudah persetujuan Skipper. §3–§5 di
> bawah adalah arsip rencana pra-join 23 Des 2026, bukan langkah aktif.

Campaign: **Cloud Girl Movie Clipping** — Content Rewards
`https://contentrewards.com/c/campaigns/97fc912b-9c74-4b32-91cf-6e944f87f878`
(id `97fc912b-9c74-4b32-91cf-6e944f87f878`), organisasi **Eclipse**
(handle `eclipse`, **belum terverifikasi** menurut data publik).

## 1. Detail publik campaign (diambil 23 Des 2026, tanpa login)

Sumber: endpoint detail publik `GET /api/campaign/campaigns/<id>` (HTTP 200)
dan halaman campaign publiknya. Angka di bawah apa adanya dari kedua sumber itu.

### Deskripsi brief (kutipan persis)

> "Clip the new animated movie Cloud Girl, in theaters January 8, 2027. The
> trailer, film clips, Faith Delaney's song and the making of are all in our
> Google Drive. React, trim and share, put #CloudGirl in your caption, and
> earn based on views."

Artinya: klip film animasi baru **Cloud Girl**, tayang di bioskop
**8 Januari 2027**. Trailer, klip film, lagu Faith Delaney, dan video
making-of semuanya ada di **Google Drive** mereka. Instruksinya: react, trim,
share, taruh **#CloudGirl** di caption, dibayar berdasarkan views.

### Angka dan aturan yang tampil publik

| Butir | Nilai publik |
|---|---|
| Status | active, "Accepting clips", alasan status `funded` |
| Diluncurkan | 7 Des 2026 (halaman: "Launched 2 weeks ago") |
| Platform | TikTok + Instagram (YouTube/X tidak diterima) |
| Kategori / tipe | Entertainment / Clipping, kreator tipe Clipper |
| CPM | **$3,50 per 1.000 views** (TikTok dan Instagram sama) |
| Min payout per klip | **$2,50** → views-to-pay = 2,50/3,50×1.000 ≈ **714 views** |
| Max payout per klip | $500 |
| Budget total | $27.333,24 (2.733.324 sen) |
| Budget terpakai | $9.181,70 → **33,59%** (`budgetProgressBps` 3359) |
| Sisa budget | **±$18.152** (halaman: "$18,152 still up for grabs") |
| Approved submission | 153 |
| Creator | 69 |
| Total views | 12.104.374 (rata-rata ±79.000 views/klip approved) |
| Expected $/clip | ±$273,90 dari snapshot Hunter 23 Des 2026 — rata-rata, bukan janji; distribusi views klip film biasanya miring (sedikit klip besar, banyak klip kecil) |
| Perlu aplikasi? | **Tidak** (`requiresApplication: false`) |
| Draft-first / pre-approval? | **Tidak** (`configuration.requirement.preApproval: false`) |
| Private? | Tidak (`private: false`, tampil di discover/search) |
| Fee schedule | `standard` (fee clipper Content Rewards ±10% menurut catatan skill [T] — CPM $3,50 di halaman bertuliskan "Before Fees", jadi bersihnya ±$3,15/1K bila fee 10% berlaku) |
| Paid out sejauh ini | $0 (`paidOutCents: 0`) — belum ada payout tercatat di metrik publik |

### Yang TIDAK tampil publik (terkunci di balik join)

Halaman publik menulis persis: **"Join to unlock 1 requirement and 2 files"**,
"Reference materials 2 files — Visible once you join", "Creator requirements
1 requirement — Visible once you join", dan top clippers disembunyikan sampai
join. Endpoint requirements membalas **401 Unauthorized** tanpa login.
Jadi butir berikut **belum diketahui** dan tidak ditebak:

- **Isi 1 creator requirement** itu (bisa minimum followers, wilayah audiens,
  umur akun, atau syarat lain — belum tahu).
- **2 file reference materials** (kemungkinan tautan Google Drive berisi
  trailer/klip/lagu/making-of sesuai deskripsi, tapi belum terlihat).
- Durasi klip min–maks: **tidak tampil**.
- Caption/hashtag wajib selain **#CloudGirl**: tidak tampil (mention akun
  resmi, hashtag lain — belum tahu).
- Larangan spesifik (spoiler, watermark, logo/end card, AI voice, dll):
  tidak tampil; `briefCounts.contentRules: 0` — tidak ada content rules
  terstruktur di data publik, tapi itu bukan jaminan tidak ada aturan di
  dalam brief sesudah join.
- Tenggat campaign: **tidak tampil** (tidak ada field deadline publik).
  Patokan tidak langsung: film tayang 8 Jan 2027, jadi jendela promosi
  masuk akalnya sebelum/sesudah tanggal itu — ini dugaan, bukan tenggat resmi.
- Kuota klip per clipper per hari: tidak tampil.
- Apakah sound/lagu Faith Delaney wajib dipakai sebagai sound resmi:
  deskripsi menyebut lagunya ada di Drive, tapi **tidak** menulis wajib.
  Belum tahu sampai brief di dalam terbaca.

Konsekuensi proses (skill §5): **campaign tanpa brief utuh terbaca = ditahan
produksinya.** Paket ini menyiapkan semuanya sampai gerbang itu; brief utuh
baru terbaca sesudah Skipper join, lalu di-encode ke `campaign-rules.json`
sebelum momen dipilih.

## 2. Audit brief menurut skill

### Kelas produksi

Materi trailer/klip film → **K1 (klip trailer film)**, resep
`kasus/K1-trailer/K1-trailer.md`, pipeline S0–S13. Bila ternyata yang dipakai
making-of/footage brand, cabangnya K7-repurpose. K1 production grade dengan
batasnya (bukan submission-valid) — klip pertama ini sekaligus uji submission
nyata pertama lapisan campaign [T].

### Risiko originality per media

- **TikTok:** konten unoriginal/reused tanpa tambahan tidak layak For You
  (`aturan-akun-clipper.md`) — klip trailer mentah persis seperti 68 creator
  lain berisiko views nol walau lolos brief. Deskripsi campaign sendiri
  bilang "React, trim and share" — jadi lapisan orisinal memang diminta
  brand: hook dari cerita, potongan momen pilihan sendiri, caption cards
  dialog verbatim (lock #4/#5), beat map + payoff di akhir (skill §8
  retention-first). Itu tambahan kreatif kita, bukan reupload polos.
- **Instagram:** unoriginal tanpa meaningful enhancement tidak bisa
  dimonetisasi dan tidak direkomendasikan; klip identik di beberapa akun
  hanya yang orisinal direkomendasikan. Klip yang sama persis di TikTok dan
  IG adalah praktik umum campaign, tapi enhancement-nya (caption cards,
  hook, edit) harus nyata di kedua versi; jangan posting file yang sama
  ke dua akun IG.
- **Hak cipta:** footage dari Drive brand = materi yang diizinkan brief
  (S1: asal = materi campaign). Di luar Drive itu (trailer dari YouTube,
  lagu dari sumber lain) tidak dipakai. Lagu Faith Delaney: bila brief di
  dalam mewajibkan sound resmi, sound tidak bisa ditempel lewat API
  (lock #38–#44) — posting harus lewat aplikasi TikTok/IG dengan sound
  resmi dipilih manual oleh Skipper, dan risiko Content ID tetap dicatat.
  Bila tidak wajib, audio asli trailer/klip dipertahankan, tanpa musik
  tambahan di atas dialog (lock #40).

### Kebutuhan akun

- **Satu akun TikTok niche film/entertainment bahasa Inggris** untuk mulai
  (rekomendasi struktur `aturan-akun-clipper.md`: TikTok dulu). Campaign ini
  berbahasa Inggris, jadi akunnya jangan dicampur niche/bahasa lain.
- Instagram menyusul bila TikTok jalan (akun IG untuk campaign kabarnya
  harus Business account [S] — verifikasi saat daftar).
- **Email khusus clipper** terpisah dari email pribadi, atas nama Skipper,
  2FA aktif. Satu email = satu akun TikTok; akun Content Rewards satu per
  orang, 18+, akun sosial terhubung + terverifikasi, statistik publik [S].
- Login, OAuth, dan menghubungkan akun dikerjakan agen atas perintah Skipper
  (lock #12/#13, §0.3: Google dulu, baru vault); OTP telepon, CAPTCHA tak
  terlewati, dokumen identitas, persetujuan payout tangan Skipper. Password
  tidak lewat chat.

### Payout Content Rewards ke Indonesia

- Jalur: earnings Content Rewards → **Whop Balance** (gratis dari $1) →
  payout Whop ke **bank, PayPal, atau wallet** (standar sampai 5 hari
  kerja; instant kena fee Whop). Whop menyatakan payout ke 170+ negara
  **termasuk Indonesia**; metode yang tersedia tergantung negara.
  Sumber: docs.whop.com set-up-payouts + contentrewards.com
  clipping-payouts-explained (dibaca 23 Des 2026).
- Ritme cair [T]: masa earn ±7 hari + hold ±3 hari per ronde, klip earning
  sampai 30 hari sesudah submit; fee clipper ±10%.
- Syarat praktis: metode payout harus atas nama Skipper sendiri dan cocok
  dengan nama akun payout; verifikasi identitas di Whop kemungkinan diminta
  saat payout pertama. Detail metode IDR yang benar-benar muncul untuk
  Indonesia baru terlihat di dashboard Whop sesudah akun dibuat — belum
  terverifikasi dari sini.
- Submit: ≤30 menit sesudah posting [T] — jendela sempit, jadi klip +
  persetujuan Skipper disiapkan **sebelum** tombol posting ditekan (§9).

### Risiko yang dicatat jujur

1. Organisasi Eclipse **belum terverifikasi** di platform; `paidOutCents`
   masih $0 di metrik publik — belum ada bukti payout campaign ini cair.
   Budget-nya terdanai (`funded`) dan 153 klip sudah approved, tapi
   pembayaran nyata belum terbukti. Ini alasan klip pertama diperlakukan
   sebagai uji kecil, bukan taruhan volume.
2. 1 creator requirement belum terbaca — bisa saja ada minimum followers
   atau syarat wilayah audiens yang membuat akun baru tidak eligible.
   Itu baru ketahuan sesudah join; jangan produksi sebelum terbaca.
3. Expected ±$274/klip adalah rata-rata dari total views ÷ approved —
   klip akun baru realistisnya jauh di bawah rata-rata itu. Gerbang
   realistisnya views-to-pay 714: klip harus melewati ±714 views supaya
   mulai dibayar sama sekali.
4. Jendela waktu: film tayang 8 Jan 2027 (±16 hari dari 23 Des 2026).
   Campaign promosi film biasanya paling hidup menjelang tayang; budget
   masih 66% tersisa, tapi jangan berlama-lama di persiapan.

## 3. [ARSIP rencana 23 Des] Rencana produksi klip pertama (pipeline S0–S13)

Prasyarat sebelum S0 tuntas: Skipper join campaign → brief utuh + 2 file
referensi terbaca → aturan di-encode ke `campaign-rules.json` (§5) dan
lolos `campaign_rules_check.py --tahap produksi`. Tanpa itu produksi ditahan.

1. **S0 Brief intake:** `brief.json` rasio brief/target market (9:16 default); encode aturan campaign
   (durasi, #CloudGirl + teks wajib lain dari brief dalam, larangan, spec
   logo/end card bila ada, submit_mode live karena preApproval false).
2. **S1 Akuisisi:** unduh materi hanya dari Google Drive resmi campaign
   (trailer, klip film, lagu, making-of) sesudah aksesnya terbuka; catat
   sha256 + asal di `sources.json`. Materi di luar Drive tidak dipakai.
3. **S2 Probe + inventaris:** probe, deteksi scene, contact sheet trailer
   dan klip; tandai momen hook-able (pertanyaan cerita, bukan judul).
4. **S3 Transkrip:** dialog Inggris → whisper `-l en`, ASR-ganda; kata
   tak sepakat = [T] untuk telinga Skipper, tidak ditebak.
5. **S4 Seleksi + beat map tertulis:** satu momen utama, hook dari cerita,
   payoff 3–5 detik terakhir, nol dead air; durasi mengikuti brief dalam
   (pola historis 30–60 dtk; kini durasi mengikuti kelengkapan cerita menang atas condong pendek). Pilihan
   ending dicatat di `brief.json`.
6. **S5 Reframe ke rasio target:** crop terverifikasi visual per shot (G-CROP);
   shot panorama lebar → pan/fit, bukan crop sempit.
7. **S6 Audio:** audio asli materi; tanpa musik tambahan di atas dialog;
   loudnorm −18 LUFS / TP −3,5. Bila sound resmi wajib → cabang posting
   manual in-app (lihat audit), file final tanpa lagu tempelan.
8. **S7 Caption cards:** dialog → `cards.json` manual dari jeda ucapan,
   teks verbatim 2–7 kata per kartu, celah ≥0,04 dtk, `kartu_lint` lolos.
9. **S8–S9 Render draft + QC otomatis:** `qc_all` 0 FAIL (termasuk
   `srt_timing` bila ada sidecar), `sub_voice_check` lapis A 0 FAIL.
10. **S10 G-HUMAN:** pertanyaan dengar [T] dijawab dulu, QC tonton §2c,
    baru Skipper setuju eksplisit. Tanpa setuju = K8 revisi, maks 2 iterasi
    lalu laporan.
11. **S11 Render final + brief_audit:** 0 FAIL/0 PENDING, N/A beralasan;
    `campaign_rules_check.py` pra-upload fail-closed (campaign masih
    aktif, budget <98% terpakai, teks wajib/larangan, butir manual
    terverifikasi sungguhan).
12. **S12 Posting + submit (sesudah persetujuan Skipper, lock #11; login agen per lock #13):** posting ke akun TikTok
    niche film EN, caption memuat #CloudGirl (+ teks wajib brief dalam),
    verifikasi tayang publik, **submit link ke Content Rewards ≤30 menit**
    sesudah posting. Satu post satu campaign selamanya.
13. **S13 Log + tracker:** catat di `campaign_tracker.py` (waktu tayang,
    submit, status pending), pantau views/status; earnings tetap $0
    sampai minimum terlewati + approved. Penolakan → jadi aturan
    ter-encode sebelum klip berikutnya (§5.7).

Volume awal yang disarankan: **1 klip uji** sampai statusnya jelas
(approved + views melewati 714), baru putuskan lanjut volume. Akun baru
diramp pelan (2–3/hari) hanya sesudah klip pertama terbukti.

## 4. [ARSIP rencana 23 Des] Yang dibutuhkan dari Skipper

1. **Email khusus clipper** (terpisah dari pribadi) untuk akun Content
   Rewards/Whop + TikTok; password lewat halaman aman, bukan chat.
2. **Buat akun sendiri:** Content Rewards (18+, satu akun per orang),
   hubungkan + verifikasi akun TikTok niche film/entertainment bahasa
   Inggris (statistik publik), siapkan metode payout Whop atas nama
   sendiri (bank Indonesia/PayPal) — verifikasi identitas bila diminta.
3. **Join campaign Cloud Girl** lalu kirim/screenshot brief utuh di dalam:
   1 creator requirement, 2 file referensi (tautan Drive), durasi,
   caption/hashtag wajib, larangan, tenggat. Dari situ aturan ku-encode
   dan produksi jalan.
4. **G-HUMAN** pada draft klip pertama, lalu posting + submit sendiri
   dalam jendela 30 menit (kuberi checklist persisnya saat file final siap).

## 5. [ARSIP rencana 23 Des] Langkah berikutnya persis

1. Skipper siapkan email khusus + akun Content Rewards dan TikTok (langkah
   4.1–4.2 di atas).
2. Skipper join Cloud Girl Movie Clipping, baca creator requirement-nya —
   bila akun baru tidak eligible, berhenti di sini dan kita pilih campaign
   cadangan dari shortlist Hunter.
3. Brief dalam + tautan Drive diteruskan ke private → `campaign-rules.json`
   ter-encode, materi diunduh dari Drive resmi, produksi klip pertama
   S0–S11.
4. G-HUMAN Skipper → posting + submit ≤30 menit → catat tracker → pantau
   approved/views terhadap gerbang 714 views.
