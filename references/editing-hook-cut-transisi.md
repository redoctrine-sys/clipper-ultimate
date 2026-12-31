# Editing: hook, cut, transisi, subtitle, bunyi, QC retensi [T] (v0.13.0; §2a rubrik hook tiga kanal v0.15.0; §3c kelengkapan cerita + §3d/§3e katalog teknik opsi setara v0.19.0, diperdalam v0.20.0, J/L-cut diturunkan jadi opsi setara v0.22.0; §3e ditulis ulang dari masalah + §6.6 sambungan suara v0.23.0; §7a skor empat kanal v0.24.0; §7a.7 pengetatan reframe/reaksi/sebab/selisih sumber v0.25.0, napas sambungan v0.26.0; sebab dua arah + ritme potong v0.27.0; payoff utuh/proses beat kontak v0.28.0; veto produk v0.30.0)

Hierarki: perintah pemilik > gerbang mesin > brief tertulis > dokumen; brief tidak pernah mengalahkan izin/rate limit/stop-on-warning/owner-skip Meta.

> **Status: [T], belum teruji produksi.** Ditulis 27 Des 2026 dari sintesis skill editing (§10), dengan kata sendiri.
> Tidak ada lock §3 SKILL.md yang berubah. Dokumen ini memperdalam `taste-sambungan-qc.md` (beat map, ending, loop
> pasca-posting tetap di sana) dan memberinya cek mesin `scripts/render-qc/taste_check.py`, yang dipanggil `qc_all.py`.
>
> **Semua cek taste hanya PASS/WARN.** Hanya dua cek yang bisa FAIL, dan keduanya larangan brief, bukan taste (§8).
> Angka di sini berasal dari opini editor atau usulan uji, bukan dari data retensi kita.

## 0. Urutan menang bila bertabrakan
1. Brief campaign (footage resmi, tanpa AI edit, tanpa musik/SFX/VO tambahan, logo dan end card utuh) dan keputusan pemilik.
2. Lock §3 SKILL.md: verbatim (#5), kartu 2–7 kata (#4), beat bukan tiap shot (#17), tiga pembuka (#34), musik/SFX (#38–#44), loudness.
3. Dokumen ini.
4. `naskah-hook.md`.
5. `naskah-produk.md` (klip produk/aplikasi yang naskahnya ditulis sendiri).

## 1. Alur kerja singkat
| Tahap | Dikerjakan | Dicatat di decision log |
|---|---|---|
| S0 | nyatakan larangan `prohibitions.audio_tambahan` / `efek_tambahan`; daftar `footage.berkas_resmi`; `area_aman` | – |
| S4 | payoff, lalu rantai pertanyaan, lalu ≥3 kandidat hook berskor | `hook` |
| S4–S5 | assembly clean cut, periksa dua sisi tiap potongan | `sambungan` |
| S6 | dengar tanpa gambar; tetapkan jenis tiap hening | `hening` |
| S7 | pemenggalan A/B bila ragu; area aman | `ab_subtitle` |
| S9 | `qc_all --project … --brief … --cards …` | – |
| S10 | lima cara menonton internal oleh agen/pemilik (bukan uji tonton dingin) | `uji_tonton`, `bocor` |
| K8 | satu tuas per putaran | `sebelum_sesudah`, `pasangan_kontras` |

Decision log = `decision-log.json` di folder produksi, ditunjuk `project.json` → `decision_log`. Templat: `templates/decision-log.example.json`.

## 2. Hook: payoff dulu, baru pembuka
1. **Tulis payoff dalam satu kalimat** beserta detik mulai dan selesainya. Payoff harus selesai sebelum end card. Tanpa payoff, jangan mencari hook. [17]
2. **Susun rantai pertanyaan**: tiap pertanyaan punya detik dibuka dan detik dibayar. Pertanyaan yang tidak dibayar di klip dibuang atau diganti. [05]
3. **Kumpulkan ≥3 kandidat** dari momen sumber (lock #34). Skor 0–2 untuk lima butir:

| Butir | 0 | 1 | 2 |
|---|---|---|---|
| `janji_dibayar` | tidak dibayar | dibayar sebagian | dibayar jelas oleh payoff |
| `terbaca_mute` | tidak terbaca | terbaca sesudah berpikir | jelas dalam ±2 dtk |
| `pertanyaan_spesifik` | umum/tidak ada | ada, kabur | penonton bisa menyebutkannya |
| `konteks_minimum` | butuh penjelasan panjang | satu fakta kurang | langsung paham |
| `gerak_frame0` | diam | sedikit | aksi sudah berjalan |

4. **Pilih satu, catat alasan pilih dan tolak untuk semuanya.** Skor mengurutkan, bukan memvonis: skor lebih rendah boleh dipilih dengan `alasan_kalah_skor`. Nilai 0 pada `janji_dibayar` atau `terbaca_mute` = WARN.
5. **Dialog: mulai di klaim, bukan pemanasannya**, dengan konteks sesedikit mungkin. `makna_utuh: true` hanya bila potongan tidak mengubah sebab-akibat, sasaran ucapan, atau nada, dan tetap adil bila klip dibagikan sendirian. [31]
6. **Selaras `hook_frame0`**: overlay di log harus sama dengan kartu lane `hook` yang dirender (≤1/30 dtk, 5–9 kata, `sumber_klaim`; `naskah-hook.md` §1a).
7. **Audio frame-0 tidak mulai di tengah kalimat penutur sebelumnya** [T, loop klip-4 ronde-1: `src_in` 7,958 memotong ekor kalimat polisi "unauthorized" 7,44–8,50 dan `potong_kata` tetap PASS karena cek itu hanya menilai tepi sambungan rakitan]: cek `src_in` pertama terhadap kedua ASR; mulai sesudah kalimat sebelumnya selesai atau sekalian dari awal kalimatnya dengan kartu. Pertanyaan rantai yang dicatat `dibayar` harus benar-benar dijawab klip — curiosity gap yang tidak dijawab (mis. "hal penting apa?") dicatat sebagai gap terbuka, bukan dibayar oleh payoff lain.

Cek: `hook_kandidat`.

## 2a. Rubrik hook tiga kanal 0–100 [T] (v0.15.0)
Hook dinilai sebagai tiga kanal yang harus menjanjikan hal yang sama. Skor diisi penilai di decision log
(`skor_kanal` + `janji_kanal` per kandidat, menang dan kalah); mesin hanya memeriksa kelengkapan dan
kanal lemah. **Seen dinilai dari frame final 0 / 0,5 / 1,5 dtk sesudah render** (bukan dari niat crop atau
frame sumber): wajah/subjek janji terpotong atau hilang pada salah satu dari tiga frame itu = Seen
maksimal 15 [T, review Sonnet ronde-1 Cloud Girl: klaim Seen log tidak cocok frame final klip 1/2/3]. Semua bobot dan ambang **[T]**, belum dikalibrasi data retensi kita.

| Kanal | Maks | Yang dinilai |
|---|---|---|
| `seen` | 35 | subjek frame-0 besar dan jelas (15), visualnya sendiri membuka pertanyaan (10), gerak/pattern interrupt sudah berjalan (10) |
| `said` | 30 | kalimat pertama taruhan atau klaim jelas (15), curiosity gap spesifik dan bisa dibayar di klip (10), topik jelas ≤3 dtk (5) |
| `text` | 20 | overlay 5–9 kata terbaca mute (10), tidak mengulang subtitle (5), janji spesifik bukan umum (5) |
| `selaras` | 15 | tiga kanal menjanjikan hal yang sama dan payoff membayar janji itu |

Pita total [T]: **<55 miss, 55–74 sedang, ≥75 kuat**. Kanal di bawah seen 12 / said 10 / text 8 / selaras 8
dianggap kosong atau lemah. Cek `hook_kanal` memberi WARN bila skor/janji kanal hilang, kanal terpilih
lemah, atau total terpilih <55. Tidak pernah FAIL; naik ke FAIL hanya lewat §8.

**Skor momen payoff** (dinilai sebelum hook dibangun mundur darinya): setup lalu belokan tak terduga,
reaksi tokoh lain sebagai bukti, berdiri sendiri tanpa konteks panjang, emosi arousal tinggi
(lucu/kagum/tegang, bukan datar), quotability, visual jelas. Sinyal bantu mesin saat memining momen:
tawa/teriak di audio, perubahan scene, jeda sebelum punchline. Sinyal hanya menandai kandidat;
yang menentukan tetap penilaian momennya.

**Kalibrasi awal 27 Des 2026** (enam klip nyata, dinilai dari frame-0 dan decision log; tes regresi
`tests/test_hook_kanal.py`):

| Klip | Seen/35 | Said/30 | Text/20 | Selaras/15 | Total | Pita |
|---|---|---|---|---|---|---|
| lama klip-2 (nenek membungkuk, Providence tak terlihat) | 12 | 14 | 16 | 4 | 46 | miss |
| lama klip-3 (pemandangan kosong, overlay = lirik) | 8 | 20 | 11 | 8 | 47 | miss |
| lama klip-4 (helikopter blurpad, gadis mungil) | 19 | 20 | 17 | 10 | 66 | sedang |
| editor-v2 klip-a (wajah marmut, narator) | 33 | 28 | 19 | 15 | 95 | kuat |
| editor-v2 klip-b (melangkah di awan) | 30 | 22 | 18 | 13 | 83 | kuat |
| editor-v2 klip-c (tangan polisi di pergelangan kaki) | 32 | 24 | 19 | 14 | 89 | kuat |

Kalibrasi lanjut: ≥3 pasangan kontras diterima/ditolak pemilik serta retensi dan komentar klip terposting.
Bobot hanya diubah dari data itu dan dicatat di changelog.


## 3. Cut
1. **Audit arah mata.** Bandingkan frame terakhir A dengan frame pertama B, isi `mata_a` dan `mata_b` (titik perhatian x,y, 0–1). Mesin memeriksa bahwa keduanya diisi; penilaiannya tetap dengan mata. [02]
2. **Tangga perbaikan**: geser titik potong beberapa frame → baru ganti shot → baru ubah urutan. Transisi bukan obat arah mata. [02]
3. **Potong saat gerak masih berjalan** dan teruskan geraknya di shot berikut. Pecah aksi menjadi mulai, proses, titik balik, selesai; buang fase yang tidak menambah apa pun. Jangan mengarang gerak dengan zoom. [01]
4. **Sambungan ragu**: buat kandidat ±6 dan ±12 frame. Nilai *movement* dan *story* tanpa suara, *rhythm* tanpa gambar, *emotion* saat diputar penuh. Catat `dipilih_frame` dan `faktor_kalah`. [04]
5. **Dialog**: jangan memotong di tengah kata, dan jangan menyambung dua ucapan sehingga maknanya berubah. `potong_kata` memberi WARN bila dua ASR sepakat ujung potongan ada di dalam kata. Waktu ASR kasar, jadi WARN berarti dengar ulang. [31]
6. **Lagu resmi**: potong di akhir frasa atau downbeat struktural, bukan di tiap ketukan. Isi `lagu: true` dan `frasa_s`; lebih dari 2 frame = WARN. Tanpa SFX di atas penampilan. [28, 37]
7. **Tiap potongan rakitan ada di log** (`sambungan`), dengan alasan. Sambungan yang sumbernya menerus bukan potongan rakitan dan tidak masuk `sambungan` (mesin memberi WARN entri tak cocok), tetapi mata rantai sebab di dalamnya tetap dicatat di blok `rantai_sebab` decision log supaya §3c.4 bisa diaudit utuh [T, loop klip-4 ronde-1]. Klaim isi shot di log (termasuk shot internal dalam satu segmen dan janji Seen hook) diverifikasi dari frame pada rentang segmen sesudah crop — subjek yang kepotong crop tidak boleh diklaim terlihat. **Tiap beat `rantai_sebab` dan `payoff` wajib `bukti_frame` berkas frame final penuh pada detik beat-nya; tanpa berkas di disk statusnya TIDAK TERVERIFIKASI** (cek `bukti_beat` WARN) [T, v0.23.3]. Koordinat mata identik di semua sambungan atau alasan tolak identik antar kandidat = WARN isian templat; log bukan templat, mata/alasan diukur nyata per sambungan/kandidat.

Cek: `sambungan`, `potong_kata`, `sebab_akibat` (§3c).

## 3a. Pendeteksi batas shot: tiga engine [T] (v0.17.0)
`scripts/materi/shots_detect.py video.mp4 --out shots.json` menghasilkan batas shot dari union
tiga engine, toleransi penyatuan 0,15 dtk, tiap batas ditandai `sumber` per engine dan
`jenis` cut/gradual: **LeanScene** (MIT, model 0,39M parameter) pendeteksi utama lewat
backend ONNX bobot resmi (torch tidak dipasang; paket mengimpor torch di level modul,
jadi di-stub hanya untuk import, inferensi di onnxruntime), **PySceneDetect
detect-adaptive** (BSD-3-Clause) pelengkap wajib, **ffmpeg `select gt(scene,0.3)`**
pemeriksa silang. Batas sepihak ditandai `perlu_cek_visual` dan wajib pair-check frame
sebelum dipakai sebagai titik potong. Render tetap ffmpeg frame-accurate. Fallback
berjenjang dengan peringatan tertulis bila engine tidak tersedia; skrip re-exec ke venv
persisten `~/workspace/tools/cutengines` bila engine belum ada di python yang menjalankan.
Perintah ffmpeg memakai `-fps_mode vfr`, bukan `-vsync` (dihapus di ffmpeg 9.1, perintah
lama diam-diam nol batas).

Pasang persisten: `python3 -m venv ~/workspace/tools/cutengines`, lalu
`pip install --no-deps leanscene==0.2.0 onnxruntime` dan `pip install scenedetect`
di venv itu.

Uji 27 Des 2026, enam materi resmi Cloud Girl (jumlah batas):

| Materi | Durasi | LeanScene | PyScene adaptive | ffmpeg 0,3 | ffmpeg 0,1 |
|---|---|---|---|---|---|
| trailer-9x16 | 89,8 | 77 | 64 | 79 | 159 |
| meet-providence-9x16 | 104,3 | 52 | 44 | 46 | 98 |
| singing | 75,9 | 28 | 25 | 15 | 42 |
| flying | 72,1 | 26 | 28 | 17 | 35 |
| faith-recording | 58,2 | 4 | 16 | 0 | 4 |
| meme | 11,2 | 3 | 3 | 3 | 4 |

Verifikasi visual batas solo: solo LeanScene semuanya cut asli dan satu-satunya yang
melabeli gradual (3 fade); 12 solo adaptive di faith-recording semuanya cut asli di
layar proyeksi yang LeanScene lewatkan (kelemahan layar-dalam-frame); solo ffmpeg 0,3
di trailer 4 cut asli rangkaian rewind cepat dan 2 false flash/zoom. Kesimpulan:
tidak ada engine tunggal yang cukup; union tiga engine + tanda cek visual yang dipakai.
ffmpeg 0,1 terlalu bising, hanya daftar kandidat bila engine utama sepakat nol.

## 3b. Laporan sinyal cut presisi [T] (v0.18.0)
`scripts/materi/cut_signals.py video.mp4 --asr transkrip.json --out sinyal.json` menggabungkan
semua sinyal titik cut dalam satu laporan untuk decision log: batas shot tiga engine
(§3a), timestamp kata ASR dan akhir frasa (jeda antar kata ≥0,35 dtk), silence/jeda
ffmpeg `silencedetect`, beat/onset/frasa kasar lagu librosa (ISC; frasa kasar = onset
kuat berjarak ≥2 dtk [T]), dan optical flow OpenCV Farneback (Apache-2.0) arah gerak
0,4 dtk sebelum/sesudah tiap kandidat dari piksel yang benar-benar bergerak. Tiap
kandidat diperkaya akhir kata/frasa, beat, frasa lagu, dan jeda terdekat beserta
selisihnya, supaya geser ±6/±12 frame (§3.4) dipilih dari angka, bukan tebakan.
Sinyal yang tidak tersedia ditulis sebagai peringatan; beat di materi dialog bukan
lagu adalah derau dan tidak dipakai. Pasang: venv `~/workspace/tools/cutengines`
(§3a) + `pip install librosa` di venv itu.

Uji 27 Des 2026: singing 28 batas, tempo 95,7 BPM, 119 beat, 3 frasa kasar, arah
gerak sebelum kandidat terbaca di 28/28; flying 29 batas, 70 kata ASR, 8 akhir frasa,
3 jeda, arah gerak 29/29, contoh batas 3,125 dtk akhir kata/frasa +0,015 dtk.

## 3c. Kelengkapan cerita: enam aturan umum [T] (v0.19.0)
Dasar: masukan pemilik 27 Des 2026 atas empat klip Cloud Girl v0.18. Aturan ditulis
umum, tidak terikat film itu, dan berlaku untuk klip film/campaign lain. Semua **[T]**:
cek mesinnya hanya WARN, tidak FAIL, sampai ada ≥3 pasangan kontras diterima/ditolak
per aturan dan pemilik memutuskan naik gerbang (§8). Mesin memeriksa catatan decision
log (`kelengkapan` + `sebab_akibat` per sambungan) dan waktunya; apakah beat-nya
benar-benar terbaca tetap dinilai dari isi klip pada uji internal dan oleh pemilik; tidak ada uji tonton dingin/orang asing (keputusan pemilik).

1. **Bridge ke judul.** Klip campaign film wajib punya satu beat pengenal tokoh
   dan/atau judul sebelum end card, supaya momen uniknya tersambung ke film yang
   dipromosikan. Untuk campaign film, **judulnya sendiri wajib terbaca/terdengar**
   sebelum end card; beat tokoh atau beat tematik (mis. tokoh terbang, kartu
   "one girl's dreams") adalah pendukung, bukan pengganti nama film [T, loop
   klip-1 ronde-1: overlay "CLOUD GIRL'S GUINEA PIG..." masih terbaca sebagai
   julukan gadisnya, bukan judul; rumusan "IN CLOUD GIRL, ..." lebih jelas].
   Bila materi resmi tidak pernah menampilkan/menyebut judul (end card hanya
   tanggal), jembatan nama film hanya sah lewat overlay hook pengecualian
   lock #5 yang menyebut judul sebagai judul + beat tokoh pendukung; overlay
   judul kedua di luar lane hook butuh izin pemilik, jangan karang sendiri. Keputusan pemilik (27 Des 2026, menang atas usulan review): overlay hook nama film di awal **boleh
dihitung bridge awal**; sesudah itu **cari dulu beat resmi berlogo/berjudul** antara payoff dan end card
(seluruh materi campaign resmi, verifikasi logo dari frame, masukkan berkasnya ke allowed/manifest);
bila tidak ada beat resmi yang tidak merusak cerita, catat pencarian dan kekurangannya apa adanya di log
+ caption tetap menyebut judul — overlay judul kedua di luar lane hook **bukan kewajiban** dan tetap
butuh izin pemilik. Catat `kelengkapan.bridge_judul` (`beat`, `mulai`, `selesai`,
   `pengenal`, `bukti_pencarian` beat resmi kedua); beat selesai sesudah end card mulai = WARN. Klip bukan campaign
   film boleh `tidak_berlaku_alasan` tertulis. Cek: `bridge_judul`.
   Contoh gagal: klip-1 v0.18, marmut bicara lucu dan unik, tetapi tidak ada
   jembatan ke nama film; penonton tidak tahu ini film apa, dan klipnya juga
   terlalu pendek untuk memuat jembatan itu.
2. **Premis sebelum hook.** Tiga detik pertama menjawab siapa tokohnya dan apa
   taruhannya, baru pertanyaan hook dibuka. Hook tanpa premis adalah lelucon tanpa
   pijakan. Catat `kelengkapan.premis` (`tokoh`, `taruhan`, `terbaca_sampai` ≤3 dtk, `bukti` per butir: frame,
kata ASR, atau kartu beserta detiknya). Narator/penutur yang menjadi premis harus terlihat atau disebut
jati dirinya di klip; suara tanpa pemilik yang dikenal penonton bukan premis terbaca. Mesin WARN bila
`bukti` kosong.
   Cek: `premis_awal`.
   Contoh gagal: klip-2 v0.18, lelucon nama Providence langsung dibuka tanpa
   narator memperkenalkan Providence dan kelakuannya yang berlawanan dengan nama.
3. **Transisi ke end card.** End card yang bersuara tidak boleh datang mengejutkan:
   beri napas audio-visual sebelum kartu judul dan jangan memotong tengah energi
   adegan langsung ke end card. Catat `kelengkapan.end_card` (`bersuara`,
   `napas_dtk` ≥0,25 dtk [T], `cara` napasnya, mis. jeda, fade audio resmi, atau
   reaksi selesai dulu). Napas diukur dari **akhir kata ASR/kartu terakhir sampai `end_card.from`**;
durasi crossfade tidak dihitung sebagai napas, dan kartu subtitle yang melewati `end_card.from` =
WARN mesin. Catat selisih loudness sebelum/sesudah sambungan (kurva per 0,1 dtk untuk lagu);
energi turun harus terukur **sesudah** `end_card.from` juga: RMS 1 dtk sesudah
end card tidak boleh lebih keras dari 2 dtk sebelum napas (mesin WARN >+1 dB)
[T, v0.23.3: klip-3 ronde-2 dip -34,8 lalu melonjak -17,3 dB, end card lebih
keras dari lagu]; overlap tanpa lubang, gain/fade end card dicatat angkanya;
`fade_in` end card tidak boleh menutupi kata pertamanya, dan energi turun harus terukur, bukan diklaim. Tanpa end card: `tidak_berlaku_alasan`. Cek:
   `transisi_end_card`.
   Contoh gagal: klip-3 v0.18, potongan lagu langsung ke "soon in theaters" yang
   bersuara, terasa mengagetkan dan tidak smooth.
   Kartu tanggal/fade bawaan trailer di **tengah** klip juga ditinjau: sesudah
   payoff, kartu seperti itu terbaca sebagai klip sudah tamat (tamat semu) dan
   mengundang swipe sebelum beat berikut [T, loop klip-1 ronde-1: kartu
   "on january 8" 1,6 dtk sesudah payoff talk]. Bila tanggal yang sama utuh di
   end card, membuang kartu tengahnya **utuh** adalah opsi; brief yang melarang
   memotong tanggal/judul menang, dan tafsirnya keputusan pemilik.
4. **Kontinuitas sebab-akibat.** Setiap cut harus bisa dijawab kenapa adegan
   berikutnya terjadi; rantai sebab tidak boleh putus. Tiap entri `sambungan`
   wajib `sebab_akibat` satu kalimat ("karena X, maka adegan berikut Y") dengan X dan Y yang
   **terlihat/terdengar di klip beserta detiknya**; sebab yang hanya disimpulkan penyusun = WARN.
   Cek: `sebab_akibat`.
   Beat sebab yang menerus dari sumber (tanpa potongan rakitan) dicatat di `rantai_sebab`, bukan dipaksa masuk `sambungan` (§3.7). Pengetatan bukti sebab-akibat dari menonton render: §7a.7(c). Subplot yang menyela mata rantai utama lebih dari satu beat ditinjau sebagai bocor `datar`/`membingungkan` walau kronologis [T, loop klip-4 ronde-1: marmut terpisah 6,67 dtk menyela menolak→menangkap].
   Contoh gagal: klip-4 v0.18, Providence menolak berhenti terbang, lalu tiba-tiba
   marmut terbang dan kaki Providence sudah dipegang polisi sebelum gigitan;
   rantai menolak → dikejar → ditangkap → payoff putus, penonton harus menebak.
5. **Durasi mengikuti kelengkapan cerita, bukan target pendek.** Durasi dipilih
   sesudah premis, bridge, rantai sebab, payoff, dan reaksi muat; klip yang lebih
   panjang tetapi utuh mengalahkan klip pendek yang memotong jembatan cerita.
   Target durasi brief tetap dihormati sebagai batas, bukan sebagai alasan memotong
   beat wajib. Catat `kelengkapan.durasi.alasan`. Cek: `durasi_cerita`.
   Contoh gagal: klip-1 v0.18 terlalu pendek sampai bridge ke judul hilang.
6. **Reaksi tokoh lain sesudah payoff ditahan sebentar.** Sesudah payoff, tahan
   reaksi tokoh lain agar momen terasa selesai dan terbaca sebagai bukti emosi,
   jangan langsung potong. Catat `kelengkapan.reaksi_payoff` (`tokoh`, `mulai` =
   frame pertama reaksi terbaca, `selesai`, `waktu_reaksi_terbaca`, mulai tidak
   sebelum payoff mulai); lama tahan dan syarat alasannya: §7a.7(b). Bila materi
   memang tidak punya reaksi: `tidak_berlaku_alasan`. Cek: `reaksi_payoff`.

## 3d. J-cut dan L-cut: satu opsi teknik setara [T] (v0.19.0; diturunkan dari teknik baku v0.22.0, koreksi pemilik)
J-cut (suara adegan berikut masuk sebelum gambarnya) dan L-cut (suara adegan
sebelumnya bertahan sesudah gambar berganti) adalah **salah satu opsi teknik
yang tingkatannya sama dengan teknik lain** di katalog §3e, bukan teknik baku
di atas yang lain dan bukan kewajiban di tiap sambungan. Fungsinya sama dengan
teknik lain: memecah masalah cut yang susah, substitusi pesan yang tidak cukup
dideliver oleh suara saja, atau menguatkan kesan video — termasuk untuk
**bridge ke judul** (§3c.1) dan **transisi end card** (§3c.3) bila masalahnya
memang itu. Dipilih per masalah, sama seperti teknik lain; tidak memakai
J/L-cut bukan kekurangan dan tidak butuh alasan. Memisah suara dan gambar dari
materi resmi yang sama bukan audio tambahan dan bukan efek tambahan.

Batas kerasnya:
1. **Hanya materi resmi** yang sama; suara dari berkas lain tetap audio tambahan
   (§6.5) dan tunduk larangan brief.
2. **Makna dialog tidak berubah**: pemisahan tidak mengubah sebab-akibat, sasaran
   ucapan, atau nada, dan tidak menyambung ucapan menjadi kalimat baru.
3. **Logo, judul, tanggal, dan end card utuh**: J/L-cut tidak memotong atau
   menutupi unsur wajib brief.
4. **Brief campaign menang**: bila brief melarang pemisahan suara-gambar
   (`prohibitions.jl_cut: true` di brief.json), teknik ini tidak dipakai; cek
   `jl_cut` FAIL bila tetap dipakai.
5. **Dicatat di decision log**, di salah satu dari dua tempat yang setara:
   blok `teknik.dipakai` (`teknik`: `j_cut`/`l_cut`, plus field teknik §3e) atau
   blok lama `jl_cut.dipakai` (`jenis`: `j_cut`/`l_cut`). Keduanya dicek sama.
   Tiap entri: `di` (detik gambar berganti), `offset_dtk` bertanda (J negatif:
   suara masuk sebelum gambar; L positif: suara bertahan sesudah gambar; besar
   0,1–1,0 dtk [T]), `sumber` berkas resmi, `sumber_sama: true`,
   `makna_utuh: true`, `tujuan` (mis. bridge judul, napas end card). Bila tidak
   dipakai, blok `jl_cut` boleh kosong atau tidak ada sama sekali; tidak ada
   kewajiban memakai maupun memberi alasan tidak memakai.

Timing lazim menurut artikel [T, bukan standar, belum tervalidasi produksi kita]:
serah-terima dialog cepat 6–12 frame (0,2–0,4 dtk); split dialog biasa 0,5–2 dtk;
pre-lap ganti adegan bisa 1–3 dtk; shot trailer/sosial di bawah ±2 dtk cukup
2–4 frame atau tidak sama sekali. Batas kita tetap 0,1–1,0 dtk karena klip
pendek; offset di bawah ±4 frame terbaca hanya sebagai cut yang melunak.
Titik gambar dipilih dulu, angka mengikuti: di mana mata penonton memang akan
berpindah, frame pertama reaksi pendengar mulai, atau 1–2 frame sebelum kedip
tokoh [T]. Kesalahan umum: offset terlalu panjang sampai penonton mencari
pembicara di shot yang salah; suara tidak jelas milik adegan mana; J/L dipakai
di tiap sambungan sampai ritme terasa mengambang. Butuh handle: J-cut perlu
frame sesudah ekor shot keluar, L-cut perlu frame sebelum kepala shot masuk;
materi resmi yang sudah terpotong rapat membatasi teknik ini.
Contoh klip pendek: suara marmut tertawa masuk 0,3 dtk sebelum wajahnya
tampil (J), atau kalimat tokoh bertahan 0,5 dtk di atas wajah pendengar yang
bereaksi (L). Keduanya suara asli materi resmi, digeser saja.
Istilah terkait: **split edit** = nama payung J/L; **pre-lap** = istilah
naskah/suara untuk J-cut ganti adegan; **sound bridge** = payung yang lebih
luas, suara menyeberangi cut dua arah termasuk sound match (lihat §3e).

Cek: `jl_cut` memeriksa catatan hanya bila dipakai (WARN catatan tidak lengkap;
FAIL hanya bila brief melarang). Tidak dipakai = PASS. `peta_sambungan` (v0.23.0)
membandingkan klaim arah dan offset dengan `segments` vs `audio.items`: klaim
yang tidak ada di data = WARN. **Selisih audio-gambar ≥0,1 dtk adalah J/L-cut
apa pun label tekniknya** [T, v0.23.3 review Sonnet ronde-2: split edit 2,38 dtk
berlabel cold_open lolos cek]; offset >1,0 dtk = WARN keras wajib cek bibir
pembicara terlihat; overlap crossfade ≤0,2 dtk ber-fade (§6.6) dan montase
audio menerus bukan offset J/L.
Gambar meloncat 0,1–1,0 dtk di atas audio menerus juga dicatat selisihnya jujur.
**Rentang selisih, bukan titik** [T, v0.23.4 review Sonnet ronde-3]: lompatan gambar di atas audio
menerus menggeser sinkron sampai dikembalikan — catat rentang detik final yang meleset
(`rentang: [dari, sampai]` di entri J/L), bukan hanya titik sambungannya. Mesin memeriksa **per segmen**:
`(src_in − mulai)` gambar vs audio sumber sama yang dominan (overlap terpanjang); selisih ≥0,1 dtk
selama >1 dtk = WARN `peta_sambungan` beserta rentang dan durasinya, dan teks `alasan` di sambungan
**tidak menghapus** WARN itu — hanya sinkronisasi nyata atau catatan J/L offset+rentang yang cocok data
(>1,0 dtk tetap WARN keras cek bibir). Montase/insert dengan audio menerus menutup segmen penuh
selisih >1,0 dtk **wajib dicatat** di `selisih_sumber` decision log (rentang + alasan ucapan tetap milik adegan yang tampak, §7a.7(d)); tanpa catatan itu WARN `peta_sambungan` — pengecualian montase/insert tidak lagi membungkam selisih besar [T, v0.25.0: selisih 17 dtk klip-4 produksi ulang lolos pengecualian lama]. Catatan J/L sah (offset dalam batas §3d + rentang cocok data) tetap lolos. Titik buta lama: klip-1 ronde-3 gambar
mendahului suara 0,7 dtk selama ±8 dtk dan klip-3 0,5 dtk selama 12 dtk lolos karena tepi audio tidak
selaras sisi mana pun dan kata "selisih/audio" di alasan membungkam WARN.

## 3e. Katalog teknik: mulai dari masalah [T] (v0.19.0; ditulis ulang v0.23.0)
Membuktikan bahwa sebuah teknik ada tidak membuktikan masalah cut-nya selesai.
Urutan keputusan per sambungan:
1. **Apa yang harus penonton tahu sebelum B?** Bila sebabnya hilang, kembalikan
   shot atau ucapannya. Teknik tidak bisa menambal ini.
2. Pilih **titik suara** (akhir pikiran) dan **titik gambar** (mata siap pindah)
   secara terpisah.
3. Buat **clean cut** dulu, dengan sambungan suara tanpa lubang (§6.6).
4. Masih terganggu? Beri **satu nama masalah**, ambil maksimal dua teknik dari tabel.
5. Bandingkan dengan clean cut, satu perubahan saja. Bila setara, clean cut menang.
6. Catat `masalah`, `teknik` (yang dipilih), `kalah`, `biaya_dtk`.

Pertanyaan untuk **semua** cut, bukan teknik tersendiri: apa di shot ini yang
menuntut cut ini (kepala menoleh, gerak, bunyi)? (dulu `motivated_cut`).

| Masalah | Coba dulu | Alternatif | Jangan |
|---|---|---|---|
| Dialog menabrak batas shot | L-cut bila kalimat belum selesai; J-cut bila jawaban menarik perhatian | geser titik gambar | fade di tengah kata |
| Suara putus antar-ruang | overlap pendek | L-cut ambience | fade ke nol di dua sisi |
| Sebab tak terbaca | kembalikan shot sebab; insert | eyeline | J/L, smash cut |
| Subjek kecil/jauh tak ketemu mata | marker bulatan merah mengikuti subjek | panah penunjuk; punch-in | marker diam salah subjek, menutup subjek |
| Payoff jauh dari hook | cold open + kembali | parallel cut bila memang dua jalur | flashback panjang |
| Durasi meledak | buang beat berulang; jump cut | L-cut: ucapan jalan di atas reaksi | membuang bridge/premis |
| Payoff tak mendarat | tahan shot; cutaway reaksi | freeze bila brief mengizinkan | langsung ke end card |
| Mata/gerak melompat | geser ±6/±12 frame; action match | ganti shot; match cut | transisi hiasan |
| End card mengagetkan | selesaikan reaksi, turunkan energi | L-cut bila end card tetap utuh | smash cut |

**Kapan J/L kalah:** clean cut menang bila kalimat dan gerak selesai bersamaan,
shot sangat pendek, atau pembicara jadi tidak jelas; insert menang bila yang
kurang informasi visual; cutaway menang bila yang kurang bukti emosi.
**Enam aturan §3c:** kunci premis, sebab, payoff, reaksi, dan bridge lebih dulu;
buang beat yang tidak merusak apa pun; baru pakai teknik untuk menyambung sisanya.
"Napas" end card berarti energi turun, bukan lubang hening. Tiap tambahan detik
punya alasan what-breaks.

Teknik berikut adalah **opsi setara**, dipilih per masalah dengan alasan, bukan
baku dan tidak ada yang tingkatannya di atas yang lain — J/L-cut (§3d) termasuk
di dalamnya, setara dengan semua teknik di sini. Fungsi bersama semua teknik:
memecah masalah cut yang susah, substitusi pesan yang tidak cukup dideliver
oleh suara saja, atau menguatkan kesan video. Masalah yang menentukan pilihan:
cut susah (adegan, suara, dan durasi sulit dipotong lurus), pesan tidak cukup
oleh suara saja, kesan perlu dikuatkan, bridge ke judul, sebab-akibat, durasi.
Coba teknik di katalog ini dulu sebelum memotong rantai sebab-akibat atau
membuang beat bridge/premis. Semua
teknik hanya memakai materi resmi; tanpa musik/SFX/VO tambahan bila brief
melarang (`prohibitions.audio_tambahan`); logo/judul/end card utuh; makna dialog
tidak berubah; tiap pemakaian dicatat di decision log blok `teknik.dipakai`
(`teknik`, `di`, `masalah`, `alasan`, `kalah`, `biaya_dtk`, `sumber_sama: true`,
`makna_utuh: true`, plus field khusus di bawah). `j_cut`/`l_cut` setara di blok
ini (§3d). Cek `teknik` WARN untuk catatan tidak lengkap/tidak dikenal;
FAIL bila brief melarang efek tambahan dan tekniknya efek visual
(`speed_ramp`, `freeze_frame`, `marker_penunjuk`) atau brief menyebut teknik itu di
`prohibitions.teknik`. `whip_pan` hanya dari footage resmi
(`dari_footage: true`), bukan blur buatan.

### Per teknik (diperdalam v0.20.0 dari artikel; angka = [T])

Format tiap teknik: definisi; when to use; when not to use; timing lazim
sumber [T]; kesalahan umum; cara dengan materi resmi saja; contoh klip pendek.

**`match_cut`** — dua shot berbeda disambung kemiripan bentuk, posisi,
gerakan, warna, atau bunyi di tempat frame yang sama.
Use: menjembatani tempat/waktu/ide tanpa penjelasan, rima visual hook ke
payoff. Not: kemiripan dipaksakan, penonton harus mencari subjek baru, atau
menutup sebab-akibat putus (§3c.4). Timing: cut di momen kemiripan terbesar;
beda pusat ≤2% dan arah ≤15° (§4.4, opini editor [T]); reposisi/skala shot
masuk seperlunya saja, jangan menggeser logo/teks wajib. Kesalahan: bentuk
mirip tapi arah gerak berlawanan; skala beda jauh terasa lompat. Resmi saja:
pilih pasangan frame dari footage resmi, tanpa efek morph. Contoh: lingkaran
awan di hook menjadi lingkaran bulan di payoff.

**`cutaway_reaksi`** — meninggalkan aksi utama sebentar ke shot terkait
(reaksi tokoh lain, pendengar), lalu kembali.
Use: membuktikan emosi payoff (§3c.6), memberi napas, menutup lompatan waktu
kecil. Not: reaksi tak berhubungan, mengulang beat sama, mencuri payoff
sebelum dibayar, reaksi dari adegan lain yang mengubah makna. Timing: sumber
menyebut 2–4 dtk untuk cutaway b-roll [T]; klip pendek pakai sesingkat reaksi
terbaca; lama tahan reaksi sesudah payoff mengikuti §7a.7(b). Kesalahan: kembali ke aksi
yang sudah berubah tanpa sebab; reaksi lebih besar dari pemicunya. Resmi saja:
reaksi dari materi yang sama, audio aksi utama boleh bertahan (L-cut).
Contoh: lelucon selesai, potong ke wajah pendengar menahan tawa, kembali.

**`insert_shot`** — close detail di dalam adegan yang sama (tangan, benda,
tanda), beda dari cutaway yang keluar adegan.
Use: detail menjelaskan sebab/taruhan dan tak terbaca di shot lebar: tangan
menangkap pergelangan kaki sebelum gigitan. Not: detail tak menambah info,
insert konteks lain menyesatkan, teks/logo tertutup kartu. Timing: 1–3 dtk
menurut sumber [T], di klip pendek tepat di momen detail penting. Kesalahan:
insert sesudah payoff sehingga sebab datang terlambat. Resmi saja: detail
dari footage resmi adegan itu; urutan sebab tetap (§3c.4). Contoh: insert
jari polisi mencengkeram, baru marmut menggigit.

**`marker_penunjuk`** — border bulatan merah (lingkaran/oval) atau panah
penunjuk digambar di atas footage mengikuti subjek/benda yang harus dilihat
penonton; perintah pemilik 31 Des 2026 ("masukan ke salah satu teknik"),
belum pernah dipakai di klip kita [T].
Use: subjek kecil, jauh, atau ramai sehingga mata tak ketemu sendiri —
lebah/sarang di tebing, benda kecil di kerumunan, detail yang jadi taruhan
hook; satu subjek satu marker, muncul sebelum payoff dan lepas sesudahnya.
Not: subjek sudah besar/jelas (marker jadi hiasan), lebih dari satu marker
bersaing, brief melarang overlay/efek tambahan, marker menutup wajah/teks/
logo wajib atau zona aman UI. Timing: masuk ±0,3–0,5 dtk sebelum momen
penting [T], tahan selama subjek relevan, keluar sebelum payoff selesai
agar reaksi bersih; gerakan mengikuti subjek mulus (tracking/keyframe),
tidak melompat-lompat. Bentuk: garis merah tebal terbaca di layar kecil,
tanpa isian menutup subjek; panah hanya bila bulatan tak muat. Kesalahan:
marker tertinggal saat subjek bergerak, melingkari subjek salah, terlalu
kecil/tipis tak terbaca, dipakai di semua shot. Resmi saja: overlay di atas
footage resmi, bukan mengubah isi; efek visual tunduk larangan brief
(`prohibitions.efek_tambahan`/`prohibitions.teknik` = tidak dipakai);
catat `subjek` + `rentang` di decision log. Contoh: bulatan merah mengikuti
sarang lebah di tebing saat pemanjat mendekat, lepas saat lebah beterbangan.

**`parallel_cut`** (cross-cutting) — dua aksi bergantian, biasanya bersamaan
di tempat berbeda, saling menaikkan taruhan; parallel editing kadang untuk
jalur yang tak bersamaan tapi berima tema.
Use: kejar-kejaran, penyelamatan, perbandingan dua nasib. Not: urutan waktu
kabur, satu jalur tak dibayar, penonton lupa jalur pertama. Timing: tiap
potongan menaikkan pertanyaan; segmen memendek saat dua aksi bertemu [T].
Kesalahan: berganti sebelum beat satu jalur selesai; dua jalur sama kuat
tanpa titik temu. Resmi saja: kedua jalur footage resmi, sebab tiap jalur
utuh, sound bridge boleh mengikat. Contoh: Providence terbang, polisi
mendekat, bergantian makin cepat sampai tangkapan.

**`speed_ramp`** — **lampiran nonaktif:** `render.py` belum mendukung ramp dan
mesin tidak bisa membedakannya dari gerak alami; mencatatnya = WARN `teknik`.
Uraian di bawah disimpan untuk nanti. Kecepatan shot berubah di tengah: melambat
masuk momen puncak, normal di puncak, mempercepat keluar.
Use: aksen gerak di luar dialog/lagu: lompat, jatuh, mendarat. Not: di dialog
atau lagu (§4.5), menutup konflik arah, mengubah timing lelucon, preset kurva
tanpa isi terasa karet. Timing: ramp di bawah ±0,5 dtk tiap sisi momen [T];
lebih lama terbaca slow-motion, bukan transisi. Kesalahan: ramp di tengah
kata; kecepatan masuk/keluar tak kembali normal. Resmi saja: hanya ubah
kecepatan footage resmi; efek visual, brief `efek_tambahan` melarang = tidak
dipakai; catat `di_dialog: false`. Contoh: terbang melambat sesaat sebelum
tangan menangkap, lalu normal saat gigitan.

**`freeze_frame`** — gerak berhenti, shot menjadi foto sesaat.
Use: menahan reaksi/payoff agar terbaca, tombol lelucon, penanda sebelum end
card. Not: lama terasa gambar rusak, menahan sebelum payoff, mengganti reaksi
bergerak yang tersedia. Timing: singkat ≤1,0 dtk [T] batas kita; deklarasikan
`frame_beku` bila ≥0,5 dtk. Batas ≤1,0 dtk ini untuk teknik di tubuh klip;
tahan judul di end card ≥1,5 dtk (lock #27) bukan teknik ini.
Kesalahan: freeze di frame mata tertutup/blur;
audio ikut berhenti tanpa alasan. Resmi saja: frame dari footage resmi;
audio asli boleh lanjut (L) atau hening terdeklarasi; efek visual tunduk
larangan brief. Contoh: wajah kaget ditahan 0,5 dtk, lalu end card bernapas.

**`crossfade_audio`** — dua audio resmi tumpang tindih memudar, termasuk
ambience bridge dan sound match (bunyi mirip berubah jadi bunyi berikut).
Use: menyambung ambience/musik resmi antar adegan, napas end card, menghindari
potong audio kasar. Not: menutup kata terpotong, menyambung ucapan jadi
kalimat baru, menambah musik di atas dialog. Timing: sound match 2–10 frame
[T]; ambience masuk 0,5–3 dtk lebih awal [T]; latar dua sisi punya crossfade
sendiri agar tak berlubang. Kesalahan: dua dialog bertumpuk tak terbaca;
level jembatan tenggelam di mix akhir. Resmi saja: hanya audio resmi sama,
tanpa EQ/pitch yang mengubah identitas bunyi bila brief ketat. Contoh: dengung
helikopter memudar ke dengung kipas/end card.

**`cold_open_flashback`** — membuka di momen terkuat, mundur pendek memberi
premis/bridge, kembali ke momen itu untuk payoff.
Use: hook visual kuat tapi premis belum terbaca; sebab perlu ditunjukkan
sesudah pertanyaan dibuka. Not: flashback panjang, urutan sebab hilang, cold
open membocorkan payoff habis. Timing: premis tetap ≤3 dtk (§3c.2) atau
flashback langsung sesudah hook; catat `kembali_di`. Kesalahan: kembali ke
titik yang sama persis terasa mengulang; penanda waktu tak ada. Resmi saja:
semua potongan resmi, sound bridge menandai mundur/kembali. Contoh: ankle
grab di frame-0, mundur ke penolakan mendarat, kembali ke gigitan.

**`smash_cut`** (baru) — sambungan mendadak dua shot berenergi/volume
berlawanan: tenang ke kacau, lembut ke keras.
Use: kejutan komedi/horor, bangun dari mimpi, payoff kontras. Not: tiap
sambungan, sesudahnya tak ada bayaran, menabrak napas end card (§3c.3) tanpa
alasan. Timing: tanpa overlap, kontras maksimum di frame cut; satu kali per
klip pendek biasanya cukup [T]. Kesalahan: keras hanya karena level audio
melonjak, bukan isi; penonton kaget tapi tak paham. Resmi saja: kontras dari
materi resmi, level tetap loudnorm lock. Contoh: awan tenang, cut ke sirene
polisi dan teriakan.

**`jump_cut`** (baru) — cut di setup sama, waktu terloncat, subjek tampak
melompat posisi.
Use: memadatkan proses/perjalanan, kegelisahan, membuang jeda mati. Not:
adegan naratif yang butuh kontinuitas halus, lompatan kecil terbaca kesalahan,
memotong sebab-akibat. Timing: lompatan harus jelas terbaca sebagai waktu
lewat, bukan 2–3 frame; frame ramai bergerak lebih memaafkan [T]. Kesalahan:
posisi mata berubah tanpa motivasi; dialog terpotong di tengah kata. Resmi
saja: buang bagian tengah shot resmi yang sama; catat waktu yang dibuang di
alasan. Contoh: tiga lompatan Providence makin tinggi di awan.

**`whip_pan`** — **lampiran nonaktif kecuali sudah ada di footage** (renderer
tidak membuat blur; vonis otomatis tidak layak). Pan sangat cepat, blur arah
menjadi sambungan ke shot berikut yang mulai bergerak searah.
Use: energi tinggi, pindah tempat cepat, reveal komedi. Not: adegan tenang/
emosional, lebih dari 1–2 kali per menit menurut sumber [T], blur dibuat
efek padahal brief melarang. Timing: potong di titik blur maksimum, arah dan
kecepatan dua sisi sama. Kesalahan: arah berbalik terasa menabrak; whoosh
tambahan melanggar brief audio. Resmi saja: hanya whip yang sudah ada di
footage resmi (`dari_footage: true`); tanpa SFX tambahan. Contoh: kamera
menyapu mengikuti terbang, blur, masuk shot polisi.

**`motivated_cut`** — pertanyaan untuk semua cut (lihat atas), bukan opsi
tersendiri; nama tetap diterima di log lama. Cut terjadi karena sesuatu di shot menuntutnya:
kepala menoleh, pintu menutup, benda menutupi frame, bunyi memanggil.
Use: default berpikir tiap sambungan; membuat cut tak terlihat. Not: motivasi
dikarang sesudahnya, gerakan kecil tak terbaca di layar ponsel. Timing: cut
di puncak motivasi atau tepat sesudahnya; benda menutup frame penuh ≥2 frame
bila jadi wipe alami [T]. Kesalahan: cut sebelum motivasi terbaca. Resmi saja:
motivasi dari aksi/bunyi resmi. Contoh: Providence menoleh ke suara sirene,
cut ke helikopter.

**`eyeline_match`** (baru) — tokoh melihat keluar frame, cut ke yang dilihat,
arah pandang dan sudut konsisten.
Use: menunjukkan sasaran tatapan, membangun geografi, reaksi sebab-akibat.
Not: arah pandang berlawanan dengan posisi objek, objek tak penting. Timing:
tahan tatapan cukup terbaca sebelum cut; kembali ke reaksi bila perlu.
Kesalahan: melanggar sumbu 180° sampai tokoh bertukar sisi. Resmi saja: pasangan
shot resmi; catat arah di alasan. Contoh: marmut menatap ke bawah, cut ke
jari polisi di pergelangan kaki.

**`action_match`** / cut on action (baru) — aksi mulai di shot A, selesai di
shot B, cut di tengah gerakan searah dan secepat.
Use: menyembunyikan ganti sudut, menjaga energi, menyambung dua potongan
resmi. Not: arah/kecepatan beda, aksi diulang dua kali, cut di diam. Timing:
potong di tengah gerakan; sumber menyarankan memangkas 2–3 frame shot masuk
agar gerak tak dobel [T]. Kesalahan: tangan sudah sampai lalu mengulang
gerakan. Resmi saja: dua sudut resmi; optical flow §3b memeriksa arah.
Contoh: tangan meraih di shot lebar, selesai mencengkeram di close-up.

**`sound_bridge`** — nama payung untuk J/L dan crossfade, bukan cek terpisah:
pre-lap/J, lag/L, ambience, musik resmi, sound match.
Use: mengikat dua adegan, bridge judul, flashback, cross-cutting. Not: suara
tak jelas milik adegan mana, jembatan beberapa detik membingungkan di klip
pendek. Timing: offset umum 6–48 frame (0,25–2 dtk) [T], batas klip kita
mengikuti §3d 0,1–1,0 dtk. Kesalahan: latar berlubang, dialog jembatan
tenggelam. Resmi saja: suara asli materi resmi digeser/dipudar, bukan
ditambah. Contoh: tawa marmut menyeberang dari hook ke judul film.

Memilih teknik tanpa alasan yang bisa diperiksa pada uji internal = hiasan; default tetap
clean cut (§4.1); teknik apa pun, termasuk J/L-cut, hanya bila masalahnya menuntut.

## 4. Transisi
1. **Default clean cut.** Kunci assembly tanpa transisi dulu. [06]
2. **Uji tanpa transisi**: bila clean cut sama baiknya, pakai clean cut. Hasilnya ditulis di `uji_tanpa`. [06, 29]
3. **Alasan sah**: kontinuitas, pindah tempat/waktu, sebab-akibat, reveal, emosi/sudut pandang, tanda ritme. "Biar keren" dan "menutup potongan jelek" tidak sah. Lebih dari 2–3 jenis transisi per klip = tinjau ulang. [06]
4. **Match cut** [07, opini editor]: beda pusat ≤2% lebar frame dan beda arah ≤15°. Bentuk, ukuran, dan kecepatan diperiksa dengan mata.
5. **Kecepatan** [08]: rasio gerak masuk÷keluar 0,8–1,25. **Tanpa speed ramp pada dialog atau lagu**; konflik arah tidak ditutup dengan ramp.
6. **Campaign film**: transisi hanya yang sudah ada di footage resmi. Setel `prohibitions.efek_tambahan: true`; fade, xfade, parallax, atau reveal dari render menjadi FAIL.

Cek: `sambungan`, `efek_tambahan`, `transisi_end_card` (§3c).

## 5. Subtitle dan sinyal
1. **Satu sinyal, satu ide** [24]: overlay tidak mengulang subtitle yang tampil bersamaan; maksimal satu kata kunci berwarna per kartu. Cek: `sinyal_tunggal`.
2. **Pemenggalan A/B**: jeda 0,30 dtk (A) lawan 0,60 dtk (B). `taste_check.py penggal --asr transkrip.json` mencetak jumlah kartu, kartu satu kata, dan kartu di bawah 1 dtk. Hasilnya **kandidat**; kartu dialog tetap disusun dari jeda yang didengar (lock #4). Catat pilihan di `ab_subtitle`.
3. **Rasio target (v0.21.0):** canvas mengikuti brief atau target market, bukan terkunci 9:16/16:9 — catat `rasio_target` {rasio, ukuran eksplisit bila ada, sumber brief|target_market, target, alasan} di brief dan decision log. Preset: 9:16=1080×1920 (TikTok/Reels/Shorts), 16:9=1920×1080 (YouTube), 1:1=1080×1080, 4:5=1080×1350 (feed), 3:4=1080×1440; rasio lain sah. Brief diam tanpa catatan target = default 9:16 + WARN `rasio`; hasil tak cocok rasio/ukuran brief = FAIL. Reframe sumber ke canvas target: blurpad/crop terencana, tidak melar, subjek dan teks penting tidak terpotong. **Ukur area aktif sumber dulu** (`cropdetect` beberapa frame): letterbox bawaan tidak boleh ikut ke output — crop dihitung dari area aktif, mis. sumber 1920×1080 dengan area aktif 1920×804 di y=138 menjadi crop 9:16 w=452 h=804 y=138, bukan w=608 h=1080 y=0 yang membawa bar hitam dan mengecilkan subjek [T, loop klip-4 ronde-1, terverifikasi cropdetect 6 frame]. Blurpad dari sumber ber-letterbox juga membawa bar itu dan subjeknya mengecil dua kali; bila geografi dua subjek harus terbaca, coba pan crop area aktif mengikuti subjek sebelum blurpad. Cek: `rasio`, `format`. Subjek wajib per shot dan vonis reframe kita: §7a.7(a).
4. **Area aman** mengikuti rasio target: preset `gabungan` atas 270, bawah 480, kanan 173, kiri 60 px pada 1080×1920, diskala proporsional ke canvas target (atas/bawah ×H/1920, kiri/kanan ×W/1080) [T]; nilai `area_aman` eksplisit = px canvas target. Ini angka terketat dari dua repo skill, **bukan dokumen resmi platform**. Nama `tiktok`, `instagram`, `youtube_shorts`, dan `facebook` memakai angka yang sama sampai dikalibrasi dengan tangkapan layar. Ganti lewat `area_aman` (nama preset atau objek). Cek: `area_aman`.
   - Lane subtitle bawaan kini `y: h-640` (di luar wilayah UI bawah preset gabungan), jadi produksi baru tidak mulai dengan WARN latar. `y: h-280` hanya gaya legacy build lama yang pernah diterima pemilik; bila dipakai sadar, WARN `area_aman` disengaja dan boleh diabaikan hanya dengan catatan gaya legacy/brief di decision log.
5. **Kontras** ≥4,5:1 antara warna teks dan latar nyata di file final. Garis tepi huruf tidak dihitung; kartu ASS tidak diperiksa. Cek: `kontras_teks`.

6. **Dua ASR berbeda / lirik lagu:** jangan pilih varian yang tak bermakna hanya karena satu ASR
   mengatakannya; varian yang bermakna dalam konteks boleh dipakai **sementara** dengan status PENDING
   telinga pemilik, bukan klaim verbatim. Lagu: lirik resmi atau konfirmasi pemilik sebelum final;
   bila ragu, kartu ditandai PENDING di review-sheet. Kartu tidak mulai >0,3 dtk sebelum kata
   pertamanya menurut ASR (kartu mendahului ucapan membocorkan dan mengacaukan sinkron).

## 6. Bunyi sumber dan hening
1. **Dengar tanpa gambar dulu** (radio edit). Bila cerita tidak terdengar, perbaiki susunan sebelum gambar. [15]
2. **Tiap hening ≥0,5 dtk punya jenis** [34]: `diegetik` (dunia cerita memang sunyi), `menarik_perhatian`, `sebelum_bunyi_penting`, `subjektif` (sudut pandang tokoh), `teredam`. Jenis yang sama dua kali berturut-turut = WARN. Lock #3 soal digital silence tetap berlaku. Cek: `hening_jenis`.
3. **Silent-cut test**: tonton tanpa musik. Bila potongan mendadak terasa mekanis, musiklah yang bekerja dan potongannya perlu diperbaiki. [34]
4. **J/L-cut adalah satu opsi teknik setara** (§3d): suara dan gambar dari materi resmi yang sama boleh dipisah bila masalahnya menuntut, termasuk untuk bridge judul dan transisi end card, kecuali brief campaign melarangnya. Tidak wajib dipakai.
5. **Brief ketat**: setel `prohibitions.audio_tambahan: true`. Item `music`, `sfx`, atau `vo` = FAIL. Berkas `source` yang tidak tampil sebagai gambar dan tidak ada di `footage.berkas_resmi` = WARN.
6. **Suara di sambungan tanpa lubang** [T] (v0.23.0). (a) Audio sumber yang
   menerus **tidak dipecah**: tulis satu item `audio.items`, walau gambarnya
   dipotong; fade-out lalu fade-in tanpa overlap menjatuhkan suara di tiap cut.
   (b) Sambungan rakitan (dua bagian sumber berbeda) memakai **overlap pendek**:
   perpanjang item keluar (atau majukan item masuk) ±0,1–0,2 dtk dengan
   fade-out/fade-in yang bertimpa; `render.py` sudah mendukungnya lewat `at`/`dur`.
   (c) Overlap tidak boleh membuat dua ucapan bertabrakan. Cek: `lubang_audio`
   (dip ≥20 dB, dari data `audio.items` dan waveform hasil; hening yang
   dideklarasikan di `hening` log/project atau `qc_exceptions` `lubang_audio`
   dikecualikan) berpasangan dengan `kata_tumpuk` (ASR `transkrip_qc`; tanpa ASR,
   overlap >0,5 dtk = dengar ulang). Keduanya hanya WARN. Data project tujuh klip
   uji memprediksi lubang di 21 dari 22 sambungan gambar; bahwa itu penyebab rasa
   awkward belum dibuktikan telinga pemilik. (d) Overlap pendek itu untuk ambience,
   bukan untuk menelan jeda antar kalimat: napas sambungan §7a.7(e).
   `peta_sambungan` juga WARN bila sumber meloncat ≥20 dtk tanpa
   `lompatan_alasan` di entri sambungan (kecuali satu item audio yang tidak
   mengikuti gambar baru menutup seluruh segmen itu: hanya gambarnya yang
   meloncat, suaranya tidak), atau tinggi crop berganti antar segmen.

## 7. QC taste dan retensi
1. **Lima cara menonton** (`uji_tonton`): normal, mute, audio-only, frame beku, contact sheet. `taste_check.py tonton` membuat salinan mute dan audio-only. [20, 37]
2. **Contact sheet penuh 1 fps termasuk end card** [T, review Sonnet ronde-2: lembar 36 tile untuk 38,5 dtk menyembunyikan payoff/end card]: `taste_check.py lembar` default penuh (maks 60 tile), `--n` eksplisit 12–60. Baca 10 detik, lalu ceritakan ulang klipnya. Lembar tidak menilai ritme atau bunyi, dan tidak membuktikan teks terbaca (lock #20). [20]
3. **Uji internal, bukan uji tonton dingin.** Lima cara menonton dilakukan agen dan/atau pemilik; tidak ada penonton asing/uji buta (keputusan pemilik). `penilai` diisi `agen` atau `user`; temuan dicatat apa adanya, bukan dikarang — `audio_only` yang hanya dinilai dari ASR/cek mesin ditulis begitu (bukan "lulus mendengar"), dan lima temuan tidak boleh teks templat nyaris identik.
4. **Peta bocor** [18, 26]:

| Kelas | Tanda | Perbaikan pertama |
|---|---|---|
| `kosong` | tidak ada info atau perubahan | potong |
| `berulang` | mengulang beat sebelumnya | sisakan yang terkuat |
| `membingungkan` | siapa/di mana/kenapa hilang | tambah konteks dari sumber atau ubah urutan |
| `datar` | tekanan sama terus | ubah urutan atau beri kontras |

   Rentang >4–5 dtk tanpa info baru adalah kandidat untuk **ditinjau**, bukan otomatis dipotong; tahanan dan hening yang disengaja bukan bocor. Satu titik, satu alat, lalu tonton ulang ±5 dtk di sekitarnya dan klip utuh. Data analitik di bawah 100 views atau 1–2 hari belum cukup.
5. **Gambar beku** ≥0,5 dtk yang bukan segmen still/freeze/color atau end card = WARN. Bila disengaja, deklarasikan di `qc_exceptions` (`check: frame_beku`, `from`, `to`, `reason`). Cek: `frame_beku`.
6. **Sebelum/sesudah**: satu tuas per putaran, dengan alasan. Cek: `log_taste`.
7. **Disposisi WARN wajib** [T, v0.23.4]: tiap WARN QC punya baris disposisi tertulis di review sheet
(id cek + diterima/diperbaiki/ditahan/PENDING + alasan dan detiknya); WARN tanpa disposisi bukan
"lulus bersyarat", melainkan belum dinilai. Periksa: `taste_check.py disposisi --qc qc.json
--review-sheet review-sheet.md` (WARN saja).
8. **Log lintas klip bukan templat** [T, v0.23.4]: skor_kanal kandidat ditolak, alasan, dan bukti manual
dinilai nyata per klip; pola identik antar klip (mis. H2/H3 sama di empat klip), `lompatan_alasan`
menyalin `alasan`/pembuka, dan bukti manual identik antar butir = WARN
`taste_check.py templat-lintas --log klip-1/decision-log.json --log klip-2/decision-log.json ...`
(+ `--manual` per klip bila ada). Skor kandidat terpilih yang kebetulan sama tidak ditandai.
9. **Rules pra-upload ditahan audit** [T, v0.23.4]: `campaign_rules_check.py --brief-audit
work/brief-audit.json`; butir audit PENDING/FAIL = vonis DITAHAN, jangan klaim lolos penuh selama
pertanyaan dengar/G-HUMAN terbuka (lock #11).

## 7a. Skor empat kanal sesudah render [T] (v0.24.0)
Dasar: pemilik merasa audio klip-1 ronde-4 loop Cloud Girl sudah pas tetapi visualnya tidak
(detik 22: marmut jatuh, latar hijau polos, subjek kecil dan blur); usul Sonnet
(`riset/skor-empat-kanal-sonnet-2026-12-28.md`, lokal) disetujui pemilik 28 Des 2026.
Pemisahan kanal saja belum cukup: skor visual satu klip tetap bisa menutupi kegagalan
0,7 dtk, persis seperti skor total. Jadi **visual divonis per segmen** dan **tidak ada
skor total**.

1. **Empat kanal, dinilai terpisah.** Kanal teks bernama `naskah` (bukan `text`; itu
   overlay di §2a). Urutan menilai: visual, audio, naskah, baru gabungan — supaya
   gambar tidak dinilai dari kata dan kata tidak dinilai dari gambar. Ini penilaian
   internal agen/pemilik, bukan uji tonton dingin (§7.3 tetap berlaku).

   | Kanal | Yang dinilai | Yang dikeluarkan |
   |---|---|---|
   | `naskah` | kata yang diucapkan/dinyanyikan: premis, sebab-akibat, payoff, berdiri sendiri | gambar, overlay, subtitle sebagai desain, end card, nada suara |
   | `audio` | kejelasan, identitas pembicara, sambungan, busur energi, masuk ke end card | gambar dan transkrip |
   | `visual` | per segmen: siapa terlihat, sedang apa, terbaca atau tidak | suara, transkrip, overlay, subtitle (logo/end card bawaan footage tetap ada) |
   | `gabungan` | hanya interaksinya: gambar cocok ucapan, timing cut, sinkron, teks terbaca, judul tersambung | mutu tiap kanal sendiri, supaya tidak dihukum dua kali |

   Visual butuh **render bersih** tanpa overlay dan subtitle; menutup lane teks dengan
   masker ikut membuang gambar. Audio yang tidak didengar penilai tidak diberi angka
   karangan: tulis `belum_dinilai` atau bersandar tertulis pada telinga pemilik/cek mesin.
2. **Skor dan gerbang.** Tiap kanal 0–100 dari empat butir @25; lolos bila **≥60 [T]
   dan tidak kena veto**. Ambang disamakan karena belum ada data untuk membedakan.
   **Tanpa total dan tanpa bobot antar kanal**; vonis klip mengikuti kanal terburuk dan
   laporan ditulis sebagai vektor, mis. `naskah 65 / audio lolos / visual TAHAN /
   gabungan TAHAN`. `belum_dinilai` tidak sama dengan lolos. Kanal boleh
   `tidak_berlaku` dengan alasan tertulis (mis. naskah pada klip lagu/lirik).
   Kanal tahan wajib `disposisi` tertulis (diperbaiki/diterima/ditahan + alasan).

   | Kanal | Empat butir | Veto [T] |
   |---|---|---|
   | naskah | premis, rantai sebab, payoff, berdiri sendiri | tidak ada payoff, rantai putus, atau (klip produk) klaim lebih kuat dari kutipan sumbernya (`naskah-produk.md` §1) |
   | audio | jelas, sambungan, energi, pembicara dikenali | kata terpotong/bertumpuk, lubang tak disengaja |
   | visual | subjek terbaca, ada peristiwa, sebab terlihat, tanpa ulangan | **segmen menerus ≥0,5 dtk yang tidak menyampaikan apa-apa** (di luar end card); atau (klip produk yang menunjukkan produk) tanpa segmen bukti input → hasil produk asli/reference resmi — generatif/ilustrasi berlabel bukan pengganti (`naskah-produk.md` §6) |
   | gabungan | gambar↔ucapan, timing, teks terbaca, judul dan payoff | gambar menyesatkan sebab-akibat, atau unsur wajib brief terpotong |
3. **Visual per segmen + tabel segmen gagal.** Lihat tiap shot tanpa suara pada frame
   penuh (contact sheet 1 fps melewatkan kegagalan 0,7 dtk klip-1). Tiap segmen gagal
   dicatat di review sheet §2d dan decision log `kanal.visual.segmen_gagal`
   (`dari`, `sampai`, `alasan`, `bukti_frame`). Contoh: klip-1 ronde-4 21,9–22,6 dtk,
   subjek hilang lalu langit polos — veto walau skor visualnya 60. Skor visual ≥60
   tidak menghapus veto; vonisnya tetap tahan.
4. **Mesin menandai kandidat, penilai memvonis.** Heuristik piksel tidak boleh FAIL dan
   tidak memvonis; ia hanya menunjuk detik yang wajib dilihat frame penuhnya.
   `segmen_visual` menandai: rentang entropi frame rendah/turun menerus ≥0,5 dtk (4 fps,
   entropi ternormalisasi ≤0,35 atau turun ≥0,15 di bawah median klip [T]; klip-1
   ronde-4 median 0,88 dan 22,0–22,5 dtk bernilai 0,71/0,53/0,71; blur saja
   tidak bisa dipakai karena langit kosong justru tajam), rentang sumber dipakai ulang
   (gambar sama tayang dua kali), dan shot sangat pendek (<0,5 dtk); end card dan
   segmen freeze/still/color dikecualikan dari entropi. Kandidat yang sesudah dilihat
   ternyata menyampaikan sesuatu dicatat di `kanal.visual.kandidat_dilihat`
   (`dari`, `sampai`, `putusan`, `bukti_frame`), bukan dibiarkan menggantung.
   Kanal lain: mesin menandai (dua ASR dan judul disebut untuk naskah; LUFS/true peak,
   `silencedetect`, `lubang_audio`, `kata_tumpuk`, lonjakan end card untuk audio;
   `peta_sambungan`, timing kartu, `celah_kartu`, area aman, kontras untuk gabungan),
   penilai yang memvonis rasa dan kecocokannya, dengan bukti tertulis per kanal.
5. **Catatan decision log** blok `kanal` (templat `templates/decision-log.example.json`):
   per kanal `penilai`, `sampel`, `butir`, `skor`, `vonis`, `bukti` (visual:
   `bukti_frame` + `segmen_gagal`/`kandidat_dilihat`), `disposisi` bila tahan.
   Cek mesin, semuanya **WARN**: `naskah_produk` (klip produk: field
   `klaim`/`bukti_produk`, veto klaim/bukti yang diabaikan vonis lolos,
   gaya belum dinilai/ditolak, hash bukti frame), `kanal_lengkap` (kanal belum dinilai, vonis tanpa
   bukti/frame, butir tidak berjumlah skor, skor <60 vonis lolos, tahan ≥60 tanpa
   veto/alasan, skor total), `kanal_gagal` (ada kanal tahan atau veto diabaikan;
   disposisi wajib), `segmen_visual` (kandidat mesin belum dilihat). FAIL mengikuti
   §8: ≥3 pasangan kontras per aturan + keputusan pemilik. Vonis TAHAN tetap menahan
   posting secara editorial tanpa menjadi FAIL mesin.
6. **Hubungan dengan §2a dan §3c: dilengkapi, bukan diganti.** Rubrik hook tiga kanal
   §2a tetap memilih kandidat pembuka (0–3 dtk) dan bukan sub-skor empat kanal;
   empat kanal memeriksa seluruh klip sesudah render, dan untuk 0–3 dtk cukup merujuk
   skor §2a, jangan dinilai ulang. Aturan Seen maksimal 15 bila subjek janji hilang
   adalah versi pembuka dari veto segmen visual. Enam aturan §3c tetap berlaku umum:
   premis/sebab/payoff dibaca di `naskah`, bridge judul/reaksi/napas end card di
   `gabungan`. Risiko yang dijaga: menilai karya sendiri (vonis wajib berbukti frame,
   penilai sebaiknya bukan konteks yang menyunting), skor templat (daftar segmen gagal
   lebih sulit ditemplatkan daripada angka), gaming visual close-up semua shot
   (merusak geografi cerita, tertangkap butir sebab terlihat), false positive langit/
   kabut/shot terbang jauh (kandidat dilihat, bukan otomatis gagal).

7. **Penerapan veto: reframe, reaksi, sebab dua arah, selisih sumber, napas sambungan, ritme potong [T] (v0.25.0; butir (e) v0.26.0; sebab dua arah + butir (f) v0.27.0).**
   Ini memperketat §3c.4, §3c.6, §5.3 dan veto §7a; bukan pola baru yang berdiri
   sendiri. Daftar ini **tidak lengkap**: semua aturan dan veto lain tetap berlaku.
   Pelanggaran memberi vonis **TAHAN posting** pada kanal terkait (editorial, bukan
   FAIL mesin). Hanya pemilik yang boleh menerimanya, tertulis. Butir tanpa bukti
   frame berstatus TIDAK TERVERIFIKASI, tidak sama dengan lolos. Keputusan pemilik
   tetap menang: J/L-cut opsi setara (§3d), rasio mengikuti brief/target market
   (§5.3), tanpa uji tonton dingin (§7.3).
   - **(a) Reframe (kanal visual).** Sebelum crop, catat per shot `subjek_wajib`
     dari **frame sumber penuh**: siapa atau apa yang melakukan aksi beat itu, dan
     sasarannya bila hubungan keduanya adalah informasinya. Periksa frame final di
     awal, tengah, akhir, dan puncak aksi; shot ber-pan diperiksa minimal 4 fps.
     TAHAN bila **reframe kita** membuat salah satu ini terjadi selama ≥0,5 dtk
     menerus, atau pada puncak aksi berapa pun lamanya: (1) wajah subjek wajib
     (atau bagian yang beraksi, untuk insert) terpotong tepi atau keluar frame;
     (2) dua subjek yang hubungannya adalah informasi tidak terlihat bersamaan,
     tanpa shot berurutan yang menjelaskannya; (3) subjek wajib terlalu kecil atau
     kabur untuk dikenali pada lebar tonton 360 px. Sah: potongan yang sudah ada
     di frame sumber; subjek sengaja masuk atau keluar sebagai aksinya; bagian
     tubuh yang tidak membawa informasi terpotong. Perbaikan: pan yang mengikuti
     posisi subjek, lalu blurpad, lalu ganti shot. Rasio tetap mengikuti brief.
   - **(b) Reaksi sesudah payoff (kanal gabungan).** Ukur dari frame pertama
     reaksi terbaca sampai frame terakhir sebelum cut atau fade ke end card
     (`kelengkapan.reaksi_payoff`: `tokoh`, `mulai`, `selesai`,
     `waktu_reaksi_terbaca`). Di bawah 0,3 dtk = TAHAN. Di 0,3 sampai di bawah
     1,0 dtk = WARN, wajib ditulis alasan (`alasan`) dan bukti bahwa emosinya
     sudah selesai (`bukti_emosi_selesai`: ekspresi mencapai puncak dan
     bertahan); tanpa itu TAHAN. Angka 1,0 [T] berasal dari satu contoh.
     Tambahan durasi harus berupa gerak reaksi asli, bukan loop atau shot lain
     tanpa reaksi; freeze mengikuti §3e. Napas end card §3c.3 dan batas durasi
     brief tetap berlaku. Bila materi tidak cukup, tulis detik sumber yang
     tersedia; pilih payoff atau shot lain, atau TAHAN. Sah: reaksi menyatu
     dengan payoff (ukur dari puncak payoff), atau `tidak_berlaku_alasan`.
     Angka reaksi hanya di butir ini; §3c.6 dan §3e `cutaway_reaksi` merujuk ke
     sini.
   - **(c) Sebab-akibat (kanal gabungan).** Susun dari menonton render per shot,
     bukan dari rencana. Tiap perubahan keadaan yang dibutuhkan untuk mengikuti
     cerita (jatuh, muncul, pindah tempat, tertangkap, reaksi) dicatat di
     `rantai_sebab`: akibat dan detiknya, sebab dan detiknya, `terlihat` atau
     `terdengar`, serta berkas frame. TAHAN bila sebabnya tidak ada di klip;
     hanya disimpulkan; kejadian fisik yang sebabnya cuma disebut overlay;
     terlalu singkat untuk terbaca; atau urutan dan sumbernya mengubah hubungan
     sebab di materi asli. Sah: sebab berupa ucapan atau bunyi yang jelas, J-cut,
     serta cold open atau pertanyaan sengaja yang **dibayar di klip** (catat detik
     bayarnya). Entri yang tidak menyebut kejadian konkret, atau berbunyi sama
     antar sambungan, dihitung kosong (cek WARN `sebab_akibat`: teks berulang
     sesudah angka dibuang, atau frasa templat generik, dihitung kosong).
     **Dua arah [T, v0.27.0]:** selain bertanya ke belakang (akibat ini sebabnya
     apa), periksa ke depan — cacatnya *perintah tanpa eksekusi terlihat*
     (ketidakselarasan ucapan–aksi). **Pemicu:** ucapan yang membuat penonton
     menunggu perubahan fisik tertentu sekarang: perintah aksi ("go", "jump"),
     janji aksi konkret, penunjuk ("look", "now"). Basa-basi, kiasan, lirik,
     kisah lampau, seruan tanpa aksi spesifik bukan pemicu (alasan dicatat bila
     dikecualikan). **Wajib tampak:** subjek yang diperintah/berjanji (atau objek
     yang ditunjuk) mulai melakukan aksi itu; aksi tokoh lain bukan bayaran,
     ucapan pemicu bukan bukti eksekusi, keadaan sesudahnya bukan momen mulai.
     **Jendela [T, satu contoh]:** aksi mulai paling awal 0,2 dtk sebelum kata
     kunci mulai dan paling lambat 1,0 dtk sesudah kata kunci selesai, terbaca
     ≥0,5 dtk menerus pada lebar 360 px; gerak kamera/pan crop bukan aksi.
     **Bukti** di entri `rantai_sebab`: `pemicu` {kata, mulai, selesai dari dua
     ASR terpetakan}, `subjek`, `aksi_mulai_dtk`, frame sebelum/sesudah, strip
     ≥4 fps −0,5 s/d +1,5 dtk. TAHAN bila aksi tidak ada, di luar jendela, atau
     subjek salah; tanpa bukti frame TIDAK TERVERIFIKASI. **Sah** tercatat detik
     + bukti: ditolak/diabaikan (reaksi sasaran dalam jendela); ditunda sebagai
     cerita (ragu/persiapan dalam jendela lalu momen mulai aksi tampil di klip);
     di luar frame (bunyi khas DAN reaksi yang melihatnya dalam jendela); cold
     open/cliffhanger dibayar di klip. Memperbaiki napas (e) tidak boleh
     menggeser/membuang eksekusi: keduanya wajib, tiap perubahan sambungan
     diukur ulang untuk dua-duanya; bertabrakan = ganti titik potong/materi,
     tetap tidak bisa = TAHAN tanya pemilik. Mesin WARN `perintah_aksi` hanya
     mengukur entri pemicu dan jendelanya, bukan membuktikan aksi.
     **Proses, bukan keadaan; tidak boleh mundur [T, v0.28.0, satu contoh].**
     Dasar: pemilik atas klip-4 revisi aksi — "proses polisi memegang kaki
     Providence lalu digigit" hilang lagi sesudah shot tangkapan 0,72 dtk
     dibuang demi ritme (f), dan bukti frame yang diklaim hanya menunjukkan
     keadaan sesudahnya tanpa tangan. Pengetatan butir ini, bukan pola baru:
     (1) **Inventaris dibekukan sebelum mengubah `project.json`**: daftar beat
     rantai payoff (perubahan fisik yang bila dicabut membuat payoff tak
     terjelaskan; satu beat = satu pelaku, satu aksi, satu sasaran) dari
     gabungan `rantai_sebab` **semua versi sebelumnya** + keluhan pemilik
     verbatim + contoh gagal tercatat; versi pertama dari frame sumber sebelum
     render. Tiap entri `inventaris_beat`: `id`, `pelaku`, `aksi`, `sasaran`,
     `kontak`, `sumber` {berkas, dari, sampai}, `rentang_final` [dari, sampai],
     `bukti_detik`, `bukti_strip` (beat kontak), `status_uji_mundur`.
     Menghapus/mengubah entri butuh alasan tertulis + persetujuan pemilik;
     entri lama tidak boleh hilang diam-diam. (2) **Beat kontak**
     (menangkap/menyentuh/memukul/menggigit) wajib tampak **sebelum** (kontak
     belum selesai, ≥0,2 dtk [T]), **perubahan**, dan **hasil** (≥0,5 dtk [T])
     dalam satu shot atau gerak yang diteruskan, terbaca lebar 360 px;
     buktinya strip ≥8 fps dari render final, mulai 0,5 dtk sebelum sampai
     0,5 dtk sesudah kontak, dan strip itu **diperiksa visual** — satu frame
     hanya membuktikan keadaan, bukan proses. (3) **Shot pembawa satu-satunya**
     sebuah beat tidak boleh dibuang/dipotong demi ritme (f) atau durasi:
     perpanjang gerak sumber asli dulu, lalu terima WARN ritme dengan bukti;
     penggantian hanya sah bila strip pengganti, dibuat **sebelum** membuang,
     menunjukkan pelaku, aksi, sasaran yang sama lengkap perubahannya.
     Perlindungan hanya rantai payoff — kilatan/langit kosong/duplikat tetap
     boleh dibuang; durasi membengkak dipotong dari luar rantai dulu, batas
     brief tetap menang. (4) **Uji mundur tiap revisi**: per beat, strip versi
     baru disandingkan dengan versi **terbaik yang pernah ada** (bukan hanya
     terakhir); status `utuh`/`berkurang`/`hilang`/`diganti`, vonis penilai
     bukan konteks penyunting, keputusan akhir pemilik. (5) **Vonis**:
     hilang, berkurang, atau bukti tidak menunjukkan klaimnya = **TAHAN**;
     utuh tetapi pendek = WARN. Pengecualian sempit tercatat: (a) elipsis
     transit/pengulangan asal awal dan hasil tetap terbaca; (b) awal aksi
     memang tidak ada di materi, rentang pencarian dicatat, = WARN; (c) payoff
     diganti utuh dengan persetujuan tertulis pemilik; (d) shot redundan asal
     shot tersisa sendirian lolos butir (2). Hanya pemilik menerima
     pelanggaran tertulis; agen tidak menerima pelanggarannya sendiri.
     Bertabrakan: brief/lock > sebab dua arah + aksi tuntas + §3c.5 termasuk
     proses beat > napas (e) + reaksi (b) > ritme (f) > klip pendek; bila
     (b)/(e) mendesak sampai beat harus hilang = TAHAN, tanya pemilik. Mesin
     WARN `payoff_utuh` hanya mengukur cakupan rentang `sumber` beat di
     `segments`, `bukti_detik` di dalam `rentang_final`, kelengkapan entri/
     status/strip tercatat — mesin **tidak** membuktikan ada kontak, tangan,
     atau keterbacaan; itu vonis mata atas strip.
   - **(d) Suara dan gambar.** Selisih sumber >1,0 dtk di bawah dialog atau
     teriakan yang merujuk kejadian wajib dicatat rentangnya di `selisih_sumber`
     decision log (`rentang`, `selisih_dtk`, `alasan` mengapa ucapan itu tetap
     milik adegan yang tampak). Tanpa itu TAHAN; mesin memberi WARN
     `peta_sambungan`, termasuk montase/insert audio menerus (§3d). Catatan
     teknik insert/montase hanya sah bila rentangnya menutup segmen yang
     berselisih dan alasannya tertulis; label teknik saja tidak membungkam.
     J/L-cut sah yang tercatat (offset dalam batas §3d, rentang cocok data)
     tidak ikut ditahan butir ini.

   - **(e) Napas sambungan antar kalimat (kanal audio/gabungan) [T, v0.26.0].**
     Dasar: pemilik atas klip-4 revisi verdict — "I need to do first" langsung
     disusul "Right, fellas, go" tanpa napas; terukur jeda **−0,20 dtk** (kalimat
     masuk mulai sebelum kalimat keluar selesai). Ini memperketat §3.5 (jangan
     menyambung dua ucapan sehingga maknanya berubah), §6.6 sambungan suara, dan
     veto audio §7a; bukan pola baru. Berlaku untuk tiap sambungan yang **kita
     buat** antara dua kalimat/ucapan yang sumbernya tidak menerus (berkas beda,
     atau lompatan di berkas yang sama) — label montase, insert, J/L-cut, atau
     crossfade tidak mengecualikan. Jeda alami di dalam sumber menerus bukan
     sambungan kita dan tidak diatur butir ini.
     **Ukuran:** jeda = awal kata pertama kalimat masuk − akhir kata terakhir
     kalimat keluar, diukur dari waveform hasil render atau timestamp kata dua
     ASR yang dipetakan lewat `audio.items`. Kartu subtitle, catatan log, dan
     lama crossfade **bukan** bukti napas; crossfade yang menelan akhir kata
     keluar atau awal kata masuk adalah cacat, bukan napas. **TAHAN** bila jeda
     **<0,30 dtk [T, satu contoh]** — termasuk jeda negatif (ucapan bertumpuk) —
     kecuali salah satu jalan sah ini terbukti di render: (1) **napas/reaksi
     asli** ≥0,30 dtk tanpa ucapan dari kedua sisi, gambar reaksi/ambience
     sumber asli yang meneruskan adegan (bukan freeze, loop, layar hitam,
     bidang kosong, atau shot tokoh lain yang tidak bereaksi); (2) **L-cut
     reaksi**: gambar sudah berganti ke pendengar/reaksi ≥0,30 dtk sebelum
     kalimat masuk mulai, kalimat keluar selesai utuh di atas gambar itu, dan
     ucapan tidak bertumpuk. J-cut saja tidak memenuhi butir ini bila jeda
     ucapannya tetap <0,30 dtk.
     **Pengecualian sempit, dicatat per sambungan** (`sambungan[].napas`:
     `jeda_dtk` terukur + `jalan`: `napas`/`reaksi`/`l_cut_reaksi`/
     `pengecualian` + alasan konkret): interupsi yang memang ceritanya (tokoh
     masuk memotong, dan reaksi tokoh yang dipotong terlihat); pembicara yang
     sama meneruskan kalimat yang sama melewati cutaway (bukan dua kalimat);
     frasa lagu/chant yang menerus menurut §3.6. Alasan generik "pace",
     "durasi", atau "sudah biasa di trailer" bukan pengecualian; agen tidak
     menerima pelanggarannya sendiri, hanya pemilik tertulis (§7a.7 pembuka).
     **Celah yang ditutup:** memanjangkan jeda dengan freeze/loop/hening buatan,
     musik/SFX tambahan pengisi (juga tunduk larangan brief), memperlambat
     ucapan, memotong ekor kata keluar atau awal kata masuk supaya jeda tampak
     cukup, mengklaim jeda dari timing kartu, dan reaksi dari adegan/tokoh yang
     salah. Jeda yang terlalu panjang dinilai bocor `datar` (§7), bukan butir ini.
     Mesin: cek WARN `napas_sambungan` memetakan kata dua ASR lewat
     `audio.items` dan menandai jeda <0,30 dtk yang disepakati dua ASR tanpa
     L-cut reaksi sah; sambungan tanpa dua ASR terpetakan disebut tidak
     diperiksa, bukan lolos. Vonis TAHAN tetap editorial, bukan FAIL mesin (§8).
   - **(f) Ritme potong terbaca [T, v0.27.0].** Dasar: pemilik atas klip-4
     revisi napas — potongan visual terasa "potong 1 detik"; shot sebenarnya
     (termasuk cut bawaan sumber) ada kilatan 0,05 dtk, polisi wingsuit 0,66,
     marmut 0,72, ASL zona padat 1,27. Pengetatan §3.3, §7a.4, §7a.7(c); §9
     tetap kalibrasi, bukan gerbang. **Shot** = rentang antara dua pergantian
     gambar terlihat di render: cut kita DAN cut bawaan sumber di dalam segmen,
     termasuk loncatan crop; segmen bersebelahan yang sumber+framingnya menerus
     satu shot; end card tidak dihitung. Durasi segmen project bukan durasi shot.
     1. Shot <0,25 dtk [T]: TAHAN, kecuali kilatan disengaja tertulis.
     2. Shot 0,25–<1,0 dtk membawa subjek/tempat/keadaan baru: WARN, tulis
        informasinya + bukti frame awal/tengah/akhir; TAHAN bila tidak terbaca
        pada lebar 360 px.
     3. Aksi tuntas: hasil/keadaan akhir terlihat di shot itu atau geraknya
        diteruskan shot berikut; sumber masih melanjutkan aksi dan kita
        memotong sebelum hasilnya terlihat = TAHAN (per aksi, walau shot panjang).
     4. Dua+ shot berurutan kena butir 2 dinilai satu gugus: TAHAN bila
        urutannya tidak bisa diceritakan ulang sekali putar tanpa suara.
     5. Perbaikan berurutan: tambah gerak sumber asli, buang shot tak menambah
        apa-apa, ganti shot. Shot pembawa satu-satunya beat rantai payoff tidak
        boleh dibuang/dipotong demi ritme ini — perpanjang gerak sumber dulu,
        lalu terima WARN (§7a.7(c) proses beat kontak). Freeze, loop, perlambatan, bidang kosong, pan
        lambat bukan penahan. Tidak ada target ASL; klip membengkak dinilai
        bocor `datar`.
     Sah tetap terbaca: montase dideklarasikan sebelum render (rentang+alasan),
     insert subjek sudah dikenal, reaksi tokoh dikenal, smash cut; reaksi
     payoff tetap butir (b). Prioritas bertabrakan: brief/lock > sebab-akibat
     dua arah + aksi tuntas + §3c.5 > napas (e) + reaksi (b) > ritme (f) >
     keinginan klip pendek. Mesin WARN `ritme_shot` membaca daftar shot
     tercatat `ritme_shot.shot` (dari `shots_detect` per sumber diiriskan ke
     rentang segmen, digabung yang menerus; deteksi render pemeriksa silang)
     dan menandai <0,25, <1,0, deret berurutan <1,0, ASL/median; tanpa daftar
     shot disebut tidak diperiksa, bukan lolos. Keterbacaan dan ketuntasan
     tetap vonis mata.

## 8. Kapan sebuah aturan boleh FAIL
- **Sekarang FAIL**: hanya `audio_tambahan` dan `efek_tambahan`, dan hanya bila brief menyatakannya `true`.
- **Aturan taste** boleh **diusulkan** naik bila (a) ada ≥3 `pasangan_kontras` diterima/ditolak yang berbeda satu hal, dinilai manusia, dan (b) kontrol positif tetap lolos. Laporan menulis "boleh DIUSULKAN"; keputusannya milik pemilik, disertai tes regresi baru. Tidak ada kenaikan otomatis.

## 9. Ukur referensi (kalibrasi pacing, bukan gerbang) [27]
`taste_check.py ukur --ref a.mp4 --ref b.mp4 [--format-lain c.mp4] [--klip draft.mp4]` menghitung ASL, median, shot terpanjang, persen shot <1 dtk, dan median per babak.
- Butuh ≥2 referensi berbeda yang **seformat**; kurang dari itu hasilnya "BELUM SAH".
- `--format-lain` menguji apakah pola itu khas format tersebut atau umum saja.
- Deteksi shot otomatis bisa melewatkan dissolve dan menghitung kilatan. Verifikasi dengan mata.
- Klip di luar rentang adalah bahan tanya, bukan cacat.

## 10. Per kasus
| Kasus | Yang ditekankan | Yang tidak dipakai |
|---|---|---|
| K1 trailer | §2 penuh; §3c enam aturan kelengkapan; teknik opsi setara §3d/§3e dipilih per masalah; brief ketat §4.6 dan §6.5 | musik/SFX/efek tambahan |
| K2 statis | rantai pertanyaan, alasan tiap xfade, satu sinyal | arah gerak shot (tidak ada gerak sumber) |
| K3 panjang | mulai di klaim, `potong_kata`, peta bocor | drop/payoff ala launch |
| K4 dialog | `makna_utuh`, reaksi sesudah pikiran mendarat | cut di tiap ganti pembicara |
| K5 gameplay | `gerak_frame0`, mute test, contact sheet | menambal momen tak terbaca dengan kartu |
| K6 angka | angka = satu-satunya sinyal saat tampil | – |
| K7 brand/UGC | match cut produk, larangan brief | klaim yang tidak ada di brief |
| K8 revisi | satu tuas, `sebelum_sesudah`, `pasangan_kontras` | mengubah banyak hal sekaligus |
| K9 YouTube | alat §9 dan §7.2 saja; decision log tidak diminta | hook dan naskah (milik script-forge) |

## 11. Rujukan
Nomor dalam kurung siku = skill di repo `beegnyc-editing-taste`: 01 power-of-simple-editing, 02 only-5-editing-secrets, 04 know-when-to-cut, 05 launch-videos-beats-not-cuts, 06 transisi bertujuan, 07 match cut, 08 flow/speed ramp, 15 radio edit, 17 payoff dan drop, 18 peta titik bosan, 20 video breakdown, 24 beban kognitif/signaling, 26 forensik retensi, 27 ukur referensi, 28 performance multicam, 29 shoot-to-edit continuity, 31 dialogue integrity, 34 silence/ambience, 37 taste model. Beberapa berstatus "hati-hati" di registry repo itu.
Rubrik tiga kanal §2a: metode ditulis ulang dari short-form-clip-system (MIT, hook score berbobot + kalibrasi), instagram-tiktok-agent-skill (MIT, Said/Seen/Text + penyelarasan), unslop psychology (lisensi tak terlihat, curiosity gap/arousal), trimer-clip highlight-scanner (lisensi tak terlihat, sinyal tawa/emosi/scene); atribusi `THIRD_PARTY_LICENSES.md` #37–#40. Katalog teknik §3d/§3e diperdalam v0.20.0 dari artikel web (Nolan Labs, Valmera, AxiomStory, Grain Photo, EditAtlas, Domer, Nikon Europe, MovieLang, FlashBoards, SceneOS; URL dan status lisensi di `THIRD_PARTY_LICENSES.md` #45–#54), ditulis ulang, angka [T]. Jeda 0,30 dan area aman: `claude-shorts-skills`; jeda 0,60, area aman, dan kontras 4,5:1: `reel-skills`. Atribusi: `THIRD_PARTY_LICENSES.md` #34–#36.

## 12. Batas yang diketahui
- Mesin memeriksa bahwa keputusan **tercatat dan konsisten**, bukan bahwa keputusan itu bagus. Koordinat mata, skor, dan alasan diisi manusia atau agen dan bisa salah.
- `potong_kata` butuh waktu per kata dari dua ASR (`transkrip_qc`); tanpa itu hasilnya WARN "TIDAK DIPERIKSA".
- `kontras_teks` mengambil sampel dua saat per kartu (maks 30 kartu).
- §3c lahir dari empat klip yang dinilai pemilik kurang; belum ada klip lolos yang membuktikan enam aturan itu cukup, dan ambang napas 0,25 dtk dan ambang reaksi §7a.7(b) adalah usulan [T].
- §7a skor empat kanal: ambang 60, veto visual 0,5 dtk, dan ambang entropi kandidat adalah usulan [T] dari satu contoh klip-1 ronde-4; belum ada pasangan kontras (mis. ganti gambar saja 21,9–22,6 dtk, audio tetap) yang membuktikan ambangnya, dan contoh Sonnet tidak mendengar audio serta menilai frame/transkrip sekaligus (tidak buta antar kanal).
