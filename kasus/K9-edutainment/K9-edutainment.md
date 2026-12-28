# K9 — Edutainment / dokumenter naratif (YouTube 16:9, 3–20 menit)

> **Editing v0.13.0 [T]:** hanya alat ukur referensi dan contact sheet yang dipakai (`references/editing-hook-cut-transisi.md` §7.2, §9). Hook dan naskah tetap milik script-forge, jadi decision log tidak diminta.

Tanda: **[D]** terverifikasi · **[T]** butuh tes · **[A]** asumsi umum. **STATUS: SEMUA ISI RESEP INI [T] (BELUM DIUJI PRODUKSI) kecuali yang ditandai lain.** Tidak ada satu pun video K9 yang pernah dibuat, di-G-HUMAN, atau ditayangkan dengan resep ini. Yang ada hanya **bukti kode**: skrip + uji sintetis lulus (`tests/test_k9.py`, `tests/k9_smoke.py` — bagian 11). **Dilarang menyebut K9 "production grade", "tervalidasi", atau "aman dari kebijakan YouTube".** Heuristik kebijakan (bagian 5–6) adalah tebakan terinformasi dari ringkasan kebijakan, bukan jaminan lolos tinjauan.

Kasus ini ditambahkan di v0.9.0 untuk kanal YouTube pengguna (faceless, narasi AI, bahasa Indonesia **dan** Inggris). Skill ini sebelumnya hanya klip 9:16 campaign (K1–K8); K9 memakai mesin yang sama (`render.py`, `pause_anchor.py`, `qc_all.py`) dengan aturan sendiri. Lock #1–#46 SKILL.md **tidak diubah**; yang berbeda untuk K9 ditulis sebagai **keputusan per-proyek** di sini (bagian 9 dan 13).

## 1. Definisi dan kapan dipakai
- Video dokumenter/edukasi naratif **narasi-memimpin** (narasi dulu, visual mengikuti): satu suara AI, gambar diam/arsip/stok/AI yang bergerak pelan, grafis buatan sendiri, kartu teks. 16:9, 1920×1080, 30 fps, 3–20 menit. Naskah **datang dari skill `script-forge`** (naskah-<slug>.md, status TERKUNCI).
- **Bukan** K9: klip 9:16 (→ K1–K8), video dari rekaman orang lain, kompilasi, reaksi, membacakan artikel/berita tanpa komentar sendiri (bagian 5).
- Jalur Shorts dari video K9 (potongan 9:16) = **belum ada resep** [T]; berhenti dan lapor.

## 2. Keputusan pemilik (diwarisi, jangan diubah agen)
1. Kanal **Indonesia dan Inggris**: bahasa ditetapkan per video di G-SCRIPT-IN; `--lang` untuk `sub_voice_check`/`pause_anchor` mengikuti (lock #30). **Pace TTS tiap bahasa/suara diukur sendiri** (`tts_batch.py` mencetak pace; lock #45: angka 2,3–2,4 kata/dtk hanya untuk Helio-Indonesia, jangan diimpor ke Inggris atau suara lain).
2. **Sumber visual yang sah:** arsip publik / Creative Commons / stok gratis (Pexels, Pixabay, Wikimedia Commons, archive.org, NASA, dst.) **dan** gambar/klip buatan AI **dan** grafis buatan sendiri. **Bukan** klip dari YouTuber/kreator lain (bagian 4).
3. Narasi memimpin; narasi TTS tidak wajib berlabel AI di YouTube (TTS bukan "realistic altered content", bagian 6) — tetapi visual AI realistis **wajib**.

## 3. Input dan folder kerja
**Masukan wajib:** `naskah-<slug>.md` dari script-forge dengan status **TERKUNCI** (§7.4 script-forge). `naskah_to_clipper.py` **menolak** naskah BELUM terkunci (rc 2); `--allow-unlocked` hanya untuk uji. Naskah yang tidak lolos gerbang script-forge diperbaiki di script-forge, bukan di sini.

Folder produksi K9 (tambahan terhadap SKILL.md §7):
`naskah-<slug>.md · conv/{naskah.txt, naskah_index.json, script_cards.json, shot_plan.json, konversi_laporan.json, cards.json, teks.srt, teks.vtt} · vo/<unit>.wav + vo_ukur.json · aset/ · aset_ledger.json · project.json · production.json · qc_report.json · review-sheet.md · production-log.md · bab.txt · attribusi.txt · thumbnail.*`

### Adaptor `naskah_to_clipper.py` [T]
`python3 -I scripts/k9/naskah_to_clipper.py naskah-<slug>.md --out conv [--vo-dir vo] [--max-shot-s 8]`
| Keluaran | Isi |
|---|---|
| `naskah.txt` | satu baris per **unit suara** (ID; ID dengan `[HENING]` di tengah dibelah `S10_1`, `S10_2`). Tanpa penanda/arahan, tanda kutip dialog dibuang. Sah sebagai `--script` `sub_voice_check.py` (naskah BERSIH) |
| `naskah_index.json` | baris → unit, berkas VO yang diharapkan `vo/<unit>.wav`, jeda sesudahnya |
| `script_cards.json` | masukan `pause_anchor.py --script` (`prop`, satu grup per unit, `offset` kumulatif = durasi VO + jeda + celah 0,35). `_estimasi: true` selama VO belum ada |
| `shot_plan.json` | kerangka shot dari kolom **Niat visual** (bagian 7) + `chapters` dari kolom Bab/peta beat + `vo` per ID (untuk cek tanpa-narasi) |
| `konversi_laporan.json` | peringatan, status kunci, sha256 naskah |
Cek silang: bagian opsional `## Naskah bersih untuk TTS` dibandingkan kata-per-kata dengan kolom Narasi; beda → peringatan (tabel = kanon). Kolom `Kata` vs hitungan → peringatan bila selisih besar. Diuji pada `naskah-juliane-dokumenter.md` dan `naskah-juliane-dramatis.md` (belum terkunci; hanya uji alur, fakta naskah itu BELUM diverifikasi).

**Urutan kerja yang benar (jangan dibalik):** (1) konversi tanpa `--vo-dir` → durasi **estimasi**; (2) `tts_batch.py` membuat `vo/<unit>.wav`; (3) konversi **ulang** dengan `--vo-dir vo` → durasi **terukur** (offset, shot, chapter dihitung ulang); (4) `pause_anchor` → kartu → SRT. Chapter dan `shot_plan` dari tahap (1) **tidak boleh** dipakai untuk render.

## 4. Daftar putih dan daftar hitam sumber (ditegakkan `k9_tools.py ledger`) [T]
**Daftar putih lisensi** (nilai `lisensi` di ledger, tanpa peduli huruf besar/spasi): `CC0` · `PDM`/`Public-Domain` (buktikan di halaman berkas) · `PD-US-Gov` · `NASA-Media` (tanpa kesan dukungan NASA) · `Pexels` · `Pixabay` · `Unsplash` · `CC-BY-4.0/3.0/2.0` (**atribusi wajib**) · `CC-BY-SA-4.0/3.0` (**WARN**: share-alike, hindari kecuali sadar akibatnya) · `buatan-sendiri` · `AI-generated` (ikuti ToS alat; catat alat + tanggal).
- **Kelas sumber sah:** `publik_arsip` (Wikimedia Commons, archive.org, Library of Congress, NASA, dll.) · `cc` · `stock_gratis` · `buatan_sendiri` · `ai`.
- **Lisensi per BERKAS, bukan per situs.** Wikimedia dan archive.org memuat banyak berkas bukan-bebas; wajib `halaman_lisensi_url` (halaman berkas) + `tanggal_baca_lisensi`. Lisensi stok bisa berubah — baca ulang pada hari unduh.
- **Daftar hitam (FAIL otomatis):** lisensi **NC** atau **ND** · "fair use" · hak cipta penuh/tidak jelas/tidak diketahui · lisensi "standar YouTube" · **domain**: youtube.com, youtu.be, tiktok.com, instagram.com, facebook.com, x.com/twitter.com, vimeo, dailymotion, twitch, bilibili, netflix, max/hbo, disney+, prime video, hulu (subdomain ikut).
- **Larangan inti:** (a) **klip dari YouTuber/kreator lain — termasuk yang berlisensi CC-BY di YouTube** (keputusan pemilik: tidak pakai; juga risiko "reused content"); (b) **film/serial/TV/trailer berhak cipta** — termasuk poster, cuplikan, musik latar; kartu "poster film" dari niat visual naskah diganti buatan sendiri/AI non-realistis; (c) foto orang nyata tanpa lisensi jelas; (d) logo/merek tanpa alasan editorial; (e) unduh massal/scraping (lock #44).
- Penambahan lisensi/domain ke daftar = keputusan tertulis pemilik, bukan agen (ubah konstanta di `k9_tools.py` lewat PR + uji negatif).

## 5. Pagar konten pakai-ulang / tidak-autentik (heuristik, ditegakkan sebagian) [T]
Dasar: ringkasan kebijakan YouTube (inauthentic content, reused content). **Heuristik kami, bukan ambang YouTube.**
1. **Tiap shot ditutup narasi yang menambah informasi yang TIDAK terlihat di layar** (angka, sebab, atribusi, konteks, keraguan). Narasi yang sekadar menyebut apa yang tampak = risiko. Kolom `narasi_menambah` per shot di `shot_plan.json` **wajib terisi** (≥3 kata) dan tidak boleh sekadar mengulang `niat_visual` (`k9_tools coverage --tahap final` → FAIL). Ini cek mekanis dangkal; **yang menilai sungguhan = G-HUMAN**.
2. **Visual tanpa narasi beruntun maks 8 dtk** (`coverage`: `tanpa_narasi_beruntun`, FAIL > 8 dtk; angka heuristik [T]). Jeda `[HENING]` 1 dtk wajar; intro/outro bermusik panjang tanpa narasi tidak.
3. **Variasi dalam video:** deret jenis shot sama beruntun > 5 → WARN; aset dipakai > 2× → WARN; durasi shot maks 8 dtk (adaptor memecah; shot tambahan **harus visual berbeda**, bukan gambar yang sama diulang).
4. **Variasi antar-video:** `k9_tools ledger --prev-ledger <ledger video lalu>` → WARN bila > 25% aset sama; struktur/ritme/intro/outro/musik **jangan seragam** antar-video (template identik massal = ciri "inauthentic"). Sudut pandang/analisis orisinal tertulis di naskah (script-forge), bukan ditempel belakangan.
5. **Bukan slideshow:** gerak Ken Burns bergantian (zoom masuk/pan/zoom keluar/pan), sela dengan grafis buatan sendiri (peta/diagram/angka), kartu kutipan; bukan 60 foto diam berurutan.
6. **Naskah ≠ salinan artikel:** script-forge menjaga (fakta 2 sumber, rumusan sendiri). Clipper tidak memeriksa; reviewer menanyakan di G-SCRIPT-IN.
7. Metadata jujur: judul/thumbnail/deskripsi tidak menjanjikan yang tidak ada di video (bagian 14).

## 6. Pengungkapan AI [T]
- **Wajib** (menurut ringkasan kebijakan) bila visual **realistis** dan dibuat/diubah berarti oleh AI: orang nyata seolah berkata/berbuat, perubahan rekaman peristiwa/tempat nyata, **adegan realistis yang tidak pernah terjadi**. **Tidak wajib:** gaya jelas non-realistis (ilustrasi/animasi/abstrak), bantuan produksi (naskah, riset), **TTS narasi**.
- **Aturan skill (konservatif):** tiap aset AI di ledger **harus** punya `ai.realistis` = `true`/`false` — **keputusan manusia**, bukan default. `true` → (a) set **"altered or synthetic content" = Ya** di YouTube Studio saat unggah (`k9_tools ledger` mengeluarkan `pengungkapan_ai_youtube: MANUAL` dan **menyebut aset pemicunya**); (b) **label di layar** pada shot itu (`ai.label_layar`, mis. `REKONSTRUKSI AI` / `ILUSTRASI AI`, terbaca ≥ 2 dtk, wajib tercatat di shot_plan); tanpa label → FAIL. `false` tentang peristiwa/orang/tempat nyata → label `ILUSTRASI AI` dianjurkan (WARN bila tidak ada).
- **Realistis tentang rekonstruksi peristiwa sejarah nyata = anggap wajib.** Wajah/tubuh **orang nyata** oleh AI realistis = risiko tertinggi → pakai siluet/tanpa wajah/gaya non-realistis (naskah script-forge sudah menulis "tanpa wajah"; itu **tidak** membuat gambar otomatis non-realistis — pemutus tetap `ai.realistis`).
- Bila ragu realistis atau tidak → **anggap realistis** dan ungkapkan. Mengungkap berlebih tidak merugikan; kurang bisa.
- Ketentuan YouTube berubah — baca ulang halaman kebijakan sebelum video pertama [T].

## 7. Rencana shot: beat → shot dari kolom "Niat visual" [T]
`naskah_to_clipper.py` memecah sel niat visual: `;` memisahkan shot; "bila tidak, …" = **fallback** shot sebelumnya (bukan shot baru); "zoom pelan/pan/tanpa wajah/tutup…" = **catatan gerak** (bukan shot). Tiap shot diberi tebakan awal `jenis` (`kartu_teks`/`ai_image`/`arsip`/`grafis`/`stock_clip`/`belum_ditentukan`), `kelas_sumber_awal`, `risiko` (mis. "poster film" → dilarang), `kondisional_lisensi` ("bila berlisensi"). **Itu tebakan; produser memutuskan.**
- **Tugas produser per shot (mengisi `shot_plan.json`):** `aset` = id di `aset_ledger.json` · `narasi_menambah` (bagian 5) · `label_layar` bila AI realistis · `src_in` bila klip video · `gerak` (`ken_burns` | `diam`).
- **Durasi shot:** maks 8 dtk (`--max-shot-s`); ID yang lebih panjang dari jumlah visual yang ditulis → peringatan "butuh N shot, niat visual hanya M" → **kembali ke script-forge atau tambah visual berbeda**; jangan menggandakan satu gambar.
- **Gambar mulai di detik 0:** shot pertama menutup jeda awal VO (`--lead`, default 0,5 dtk); VO tetap mulai di offset.
- **Still / Ken Burns:** `render.py` segmen `still` (selalu cover; pra-potong ke 16:9 bila rasio sangat beda). Gerak: `zoom: [z0,z1]` + `focus: [x,y]` (lama) atau `focus: {"from":[x,y],"to":[x,y]}` = **pan linear** (baru v0.9.0; butuh zoom > 1). `k9_tools project` memutar 4 pola (zoom masuk, pan kiri→kanan, zoom keluar, pan kanan→kiri). **Teks kunci/wajah di gambar harus punya margin dari tepi** pada frame AKHIR (pelajaran F11, kasus/K2-statis/K2-statis.md). Panel beda aspek: pra-potong 16:9 (lock #28/#29).
- **Klip video stok** (`type: clip`, `mode: cover`) boleh; tutup narasi; hindari >8 dtk tanpa narasi.
- **Kartu teks/label/kutipan** = gambar buatan sendiri (PNG 1920×1080) masuk ledger `buatan-sendiri`. Kartu teks **tanpa suara** (script-forge §4.6): celah G9 lama (caption teks-saja) **masih terbuka** [T] — jangan dibuat panjang.
- **Peta/diagram/grafis angka** buatan sendiri (tidak butuh lisensi pihak ketiga; data tetap dikutip di narasi).

## 8. Ledger aset (`aset_ledger.json`) [T]
Satu entri per berkas aset yang muncul di video **atau thumbnail** (keluar dari ledger = tidak boleh dipakai). Diperiksa `python3 -I scripts/k9/k9_tools.py ledger --ledger aset_ledger.json --root aset [--prev-ledger lama.json] [--attribusi-out attribusi.txt]`.
| Kunci | Aturan |
|---|---|
| `id`, `jenis` (`still`/`clip`/`audio`/`grafis`) | unik; `berkas` relatif ke `--root` |
| `sumber_kelas` | bagian 4 |
| `sumber_url`, `halaman_lisensi_url`, `tanggal_baca_lisensi` | wajib untuk `publik_arsip`/`cc`/`stock_gratis`; domain dilarang → FAIL |
| `lisensi` | daftar putih; NC/ND/dll → FAIL |
| `pembuat`, `atribusi_teks` | `atribusi_teks` wajib untuk CC-BY*; teks persis ikut ke `attribusi.txt` → **deskripsi video** (kredit yang hanya di video tidak cukup, lock #43) |
| `sha256` | 64 heks; cocok dengan berkas bila `--root` (beda → FAIL); sha ganda → WARN |
| `ai_generated` | `true` ⇒ `sumber_kelas: ai` + blok `ai` |
| `ai.tool`, `ai.tanggal`, `ai.prompt_ref` | alat + tanggal (+ rujukan prompt di `production-log.md`) |
| `ai.realistis` | **true/false, keputusan manusia** (bagian 6); `null` → FAIL |
| `ai.menggambarkan` | `orang_nyata`/`peristiwa_nyata`/`tempat_nyata`/`fiksi_atau_abstrak` |
| `ai.label_layar` | wajib bila `realistis: true` |
Keluaran `pengungkapan_ai_youtube`: `MANUAL` bila ada aset AI realistis → **centang di YouTube Studio saat unggah**; dicatat di `production.json` (`youtube.altered_synthetic: true`, tanggal, oleh siapa). Ledger terarsip bersama video (sha256 ledger dicatat di `production-log.md`).

## 9. Audio dan loudness [T] — keputusan per-proyek, BUKAN perubahan lock
- **VO:** satu berkas per unit (`vo/<unit>.wav`), dibuat `scripts/k9/tts_batch.py`. **Perintah TTS dapat diatur** (urutan: argumen CLI → env `CLIPPER_TTS_CMD`/`CLIPPER_TTS_CMD_JSON` → `project.json` `vo.tts_cmd` → default Helio **hanya bila `/opt/hatch/bin/tts` ada**). Penampung `{text} {text_file} {out} {lang} {voice} {unit}`; teks via stdin bila `--stdin`/`vo.tts_stdin`/`--text-stdin` ada; tanpa shell. Di Windows pakai daftar JSON. Suara non-Helio → aturan override lock #45 berlaku (alasan, tanggal, **pace terukur dari `vo_ukur.json`**, status [T] sampai G-HUMAN); pace sah bila ≥ 20 unit.
- **Pelafalan:** daftar pelafalan script-forge §2.5 diterapkan pada **teks yang dikirim ke TTS** (ejaan fonetik) **tanpa** mengubah `naskah.txt` kanon; kartu/SRT memakai ejaan kanon (K6 §ejaan TTS vs kartu). Take TTS nondeterministik (lock #45): ukur dan pilih.
- **Bed musik/room tone di bawah seluruh video** (tier 1: `anoisesrc brown → lowpass 300 → volume 0.2`, references/musik-sfx.md §1) + ducking terhadap VO — mencegah **hening digital** pada jeda `[HENING]` (`qc_all` digital_silence FAIL ≥ 0,3 dtk; teruji di smoke). Musik tier 2 mengikuti lock #38–#44 (tercatat di ledger, kelas audio).
- **Loudness — KEPUTUSAN (per proyek, perlu persetujuan pemilik, dicatat `production.json` `loudness_keputusan{I, TP, alasan, tanggal, oleh}`):**
  - Lock #3/#42 (−18 LUFS, TP −3,5; angka −14/−16 dari skill lain "tidak dipakai") **tetap berlaku untuk K1–K8 dan TIDAK diubah**. Lock #3 sendiri menyatakan konflik angka per-proyek dicatat dan diputuskan di gerbang masuk (G-BRIEF); untuk K9 gerbang itu = **G-SCRIPT-IN**.
  - **Usulan K9: −16 LUFS integrated, TP −1,5 dBTP** (`project.json` `loudness`; `k9_tools project --lufs -16 --tp -1.5`; QC: `qc_all --target-lufs -16 --tp-max -1.0`; `qc_all` default tetap −18/−3,0).
  - **Alasan:** (i) YouTube menormalkan ke kisaran −14 LUFS dan umumnya hanya **menurunkan** konten yang lebih keras, bukan menaikkan yang lebih pelan **[A — verifikasi di "Stats for nerds" video uji; angka platform bisa berubah]**; −18 berarti ~4 dB lebih pelan daripada kebanyakan konten dan narasi-saja terdengar lemah di speaker HP. (ii) −14 menyamai platform tetapi memberi ruang puncak sempit setelah encode AAC/ulang-encode YouTube; −16 = kompromi aman. (iii) Narasi bersih berdinamika rendah → LRA 11 cukup. **Pemilik boleh memilih −14 atau tetap −18; keputusan dicatat, bukan diasumsikan agen.**
  - Tidak ada pengecualian diam-diam: bila pemilik menolak usulan, pakai −18/−3,5 (default `render.py`) dan abaikan `--target-lufs`.
- **Ukuran akhir:** H.264 + AAC (192 kbps usulan), 1920×1080, 30 fps. Bitrate video usulan 8 Mbps (pedoman unggah YouTube 1080p30 SDR ≈ 8 Mbps **[A]**); `qc_all --bitrate 8`; bitrate rendah pada stills tetap WARN saja (lock #2).

## 10. Caption: SRT/VTT, bukan burned-in (default) [T]
- **Default K9 = tanpa kartu burned-in.** Subtitle dikirim sebagai **berkas SRT/VTT** ke YouTube (bisa diaktifkan/diterjemah penonton, indeks pencarian, tidak menutup visual). `pause_anchor --script script_cards.json` → `cards.json` (timing `prop`, teks dari naskah kanon, lock #4/#5) → `k9_tools srt --cards cards.json --out teks.srt [--vtt] [--max-chars 42]`. Cue = satu kartu (2–7 kata), baris dibagi ≤ 42 karakter/2 baris.
- **Burned-in opsional** (kartu drawtext/ASS di `project.json`): **belum** didukung bersama `chunk_segments` (bagian 11) dan **belum teruji di 16:9 panjang** (kartu_lint + zona xfade per panel belum diukur skalanya) [T]. Bila dipakai: kartu landscape F11 (size 46, wrap 42, y h−240) hanya untuk K2.
- **Bahasa ganda:** satu SRT per bahasa dari naskah kanon masing-masing; **terjemahan bukan terjemahan mesin otomatis tanpa baca-ulang** (naskah EN dibuat di script-forge, bukan dari SRT ID). `sub_voice_check --lang <bahasa>` (lapis A: kartu = naskah, jalan tanpa whisper).
- Timing `prop` pada VO TTS bersih terbukti pada klip pendek (lock #4) tetapi **belum pada 10 menit** [T]: sampling kartu di G-HUMAN (awal, tengah, akhir tiap bab).

## 11. Render 16:9 panjang [T — hanya bukti sintetis]
Perintah: `k9_tools project …` → `project.json` (1920×1080, 30 fps, `still_fast: true`, `chunk_segments: 8`) → `render.py --config project.json`.
- **`still_fast`** (opt-in): skala 2× sekali lalu loop, alih-alih per frame. Frame identik dengan jalur lama (PSNR ≥ 50 dB, diuji) dan ±2× lebih cepat per still.
- **`chunk_segments: N`** (opt-in; **wajib** untuk video > ~50 dtk atau puluhan segmen): satu perintah ffmpeg dengan puluhan masukan `-loop` **dibunuh OOM di ~52 dtk** (uji 3 menit, 51 shot, VM 7 GB) — celah nyata, bukan teori. Mode ini merender per N segmen lalu `concat` stream-copy; jumlah frame total tidak berubah; di batas kelompok xfade diganti **potong keras** (shot sebelumnya dipendekkan sebesar durasi transisi). Belum mendukung kartu burned-in.
- **Pan Ken Burns** & preflight (pan butuh zoom > 1, focus 0..1) — teruji (merah→biru).
- **Hasil `k9_smoke.py` (sintetis: still uji 2400×1600, VO sinus, bed brown-noise; 2 CPU, ffmpeg 6.1.1):** 3 menit (181,2 dtk, 51 shot, 68 kartu; 8 menit = 141 shot, 188 kartu) → render **112 dtk (0,62× durasi)**, 5436 frame = rencana, qc_all: format/durasi/loudness (−15,97 LUFS)/digital_silence/frame_hitam **PASS**, 184 MB. **8 menit (500,7 dtk, 8,3 mnt)** → render **333 dtk (0,66× durasi)**, qc_all format/durasi/loudness (−16,00 LUFS)/digital_silence/frame_hitam **PASS**, 505 MB (testsrc2 menghasilkan bitrate ±8 Mbps; foto nyata biasanya lebih ringan). Puncak RAM tidak diukur. **Belum diukur:** 10–20 menit nyata, foto resolusi tinggi nyata (JPEG 20 MP lebih berat), klip video stok, kartu burned-in, GPU.
- **Cek frame awal/akhir dan tiap batas kelompok di G-HUMAN** (potong keras muncul di batas kelompok).

## 12. Chapter YouTube, deskripsi, thumbnail [T]
- **Chapter:** `k9_tools chapters --shot-plan conv/shot_plan.json --out bab.txt` → baris `0:00 Judul`. Syarat YouTube **[A — verifikasi]**: mulai `0:00`, ≥ 3 chapter, tiap chapter ≥ 10 dtk. Judul awal dari peta beat (kolom Bab) — **ganti agar tidak membocorkan twist/akhir**; alat memperingatkan bila durasi masih estimasi. **Timestamp wajib dihitung ulang dari video final**, bukan dari estimasi.
- **Deskripsi:** ringkasan jujur + chapter + `attribusi.txt` + sumber fakta (daftar dari lembar fakta script-forge) + catatan "visual ilustrasi AI di bagian X" bila ada + pernyataan sumber arsip.
- **Thumbnail (daftar periksa; semua [T]/[A]):**
  1. 1280×720 (16:9), JPG/PNG, < 2 MB **[A — verifikasi batas terbaru di Studio]**.
  2. Satu titik fokus; teks ≤ 4 kata, terbaca di lebar ~170 px (daftar saran HP); kontras tinggi; jauhi pojok kanan-bawah (stempel durasi).
  3. **Menjanjikan hanya yang ada di video**; tanpa klaim palsu/angka karangan (clickbait → risiko metadata menyesatkan; lock #36).
  4. Aset thumbnail **masuk ledger** (lisensi sama dengan bagian 4); tanpa poster/cuplikan film-TV, tanpa logo merek, tanpa wajah orang nyata dari AI realistis.
  5. AI realistis di thumbnail = ikut keputusan pengungkapan (bagian 6).
  6. Konsisten antar-video **tetapi tidak identik** (bagian 5 butir 4); uji kontras versi grayscale; cek tampilan di mode gelap/terang.
  7. Berkas + sha256 + sumber dicatat di `production-log.md`.
- **Metadata:** judul ≤ ~70 karakter [A], bahasa sesuai video; bahasa ganda = kanal/video terpisah atau trek audio/subtitle terpisah — **keputusan pemilik** [T].

## 13. Doktrin hook — kepemilikan (menyatukan clipper dan script-forge)
- **Untuk K9, doktrin hook dimiliki `script-forge` (v2).** Itu termasuk pembuka "Bayangkan…"/ajakan imersif (script-forge §3.1), struktur beat, penutup. **Clipper tidak menilai isi hook dan tidak menolak sapaan.**
- Lock #34 (larangan sapaan, kalimat pertama nama/peran + taruhan), lock #35 (cek premis ≤ 10 dtk), lock #37 (struktur 0–3/3–10 dtk, ajakan penutup) **dilingkupi ke K2 (klip pendek 9:16)**; tidak berlaku untuk K9. Teks lock tidak diubah; ini pembatasan lingkup yang eksplisit (SKILL.md §3 catatan lingkup).
- **Yang diperiksa clipper pada K9 hanyalah WAKTU** (`k9_tools coverage`, cek `hook_premis_waktu`): produser menetapkan `hook_akhir_id` dan `premis_akhir_id` di `shot_plan.json`; **hook selesai ≤ 15 dtk pertama, premis ≤ 30 dtk** (heuristik [T] untuk long-form). Gagal → kembali ke script-forge (ubah naskah), bukan geser timing.
- Penutup tanpa ajakan/CTA paksaan: mengikuti script-forge (penutup bukan ringkasan moral); CTA lock #37 tidak berlaku.

## 14. Pemetaan gerbang QC [T]
| Gerbang klip (SKILL.md) | Padanan K9 | Isi |
|---|---|---|
| G-BRIEF | **G-SCRIPT-IN** | naskah script-forge TERKUNCI; bahasa; keputusan loudness (§9); suara TTS + override lock #45; `youtube`: judul kerja; tidak ada brief campaign (`brief_audit.py` **tidak dipakai** — spesifik campaign) |
| G-STORY | **G-SHOT** | `shot_plan` terisi: aset di ledger, `narasi_menambah`, hook/premis waktu, label AI; `k9_tools coverage --tahap final` 0 FAIL |
| G-CROP | **G-CROP (ringkas)** | tiap gambar still dilihat di **frame penuh**: teks kunci/wajah tidak terpotong gerak Ken Burns (frame awal DAN akhir), pra-potong 16:9 (lock #10/#20/#22) |
| (ledger) | **G-LISENSI** | `k9_tools ledger` 0 FAIL; sha256 cocok; atribusi terekspor; pengungkapan AI diputuskan |
| G-AUTO | **G-AUTO** | `qc_all --project project.json --duration-range MIN,MAX --target-lufs <keputusan> --tp-max <…> --bitrate 8`: 0 FAIL (format 1920×1080, loudness, hening digital, frame hitam); `sub_voice_check` lapis A (SRT = naskah) |
| G-HUMAN | **G-HUMAN** | tonton **utuh** (bukan sampel); sampling kartu/SRT; urutan: pertanyaan dengar [T] dulu (lock #11), lalu "setuju?"; batas iterasi K8 (2) |
| G-FINAL | **G-FINAL** | G-AUTO ulang pada `final.mp4`; `bab.txt` dihitung ulang; deskripsi + atribusi; keputusan pengungkapan AI dicentang; thumbnail lolos daftar periksa; `production-log.md` + sha256 final, ledger, project |
Aturan lock yang tetap berlaku: #1, #2 (dengan 1920×1080/30), #9/#18, #11, #12 (tanpa kredensial), #20–#24, #30, #43 (lisensi tercatat), #44.

## 15. Pipeline K9 (ringkas)
| Tahap | Aksi | Alat |
|---|---|---|
| K9-S0 | Terima naskah TERKUNCI; putuskan bahasa, suara, loudness (§9) | G-SCRIPT-IN |
| K9-S1 | Konversi (estimasi) → `shot_plan.json` kerangka | `naskah_to_clipper.py` |
| K9-S2 | Cari/buat aset sesuai niat visual; isi ledger + `aset` + `narasi_menambah` + hook/premis | manual + `k9_tools ledger/coverage` |
| K9-S3 | TTS per unit; ukur pace | `tts_batch.py` |
| K9-S4 | Konversi ulang dengan `--vo-dir`; `pause_anchor` → kartu → SRT/VTT; chapter | `naskah_to_clipper.py`, `pause_anchor.py`, `k9_tools srt/chapters` |
| K9-S5 | Bed musik; rakit `project.json`; render draf | `k9_tools project`, `render.py` |
| K9-S6 | QC otomatis; G-HUMAN (tonton utuh) | `qc_all.py`, `sub_voice_check.py` |
| K9-S7 | Revisi (K8) → render final → G-FINAL | `kasus/K8-revisi/K8-revisi.md` |
| K9-S8 | Unggah manual: SRT, chapter, deskripsi+atribusi, **centang pengungkapan AI bila perlu**, thumbnail; publik → verifikasi tayang | pemilik, atau agen atas perintahnya (lock #13); unggah hanya sesudah persetujuan (lock #11) |

## 16. Yang BELUM teruji dan syarat validasi nyata
Semua bagian 3–15 adalah [T]. Untuk menyebut K9 "partially validated" (jangan lebih): ≥ 1 video nyata 3–10 menit dari naskah script-forge TERKUNCI, aset nyata berlisensi dengan ledger lulus, VO dari TTS pilihan pemilik (pace terukur ≥ 20 unit), render penuh dengan angka waktu/RAM nyata, G-AUTO 0 FAIL, G-HUMAN disetujui pemilik, unggah ke YouTube **tanpa** klaim kebijakan yang tidak terduga (cek status monetisasi/"limited ads"/pengungkapan AI), dan loudness terukur di "Stats for nerds". Terbuka secara khusus: render 10–20 menit nyata; foto beresolusi tinggi; bahasa Inggris (pace, `--lang en`); burned-in landscape panjang; efek dua kanal sekaligus (ID+EN) terhadap kebijakan "inauthentic"; apakah heuristik 5.1–5.4 sejalan dengan tinjauan YouTube nyata.

## 17. Dilarang (K9)
Menyebut K9 production grade/valid/"aman monetisasi"; memakai klip kreator lain atau film/TV; memakai aset tanpa baris ledger; mengisi `ai.realistis` dengan default tanpa melihat gambar; melewatkan label/pengungkapan AI untuk visual realistis; menghasilkan video dari naskah BELUM terkunci; memakai chapter/durasi estimasi untuk unggah; mengimpor pace Helio ke bahasa/suara lain; mengubah lock #3/#34–#37/#42 (lingkup K9 hanya lewat bagian 9 dan 13 dokumen ini); menandai "narasi_menambah" asal-isi supaya QC lolos; menggandakan satu gambar untuk menambal durasi shot; membuat 2+ video dengan struktur/aset/intro identik berturut-turut tanpa catatan alasan.
