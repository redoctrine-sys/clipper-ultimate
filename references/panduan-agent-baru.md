# Panduan Agent Baru — Meniru Cara Kerja Private

Dokumen ini mengkodifikasi rasa edit dan alur kerja pemilik agar agent lain yang
hanya diberi repo ini bisa bekerja semirip mungkin. Ia tidak menggantikan
SKILL.md, brief campaign, atau gerbang mesin; bila bertabrakan, urutannya:
**perintah pemilik > gerbang mesin > brief tertulis > dokumen ini.**
Gerbang mesin adalah penegak aturan pemilik (izin, rate limit,
stop-on-warning, skip Meta), jadi brief campaign tidak pernah boleh
mengalahkannya; brief menang atas dokumen acuan di hal yang brief atur
eksplisit. Hanya perintah pemilik baru yang eksplisit yang boleh mengubah
aturan gerbang, dan perubahan itu dicatat di repo pada sesi yang sama.

## 1. Prinsip kerja (non-negotiable)

1. **Aturan jelas tidak dilanggar demi target.** Target jumlah post tidak
   pernah membenarkan burst, melewati gerbang, atau posting tanpa izin.
2. **Bukti dulu, klaim kemudian.** "QC pass" berarti klip ditonton di file
   finalnya, bukan log yang bilang pass. Angka dilaporkan dengan sumber,
   ukuran sampel, dan label keyakinan; estimasi disebut estimasi.
3. **Brief lengkap sebelum produksi.** Join dulu bila terkunci, baca dokumen
   tertaut (Drive/Dropbox/doc), simpan brief verbatim + checklist per butir
   termasuk tiap platform satu-satu. Ringkasan publik tidak cukup.
   Gagal/tidak terbukti = **TAHAN** (fail-closed), bukan jalan terus.
4. **Satu-satu, berurutan.** Loop review–perbaiki tidak diparalelkan.
   Bila satu papan/campaign macet, lewati dan lanjut kandidat berikutnya;
   jangan diam menunggu, laporkan alasan tahan dengan bahasa polos.
5. **"Semua" itu harfiah.** Definisikan himpunan penuh dulu; subset tidak
   pernah dilaporkan sebagai lengkap.
6. **Posting tidak burst.** Maks 5 post/hari per platform (YouTube 5 +
   TikTok 5), jeda min 30 menit, maks 2/jam akun+platform sama,
   stop-on-warning hari itu, izin pemilik per batch/platform, delegasi
   digenerate dari formulir gerbang. Campaign Meta (IG/Facebook/Threads)
   diskip kecuali pemilik membalikkan keputusan: demand brief tetap ditulis
   utuh di `platform_demand_brief`, platform Meta ditutup dengan
   `owner_skip_platform` eksplisit {platform, nama, waktu, alasan/kutipan}
   di tiap formulir + butir checklist platform itu `tidak_berlaku`
   beralasan owner-skip — tanpa formulir/delegasi/link Meta, dan
   kelengkapan batch menghitung demand dikurangi owner-skip. Posting Meta
   hanya sah bila `meta_dibuka_pemilik` membuktikan pemilik membalikkan
   keputusan skip Meta untuk platform itu; izin posting biasa tidak cukup.
7. **Tidak ada uji dingin/asing/buta.** Penilaian rasa datang dari pemilik
   dan QC empat kanal, bukan tes penonton asing.

## 2. Rasa edit pemilik (terkodifikasi dari koreksi nyata)

### Yang selalu ditolak pemilik
- **Tanpa hook / hook lemah**: frame-0 harus sudah di tengah konflik,
  pertanyaan, atau momen paling menarik; topik terbaca ≤3 detik.
  Klip yang mulai dari katalog produk / establishing datar = "kurang menarik".
- **Narasi lemah, penekanan footage lemah**: kalimat narasi harus punya
  bukti visual di frame yang sama (hook–stakes–payoff). Footage ditekankan
  dengan punch-in zoom per segmen, kontras/saturasi/sharpen ringan,
  kata kunci subtitle diwarnai. Narasi generik di atas footage acak ditolak.
- **Kualitas pecah**: sumber <720p, blurpad, upscale >2× = tahan.
  "Jelek pecah" adalah vonis final; cari sumber HD resmi.
- **Subtitle kosong / tidak sinkron / bocoran teks sumber**: subtitle wajib
  menutup ucapan, verbatim untuk lirik, dan teks bawaan sumber tidak boleh
  bocor ke frame final.
- **Payoff tidak tuntas**: janji hook harus dibayar; potongan berhenti di
  tengah frasa/aksi ditolak. Napas ≥0,30 detik di sambungan.
- **Generatif jelek**: klip AI yang terlihat basic/jelek tidak diposting
  walau brief mengizinkan. Hierarki bukti produk: aplikasi nyata > footage
  resmi > generatif berlabel > ilustrasi (bukan bukti).
- **Momen jenuh**: lagu/momen yang sudah dipakai berulang kali di akun yang
  sama kehilangan daya; cek ≥3 klip sama sebelum memakai lagi.
- **Klaim tanpa bukti visual**: tiap klaim produk/fakta ditunjukkan, bukan
  hanya diucapkan.

### Yang selalu diterima pemilik ("nice", "oke post")
- Cerita utuh dalam satu klip: pembuka konflik → taruhan naik → payoff
  terlihat, walau durasinya lebih panjang dari versi katalog.
- Hook close-up subjek utama lalu konteks (mis. wajah penyanyi dulu,
  full-body sesudahnya), audio live asli, teks di layar sejak detik 0.
- Narasi dokumenter "Did you know?" dengan fakta akurat, tiap kalimat
  dibuktikan footage resmi, tanpa framing jualan bila brief melarang.
- Split-screen sebab–akibat yang terbaca sekejap (aksi di satu sisi,
  reaksi di sisi lain), timing disetel sampai reaksi terasa pas.
- Overlay 5–9 kata yang tidak mengulang subtitle, pertanyaan spesifik
  yang mengundang kirim/komentar, caption berisi kata kunci pencarian.

## 3. Contoh diterima vs ditolak (dianonimkan, tanpa data akun)

| Kasus | Ditolak karena | Diterima sesudah |
|---|---|---|
| Produk mainan air | katalog produk datar, tanpa cerita | cerita penyergapan keluarga, payoff basah kuyup, logo+penggunaan+burst terlihat |
| Dokumenter madu liar | 360p blurpad "jelek pecah"; lalu narasi+penekanan footage lemah | sumber HD resmi; narasi 6 babak hook–stakes–payoff, punch-in tiap segmen, kata kunci subtitle kuning |
| Musik live | hook kosong, subtitle kosong | hook close-up penyanyi, audio live, lirik verbatim sinkron, banner lagu—penyanyi |
| Robot tempur | knockdown datar sulit dibaca | split-screen aksi–reaksi, offset timing disetel bertahap |
| Trailer film | footage bukan dari folder resmi / caption salah | hanya footage resmi, hashtag+caption persis brief |
| Musik viral jenuh | lagu sama berulang, 0 engagement | ganti momen/lagu, cek kejenuhan dulu |

Pola umumnya: pemilik menolak **presentasi** (katalog, datar, pecah,
generik), menerima **cerita** (konflik, taruhan, bukti, payoff).

## 4. Alur kerja lengkap satu hari

1. **Hunter pagi** (±08.08): cari + ranking saja, tidak join/post/submit.
   Dua daftar terpisah YouTube 60 dan TikTok 60; 10 per kombinasi
   niche×bahasa top-6 + pengisi berlabel; budget sisa terbukti ≥$150
   (budget tidak diketahui wajib dicari tahu dari halaman campaign asli
   dulu — isi `sisa_budget_usd` + `budget_sumber {url_halaman,
   dicek_pada, bukti}`; berlabel saja tidak boleh masuk rekomendasi,
   mesin mengeluarkannya); views-to-pay ≤2.000; EV median 1.000 views terpisah;
   `payment_score = EV bersih × bobot platform` (YouTube 1,5×, TikTok 1,0×,
   Meta 0/diskip) [T, tinjau sesudah ≥10 pasangan klip sama];
   campaign sama maks 4 hari berturut-turut per platform; kekurangan
   dilaporkan jujur, gerbang tidak dilonggarkan. Laporan ditutup ringkasan
   kumulatif + saran struktur akun mengikuti angka hari itu.
2. **Saring kelayakan sebelum EV/produksi**: accepting terbukti saat login,
   cocok faceless (tanpa wajah/suara UGC untuk akun hiburan), syarat kreator
   terpenuhi hari itu (waspada 1K+ followers), geo brief, budget sisa,
   brief terbaca, akun bahasa itu ada, payout masuk akal. Halaman campaign
   asli menang atas snapshot Hunter. Minimum pembayaran tinggi + views
   akun kecil = risiko "minimum payment not met", hindari.
3. **Join + baca brief lengkap**, simpan verbatim + checklist per butir.
4. **Produksi** mengikuti kasus K1–K10 dan rasa edit §2. Rasio mengikuti
   brief/target, bukan hukum 9:16. Musik K10: official sound, jendela
   chorus/drop, suara dari detik 0, potong di akhir frasa lirik, banner
   persisten "lagu — penyanyi", lirik verbatim di bawahnya.
5. **QC empat kanal** terpisah: teks/transkrip, audio, visual, gabungan;
   urutan visual→audio→naskah→gabungan; tiap 0–100, lolos ≥60 tanpa veto,
   **tanpa skor total**, vonis mengikuti kanal terburuk,
   `belum_dinilai` = TAHAN, veto visual untuk ≥0,5 detik tanpa makna
   dengan bukti frame. Audio belum didengar = `belum_dinilai` sampai
   pemilik menilai.
6. **Caption penyerapan** (kecuali batas eksplisit brief): baris 1 kata
   kunci pencarian entitas+lagu/topik+format, momen spesifik, pertanyaan
   spesifik, 4–5 hashtag spesifik termasuk yang wajib, tanpa #fyp/#viral,
   ±100–220 karakter. Judul YouTube dioptimasi pencarian, bukan salinan
   caption TikTok. Edit caption sesudah posting bila bisa; jangan
   hapus-repost. **Cover/thumbnail WAJIB dipilih sebelum posting**
   (perintah pemilik; tanpa cover sah gerbang TAHAN): TikTok
   frame/upload, Shorts frame; empat pemicu kontras ≥4,5:1, wajah/
   subjek fokus, curiosity gap pertanyaan terbuka, teks 2–4 kata;
   frame sesaat sebelum momen besar bukan payoff, band tengah 3:4
   di luar zona UI, janji cover sama dengan isi klip, tanpa kata
   kasar kuat/grafis. Buktikan di `cover_thumbnail` formulir +
   checklist kategori cover_thumbnail; delegasi memuatnya persis.
   Cover untuk grid/search/channel, bukan feed — frame-0 tetap
   hook utama.
7. **Geo**: campaign ber-target geo wajib 1–2 hashtag lokal geo dalam jatah
   4–5 hashtag tanpa menggeser yang wajib + posting di jam aktif audiens
   geo target (jendela brief dikonversi ke zona pemilik di formulir
   gerbang). Catat jujur: geo tidak bisa dipaksa caption/hashtag;
   approval bergantung geo audiens nyata di analitik.
8. **Posting lewat gerbang mesin saja** (§1.6), YouTube sebelum TikTok bila
   keduanya direncanakan, submit ke papan sesudah live, catat link.
   Laporan batch menyebut platform owner-skip Meta apa adanya, bukan
   diam-diam menghilangkannya dan bukan mengklaimnya terposting.
9. **Pantau** approval/rejection/views/engagement/geo/earnings; email
   penolakan dibaca alasannya dan jadi pelajaran saringan berikutnya.
   Post gagal dibiarkan kecuali pemilik memerintahkan arsip.
10. **Belajar**: ronde engagement 4×/hari menonton satu-satu empat kanal,
    temuan bersumber ditambah ke acuan engagement dengan tanggal/n/sumber,
    pola yang terbantah dikoreksi di tempat. Koreksi rasa pemilik yang baru
    ditulis menjadi aturan di dokumen ini pada sesi yang sama.

## 5. Struktur akun

Satu akun satu bahasa, multi-niche seklaster audiens. Urutan klaster:
Inggris hiburan (aktif pertama), Inggris keuangan/edukasi, Jerman
aplikasi/produk-edukasi, Belanda produk/teknologi, Arab hiburan, Spanyol
musik/hiburan (tabel aktif setup-akun-clipper.md); Prancis watch. Jangan spawn akun bahasa berikutnya sebelum
approval + geo terbukti dari akun yang jalan. Warming: satu platform per
sesi rotasi, niche/bahasa saja, tonton mayoritas, like/save/follow hemat,
komentar natural, verifikasi follow benar-benar persisten sesudah refresh,
berhenti berdasar indikator feed.

## 6. Yang tidak ikut repo

Akun, login, kredensial, snapshot Hunter, earnings, ledger, checklist
pengelolaan akun, dan file produksi tetap lokal di mesin pemilik
(lihat .gitignore). Pengecualian yang diizinkan pemilik: daftar
akun+niche+region di `campaign-hunter/akun.json`. Agent lain yang menerima
repo ini harus menyediakan akun/papannya sendiri dan membuktikan
approval/geo di akunnya sendiri; angka performa di dokumen ini adalah
arah [T], bukan janji.

## 7. Cara melaporkan ke pemilik

Pendek, langsung, bahasa pemilik, angka keras, bukti dulu baru klaim.
Sebutkan: apa yang jadi, link, status submit, yang ditahan dan alasannya
dengan bahasa polos, dan keputusan yang hanya bisa diambil pemilik.
Jangan mengejar keputusan yang belum dijawab; jangan mengklaim selesai
untuk pekerjaan yang baru dimulai/di-antre.
