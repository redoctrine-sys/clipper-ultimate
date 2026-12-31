# Naskah Produk — saduran script-forge + beegnyc untuk klip campaign produk [T]

Hierarki: perintah pemilik > gerbang mesin > brief tertulis > dokumen; brief tidak pernah mengalahkan izin/rate limit/stop-on-warning/owner-skip Meta.

> **Status [T] v0.30.0 (28 Des 2026; v0.29.0 saduran awal, diperketat review Sonnet `riset/review-naskah-produk-sonnet-2026-12-28.md` lokal), belum divalidasi produksi.** Perintah
> pemilik: sadur (copy lalu modifikasi) script-forge dari repo pemilik
> `redoctrine-sys/atlas-chronicle-v2` (`skill/01-script/script-forge/`) untuk
> naskah klip campaign produk, dan cek `redoctrine-sys/beegnyc-editing-taste`
> untuk editing short film/produk yang berkaitan. Yang disadur di bawah ini
> ditulis ulang untuk klip produk pendek; tidak ada teks sumber disalin utuh.
> VO/TTS buatan sendiri **tidak masalah menurut pemilik (28 Des 2026)** —
> yang dinilai naskah dan bukti produknya, bukan asal suaranya.
> **Urutan menang bila bertabrakan:** brief campaign + keputusan pemilik >
> lock SKILL.md > `editing-hook-cut-transisi.md` > `naskah-hook.md` >
> dokumen ini. Dokumen ini melengkapi, bukan menggantikan; duplikasi
> (uji taruhan, payoff, satu gagasan, baca keras, tiga kandidat) dirujuk
> ke aturan asalnya, tidak ditulis ulang sebagai gerbang kedua.

## 0. Kapan dipakai, kapan tidak

Pakai bila klip campaign **menjual/menunjukkan produk atau aplikasi** dan
naskahnya kita tulis sendiri (VO/TTS, overlay, caption): aplikasi, SaaS,
produk fisik, jasa. Kasus asal biasanya K7 (footage brand/UGC) atau K2
(materi statis) di bawah lapisan campaign.

Tidak dipakai untuk: klip film/trailer (dialog resmi, K1 — naskah bukan
milik kita), klip yang brief-nya melarang VO/teks tambahan, atau campaign
yang mewajibkan footage resmi tanpa tambahan. Di situ dokumen ini hanya
boleh dipakai menilai, bukan menambah kata.

## 1. Tabel baris klaim sebelum prosa (script-forge)

Istilahnya **baris klaim**, bukan "kartu" — kata kartu sudah berarti kartu
subtitle (lock #4/#5). Sebelum menulis satu baris pun, buat tabel:

| Baris VO/overlay/caption | Kutipan sumber verbatim | Status |
|---|---|---|
| (satu baris = satu baris klaim) | (teks sumber persis, bukan parafrase) | lihat di bawah |

| Status | Arti untuk produk |
|---|---|
| `PASS` | **Fitur** dari brief/situs resmi produk, dibaca hari produksi; boleh diucapkan apa adanya sebatas kutipannya |
| `PASS-satu-sumber` | **Klaim kinerja, hasil, atau superlatif** (termasuk dari situs resmi — itu klaim vendor satu sumber); bahasa dijauhkan ("menurut…", "diklaim…") atau diturunkan jadi demonstrasi |
| `NON-FACT` | Jembatan, pertanyaan, punch **tanpa klaim baru dan tanpa menyiratkan kemampuan produk**; adegan yang menyiratkan kemampuan adalah klaim, wajib baris klaim sendiri |
| `UNVERIFIED` | Belum terbaca (requirement terkunci join, reference belum dibuka); **tidak boleh masuk naskah** sampai terbaca |

Aturan kerasnya:

1. **Klaim tidak boleh lebih kuat dari kutipan sumbernya — veto kanal
   naskah §7a.** Presisi tidak naik dari sumber ke VO/overlay/caption:
   "up to four" tetap "up to four", "about" tetap "about", "is all it
   asks for" dilarang bila sumber/beat berikutnya meminta hal lain juga;
   harga/syarat/gerbang (followers, umur akun, wilayah) tidak dihilangkan
   diam-diam bila menentukan. Skor naskah ≥60 tidak menghapus veto ini.
2. **Satu baris VO = satu baris klaim** di decision log `klaim[]`
   (`baris_vo`, `kutipan_sumber`, `status`, `lebih_kuat_dari_sumber`).
   Baris tanpa baris klaim = baris karangan; hapus atau jadikan NON-FACT
   yang tidak menyiratkan kemampuan dan dibayar visual.
3. **Adegan karangan bukan bukti, dan bisa jadi klaim terselubung.**
   "She almost bought the dress. Then she saw it on herself" menyiratkan
   produk bisa mencoba gaun tertentu yang sedang dipertimbangkan dan
   terbaca testimoni — itu klaim baru, bukan jembatan (pelajaran Stylit,
   28 Des 2026). Sah hanya bila kutipan sumber mendukung kemampuan itu
   DAN visualnya memperlihatkan adegan itu dengan produk asli.
4. Requirement/reference yang terkunci di balik join = `UNVERIFIED`.
   Produksi sebelum join boleh jalan sebagai draf, tetapi vonisnya
   **ditahan** dan wajib audit ulang sesudah requirement terbaca; jangan
   klaim lolos brief dari ringkasan papan saja (pelajaran ReelFlow:
   gerbang 30 hari + 1.000 followers tidak terlihat di ringkasan).

## 2. Pola kalimat produk (script-forge, dimodifikasi)

Pola asal script-forge: jembatan dikenal → siapa → taruhan → pemicu
manusia → keputusan → peristiwa → akibat → ironi. Untuk produk:

> **masalah penonton → siapa → harga/taruhan → pemicu → tindakan di
> produk → hasil terlihat → twist/punch satu kalimat.**

- **Siapa** = orang dengan masalah, bukan "you" generik yang memegang
  semua kata kerja. Subjek memegang kata kerja utama di baris pertama
  adegan baru; kata ganti hanya bila pemiliknya unik dan sudah dinamai.
- **Taruhan** dinyatakan, tidak dikarang: uang, waktu, malu, kesempatan
  hilang — hanya yang ada baris klaimnya atau yang memang dialami penonton.
  Uji taruhan `naskah-hook.md` §2 tetap berlaku: bila tokoh bisa diam
  saja tanpa konsekuensi, hook lemah.
- **Motif keputusan dinyatakan.** Kenapa dia membuka aplikasi sekarang,
  bukan nanti. Motif hilang diam-diam = cacat.
- **Ironi dari dua fakta berdampingan, bukan dijelaskan narator.**
  Punch satu kalimat sesudah adegan; objek konkret, bukan kesimpulan
  ("almost bought it / saw it on herself", bukan "jadi lebih percaya
  diri").

## 3. Janji ditanam, janji dibayar (script-forge)

- Hook adalah janji. Tiap janji hook dicek terhadap beat yang
  membayarnya di dalam klip yang sama; aktor tidak bergeser, presisi
  tidak naik. Janji yang tidak dibayar adegan apa pun ("no fitting
  room" tanpa adegan fitting) = hapus janjinya atau tambah adegannya.
- Tokoh/elemen/fitur yang tidak akan dibayar **tidak dinamai**. Fitur
  kedua yang disebut sambil lalu adalah video kedua (uji fitur-kedua
  beegnyc case 01), bukan beat tambahan.
- **Uji tukar judul/hook:** ganti nama produk dengan produk sebanding;
  bila hook/judul tetap berlaku persis, hook itu generik — tulis ulang
  dari fakta khas produk ini. Judul dibayar isi.

## 4. Daftar fitur adalah blok penjelasan (script-forge + beegnyc)

Blok penjelasan tanpa adegan dipotong atau dijadikan adegan. Daftar
fitur brosur ("pick the occasion, the vibe, the budget" berurutan tanpa
taruhan) adalah bentuk paling umum di klip produk dan cacatnya:

1. Tiap fitur yang dipertahankan jadi **satu tindakan terlihat** dengan
   perubahan keadaan: keadaan awal → satu aksi → perubahan terlihat →
   makna → jembatan (sub-beat demo, beegnyc case 01).
2. **Tiap segmen pendek membawa satu baris taruhan** (audit taruhan
   script-forge); baris prosedural tidak berurutan lebih dari dua. Baris
   ketiga harus taruhan, hasil, atau punch. Peristiwa tidak diucapkan dua
   kali (VO mengulang yang sudah terlihat tanpa info baru), dan akibat
   tidak tampil tanpa aktor yang menyebabkannya.
3. **Sebab berurutan, tidak terbalik:** input dulu, baru hasil. Memilih
   opsi sebelum foto diupload, hasil tampil sebelum aksi, payoff bocor
   sebelum pertanyaan dibuka = cacat sebab terbalik.
4. Satu pesan, satu pembeli, satu tindakan yang diminta. Bila butuh dua
   kalimat untuk menjelaskan pesannya, klip kelebihan muatan — potong
   pesan, bukan tambah durasi.

## 5. Beat produk: hasil dulu, bukti, CTA (beegnyc case 01/02/11)

Struktur bawaan klip produk pendek (angka = titik mulai [T], bukan
gerbang; brief menang):

1. **0–3 dtk: hasil akhir atau masalah, terbaca bisu.** Tiga tipe pembuka
   sah — *name-it* (nama + proposisi diucapkan/overlay sambil produk
   beraksi), *show-problem*, *show-result* frame 0 — dan lock #34 tetap
   berlaku: tulis tiga kandidat berbeda lalu pilih terkuat, bukan pilih
   satu tipe lalu selesai. **Keputusan tabrakan:** K7 "jangan buka dengan
   logo/brand" (`naskah-hook.md` §7) dan lock #34 (larangan logo/kartu
   judul) menang atas *name-it*/brand frame 0; membuka dengan logo, kartu
   judul, atau brand diam hanya sah bila brief eksplisit memintanya. Proof yang
   bisa ditunjuk ditampilkan **sebelum** penjelasan; proof yang tidak
   bisa ditunjuk diganti demonstrasi mekanisme, bukan klaim lebih keras.
2. **Konteks + pain lama** satu kalimat (siapa + taruhan, §2).
3. **Demo sub-beat:** satu aksi per sub-beat, layar ramai di-crop ke satu
   kontrol, kursor/tangan = subjek. Lima klik dalam satu shot = pecah.
4. **Proof moment:** input → perubahan → hasil, maksimal tiga; proof
   keempat mendorong durasi lewat dan biasanya fitur kedua (§3).
   Beat bukti dibuat layak disimpan/di-screenshot: terbaca, ditahan.
5. **CTA satu tindakan, diucapkan + ditampilkan,** dan CTA adalah punch
   terakhir (§7), bukan tempelan sesudah punch.
6. **Payoff/hold:** hasil ditahan cukup lama untuk terasa (reaksi payoff
   §7a.7(b) `editing-hook-cut-transisi.md` tetap berlaku), lalu selesai.
   Tidak ada baris sesudah punch.

Dua mode tempo, pilih dari pesan, jangan campur (beegnyc case 01):
**tenang** (shot pertama panjang, tanpa VO, aksen bunyi di reveal;
radio edit §7 dibaca dari urutan overlay/caption) atau
**cepat** (sub-beat rapat, VO penguat). Pace/cut-rate tidak dioptimasi
demi views; yang dirancang laju informasinya — tiap beat membawa info,
pertanyaan, atau jawaban baru (case 11).

Objektif menentukan urutan brand (case 02) **di bawah keputusan tabrakan
di atas**: awareness = nama/proposisi frame 0 sambil produk beraksi
(bukan logo diam, kecuali brief meminta); consideration = hero produk +
cara kerja; action = konteks dulu baru ask; feed-native = orang nyata
dulu, branding menyatu cerita. Bila brief tidak menyebut objektif, catat
pilihan + alasannya di decision log.

## 6. Bukti produk dan visual generatif/buatan sendiri (pelajaran Stylit)

Ini bagian yang paling sering gagal dan tidak tertangkap QC keterbacaan.
**Tidak ada jalan "atau berlabel":** label jujur tidak menggantikan bukti.

1. **Klip yang menunjukkan produk wajib punya minimal satu segmen
   input → hasil dari produk asli atau reference resmi brief, dengan
   detiknya tercatat** di decision log `bukti_produk.segmen[]`
   (`dari`, `sampai`, `jenis`, `input_hasil`). Tanpa segmen itu vonisnya
   **TAHAN — veto kanal visual §7a** (skor visual ≥60 tidak menghapusnya),
   kecuali brief eksplisit mengizinkan ilustrasi sebagai pengganti demo
   atau pemilik menerima tertulis (`bukti_produk.pengecualian`).
   Urutan pilihan visual: (a) rekam aplikasi/produk asli apa adanya —
   input terlihat, aksi, hasil berubah; merekam halaman promosi situs
   tanpa input → hasil **bukan** bukti; (b) footage/reference resmi dari
   brief yang memperlihatkan input → hasil; (c) image/video generatif
   berlabel hanya **pelengkap** di sekitar segmen bukti, bukan pengganti;
   tiruan UI fotorealistis buatan AI bukan bukti walau berlabel dan
   "memperlihatkan mekanisme"; (d) ilustrasi/gambar kode — bukan bukti
   produk. Izin campaign untuk kreator AI/faceless mengizinkan AI tanpa
   wajah, bukan ilustrasi menggantikan produk; "showing the product"
   berarti memperlihatkan produknya bekerja.
2. **Label jujur sepanjang tampil,** bukan hanya awal/end card, untuk
   semua visual buatan sendiri yang bisa dikira screenshot aplikasi;
   caption menyebutnya. Label diperiksa di kanal gabungan (kanal visual
   mengeluarkan overlay, jadi label tidak boleh hanya dinilai di sana).
3. **Gaya visual buatan sendiri yang baru = `belum_dinilai` = TAHAN**
   sampai pemilik melihat 2–3 frame contohnya dan menilai
   (`bukti_produk.gaya_visual.status`: `belum_dinilai` /
   `dinilai_pemilik` / `ditolak_pemilik` + `frame_contoh`). Sekali dilihat
   tidak menghabiskan status: gaya yang dinilai jelek/ditolak pemilik
   **tetap ditolak** untuk produksi berikutnya sampai pemilik mengubahnya
   tertulis; mencentang `belum_dinilai` bukan lolos. Skor visual agen
   sendiri atas gaya yang belum dinilai pemilik bukan vonis lolos.
4. **Bukti frame dari file final yang sama:** entri bukti mencatat
   `video_sha256` render yang dinilai dan harus cocok dengan
   `video_sha256` decision log/qc_report; hash beda atau hilang =
   TIDAK TERVERIFIKASI, bukan bukti. Contact sheet/frame dari render
   lebih tua tidak sah (cek WARN `bukti_beat`/`naskah_produk`).
5. Warna UI/produk yang bermakna tidak digeser grade; hero shot adalah
   deviasi yang ditahan, lingkungan di-muted, bukan semua shot hero
   sampai tidak ada puncak (case 02). Grade dreamlike tidak menutupi
   wujud produk asli; kembali ke real untuk bukti.

## 7. Baris, napas, akhir keras (script-forge)

- Satu baris VO = 1–2 kalimat, satu napas bicara; aturan napas kalimat
  lock #37 dan pace lock #45 tetap berlaku. Baris yang berubah dibaca
  bersama dua baris tetangganya (rujukan menggantung, kata ganti yatim).
- **Radio edit dulu:** naskah dibaca keras-keras dan terdengar utuh
  tanpa gambar sebelum polish visual (case 03). VO hanya dari teks
  terkunci; perubahan sesudah kunci = versi baru, bukan edit diam-diam.
- **Akhir keras:** punch terkuat terakhir, tidak ada baris sesudahnya.
  CTA adalah punch itu, bukan ajakan ditempel sesudah punch yang lebih kuat.
- Durasi mengikuti napas dan kelengkapan cerita, bukan target detik;
  cerita tidak ditambah untuk mengisi durasi, dan beat tanpa fungsi
  (Orient/Prove/Move case 03: mengorientasi, membuktikan, menggerakkan)
  dipotong.
- Review terpisah dari penulis, MUST-FIX vs SUGGESTION dipisah, maksimal
  tiga versi naskah; gerbang tidak lolos karena ronde habis.

## 8. Beban kognitif di layar produk (beegnyc skill 23/24/39) — opsional

Disiplin materi ajar; untuk klip 20–30 dtk ini **opsional** dan kalah dari
§5 (hasil/masalah 0–3 dtk) serta lock. Jangan sampai menggeser proof.

- **Miskonsepsi dulu, bukan definisi** (skill 23): buka dari keyakinan
  salah penonton ("beli dulu baru tahu cocok") → kontradiksi terlihat →
  pertanyaan yang hanya dijawab demo berikutnya. Definisi produk di
  detik pertama = kuliah.
- **Coherence:** hapus b-roll menarik-tak-relevan dan musik dekoratif.
  **Pengecualian tegas:** subtitle verbatim (lock #4/#5) dan CTA tertulis
  (§5.5) bukan pelanggaran coherence dan tidak boleh dihapus atas nama
  butir ini; yang dilarang supers tambahan yang mengatakan hal berbeda
  bersamaan dengan VO.
- **Signaling hemat:** penanda hanya pada target berikutnya; penanda di
  mana-mana = tidak ada penanda. Label dekat objeknya, bukan legenda
  jauh.
- **Pre-training (opsional, bukan di 3 dtk pertama):** nama + rupa
  komponen sebelum mekanismenya bila demo prosedural memang butuh;
  istilah baru tidak dijelaskan di tengah kalimat padat. Pre-training
  tidak berebut detik pertama dengan hasil/masalah §5.1.
- **Contiguity tunduk pada J/L-cut:** perubahan visual menembak pada kata
  kunci yang dirujuk (≤1 kata sesudahnya [T]) **kecuali** sambungan itu
  J-cut/L-cut yang sah — J/L-cut adalah opsi teknik setara keputusan
  pemilik (§3d `editing-hook-cut-transisi.md`, jendela perintah-aksi
  §7a.7(c) −0,2 s/d +1,0 dtk), dan butir ini tidak melarangnya. Visual
  tidak mengejar kata, dan tidak mendahului sebabnya (§4.3).
- **Preview terbatas** (skill 39, untuk demo prosedural): tunjukkan goal
  + konsep, jangan seluruh solusi di pembuka — preview komprehensif
  membuat langkah pertama tidak memberi info baru. Ini pengecualian
  sadar dari show-result §5.1: pilih satu, catat alasannya. Hasil akhir
  boleh ditunjuk; jalan lengkapnya jangan dibocorkan.

## 9. QC naskah produk (sebelum render, lalu sesudah render)

Sebelum render, naskah lolos semua ini atau ditahan:

- [ ] Tabel baris klaim lengkap (`klaim[]`: baris VO, kutipan sumber
      verbatim, status); tidak ada klaim lebih kuat dari sumbernya
      (veto kanal naskah); presisi tidak naik; `UNVERIFIED` tidak masuk.
- [ ] Lock #34: tiga kandidat pembuka berbeda ditulis, dipilih terkuat;
      tidak membuka logo/kartu judul/brand diam kecuali brief meminta.
- [ ] Lock #37: struktur hook→taruhan→isi→payoff+ajakan; tidak ada ≥3
      kalimat deklaratif pendek berturut-turut di 10 dtk pertama; frasa
      napas dan jeda tanda baca mengikuti lock.
- [ ] Hook = janji yang dibayar beat di klip; uji tukar produk lolos;
      fitur tak terbayar tidak dinamai.
- [ ] Siapa + taruhan + motif keputusan terbaca; bukan "you" generik.
- [ ] Daftar fitur sudah jadi tindakan terlihat; tiap segmen membawa
      taruhan, prosedural ≤2 berurutan; sebab tidak terbalik; peristiwa
      tidak diucapkan dua kali; akibat punya aktor.
- [ ] Satu pesan, satu tindakan CTA; CTA = punch terakhir; tidak ada
      baris sesudah punch.
- [ ] Radio edit dibaca keras terdengar utuh (mode tenang: urutan
      overlay/caption); baris berubah dicek dengan tetangganya.
- [ ] **Bukti produk:** minimal satu segmen input → hasil produk
      asli/reference resmi berdetik (`bukti_produk.segmen[]`), atau
      pengecualian brief/pemilik tertulis. Generatif/ilustrasi berlabel
      saja = TAHAN (veto visual), bukan lolos.
- [ ] Gaya visual buatan sendiri: `dinilai_pemilik` atas 2–3 frame contoh;
      `belum_dinilai` = TAHAN, `ditolak_pemilik` tetap ditolak.
- [ ] Mute test: hook + proof + CTA terbaca bisu; small-screen: produk
      dan satu pop tetap memimpin.

Sesudah render, skor empat kanal §7a `editing-hook-cut-transisi.md`
tetap yang memvonis; dokumen ini tidak menambah skor, tetapi dua veto
§7a berlaku untuk klip produk: **klaim lebih kuat dari sumber = veto
kanal naskah; tanpa segmen bukti produk input → hasil = veto kanal
visual** (label generatif tidak menghapusnya; pengecualian hanya brief
eksplisit atau penerimaan tertulis pemilik). Kanal naskah menilai
transkrip final terhadap tabel baris klaim; kanal visual menilai bukti
produk §6 per segmen; label kejujuran dinilai di kanal gabungan. Bukti
frame wajib dari file final yang sama (`video_sha256` cocok) atau
TIDAK TERVERIFIKASI. Cek mesin ringan WARN `naskah_produk` membaca
field `produk`/`klaim`/`bukti_produk` decision log; mesin tidak
membuktikan produknya asli — itu vonis mata atas segmen bukti.

## 10. Contoh Stylit — BELUM LOLOS, jangan ditiru (28 Des 2026)

Dua versi di bawah adalah **contoh gagal**, bukan model. Versi "sesudah"
v0.29.0 ditandai belum lolos oleh review Sonnet: ia gagal aturannya
sendiri. Jangan menyalin polanya; tulis ulang dari tabel baris klaim dan
segmen bukti produk asli.

Sebelum (daftar fitur, presisi naik, janji tak terbayar):

> One photo, four outfits, and no fitting room: that's Stylit. / Pick
> the occasion, the vibe, and your budget. / Upload one full-body
> photo. / Stylit shows up to four complete looks on you, built from
> real pieces you can buy. / Don't love a piece? Swap it for an
> alternative at a different price. / Try Stylit, and see the outfit on
> you first.

"Sesudah" v0.29.0 — **BELUM LOLOS**:

> She almost bought the dress. Then she saw it on herself. / One
> full-body photo is all Stylit asks for. / Pick the occasion, the
> vibe, the budget — / and up to four complete looks appear on your own
> photo, built from real pieces you can buy. / Hate one piece? Swap it
> for another at a different price. / See it on you first. That's
> Stylit.

Audit baris klaim contoh itu (fakta tercatat: pilih occasion/vibe/budget,
upload satu foto full-body, sampai empat look lengkap dari barang nyata
yang bisa dibeli, tukar piece alternatif harga beda):

| Baris | Kutipan/fakta sumber | Vonis |
|---|---|---|
| "She almost bought the dress. Then she saw it on herself." | tidak ada; fakta hanya look lengkap dari barang nyata | klaim baru terselubung (mencoba gaun tertentu) + testimoni karangan; "she" tanpa nama lalu pindah "you"; motif keputusan tidak ada |
| "One full-body photo is all Stylit asks for." | occasion/vibe/budget juga diminta (baris berikutnya) | klaim lebih kuat dari sumber, dibantah sendiri = veto naskah |
| "Pick the occasion, the vibe, the budget —" | fitur tercatat | prosedural; urutan foto→pilihan dibalik tanpa fakta alur aplikasi |
| "up to four complete looks … real pieces you can buy" | sama | lolos sebatas kutipan |
| "Hate one piece? Swap it…" | fitur tercatat | fitur kedua jadi beat tambahan (§3) |
| "See it on you first. That's Stylit." | — | uji tukar gagal: berlaku persis untuk aplikasi try-on lain |

Ditambah: tiga deklaratif pendek berturut-turut di pembuka melanggar
lock #37, dan visualnya ilustrasi poligon tanpa segmen bukti produk
input → hasil = veto visual §6. Naskah yang benar pun tidak
menyelamatkan visual tanpa bukti produk; saduran memperbaiki kata,
bukan bukti.

## 11. Yang tidak diambil

Dari script-forge: arc audit wilayah, tahun di judul, pola flash prolog,
kartu kronik dua sumber, aturan kekerasan dokumenter, stasiun/gerbang
episode panjang. Dari beegnyc: angka platform yang kedaluwarsa sebagai
gerbang (hanya titik mulai [T]), grammar seri untuk satu video, pad
sinematik menutupi bunyi UI, optimasi cut-rate demi views. Status sumber
beegnyc tetap di registry repo asalnya; dokumen ini tidak menyatakan
status sumber sendiri.

## Atribusi

Disadur dan ditulis ulang 28 Des 2026 atas perintah pemilik dari repo
pemilik sendiri: `redoctrine-sys/atlas-chronicle-v2`
(`skill/01-script/script-forge/`: SKILL.md, creator/script-rules.md,
creator/support/templates.md, creator/support/golden-examples.md,
review-qc/review-checklist.md, review-qc/support/recurring-defects.md)
dan `redoctrine-sys/beegnyc-editing-taste` (tree-case-model-video case
01 launch/demo pendek, 02 iklan produk, 03 explainer VO, 11 short
vertical; skill 05 launch beats, 23 miskonsepsi, 24 beban kognitif, 39
preview-demonstrasi). Metode saja; tidak ada teks disalin utuh.
