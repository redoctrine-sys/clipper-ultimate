# Playbook clipper sukses [T] (v0.12.4)

> Sintesis riset 26 Des 2026: 127 sumber dibaca (78 awal + 49 sumber
> berbahasa Inggris pada review), campuran dokumentasi resmi platform/
> papan, studi data, blog kreator/agensi, forum/Reddit, dan postingan
> publik Instagram/Threads/Facebook terindeks. Angka earnings sumber
> umumnya self-reported, bukan audit pembayaran. **[T] belum divalidasi
> produksi kita** — angka di sini patokan uji, bukan gerbang dan bukan
> janji penghasilan. Dokumen ini metode saja: tanpa data akun, earnings,
> snapshot, atau checklist pengelolaan akun siapa pun.
> Pendamping: `campaign-rewards.md` (lapisan campaign + hard gate),
> `lapisan/hunter/campaign-hunter.md` (discovery + ranking), `references/taste-sambungan-qc.md`
> (QC tonton + loop pasca-posting), `pola-algoritme-media.md` (sinyal
> ranking), `aturan-akun-clipper.md` + `setup-akun-clipper.md` (akun).

## 1. Ekonomi median, bukan headline

- Median clipping murni Content Rewards **$1,00–$1,10/1k views**
  (beberapa sampel 700-an campaign, Nov–Des 2026). Fee 10% khusus
  Content Rewards (belum tuntas: laporan lain 7% [T]) (Clipster 5% withdrawal; Vyro prorata saat budget
  menipis, bio-code −25%). Floor median ±$2, cap median $175–200,
  payout median **$7,45–7,80/klip approved** (bukan per submission),
  ±$22–25/clipper/campaign. $1.000 bersih ≈ 1 juta approved payable
  views.
- Bulan pertama pemula kasual realistis **$0–80** (30 klip/bulan
  $20–55; part-time $50–300/30–60 hari). Klaim $20–250 bulan pertama
  dan earnings ekor atas (£10k/$60k per bulan) self-reported tanpa
  denominator — jangan jadi rencana.
- Campaign CPM 4–5× median itu langka; gerbangnya biasanya syarat
  tambahan brief (geo, engagement, floor), bukan CPM-nya. Contoh brief
  geo: campaign film Cloud Girl mensyaratkan 40%+ views AS dan
  engagement ≥0,20% pada CPM $5/1k — nilai campaign seperti itu
  ditentukan peluang lolos gerbangnya.
- Edit 45 menit/klip di CPM ±$1 = pay/hour negatif. Template +
  batching 10–20 menit/klip adalah kebutuhan ekonomi, bukan gaya.

## 2. Nilai campaign = expected value

```
EV bersih kanonik (lapisan/hunter/payout-papan.md / scripts/campaign/papan.py):
EV = bruto × lewat floor × approval × geo × budget × (1 − fee) × (1 − relay)
bruto = min(views/1k × CPM, cap). Bentuk tanpa geo/relay = historis.
```

**Langkah 0 — Gerbang kelayakan (semua harus lolos, dengan bukti,
sebelum satu frame pun diproduksi) [T] v0.31.0.** Satu saja gagal
atau belum terbukti = campaign ditahan, bukan diproduksi sambil
berharap. Dasar 28 Des 2026: tiga klip diproduksi lalu gugur karena
gerbang yang baru ketahuan sesudahnya — ReelFlow syarat akun 30 hari
+ 1.000 followers, Stylit pause (status API active, sisa budget ada,
tombol join mati di sesi login), WayinVideo content type UGC with
face untuk klip faceless; Samsung Belanda yang disaring dulu hari
yang sama lolos ke penilaian pemilik. Saringan yang sama, hanya
urutan waktunya yang beda.

1. **Masih menerima klip, terbukti di sesi login.** Status active di
   API publik tidak cukup (kasus Stylit). Buktinya tombol
   join/submit hidup atau label accepting clips di halaman login.
2. **Content type cocok dengan cara produksi kita.** UGC with face,
   wajib wajah/suara asli, atau wajib tampil di kamera = gugur untuk
   jalur faceless, kecuali pemilik memutuskan lain untuk campaign itu.
3. **Creator requirements terpenuhi akun yang akan posting.**
   Followers minimum, umur akun, wilayah audiens, platform yang
   diterima — dicek terhadap angka akun klaster hari itu, bukan
   diasumsikan (kasus ReelFlow).
4. **Brief LENGKAP terbaca sebelum produksi — bukan ringkasan
   publik.** Bila terkunci join, join dulu (dengan persetujuan
   pemilik) dan baca brief lengkapnya termasuk reference/lampiran
   (doc/Drive/Dropbox yang dirujuk brief). Ringkasan publik di
   halaman campaign/API TIDAK cukup: lane/format edit, durasi,
   teks overlay, sumber footage wajib, mode official sound, dan
   larangan biasanya hanya ada di brief lengkap. Brief lengkap
   belum terbaca = belum boleh produksi, tanpa kecuali stok/
   target harian. Dasar pengetatan 28 Des 2026 malam (perintah
   pemilik: "Jangan sampai produksi jika belum membaca brief
   dengan benar. Checklist dan QCnya wajib"): klip XG, Womack
   Sisters, dan Weeknd Performance diproduksi dari brief publik
   saja — sesudah join dan brief lengkap dibaca, XG ternyata
   punya 3 lane edit (15 dtk, teks satu baris 0–2 dtk, banner
   persisten + lirik kita justru melanggar), Womack mewajibkan
   footage hanya dari Dropbox approved (sumber MV YouTube kita
   tidak patuh), Weeknd Performance kepatuhannya belum terbukti
   karena brief lengkapnya belum dibaca. Ketiganya harus
   diperbaiki/ditahan sesudah produksi — biaya yang seharusnya
   tidak keluar.
5. **Akun bahasa/niche-nya ada.** Campaign bahasa lain hanya
   diproduksi bila akun klaster bahasa itu sudah ditetapkan;
   kalau belum, keputusan akunnya dulu, produksinya sesudah.
6. **Gerbang bayar masuk akal untuk akun ini.** Geo minimum,
   engagement minimum, dan floor views dibandingkan dengan baseline
   akun terukur, bukan harapan.

Hasil gerbang dicatat satu baris per campaign (lolos/gugur + sebab)
di laporan produksi, supaya gugur karena gerbang terlihat sebelum
biaya produksi keluar, bukan sesudahnya. Filter EV di bawah hanya
dijalankan untuk campaign yang lolos langkah 0.

**Checklist brief wajib, ditulis SEBELUM produksi (v0.33.5).**
Dari brief lengkap, ekstrak checklist tertulis per campaign
(`brief.json` `manual_items` / `brief_audit.md` folder produksi)
yang memuat sekurang-kurangnya: lane/format edit yang dipilih,
durasi, rasio/platform, sumber footage yang diwajibkan/dilarang,
teks overlay (isi, posisi, kapan tampil/hilang), subtitle/lirik,
official sound + modenya (mute/volume-0/audio video) + offset,
hashtag dan tag persisnya, caption, geo/engagement/like-rate
minimum, larangan, dan jendela submit. Untuk klip musik (K10) checklist
WAJIB memuat tiga butir bawaan — banner persisten judul lagu—penyanyi,
subtitle lirik verbatim tersinkron di bawah, potong di batas frasa lirik
selesai — dan ketiganya tetap berlaku bila brief diam soal teks; hanya
larangan/batasan eksplisit brief yang mengalahkannya, dicatat sebagai
konflik + pilihan di checklist (preventif v0.33.7, dasar recreate Dropbox
28 Des 2026 malam yang membuang banner/lirik karena "tidak diwajibkan
brief"). Konflik antar sumber
brief (halaman campaign vs creator requirements vs doc brief)
dicatat apa adanya dan pilihan teraman yang diambil ditulis —
jangan diam-diam memilih satu. Checklist inilah acuan QC:
sesudah render, tiap butir diaudit satu per satu terhadap file
final dengan bukti (`brief_audit`, `references/taste-sambungan-qc.md` §4);
butir gagal/belum terbukti = TAHAN, bukan PASS, dan klip tidak
diajukan ke penilaian pemilik sebagai "siap" sebelum audit itu
jalan. Checklist kosong/tidak ada = QC brief belum jalan =
produksi belum boleh mulai, apalagi posting.

Filter urut sebelum produksi (sesudah langkah 0 lolos):

1. **Budget tersisa + burn rate.** Budget >80% terpakai = risiko kerja
   gratis (heuristik; sisa absolut + burn + jumlah pesaing + waktu
   review sama penting). Pending bisa rejected saat budget habis.
   Umur budget median per papan belum terverifikasi — ukur sendiri.
2. **Floor realistis** vs distribusi views akun (bukan views terbaik).
   ±16% campaign Content Rewards mensyaratkan ≥10k views sebelum
   bayar apa pun; Vyro median floor 5.000 views.
3. **Cap dalam satuan views:** cap $200 @ $1/1k berhenti di 200k views.
4. **Approval + kejelasan brief.** Approval 7–20% BUKAN rate umum:
   yield awal pemula teramati 2–4% (mis. 2/88, 2/58), satu program
   non-Whop menolak 39,9% dari 12.120 post (74% alasan low views).
   Denominator wajib dibedakan: approved/submitted vs reviewed vs
   lewat floor. Uji mekanik 3–5 klip dulu; keputusan ekonomi sesudah
   20–30 klip.
5. **Saturasi clipper/submission** — momen obvious habis, duplikasi
   naik, approval turun.
6. **Fit bahasa/niche akun** dan geo/platform rate spesifik.
7. Pemula: per-view, bukan prize pool. Red flag: pay-to-join, brief
   kabur, gambling/trading/get-rich, brief melarang disclosure.

Diversifikasi = portofolio campaign/papan di dalam satu klaster
audiens, bukan ganti topik tiap hari. Tambah papan hanya bila ada
keunggulan nyata: budget segar, niche/bahasa sepi, floor rendah, cap
tinggi, payout cepat, fixed-pay. Jangan submit post yang sama ke dua
campaign.

## 3. Hook detik-0 dan retensi

Patokan hasil review sumber Inggris (klaim lama "hook median 1,5 dtk,
98% selesai ≤3 dtk, 7 kata, 60% tanpa cut" tidak terkonfirmasi persis):

- **Bicara/muncul di detik 0; topik jelas ≤3 detik.** Breakout Shorts
  98% mulai bicara ≤1,0 dtk; kalimat lisan pertama median 10–12 kata;
  cut visual pertama median 2,53 dtk (35.066 Shorts) — cut ±2,5 dtk
  bukan pelanggaran.
- Frame pertama = momen paling aneh/emosional/payoff visual; overlay
  teks hook **5–9 kata** di frame pertama (7 kata hanya untuk overlay,
  bukan kalimat lisan; boleh tak diucapkan hanya dengan syarat
  `references/naskah-hook.md` §1a); caption burned-in jalan; tanpa intro/logo.
- Janji di depan, jawaban ditunda; satu klip satu ide; payoff di ujung.
  Hook dari cerita/footage itu sendiri, bukan mengarang — false hook =
  rejection. Tidak ada tipe hook terbaik universal terbukti
  head-to-head; curiosity gap paling sering muncul di studi.
- Film/trailer: baris terkuat yang benar-benar diucapkan; struktur
  Hook→Context→Stakes→Escalation→Turn→CTA; social cutdown 15–30 dtk,
  2–3 momen terkuat, jangan spoiler, tone sama dengan film, end card
  title/date utuh terbaca.
- Musik: chorus/micro-hook/vokal di 0–3 dtk, segmen clippable 8–15
  dtk, cut ikut beat, bisa di-loop/diimitasi.
- Retensi: 3–8 dtk konteks minimal + mulai membayar; tengah re-hook
  tiap 2–4 dtk (cut/zoom/reaction/caption change/beat/info baru),
  dead air dibuang, eskalasi naik; akhir 2–5 dtk payoff tepat di
  ujung lalu berhenti/loop. Durasi mulai dari momen lengkap terpendek
  (15–34 dtk momen tunggal); lebih panjang bila kelengkapan cerita
  menuntutnya (menang atas condong pendek, editing §3c.5) atau retention
  graph akun sendiri membuktikan.
- Diagnosa kurva: cliff 0–3 = hook salah; slide dari dtk 10 = tengah
  datar; drop di timestamp = pause/joke gagal/context gap; flat+bump
  akhir = rewatch, buat lagi mirip.

## 4. Caption

- Wajib burned-in: 2–4 kata sekali tampil [T] subset uji di dalam lock kartu 2–7 kata, bukan aturan pengganti, kontras tinggi, sinkron
  persis ke ucapan, hindari wajah + UI bawah/kanan, highlight maks 1
  kata kunci/baris, proofread nama/angka. Versi terpisah per bahasa
  target, jangan dua track menumpuk. Hook text ≠ caption dialog.
- Lift watch time terukur hanya **5–12%** (plafon ±13,5%), bukan
  40–80% klaim vendor. Caption menang karena mute/access/bahasa
  kedua. Desain sound-on, uji lulus sound-off.

## 5. Audiens geo (AS dan negara lain)

- Syarat share negara adalah **pengecualian**: hanya 18 dari 736
  campaign Content Rewards mensyaratkan share US/Tier-1 40–70%; 733
  membayar rate sama semua negara. Baca brief sebelum beli setup apa
  pun. Bedakan 40% AS murni vs 40% Tier-1 (AS+UK+CA+AU) vs tanpa
  syarat.
- **VPN saja tidak mengubah region audiens** (dikuatkan 4 sumber
  independen). SIM region adalah sinyal lokasi yang terdokumentasi
  resmi TikTok (bersama IP + device settings), tetapi klaim SIM
  "terkuat" dan besar efek distribusinya belum terbukti terkontrol.
  Tidak ada bukti terverifikasi clipper dari luar AS berkelanjutan
  ≥40% views AS hanya dengan trick region.
- Yang bisa dikontrol: konten unmistakably target (bahasa target,
  referensi negara target, tanggal rilis target), caption bahasa
  target, posting jam zona audiens, seed awal dari komunitas target
  yang memang diikuti. Beli views meracuni rasio, memicu rejection
  dan ban.
- Ukur %negara per video pada umur konsisten (mis. 48 jam) di
  analytics platform; simpan bukti dari post publik ke analytics untuk
  campaign. Jangan: alamat palsu, beli/sewa akun negara target, jasa
  login orang lain (ToS transfer akun).
- Logika sama untuk bahasa/negara lain: bahasa + jam zona audiens +
  komunitas, bukan trick region.
- **Aturan posting geo (perintah pemilik 30 Des 2026 malam):** tiap
  posting campaign ber-geo target brief wajib (1) menyertakan 1–2
  hashtag lokal geo target di dalam jatah 4–5 hashtag caption
  (hashtag wajib brief dihitung masuk dan tidak digeser; contoh
  AU/NZ: hashtag negara/kota/musim lokal yang relevan, bukan
  #fyp/#viral), dan (2) dijadwalkan pada jam aktif audiens geo
  target menurut brief/zona target (brief menyebut jendela jam =
  jendela itu yang dipakai, dikonversi ke WIB dan dicatat di
  formulir gerbang; brief diam = jam prime-time zona target).
  **Geo tidak bisa dipaksa caption/hashtag:** hashtag lokal dan jam
  posting hanya sinyal relevansi + waktu, bukan pengubah region
  distribusi; yang menentukan approval adalah %geo penonton nyata
  di analytics. Risiko geo dicatat apa adanya di checklist brief
  butir geo_engagement, tidak diklaim teratasi oleh caption.
  Larangan/batasan eksplisit brief soal caption/hashtag/jam menang
  atas aturan ini, dicatat "brief menang".

## 6. Jam posting

- Tidak ada satu jam AS (ET/CT/MT/PT). Satu-satunya data ET murni:
  TikTok 21.00–24.00 ET terbaik 1,27×, Minggu 1,16×; Instagram
  18.00–21.00 ET 1,16× (data AS dalam-akun). Jam Buffer ternormalkan
  semua zona, BUKAN ET; Sprout waktu lokal audiens; Metricool zona
  tak dinyatakan — jangan kutip ketiganya sebagai ET.
- Efek jam dalam-kreator hanya +3% sampai tak jelas — **hook jauh
  lebih besar dari jam**. Konversi ET→WIB (EST): 18–23 ET =
  06.00–11.00 WIB besok; 21.00–24.00 ET = 09.00–12.00 WIB besok.
- Uji dua blok (sore ET vs malam ET) ≥2 minggu klip setara,
  bandingkan %geo dan median, bukan satu viral. Jam aktif analytics
  akun sendiri mengalahkan tabel umum setelah ada viewer target nyata.

## 7. Unoriginal / originality / copyright

- Empat risiko beda: distribusi dibatasi (FYF/recommendation
  ineligible), monetisasi platform ditolak (reused), copyright
  enforcement (hapus/strike/terminasi), campaign rejection.
  Unoriginal bukan "aman karena cuma keluar FYP": bisa naik level
  akun — non-recommendable, monetisasi Facebook hilang ±90 hari,
  YouTube per channel, Shorts reach re-upload turun sejak 1 Okt 2026.
- **Izin campaign menyelesaikan copyright, TIDAK otomatis
  menyelesaikan originality** (YouTube eksplisit berlaku walau ada
  izin; konten berlisensi di Facebook tetap kena). Caption transkrip/
  filter/border/crop/speed/watermark/template/reaction menonton saja
  bukan transformasi. Tes: hapus kontribusi clipper, video sama =
  bukan transformasi. Edit nyata: momen, struktur, hook, pacing,
  konteks.
- Hanya footage folder resmi; ekspor bersih tanpa watermark
  platform/tool; musik tambahan hanya lisensi jelas (musik = lisensi
  terpisah dari footage); patuhi tag/disclosure persis brief, durasi,
  masa live, larangan boost. Simpan bukti tertulis: source, lisensi,
  musik, platform, wilayah, masa, credit/disclosure, kontak
  pelepasan claim. Appeal hanya bila keliru/ada bukti lisensi.
- Diagnosis dari status resmi platform (Account check/Status/Studio),
  bukan views saja. Jangan lawan algoritme dengan posting lebih
  banyak klip bermasalah.

## 8. Volume, jumlah akun, warming

- **Volume menaikkan peluang breakout (p90), bukan median** (11,4 jt
  post: median datar di semua frekuensi, p90 naik tajam). Pita efisien
  terukur: TikTok 2–5/minggu, Instagram 3–5/minggu, YouTube
  12+/bulan. Ritme campaign 1–3 klip/hari hanya defensible sebagai
  tiket lotere p90 selama budget race dan approval tidak jatuh —
  bukan target efisien permanen. **Operasi sekarang: maks 5 post/hari
  per platform, total maks 10/hari (YouTube 5 + TikTok 5)
  `lapisan/hunter/campaign-hunter.md` §3.8 butir 10 (keputusan Skipper
  30 Des 2026 malam; tanpa ramp umur akun, jeda min 30 menit + maks 2/jam akun+platform sama +
  stop-on-warning + skip Meta tetap) mengalahkan pita efisien ini; pita tetap bacaan risiko,
  bukan target.**
  Volume pasar naik, views/post turun
  (Metricool 2026: posting +37%, views/post −48%).
- Multi-akun boleh per bahasa/niche/audiens berbeda; yang dilarang:
  spam, file identik lintas akun, fake engagement, hindari ban — ban
  bisa merembet ke akun terkait (device ban sebagai mekanisme pasti
  bukti publiknya lemah; yang terdokumentasi associated-account/
  ban-evasion). Akun tambahan hanya bernilai bila pipeline sendiri;
  sistem satu akun berulang dulu, baru salin.
- **Warming tidak ada protokol resmi** dan tidak ada trust score
  resmi; saran 24 jam–4 minggu semua folklore operator. Masuk akal
  sebagai pengurang pola bot + melatih feed niche. Berhenti
  berdasarkan indikator (feed dominan niche/bahasa target, distribusi
  non-follower jalan, tidak ada peringatan FYF-ineligible), bukan
  kalender. Angka persis like/follow/menit = preskripsi vendor.

## 9. Direct client / retainer (scaling yang terbukti)

- Scaling terbukti lewat audiens lama, klien langsung/retainer, atau
  halaman niche dibangun lama. Tidak ada kasus terverifikasi akun
  baru → income konsisten dari open campaign saja. Naikkan nilai/klip
  dulu (sumber, approval, klien), baru jumlah klip/akun.
- Spec audisi **2–3 klip/prospek** (5–10 = portofolio/batch trial);
  pesan 3–4 kalimat + link terbaik + trial berbayar **1 episode/
  1 minggu** (2 minggu bila perlu, 4 minggu batas atas); laporan
  mingguan (views, klip teratas, eksperimen berikut, follows/klik);
  lalu retainer dari biaya+jam sendiri dengan deliverable/turnaround/
  lisensi/jadwal bayar/kill fee tertulis, minta muka/separuh.
- Retainer per segmen (patokan [T], jangan campur segmen): streamer
  kecil £100-an/bulan atau $5–20/klip; creator $300–1.200; podcast
  $1.500–5.000; agency/B2B $2.500–10.000 — jangan kutip angka B2B ke
  streamer kecil. CPM brand deal ($10–30) ≠ CPM clipping (±$1).
- Campaign manager: base dari median views; usage/whitelisting/
  eksklusivitas/revisi/rush line item terpisah; tanya budget duluan;
  budget kurang → kurangi scope, bukan base.

## 10. Kesalahan pemula paling mahal

Kejar CPM tanpa budget/floor/cap/geo; produksi massal sebelum bukti
approval; telat submit (Content Rewards ±30 menit); disclosure/tag
tidak persis; footage/sound di luar izin; watermark; momen sama
dengan ratusan clipper; hapus post sebelum settlement; beli views;
bayar course/tool mahal sebelum payout pertama; hitung views total
sebagai dibayar; masuk prize pool sebagai pemula; tidak catat jam/
approval/payable/cleared sehingga pay/hour negatif terus; beli setup
geo (VPN/SIM/akun) sebelum membaca brief.

## 11. Metrik mingguan dan iterasi

Log per klip: sumber+timestamp, campaign, menit pengerjaan, approved,
views umur 7 hari, hook rate dtk-3, completion/avg % watched,
shares+saves/1k, follows/1k, traffic source, %negara target, payout
cleared. Pisahkan total views ≠ approved views ≠ payable views ≠
cleared. Pending ≠ uang.

Review mingguan ±30 klip: median views 30 klip terakhir (bukan total),
hook rate dtk-3, completion, shares+saves/1k, engagement by views,
%geo target, approval rate per campaign, payable views, payout
cleared, menit/klip, pay/hour, budget tersisa + burn rate campaign
aktif, status akun (FYF eligibility). Urut per sumber/campaign,
bandingkan median, baca kurva klip median + terbaik, **ubah satu
variabel per minggu**.

Ambang orientasi [T]: hook >70% dtk-3 solid (<50% gagal), completion
>70% sehat untuk 30–45 dtk, engagement TikTok rata-rata brand ±4,2%
by views (2025; 5,2% hanya tier follower terkecil) — syarat
engagement campaign 0,20% jauh di bawahnya, jadi gerbang itu
seharusnya mudah bila views organik nyata. Shares ≥10/1k itu level
breakout, bukan KPI pemula. Komentar tidak memprediksi breakout.

Stop rule: 2 batch berturut di bawah median sendiri → ganti sumber/
format/campaign, bukan ganti caption kesepuluh kali. Uji 4 minggu,
evaluasi hari ke-30 dengan angka cleared, bukan pending.

## 12. Kekuatan klaim

**Didukung banyak sumber:** hook detik-0/topik ≤3 dtk + teks frame
pertama + caption burned-in; satu ide/klip; payoff ditunda ke ujung;
EV campaign > CPM headline; budget race + approval gate nyata; submit
cepat sesudah posting; unoriginal = FYF-ineligible dan bisa naik
level akun; izin ≠ originality; volume = peluang breakout bukan
median; warming tanpa protokol resmi; median earnings kecil,
distribusi timpang; VPN saja tidak mengubah region; direct deal/
retainer lebih stabil dari open campaign.

**Klaim satu sumber / lemah:** SIM sinyal terkuat & urutan bobot
lokasi; 96% viewer AS setup tanpa-SIM+VPN (n=2); caption lift
38–80% (vendor); shares ≥10/1k sebagai target normal; threshold umum
25–100k views; earnings ekor atas self-reported; "shadowban selalu
14 hari"; tipe hook terbaik universal; umur budget median per papan.

**Bertentangan antar sumber:** median CPM $1,00–$1,50 (tanggal, UGC
ikut, headline rate tertinggi); realized per 1k median vs rata-rata
vs campaign besar (cap/budget); jam terbaik antar studi (zona dan
metode beda); frekuensi efisien 2–5/minggu vs volume campaign
1–3/hari (tujuan beda); warming 24 jam–4 minggu; jendela hook 1 vs
1,5 vs 3 vs 6 dtk; cut cepat vs tahan shot pertama; pendek menang
completion vs panjang menang views total; lokasi vs konten; fee
Content Rewards 10% vs laporan 7%.

## 13. Urutan kerja yang disarankan [T]

1. Pilih campaign dengan EV (bukan CPM), uji mekanik 3–5 klip.
2. Produksi hook detik-0, caption verbatim, edit nyata, patuh brief
   persis (hard gate `campaign-rewards.md` §5–§6).
3. Posting blok jam zona audiens, submit dalam jendela brief.
4. Ukur %geo + engagement + hook/completion umur 48 jam & 7 hari.
5. Ritme volume hanya selama budget race + approval tidak jatuh;
   siapkan campaign cadangan tanpa gerbang geo.
6. Log analytics per klip, review mingguan ±30 klip, satu variabel.
7. Cek status akun sesudah posting pertama; appeal dengan bukti
   lisensi bila ineligible, jangan flood.
8. Evaluasi hari ke-7 & ke-30 pakai payout cleared, approval, %geo,
   pay/hour. Gerbang geo gagal berulang → geser volume ke campaign
   tanpa geo + mulai spec clip direct creator. Bahasa/akun baru hanya
   setelah sistem satu akun terbukti berulang.
