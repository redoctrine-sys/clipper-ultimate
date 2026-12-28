# Rubrik skor momen + gerbang ambang + clustering (v0.10.0)

Dokumen ini adalah rujukan tertulis untuk `scripts/materi/moment_score.py`. Rubriknya sama
dengan rubrik momen K3 (`kasus/K3-panjang/K3-panjang.md` §5) dan K4 (`kasus/K4-dialog/K4-dialog.md` §5) — dokumen ini
tidak mengubah rubrik; ia menambahkan dua hal yang sebelumnya hanya praktik lisan:
**gerbang ambang** dan **clustering/dedupe**, sebagai konsep yang disadur dari
AutoClip (repo-map #23) dan ditulis ulang dengan kata sendiri.

## 1. Rubrik (penilaian agen; skor 0–2 per butir, total 12)

| Butir | Kunci JSON | Pertanyaan |
|---|---|---|
| Hook | `hook` | Apakah 1–2 detik pertama sudah berupa pertanyaan/pernyataan kuat/kejutan dari sumber, tanpa pemanasan? |
| Pernyataan kuat | `pernyataan_kuat` | Ada opini tajam, klaim berani, atau sudut pandang tidak biasa? |
| Kejutan/pengungkapan | `kejutan` | Ada fakta, angka, atau pembalikan yang membuat orang berhenti menggulir? |
| Emosi | `emosi` | Tawa, marah, haru, konflik? |
| Utuh | `utuh` | Apakah gagasan selesai di akhir klip (punchline atau pikiran lengkap), dan tidak bergantung pada konteks sebelum klip? |
| Layak tayang | `layak_tayang` | Aman terhadap larangan brief; tidak ada info pribadi, konten eksplisit, atau jendela/overlay di luar topik di layar? |

Skor dinormalkan: `skor_norm = total / 12` (0..1). Penilaian ditulis sebagai data
(scores.json) oleh agen/manusia — `moment_score.py` tidak menilai apa pun sendiri.

## 2. Gerbang ambang

Kandidat dengan `skor_norm` di bawah ambang **dibuang dari daftar momen** (dicatat di
`di_bawah_ambang`, tidak dihapus diam-diam). Kandidat tanpa entri skor masuk
`tanpa_skor` — tidak lolos, tidak dibuang; manusia yang memutuskan.

Hierarki ambang (yang menang disebut pertama):
1. argumen CLI `--min-score`;
2. `production.json` → `moment_score.min_score`;
3. bawaan **0,7**.

Ambang adalah konfigurasi proyek, bukan konstanta tersembunyi: nilai dan sumbernya
selalu dicatat di `moments.json` bagian `parameter`.

## 3. Clustering / dedupe

Sesudah gerbang, kandidat yang **tumpang tindih > 50% dari durasi kandidat terpendek**
digabung menjadi satu momen (berantai menurut urutan waktu): rentang = gabungan,
skor dan alasan = anggota terbaik, sinyal = gabungan semua anggota, dan anggota asal
tercatat di `klaster_anggota`. Ini sejalan dengan catatan dedupe >50% pada entri
repo-map #05. Duplikat rentang yang sama selalu tergabung oleh aturan ini.

## 4. Batas doktrin

- Skor adalah **penyaring dan pengurut**, bukan vonis. Keputusan akhir tetap
  **G-STORY** — vonis manusia mengalahkan metrik, termasuk mengangkat kembali
  kandidat `di_bawah_ambang`/`tanpa_skor` bila manusia menilai lain (catat alasannya).
- Urutan akhir daftar momen = skor menurun, bukan urutan waktu (pola K3 §5).
- Verifikasi visual (contact sheet) tetap wajib sebelum momen lolos G-STORY;
  gerbang ini tidak menggantikannya.
- Status modul: **[T]** — gerbang + clustering terbukti oleh uji unit sintetis
  (`test_moment_score.py`); validasi golden pada materi K3 (recall terhadap klip
  yang disetujui F9.8) belum dijalankan.

## 5. Integritas kandidat + yield jujur [T] (v0.12.3)

Dari review taste 22 Des 2026 (`taste-sambungan-qc.md` §9). Per kandidat
yang lolos gerbang, sebelum G-STORY catat di `moments.json`/production-log:

- **Klaim satu kalimat**: momen ini mengklaim apa, persisnya.
- **Konteks minimum ≤1 kalimat**: yang harus diketahui penonton agar klaim
  tidak salah tafsir; bila konteksnya lebih panjang dari klipnya, momen
  ini bukan klip.
- **Risiko salah tafsir**: bacaan keliru paling mungkin bila klip dibagikan
  sendiri tanpa sumber; risiko tinggi = turunkan/tolak walau skor tinggi.
- **Tes transkrip telanjang**: baca transkrip kandidat tanpa gambar —
  gagasan tetap utuh dan adil? Tidak = bergantung konteks yang tidak ikut.
- **Yield jujur anti-padding**: kuota diminta vs momen layak dilaporkan
  apa adanya; mengisi kuota campaign dengan kandidat `di_bawah_ambang`
  tanpa catatan alasan manusia (§4) dilarang — jumlah bukan kualitas,
  apalagi pada campaign berbayar.
- **Hold reaksi** 0,5–1,5 dtk [usulan uji] sesudah kalimat besar dicatat
  di beat map, bukan dipotong demi durasi (taste §2.5).
