# Acuan engagement empat jalur — stack pembelajaran [T]

Hierarki: perintah pemilik > gerbang mesin > brief tertulis > dokumen; brief tidak pernah mengalahkan izin/rate limit/stop-on-warning/owner-skip Meta.

> Perintah pemilik 28 Des 2026 malam: poin belajar engagement yang sudah
> masuk di-stack dan dijadikan acuan pembelajaran ke depannya. Dokumen ini
> adalah **tumpukan (stack) tetap** hasil loop belajar engagement 4×/hari:
> tiap ronde baru **menambah/mengoreksi baris di sini**, bukan mengganti
> dokumen dan bukan berhenti di file riset lokal. File riset per ronde
> (`riset/engagement-empat-jalur-*.md`, lokal, tidak ikut repo) adalah
> bukti mentahnya; yang dipakai produksi adalah dokumen ini.
>
> **Kedudukan:** acuan, bukan lock. Urutan menang satu-satunya:
> **perintah pemilik > gerbang mesin > brief tertulis > dokumen**
> (termasuk lock/editing/acuan ini). Bila brief
> melarang sesuatu yang acuan ini sarankan (mis. banner persisten, hashtag
> tambahan, teks overlay), **brief menang** dan penyimpangan dari acuan
> dicatat, bukan dilanggar diam-diam. Semua angka [T] belum divalidasi
> produksi kita; angka vendor ditandai [T vendor].

## 0. Cara stack diperbarui (wajib tiap ronde loop)

1. Ronde belajar (4×/hari) menonton klip setipe campaign **satu per satu**
   (perintah pemilik 28 Des 2026: "Tonton 1 persatu", "aku butuh data
   4 jalurnya") di TikTok/YouTube/Instagram/Facebook; studi besar boleh
   melengkapi, tidak menggantikan tonton langsung.
2. Temuan baru ditulis ke file riset ronde itu dengan angka + sumber +
   perbandingan klip kita, **tanpa mengulang** yang sudah ada.
3. Poin yang lolos jadi pola (berulang lintas klip/platform, atau angka
   studi besar) **di-stack ke dokumen ini** pada jalur yang benar,
   dengan tanggal ronde + n + sumber singkat. Poin yang terbantah ronde
   berikutnya dikoreksi di tempat dengan catatan koreksinya, bukan
   dihapus diam-diam.
4. Tiap produksi klip campaign memeriksa acuan ini saat memilih momen
   dan saat QC empat kanal; penyimpangan sadar dicatat di production-log.
5. Sesudah posting, hasil nyata kita (viewed%, retensi 3 dtk, share/1.000,
   engagement, %geo) dibandingkan ke acuan; data kita sendiri yang
   cukup besar mengalahkan angka luar.

## 0b. Seleksi knowledge (31 Des 2026, perintah pemilik)

Pemilik: "dari knowledge-nya diseleksi, diperbaiki mana yang
bertentangan dan mana yang bisa jadi gate" — sesudah menangkap
knowledge bertumpuk tapi tidak diterapkan. Hasil seleksi tiga kelas;
yang kelas A tidak lagi bergantung ingatan agent.

**Kelas A — gerbang mesin fail-closed** (`posting_gate.py` field
`knowledge_terpilih` + cek caption, v0.34.21; tanpa bukti sah =
TAHAN, pengecualian hanya larangan eksplisit brief dicatat beralasan,
brief diam tidak membatalkan):

| Knowledge | Bentuk mesin |
|---|---|
| Jangkar keakraban ≤1 dtk (19:56) | jenis + detik + bukti |
| Twist paruh akhir (19:56) | teks + detik > separuh durasi |
| CTA akhir eksplisit (review akun) | jenis sah + detik akhir; minta like/comment bait ditolak |
| Caption pertanyaan/prompt kirim | `?` atau prompt kirim di caption; minta like/comment bait/kata kasar kuat ditolak; hashtag maks 5 |
| Re-hook klip >25 dtk | `rehook_detik` 12–20 |
| Loop hanya ≤15 dtk | `varian_loop` + durasi |
| Momen jenuh ≥3 | jumlah terukur + sudut baru |
| Part 2 hanya pemenang | kelipatan median Part 1 ≥2 |
| Teks polos, bukan karaoke | mode subtitle; karaoke hanya tuntutan brief |
| Offset/center/zona aman/dwell/kontras teks | ms ≤150, center x terukur, baseline y 1220–1440, dwell ≥1,2 dtk, rasio ≥4,5:1 |
| Satu saluran bahasa | VO di atas lirik ditolak; latar berlirik di bawah VO/dialog ditolak |
| Submit di dalam jendela papan | rencana menit ≤ jendela (Content Rewards 30 menit) |
| Kesesuaian tertulis | kata kasar kuat di caption/cover ditolak; grafis wajib catatan plafon berangka |
| Cover wajib (v0.34.18) | field `cover_thumbnail` (sudah mesin) |
| Penanda orang ≥2 (1 Jan 01:56) | ≥2 jenis berbeda ber-bukti; faceless tetap |
| Kata ganti per tujuan (1 Jan 01:56) | you=keterlibatan / I=share, teks persis dicek mesin |
| Tatapan per jenis campaign (1 Jan 01:56) | edukasi/aplikasi langsung/POV; gaya hidup tidak langsung; dekat-mengancam hanya horor |
| Reaksi terdengar (1 Jan 01:56) | detik gasp/tawa asli; laugh track stok ditolak |
| Arousal dibayar (1 Jan 01:56) | emosi + detik_dibayar; sedih = likes/save bukan share |
| Satu objek frame-0 (1 Jan 07:56) | jumlah bersaing 1, grafis bukan objek kedua; produk wajah kecil saat bukti |
| Transkrip buta (1 Jan 07:56) | dibaca utuh + entitas spesifik + frasa template terhitung |
| Register prosodi (1 Jan 07:56) | ujung U tenang/hidup; tengah hanya kunci brief; kasar konstan ditolak |
| Ekspor satu generasi (1 Jan 07:56) | generasi 1, bitrate tercatat, rencana cek versi sajian |
| Beban ucapan (1 Jan 13:56) | karakter ucapan terhitung; ≥40 hanya alasan brief/dialog |
| Subjek perbuatan (1 Jan 13:56) | jenis subjek frame-0; bicara kamera/layar tanpa orang hanya tuntutan brief |
| Jeda payoff (1 Jan 13:56) | jeda 0,5–1 dtk room tone sebelum payoff, atau masuk build official sound |
| Zoom mengikuti isi (1 Jan 13:56) | aksi/bukti→zoom-in, tempat/suasana→zoom-out, atau tanpa zoom ber-bukti |
| Puncak+akhir (1 Jan 13:56) | detik puncak terkuat + akhir puncak/reaksi di 2 dtk terakhir; ekor logo/penjelasan ditolak |
| Taruhan terukur bergerak (1 Jan 19:56) | mode ada/tanpa beralasan; jenis+nilai asli+sumber, tampil ≤3 dtk, perubahan berdetik (tengah klip >15 dtk), reveal klip sama, angka karangan/timer palsu ditolak, penanda bunyi mode tercatat |
| Sensorik ASMR (2 Jan 01:56) | mode ada/tanpa beralasan; bunyi khas dinamai ≤1 dtk, frame-0 tekstur close-up/tangan bergerak, hook janji proses/nama tekstur, klaim besar ditolak, proses selesai terlihat di klip sama, bunyi mulut hook hanya niche makanan sadar, musik latar mode tercatat |

**Kelas B — checklist manusia** (selera/konteks, tidak bisa
dibuktikan bentuknya; tetap diperiksa §6, penyimpangan dicatat):
hook janji dibayar, frame-0 mid-konflik, reaksi orang kedua ditahan,
variasi shot/bentuk U, beat-sync payoff di drop, kontinuitas format,
niche 1–2 pilar, kontinuitas sebab-akibat, napas sambungan, J/L-cut
opsi setara per masalah, cover subjek konkret terbaca (bukan abstrak),
diagnosis tiga gerbang, jangan vonis klip <24 jam, views TikTok dari
Studio, kemasan khas akun/niche (bukan template agregator),
skor transkrip buta sebagai selera seleksi segmen, kalibrasi
audiens dingin (engagement orang asing ±1/3 follower, lantai
121–176 views normal, breakout dipisahkan skip rate ≤±36%
bukan engagement %), cek versi sajian platform sesudah posting,
format peristiwa (challenge/komedi/reaksi) vs tutorial sebagai
konteks seleksi, wajah membeli loyalitas vs peristiwa membeli
jangkauan, target jeda terbaca penonton, kekontrasan puncak dari
baseline klip, arah zoom sebagai hipotesis isi (konteks pariwisata),
taruhan mana yang paling terbaca penonton dan seberapa besar
penghitungnya, mulai sudah bergerak (endowed progress) sebagai
pilihan segmen, urutan ranking item terkuat kedua/ketiga dulu
terbaik terakhir, kerapatan bunyi mendekati payoff, tebakan
caption sebagai bentuk pertanyaan, bunyi khas/tekstur mana yang
paling terbaca, produk dijual lewat tugas nyata before-after
bukan demo pegang-putar, metrik sensorik penyelesaian + save
per 1.000 views bukan komentar/share.

**Kelas C — dibuang/dikoreksi** (jangan dipakai lagi): hashtag
+11–18% Buffer (koreksi 1,03–1,04×), curiosity gap 60× bias
penyintas (loop terbuka 1,29×), karaoke norma penyintas (populasi
0,61×), wajah = tuas (−6% dalam kanal; yang bekerja ekspresi/
tatapan), produk close-up dulu +17% data iklan (organik tempat nyata
2,28× vs close-up 0,56×), saturasi/kontras thumbnail vendor
+39–154% (dalam-kanal +1,2%/+1,9%), aturan kata kasar 7 detik
pertama YouTube (dicabut Jul 2025), "let me know below"/minta
like/comment bait, panjangkan klip demi korelasi durasi antar-akun,
skor virality otomatis sebagai penentu, "you" sebagai trik judul
generik (21% vs 27% video panjang; you di dalam klip tetap),
"suara lebih berenergi" lurus (prosodi U; suara memilih hit
36–40%), ekspor bitrate raksasa demi kualitas (sajian TikTok
median 1,1 Mbit/s), laugh track stok, polesan studio untuk hook
dingin (UGC 21,5% vs studio 15,0%; polesan menang brand recall
saja, bukan metrik yang dibayar campaign), posisi puncak 70–80%
sebagai gerbang (praktik editor, belum ada dataset short-form),
panjang jeda ideal sebagai hukum (0,5–1 dtk titik mulai uji [T]),
senyap+teks 1,59× (n=741 goyang), hewan tertinggi sebagai aturan
universal, median format challenge/tutorial sebagai kuota seleksi,
mekanisme dopamin antisipasi sebagai bukti sebab edit,
timer/progress-bar menaikkan retensi klip pendek sebagai hukum
(belum ada uji langsung; kelangkaan d=0,31 niat beli saja),
angka presisi karangan agar terlihat berdasar, timer reset/
palsu, harga per hari/donasi spesifik sebagai angka views,
leaderboard aplikasi belajar sebagai bukti klip, minta skor
komentar sebagai engagement (comment bait), penghitung besar
jadi objek kedua frame-0, ASMR generik sebagai jalan pintas
akun kecil (terbaru 0,81–1,04× lazim akun, median Shorts kanal
<10 rb subscriber 1.700 views), klaim besar hook sensorik
(4,8% tembus 2×), bunyi mulut/kunyah hook umum, demo produk
pegang-putar/tapping tanpa proses selesai (1,03×), memaksa
format sensorik ke aplikasi/layar tanpa bunyi-tekstur khas.

**Kontradiksi yang diputus di seleksi ini:**
1. Banner persisten + subtitle keduanya vs teks dekoratif kalah +
   anggaran kompleksitas → subtitle polos default; banner hanya bila
   tidak mengulang subtitle dan satu saluran informasi per momen;
   karaoke hanya tuntutan brief/K10 lirik (gaya tampil polos).
2. Curiosity gap vs nama dikenal jangan disembunyikan → nama/jangkar
   akrab tampil dini; yang ditahan hasilnya, bukan identitasnya.
3. Reaksi wajah 24/24 vs wajah bukan tuas → ekspresi terbaca +
   tatapan ke payoff yang dinilai, bukan sekadar ada wajah.
4. Potongan cepat vs 0–1 cut 3 dtk pertama vs bentuk U → frame-0
   satu gambar terbaca, tengah variasi/cepat, penutup ditahan.
5. CTA vs share bukan CTA vs rekap → satu CTA akhir nyambung janji
   (follow part 2/kirim/save/rekap); bukan minta like/komentar.
6. Durasi panjang vs loop vs jangan panjangkan → brief mengikat;
   loop hanya ≤15 dtk; cerita sepanjang janji belum terjawab.
7. Hashtag 4–5 wajib vs nilai menyusut → tetap label topik/search
   maks 5, bukan tuas reach; waktu ke frasa topik + pertanyaan.
8. Kontras cover vs saturasi bukan tuas → kontras teks ≥4,5:1
   keterbacaan wajib; regrade footage demi feed dilarang.
9. Faceless vs penanda orang → tanpa wajah/suara kita tetap;
   sinyal orang dipinjam kata ganti/tangan POV/reaksi asli/
   konteks nyata, minimal dua. Bukan izin UGC wajah.
10. You vs I vs entitas spesifik → you di overlay/caption untuk
    keterlibatan, I untuk share, nama spesifik di judul/overlay;
    jangan campur you+I satu caption, jangan you generik judul.
11. Kompleksitas kaya vs objek bersaing → latar tekstur + suara
    kaya boleh, satu objek pahlawan; banner/subtitle/kartu
    jangan jadi objek kedua. Wajah untuk likes vs produk untuk
    perhatian produk: metrik campaign yang menentukan.
12. Kualitas ekspor vs file sajian → satu generasi dari master
    ±8–12 Mbps; yang dinilai sesudah posting versi platform.
13. Penanda orang/wajah vs perbuatan → yang menang jangkauan
    perbuatan terlihat (1,80×), bukan wajah bicara (0,75×);
    faceless tetap, penanda orang dipinjam dari perbuatan/tangan/
    reaksi. Wajah untuk loyalitas, peristiwa untuk jangkauan.
14. CTA akhir vs puncak+akhir → CTA menempel di reaksi payoff,
    bukan ekor sesudah puncak; akhir klip tetap puncak/reaksinya.
15. Napas/dead air vs jeda terencana → hening sambungan tak
    sengaja dibuang; jeda terencana ber-target + room tone
    dipertahankan. Hening digital total = glitch, ditolak mesin.
16. Informasi brief vs ucapan <40 + slideshow brief vs layar
    tanpa orang → brief eksplisit menang, dicatat alasan + risiko
    jangkauan di gerbang; brief diam tidak membatalkan. Tambah
    tangan/perbuatan bila brief mengizinkan.
17. Taruhan terukur vs angka karangan/presisi palsu → hanya angka
    asli footage/brief/layar; tidak ada angka asli = mode tanpa
    taruhan beralasan, jangan karang penghitung.
18. Penghitung persisten vs satu objek frame-0 + zona aman →
    penghitung kecil di zona aman, bukan objek kedua; subjek/
    perbuatan tetap pahlawan, taruhan terbaca ≤3 dtk.
19. Caption tebakan vs comment bait + CTA → prediksi satu angka/
    pilihan dibayar reveal klip sama; minta skor komentar dan
    menahan jawaban ke Part 2 ditolak.
20. Penanda bunyi perubahan vs official sound terkunci + satu
    saluran bahasa → brief mengizinkan: penanda non-bahasa sama;
    official terkunci: bunyi sumber, jangan timpa lirik/dialog.
21. Tekstur extreme close-up frame-0 vs tempat nyata/satu objek
    → segmen sensorik: tekstur/tangan bergerak adalah objek
    pahlawannya; segmen lain aturan tempat/objek tetap.
22. Bunyi khas dominan vs official sound/satu saluran → brief
    mengizinkan: musik latar turun/mati; official terkunci:
    mode official_terkunci, jangan timpa.
23. Hook janji proses vs curiosity gap taruhan → sensorik
    menamai proses/tekstur konkret, yang ditahan selesainya
    proses; klaim besar dilarang format ini.
24. Metrik save/penyelesaian vs CTA komentar/share → klip
    sensorik dinilai penyelesaian + save/1.000 views; CTA akhir
    tetap satu, nyambung janji, bukan minta komentar.
25. Banner janji persisten vs bocor punchline → klip humor
    banner menyebut situasi, tidak pernah kata punchline-nya;
    callback berjeda di dalam klip sah, spoiler tepat sebelum
    momen ditolak mesin.
26. Jeda terencana sebelum payoff vs timing punchline → reveal
    non-humor jeda room tone tetap; rangkaian setup→punchline→
    tawa tidak diutak-atik, jeda buatan tidak terbukti membantu.
27. Humor fisik universal vs paradoks geo → fisik/status
    reversal boleh lintas bahasa, tapi mengencerkan %negara
    target; brief bergerbang geo tetap menang. Humor kata/
    dialog cepat/deadpan hanya akun bahasa sumber.
28. Humor produk attention vs kredibilitas/ingatan brand →
    hanya lelucon masalah/hasil produknya sendiri; humor
    tempelan di depan demo ditolak. Film/podcast/streamer
    humor adalah produknya, pajak itu tidak berlaku.

29. Ancaman frame-0 vs masa menunggu → klip ketegangan
    frame-0 wajah takut/ruang gelap, ancaman masuk belakangan;
    payoff penuh-terang di awal hanya klip bahaya non-horor.
30. Banner hook persisten vs teks horor → dilema personal
    atau tanpa teks penjelasan; banner penjelas adegan ditolak
    mesin, brief mewajibkan teks dicatat brief menang.
31. Stinger bunyi kasar vs official sound terkunci → stinger
    hanya bunyi asli footage; official terkunci tidak ditimpa,
    infrasound/drone buatan ditolak mesin.
32. Takut maksimal vs feed tidak memilih → mulai ketegangan
    ringan aman; titik rumah hantu tidak dipindah mentah,
    dampak grafis tidak membeli share dan membatasi distribusi.

## 1. Urutan sebab (fondasi, ronde studi 28 Des 2026)

View tinggi bukan engagement dulu. Urutannya: **berhenti scroll
(0–3 dtk) → bertahan sampai payoff → aksi sesudah nonton
(share/save/komen)**. Engagement hasil tahap 3, distribusi diputuskan
tahap 1–2. Baseline rendah kita: klip Cloud Girl pertama 65 views,
engagement 0,00% (brief ≥0,20%) — gugur tahap 1–2, jadi caption/
hashtag tidak menolong sebelum frame-0 beres.

## 2. Jalur teks (transkrip + overlay + subtitle + caption)

- Hook mendarat median **1,5 dtk**, 98% sebelum detik 3; **84%** klip
  viral berteks pembuka median ±7 kata (768 TikTok viral, 2,69 miliar
  views — VidRocket). Overlay 5–9 kata sudah sejalan; yang menentukan
  janji yang dibayar, bukan jumlah kata.
- Tipe hook (median views/follower, n=768): POV 90×, pattern interrupt
  65×, sensory 69×, curiosity gap 60×, bold claim 31×, result-first 21×.
  Curiosity gap paling sering dipakai, bukan yang terjauh.
- **Koreksi curiosity gap (30 Des 2026 01:56):** loop terbuka yang
  menggantung saja hanya **1,29×** views lazim akun (n=2.233, Blossom),
  di bawah video lazim 2,35× — angka 60× di atas dari klip yang sudah
  viral (bias penyintas). Pertanyaan pembuka wajib ditutup/dipertajam
  di tengah (re-hook §5), bukan dibiarkan menggantung. [T]
- **Teks dekoratif kalah di populasi besar (30 Des 2026 07:56):**
  38.872 TikTok — tanpa kata 1,25×, subtitle polos **1,02×**, teks
  besar tengah 0,73×, highlight karaoke **0,61×**, animasi kata-per-kata
  **0,48×** views lazim akun (Virlo via ringkasan; jenis video bisa
  berbeda, [T vendor]). Ini mengoreksi norma karaoke ronde tonton:
  karaoke umum di penyintas, belum terbukti penyebab. Default teks =
  subtitle polos terbaca; karaoke/highlight hanya bila brief menuntut
  atau uji varian gaya teks pada footage sama membuktikan menang.
  Lirik musik verbatim tetap wajib per K10/brief — yang diuji gaya
  tampilnya, bukan keberadaan liriknya.
- **Blok bebas teks (30 Des 2026 07:56):** kosongkan atas 14%,
  bawah 35%, sisi 6% frame (Meta iklan Reels, UI organik nyaris sama);
  blok bebas ±950×979 px pada 1080×1920, kontras ≥4,5:1. QC teks
  mencatat persen frame tertutup teks + teks di luar blok bebas;
  tumpukan banner+subtitle+karaoke belum pernah diukur — ukur mulai
  sekarang. [T]
- **Zona aman UI universal + lantai keterbacaan (31 Des 2026
  07:56):** UI penonton menimpa **20–35% frame** (IG Reels ±35%
  bawah+kanan, TikTok 20–25%, Shorts tumpukan judul/kanal/subscribe
  350–484 px bawah; area teks-aman TikTok ±1080×1420) — klip bisa
  lolos QC file dan tetap kehilangan isi di layar. Satu master
  lintas platform dirancang terhadap irisan ketiganya, bukan kanvas
  editor: pada 1080×1920 kosongkan **≥260 px atas, ≥450 px bawah,
  ≥165 px kanan, ≥65 px kiri**; subtitle terbakar baseline
  **y≈1220–1440 px**, lebar baris maks ±820 px (angka panduan
  bergeser ±50 px per versi aplikasi; urutan stabil: bawah paling
  berbahaya, kanan kedua). Ini mempertegas blok bebas teks di atas
  jadi koordinat piksel yang bisa dicek mesin. Dua lantai
  keterbacaan: kontras **≥4,5:1 terhadap latar lokal terburuk** di
  bawah huruf (bukan rata-rata frame, WCAG 2.1 AA) dan dwell tiap
  baris **≥1,2 dtk** opasitas penuh atau **0,35 dtk/kata**, mana
  yang lebih lama (fade tidak dihitung). Klaim harga melanggar
  −22% completion / +22% engagement [T vendor, metode tipis] dipakai
  arah saja, jangan dikutip sebagai fakta; ±40% kreator menaruh
  teks/CTA penting di belakang UI tanpa sadar. QC teks mencatat
  koordinat banner/subtitle/CTA vs kotak aman + kontras lokal
  terburuk + dwell per kartu — pajak di 100% klip yang bisa dihapus
  total dengan cek koordinat, nol risiko brief. Bukan penjelasan
  utama median kita 107 plays, tapi pajak tetap tiap klip. [T]
- **Offset subtitle terukur (31 Des 2026 13:56):** caption terlambat
  mulai disadari penonton sekitar **+400 ms** sesudah ucapan (studi
  toleransi caption ber-jeda) — itu batas "mulai terasa rusak", bukan
  target. QC subtitle ukur **selisih onset suara pertama vs kartu
  pertama, target di bawah ±150 ms**; teks yang muncul **terlalu dini
  lebih berbahaya** daripada terlambat (terasa salah ±80 ms vs
  ±120–150 ms [T]) karena membocorkan punchline sebelum terdengar.
  Kegagalan khas alur kita: caption dibuat lalu awal klip
  dipotong/ditambah hook sehingga semua kartu bergeser seragam —
  geser global, jangan perbaiki per kartu. Klaim vendor "±100 ms =
  pemahaman +32%" tanpa tautan studi tidak dikutip sebagai fakta. [T]
- **Hashtag menyusut (31 Des 2026 13:56, koreksi angka Buffer
  +14–18% di bawah):** data dalam-akun terbaru (Virev 6,6 jt
  post/315.675 akun) post ber-hashtag hanya **1,04×** likes+komen
  di IG dan **1,03×** di TikTok, 4–5 tag terbaik IG 1,06×; peluang
  breakout tidak naik (FypSpy 83.000 Reels: tanpa hashtag 10,1%
  tembus ≥5× views lazim vs 9,1% dengan 3–5 tag); IG membatasi
  **maks 5 hashtag sejak Des 2025**; #fyp **1,01×** dibuang.
  Aturan 4–5 hashtag spesifik tetap sebagai label topik/search,
  nilainya satuan persen bukan belasan — waktu caption dihabiskan
  ke frasa topik yang sama dengan ucapan/teks layar + pertanyaan
  spesifik, bukan menyusun daftar tag. [T]
- **Uji hook terukur (30 Des 2026 01:56):** satu footage, tiga kalimat
  pembuka = 2.758 vs 85.878 vs 747.760 views (±271×, trial reels satu
  kreator). Momen terkuat diuji 2–3 kalimat pembuka berurutan, bukan
  satu varian lalu momennya disalahkan. Trial Reels membeli reach
  non-follower (median 14.800 vs 6.400) tapi likes/view turun 1,4%
  vs 4,1% dan butuh akun profesional ≥200 follower; nilai dari skip
  rate/reach non-follower. Di platform tanpa trial resmi jangan
  duplikat momen sama di akun sama (originalitas). [T]
- Subtitle/caption menaikkan watch time **5–12%** (Meta +12%, Instapage
  +5%, YouTube +7,32%); klaim 40–80% tidak terverifikasi.
- **Banner janji persisten ATAU subtitle sejak frame-0, sering keduanya**
  (ronde tonton 24 klip: tanpa keduanya hanya 3/24, ketiganya performa
  visual murni). Banner = alasan bertahan + berkomentar, subtitle =
  paham tanpa suara. Overlay yang hilang sesudah ±2,8 dtk (kebiasaan
  lama kita) adalah celah — kecuali brief mengatur teks hanya di awal
  (brief menang, mis. XG teks satu baris 0–2 dtk).
- Caption posting terukur (ronde 19:56; angka hashtag ini dikoreksi
  turun ronde 31 Des 13:56 di atas — data dalam-akun terbaru hanya
  1,03–1,04×): hashtag reach **+11%**, naik
  sampai 5 tag (+18,1%; Buffer 9,5 jt post); median views terbaik
  4 hashtag 77 rb vs tanpa 51 rb (Revid 176 rb TikTok); caption
  41–80 karakter median 67 rb vs tanpa caption 36 rb.
- Pertanyaan spesifik di caption **+26,19% komentar** (Metricool
  2,3 jt post); minta like **−60% likes — jangan pernah**. Efek
  pertanyaan terbukti di komentar, bukan views/share.
- **Peran/kredensial, daftar, demo (30 Des 2026 13:56):** hook
  membuka dengan pekerjaan/peran **3,16×** views dalam-akun (hanya
  30 video/18 akun — arah saja) tapi save/share turun 0,75×/0,73×;
  cerita orang-pertama 1,74× views, save 0,75×. Listicle 2,12× views
  + save **1,39×**, demo/tutorial save **1,58×** tertinggi (Postdom
  1.272 video/160 akun, dibandingkan median akun sendiri; sampel
  3 terbaik+3 terburuk per akun membesarkan pengali — percaya arah).
  Naskah aplikasi/edukasi digeser dari narasi orang-pertama semu ke
  **daftar bernomor/demo langkah** bila brief mengizinkan (save metrik
  aplikasi); podcast buka kredensial pembicara bila benar, jangan
  mengarang; film/musik tidak ada padanannya. Akhiran rekap nilai
  **1,52×** views + save 1,21× mengalahkan undangan lunak "let me
  know below" **0,61×** (akhiran terburuk, 30% video) — pakai rekap
  ("jadi yang berubah: ...") bila brief mengizinkan akhiran sendiri.
  Teks hook ukuran sedang 1,40×, kartu judul besar 0,38×, semua-kapital
  0,75× — sejalan koreksi teks dekoratif 07:56. Caption pertanyaan
  0,17× views di dataset ini n=23 saja vs +26,19% komentar 2,3 jt
  post: pertanyaan membeli komentar, bukan views; jangan dibalik
  jadi "pertanyaan membunuh reach". [T]
- **Keakraban teks (31 Des 2026 19:56):** frasa formula/idiom akrab
  dibaca sebagai satu unit lebih cepat; idiom tak akrab lebih lambat
  dari kalimat literal dan modifikasi idiom menambah beban — pakai
  bentuk kanonis bahasa/niche target atau kalimat literal. Nama
  dikenal adalah label pengenal tercepat: nama artis/film/lagu/
  karakter masuk overlay/judul/caption dini, jangan disembunyikan
  demi curiosity gap (yang ditahan hasil, bukan identitas). [T]
- **Acuan QC teks:** satu pertanyaan/janji spesifik ≤1,5 dtk dibayar
  terlihat di klip yang sama; overlay ≠ pengulangan subtitle; caption
  4–5 hashtag spesifik (termasuk wajib brief) + satu pertanyaan
  spesifik. Caption satu hashtag tanpa pertanyaan = konfigurasi
  terlemah terukur.
- **Penyerapan caption (perintah pemilik 28 Des 2026 malam, sesudah
  posting 10 klip Weeknd/Womack/XG caption-nya cuma hashtag brief —
  knowledge caption belum diterapkan):** caption posting **wajib**
  menerapkan acuan ini — satu pertanyaan spesifik tentang isi klip +
  total **4–5 hashtag** spesifik (hashtag/tag wajib brief dihitung
  masuk, sisanya ditambah yang relevan niche/artis/topik, bukan tag
  generik). **Brief diam soal caption tidak membatalkannya**; hanya
  larangan/batasan **eksplisit** brief yang mengalahkan (mis. caption
  persis yang ditentukan, hashtag tertentu saja, tanpa teks tambahan),
  dicatat "brief menang" + bunyi larangannya di checklist brief/
  production-log. Tidak minta like (−60%). Caption final diperiksa
  sebelum posting di `templates/posting-checklist.md`; caption tanpa
  pertanyaan dan <4 hashtag tanpa larangan eksplisit brief = belum
  menyerap acuan, perbaiki sebelum posting, bukan sesudah.
- **Caption membantu algoritma lewat kategorisasi + search, bukan
  tuas reach langsung (ronde caption-algoritma 28 Des 2026 malam,
  perintah pemilik: "Cari knowledge-nya gimana agar caption membantu
  algoritma").** Mekanismenya tiga: (1) **kategorisasi/routing** —
  caption + teks di layar + ucapan/subtitle yang sepakat memberi tahu
  platform topik klip, sehingga klip diuji ke penonton yang tepat;
  caption yang bertentangan dengan isi visual/audio didiskon.
  (2) **Search** — TikTok Creator Academy: relevansi search
  ditentukan caption, teks video, hashtag, dan search "values
  relevance over views and engagement" (akun kecil bisa menang
  search dengan kata yang tepat); Instagram Search mencocokkan kata
  pencarian ke caption/hashtag/nama profil, kata kunci di caption
  bukan di komentar, dan post publik akun profesional terindeks
  Google/Bing. (3) **Aksi** — pertanyaan spesifik menaikkan komentar
  (+26,19% Metricool), prompt kirim-ke-orang tertentu mengarah ke
  share/DM (sinyal IG terkuat sesudah skip rate). Yang caption
  **tidak** lakukan: hashtag bukan tuas reach di Instagram (Mosseri:
  tidak menaikkan reach signifikan; maks 5 hashtag sejak Des 2025)
  dan di TikTok hashtag hanya satu sinyal konten (Buffer 9,5 jt
  post: +11% reach, 5 tag +18,1%, observasional bukan kausal;
  aplikasi dilaporkan membatasi 5 tag). Feed tetap diputuskan
  retensi/hook; caption yang benar mengantar klip ke audiens dan
  pencarian yang benar, bukan menggantikan frame-0.
- **Rumus caption wajib (selama brief tidak melarang eksplisit):**
  baris 1 = frasa kata kunci polos yang orang ketik di search
  (entitas + lagu/topik + format, mis. "Hong Kong — The Weeknd
  ft. Faye Wong live performance"), bukan hashtag/emoji di depan,
  masuk ±125 karakter pertama (lipatan IG); baris 2 = satu kalimat
  konteks momen spesifik klip ini (bukan janji kosong, jangan
  menahan entitasnya); baris 3 = satu pertanyaan spesifik yang bisa
  diperdebatkan ATAU prompt kirim ke orang tertentu, tidak minta
  like; penutup = total 4–5 hashtag spesifik (wajib brief termasuk
  dan urutan wajib brief dihormati, mis. caption diakhiri hashtag
  brief), campuran entitas/lagu/genre/format, tanpa tag generik
  #fyp/#viral. Satu topik per caption, frasa kunci diulang maks
  1–2×, total ringkas ±100–220 karakter. Frasa kunci diambil dari
  sumber nyata (TikTok Creator Search Insights/autocomplete/
  related searches), bukan tebakan, dan dicatat sumbernya di
  production-log. **Triple placement:** frasa yang sama muncul di
  caption baris 1 + banner/teks hook di layar + ucapan/subtitle
  bila brief mengizinkan; brief eksplisit yang membatasi teks
  (mis. XG satu baris 0–2 dtk) tetap menang, dicatat "brief menang".
  Keyword stuffing kata tak relevan dilarang — TikTok memperingatkan
  text stacking tak relevan menurunkan trafik.
- **Edit caption sesudah posting bisa, kerjakan segera:** Instagram
  caption Reel bisa diedit kapan saja (⋯ > Edit > Done; Mosseri:
  edit caption tidak me-reset distribusi); TikTok deskripsi/hashtag
  lewat More options > Edit post, dilaporkan jendela 7 hari
  1×/hari — verifikasi di aplikasi, jangan anggap pasti. Teks yang
  terbakar di video dan sound terkunci, tidak bisa diedit. Caption
  lama yang belum menyerap acuan diperbaiki lewat edit ini, bukan
  hapus-repost (repost menghanguskan views/komentar dan bisa
  melanggar larangan repost brief).

- **Kesesuaian konten jalur teks (31 Des 2026 01:56): gerbang 0b,
  plafon bukan lantai.** Kata kasar tertulis paling mahal di
  judul/thumbnail/overlay/banner/caption — permukaan yang paling
  mudah dibaca classifier. YouTube (aturan Jul 2025): kata kasar
  kuat di 7 detik pertama kini boleh full ads, aturan lama "7 detik
  pertama harus bersih" **dicabut, jangan dipakai**; yang dihukum:
  kata sedang di judul/thumbnail = limited ads, kata kuat di
  judul/thumbnail = no ads, kata kasar di kebanyakan kalimat =
  limited, slur di mana pun = no ads; bleep/asterisk dihitung
  bersih. **Jangan pernah tulis kata kasar kuat di
  overlay/banner/judul/caption, termasuk mengutip dialog/lirik.**
- **Label #ad pajaknya kecil di akun kecil (31 Des 2026 01:56):**
  posting sponsor kreator 1–10 rb follower 0,91× engagement lazim
  vs >1 jt follower 0,50× (Virev 20,2 jt post IG/391.731 kreator);
  #ad saja 0,73×, label paid-partnership saja 0,67×, dua-duanya
  0,61× vs posting normal; studi terkontrol (Waltenrath 2024,
  65.354 post): sampai 60,1% selisih engagement iklan berasal dari
  sifat iklannya, bukan labelnya. #ad wajib brief **tidak
  disembunyikan dan tidak ditakuti**; jangan tumpuk label platform
  + #ad + hard-sell bila hanya satu bentuk yang diwajibkan
  brief/hukum (0,61× vs 0,73×). Bentuk disclosure brief tetap
  menang atas angka ini. [T]

- **Kata ganti peserta (1 Jan 2027 01:56):** "you/your" menaikkan
  keterlibatan lewat self-referencing (eksperimen + data brand FB;
  efek hilang pada kolektivisme tinggi — pasar kolektivis pasangkan
  jangkar kelompok), "I/my" menaikkan niat share (3 eksperimen
  n=887). You = komentar/keterlibatan, I = kepemilikan/share;
  jangan campur dalam satu caption. Overlay orang ketiga deskriptif
  tanpa peserta adalah penanda iklan. Ditegakkan mesin v0.34.23. [T]
- **Transkrip utuh memprediksi (1 Jan 2027 07:56):** model membaca
  transkrip utuh memilih hit 70% pasangan dalam kanal, judul 56%,
  suara 36–40% (1.500 video panjang/72 pasangan — urutan informasi
  yang dipindah, bukan angkanya mentah ke Shorts); hanya 1/94
  ukuran teknis bertahan: frasa kasual template lebih sedikit
  (±8 vs 9,5/1.000 kata). Nama alat/entitas spesifik di judul hit
  43% vs 24%; "you" judul generik 21% vs 27% kalah. Seleksi segmen
  wajib skor transkrip buta + entitas spesifik overlay/judul,
  ditegakkan mesin v0.34.23. [T]

- **Sedikit kata menang (1 Jan 2027 13:56):** ucapan <40 karakter
  median 123 rb views/20,2% tembus 1 jt vs bicara terus 68 rb/11,9%
  (176.367 TikTok ≥1.000 likes, Revid [T korelasi sampel penyintas]).
  Satu baris janji lalu bukti visual bicara; VO penuh hanya tuntutan
  brief/dialog momen, dicatat risiko. Ditegakkan mesin v0.34.24. [T]

- **Taruhan presisi asli (1 Jan 2027 19:56):** angka presisi dibaca
  hasil perhitungan (6 studi negosiasi ±1.367 orang; permintaan
  spesifik +60% donasi, harga per hari 4× dinilai bagus — konteks
  jualan, arah saja). Overlay menyebut taruhan asli footage/brief
  (skor/harga/peringkat/sisa percobaan), bukan superlatif bulat dan
  bukan angka karangan. Kelangkaan waktu d=0,31 hanya niat beli
  (193 effect size, 6/416 lapangan): timer hanya deadline nyata,
  timer reset/palsu dark pattern. Ditegakkan mesin v0.34.25. [T]

## 3. Jalur audio

- Trending/official sound **7,99×** views lazim akun vs bicara sendiri
  **2,77×** vs musik stok generik **0,70×** (51.125 video — Blossom).
  VO/TTS buatan sendiri bukan masalah utama; **musik stok generik
  pembunuh diam-diam — jangan ditambah**. Di 24 klip tonton langsung
  musik stok tidak muncul sama sekali.
- **Bunyi di detik 0 pada 22/24** klip tonton langsung (0,00–0,11 dtk).
  Dead air pembuka praktis tidak ada; pengecualian hanya visual murni
  sangat kuat/fandom IP.
- Tempo bicara tidak memprediksi views (median 150 kata/menit,
  korelasi tempo↔views 0,003, 97 rb video). Yang bocor adalah jeda:
  mentah 179 kpm saat bicara tapi 131 kpm jam-dinding; sesudah edit
  148 kpm tanpa mempercepat suara (ronde 19:56).
- **Suara AI per jenis (30 Des 2026 07:56):** 554.252 video/4.691
  kreator (Zhang dkk., stacked DiD+matching) — suara AI menurunkan
  engagement kreator beridentitas vokal mapan, **menaikkan** kreator
  kurang berpengalaman seperti akun baru kita; makin kongruen dengan
  identitas vokal, makin kecil penurunannya. Per jenis [T vendor
  10.000 klip]: edukasi/fakta AI menang watch 61 vs 57, cerita
  personal kalah **42 vs 56**. Aturan: **satu suara TTS tetap per
  akun** sebagai identitas, jangan ganti-ganti; VO AI untuk
  aplikasi/edukasi/fakta, hindari naskah cerita personal/film (audio
  asli/dialog lebih aman); pitch cenderung rendah bila pilihan ada
  (iklan TikTok, Int. J. Inf. Mgmt 2025). Label suara sendiri +17%
  views vs lagu library dalam profil sama (4,47 jt post, korelasi)
  tidak mengalahkan official sound brief musik.
- **Potongan jatuh di beat; melawan beat di bawah normal
  (30 Des 2026 01:56, diperdalam 31 Des 2026 07:56):** cut visual
  mendarat di beat **6,35×** views lazim akun (n=12.993, Blossom
  TikTok+IG 180 hari) vs video tipikal 2,35× (51.548); potongan
  melawan musik **0,93×** (3.908) — di bawah postingan normal akun
  sendiri, selisih on/off-beat ±6,8×. Kombinasi: beat-sync +
  trending sound 12,55× (3.762), beat-sync + text hook pembuka
  9,11× (2.905); sebaliknya **off-beat + musik stok generik 0,61×**
  (808, terburuk terukur — jangan pernah dua-duanya) dan
  potong-cepat off-beat 1,06× vs potong-cepat keseluruhan 3,15×:
  kecepatan tanpa beat kehilangan dua pertiga hasilnya. Korelasi
  pustaka vendor, bukan uji acak (kreator rapi beat mungkin rapi
  hal lain) — angka arah/prioritas, bukan janji. Klip musik dicek
  dua-duanya: batas frasa lirik (K10) DAN potongan visual jatuh di
  beat. **Peta beat official sound dibuat sebelum memilih segmen;**
  official sound terkunci tidak bisa digeser musiknya, tuas sahnya
  **offset mulai segmen ±1 beat + titik potong visual** supaya
  payoff/reveal/punchline jatuh di drop, bukan setup di chorus dan
  payoff di verse pelan. Grid dari estimasi BPM saja bisa meleset
  di akhir klip (120 BPM = 500 ms/beat) — pakai peta beat terukur.
  Beat lemah/tidak jelas tidak punya grid: jangan paksa mekanis;
  film dialog tanpa musik dominan padanannya titik potong di hening
  alami sebelum payoff, bukan grid BPM. [T vendor]
- **Tempo×nada + kadens vokal (30 Des 2026 13:56):** tidak ada BPM
  viral; yang ada interaksi tempo×nada. ≥140 BPM lagu mayor median
  **9.851** vs minor **2.850** pemakaian cut terverifikasi (**3,5×**,
  16,3% vs 10,3% tembus 100 rb pemakaian); <90 BPM minor memimpin
  tipis; 90–139 mayor di depan (41.761 lagu, 2.305 cut tempo
  terverifikasi). Kadens vokal puncak hook terkuat **2,5–3,5 suku
  kata/detik**, median pemakaian jatuh **43%** di ≥5,0; groove rapat
  2,46× groove longgar. Untuk campaign musik lagunya ditentukan
  brand: ini memilih **segmen 15–30 dtk mana** yang dipotong —
  hindari segmen minor ≥140 BPM ber-lirik ≥5 suku kata/detik bila ada
  pilihan segmen lain lagu yang sama. Batas: pemakaian ulang bukan
  views per klip dan lagu ramai juga paling jenuh (momen jenuh §5);
  untuk memilih segmen di dalam lagu sama, bukan mengejar lagu ramai.
  Voiceover audio utama 1,95× views dalam-akun (Postdom, save/share
  netral), konsisten suara sendiri > stok. [T]
- **Kata kasar terucap memangkas breakout, bukan median
  (31 Des 2026 01:56):** 3.765 transkrip video pendek [T vendor]:
  median views berkata kasar 17.386 vs bersih 15.827 (praktis
  sama), tapi menembus 1 jt views bersih **4,96%** vs kasar
  **2,20%** (2,25×), rata-rata 363 rb vs 119 rb. Hierarki kata
  (median): hell 56,2 rb (n=123), damn 53,9 rb (90), shit 18,3 rb
  (165), fuck 12,4 rb (235) — kata kuat 4,5× di bawah kata
  ringan. 11 video kasar yang menembus 1 jt polanya sama: kata
  kasar di tengah, bukan hook 3 detik pertama, kata ringan.
  TikTok/IG tidak menerbitkan aturan kata kasar terpisah — klaim
  "satu f-word = shadowban" tidak berdasar resmi. Audio resmi
  campaign terkunci tidak bisa di-bleep tanpa melanggar brief:
  tuas sahnya **pilihan segmen** — kata kuat jatuh di
  hook/detik pertama = segmen terlemah untuk breakout; segmen
  sama dengan kata kasar di tengah/hanya kata ringan
  mempertahankan plafon. VO/TTS sendiri: tidak ada alasan
  memasukkan kata kasar. [T]
- **Satu saluran bahasa per momen (31 Des 2026 13:56):** musik
  berlirik di bawah VO/dialog bukan latar — meta-analisis 65 studi:
  lirik mengganggu pemahaman sekitar **sepertiga simpangan baku,
  setara ucapan orang lain yang bisa dipahami**; instrumental
  mendekati nol (lambat+pelan; cepat+keras tetap merugikan). Lagu
  familiar mengganggu lebih besar; menyukai lagunya tidak
  menyelamatkan. Aturan: **musik latar di bawah VO/dialog wajib
  instrumental** — keputusan pemilihan trek, ducking tidak
  menghapus lirik yang masih bisa dipahami; **VO tidak ditimpa di
  atas lirik official sound** (VO hanya jeda instrumental/intro
  atau tidak sama sekali bila brief melarang); segmen film
  berdialog berlatar lirik dinilai lebih berat dari segmen dialog
  bersih yang setara hook-nya. Subtitle karaoke lirik di klip musik
  murni tetap sah (satu saluran bahasa dibantu teks) — yang merusak
  VO di atasnya. [T]
- **Keakraban audio (31 Des 2026 19:56):** lagu dikenal dikenali
  otak 0,1–0,3 dtk (EEG n=10), pengenalan eksplisit tercepat
  rata-rata 2,3 dtk (>12.000 pemain), potongan 0,4 dtk saja 25%
  benar judul+artis. Potongan musik/official sound dimulai dari
  segmen paling khas (chorus/riff tanda tangan/lirik judul),
  bukan intro pembangunan; kohort umur target menentukan lagu
  akrab (reminiscence bump puncak ±14 tahun). Film: bunyi tanda
  tangan IP di detik pertama bila brief mengizinkan. [T]
- **Acuan QC audio:** suara pertama detik 0, satu sumber bunyi dominan,
  reaksi terdengar sesudah payoff, napas sambungan utuh (§7a.7(e));
  hitung **kata/menit jam-dinding** klip jadi, target ±148+ — di bawah
  itu periksa jeda sambungan, **bukan percepat suara**.

- **Reaksi terdengar (1 Jan 2027 01:56):** tawa spontan orang lain
  menaikkan kelucuan lelucon garing +15–20%, posed ±10% (Current
  Biology 2019); tawa lebih menular lewat audio daripada visual,
  hanya in-group yang bekerja. Pilih segmen gasp/tawa/teriakan
  asli sesudah payoff, bukan reaksi senyap; laugh track stok
  dilarang mesin v0.34.23. [T]
- **Prosodi bentuk U (1 Jan 2027 07:56):** pitch/intensitas rendah
  dan tinggi sama-sama mengalahkan tengah (40.742 observasi);
  jitter/shimmer tengah terbaik; brightness/ZCR rata-rata negatif,
  variansnya positif. TTS kita duduk di tengah datar — pilih
  register tenang rendah (horor/dokumenter) atau hidup tinggi
  (komedi/produk), variasi mengikuti beat, tanpa lapisan kasar
  konstan di bawah dialog. "Lebih semangat" lurus dibuang (suara
  memilih hit 36–40%). Ditegakkan mesin v0.34.23. [T]

- **Jeda terencana sebelum payoff (1 Jan 2027 13:56):** antisipasi
  dan payoff fase berbeda (Salimpoor 2011, mekanisme bukan bukti
  edit); praktik jeda 0,5–1 dtk room tone sebelum reveal, satu-dua
  per klip, target terbaca. Official sound terkunci: masuk segmen
  di build, bukan tepat di drop. Ditegakkan mesin v0.34.24. [T]

- **Perubahan keadaan terdengar (1 Jan 2027 19:56):** bunyi teratur
  + kerapatan/pitch naik membangun ketegangan (mekanisme skor film;
  tempo cepat menaikkan arousal); ding/buzz/klik tally konvensi
  format, bukan angka efektivitas. Tiap perubahan skor/peringkat
  diberi penanda bunyi yang sama bila brief mengizinkan; official
  sound terkunci jangan ditimpa — pilih bunyi perubahan sumber.
  Klip musik rata kita tidak punya perubahan terdengar. Mesin
  v0.34.25 mencatat modenya. [T]

## 4. Jalur visual

- **Frame-0 sudah mid-konflik/emosi di 22/24** klip tonton langsung:
  wajah berhadapan/berteriak, aksi sudah berjalan, benda janji di
  tangan. Tidak ada logo/establishing/"halo" di satu pun. Frame-0 =
  thumbnail + judul sekaligus; logo/title card statis paling sering
  di-swipe.
- **Bukan potongan cepat:** 60% klip viral tanpa potongan di 3 dtk
  pertama (n=768); mayoritas tonton langsung 0–1 cut di 3 dtk pertama.
  Yang cepat konfliknya, bukan editnya; akselerasi cut di paruh kedua.
- YouTube Shorts viewed-vs-swiped 70–90% distribusi kuat, <60% runtuh
  [T pihak ketiga]. Retensi 3 dtk ≥85% ≈ 2,8× views vs <60% [T vendor].
- Produk dulu **+17%** view-rate 6 dtk, logo sendirian **−14%**
  (1.678 iklan TikTok, 7,3 miliar impresi — ronde 19:56). Campaign
  aplikasi/produk: frame-0 = layar/hasil produk, bukan logo/nama;
  nama aplikasi boleh tidak disebut (soft CTA) bila brief mengizinkan.
  **Koreksi konteks (30 Des 2026 13:56):** angka +17% itu data iklan
  berbayar; organik dalam-akun frame-0 **tempat nyata 2,28×** vs
  close-up produk/objek **0,56×** (Postdom). Layar/hasil tetap di
  awal, tapi **di dalam konteks tempat-pemakaian nyata**, bukan objek
  melayang di latar kosong. [T]
- Audiogram/waveform podcast mati: klip visual-edit 4,2× engagement
  [T vendor]; muka studio + teks klaim atau kejadian fisik yang jalan.
- Segmen kosong hanya ditoleransi di tepi oleh brand/fandom kuat;
  di tengah tidak ada segmen tanpa informasi (sejalan veto visual
  §7a segmen ≥0,5 dtk).
- **Variasi tipe shot > potongan cepat (30 Des 2026 01:56):**
  perubahan sudut/lokasi/tipe shot **6,16×** (n=1.399) vs shot
  berganti tiap 1–2 dtk 3,39× (n=8.091) vs satu shot panjang tenang
  **2,22×** (n=1.857), video lazim 2,35× (Blossom 51.548). Tidak
  bertabrakan dengan 0–1 cut di 3 dtk pertama: frame-0 satu gambar
  terbaca, lalu perubahan sudut/skala/jenis gambar di tengah. Klip
  film satu shot utuh = kategori 2,22×; bila brief melarang edit,
  pilih momen yang variasi shotnya bawaan adegan. [T]
- **Wajah bukan tuas (30 Des 2026 07:56, koreksi ronde tonton):**
  1,25 jt video/16.737 kanal — berwajah +3% antar-kanal tapi **−6%
  di dalam kanal sama**. Yang bekerja: ekspresi **bahagia/terkejut**
  terbaca kecil (takut/marah buruk), arah tatapan (ke kamera =
  berhenti, ke payoff/teks = mengalihkan), brightness frame-0
  (terang+sentimen positif share **+18%**, 127.843 video). Skor
  visual mengganti "ada wajah" jadi tiga cek itu; uji murah kecilkan
  frame-0 ke ±168 px, emosi masih terbaca atau tidak. [T]
- **Penyaji tetap vs orang berganti; kontinuitas faceless
  (30 Des 2026 13:56):** penyaji tetap akun di layar **1,40×** views
  dalam-akun (571 video/113 akun; consumer brands 2,17×), orang
  berbeda dari biasanya **0,69×** (187/88, Postdom). Clipping
  faceless mengganti "orang" tiap klip — persis pola 0,69× tanpa
  pengimbang. "Penyaji tetap" versi kita bukan wajah: **kontinuitas
  format yang sama persis tiap klip satu akun** — posisi banner,
  gaya subtitle polos, satu suara TTS tetap (§3), struktur janji
  sama — dikenali dalam 1 detik. Jangan ganti gaya visual per klip.
  Label jujur: hipotesis turunan belum teruji; uji dari median akun
  sesudah ±20 klip seformat. Kompleksitas objek (banyak benda
  bersaing) berhubungan negatif engagement (880 iklan); adegan
  sederhana menaikkan sinkroni atensi (eye-tracking 42 PSA). [T]
- **Kekerasan grafis/sugestif tidak direkomendasikan; ketegangan
  dan reaksi aman (31 Des 2026 01:56):** IG tidak
  merekomendasikan ke non-follower: kekerasan, seksual
  eksplisit/sugestif, promosi produk teregulasi
  (tembakau/vape/produk dewasa/farmasi), penurunan berat
  badan/operasi kosmetik. TikTok membatasi 18+/tidak layak FYF:
  kekerasan fiksi grafis, darah berlebihan, perkelahian grafis,
  momen menjelang cedera serius, perilaku seksual sugestif
  dewasa. Momen film terkuat manusia (tusukan, darah, adegan
  sugestif) persis kategori yang dipotong classifier; momen
  **sebelum** (ketegangan, ancaman belum terjadi) dan
  **sesudahnya** (reaksi wajah) bentuk aman adegan yang sama —
  contoh ronde ini klip horor ketegangan/reaksi 130–140 rb likes
  vs tusukan+darah eksplisit 2.500 likes (akun beda ukuran,
  petunjuk bentuk bukan bukti sebab). Pilihan segmen digeser dari
  momen dampak ke sebelum/sesudahnya. Produk teregulasi membawa
  gerbang rekomendasi bawaan berapa pun bagus editnya — masuk
  penilaian EV Hunter sebagai pengali risiko, bukan kejutan
  sesudah posting. [T]
- **Panjang shot berbentuk U (31 Des 2026 07:56):** pembuka dan
  penutup terpanjang, tengah dipercepat — bukan seragam, bukan
  makin cepat makin baik. Pengukuran shot-per-shot 59 TikTok
  (1.334 shot): median shot **1,03 dtk**, 48% <1 dtk, 86% <3 dtk,
  hanya ±7% ≥5 dtk; per jenis talking-to-camera median **2,8 dtk**,
  produk **1,8 dtk**, montase 1,1 dtk, before-after 0,7 dtk
  (sampel contoh bagus, deskriptif bukan hukum). Bentuk U konsisten
  dua dataset: 195 short berlabel tangan (2.711 shot) seperenam
  pertama **1,38×** rata-rata klipnya, tengah 0,83–0,91×,
  seperenam terakhir **1,05×**; 47 TikTok ≥6 shot pola sama lebih
  datar (1,08 → 0,89 → 1,12); produk shot pertama ±2,2 dtk dan
  terakhir ±3,3 dtk vs tipikal 1,8. Angka katalog scene 6,5 dtk
  bertabrakan karena beda sampel + definisi scene vs shot — yang
  dipakai bentuk U dan beda per jenis, bukan angka mutlak. Koreksi
  dua kebiasaan: satu-shot panjang 20–30 dtk sah untuk adegan
  konflik film yang menahan payoff (0–1 cut menang, §4 di atas)
  tapi **bukan default produk/aplikasi**; sebaliknya produk/
  aplikasi dipotong seragam <1 dtk membuang U — shot pembuka
  (masalah/produk terbaca) dan penutup (hasil/reaksi) justru paling
  panjang. Talking/podcast ±2,8 dtk/shot, montase/produk
  ±1–1,8 dtk. [T]
- **Cover/thumbnail TikTok + YouTube Shorts WAJIB posting (31 Des
  2026, perintah pemilik "jadikan aturan wajib ketika melakukan
  posting"):** tiap posting TikTok/YouTube (Meta bila dibuka pemilik)
  wajib cover dipilih sadar sebelum publish, ditegakkan mesin
  `posting_gate.py` field `cover_thumbnail` + kategori checklist
  `cover_thumbnail` — tanpa cover sah = **TAHAN**, cover bawaan
  platform tanpa memilih dilarang, delegasi memuat cover persis.
  Empat pemicu: **kontras tinggi** subjek lepas dari latar (bukti
  rasio terukur ≥4,5:1), **wajah berekspresi jelas** bila wajah isi
  video atau satu subjek/objek fokus besar untuk faceless,
  **curiosity gap** (taruhan terlihat, hasil ditahan, pertanyaan
  terbuka), **teks pendek** 2–4 kata terbaca sekilas di grid.
  Cover **bisa dipilih** — TikTok: pilih frame atau upload
  gambar cover + teks cover sebelum posting; Shorts: pilih frame di
  aplikasi/Studio (upload custom tergantung akun/Partner Program).
  Cover **bukan permukaan feed**: feed autoplay, detik pertama yang
  memutuskan swipe; cover bekerja di grid profil, hasil search,
  channel/shelf, dan link yang dibagikan (12–34% views Shorts lewat
  thumbnail [T Metricool]). Karena itu frame-0 tetap hook utama dan
  cover urusan kedua — jangan korbankan frame-0 demi cover. Pilih
  frame **sesaat sebelum momen besar/payoff** (ketegangan/pertanyaan
  terbuka), bukan payoff-nya: cover yang membocorkan akhir membunuh
  alasan menonton, apalagi bila caption berbentuk pertanyaan. Satu
  subjek besar jelas di **tengah band 3:4** (crop grid profil
  memangkas atas/bawah; wajah dan kata di ±1080×1440 tengah), bentuk
  besar terbaca di ukuran prangko/kuku, **2–4 kata besar kontras
  tinggi** (outline/shadow bila latar ramai), kata tidak menimpa
  subjek dan tidak masuk zona UI platform (§2 zona aman), satu
  template font/warna/layout per seri agar grid dikenali. Cover
  menjanjikan momen yang sama dengan yang dibuka klip: **janji palsu
  yang tidak dibayar di klip dilarang** (metadata jujur); kata kasar
  kuat jangan tertulis di cover dan kekerasan grafis/darah/sugestif
  di cover memicu plafon rekomendasi/age-restriction sama seperti
  judul (gerbang kesesuaian §5). Brief yang menentukan cover diikuti
  di dalam field yang sama; brief yang melarang cover/teks cover
  bertabrakan dengan aturan wajib pemilik — campaign itu jangan
  diposting, bukan waiver diam-diam. [T]
- **Saturasi warna bukan tuas; cover detail sedang (31 Des 2026
  13:56):** 1,5 juta video YouTube dibandingkan **dalam kanal yang
  sama**: thumbnail lebih berwarna **+1,2% views** (interval mencakup
  nol, tidak signifikan), lebih kontras hanya **+1,9%** — klaim
  vendor +39–154% itu efek antar-kanal, jangan dikutip. **Jangan
  regrade saturasi/kontras footage campaign demi feed** (hasil
  ±1–2%, risiko menggeser warna resmi yang brief kunci). Cover
  dipilih **berdetail sedang** (subjek + satu elemen konteks;
  dipilih 5,48/7 vs sepi 4,11, ramai 4,49 — Bilibili, bentuk kurva
  yang dipinjam) dan warna serasi penuh atau kontras subjek-latar
  tegas, bukan setengah-serasi (terburuk 3,41). Kontras **teks**
  ≥4,5:1 tetap wajib — itu keterbacaan (§2), bukan estetika
  thumbnail, tidak dibantah data ini. [T]
- **Keakraban visual (31 Des 2026 19:56):** wajah akrab diproses
  ±100 ms lebih cepat; 54 trailer TGA 2026 IP original hanya 10%
  total views, remake hampir 2× median reach franchise lain, tapi
  IP original menang pertumbuhan follower/wishlist sesudah perhatian
  didapat — keakraban memenangkan perhatian, kebaruan memenangkan
  niat. Urutan pinjam sah: wajah/karakter IP campaign > tempat/logo
  dikenal pasar > skema bayi/hewan bila footage punya > format
  akrab niche untuk campaign tanpa IP. [T]
- **Acuan QC visual:** gerbang frame-0 (subjek utuh besar + bergerak/
  mid-aksi + janji terbaca tanpa suara) sebagai veto visual; still
  di-zoom semu dan panel poligon = kubu rendah (pelajaran Sad Baby/
  Stylit), bukan varian sah.

- **Tatapan per jenis (1 Jan 2027 01:56):** tatapan langsung menang
  edukasi/aplikasi/fintech (+59% view-rate 3 dtk contoh edukasi,
  1,1 jt iklan VidMob), tatapan tidak langsung menang gaya
  hidup/produk (+44% CTR contoh produk). Wajah sangat dekat +
  tatapan langsung terasa mengancam (N=3.982) — hanya
  horor/thriller. Faceless: pilih segmen footage/POV tangan.
  Ditegakkan mesin v0.34.23. [T]
- **Dua kompleksitas berlawanan (1 Jan 2027 07:56):** kompleksitas
  tekstur + suara positif, kompleksitas objek negatif (880 iklan
  TikTok); wajah +0,121 likes tapi −0,360 perhatian produk.
  Satu objek pahlawan frame-0, latar boleh kaya tekstur, elemen
  grafis jangan jadi objek kedua; campaign produk kecilkan wajah
  saat bukti produk. Ditegakkan mesin v0.34.23. [T]

- **Orang berbuat mengalahkan bicara (1 Jan 2027 13:56):** orang
  sibuk berbuat 1,80×, bicara ke kamera 0,75×, layar tanpa orang
  0,95× (38.872 TikTok Virlo [T korelasi]); faceless 114 rb vs satu
  orang kamera 67 rb (Revid). Slideshow statis konfigurasi terlemah.
  Arah zoom mengikuti isi: zoom-in aksi/bukti, zoom-out tempat/
  suasana (5 studi Tourism Management 2026, konteks pariwisata).
  Ditegakkan mesin v0.34.24. [T]

- **Kemajuan terlihat + tengah anak tangga (1 Jan 2027 19:56):**
  goal-gradient jarak pembelian memendek ±20% (Kivetz 2006);
  endowed progress 34% vs 19% selesai (Nunes & Drèze 2006) — mulai
  dari keadaan sudah bergerak (skor 2–1, percobaan ketiga), bukan
  0–0. Motivasi terendah di tengah: ranking/countdown memecahnya
  anak tangga nomor/skor. Penghitung persisten kecil di zona aman,
  bukan objek kedua frame-0. Mesin v0.34.25: perubahan berdetik,
  klip >15 dtk satu anak tangga sepertiga tengah/alasan. [T]

## 5. Jalur gabungan audio+visual

- **Janji teks = yang terlihat = yang terdengar dalam 1,5 dtk pertama,
  payoff dibayar sebelum akhir, reaksi orang lain ditahan** — itu yang
  di-share, bukan CTA. Hook dua mekanisme (curiosity gap + visual
  disruptif) retensi +47% dari satu mekanisme [T vendor n=847].
- **Benda/janji ditunjukkan awal, dieksekusi belakangan** (24 klip:
  adonan 0,5→lempar 5 dtk; satpam 0→nari 25 dtk; reveal gadget
  24/35 dtk). Penonton tahu menunggu apa dan harus menunggu —
  kebalikan janji tak pernah dibuka (Sad Baby) dan daftar fitur.
- **Reaksi orang kedua adalah struktur, bukan sisipan — 24/24** punya
  wajah penanggap; sering dibuka di frame-0, reaksi penutup/punchline
  disimpan akhir.
- Komentar dari yang bisa diperdebatkan (pertanyaan moral 12.000 komen
  FB terbanyak), likes dari momen emosi; VO rasa-ingin-tahu dan produk
  brand ditonton tapi jarang di-like (0,59–2,5%).
- Durasi panjang jalan bila janji belum terjawab (59–118 dtk jutaan
  views); klip pendek 10–15 dtk satu aksi tunggal. Target umum
  clipping 18–30 dtk; Facebook boleh versi lebih panjang terpisah
  (engagement FB naik sampai 120–180 dtk). Brief tetap mengikat durasi.
- Sinyal platform: Instagram skip rate > share > like > save > comment;
  share DM untuk non-follower. Ukur sesudah posting viewed%/retensi
  3 dtk/share per 1.000, bukan likes.
- **Loop-ending +35%** views lazim akun (4.218 video, menang 6/6
  niche), tapi loop rate runtuh seiring durasi (15 dtk 28% → 60 dtk 6%
  [T model]) — varian loop hanya klip aksi tunggal **≤15 dtk**, jangan
  paksa ke klip cerita 20–45 dtk; akhir tuntas tetap benar untuk cerita.
- **Re-hook tengah (30 Des 2026 01:56):** klip >25 dtk wajib satu
  re-hook di detik ±12–20 (pertanyaan baru/payoff terlihat/perubahan
  shot/taruhan naik); klip >30 dtk re-hook tiap 15–25 dtk. Loop
  terbuka pembuka tanpa penutup tengah = 1,29×, di bawah lazim
  (n=2.233). [T]
- **Momen jenuh (30 Des 2026 01:56) [praktik, belum ada dataset
  publik]:** momen paling jelas ditemukan semua klipper di jam yang
  sama; klip identik membagi audiens sama. Sebelum produksi search
  hashtag campaign/judul sumber di platform tujuan, catat jumlah klip
  momen+hook sama; **≥3 → ganti momen atau sudut janji berarti**,
  bukan ganti caption/border (duplikat kosmetik). Penjelasan keempat
  views rendah kita sesudah hook, originalitas, geo.
- **Umur tren/perhatian (30 Des 2026 01:56):** hampir separuh tren
  TikTok hilang dalam 5 hari, hanya 27% lewat 2 minggu (Publicis,
  7 pasar termasuk Indonesia). Tren suara jendela posting hari 2–5;
  event film/musik puncak 1–2 minggu sekitar rilis. Hunter mencatat
  hari sejak rilis/event + arah kurva sound/hashtag; CPM campaign
  yang perhatiannya sudah lewat didiskon, tidak dibandingkan mentah. [T]
- **Part 2 hanya untuk pemenang (30 Des 2026 07:56):** 3.505 pasangan
  Part 1–2 — Part 1 ≥5× median akun → Part 2 median 3,57× median,
  menang 74% lawan video baru, tapi hanya 21% views Part 1; Part 1
  <0,5× → Part 2 **0,36×**. Ambang praktis ±2× median: di bawah itu
  jangan buat lanjutan. Seri format lemah reach (1,28× vs 2,26×)
  tapi membeli follow (contoh tak terkontrol 1,7 vs 0,03 follower/
  1.000 views); catat **follower baru per 1.000 views** terpisah dari
  views — relevan gerbang campaign 1K+ followers. Klip lepas mengejar
  reach, seri mengejar follow; jangan nilai seri dari views saja. [T]
- **Jangan pancing komentar (30 Des 2026 07:56):** "comment/tag a
  friend" −8% views (4,47 jt post), video umpan debat 1,86× di bawah
  lazim. Pertanyaan caption membeli komentar (+26,19%), bukan views
  (+2%). [T]
- **Lantai cold-start yang benar (30 Des 2026 13:56):** akun <1.000
  follower median **327 views**, 61,0% video di bawah 500 (4.430
  video, Creafico 24.373 TikTok/2.769 akun). Median kita 107 plays
  (sampel 12, 30 Des pagi) ≈3× di bawah lantai normal akun kecil —
  jarak itu yang dikejar, bukan jutaan klip viral. **Share tidak
  dinilai di bawah ±700 views:** median 0,00 share/1.000 di bracket
  <700 itu normal (700–4.999 naik 1,34/1.000); komentar/1.000 justru
  tertinggi di bracket kecil. **Flop bukan vonis akun:** 9,77% semua
  video <25% median kreatornya, video berikutnya median **3,53×**
  flop-nya — satu klip rendah bukan bukti shadowban tanpa cek status
  akun (gerbang-0). Durasi bertabrakan antar dataset: 60–119 dtk
  5,4× bracket <15 dtk antar-akun (Creafico) tapi tidak terbukti
  dalam-akun (Postdom; >90 dtk hanya save/share per view naik) —
  **jangan panjangkan klip demi views** dari korelasi antar-akun;
  zona 20–45 dtk tidak terbukti salah. Breakout bentuk normal hasil:
  video terbaik akun tipikal 42× mediannya, 84% akun punya ≥1 video
  ≥10× — menilai format dari 4–12 klip pertama belum bisa; yang
  dinilai dini lantai (median) + gerbang, bukan ada-tidaknya breakout.
  Jarak posting <1 jam tidak dihukum distribusi di dataset ini —
  fakta distribusi saja, aturan maks 5/hari + jeda 30 menit kita
  aturan anti-burst pemilik, tidak dilonggarkan temuan ini. [T]
- **Tiga gerbang berurutan (31 Des 2026 01:56):** tahap 0
  originalitas, tahap 0b kesesuaian konten (kata kasar
  kuat/grafis/sugestif/teregulasi → tidak direkomendasikan atau
  18+), tahap 1 hook. Gejalanya sama (views berhenti ratusan,
  posting tetap hidup), tidak bisa dibedakan dari views saja —
  hanya status akun/video: TikTok "unavailable to some
  audiences", IG Account Status rekomendasi, YouTube Studio
  filter Age-Restriction. Age-restricted YouTube memotong <18 +
  signed-out + embed sekaligus dan bisa dipicu
  thumbnail/judul/deskripsi saja. Median kita 107 jauh di bawah
  plafon ini: kata kasar/kekerasan **bukan** penjelasan klip
  rendah hari ini, penjelasan utama tetap tahap 0/1 + audiens
  uji. Tapi EV campaign ditopang breakout (video terbaik akun
  tipikal 42× median), jadi momen paling grafis/eksplisit
  memangkas ekor yang membayar tanpa menaikkan median. Seleksi
  momen menilai hook+payoff+emosi **dan** plafon kesesuaiannya,
  terutama campaign horor/thriller dan musik eksplisit. [T]
- **Gesekan teknis terukur (31 Des 2026 07:56):** tiga pajak yang
  lolos QC menonton sekilas di editor karena editor tidak
  menampilkan UI platform, tidak menandai beat, tidak menghitung
  distribusi shot — (1) teks tertutup UI/kontras/dwell (cek
  koordinat+piksel, §2), (2) potongan melawan beat (cek peta beat
  vs daftar potongan, §3), (3) bentuk panjang shot (cek daftar
  shot deteksi scene, §4). Urutan perbaikan: **zona aman dulu**
  (pajak 100% klip, nol risiko brief), lalu beat campaign musik
  (selisih terukur terbesar 6,35× vs 0,93×, korelasi vendor, hanya
  beat jelas), lalu bentuk U produk/aplikasi (deskriptif sampel
  kecil). Median kita 107 tidak dijelaskan satu pun sendirian —
  lantai tetap distribusi tahap 0/1; yang dijanjikan pajaknya
  terhapus, bukan views naik sebesar angka vendor. Klip terlihat
  "sudah benar" di file tapi kehilangan isi di layar membuat kita
  salah menyimpulkan hook-nya yang salah. [T]
- **Anggaran kompleksitas + jendela 0,66 detik (31 Des 2026
  13:56):** kompleksitas visual menurunkan sinkroni atensi
  antar-penonton **26,4% per satuan baku** (Wals dkk. 2026,
  eye-tracking 2.520 pengalaman); **shot medium berlatar ramai
  paling sensitif**, close-up wajah/produk tahan kompleksitas.
  Dalam satu momen **satu saluran membawa informasi baru** (teks
  janji **atau** dialog **atau** bukti produk), saluran lain
  diam/mendukung — banner + karaoke + reaksi + latar ramai + lirik
  + VO ditumpuk bukan "kaya", itu memecah sinkroni; di segmen
  medium ramai kurangi teks atau ganti close-up reaksi. Atensi
  memuncak **0,66 detik sesudah potongan adegan**, bukan di frame
  potongannya: informasi kunci (nama produk, angka hasil, kata
  payoff) ditaruh **±0,5–0,7 detik sesudah cut**, shot ditahan —
  bukan menempel di frame pertama segmen. Ini juga menjelaskan
  shot pembuka/penutup panjang menang (bentuk U §4): sinkroni
  terbentuk sebelum informasi kunci lewat. Pajak-pajak ronde ini
  kecil dan tetap — bukan penjelasan median kita 107 plays, tapi
  semuanya bisa dihapus tanpa melanggar brief. [T]
- **Review akun sendiri 31 Des 2026 19:43 WIB (data kita, n kecil):**
  YouTube 1 subscriber, 8 Shorts, total ±3.441 views (angka tampilan
  dibulatkan); dua teratas (dokumenter bahaya/penasaran 1,3K +
  musik live 1,1K) menyumbang ±70% total, empat terbaru total hanya
  15 views saat dicek beberapa jam sesudah posting — **jangan vonis
  klip <24 jam** dari angka awal, distribusi Shorts belum selesai.
  TikTok 2 followers, 95 likes, 32 video (±3 likes/video); views per
  video tidak tampil publik, wajib cek Studio/Analytics sebelum
  membandingkan platform — 0 likes bukan 0 views. Pola pemenang
  sementara: bahaya/penasaran + pertanyaan taruhan (759–1,3K)
  mengalahkan musik live/card rip (2–6 views awal) di YouTube, dan
  di TikTok klip bahaya dapat likes saat musik terbaru 0 — arah
  saja, n=8 YouTube, bukan hukum niche. **Views ≠ engagement:**
  1,3K views hanya 1 like 0 komentar, subscriber tetap 1; hook
  pertanyaan membeli berhenti-scroll, bukan aksi — akhiran wajib
  satu CTA eksplisit yang nyambung janji (follow untuk part 2 /
  kirim ke orangnya), bukan CTA generik, dan retensi dicek sebelum
  menyimpulkan penonton selesai menonton. **Niche campur +
  pengulangan topik/lagu yang sama mengencerkan identitas akun**
  (musik/film/dokumenter/produk/kartu/robot bergantian): fokus 1–2
  pilar terbukti per akun, format kontinuitas persis (§5 ronde
  30 Des), topik berulang hanya sudut/momen baru. [T data kita]
- **Keakraban dulu, kebaruan kemudian (31 Des 2026 19:56):**
  86.244 video TikTok tren — versi paling menyimpang 112,4
  likes/1.000 views vs salinan paling persis 91,5 (+23%); twist
  dipilih 34% vs 18% hanya bila penonton mengenal trennya, tanpa
  paparan seri ±17%; twist bekerja di paruh akhir, bukan detik
  pertama. Resep: minimal satu jangkar akrab di 1 detik pertama
  (nama/wajah IP/bunyi tanda tangan/format akrab), lalu satu
  penyimpangan terbaca di paruh akhir. Salinan persis momen jenuh
  dan kebaruan di pembuka dua-duanya kategori kalah terukur.
  Campaign tanpa IP meminjam keakraban dari format dan mengulang
  format pemenang akun. Ditegakkan mesin v0.34.21 (jangkar + twist).
  [T]
- Seleksi momen mengalahkan edit: 1 jam podcast hanya 3–6 momen
  berdiri sendiri; skor virality otomatis anti-prediktif (terbaik 64,
  terburuk 87) — skor hanya antrean review, bukan penentu posting.
- Gerbang praktik aplikasi/UGC: hook rate 3 dtk <30% = hook gagal,
  format bagus 70–80% melewati detik 3; hook yang menjawab
  pertanyaannya ≤5 dtk kehilangan 40% penonton sesudah jawaban [T vendor].

- **Dikenali sebagai orang, bukan iklan (1 Jan 2027 01:56):**
  klasifikasi sumber mendahului isi — creator-led TikTok +70% CTR/
  +159% engagement vs non-creator CPM sama [T klaim platform,
  sampel tidak dibuka], hook rate median UGC 21,5% vs studio
  15,0%; polesan menang brand recall 62% vs 44%, bukan metrik
  campaign. Klip kita berisiko tiga penanda iklan (tanpa tatapan,
  TTS/template, banner seragam): minimal dua penanda orang
  dipinjam (kata ganti, POV tangan, reaksi asli, konteks nyata),
  kemasan dibedakan per akun/niche. Arousal membeli share
  (kemarahan +34%, awe +30%, kecemasan +21%, kesedihan −16%,
  Berger & Milkman ±6.956 artikel; replikasi arah sama tidak
  semua efek) dan hook arousal wajib dibayar atau ditagih
  kepuasan/"not interested". Ditegakkan mesin v0.34.23. [T]
- **File yang sampai penonton + audiens dingin (1 Jan 2027
  07:56):** median sajian TikTok 1,1 Mbit/s, Reels 2,1, Shorts 5,7
  (135 video); re-encode 5 generasi PSNR 41,57→37,50 dB. Ekspor
  satu generasi ±8–12 Mbps dari master, cek versi sajian sesudah
  posting. Engagement orang asing ±1/3 follower (like/view 1,4%
  vs 4,1% Trial Reels — kalibrasi saja, Meta tetap skip), lantai
  121–176 views normal dekat median TikTok kita ±107–117;
  breakout dipisahkan skip rate ≤±36%, bukan engagement %.
  Ditegakkan mesin v0.34.23 (ekspor). [T]

- **Puncak+akhir (1 Jan 2027 13:56):** ingatan penonton mengikuti
  momen terkuat + akhir, bukan rata-rata (peak-end Fredrickson &
  Kahneman 1993 — hukum ingatan, bukan watch-time; hook tetap
  menentukan sampai ke puncak). Satu puncak kontras dari baseline,
  akhir mendarat di puncak/reaksi, bukan ekor penjelasan/logo.
  Posisi 70–80% belum terbukti, tidak digerbang. Mesin v0.34.24. [T]

- **Taruhan bergerak + prediksi dibayar (1 Jan 2027 19:56):**
  leaderboard RCT ±10.000 siswa +45% selesai saat kontes, +76%
  12 minggu sesudah insentif dicabut (aplikasi belajar, pinjaman
  mekanisme). Tebak satu angka/pilihan lalu reveal di klip sama
  belum ada angka retensi klip pendek [T]. Belum ditemukan uji
  langsung timer/progress-bar terhadap retensi klip pendek —
  pola seleksi + deklarasi mesin, bukan hukum. Caption tebakan
  diikat taruhan klip, bukan minta skor komentar (comment bait).
  Nilai hasil per platform, definisi view beda. Mesin v0.34.25. [T]

## 6. Checklist acuan sebelum posting (di luar checklist brief)

Brief lengkap + checklist brief + QC per butir tetap wajib lebih dulu
(playbook §2 langkah 0). Sesudah itu, periksa acuan ini:

1. Frame-0 mid-konflik/aksi, subjek utuh, janji terbaca tanpa suara?
2. Bunyi detik 0, tanpa musik stok generik, napas sambungan utuh?
3. Janji hook spesifik ≤1,5 dtk dan **dibayar** di klip yang sama?
4. Benda/janji terlihat awal, dieksekusi belakangan; reaksi orang
   kedua ada dan reaksi penutup ditahan?
5. Banner persisten/subtitle frame-0 sesuai izin brief; overlay tidak
   mengulang subtitle?
6. Tidak ada segmen kosong ≥0,5 dtk; 0–1 cut di 3 dtk pertama kecuali
   konflik menuntut lain?
7. Kata/menit jam-dinding ±148+ (bila berucapan); jeda bocor dibuang,
   suara tidak dipercepat?
8. Caption menyerap acuan + membantu algoritma: baris 1 frasa kata
   kunci search polos (entitas+topik+format, sumber Creator Search
   Insights/autocomplete), konteks momen spesifik, satu pertanyaan
   spesifik/prompt kirim, total 4–5 hashtag spesifik (wajib brief
   termasuk, urutan wajib brief dihormati), tanpa tag generik,
   tidak minta like, frasa sama di caption+teks layar+subtitle
   bila brief mengizinkan? Brief diam = tetap wajib; hanya
   larangan eksplisit brief yang mengalahkan, dicatat "brief
   menang" (penyerapan caption + caption-algoritma, 28 Des 2026).
9. Durasi mengikuti kelengkapan janji; varian loop hanya ≤15 dtk?
10. Sebelum produksi: cek kejenuhan momen (search hashtag/judul,
    ≥3 klip momen+hook sama = ganti momen/sudut) + umur perhatian
    sumber (hari sejak rilis; tren suara hari 2–5, event 1–2 minggu)?
11. Klip >25 dtk punya re-hook tengah detik ±12–20; loop terbuka
    ditutup/dipertajam; variasi tipe shot sesudah frame-0; potongan
    musik jatuh di beat selain batas frasa lirik?
12. Teks polos default (karaoke hanya brief/uji varian menang),
    persen frame tertutup teks + blok bebas atas 14%/bawah 35%/
    sisi 6% tercatat; ekspresi frame-0 terbaca di ±168 px, arah
    tatapan sesuai tugas, brightness tidak gelap?
13. VO AI: satu suara TTS tetap per akun, hanya aplikasi/edukasi/
    fakta, bukan cerita personal/film? Part 2 hanya bila Part 1
    ≥2× median akun?
14. Sesudah posting dicatat: viewed%, retensi 3 dtk, share/1.000,
    engagement, %geo, follower baru/1.000 views — dibandingkan ke
    acuan ronde berikutnya.

15. Kontinuitas format akun sama persis (posisi banner, gaya
    subtitle polos, suara TTS, struktur janji) — tidak ganti gaya
    per klip? Frame-0 produk/aplikasi dalam konteks tempat nyata,
    bukan close-up objek latar kosong?
16. Naskah aplikasi/edukasi berbentuk daftar/demo untuk save (bukan
    narasi orang-pertama), akhiran rekap nilai bukan "let me know
    below", teks hook ukuran sedang bukan kartu judul raksasa?
17. Segmen lagu dicek nada×tempo + kadens vokal 2,5–3,5 suku
    kata/detik (hindari minor ≥140 BPM ber-lirik rapat bila ada
    segmen lain)?
18. Penilaian hasil memakai lantai akun kecil (median 327), share
    tidak dinilai <700 views, satu flop tidak didiagnosis shadowban,
    durasi tidak dipanjangkan demi angka antar-akun?

19. QC kesesuaian konten tiga cek tertulis: (a) kata kasar kuat
    di hook 3 detik pertama, overlay/banner, judul, atau
    caption? (b) darah/kekerasan grafis/perilaku seksual
    sugestif/produk teregulasi terlihat di frame mana pun?
    (c) disclosure #ad sesuai brief tanpa menumpuk bentuk yang
    tidak diwajibkan? Satu "ya" di (a)/(b) bukan otomatis TAHAN
    — catatan plafon: median tidak turun, peluang breakout
    turun ±separuh; keputusan lanjut/ganti segmen dicatat sadar.
    Brief melarang edit (bleep/asterisk tidak sah) = ganti
    segmen, bukan langgar brief.
20. Segmen film/musik dipilih ketegangan sebelum + reaksi
    sesudah momen dampak, bukan tusukan/darah/sugestifnya; kata
    kasar kuat tidak di detik pertama dan tidak pernah tertulis
    di overlay/judul/caption; aturan lama kata kasar 7 detik
    pertama YouTube tidak dipakai (dicabut Jul 2025).
21. Diagnosis klip rendah: cek status kesesuaian (TikTok
    unavailable-to-some-audiences, IG Account Status, YouTube
    Age-Restriction) sebelum menyimpulkan hook salah; urutan
    gerbang 0 originalitas → 0b kesesuaian → 1 hook.

22. Zona aman UI dicek koordinat, bukan dikira: banner/subtitle/
    CTA di dalam kotak aman universal 1080×1920 (≥260 px atas,
    ≥450 px bawah, ≥165 px kanan, ≥65 px kiri; subtitle baseline
    y 1220–1440, baris maks ±820 px), kontras lokal terburuk
    ≥4,5:1, dwell ≥1,2 dtk atau 0,35 dtk/kata per baris? Satu
    master dirancang terhadap irisan UI platform, bukan kanvas
    editor.
23. Campaign musik: peta beat official sound dibuat sebelum
    memilih segmen; offset mulai + titik potong membuat payoff
    jatuh di drop dan potongan mendarat di beat, tidak off-beat
    (apalagi off-beat + stok 0,61×)? Beat lemah tidak dipaksa
    grid; film dialog pakai hening alami sebelum payoff.
24. Panjang shot berbentuk U per jenis: pembuka + penutup
    terpanjang (produk ±2,2/3,3 dtk), tengah lebih cepat;
    talking ±2,8 dtk/shot, montase/produk ±1–1,8 dtk; tidak
    seragam <1 dtk dan tidak satu-shot panjang untuk
    produk/aplikasi (film konflik penahan payoff pengecualian
    sadar)?

25. Cover/thumbnail WAJIB dipilih per platform sebelum posting dan
    terbukti di gerbang (`cover_thumbnail` + checklist kategori
    cover_thumbnail lolos): empat pemicu kontras ≥4,5:1, wajah/
    subjek fokus, curiosity gap pertanyaan terbuka, teks 2–4 kata;
    frame sesaat sebelum momen besar (detik_frame < detik_payoff),
    bukan payoff; band tengah 3:4 di luar zona UI; janji cover sama
    dengan isi klip, tanpa kata kasar kuat/grafis; frame-0 tetap
    hook feed, cover untuk grid/search/channel? Tanpa cover sah =
    TAHAN mesin.

26. Offset subtitle terukur: selisih onset suara pertama vs kartu
    pertama dicatat, di bawah ±150 ms; teks tidak muncul sebelum
    ucapan (membocorkan punchline), tidak terlambat mendekati
    +400 ms? Geser global bila semua kartu bergeser seragam.
27. Satu saluran bahasa per momen: musik latar di bawah VO/dialog
    instrumental, VO tidak di atas lirik official sound, segmen
    dialog berlatar lirik dinilai lebih berat dari dialog bersih
    setara?
28. Footage tidak di-regrade saturasi/kontras demi feed; cover
    berdetail sedang (subjek + satu konteks), warna serasi penuh/
    kontras tegas; kontras teks ≥4,5:1 tetap?
29. Hashtag dinilai satuan persen (1,03–1,04×, nol untuk breakout),
    maks 5 di IG, tanpa #fyp; waktu caption ke frasa topik +
    pertanyaan, bukan daftar tag?
30. Anggaran kompleksitas: satu saluran informasi baru per momen,
    shot medium berlatar ramai dikurangi teks/diganti close-up;
    informasi kunci ±0,66 detik sesudah cut, bukan di frame cut?

31. Review hasil tidak memvonis klip <24 jam; views TikTok dicek di
    Studio/Analytics (publik tidak menampilkan views), bukan
    disimpulkan dari likes?
32. Akhiran punya satu CTA eksplisit nyambung janji (follow part 2 /
    kirim ke orangnya) karena views terbukti tidak otomatis jadi
    like/komentar/subscriber (1,3K views = 1 like data kita)?
33. Akun fokus 1–2 pilar terbukti (bahaya/penasaran + momen live
    pilihan), bukan niche campur bergantian; topik/lagu berulang
    hanya momen/sudut baru, format kontinuitas persis?

34. Jangkar keakraban ada di ≤1 detik pertama (nama/wajah IP/bunyi
    tanda tangan/format akrab) dan nama dikenal tidak disembunyikan
    demi curiosity gap? Satu twist terbaca di paruh akhir, bukan
    kebaruan di pembuka dan bukan salinan persis momen jenuh?
35. Field `knowledge_terpilih` formulir gerbang lengkap dan lolos
    mesin (jangkar/twist/CTA/re-hook/loop/kejenuhan/Part 2/teks
    layar/audio bahasa/submit/kesesuaian)? Tanpa itu TAHAN —
    knowledge kelas A tidak bergantung ingatan agent.
36. Submit direncanakan dan dikerjakan di dalam jendela papan
    (Content Rewards 30 menit sesudah posting) dan delegasi
    memuatnya? Posting berhasil tanpa submit dalam jendela =
    views tidak terhitung.
37. Minimal dua penanda orang ber-bukti, kata ganti sesuai tujuan
    (you keterlibatan / I share), tatapan sesuai jenis campaign,
    reaksi terdengar asli tanpa laugh track stok, arousal
    dibayar / sedih dinilai likes-save?
38. Frame-0 satu objek pahlawan (grafis bukan objek kedua, latar
    tekstur boleh kaya); produk: wajah kecil saat bukti produk?
39. Transkrip segmen dibaca utuh buta, entitas spesifik di
    overlay/judul, frasa kasual template terhitung dan dikurangi?
40. Register suara ujung U + tanpa lapisan kasar konstan; ekspor
    satu generasi, dan sesudah posting versi sajian platform
    dicek; penilaian memakai kalibrasi audiens dingin + skip
    rate, bukan engagement % saja?

41. Karakter ucapan terhitung; format peristiwa satu baris janji
    lalu bukti visual (<40 karakter), VO penuh hanya tuntutan
    brief/dialog beralasan? Subjek frame-0 perbuatan terlihat,
    bukan bicara kamera/layar diam tanpa tuntutan brief?
42. Satu jeda terencana 0,5–1 dtk room tone sebelum payoff
    (target terbaca), atau official sound masuk di build?
    Arah zoom mengikuti isi, zoom asal bergerak dihapus?
43. Satu momen puncak terkuat disebut berdetik dan akhir klip
    mendarat di puncak/reaksinya (CTA menempel reaksi), bukan
    ekor penjelasan/logo? Posisi puncak tidak dipaksa 70–80%.

44. Ada taruhan terukur bergerak asli (skor/timer nyata/
    peringkat/harga/sisa percobaan/jarak target) tampil ≤3 dtk,
    berubah berdetik, reveal di klip sama? Tanpa angka asli
    dicatat tanpa taruhan, bukan dikarang; timer hanya deadline
    nyata?
45. Tengah klip dipecah anak tangga terukur dan perubahan
    keadaan terdengar (penanda sama/bunyi sumber), penghitung
    tidak jadi objek kedua/zona UI, caption tebakan tidak minta
    skor komentar? Mulai sudah bergerak bila footage bisa?

46. Ada satu bunyi khas dinamai (klik/potong/tuang/pecah/
    dengung) ≤1 dtk menempel proses yang berubah sampai
    selesai terlihat? Tanpa itu dicatat tanpa sensorik, bukan
    dipaksa; pegang-putar/tapping tanpa tujuan turun prioritas?
47. Frame-0 tekstur close-up/tangan bergerak, hook janji
    proses/nama tekstur konkret tanpa klaim besar, bunyi mulut
    bukan hook umum, musik latar tidak menimpa bunyi khas?
    Dinilai dari penyelesaian + save, bukan komentar?

48. Momen humor lulus uji benign violation: norma yang
    dilanggar disebut dan alasan penonton aman menertawakan
    jelas? Tawa asli sesudah punchline dipertahankan utuh,
    tanpa laugh track buatan, timing rangkaian tidak
    diutak-atik, banner menyebut situasi bukan punchline?
49. Jenis humor sesuai bahasa akun (fisik/status reversal
    lintas bahasa dengan catatan geo; kata/deadpan/dialog
    cepat bahasa sumber saja)? Campaign produk leluconnya
    masalah/hasil produk, dinilai share/1.000 + likes bukan
    komentar/save?

50. Segmen ketegangan lolos uji masa-menunggu (ancaman
    terasa belum terlihat, wajah takut menatap keluar frame /
    ruang gelap, payoff belakangan)? Teks dilema personal
    atau tanpa penjelasan, bukan banner penjelas?
51. Audio lingkungan asli dipindai lalu menipis ke
    nyaris-hening, stinger asli footage, tanpa infrasound
    buatan? Dinilai save+share/1.000 dan ekor ≥3,4× lazim
    akun, bukan komentar/median? Ketegangan ringan aman
    untuk feed yang tidak memilih takut?

Butir yang gagal karena brief = catat "brief menang". Butir yang gagal
tanpa alasan brief = perbaiki atau catat penyimpangan sadar di
production-log; jangan diam-diam lewat.

## 7. Riwayat stack

- **2 Jan 2027 ronde 13:56 seleksi gerbang (v0.34.28):** atas
  perintah pemilik "Stack" ronde ketegangan/horor di-stack per
  jalur + checklist butir 50–51, diseleksi §0b: kelas A
  gerbang mesin deklarasi ketegangan ada/tanpa, infrasound
  buatan + banner penjelas + dampak grafis jualan ditolak,
  masa menunggu ≥2 dtk sebelum payoff berdetik, frame-0 wajah
  takut/ruang gelap, teks dilema/tanpa teks, audio lingkungan
  ke hening; kelas B uji masa-menunggu selera, titik takut
  feed, metrik save+share/ekor; kelas C infrasound lore,
  jumpscare sebagai mesin, label found-footage, durasi/median
  vendor sebagai hukum, titik rumah hantu dipindah mentah.
  Kontradiksi 29–32. [T]

- **2 Jan 2027 ronde 07:56 seleksi gerbang (v0.34.27):** atas
  perintah pemilik "Stack" ronde humor dan tawa di-stack per
  jalur + checklist butir 48–49, diseleksi §0b: kelas A
  gerbang mesin deklarasi humor ada/tanpa, laugh track buatan
  dan banner bocor punchline ditolak, jenis humor + bahasa
  akun, norma dilanggar + alasan aman ber-bukti, tawa asli
  dipertahankan berdetik, timing tidak diutak-atik, mode
  produk; kelas B uji benign violation selera, pilihan momen,
  metrik share; kelas C humor viral 3,5× korelasi penyintas
  sebagai hukum, happiness umum sebagai tuas share, laugh
  track tambalan, jeda buatan sebelum punchline, humor
  tempelan produk. Kontradiksi 25–28. [T]

- **2 Jan 2027 ronde 01:56 seleksi gerbang (v0.34.26):** atas
  perintah pemilik "Stack" ronde klip sensorik ASMR di-stack
  per jalur + checklist butir 46–47, diseleksi §0b: kelas A
  gerbang mesin deklarasi sensorik ada/tanpa, bunyi khas ≤1
  dtk, frame-0 tekstur/tangan, hook janji proses/nama tekstur,
  klaim besar ditolak, proses selesai terlihat, bunyi mulut
  hook dibatasi, musik latar mode tercatat; kelas B pilihan
  bunyi/tekstur, tugas nyata before-after, metrik save; kelas
  C ASMR jalan pintas akun kecil, klaim besar, bunyi mulut
  hook umum, demo pegang-putar, paksa sensorik ke layar.
  Kontradiksi 21–24. [T]

- **1 Jan 2027 ronde 19:56 seleksi gerbang (v0.34.25):** atas
  perintah pemilik "Stack" ronde taruhan terukur bergerak
  di-stack per jalur + checklist butir 44–45, diseleksi §0b:
  kelas A gerbang mesin deklarasi taruhan ada/tanpa, angka asli
  bersumber, tampil ≤3 dtk, perubahan berdetik + anak tangga
  tengah, reveal klip sama, angka karangan/timer palsu ditolak,
  penanda bunyi; kelas B pilihan taruhan/mulai bergerak/urutan
  ranking/kerapatan bunyi; kelas C timer/progress-bar hukum
  retensi, presisi karangan, timer reset, angka donasi/harga
  sebagai views, minta skor komentar. Kontradiksi 17–20. [T]

- **1 Jan 2027 ronde 13:56 seleksi gerbang (v0.34.24):** atas
  perintah pemilik "Stack" ronde peristiwa mengalahkan pembicara
  di-stack per jalur + checklist butir 41–43, diseleksi §0b:
  kelas A gerbang mesin beban ucapan terhitung, subjek perbuatan,
  jeda terencana/build, zoom per isi, puncak+akhir; kelas B format
  peristiwa, loyalitas vs jangkauan, target jeda, kontras puncak;
  kelas C posisi puncak 70–80%, jeda ideal sebagai hukum,
  senyap+teks n=741, hewan universal, kuota format, dopamin
  sebagai bukti sebab. Kontradiksi 13–16 diputus. [T]

- **1 Jan 2027 ronde 01:56 + 07:56 seleksi gerbang (v0.34.23):**
  atas perintah pemilik "Stack" dua ronde di-stack per jalur +
  checklist butir 37–40, lalu diseleksi §0b: kelas A gerbang
  mesin penanda orang ≥2, kata ganti you/I, tatapan per jenis,
  reaksi terdengar tanpa laugh track, arousal dibayar, satu
  objek frame-0, transkrip buta + entitas spesifik, register
  prosodi U, ekspor satu generasi + cek versi sajian; kelas B
  kemasan khas akun, skor transkrip selera, kalibrasi audiens
  dingin/skip rate; kelas C you judul generik, suara lebih
  berenergi lurus, bitrate raksasa, laugh track, polesan hook
  dingin. Kontradiksi 9–12 diputus. [T]

- **31 Des 2026 seleksi knowledge + ronde 19:56 (v0.34.21):** atas
  perintah pemilik knowledge diseleksi tiga kelas (§0b): kelas A
  terukur jadi gerbang mesin `knowledge_terpilih` fail-closed,
  kelas B selera/konteks tetap checklist manusia, kelas C
  dibuang/dikoreksi (hashtag Buffer, curiosity 60×, karaoke norma,
  wajah tuas, saturasi vendor, aturan 7 detik). Delapan kontradiksi
  diputus tertulis. Ronde 19:56 keakraban dulu kebaruan kemudian
  di-stack per jalur + checklist butir 34–36. [T]

- **31 Des 2026 review akun TikTok+YouTube 19:43 (v0.34.20):**
  stack atas perintah pemilik. YouTube 1 subscriber/8 Shorts/
  ±3.441 views, dua teratas ±70% total, empat terbaru 15 views
  beberapa jam sesudah posting (jangan vonis <24 jam); TikTok
  2 followers/95 likes/32 video, views publik tidak tampil wajib
  Studio. Bahaya/penasaran 759–1,3K mengalahkan musik live/card
  rip 2–6 awal (n=8, arah saja); views ≠ engagement (1,3K = 1 like
  0 komentar) → CTA eksplisit nyambung janji; niche campur +
  pengulangan mengencerkan identitas → fokus 1–2 pilar terbukti.
  Checklist §6 butir 31–33. [T data kita n kecil]

- **31 Des 2026 ronde 13:56 (v0.34.19):** stack beban bahasa ganda,
  warna bukan tuas, hashtag menyusut atas perintah pemilik
  ("Stack"). Satu saluran bahasa per momen: lirik di bawah
  VO/dialog mengganggu ~sepertiga simpangan baku (meta-analisis 65
  studi, setara ucapan pesaing), instrumental mendekati nol —
  musik latar wajib instrumental, VO jangan di atas lirik official
  sound. Saturasi thumbnail +1,2% tidak signifikan / kontras +1,9%
  (1,5 jt video dalam-kanal) membantah klaim vendor antar-kanal;
  jangan regrade footage demi feed, cover detail sedang
  (5,48/7 vs sepi 4,11 ramai 4,49). Hashtag koreksi Buffer:
  dalam-akun 1,04× IG / 1,03× TikTok, nol peluang breakout
  (10,1% tanpa vs 9,1% 3–5 tag), IG maks 5 sejak Des 2025, #fyp
  1,01× dibuang. Offset subtitle disadari +400 ms, target QC
  <±150 ms, teks dini lebih berbahaya (bocorkan punchline).
  Kompleksitas visual −26,4% sinkroni atensi per satuan baku,
  shot medium ramai paling sensitif, atensi puncak 0,66 dtk
  sesudah cut — informasi kunci di titik itu. Checklist §6 butir
  26–30. Semua [T] belum tervalidasi produksi.

- **31 Des 2026 aturan cover/thumbnail WAJIB (v0.34.18):** stack +
  penegakan mesin atas perintah pemilik ("jadikan aturan wajib
  ketika melakukan posting"): `cover_thumbnail` formulir gerbang +
  kategori checklist wajib, empat pemicu kontras/wajah-subjek/
  curiosity gap/teks pendek, delegasi + kelengkapan menolak tanpa
  cover sah. Cover TikTok/Shorts bisa dipilih (frame/upload
  TikTok, frame Shorts; custom Shorts tergantung akun) tapi bukan
  permukaan feed — feed autoplay, cover untuk grid profil/search/
  channel/shelf/link (12–34% views Shorts lewat thumbnail [T
  Metricool]); frame-0 tetap hook utama. Frame dipilih sesaat
  sebelum momen besar, bukan payoff (jangan bocorkan akhir, apalagi
  caption pertanyaan); satu subjek di band tengah 3:4, 2–4 kata
  besar kontras di luar zona UI, satu template per seri; janji
  palsu dilarang, kata kasar kuat/grafis di cover kena plafon
  kesesuaian. Checklist §6 butir 25. [T] belum tervalidasi produksi.

- **31 Des 2026 ronde 07:56 (v0.34.17):** stack gesekan teknis
  terukur atas perintah pemilik. Zona aman UI: UI penonton menimpa
  20–35% frame (IG ±35%, TikTok 20–25%, Shorts 350–484 px bawah);
  kotak aman universal 1080×1920 ≥260 px atas/≥450 bawah/≥165
  kanan/≥65 kiri, subtitle baseline y 1220–1440, baris maks ±820
  px; kontras lokal terburuk ≥4,5:1, dwell ≥1,2 dtk atau 0,35
  dtk/kata; klaim −22%/+22% [T vendor] arah saja. Beat-sync
  diperdalam: on-beat 6,35× (12.993) vs off-beat 0,93× (3.908)
  vs tipikal 2,35× (Blossom), beat+text hook 9,11×, off-beat+stok
  0,61× terburuk; peta beat sebelum pilih segmen, offset ±1 beat
  agar payoff jatuh di drop, beat lemah/dialog tidak dipaksa grid.
  Shot bentuk U: median 1,03 dtk (59 TikTok/1.334 shot), talking
  2,8/produk 1,8/montase 1,1 dtk; seperenam pertama 1,38×, tengah
  0,83–0,91×, terakhir 1,05× (195 short/2.711 shot); produk
  pertama ±2,2/terakhir ±3,3 dtk. Urutan pajak: zona aman → beat
  musik → bentuk U; median kita 107 tidak dijelaskan ketiganya
  sendirian. Checklist §6 butir 22–24. Semua [T] belum tervalidasi
  produksi kita.

- **31 Des 2026 ronde 01:56 (v0.34.13):** stack gerbang
  kesesuaian konten atas perintah pemilik. Kesesuaian = plafon
  bukan lantai: kata kasar median sama (17.386 vs 15.827, 3.765
  transkrip [T vendor]) tapi tembus 1 jt bersih 4,96% vs kasar
  2,20% (2,25×); kata kuat fuck median 12,4 rb (n=235) 4,5× di
  bawah kata ringan hell 56,2 rb; breakout kasar polanya kata di
  tengah bukan hook. YouTube aturan 7 detik pertama dicabut Jul
  2025; yang dihukum kata kasar di judul/thumbnail + kepadatan
  kebanyakan kalimat — jangan tulis kata kuat di
  overlay/banner/judul/caption walau mengutip dialog/lirik.
  #ad akun 1–10 rb follower 0,91× (Virev 20,2 jt post), sampai
  60,1% selisih sifat iklan bukan label (Waltenrath 2024,
  65.354 post); jangan tumpuk label platform+#ad (0,61× vs
  0,73×). IG/TikTok tidak merekomendasikan kekerasan
  grafis/darah/sugestif/produk teregulasi ke non-follower;
  segmen digeser ketegangan sebelum + reaksi sesudah dampak.
  Diagnosis tiga gerbang 0/0b/1 + cek status kesesuaian.
  Checklist §6 butir 19–21. Semua [T] belum tervalidasi produksi
  kita; median kita 107 di bawah plafon, bukan penjelasan klip
  rendah hari ini.

- **28 Des 2026 ronde studi:** urutan scroll→bertahan→aksi; hook
  ≤1,5 dtk/84% teks/tipe hook; subtitle +5–12%; trending 7,99× vs
  stok 0,70×; 60% tanpa potongan 3 dtk; viewed-vs-swiped; sinyal
  IG/FB; durasi. Sumber: VidRocket, Blossom, Meta/Instapage/3Play,
  Metricool/Socialinsider, Mosseri.
- **28 Des 2026 ronde tonton langsung 24 klip** (6 TikTok 3,9–15,9 jt
  views, 6 YouTube 1,6–35,4 jt, 6 IG 220–490 rb likes, 6 FB
  190 rb–1,1 jt likes): frame-0 mid-konflik 22/24, bunyi detik-0
  22/24, banner persisten/subtitle, bukan potongan cepat, janji awal
  dieksekusi belakangan, reaksi orang kedua 24/24, durasi panjang
  bila janji terbuka, komentar vs likes beda mesin. Mengoreksi ronde
  studi: hook bukan sekadar mendarat ≤1,5 dtk tapi sudah jalan di
  frame-0; banner persisten + reaksi orang kedua belum tertangkap studi.
- **28 Des 2026 ronde 19:56** (klip setipe campaign podcast/aplikasi/
  produk): caption hashtag/pertanyaan terukur, tempo vs jeda
  (kpm jam-dinding), produk dulu +17%/logo −14%, audiogram mati,
  loop-ending +35% hanya klip pendek, seleksi momen > edit, skor
  virality anti-prediktif. Sumber: Buffer, Revid, Metricool,
  Vidmob×TikTok, Blossom loop, studi tempo 97 rb video.
- **28 Des 2026 malam:** stack ini ditulis jadi acuan tetap atas
  perintah pemilik (v0.33.6). Belum divalidasi produksi kita [T];
  validasi datang dari angka klip kita sendiri sesudah posting.
- **28 Des 2026 malam, penyerapan caption (v0.33.8):** pemilik
  menangkap caption 10 posting Weeknd/Womack/XG malam itu cuma hashtag
  brief, pertanyaan + 4–5 hashtag acuan belum diterapkan — "catat
  sebagai penyerapan". Caption posting kini wajib menyerap acuan
  (pertanyaan spesifik + 4–5 hashtag) selama brief tidak melarang
  eksplisit; brief diam tidak membatalkan. Ditulis di §2 + checklist
  §6 butir 8 + `templates/posting-checklist.md`.
- **30 Des 2026 ronde 01:56 + 07:56 (v0.34.6):** stack dua ronde
  terbaru atas perintah pemilik. 01:56: momen jenuh [praktik] cek
  ≥3 klip sama sebelum produksi, umur tren Publicis (separuh hilang
  5 hari, 27% lewat 2 minggu; suara hari 2–5, event 1–2 minggu),
  loop terbuka saja 1,29× (n=2.233) + re-hook tengah >25 dtk,
  variasi tipe shot 6,16× vs potongan cepat 3,39× vs satu shot
  2,22×, cut di beat 6,35× (n=12.993), uji 2–3 hook (271× satu
  footage; trial reach 14.800 vs 6.400, likes/view 1,4% vs 4,1%).
  07:56 bias penyintas: teks dekoratif kalah populasi 38.872
  (polos 1,02×, karaoke 0,61×, kata-per-kata 0,48×) mengoreksi norma
  karaoke ronde tonton + blok bebas teks Meta; suara AI 554.252
  video membantu kreator belum mapan, edukasi menang cerita kalah
  42 vs 56 [T vendor], satu TTS tetap per akun; wajah bukan tuas
  1,25 jt video (−6% dalam kanal), ekspresi bahagia/terkejut +
  tatapan + brightness share +18%; Part 2 hanya pemenang 3.505
  pasangan (≥5× → 3,57×/21% Part 1, <0,5× → 0,36×), seri membeli
  follow, catat follower/1.000 views. Semua [T] belum tervalidasi
  produksi kita.
- **30 Des 2026 ronde 13:56 (v0.34.8):** stack atas perintah
  pemilik. Dua dataset dalam-akun baru: Postdom 1.272 video/160 akun
  (pengali membesar karena sampel 3 terbaik+3 terburuk — arah saja)
  dan Creafico 24.373 TikTok/2.769 akun, plus tempo×nada lagu.
  Kontinuitas format persis pengganti penyaji tetap faceless
  (1,40× vs orang berganti 0,69×, hipotesis turunan), frame-0 tempat
  nyata 2,28× vs close-up produk 0,56× mengoreksi konteks produk-dulu
  +17% data iklan, hook peran 3,16× (n=30 arah saja), listicle/demo
  save 1,39×/1,58× vs cerita 0,75×, akhiran rekap 1,52× vs "let me
  know below" 0,61×, tempo×nada ≥140 BPM mayor 9.851 vs minor 2.850
  pemakaian (3,5×), kadens vokal 2,5–3,5 suku kata/detik (≥5 jatuh
  43%), lantai median akun <1k follower 327 views vs median kita 107,
  share median 0,00/1.000 di bawah 700 views itu normal, flop <25%
  median di 9,77% video dan berikutnya median 3,53×, durasi panjang
  tidak terbukti dalam-akun. Checklist §6 butir 15–18. Semua [T]
  belum tervalidasi produksi kita.
- **28 Des 2026 malam, caption-algoritma (v0.33.9):** pemilik
  meminta knowledge bagaimana caption membantu algoritma, diserap
  dan di-push, edit caption terposting bila bisa. Temuan: caption
  bekerja lewat kategorisasi/routing + search (TikTok Creator
  Academy relevansi caption/teks video/hashtag, search menilai
  relevansi di atas views; Instagram Search mencocokkan caption,
  kata kunci di caption bukan komentar, post publik terindeks
  Google) + aksi (pertanyaan +26,19% komentar, prompt kirim ke
  share); hashtag bukan tuas reach IG (Mosseri, maks 5) dan hanya
  satu sinyal di TikTok (Buffer 9,5 jt +11%, 5 tag +18,1%
  observasional). Rumus caption baris-1 frasa search + konteks
  momen + pertanyaan/prompt kirim + 4–5 hashtag spesifik, triple
  placement caption/teks layar/subtitle, frasa dari Creator Search
  Insights/autocomplete, anti keyword stuffing. Edit sesudah
  posting: IG kapan saja tanpa reset, TikTok Edit post dilaporkan
  7 hari 1×/hari.
