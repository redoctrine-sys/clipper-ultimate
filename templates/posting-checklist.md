# Checklist posting & submit (S12) — berbantuan, BUKAN otomasi

Sumber aturan: pengalaman produksi dua campaign [D]. Login dan OAuth dikerjakan agen atas perintah pemilik (lock #13: Google dulu, baru vault); OTP telepon, CAPTCHA tak terlewati, dokumen identitas, dan persetujuan payout tangan pemilik. Posting/submit hanya sesudah persetujuan eksplisit (lock #11). Bagian "Submit ke konten.com" khusus papan itu; papan lain ikut jendela brief/papan (Content Rewards: submit ±30 menit sesudah posting [T]).

## Sebelum posting
☐ `brief_audit.md`: 0 FAIL, 0 PENDING; N/A punya alasan + izin
☐ `caption_tiktok.txt` memuat hashtag wajib, tag akun, CTA (cek `brief_audit` AUTO-hashtag/tag/cta)
☐ **Caption menyerap acuan engagement + membantu algoritma** (`references/acuan-engagement.md` §2, penyerapan + caption-algoritma 28 Des 2026): baris 1 frasa kata kunci search polos (entitas + lagu/topik + format, dari Creator Search Insights/autocomplete, bukan hashtag di depan, ±125 karakter pertama) + satu kalimat konteks momen spesifik + satu pertanyaan spesifik/prompt kirim ke orang tertentu + total 4–5 hashtag spesifik (wajib brief dihitung masuk, urutan wajib brief dihormati, tanpa #fyp/#viral), tidak minta like, satu topik, frasa kunci maks diulang 1–2×, frasa sama di caption + teks layar + subtitle bila brief mengizinkan. Brief diam soal caption = tetap wajib; hanya larangan/batasan eksplisit brief (caption persis, hashtag tertentu saja) yang mengalahkan — catat "brief menang" + bunyi larangannya. Caption cuma hashtag brief = perbaiki sebelum posting; sudah terposting = edit caption (IG ⋯ > Edit kapan saja; TikTok More options > Edit post, dilaporkan 7 hari 1×/hari), bukan hapus-repost
☐ Narasi dari brief yang tidak diucapkan → ada di caption TikTok (bukan di video)
☐ File final = file yang sudah disetujui G-HUMAN (nama + durasi + ukuran dicatat)

## Posting (TikTok via browser, sesudah persetujuan pemilik)
☐ Unggah `final.mp4`, tempel caption, atur privasi **Publik**
☐ **Verifikasi setelah publish:** TikTok kadang mengubah unggahan baru menjadi "Only me" saat peninjauan → cek di TikTok Studio dan perbaiki ke Publik [D]
☐ Catat waktu tayang (WIB) dan tautan di `production-log.md` (tanpa menyimpan kredensial)
☐ Bila ada kesalahan fatal: hapus dan unggah versi baru (preseden: versi tanpa VO dihapus) — jangan unggah ulang tanpa G-HUMAN

## Posting Instagram (Reels, sesudah persetujuan pemilik)
☐ **Agar tidak pecah terkompres (catatan pemilik 28 Des 2026):** unggah file **1080×1920** (9:16) dengan **bitrate tinggi** — jangan unggah file kecil/bitrate rendah, Instagram mengompres ulang Reel dan file yang sudah tipis hasilnya pecah, apalagi diunggah dari web
☐ Aktifkan **upload kualitas tertinggi** di aplikasi Instagram (Settings → Media quality / Upload at highest quality) sebelum posting dari aplikasi; unggahan web tidak punya pengaturan itu, jadi file-nya yang harus sudah 1080×1920 bitrate tinggi
☐ Sesudah publish, cek Reel-nya visual: teks banner/subtitle masih terbaca tajam; pecah = catat di `production-log.md`, perbaiki file (resolusi/bitrate) untuk posting berikutnya, jangan hapus-repost tanpa persetujuan pemilik

## Edit bio/profil (bila diminta brief)
Pengisian form secara programatik bisa gagal diam-diam; ketikan per karakter yang berhasil [D]. Verifikasi hasilnya di halaman profil.

## Submit ke konten.com
☐ Submit **≤24 jam** setelah posting [D]
☐ Wizard memilih video dari **picker akun terhubung** (bukan tempel URL) [D]
☐ Akun TikTok terhubung via OAuth; tombol otorisasi "Continue" diklik agen atas perintah pemilik (lock #13); bila sesi menolak klik agen (pernah terjadi [D]), pemilik yang klik
☐ Video wajib tayang **≥5 hari**; review dimulai setelah min views tercapai [D]
☐ Status awal biasanya "Pending" — catat; jangan mengklaim "disetujui" sebelum ada bukti

## Larangan
Tidak ada botting, tidak ada reupload utuh, tidak ada pelanggaran larangan SARA/AI di brief.
