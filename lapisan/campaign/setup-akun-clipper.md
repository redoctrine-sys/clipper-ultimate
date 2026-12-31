# Setup akun clipper agar audiens pas ([T], dikunci Skipper 23 Des 2026)

> Keputusan pemilik: Meta (Instagram/Facebook/Threads) + X diskip; operasi kini TikTok + YouTube. Bagian Meta/X di bawah referensi historis, bukan urutan bangun/warming kini.

Bagian dari skill clipper-ultimate. Aturan batas akun per media ada di
`aturan-akun-clipper.md`; dokumen ini cara menyiapkan akunnya supaya
audiens tes algoritme tepat sasaran sejak klip pertama.

## Prinsip

Satu akun = satu bahasa = satu klaster audiens = satu identitas
(multi-niche seklaster boleh, mis. film + musik Inggris satu akun; strategi
literatur, bukan hukum algoritme — lihat Dasar literatur di bawah). Akun
sejak lahir harus terlihat dan berperilaku seperti penonton klaster/bahasa
targetnya. Bahasa atau klaster kedua berarti akun kedua, tidak dicampur.

## Langkah setup

0. **Region akun ditentukan saat registrasi — putuskan sebelum daftar.**
   Pelajaran 28 Des 2026: TikTok @richeez11 (klaster Inggris hiburan)
   region-nya **Indonesia** (terbaca Settings > Manage account > Account
   information: "Your account region is initially set based on the time
   and place of registration") walau bahasa diatur English (US) dan
   daftarnya pakai Gmail — region bukan dari SIM/email, melainkan
   lokasi/IP saat registrasi, dan tidak ada menu untuk menggantinya.
   Akibatnya audiens tes awal condong ke negara region, bukan bahasa
   target; gerbang geo campaign (mis. ≥40% views AS Cloud Girl) jadi
   belum terbukti. Untuk akun berikutnya: bila target audiens negara
   tertentu, lokasi/IP saat registrasi (mis. VPN negara target) harus
   diputuskan **sebelum** akun dibuat, lalu region diverifikasi di
   pengaturan sesudah jadi dan dicatat di `campaign-hunter/akun.json`
   (field `region_akun`). Jangan klaim akun "akun AS/Inggris" hanya dari
   bahasa pengaturannya.
1. **Email khusus clipper** terpisah dari email pribadi, satu identitas per
   bahasa/klaster. Akun baru tidak dibuat diam-diam; login dan kelola akun
   oleh agen atas perintah Skipper (lock #13: Google dulu, baru vault); OTP
   telepon, CAPTCHA tak terlewati, dokumen identitas, persetujuan payout
   tangan Skipper; password tidak pernah lewat chat, hanya halaman aman.
2. **Akun papan campaign** (Content Rewards/Clipster/papan lain) memakai
   email itu; hubungkan akun media sendiri.
3. **Akun media per bahasa/klaster**: TikTok dulu, lalu Facebook Page per klaster,
   Instagram, YouTube, X terakhir (urutan di aturan-akun-clipper.md).
   Username, bio, foto profil, caption, hashtag, dan teks klip semua dalam
   bahasa target.
4. **Payout** disiapkan atas nama sendiri sebelum klip pertama: Whop untuk
   Content Rewards, Payoneer relay untuk papan IBAN/SEPA, bank/e-wallet
   lokal untuk papan Indonesia.
5. **Catat di dashboard Hunter** (`campaign-hunter/akun.json`, ikut repo
   atas izin Skipper 28 Des 2026) agar snapshot harian mencatat followers
   dan perubahannya, dan rekomendasi klip tiap akun langsung dikerjakan
   sesuai niche akun itu.

## Agar audiens pas

- Jangan follow, like, atau berinteraksi dengan konten di luar niche dan
  bahasa target; sinyal awal akun menentukan audiens tes algoritme.
- **Pemanasan akun**: loop warming/nurturing 4×/hari (perintah Skipper
  26 Des 2026, `lapisan/hunter/campaign-hunter.md` §3.7) hanya konten klaster/bahasa
  target; berhenti jadi fokus berdasar indikator feed penuh niche +
  distribusi non-follower, bukan kalender (playbook: tidak ada protokol
  warming resmi).
- Caption dan hashtag spesifik niche dalam bahasa target: judul dan momen
  disebut jelas, bukan hashtag umum.
- Jam posting mengikuti jam aktif audiens target, bukan jam lokal kita.
- Konsisten satu klaster/bahasa; originality adalah gerbang distribusi di
  TikTok/Instagram/Facebook (lihat pola-algoritme-media.md): caption
  transkrip/filter/border BUKAN transformasi — yang dihitung pilihan momen,
  struktur, hook, pacing, konteks (playbook v0.12.4), tanpa watermark
  platform lain.

## Contoh pertama

Cloud Girl Movie Clipping (23 Des 2026): akun TikTok niche film/
entertainment bahasa Inggris penuh, pemanasan dengan klip film Inggris,
posting mengikuti jam penonton AS (gerbang views AS campaign ini). Paketnya di
`campaign-pertama-cloud-girl.md`.

## Dasar literatur: satu niche/satu bahasa bukan kewajiban algoritme (23 Des 2026)

Riset literatur via cloud browser: tidak ada sumber resmi TikTok, YouTube,
atau Meta yang mewajibkan satu akun satu niche/satu bahasa. Model resminya
per klip per penonton: sinyal klip (caption, hashtag, sound, teks layar)
dan performa awal (watch time, swipe, share/send) dicocokkan ke riwayat dan
preferensi bahasa penonton. Riwayat niche akun berpengaruh tidak langsung
lewat audiens awal yang tidak cocok; besarnya tidak terkuantifikasi, tidak
ada studi kausal yang mengacak riwayat akun kreator.

- TikTok: ranking For You dari interaksi penonton, info video, dan setelan
  bahasa/negara penonton; follower bukan faktor langsung.
  https://newsroom.tiktok.com/how-tiktok-recommends-videos-for-you?lang=en
- YouTube: data performa segar dikumpulkan per video; performa channel lama
  tidak menentukan video baru; channel baru dites ke audiens kecil.
  https://support.google.com/youtube/answer/16533387?hl=en
- Instagram: Reels dites ke non-follower; Trial Reels resmi untuk mencoba
  genre baru ke non-follower dulu.
  https://creators.instagram.com/blog/instagram-trial-reels

Kesimpulan aturan kita: satu akun satu klaster audiens adalah strategi agar
tes awal tepat sasaran dan data bersih, bukan hukum platform. Klaster
berdekatan (film + musik Inggris) boleh satu akun; bahasa yang jauh berbeda
(Spanyol) sebaiknya akun sendiri.

Struktur akun hasil temuan ini (dikunci Skipper, 23 Des 2026): menutup
potensi niche/bahasa teratas cukup 3 akun klaster — hiburan Inggris
(film + musik), keuangan/edukasi Inggris, dan Spanyol — dibuat bertahap,
satu dulu sampai terbukti dibayar, baru tambah. Bukan 5 apalagi 15 akun.

Keputusan Skipper 23 Des 2026: Skipper bisa menyiapkan **5 akun** klaster —
hiburan Inggris, keuangan/edukasi Inggris, Spanyol, Jerman, Belanda —
dibuat bertahap dengan urutan prioritas itu; Belanda terakhir karena payout
relay Payoneer dan inventaris papan Belandanya belum terbaca Hunter.
Akun baru tidak dibuat diam-diam; login dan kelola mengikuti lock #13 (OTP
telepon, dokumen identitas, dan payout tetap tangan Skipper). private
mencatat akunnya ke dashboard Hunter sesudah jadi.

Keputusan Skipper 23 Des 2026 malam: pantau dulu 3 hari data tracking
harian sebelum membuat akun bahasa Spanyol/Jerman/Belanda, karena sampel
lolosnya kecil (Spanyol 6, Jerman 5, Belanda 3 pada 23 Des 2026) dan
peluangnya belum bisa dihitung dari satu hari. Akun hiburan Inggris
(224 lolos, sisa $452.269) keyakinan tinggi dan jalan pertama.



## Tabel keputusan aktif (27 Des 2026, mengalahkan angka 3/5 di atas yang historis)

| # | Akun klaster | Bahasa | Niche | Status |
|---|---|---|---|---|
| 1 | Hiburan | Inggris | film/musik/trailer | berjalan |
| 2 | Edukasi/keuangan | Inggris | edukasi, keuangan | rencana |
| 3 | Aplikasi/edukasi | Jerman | aplikasi, produk, edukasi | rencana, sesudah gerbang geo klip pertama |
| 4 | Produk/teknologi | Belanda | produk, teknologi | rencana |
| 5 | Hiburan/aplikasi | Arab | hiburan, aplikasi | rencana (menggantikan Prancis) |
| 6 | Musik/hiburan | Spanyol | musik, hiburan | rencana |

Prancis: watch, bukan akun aktif. Satu akun satu bahasa, multi-niche dalam
klaster audiens berdekatan. Login agen atas perintah pemilik (Google dulu,
vault kedua); warming/nurturing agen 4x sehari hanya konten niche/bahasa
target, tanpa bot/mass-follow — risiko engagement otomatis dicatat jujur,
pagarnya di `lapisan/hunter/campaign-hunter.md` §3.7.
