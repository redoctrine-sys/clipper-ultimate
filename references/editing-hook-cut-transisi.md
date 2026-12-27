# Editing: hook, cut, transisi, subtitle, bunyi, QC retensi [T] (v0.13.0)

> **Status: [T], belum teruji produksi.** Ditulis 27 Des 2026 dari sintesis skill editing (§10), dengan kata sendiri.
> Tidak ada lock §3 SKILL.md yang berubah. Dokumen ini memperdalam `taste-sambungan-qc.md` (beat map, ending, loop
> pasca-posting tetap di sana) dan memberinya cek mesin `scripts/taste_check.py`, yang dipanggil `qc_all.py`.
>
> **Semua cek taste hanya PASS/WARN.** Hanya dua cek yang bisa FAIL, dan keduanya larangan brief, bukan taste (§8).
> Angka di sini berasal dari opini editor atau usulan uji, bukan dari data retensi kita.

## 0. Urutan menang bila bertabrakan
1. Brief campaign (footage resmi, tanpa AI edit, tanpa musik/SFX/VO tambahan, logo dan end card utuh) dan keputusan pemilik.
2. Lock §3 SKILL.md: verbatim (#5), kartu 2–7 kata (#4), beat bukan tiap shot (#17), tiga pembuka (#34), musik/SFX (#38–#44), loudness.
3. Dokumen ini.

## 1. Alur kerja singkat
| Tahap | Dikerjakan | Dicatat di decision log |
|---|---|---|
| S0 | nyatakan larangan `prohibitions.audio_tambahan` / `efek_tambahan`; daftar `footage.berkas_resmi`; `area_aman` | – |
| S4 | payoff, lalu rantai pertanyaan, lalu ≥3 kandidat hook berskor | `hook` |
| S4–S5 | assembly clean cut, periksa dua sisi tiap potongan | `sambungan` |
| S6 | dengar tanpa gambar; tetapkan jenis tiap hening | `hening` |
| S7 | pemenggalan A/B bila ragu; area aman | `ab_subtitle` |
| S9 | `qc_all --project … --brief … --cards …` | – |
| S10 | lima cara menonton oleh orang selain pembuat draf | `uji_tonton`, `bocor` |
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

Cek: `hook_kandidat`.

## 3. Cut
1. **Audit arah mata.** Bandingkan frame terakhir A dengan frame pertama B, isi `mata_a` dan `mata_b` (titik perhatian x,y, 0–1). Mesin memeriksa bahwa keduanya diisi; penilaiannya tetap dengan mata. [02]
2. **Tangga perbaikan**: geser titik potong beberapa frame → baru ganti shot → baru ubah urutan. Transisi bukan obat arah mata. [02]
3. **Potong saat gerak masih berjalan** dan teruskan geraknya di shot berikut. Pecah aksi menjadi mulai, proses, titik balik, selesai; buang fase yang tidak menambah apa pun. Jangan mengarang gerak dengan zoom. [01]
4. **Sambungan ragu**: buat kandidat ±6 dan ±12 frame. Nilai *movement* dan *story* tanpa suara, *rhythm* tanpa gambar, *emotion* saat diputar penuh. Catat `dipilih_frame` dan `faktor_kalah`. [04]
5. **Dialog**: jangan memotong di tengah kata, dan jangan menyambung dua ucapan sehingga maknanya berubah. `potong_kata` memberi WARN bila dua ASR sepakat ujung potongan ada di dalam kata. Waktu ASR kasar, jadi WARN berarti dengar ulang. [31]
6. **Lagu resmi**: potong di akhir frasa atau downbeat struktural, bukan di tiap ketukan. Isi `lagu: true` dan `frasa_s`; lebih dari 2 frame = WARN. Tanpa SFX di atas penampilan. [28, 37]
7. **Tiap potongan ada di log**, dengan alasan. Sambungan yang sumbernya menerus bukan potongan dan tidak perlu dicatat.

Cek: `sambungan`, `potong_kata`.

## 4. Transisi
1. **Default clean cut.** Kunci assembly tanpa transisi dulu. [06]
2. **Uji tanpa transisi**: bila clean cut sama baiknya, pakai clean cut. Hasilnya ditulis di `uji_tanpa`. [06, 29]
3. **Alasan sah**: kontinuitas, pindah tempat/waktu, sebab-akibat, reveal, emosi/sudut pandang, tanda ritme. "Biar keren" dan "menutup potongan jelek" tidak sah. Lebih dari 2–3 jenis transisi per klip = tinjau ulang. [06]
4. **Match cut** [07, opini editor]: beda pusat ≤2% lebar frame dan beda arah ≤15°. Bentuk, ukuran, dan kecepatan diperiksa dengan mata.
5. **Kecepatan** [08]: rasio gerak masuk÷keluar 0,8–1,25. **Tanpa speed ramp pada dialog atau lagu**; konflik arah tidak ditutup dengan ramp.
6. **Campaign film**: transisi hanya yang sudah ada di footage resmi. Setel `prohibitions.efek_tambahan: true`; fade, xfade, parallax, atau reveal dari render menjadi FAIL.

Cek: `sambungan`, `efek_tambahan`.

## 5. Subtitle dan sinyal
1. **Satu sinyal, satu ide** [24]: overlay tidak mengulang subtitle yang tampil bersamaan; maksimal satu kata kunci berwarna per kartu. Cek: `sinyal_tunggal`.
2. **Pemenggalan A/B**: jeda 0,30 dtk (A) lawan 0,60 dtk (B). `taste_check.py penggal --asr transkrip.json` mencetak jumlah kartu, kartu satu kata, dan kartu di bawah 1 dtk. Hasilnya **kandidat**; kartu dialog tetap disusun dari jeda yang didengar (lock #4). Catat pilihan di `ab_subtitle`.
3. **Area aman** 1080×1920, preset `gabungan`: atas 270, bawah 480, kanan 173, kiri 60 px. Ini angka terketat dari dua repo skill, **bukan dokumen resmi platform**. Nama `tiktok`, `instagram`, `youtube_shorts`, dan `facebook` memakai angka yang sama sampai dikalibrasi dengan tangkapan layar. Ganti lewat `area_aman` (nama preset atau objek). Cek: `area_aman`.
   - `y: h-280` bawaan `project.example.json` melewati batas bawah ini. Itu gaya yang pernah diterima user, jadi hasilnya WARN dan gaya bawaan tidak diubah.
4. **Kontras** ≥4,5:1 antara warna teks dan latar nyata di file final. Garis tepi huruf tidak dihitung; kartu ASS tidak diperiksa. Cek: `kontras_teks`.

## 6. Bunyi sumber dan hening
1. **Dengar tanpa gambar dulu** (radio edit). Bila cerita tidak terdengar, perbaiki susunan sebelum gambar. [15]
2. **Tiap hening ≥0,5 dtk punya jenis** [34]: `diegetik` (dunia cerita memang sunyi), `menarik_perhatian`, `sebelum_bunyi_penting`, `subjektif` (sudut pandang tokoh), `teredam`. Jenis yang sama dua kali berturut-turut = WARN. Lock #3 soal digital silence tetap berlaku. Cek: `hening_jenis`.
3. **Silent-cut test**: tonton tanpa musik. Bila potongan mendadak terasa mekanis, musiklah yang bekerja dan potongannya perlu diperbaiki. [34]
4. **J/L-cut dari audio resmi**: `src_in`/`at` item `role: source` boleh mendahului atau melewati gambar. Ambience hanya dari footage resmi.
5. **Brief ketat**: setel `prohibitions.audio_tambahan: true`. Item `music`, `sfx`, atau `vo` = FAIL. Berkas `source` yang tidak tampil sebagai gambar dan tidak ada di `footage.berkas_resmi` = WARN.

## 7. QC taste dan retensi
1. **Lima cara menonton** (`uji_tonton`): normal, mute, audio-only, frame beku, contact sheet. `taste_check.py tonton` membuat salinan mute dan audio-only. [20, 37]
2. **Contact sheet 12–24 frame**: `taste_check.py lembar`. Baca 10 detik, lalu ceritakan ulang klipnya. Lembar tidak menilai ritme atau bunyi, dan tidak membuktikan teks terbaca (lock #20). [20]
3. **Penilai bukan pembuat draf.** Agen tidak menilai drafnya sendiri; `penilai: agen` = WARN. [37]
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
| K1 trailer | §2 penuh; J/L-cut resmi; brief ketat §4.6 dan §6.5 | musik/SFX/efek tambahan |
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
Jeda 0,30 dan area aman: `claude-shorts-skills`; jeda 0,60, area aman, dan kontras 4,5:1: `reel-skills`. Atribusi: `THIRD_PARTY_LICENSES.md` #34–#36.

## 12. Batas yang diketahui
- Mesin memeriksa bahwa keputusan **tercatat dan konsisten**, bukan bahwa keputusan itu bagus. Koordinat mata, skor, dan alasan diisi manusia atau agen dan bisa salah.
- `potong_kata` butuh waktu per kata dari dua ASR (`transkrip_qc`); tanpa itu hasilnya WARN "TIDAK DIPERIKSA".
- `kontras_teks` mengambil sampel dua saat per kartu (maks 30 kartu).
- Belum ada klip yang diproduksi dari awal dengan aturan ini.
