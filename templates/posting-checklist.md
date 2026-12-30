# Checklist posting & submit (S12) — berbantuan, BUKAN otomasi

## GERBANG POSTING TUNGGAL — fail-closed, tanpa bukti tidak posting (v0.33.12; kelengkapan platform v0.34.3; anti-ban + anti-lupa v0.34.4; checklist brief mendetail v0.34.5; ramp dicabut v0.34.7; maks 5/hari per platform total 10 v0.34.10)

Satu-satunya jalan masuk S12. Berlaku **per klip × per platform**: batch 6 klip × 2 platform = 12 gerbang, bukan satu gerbang borongan. Formulir gerbang diisi tertulis sebagai JSON (file di folder produksi klip itu, `gerbang-posting-<platform>.json`, templat `templates/gerbang-posting.example.json`) dan **wajib lolos mesin** `scripts/campaign/posting_gate.py --gerbang … --video final.mp4 --caption caption.txt` (T4 review 29 Des; juga wajib `--gerbang` di `campaign_rules_check.py` pra-upload) **sebelum** halaman upload dibuka dan sebelum tugas posting didelegasikan ke agen/browser mana pun. Tugas posting yang datang tanpa formulir gerbang terisi = **tidak sah; pelaksana wajib berhenti dan meminta formulirnya**, bukan mengingatkan satu-satu di tengah jalan. Pemilik tidak bertugas mengingatkan butir gerbang — formulir ini yang mengingatkan.

**Kelengkapan platform demand brief (v0.34.3, IG kelupaan 29 Des 2026):** sebelum formulir pertama dibuat, daftar platform demand brief klip itu ditulis apa adanya — brief menuntut TikTok + Instagram berarti dua formulir, dua delegasi, dua link; TikTok saja tidak pernah menutup batch. Tiap formulir memuat `platform_demand_brief` yang sama (semua platform demand, bukan platform formulir itu saja) dan mesin menolak demand yang menyusut dari `platforms` berkas aturan. Delegasi posting wajib menyebut tiap platform demand satu-satu. Batch/klip hanya boleh dilaporkan selesai/terposting penuh sesudah `python3 scripts/campaign/posting_gate.py --kelengkapan gerbang-posting-*.json` exit 0 (satu formulir per platform demand, sha + demand sama) dan link tiap platform tercatat di formulirnya; platform demand yang belum terposting = laporan menyebutnya belum, bukan diam. Hitungan laporan = klip × platform demand (10 klip × TikTok+IG = 20 post, bukan 10).

**Anti-ban + anti-lupa (v0.34.4, IG @richyclipster disabled permanen 29 Des 2026 sesudah 9 reel burst ±15 menit; pemilik melarang posting):** status posting **default TAHAN/dilarang** — hanya `izin_pemilik` bernama bertanggal per batch + platform di formulir yang membuka, tanpa izin mesin FAIL. **Rate limit mesin [T]** (ambang kehati-hatian kita, bukan angka resmi platform) dihitung dari ledger timestamp posting lokal (`--ledger-posting`, templat `templates/ledger-posting.example.json`, satu entri per post/peringatan): jeda minimum 30 menit antarpost akun+platform sama, maks 2 post/jam akun+platform sama, maks **5 post/hari PER PLATFORM, total maks 10/hari (YouTube 5 + TikTok 5) tanpa ramp umur akun** (perintah pemilik 30 Des 2026 malam; jeda 90 menit antrean hari itu jadwal batch, ambang mesin tetap 30 menit); burst seperti 9 reel/15 menit ditolak sebelum upload dibuka, target harian tidak boleh dikejar dalam satu sesi. **Delegasi digenerate dari formulir**, bukan teks bebas: `posting_gate.py --buat-delegasi gerbang-posting-<platform>.json --out delegasi-<platform>.json`, gerbang wajib `--delegasi delegasi-<platform>.json` dan menolak caption/official sound/platform/batch/sha delegasi yang beda dari formulir (salah lagu = FAIL). `official_sound` wajib terstruktur {nama, artis, mode, url}. **Stop condition:** peringatan platform apa pun di ledger (processing gagal/review/CAPTCHA/suspended/disabled) sesudah waktu izin = batch berhenti dan tercatat; lanjut hanya dengan izin pemilik baru sesudah peringatan itu. Tanpa ledger/delegasi/izin = DILARANG POSTING.

**Checklist brief mendetail (v0.34.5, perintah pemilik):** brief dibaca **mendetail** dan brief **lengkap tersimpan di workspace** (`brief_path` + `brief_sha256`, dicocokkan mesin lewat `--brief`) sebelum produksi/delegasi apa pun — ringkasan publik tidak cukup, brief terkunci berarti join dulu lalu baca dan simpan. Selalu buat **checklist based brief** (`templates/checklist-brief.example.json`, disalin ke `checklist_brief` formulir gerbang): satu butir `platform_demand` per platform yang dituntut brief satu-satu (TikTok, Instagram, YouTube, Facebook — yang dituntut saja), plus minimal satu butir tiap kategori **lane, durasi, sumber, teks, official_sound, caption_hashtag_tag, geo_engagement, larangan, submit**. Tiap butir memuat tuntutan brief apa adanya dan diaudit terhadap file final dengan bukti berangka/detik/kutipan (atau `tidak_berlaku` beralasan brief). Butir kosong/tahan/bukti klaim/kategori hilang/platform demand tanpa butir = **TAHAN fail-closed mesin**. Delegasi produksi/posting tanpa checklist brief ini **tidak sah**; delegasi posting memuat checklist yang sama persis.

**Urutan pengisian wajib dimulai dari tiga butir yang pernah harus diingatkan pemilik satu-satu (29 Des 2026): (1) model caption, (2) pengecekan brief, (3) aturan post Instagram** — baru butir sisanya. Tiga butir pertama kosong = formulir belum mulai, jangan lanjut ke upload.

| # | Butir | Bukti wajib (bukan klaim) | Vonis |
|---|---|---|---|
| 1 | Model caption final | Teks caption persis yang akan ditempel: frasa kata kunci + konteks momen + pertanyaan/prompt kirim + 4–5 hashtag (wajib brief termasuk), atau bunyi larangan eksplisit brief yang mengalahkannya | Lolos/Tahan |
| 2 | Brief lengkap terbaca | Sumber brief lengkap (join + reference/lampiran), bukan ringkasan publik; checklist brief tertulis | Lolos/Tahan |
| 3 | Audit brief per butir | Tabel per butir vs file final: lane, durasi, sumber footage, teks overlay, larangan — bukti detik/frame/field per butir (taste §4 butir 7) | Lolos/Tahan |
| 4 | Aturan post Instagram / resolusi & bitrate file | Angka `ffprobe` file yang diunggah (ukuran, fps, bitrate); IG: 1080×1920 bitrate tinggi + upload kualitas tertinggi bila dari aplikasi | Lolos/Tahan |
| 5 | Repo acuan dibaca sesi ini | Daftar dokumen yang dibaca (SKILL.md, pintu manifest, taste §4, editing §7a, acuan-engagement, K10 bila musik) | Lolos/Tahan |
| 6 | Empat jalur | Vektor visual/audio/naskah/gabungan per klip, tanpa skor total, ≥60 tanpa veto; `belum_dinilai` = Tahan (taste §4 butir 8) | Lolos/Tahan |
| 7 | Official sound | Nama/link sound persis per platform + mode brief (playing/muted/volume) + offset; diverifikasi terpasang di layar upload **sebelum** tombol publish ditekan | Lolos/Tahan |
| 8 | Akun, privasi, submit | Akun tujuan, privasi Publik, tujuan submit + jendela submit brief, persetujuan pemilik (G-HUMAN) | Lolos/Tahan |

**Aturan vonis:** kolom Bukti kosong, berisi "sudah dicek"/"sesuai brief" tanpa angka/teks/frame, atau vonis Tahan di butir mana pun = **DILARANG POSTING** klip itu di platform itu. Tidak ada posting sebagian batch yang gerbangnya belum lolos, tidak ada "posting dulu, caption/sound dibetulkan sesudahnya" sebagai rencana. Baris penutup formulir wajib berbunyi salah satu: `POSTING DIIZINKAN — 8/8 lolos dengan bukti` atau `TAHAN — butir <nomor> belum terbukti: <yang kurang>`. Sesudah publish, bukti sesudahnya (link, privasi Publik terverifikasi, sound teratribusi, caption tampil persis) ditambahkan ke formulir yang sama; selisih dari rencana dicatat apa adanya.

Sumber aturan: pengalaman produksi dua campaign [D]. Login dan OAuth dikerjakan agen atas perintah pemilik (lock #13: Google dulu, baru vault); OTP telepon, CAPTCHA tak terlewati, dokumen identitas, dan persetujuan payout tangan pemilik. Posting/submit hanya sesudah persetujuan eksplisit (lock #11). Bagian "Submit ke konten.com" khusus papan itu; papan lain ikut jendela brief/papan (Content Rewards: submit ±30 menit sesudah posting [T]).

## Sebelum posting
☐ **Repo acuan dibaca sesi ini + QC empat jalur selesai (v0.33.11, SKILL.md §2 Prinsip 10):** dokumen acuan relevan (SKILL.md, pintu manifest, taste §4, editing §7a, acuan-engagement, K10 bila musik) dibaca dari repo, bukan dari ingatan; tiap klip punya vektor empat kanal tertulis (visual/audio/naskah/gabungan, tanpa skor total, lolos ≥60 tanpa veto). Audit brief saja ≠ siap; kanal `belum_dinilai` = TAHAN, jangan posting, jangan lapor beres
☐ `brief_audit.md`: 0 FAIL, 0 PENDING; N/A punya alasan + izin
☐ `caption_tiktok.txt` memuat hashtag wajib, tag akun, CTA (cek `brief_audit` AUTO-hashtag/tag/cta)
☐ **Caption menyerap acuan engagement + membantu algoritma** (`references/acuan-engagement.md` §2, penyerapan + caption-algoritma 28 Des 2026): baris 1 frasa kata kunci search polos (entitas + lagu/topik + format, dari Creator Search Insights/autocomplete, bukan hashtag di depan, ±125 karakter pertama) + satu kalimat konteks momen spesifik + satu pertanyaan spesifik/prompt kirim ke orang tertentu + total 4–5 hashtag spesifik (wajib brief dihitung masuk, urutan wajib brief dihormati, tanpa #fyp/#viral), tidak minta like, satu topik, frasa kunci maks diulang 1–2×, frasa sama di caption + teks layar + subtitle bila brief mengizinkan. Brief diam soal caption = tetap wajib; hanya larangan/batasan eksplisit brief (caption persis, hashtag tertentu saja) yang mengalahkan — catat "brief menang" + bunyi larangannya. Caption cuma hashtag brief = perbaiki sebelum posting; sudah terposting = edit caption (IG ⋯ > Edit kapan saja; TikTok More options > Edit post, dilaporkan 7 hari 1×/hari), bukan hapus-repost
☐ **Geo target brief (v0.34.11, perintah pemilik):** caption memuat 1–2 hashtag lokal geo target dalam jatah 4–5 hashtag (wajib brief tidak digeser) + jam posting dijadwalkan jam aktif audiens geo target (jendela brief bila disebut, dikonversi WIB, dicatat di formulir gerbang); geo tidak bisa dipaksa caption/hashtag — risiko %geo dicatat di checklist brief, bukan diklaim beres; larangan eksplisit brief menang, dicatat "brief menang"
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
