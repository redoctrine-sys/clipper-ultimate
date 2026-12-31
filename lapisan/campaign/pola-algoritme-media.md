# Pola algoritme tiap media — [T] belum divalidasi produksi kita

> Keputusan pemilik: Meta (Instagram/Facebook/Threads) + X diskip; operasi kini TikTok + YouTube. Bagian Meta/X di bawah referensi historis, bukan urutan bangun/warming kini.

> Ditulis 23 Des 2026 dari sumber publik. Tanda: **[R]** fakta resmi
> platform (blog/help/transparency/kode publik), **[S]** catatan sumber
> sekunder [T] (wajib verifikasi ulang di halaman resmi pada hari
> dipakai), **[K]** rekomendasi kita. Tidak ada akun dibuat, tidak ada
> join/posting/submit dari dokumen ini; membuat/menghubungkan akun dan
> posting adalah keputusan Skipper (`campaign-rewards.md` §0).
> Pasangan dokumen ini: `aturan-akun-clipper.md` (aturan akun) dan
> `lapisan/hunter/campaign-hunter.md` (celah bahasa/media + tracking harian).

## Ringkasan

| Media | Sinyal terpenting | Penekan distribusi terbesar untuk klip campaign | Akun kecil |
|---|---|---|---|
| TikTok | Interaksi penonton, terutama menonton sampai habis/watch time [R] | Unoriginal/reused tanpa edit kreatif, watermark orang lain = tidak layak For You [R] | Follower count bukan faktor langsung rekomendasi [R] |
| YouTube Shorts | Dipilih ditonton vs di-swipe, lalu avg. % viewed, lalu like/survei kepuasan [R] | Reupload tanpa perubahan signifikan = reach Shorts turun [S]; reused content membunuh monetisasi [S] | Ada jalur tes audiens kecil berbasis topik tanpa riwayat channel [S] |
| Instagram Reels | Watch time, likes per reach, sends per reach [S dari pernyataan resmi Mosseri] | Unoriginal/watermark/border/teks menutupi mayoritas gambar = lebih jarang direkomendasikan [R] | Reel baru dites ke audiens kecil non-follower, yang terbaik diperluas [S] |
| Facebook Reels | Prediksi watch-to-end, share, comment, time spent [S dari system card Meta] | Unoriginal (stitching, caption saja, border, speed change) dideprioritaskan + bisa non-recommendable/demonetisasi [R] | Feed berat ke relasi; Reels jalur discovery ke non-follower [S] |
| X | Skor = Σ bobot × probabilitas aksi; share copy-link bobot positif terbesar, report/mute negatif terbesar [S dari kode publik] | Report/mute/block/not-interested; post >48 jam tidak direkomendasikan [S] | Ada new-author boost dan out-of-network discount di kode [S] |

Prinsip bersama [K]: semua media memprediksi perilaku penonton per
orang, bukan memberi skor kualitas absolut ke video. Angka ambang
(tes audiens berapa orang, completion berapa persen lolos) **tidak
dipublikasikan platform mana pun** — dokumen ini tidak mengarangnya;
yang bisa kita kendalikan adalah hook, completion, dan originality.

## TikTok

- Sinyal [R]: tiga kelompok — interaksi pengguna (like, share, akun
  diikuti, komentar, konten dibuat), informasi video (caption, sound,
  hashtag), pengaturan device/akun (bahasa, negara, device; bobot
  lebih rendah). Sistem memprediksi probabilitas like/share/comment/
  skip dan menggabungkannya jadi satu skor. Indikator kuat seperti
  menonton video panjang sampai habis berbobot lebih besar dari
  indikator lemah seperti negara yang sama. Untuk kebanyakan pengguna
  interaksi, termasuk waktu menonton, berbobot paling berat.
- Akun kecil [R]: "neither follower count nor whether the account has
  had previous high-performing videos are direct factors in the
  recommendation system." Video akun besar bisa dapat views lebih
  hanya karena basis follower-nya. Ukuran tes audiens awal tidak
  dipublikasikan [T].
- Penekan [R]: konten unoriginal/reproduksi tanpa edit baru/kreatif —
  termasuk watermark/logo orang lain yang terlihat — dan konten
  kualitas rendah (klip sangat pendek, GIF saja) tidak layak For You
  feed. Fake engagement (like-for-like, insentif palsu), promosi
  berbayar tanpa disclosure, dan konten sensitif tertentu juga tidak
  layak For You. Akun yang berulang memposting konten tidak layak
  bisa dibuat tidak layak For You secara keseluruhan [S].
- Implikasi klip [K]: hook harus menahan swipe di detik pertama dan
  payoff sebelum penonton pergi, karena completion adalah sinyal
  terkuat yang diakui. Kartu caption transkrip BUKAN transformasi originality (playbook
  v0.12.4); edit nyata = momen, struktur, hook, pacing, konteks. Jangan
  ada watermark platform lain. Sound
  resmi campaign adalah informasi video yang dibaca sistem; sound
  yang sedang naik membantu penemuan, tapi lock #38–#44 tetap menang.
  Durasi: tidak ada durasi ideal resmi; yang dinilai selesai ditonton,
  jadi klip lebih pendek lebih mudah completion penuh, klip panjang
  hanya bila payoff-nya menahan. Frekuensi/jam posting: tidak ada
  angka resmi [T]; konsistensi niche membantu sistem membaca akun.

## YouTube Shorts

- Sinyal [R]: Shorts diranking dari performa dan personalisasi.
  Urutan yang disebut resmi: apakah penonton memilih menonton,
  mengabaikan, atau "not interested"; lalu apakah mereka bertahan
  (% viewers who chose to view, avg. view duration, avg. % viewed);
  terakhir apakah mereka menikmatinya (likes dan survei pasca-tonton).
  Personalisasi dari Shorts/channel/topik yang pernah dinikmati dan
  lagu/audio tren yang pernah di-engage. Faktor luar: minat topik,
  kompetisi, musiman.
- Akun kecil [S]: YouTube menyatakan ada bagian sistem yang tidak
  bergantung riwayat penonton dengan channel itu — video dicocokkan
  dari topiknya ke penonton yang mungkin suka, dites ke kelompok
  kecil, diperluas bila ditonton. Subscriber bukan janji distribusi.
  Ukuran kelompok tes dan ambang perluasan tidak dipublikasikan [T].
- Penekan [S]: channel yang kebanyakan reupload video kreator lain
  tanpa perubahan signifikan kemungkinan dapat reach lebih kecil di
  Shorts feed (pernyataan YouTube Okt 2026 via sumber sekunder).
  Reused content tanpa komentar/modifikasi signifikan membunuh
  monetisasi YPP se-channel (lihat `aturan-akun-clipper.md`); izin
  pemilik asli tidak menyembuhkannya.
- Implikasi klip [K]: frame pertama adalah thumbnail sekaligus hook —
  % memilih menonton adalah gerbang pertama, jadi momen paling kuat
  di depan, bukan logo/kartu judul. Avg. % viewed menghargai loop
  yang rapi dan payoff di akhir. Judul/deskripsi menyebut topik
  dengan kata polos membantu pencocokan topik untuk channel baru.
  Audio tren yang relevan membantu personalisasi, tapi campaign sound
  resmi tetap mengikuti brief. Views-to-pay: Shorts channel baru bisa
  meledak dari satu tes audiens, tapi juga bisa berhenti di tes itu;
  jangan andalkan satu klip, andalkan seri klip satu niche.

## Instagram Reels

- Sinyal [S dari pernyataan resmi]: tiga sinyal terpenting menurut
  Adam Mosseri — watch time, likes per reach, sends per reach. Likes
  sedikit lebih penting untuk follower, sends sedikit lebih penting
  untuk non-follower. System card Reels Meta memprediksi antara lain
  menonton <3 detik, menonton lebih lama dari 95% penonton, share
  (termasuk ke luar Instagram), comment, memakai audio, follow.
- Akun kecil [S]: reel baru pertama ditunjukkan ke audiens kecil,
  yang berkinerja terbaik ditunjukkan ke kelompok yang makin besar;
  Instagram menyatakan sengaja mengetes postingan kreator kecil.
  Follower menentukan connected reach, bukan kelayakan discovery.
  Ukuran audiens tes tidak dipublikasikan [T].
- Penekan [R]: reel yang lebih jarang dilihat — muted, blurry,
  resolusi rendah; mengandung border, logo, atau watermark; mayoritas
  gambar tertutup teks; bukan video orisinal; melanggar Community
  Standards/Recommendation Guidelines. Stitching klip atau menambah
  watermark saja bukan material edit [R]. Akun yang berulang
  memposting konten orang lain tanpa material edit bisa kehilangan
  kelayakan rekomendasi [S]; konten orisinal menggantikan repost
  identik di rekomendasi [S].
- Implikasi klip [K]: sends per reach adalah mata uang discovery —
  klip yang membuat orang mengirim ke teman (relatable, lucu,
  "ini kamu banget") mengalahkan klip yang sekadar di-like. Kartu
  caption jangan menutupi mayoritas frame dan jangan pakai border
  tebal; ekspor bersih tanpa watermark platform lain. Hook <3 detik
  eksplisit diprediksi sistem. Sound dari library Instagram atau
  audio orisinal disebut resmi sebagai ciri reel yang direkomendasikan
  [R]; sound campaign di luar library adalah risiko distribusi yang
  dicatat, bukan dilanggar diam-diam.

## Facebook Reels

- Sinyal [S dari system card Meta]: Feed dan Reels memprediksi antara
  lain scroll lewat tanpa engage, waktu yang dihabiskan, menonton
  reel sampai habis, share, comment, hide/"see less". Feed berat ke
  relasi (teman/keluarga/Page yang diikuti); Reels adalah permukaan
  discovery ke non-follower. Bobot per orang berbeda; tidak ada
  frekuensi/jam posting resmi [S].
- Akun kecil [S]: Page baru tidak punya relasi, jadi discovery-nya
  hampir semua dari Reels dan rekomendasi; originality adalah syarat
  masuk rekomendasi itu. Tidak ada angka tes audiens terpublikasi [T].
- Penekan [R]: Meta memprioritaskan konten orisinal di Feed dan Reels
  dan mengurangi reach unoriginal. Orisinal = difilmkan/diproduksi
  pemilik profil/Page, atau remix/overlay pihak ketiga dengan
  kehadiran kreator di layar yang menyajikan hal yang benar-benar
  baru. Menonton sambil reaksi wajah, stitching klip, menarasikan isi
  layar tanpa tambahan berarti = unoriginal, dideprioritaskan.
  Duplikat/edit minor (reupload, border, caption saja, ubah speed)
  juga unoriginal. Berlanjut memposting unoriginal bisa membuat akun
  non-recommendable dan demonetisasi. Spam caption panjang/tidak
  terkait dan engagement bait juga menekan distribusi [S].
- Implikasi klip [K]: ini penekan terbesar untuk celah Facebook kita.
  Klip campaign polos (potong + kartu caption) persis pola yang Meta
  sebut unoriginal, jadi views-to-pay Facebook hanya realistis bila
  brief mengizinkan lapisan orisinal yang berarti — narasi/analisis
  kita, struktur cerita baru, bukan sekadar caption. Campaign yang
  melarang modifikasi adalah campaign yang distribusi Facebook-nya
  patut diragukan, catat di shortlist. Page per klaster tetap jalurnya
  (`aturan-akun-clipper.md`); jangan akun personal kedua.

## X

- Sinyal [S dari kode publik x-algorithm, Nov 2026]: For You
  menggabungkan post in-network dan out-of-network, diranking model
  Phoenix yang memprediksi sekitar dua lusin aksi (like, reply,
  repost, quote, share/DM/copy-link, klik, dwell, detik video
  ditonton, follow) dan menjumlahkannya dengan bobot tetap:
  skor = Σ bobot × probabilitas aksi. Bobot positif terbesar share
  copy-link (20), reply/quote/share DM (5), follow (4), like (0,708).
  Negatif terbesar report (−234), mute (−58,8), not interested
  (−55,72), block (−31,2). Angka ini bobot atas probabilitas prediksi,
  bukan hitungan engagement mentah, dan nilai produksi bisa berbeda
  dari repo publik [S].
- Akun kecil [S]: kode memuat new-author boost, out-of-network
  discount, dan repeated-author decay. Post lebih tua dari 48 jam
  tidak direkomendasikan di For You. Follower membantu in-network,
  tapi out-of-network adalah jalur discovery akun kecil.
- Penekan [S]: sinyal negatif (report/mute/block/not interested)
  berbobot jauh lebih besar dari like; konten identik antar akun
  dilarang aturan multi-akun (lihat `aturan-akun-clipper.md`);
  engagement bait dan spam masuk visibility filtering.
- Implikasi klip [K]: di X yang dibayar campaign adalah views, tapi
  yang menggerakkan distribusi adalah reply/quote/share — klip yang
  memancing komentar pendapat mengalahkan klip yang sekadar ditonton.
  Umur post pendek (48 jam) berarti jam posting lebih menentukan di
  X daripada media lain dan klip lama tidak akan bangkit lagi.
  Dwell/detik video ditonton diprediksi, jadi hook visual tetap
  penting. Program X sendiri tidak membayar repost; uangnya dari
  papan (`aturan-akun-clipper.md`).

## Implikasi bersama untuk klip campaign kita [K]

1. **Originality adalah gerbang, bukan hiasan.** Di TikTok, Instagram,
   dan Facebook, klip potong-tempel tanpa lapisan kreatif berarti
   bisa tidak layak rekomendasi sama sekali — views-to-pay tidak akan
   tercapai berapa pun CPM-nya. Lapisan itu adalah pilihan momen, struktur
   beat, hook, pacing, dan konteks (caption transkrip saja bukan
   transformasi); campaign yang melarang modifikasi
   ditandai risiko distribusi di shortlist Hunter.
2. **Hook detik pertama + completion** adalah sinyal bersama terkuat.
   Momen terkuat di depan, payoff dibayar, loop rapi. Ini sejalan
   lock #6/#34–#37 (hook dari cerita; premis awal ≤3 dtk film/campaign, lengkap ≤10 dtk naskah K2).
3. **Share/send/reply mengalahkan like** untuk discovery di Instagram
   dan X; rancang satu momen yang layak dikirim/dikomentari per klip
   tanpa engagement bait (bait menekan distribusi di semua media).
4. **Akun kecil tidak dihukum follower-nya** di TikTok/YouTube/
   Instagram; yang menentukan adalah respons tes audiens awal.
   Konsistensi klaster/bahasa membuat tes itu tepat sasaran — alasan
   tambahan satu akun satu bahasa multi-niche seklaster (`aturan-akun-clipper.md`).
5. **Watermark platform lain dan border tebal** menekan di Instagram
   dan TikTok; ekspor bersih per media dari file master yang sama,
   jangan unduh dari platform lain.
6. **Sound**: sound resmi campaign membantu penemuan di TikTok/
   YouTube/Instagram bila memang sound yang dipakai penonton niche
   itu, tapi tidak bisa ditempel lewat API dan risiko Content ID —
   lock #38–#44 menang, pengerjaan manual dicatat di brief.
7. **Durasi/frekuensi/jam**: tidak ada angka resmi platform [T].
   Durasi mengikuti completion (pendek yang selesai > panjang yang
   ditinggal), frekuensi mengikuti kapasitas dan batas submit papan,
   jam posting tidak punya angka resmi platform; blok ET playbook
   (TikTok 21.00–24.00 ET, Instagram 18.00–21.00 ET) adalah hipotesis uji
   berefek kecil (+3% s.d. tak jelas dalam-kreator), bukan jam emas — hook
   jauh lebih besar. Di X jendela 48 jam tetap menentukan.
8. **Views realistis Hunter** (bawaan 1.000) harus dibaca per media:
   Facebook tanpa lapisan orisinal dan X sesudah 48 jam adalah dua
   tempat views-to-pay paling mungkin meleset; TikTok/Shorts/Reels
   akun kecil bisa melampauinya dari satu tes audiens yang lolos.
   Tracking harian Hunter yang membuktikan angka realistis kita,
   bukan dokumen ini.

## Sumber utama (diakses 23 Des 2026)
- TikTok rekomendasi [R]: https://newsroom.tiktok.com/how-tik-tok-recommends-video-for-you?lang=en-MY · https://www.tiktok.com/safety/en/transparency/recommendation-system
- TikTok kelayakan For You [R]: https://www.tiktok.com/safety/en/policies-and-engagement/fyf-standards?cgversion=2024H1update
- YouTube Shorts discovery [R]: https://support.google.com/youtube/answer/11914225?co=YOUTUBE._YTVideoType%3Dshorts · rekomendasi umum [R]: https://support.google.com/youtube/answer/16089387?hl=en&linkId=64185259
- YouTube channel baru/tes audiens [S]: https://outlierkit.com/resources/how-youtube-recommends-new-channels/ · https://famenado.com/blog/youtube-algorithm-2026-small-channels
- Instagram sinyal teratas/tes audiens [S]: https://buffer.com/resources/instagram-algorithms/ · https://handlepilot.com/blog/instagram-algorithm · https://www.whattoupload.com/blog/how-the-instagram-algorithm-works
- Instagram orisinal/rekomendasi reel [R]: https://help.instagram.com/1800814370401535 · https://help.instagram.com/1525585517644948
- Facebook orisinal vs unoriginal [R]: https://about.fb.com/news/tag/spam/feed/ (arsip newsroom Meta, termasuk "Rewarding Original Creators on Facebook" Mar 2026)
- Facebook ranking/Reels system card [S]: https://www.trackmedia.app/blog/how-does-the-facebook-algorithm-work · https://kreatix.cc/learn/facebook-reels-views-dropped/ · https://postease.co/blog/how-the-facebook-algorithm-actually-works
- X kode publik [R kode/S bobot]: https://github.com/xai-org/x-algorithm · bacaan bobot [S]: https://quilko.com/blog/x-algorithm-explained · https://dev.to/abhishek_br/i-read-xs-open-source-ranking-code-2026-heres-what-actually-decides-your-reach-40h9

### 3.5 Review traffic (dikunci Skipper, 24 Des 2026)

Traffic klip di-review, bukan hanya diatur. Dua tahap:

1. **Sebelum posting** — checklist QC tonton `references/taste-sambungan-qc.md`:
   hook 3 detik pertama berisi taruhan/pertanyaan, retensi satu
   gagasan per klip, caption menempel ke ucapan, payoff dan re-hook,
   kecocokan bahasa/niche audiens, sound resmi campaign, jam posting
   zona audiens. Penekan distribusi dicek: watermark, reupload
   mentah, caption bahasa lain, klip sama di dua akun.
2. **Sesudah posting** — loop pasca-posting `campaign_tracker.py`
   mencatat views, retensi, dan median per klip/akun/bahasa/niche.
   Format yang menang diulang, hook yang kalah diganti; kesimpulan
   review traffic masuk summary pagi bersama ranking bahasa dan
   niche, supaya pilihan campaign berikutnya menumpang demand yang
   terbukti, bukan tebakan.
