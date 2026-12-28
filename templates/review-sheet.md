# Review sheet (G-HUMAN) — <ID_PRODUKSI> · versi V<N>

Diisi agen sebelum diberikan ke user; user mengisi kolom keputusan. **Tidak ada status "selesai" tanpa persetujuan eksplisit user.**

## 1. Paket yang ditunjukkan
- File draft/final: `<nama>.mp4` (durasi `<..>` dtk) · frame bukti: `qc_frames/`
- Hasil otomatis: `qc_report.json` (FAIL = <n>), `svc_report.json` (FAIL = <n>)
- Ringkasan cerita 1 kalimat: premis awal ≤3 dtk (film/campaign) / premis lengkap ≤10 dtk (naskah K2): "<...>"
- Hook (detik berapa, apa): "<...>"

## 2. Pertanyaan untuk user (jawab ya/tidak + catatan)
| # | Pertanyaan | Jawaban |
|---|---|---|
| 1 | Hook terasa seperti hook (pertanyaan/momen dari cerita), bukan kartu pernyataan? | |
| 2 | Premis awal tokoh+taruhan jelas ≤3 dtk (film/campaign), atau premis lengkap ≤10 dtk (naskah K2)? | |
| 3 | Ukuran & posisi subtitle nyaman; tidak menutupi objek kunci? | |
| 4 | Teks kartu sama dengan yang diucapkan? | |
| 5 | Tiap kartu judul/kover sempat terbaca? | |
| 6 | Tidak ada suara/adegan terpotong; scene akhir utuh? | |
| 7 | Crop/komposisi tidak terlihat tempelan; wajah/objek tidak terpotong? | |
| 8 | Angka/teks di layar benar (jika ada)? | |
| 9 | Overlay hook: tampak utuh di frame 0 file final, klaimnya terbukti di footage (`sumber_klaim`), tidak terbaca seperti kutipan dialog? (N/A bila tanpa overlay) | |

### 2b. Tambahan untuk K3 (klip highlight dari video panjang) — hapus bila bukan K3
| # | Pertanyaan | Jawaban |
|---|---|---|
| K3-1 | Detik pertama sudah momen/kalimat kuat dari sumber (tanpa pemanasan)? | |
| K3-2 | Klip berakhir di pikiran utuh/punchline, tidak menggantung? | |
| K3-3 | Gambar sesuai dengan yang diucapkan (cek contact sheet `moments.json`)? | |
| K3-4 | Tidak ada jendela aplikasi lain, info pribadi, atau konten eksplisit tersisa di layar? | |
| K3-5 | Caption mengikuti napas/jeda pembicara (tidak mendahului atau terlambat)? | |
| K3-6 | Kata kunci berwarna (bila sudah dirender) jatuh di kata yang tepat? Jika belum dirender: tandai "belum berlaku" | |
| K3-7 | Tidak ada watermark/judul permanen/logo kecuali brief memintanya? | |
| K3-8 | Momen yang diminta tetapi tidak ada di sumber sudah dilaporkan (bukan dipalsukan)? | |

## 2a. Pertanyaan dengar [T] — DIISI DULU, DI ATAS KOLOM PERSETUJUAN (F7-23, lock #11)

Verifikasi ASR-ganda (S3, F7-8 + F7-6): 2 model ASR berbeda; kata yang tidak disepakati = [T],
dilarang ditebak dari konteks (bukti K1 v1: 2 dari 4 tebakan konteks ternyata salah).
Tulis tiap kata [T] di sini beserta detiknya. **Persetujuan di §5 TIDAK SAH selama ada baris
berstatus TERBUKA di bawah ini** — agen menanyakan [T] dulu, baru meminta "setuju?".
`brief_audit.py --review-sheet` membaca tabel ini: baris TERBUKA = PENDING (G-FINAL tertahan).
Status diisi produser dari jawaban telinga user: `TERTUTUP — <putusan>` / `DIJAWAB — <putusan>`.
Bila tidak ada kata [T]: hapus tabel, tulis "Tidak ada pertanyaan dengar — kedua ASR sepakat."

| # | Detik | Kata yang didengar (ASR 1) | ASR 2 mendengar | Pertanyaan | Putusan telinga user | Status |
|---|---|---|---|---|---|---|
| 1 | | | | | | TERBUKA |

## 2c. QC tonton [T] (v0.12.3, `references/taste-sambungan-qc.md` §4) — diisi sebelum §5

Checklist cara menonton, bukan ambang mesin: `brief_audit.py` tidak membaca bagian ini.
Butir gagal = bahan K8; butir tidak berlaku = tulis N/A + alasan, jangan dikosongkan.

| # | Uji | Cara | Hasil (lulus/gagal/N/A + bukti detik) |
|---|---|---|---|
| T1 | Mute test | Tonton tanpa suara: hook + premis terbaca dari gambar/kartu? | |
| T2 | Audio-only | Dengar tanpa gambar: cerita utuh, ucapan tidak terpotong, sambungan bunyi tidak melompat? | |
| T3 | Small-screen | Tonton ±360 px: kartu terbaca (terutama 6–7 kata), objek kunci tidak hilang? | |
| T4 | Hold payoff | Payoff mendarat sebelum ajakan/end card? Pilihan ending tercatat (`brief.json` `ending`)? | |
| T5 | What-breaks | Tiap SFX/zoom/kartu aksen/cut tambahan: apa yang rusak bila dibuang? Kosong = buang | |
| T6 | Sambungan | Tidak ada lompatan mata/gerak tak tercatat di decision log? | |
| T7 | Contact sheet (v0.13.0) | `taste_check.py lembar` 12–24 frame, baca 10 dtk: hook sampai payoff bisa diceritakan ulang? | |
| T8 | Frame beku | Hentikan di awal, tiap beat, dan payoff: satu subjek jelas per frame? | |
| T9 | Silent-cut | Tanpa musik, potongan tetap terasa wajar? (N/A bila tanpa musik) | |
| T10 | Tanpa transisi | Tiap transisi dicabut: clean cut sama baiknya? Ya = pakai clean cut | |
| T11 | Peta bocor | Detik ingin menggeser + kelas `kosong`/`berulang`/`membingungkan`/`datar` | |

Penilai T1–T11 = agen dan/atau user pada uji internal; tidak ada uji tonton dingin/penonton asing. Salin T1, T2, T7, T8, T11 ke `decision-log.json`
(`uji_tonton`, `bocor`); `qc_all` memberi WARN bila kosong. Aturan: `references/editing-hook-cut-transisi.md` §7.

## 2d. Skor empat kanal [T] (v0.24.0, `references/editing-hook-cut-transisi.md` §7a) — sesudah render, sebelum §5

Empat kanal dinilai terpisah, urutan visual → audio → naskah → gabungan. Tiap kanal 0–100
(empat butir @25), lolos ≥60 tanpa veto. **Tidak ada skor total**; vonis klip mengikuti kanal
terburuk, ditulis sebagai vektor. `belum_dinilai` ≠ lolos; `tidak_berlaku` wajib alasan.
Salin ke `decision-log.json` blok `kanal`; cek `kanal_lengkap`/`kanal_gagal`/`segmen_visual` hanya WARN.

| Kanal | Sampel | Butir @25 | Skor | Vonis (lolos/tahan/belum_dinilai/tidak_berlaku) | Bukti / disposisi bila tahan |
|---|---|---|---|---|---|
| naskah (transkrip) | kata saja, tanpa gambar/overlay | premis / rantai sebab / payoff / berdiri sendiri | | | |
| audio | audio-only | jelas / sambungan / energi / pembicara dikenali | | | |
| visual | render bersih tanpa overlay/subtitle, per segmen | subjek terbaca / ada peristiwa / sebab terlihat / tanpa ulangan | | | bukti frame: |
| gabungan | final utuh | gambar↔ucapan / timing / teks terbaca / judul+payoff | | | |

Vektor vonis: `naskah … / audio … / visual … / gabungan …` — kanal terburuk menentukan TAHAN/lolos editorial.

### Tabel segmen visual gagal — satu baris per segmen, wajib
Lihat tiap shot tanpa suara (frame penuh, bukan contact sheet 1 fps). Segmen menerus ≥0,5 dtk
yang tidak menyampaikan apa-apa (di luar end card) = **veto visual**, walau skor visual ≥60.
Kandidat mesin (`segmen_visual`: entropi rendah, sumber ganda, shot sangat pendek) yang tidak
gagal tetap dicatat di `kandidat_dilihat` decision log dengan putusan + bukti frame.
Bila tidak ada segmen gagal: tulis "Tidak ada segmen visual gagal — semua shot dilihat frame penuh."

| Dari (dtk) | Sampai (dtk) | Lama | Alasan tidak menyampaikan apa-apa | Bukti frame | Disposisi (ganti gambar/diterima/ditahan + alasan) |
|---|---|---|---|---|---|
| | | | | | |

### Tabel subjek_wajib per shot — §7a.7(a), diisi dari frame sumber penuh sebelum crop
Satu baris per shot. `subjek_wajib` = siapa/apa yang melakukan aksi beat itu (+ sasarannya
bila hubungan keduanya adalah informasinya), ditetapkan dari frame sumber penuh, bukan
sesudah melihat hasil crop. Periksa frame final awal/tengah/akhir/puncak aksi (shot ber-pan
minimal 4 fps). Wajah subjek wajib terpotong oleh reframe kita = TAHAN posting editorial;
tanpa bukti frame = TIDAK TERVERIFIKASI, bukan lolos. Salin ke decision log `subjek_wajib`.

| Shot / rentang final (dtk) | subjek_wajib (dari frame sumber penuh) | Sasaran | Frame diperiksa (awal/tengah/akhir/puncak) | Vonis reframe + bukti frame |
|---|---|---|---|---|
| | | | | |

### Waktu reaksi terbaca — §7a.7(b)
Ukur dari frame pertama reaksi terbaca sampai frame terakhir sebelum cut/fade ke end card.
Lama tahan dan syarat alasan+bukti emosi selesai mengikuti §7a.7(b); tambahan durasi harus
gerak reaksi asli. Salin ke decision log `kelengkapan.reaksi_payoff`.

| Tokoh reaksi | Terbaca mulai (dtk) | Selesai (dtk) | Lama (dtk) | Alasan + bukti emosi selesai (bila disyaratkan §7a.7(b)) / tidak_berlaku_alasan |
|---|---|---|---|---|
| | | | | |

### Tabel rantai_sebab — §7a.7(c), disusun dari menonton render per shot
Satu baris per perubahan keadaan yang dibutuhkan untuk mengikuti cerita. Entri templat/
berbunyi sama antar sambungan dihitung kosong. Salin ke decision log `rantai_sebab`.

| Akibat + detik | Sebab + detik | terlihat / terdengar | Bukti frame |
|---|---|---|---|
| | | | |

### Inventaris beat rantai payoff + uji mundur — §7a.7(c) [T v0.28.0]
Dibekukan sebelum mengubah `project.json` dari gabungan `rantai_sebab` semua versi
sebelumnya + keluhan pemilik verbatim + contoh gagal. Beat kontak wajib
sebelum/perubahan/hasil pada strip ≥8 fps render final yang diperiksa visual (satu
frame hanya keadaan); shot pembawa satu-satunya tidak boleh dibuang/dipotong demi
ritme/durasi. Hilang/berkurang/bukti tak menunjukkan klaim vs versi terbaik = TAHAN;
hanya pemilik menerima pelanggaran tertulis. Salin ke decision log `inventaris_beat`.

| ID beat | Pelaku–aksi–sasaran | Sumber {berkas,dari,sampai} | Rentang final + bukti_detik | Strip ≥8 fps (kontak) | Uji mundur vs versi terbaik |
|---|---|---|---|---|---|
| | | | | | utuh/berkurang/hilang/diganti |

### Klip produk/generatif — `naskah-produk.md` §9 [T v0.30.0], hapus bila bukan produk
Salin ke decision log `produk`/`klaim`/`bukti_produk`; cek WARN `naskah_produk`.

| Baris VO/overlay/caption | Kutipan sumber verbatim | Status (PASS/PASS-satu-sumber/NON-FACT/UNVERIFIED) | Lebih kuat dari sumber? |
|---|---|---|---|
| | | | tidak (ya = veto kanal naskah) |

| Segmen bukti produk (dari–sampai dtk) | Jenis (produk_asli/reference_resmi/generatif_berlabel/ilustrasi) | Input → hasil terlihat? | Bukti frame + video_sha256 cocok final? |
|---|---|---|---|
| | | | |

Tanpa minimal satu segmen input → hasil produk asli/reference resmi = **TAHAN veto visual**;
generatif/ilustrasi berlabel saja tidak lolos (pengecualian hanya brief eksplisit/pemilik tertulis: ___).
Gaya visual buatan sendiri: belum_dinilai = TAHAN / dinilai_pemilik atas frame contoh ___ / ditolak_pemilik tetap ditolak.
Lock #34 tiga kandidat pembuka + lock #37 struktur/napas: ___

Napas sambungan antar kalimat — §7a.7(e): tiap sambungan sumber tak menerus catat jeda terukur (waveform/dua ASR terpetakan, bukan kartu/crossfade) + jalan sahnya (napas/reaksi asli, L-cut reaksi, atau pengecualian sempit beralasan konkret); jeda <0,30 dtk tanpa itu = TAHAN. Cek mesin `napas_sambungan` hanya WARN.

Selisih sumber suara-gambar yang wajib dicatat menurut §7a.7(d): tulis rentang + selisih +
alasan ucapan tetap milik adegan yang tampak di decision log `selisih_sumber` (dan baris
disposisi §4b bila mesin WARN). Tanpa catatan = TAHAN posting editorial.

## 3. Butir keluhan (K8) — satu baris per keluhan
| ID | Kata-kata user | Berkas data yang diubah | Perubahan (detik, bukti) | Status |
|---|---|---|---|---|
| V<N>-01 | | | | |

## 4. Regresi
Butir dari versi sebelumnya yang diperiksa ulang: <daftar ID> — semua tetap terselesaikan? ya/tidak.

## 4b. Disposisi WARN QC [T v0.23.4] — satu baris per WARN, wajib
| ID cek WARN | Disposisi (diterima/diperbaiki/ditahan/PENDING) + alasan + detik | 
|---|---|
| | |

## 5. Keputusan
☐ DISETUJUI (lanjut S11) ☐ DITOLAK (kembali ke K8) — oleh: user · tanggal/jam: <..>
