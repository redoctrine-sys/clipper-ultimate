# Taste sambungan, QC tonton, dan loop pasca-posting [T] (v0.12.3)

> **Status: [T] — belum teruji produksi.** Ditulis 22 Des 2026 dari review
> clipper-ultimate v0.12.2 dengan lensa repo `beegnyc-editing-taste` milik
> sendiri (metode ditulis ulang kata kita; tidak ada teks/kode disalin).
> Review itu menilai taste clipper 7/10: kuat di janji–pembayaran +
> integritas + disiplin bukti, lemah di rasa sambungan. Dokumen ini menutup
> gap-nya sebagai **usulan uji**, mengikuti tata kelola clipper (§2.6–2.8
> SKILL.md).
>
> **Yang TIDAK berubah:** tidak ada lock §3 yang diubah. Angka dari lensa
> luar yang bertanda [usulan uji]/[opini editor] (info baru 2–5 dtk, hold
> kartu N/3+1, hold reaksi 0,5–1,5 dtk, benchmark retensi kreator lain)
> **bukan gerbang** — hanya titik awal uji di materi campaign sendiri.
> Pace VO lock #45, loudness lock #42, SFX hemat lock #41 tetap menang.

> **v0.13.0:** cara mencari hook, tangga cut, transisi, sinyal, hening, peta bocor, dan cek mesinnya (WARN) ada di
> `editing-hook-cut-transisi.md`. Dokumen ini tetap berlaku untuk beat map, ending, beban baca, dan loop pasca-posting.
> Decision log §7 kini berkas `decision-log.json`; `production-log.md` memuat ringkasannya.

## 1. Beat map tertulis wajib di S4 (fondasi)

Beat selama ini hidup sebagai batas `--cuts` (lock #17) dan struktur naskah
(lock #37), tapi perubahan per beat tidak ditulis. Mulai v0.12.3 [T], S4
menghasilkan beat map tertulis satu baris per beat di `production-log.md`
(templat: bagian "Beat map + decision log taste"):

| Beat | Detik | Perubahan tahu/rasa (1 kalimat) | What-breaks bila beat ini dibuang |
|---|---|---|---|

- Beat yang what-breaks-nya kosong = eksposisi; potong (sudah doktrin
  `naskah-hook.md` §6 — kini dibuktikan tertulis, bukan di kepala).
- Beat map adalah alat G-STORY: reviewer membaca perubahan, bukan hanya
  mendengar naskah.
- Satu gagasan per beat tetap berlaku (lock #37).

## 2. Sambungan: aliran mata dan titik cut (G1)

Clipper mengatur *di mana* beat, belum *bagaimana sambungan terasa*.
Aturan uji [T] untuk tiap sambungan antar-beat/shot yang bukan xfade panel:

1. **Dua sisi cut diperiksa**: frame terakhir A vs frame pertama B —
   titik perhatian (wajah/objek/kartu) tidak melompat tanpa alasan cerita;
   arah gerak tidak berbalik diam-diam.
2. **Cut di tengah gerakan** lebih disukai daripada cut di diam, bila
   gerakan memang ada di sumber; jangan mengarang gerakan (zoom/pan
   dekoratif tanpa beat baru = anti-pattern, §10).
3. **Sambungan ragu**: buat 2–3 kandidat titik cut, tonton ketiganya,
   catat yang dipilih + kenapa di decision log (§7). Satu variabel per
   revisi tetap berlaku (K8).
4. **Faktor yang dikorbankan dicatat**: bila sambungan memaksa memilih
   antara gerak, ritme, cerita, emosi — tulis mana yang kalah dan kenapa.
   Tanpa catatan, revisi berikutnya mengulang tebakan yang sama.
5. **Hold reaksi** sesudah kalimat/pengungkapan besar: beri napas
   0,5–1,5 dtk [usulan uji] sebelum cut berikutnya, terutama K3/K4
   (atribusi sudah diatur; hold-nya belum). Angka ini titik awal uji,
   bukan lantai QC.

Uji pertama yang disarankan: satu produksi K1 atau K4, semua sambungan
dicatat; nilai di G-HUMAN apakah checklist ini menangkap cacat yang
sebelumnya lolos gate mesin.

## 3. Bunyi sebagai struktur: sound bridge, beat accent, radio edit (G2)

Detail dan batas tier/lisensi tetap di `musik-sfx.md` (lock #38–#44);
bagian ini hanya cara bunyi mengunci edit. Semua [T]:

- **Sound bridge**: suara beat berikut masuk sedikit lebih dulu (J-cut
  bunyi), atau ambience/bed kontinu melewati cut, supaya sambungan
  gambar tidak terasa putus. Jangan menambal sambungan buruk dengan
  whoosh tambahan — kuota SFX lock #41 tidak naik.
- **Beat accent**: kata kunci/payoff mendarat di ketukan musik bila musik
  memang ada; sebaliknya jangan potong kamera di tiap ketukan — aksen
  untuk momen, bukan metronom.
- **Radio edit untuk K3/K4**: susun struktur bunyi dulu (ucapan utuh,
  jeda, reaksi) baru gambar mengikuti; klip dialog yang gambarnya
  dipotong mengikuti bunyi lebih jarang melompat daripada sebaliknya.
- **What-breaks bed**: tiap bed tier 1/2 menjawab "beat apa yang dibawa
  bunyi ini?" Bila jawabannya kosong, sunyi/ambience sumber lebih jujur
  (sejalan lock #41: sunyi > SFX salah). Tier 2 tetap belum tervalidasi
  produksi (T-M2 di `musik-sfx.md` §11) — sound bridge tidak mengubah
  status tier mana pun.

## 4. QC tonton terstruktur (G3) — checklist, bukan ambang baru

G-HUMAN tetap gerbang manusia (lock #11); yang ditambah adalah cara
menontonnya. Checklist ada di `templates/review-sheet.md` §2c dan diisi
sebelum meminta persetujuan; butir yang tidak berlaku ditandai N/A
beralasan, bukan dikosongkan.

1. **Mute test**: tonton tanpa suara — hook dan premis terbaca dari
   gambar + kartu? (Hook tiga lapis `naskah-hook.md` §1 menuntut ini;
   K5 §6 sudah mensyaratkannya untuk hook visual, kini untuk semua kasus.)
2. **Audio-only**: dengar tanpa gambar — cerita utuh, tidak ada ucapan
   terpotong, sambungan bunyi tidak melompat.
3. **Small-screen**: tonton ±360 px lebar — kartu terbaca, wajah/objek
   kunci tidak hilang, keyword berwarna (bila ada) tetap satu pop.
4. **Hold payoff**: payoff sempat mendarat sebelum ajakan/end card
   meminjamnya (lihat §5).
5. **What-breaks per elemen**: tiap SFX, zoom, kartu aksen, dan cut
   tambahan menjawab "apa yang rusak bila ini dibuang?" Kosong = buang.
6. **Sambungan**: tidak ada lompatan mata/gerak yang tidak tercatat di
   decision log (§2).
7. **Audit checklist brief (wajib, v0.33.5)**: tiap butir checklist
   brief lengkap yang diekstrak sebelum produksi (playbook §2
   langkah 0 butir 4) diaudit satu per satu terhadap file final —
   lane/format, durasi, sumber footage, teks overlay, official
   sound + mode, hashtag/tag, larangan. Buktinya per butir
   (detik/frame/field), bukan kesan umum "sudah sesuai brief".
   Butir gagal atau belum terbukti = TAHAN; brief lengkap belum
   pernah dibaca = QC ini tidak bisa jalan dan klip tidak boleh
   disebut siap/posting. Dasar: XG/Womack/Weeknd Performance
   28 Des 2026 diproduksi dari brief publik, pelanggaran lane/
   sumber footage baru ketahuan sesudah join + baca brief lengkap.
   Klip musik (K10) auditnya WAJIB mencakup tiga butir bawaan —
   banner persisten judul—penyanyi (frame awal/tengah/akhir),
   subtitle lirik tersinkron di bawah, potong di batas frasa lirik
   selesai (detik jendela vs baris lirik utuh terakhir) — brief
   diam soal teks bukan alasan membuangnya; hanya larangan
   eksplisit brief yang tertulis di checklist yang mengecualikan
   (preventif v0.33.7; recreate Dropbox 28 Des 2026 malam gagal
   ketiganya dan ditolak pemilik).
8. **Skor empat jalur wajib sebelum lapor siap (v0.33.11).** Sesudah
   audit brief butir 7, tiap klip final dinilai empat kanal terpisah
   (`editing-hook-cut-transisi.md` §7a, urutan visual per segmen →
   audio → naskah → gabungan; empat butir @25 per kanal; lolos ≥60
   tanpa veto; TANPA skor total; vonis = kanal terburuk sebagai
   vektor). Laporan siap/beres/lolos tanpa vektor empat kanal per
   klip dilarang: audit brief, ffprobe, dan sheet frame bukan
   pengganti penilaian empat jalur. Kanal `belum_dinilai` (termasuk
   audio yang tidak didengar penilai) = TAHAN, bukan lolos; kanal
   `tidak_berlaku` wajib alasan tertulis. Acuan yang dipakai wajib
   dibaca dari repo pada sesi itu (SKILL.md §2 Prinsip 10) — jangan
   menilai dari ingatan/anggapan. Dasar: 29 Des 2026 enam klip
   Deadmau5/TYGA/Subtrax dilaporkan beres 6/6 hanya dari audit
   brief, empat jalur belum dinilai, pemilik yang menangkapnya.
9. **Gerbang posting tunggal (v0.33.12).** Butir 7–8 di atas bukan
   checklist lepas: keduanya masuk satu formulir gerbang posting
   per klip × per platform bersama caption final persis,
   resolusi/bitrate `ffprobe`, official sound + mode, dan
   akun/privasi/submit (`templates/posting-checklist.md`, SKILL.md
   §2 Prinsip 11). Formulir terisi bukti sebelum upload dibuka/
   didelegasikan; bukti kosong = dilarang posting. Dasar: pemilik
   harus mengingatkan caption dan resolusi IG satu-satu di tengah
   posting 29 Des 2026.

Checklist ini kertas: `brief_audit.py` tidak membacanya (ia hanya membaca
§2a pertanyaan dengar). Sejak v0.13.0 `qc_all` memberi WARN bila hasil
tontonnya belum disalin ke `decision-log.json`. Kegagalan butir = bahan K8,
bukan FAIL otomatis — sampai ada bukti produksi yang membenarkan gerbang.

## 5. Ending dipilih sadar (G5)

Lock #37 (3 dtk terakhir payoff + satu ajakan) dan lock #27 (end card
≥1,5 dtk) tidak berubah. Yang ditambah [T]: pilihan ending **dicatat**
di `brief.json` field `ending` (skema: `templates/brief.schema.json`)
dan di production-log, dipilih dari:

- `loop_visual` / `loop_audio` / `loop_pertanyaan` — akhir menyambung ke
  awal (gambar, bunyi, atau pertanyaan yang sama);
- `cliff` — berhenti di pertanyaan terbuka yang jujur (bukan clickbait,
  lock #36);
- `payoff_guillotine` — berakhir tepat saat payoff mendarat, tanpa ekor;
- `end_card_brief` — end card/title karena brief mewajibkan (default
  campaign selama ini; kini tercatat sebagai keputusan, bukan kebiasaan).

Hold payoff sebelum ajakan diuji di QC tonton §4 butir 4. Bila brief
mewajibkan end card, pilihan lain tidak dipakai — catat `end_card_brief`
+ rujukan butir briefnya.

## 6. Beban baca kartu (G6)

Timing kartu terkalibrasi (lock #4: 2–7 kata, lantai 1,0 dtk, celah
0,04) tidak berubah. Tambahan uji [T]:

- Kartu panjang (6–7 kata) pada lantai 1,0 dtk berisiko belum terbaca:
  periksa di small-screen test (§4.3); bila ragu, belah kartu atau tahan
  sesudah ucapan (urutan penyelesaian lock #26), jangan naikkan lantai
  untuk semua kartu. Rumus hold N/3+1 dari lensa luar = [opini editor],
  titik awal perbandingan saja, bukan aturan.
- Label/judul di layar tidak menduplikasi isi kartu caption yang sedang
  tampil; satu pop per momen (keyword berwarna ASS tetap eksperimental,
  lock #32 — jangan jadi dekorasi tanpa what-breaks).
- Kartu tidak menutup mulut/mata/reaksi yang sedang jadi beat
  (perluasan lock #25 dari figur/teks poster ke reaksi).

## 7. Decision log taste (G8)

Satu halaman per klip di `production-log.md`: beat map (§1), sambungan
ragu + kandidat yang kalah (§2.3), faktor dikorbankan (§2.4), varian
hook yang kalah dan kenapa (3 pembuka lock #34 kini terhubung ke hasil),
pilihan ending (§5), dan sesudah posting: diagnosis bocor + variabel
yang akan diubah berikutnya (§8). Tujuannya akumulasi: revisi K8 dan
produksi berikutnya membaca keputusan lama, bukan menebak ulang.

## 8. Loop pasca-posting (G4)

S12–S13 berhenti di verifikasi tayang + submit. Tambahan [T], hanya
sesudah posting nyata dan persetujuan Skipper (tidak ada posting/submit
otomatis — tata kelola campaign tidak berubah):

1. **Catat yang tersedia**: views dan, bila platform menyediakannya,
   completion/retensi; data per detik yang tidak tersedia dicatat
   sebagai tidak tersedia, bukan dikarang.
2. **Diagnosis bocor sederhana** per klip: `cliff` (jatuh di awal —
   hook/premis), `bleed` (turun merata — beat tengah lemah),
   `late-cliff` (jatuh sebelum payoff — payoff terlalu lama/tertebak),
   `terpenuhi` (bertahan sampai payoff), `tidak-tahu` (data kurang).
3. **Pembanding diri sendiri**: median views 10 klip terakhir (diagnostik taste awal; keputusan ekonomi playbook sesudah 20–30 klip, review mingguan ±30 klip) milik
   sendiri (alat: `campaign_tracker.py median`), bukan benchmark
   kreator lain.
4. **Satu variabel hook per iterasi**: klip berikutnya mengubah satu
   hal (pembuka, hold reaksi, ending, sound bridge) dan mencatatnya di
   `variabel_hook`; hasil dibandingkan ke median sendiri.
5. Pencatatan memakai `campaign_tracker.py retensi` (completion,
   diagnosis, variabel hook) — lokal, manual, tanpa menyentuh akun.

Tanpa loop ini taste hanya belajar dari G-HUMAN. Dengan loop ini pun,
satu klip viral/bocor bukan bukti kausal — diagnosis adalah hipotesis
untuk iterasi berikutnya, status [T] sampai pola berulang di materi
sendiri.

## 9. Seleksi momen: integritas dan yield (G7)

Rubrik dan gerbang ambang ada di `rubrik-skor-momen.md`; tambahan
integritas/yield [T] ada di dokumen itu §5 (klaim satu kalimat, konteks
minimum, risiko salah tafsir, tes transkrip telanjang, anti-padding
kuota). Skor tetap penyaring, bukan vonis (rubrik §4).

## 10. Anti-pattern (kedua repo sepakat)

- Menambah cut/zoom/SFX demi retensi tanpa beat baru.
- Mengimpor angka [usulan uji] jadi lock/gerbang tanpa uji materi sendiri.
- Hook Curve 8 tahap launch untuk K3/K4 (dialog/panjang bukan launch).
- Benchmark retensi kreator lain sebagai gerbang lulus.
- Mengisi kuota klip campaign dengan momen di bawah ambang tanpa catatan
  yield jujur (rubrik §5).
