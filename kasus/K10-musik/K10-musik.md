# K10 — Klip musik / MV campaign [T]

> Status validasi: "[T] use case baru v0.33.0, belum divalidasi produksi; dua klip pertama SHAB/Weeknd ditahan menunggu penilaian pemilik, belum join/posting/submit".
> Rincian: use case baru v0.33.0 (28 Des 2026, perintah pemilik "Gimana cara
> mengklip musik? Coba cari knowledge. Sebagai use case baru"). Semua [T],
> belum divalidasi produksi: dua klip pertama (SHAB, The Weeknd, 28 Des 2026)
> ditahan menunggu penilaian pemilik, belum join/posting/submit, brief lengkap
> terkunci join. Lock dan klaim validasi K1–K9 tidak berubah.

## 0. Apa bedanya dari kasus lain

Musik adalah satu-satunya kasus **audio-first**: yang dipromosikan campaign
adalah lagunya (official sound), visual adalah kendaraan. Di K1/K7 suara
menempel gambar; di K10 gambar menempel suara. Akibatnya urutan kerja terbalik:
pilih jendela lagu dulu, baru cari visual yang membayar jendela itu — bukan
pilih adegan lalu tempel lagu.

Tiga pola campaign musik yang terlihat di papan (contoh nyata Content Rewards,
dibaca 28 Des 2026): (a) **official sound wajib, audio klip dimute** — footage
resmi dipotong, official sound ditempel saat posting, hanya official sound
yang terdengar (BERA, Lindsey Stirling); (b) **official sound ditempel volume
0, audio video tetap bunyi** — sound hanya untuk tautan/atribusi (Vice,
The Weeknd Hong Kong); (c) **bagian lagu ditentukan brief** — rentang detik
sound ditetapkan, salah bagian di IG/YouTube ditolak. Pola mana yang berlaku
hanya terbaca dari brief lengkap; brief terkunci join = gerbang kelayakan
playbook §2 langkah 0 belum lolos, klip ditahan bukan diposting.

## 1. Gerbang sebelum produksi (di atas gerbang kelayakan umum)

1. **Official sound teridentifikasi**: tautan sound resmi dari brief, bukan
   re-upload/pitched/lookalike. Musik dilindungi dua lapis (rekaman +
   komposisi); jalur aman hanya audio campaign, pustaka platform berlisensi,
   atau izin tertulis.
2. **Mode audio brief terbaca**: mute-klip, volume-0, atau audio MV apa
   adanya. Salah mode = ditolak walau visual bagus.
3. **Jendela lagu**: brief menetapkan rentang (mis. sound 1:28–2:00) atau
   bebas memilih hook. Bila bebas, §2 yang memilih.
4. **Footage resmi bergerak tersedia** (folder campaign/MV resmi). Still
   di-zoom gugur saringan materi empat jalur (pelajaran Sad Baby).
   **Kualitas sumber dicek sebelum edit** (`ffprobe`) — aturan umumnya
   §2 Prinsip 9 `SKILL.md` (semua use case, v0.33.1): unduh format resmi
   tertinggi yang tersedia, bukan default 720p. Crop vertikal dari sumber
   1280×720 hanya menyisakan ±405×720 lalu di-upscale 2,7× ke 1080×1920 —
   itu sebab visual pecah klip SHAB/Weeknd pertama (28 Des 2026), bukan
   bitrate render. Syarat kerja [T]: tinggi sumber ≥1080 (crop ≥607×1080,
   upscale ≤1,8×), 1440/2160 lebih baik; faktor upscale dicatat, >2× =
   TAHAN atau blurpad, jangan dipaksa crop penuh.
5. **Geo/engagement**: campaign musik sering mensyaratkan geo (mis. ≥40%
   negara tertentu) dan engagement minimum 0,5–1%; cek terhadap baseline
   akun terukur sebelum produksi.

## 2. Memilih jendela lagu (hook lagu)

- **Mulai di hook, bukan intro.** Intro 10–20 dtk pertama lagu hampir selalu
  salah untuk video pendek. Klip mulai pada beat pertama chorus/drop/baris
  paling bisa dinyanyikan ulang, bunyi sudah jalan di detik 0.
- **Uji singalong**: tandai titik yang membuat ingin ikut menyanyi; jendela
  menang adalah yang bekerja terisolasi 7–30 dtk, bukan otomatis chorus —
  baris sebelum chorus kadang lebih kuat karena membuat ingin dengar lanjutannya.
- **Jenis hook menentukan format**: chorus singalong → performa/koreo/kerumunan;
  baris plot → teks cerita di layar; baris breakup/devotion → caption relatable;
  pre-chorus lift → reveal sebelum-sesudah; drop/produksi khas (vocal chop,
  riff, beat switch) → visual energi sama.
- **Loop**: akhir jendela mengalir balik ke awal pada beat; replay terhitung
  dan menaikkan watch time. Potong di batas frasa/beat, bukan tengah kata.
- **Durasi**: brief menang; tanpa brief 9–30 dtk, jendela terpendek yang
  membayar janji. Durasi panjang hanya bila janji belum terjawab (ronde tonton
  24 video: 59–118 dtk tetap jutaan views bila janji terbuka).

### 2a. Prosedur memilih jendela (bukan menebak chorus)

1. **Petakan struktur lagu dulu**: dari lirik resmi/bagian berulang, grafik
   most-replayed, dan kreasi official sound teratas — tandai intro, verse,
   pre-chorus, chorus, drop, bridge dengan detiknya. Brief yang menetapkan
   rentang mengalahkan peta ini.
2. **Buat 3–5 kandidat jendela**, bukan satu: (a) bar pertama chorus,
   (b) lift pre-chorus masuk chorus, (c) drop/beat switch, (d) baris
   singalong paling diulang, (e) bridge menuju payoff. Tiap kandidat mulai
   di beat/frasa utuh dan berakhir di batas frasa yang bisa loop.
3. **Ukur tiap kandidat**: energi onset/RMS per detik dan beat
   (`scripts/materi/cut_signals.py`, librosa), bunyi di 0,1 dtk pertama, dan
   pengulangan melodi/lirik (bagian yang berulang = hook yang dihafal).
   Kandidat yang mulai pelan lalu naik kalah dari yang langsung hook,
   kecuali lift-nya sendiri janji yang dibayar di dalam jendela.
4. **Nilai berpasangan dengan visualnya**: frame-0 mid-aksi + wajah tersedia
   di detik itu, reaksi orang kedua hadir, payoff visual ada sebelum akhir,
   akhir loop balik ke awal di beat. Jendela lagu terbaik tanpa visual yang
   membayar kalah dari jendela kedua dengan visual lengkap.
5. **Kunci satu jendela dan catat**: detik mulai/akhir di lagu, offset
   official sound saat posting (= detik mulai jendela), alasan menang atas
   kandidat lain. Tanpa catatan ini pilihan jendela tidak bisa diaudit.

### 2b. Kandidat dari area most-replayed / retensi tinggi YouTube

Usul pemilik (28 Des 2026): jangan hanya menebak hook dari struktur lagu —
potong di area yang di YouTube-nya sering di-playback ulang atau retensinya
tinggi, dan ambil **beberapa kandidat** dari area itu untuk dinilai di §2a
langkah 3–4. Grafik most-replayed adalah bukti perilaku penonton nyata,
bukan selera editor; ia mengalahkan tebakan chorus bila keduanya bertabrakan,
tapi tetap kalah dari rentang yang ditetapkan brief.

**Cara membaca grafiknya** (heatmap di atas seek bar video YouTube resmi):

1. **Puncak = area diulang.** Tonjolan tertinggi adalah detik yang paling
   sering di-seek balik dan ditonton ulang. Catat detik tiap puncak lokal
   (bukan hanya puncak global), lebar tonjolannya, dan bagian lagu di
   detik itu (chorus/drop/baris apa). Puncak sempit tajam = momen spesifik
   (baris, drop, gerakan); puncak lebar = bagian utuh yang ditahan penonton.
2. **Lereng naik sebelum puncak** menunjukkan penonton seek ke titik itu —
   jendela kandidat dimulai **beberapa detik sebelum puncak**, di batas
   frasa/beat terdekat, supaya klip membuka dengan lift lalu membayar di
   puncak; mulai persis di puncak membuang sebab orang mengulang.
3. **Lereng turun curam sesudah puncak** = penonton pergi sesudah momennya
   lewat; akhir jendela ditaruh sebelum lereng itu habis, di batas frasa
   yang bisa loop balik ke awal.
4. **Awal rendah lalu naik** = intro dilewati penonton (konfirmasi §2:
   jangan mulai di intro). **Akhir menurun** itu wajar (outro/credit),
   bukan sinyal jendela.
5. **Bandingkan lebih dari satu video resmi** bila ada (MV resmi + official
   audio/lyric video): puncak yang muncul di keduanya adalah hook lagunya;
   puncak yang hanya ada di MV kemungkinan momen visual (adegan, cameo,
   koreo) — tetap kandidat sah untuk klip MV, tapi dicatat sebagai puncak
   visual, bukan puncak lagu, dan visual detik itu wajib ikut terbawa.
6. **Retensi hanya terbaca di analitik pemilik kanal.** Untuk video orang
   lain yang tersedia publik hanya most-replayed; jangan mengklaim angka
   retensi yang tidak terlihat. Bila kanal sendiri pernah mengklip lagu/
   artis yang sama, grafik retensi klip sendiri (detik yang ditahan,
   titik drop) ikut jadi bahan kandidat.

**Memilih kandidat dari area itu:**

1. Ambil **3–5 kandidat dari puncak-puncak lokal teratas yang berbeda
   bagian lagu** (dua puncak di chorus yang sama dihitung satu kandidat),
   masing-masing: mulai di batas frasa sebelum puncak, berakhir sesudah
   payoff puncak sebelum lereng turun habis, durasi §2 (9–30 dtk tanpa
   brief). Kandidat struktur §2a langkah 2 yang tidak punya puncak
   diturunkan urutannya, bukan dibuang diam-diam.
2. Tiap kandidat dicatat: detik puncak, tinggi relatif terhadap puncak
   global, lebar tonjolan, sumber video (MV/audio), dan tafsirnya
   (puncak lagu vs puncak visual). Tanpa catatan ini klaim "area
   most-replayed" tidak bisa diaudit.
3. Kandidat-kandidat itu lalu diukur dan dinilai berpasangan visual
   (§2a langkah 3–4): puncak tertinggi tanpa visual yang membayar
   (frame-0 mid-aksi, reaksi orang kedua, payoff) kalah dari puncak
   kedua yang lengkap. Puncak yang isinya momen visual tanpa hook lagu
   hanya menang bila mode audio brief memang menempelkan official sound
   di atasnya.
4. **Bila grafik tidak tersedia** (video baru, views kecil, most-replayed
   tidak ditampilkan): catat `most_replayed: tidak_tersedia` dan kembali
   ke kandidat struktur §2a — jangan mengarang puncak dari tebakan.
   Pengganti terdekat: kreasi official sound teratas dan komentar yang
   menyebut timestamp, dicatat sebagai bukti yang lebih lemah.

## 3. Visual membayar jendela

Pola empat jalur ronde tonton 24 video (28 Des 2026) berlaku penuh, dengan
penajaman musik:

- **Frame-0 mid-aksi + wajah** (22/24), bukan logo/cover/establishing. Nama
  artis di frame-0 hanya bila artisnya sudah dikenal audiens; artis tak dikenal
  membuka dengan baris lirik/ekspresi, nama di akhir.
- **Bunyi detik 0** (22/24): tidak ada dead air, fade-in, atau intro pelan.
- **Cut di beat**: pergantian shot di kick/snare; energi visual mengikuti
  energi jendela (chorus cepat = cut cepat, balada = tahan satu shot). Bukan
  potongan cepat membabi buta — mayoritas klip viral 0–1 cut di 3 dtk pertama,
  yang bergerak subjeknya; akselerasi di paruh kedua.
- **Reaksi orang kedua adalah struktur** (24/24): penari latar, kerumunan,
  penonton konser, reactor. Di MV: koreo grup dan shot penonton adalah reaksi
  bawaan — jangan crop sampai hilang.
- **Benda janji ditunjukkan awal, dieksekusi belakangan**: hook visual dibuka,
  payoff (ganti look, drop koreo, reveal lokasi) disimpan menjelang akhir.
- **Reframe**: subjek wajib = artis + reaksi; crop vertikal dari MV landscape
  jangan memotong wajah/koreo (§7a.7(a)); blurpad bila crop merusak.

## 4. Teks: banner janji + lirik

- **Banner persisten sepanjang klip: judul lagu — penyanyi** (perintah
  pemilik 28 Des 2026: "Kok tidak ada catch me if you can - siapa nyanyo
  dan the weekend siapa"). Bukan frasa janji generik; judul + penyanyi
  terbaca frame-0 sampai akhir.
- **Subtitle lirik verbatim tersinkron di bawah** sepanjang klip bila lirik
  resmi tersedia (perintah yang sama: "di bawah ada lyric lagu as
  subtitle"): baris penuh untuk chorus lambat, 1–3 kata untuk verse cepat,
  kata sama di posisi sama pada hook berulang. Lirik tidak dikarang dari
  ASR (ASR hanya untuk timing, teks dari lirik resmi); tanpa lirik resmi,
  banner saja dan deviasinya dicatat (keputusan klip SHAB 28 Des 2026).
- **Potong di batas frasa lirik selesai** — jendela mulai/berakhir di akhir
  baris/frasa lirik + beat, tidak memotong tengah kata/baris (perintah
  pemilik 28 Des 2026 malam: "motongnya ga pas sesuai lyric selesai").
  Bukti QC: detik mulai/akhir jendela terhadap baris lirik terakhir yang
  utuh, bukan hanya durasi.
- **Brief diam ≠ brief melarang (preventif v0.33.7).** Banner judul—
  penyanyi, subtitle lirik, dan potong batas frasa adalah aturan bawaan
  K10 yang WAJIB masuk checklist brief dan QC tiap klip musik. Brief yang
  tidak menyebut teks overlay TIDAK membatalkannya — ketiganya tetap
  dipakai. Hanya larangan/batasan EKSPLISIT brief yang mengalahkan
  (mis. XG: teks satu baris hanya 0–2 dtk lalu hilang), dan pengecualian
  itu ditulis di checklist sebagai konflik + pilihan, bukan diam-diam.
  Dasar: recreate Dropbox 28 Des 2026 malam membuang banner/lirik dengan
  alasan "tidak diwajibkan brief → aturan banner kalah" dan memotong
  jendela tanpa batas frasa — pemilik menolak: "kamu cuma motong doang!
  Caption? Subtitle lyric?" 
- Teks di zona aman tengah, jauh dari tombol kanan dan caption bawah;
  caption posting satu baris pendek + tag artis/hashtag brief.

## 5. Audio dan posting

- **Official sound ditempel saat posting** sesuai mode brief (§0); file render
  disiapkan agar sinkron: titik mulai sound = titik mulai jendela klip, lirik/
  banner dicek ulang sesudah sound ditempel (trim sound menggeser sinkron).
- Audio render tetap −18 LUFS / TP −3,5 (lock #3) untuk mode audio-video;
  mode mute-klip: render bisu disengaja dideklarasikan `qc_exceptions`.
- **Tidak ada musik lain** di atas official sound; tidak ada VO/TTS menimpa
  lagu kecuali brief meminta. Musik stok generik tidak muncul di 24/24 klip
  engagement tinggi.
- Posting/submit hanya sesudah persetujuan pemilik + audit brief lengkap
  sesudah join; catat mode audio dan rentang sound di paket posting.

## 6. QC khusus K10 (di atas QC umum + empat kanal)

1. Bunyi terukur di 0,1 dtk pertama (RMS), bukan hening/fade.
2. Frame-0 mid-aksi + wajah, banner judul—penyanyi persisten terbaca di frame penuh (frame awal/tengah/akhir); subtitle lirik di bawah tersinkron, atau deviasi tanpa-lirik-resmi tercatat; pengecualian hanya larangan eksplisit brief yang tertulis di checklist.
3. Jendela lagu = hook (bukan intro), mulai/berakhir di batas frasa lirik selesai + beat (bukti detik vs baris lirik), loop masuk akal.
4. Mode audio sesuai brief; official sound benar (bukan re-upload).
5. Reaksi orang kedua hadir; payoff visual dibayar di dalam klip.
6. Skor empat kanal: audio dinilai dari jendela + sinkron beat (belum_dinilai
   bila telinga pemilik belum menilai); visual per segmen, veto segmen kosong
   ≥0,5 dtk tetap berlaku (shot jalan kosong klip Weeknd = contoh WARN).
7. **Kualitas visual**: resolusi/bitrate sumber dan faktor upscale tercatat
   (§1.4); frame final resolusi penuh diperiksa — wajah/teks/neon pecah =
   TAHAN, perbaiki dari sumber lebih tinggi dulu, bukan sharpen berlebihan.
   Render gerak musik/neon memakai CRF 17–18 (bitrate di atas target lock #2
   dicatat sebagai WARN deviasi kualitas, bukan PASS diam-diam).

## 7. Contoh pertama (ditahan, belum divalidasi)

28 Des 2026, klaster Inggris hiburan, UGC dibuang atas perintah pemilik:
SHAB "Catch Me If You Can" (CPM $1,00) dan The Weeknd "Hong Kong" MV Edit
(CPM $1,50, official sound muted + #TheWeeknd #fayewong), masing-masing
30,00 dtk dari MV resmi detik 64–94, banner persisten, frame-0 wajah mid-aksi,
bunyi detik 0 terukur, reaksi penari latar/perempuan, payoff akhir. Keduanya
ditahan: accepting sesi login dan brief/reference terkunci join belum terbukti.
Detail lokal `produksi/hiburan-inggris-2026-12-28/README-DITAHAN.md`.

## 8. Sumber knowledge (dibaca 28 Des 2026)

- FindClout/Aura Farm, How to Clip Music Content — audio-first, official
  audio, hook 7–15 dtk di detik pertama, loop, cut di beat.
  https://findclout.com/aura-farm/how-to-clip-music-content
- Dynamoi, TikTok Organic Growth for Artists — hook ≤3 dtk, repeatability,
  lyrical hook, official sound vs original audio, uji 3–5 jendela.
  https://dynamoi.com/learn/tiktok-music-promotion/tiktok-organic-growth-strategy-for-artists
- Song Clipping Agency, pop playbook + TikTok promotion — jenis hook →
  format, singalong window, sound seeding, video creations metric.
  https://songclippingagency.com/promote-pop-song/
  https://songclippingagency.com/how-to-promote-a-song-on-tiktok/
- NimBrix, The 15-Second Cut — jendela 15–30 dtk, loop di beat, official sound.
  https://nimbrixentertainment.com/blog/music-cutdowns-for-social/
- ALTER, lyrics guide — lirik tersinkron, zona aman, official sound sinkron.
  https://alter.ink/guides/how-to-add-lyrics-to-a-tiktok-video
- In Rotatie, promote music without face — mulai di baris terbaik, faceless sah.
  https://inrotatie.com/guides/how-to-promote-music-on-tiktok
- REDLUX, short-form formats for musicians — 3-second rule, 9–18 dtk discovery.
  https://redluxmagazine.com/article/short-form-video-hooks-for-musicians
- Side-Line, why music TikTok ads fail — intro vs hook, branding artis tak dikenal.
  https://www.side-line.com/why-music-tiktok-ads-fail-in-the-first-three-seconds/
- ClippingAlpha halaman campaign BERA/Vice/Slayyyter/Lindsey Stirling/Leon
  Bridges — pola aturan official sound/mute/volume-0/rentang/geo nyata.
  https://clippingalpha.com/campaigns/bera/clipping
- Internal: `riset/engagement-empat-jalur-2026-12-28.md` ronde tonton 24 video
  (lokal, tidak ikut repo).
