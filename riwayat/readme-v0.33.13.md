> README root sebelum regroup v0.34.0, disalin utuh dari commit `6ff05cd`. Path dan tautannya memakai letak lama. Naik: [riwayat](README.md) · [README sekarang](../README.md)

<!-- AWAL SALINAN UTUH: jangan ubah apa pun di bawah baris ini -->
# Clipper Ultimate

Skill produksi video dengan gerbang QC otomatis dan review manusia. Jalur utama: klip campaign clipping dengan rasio mengikuti brief/target market (9:16 default) — dari intake brief sampai berkas final dan paket posting (K1–K8, audit brief terprogram). Sejak v0.9.0 ada jalur kedua, **K9**: video edutainment/dokumenter naratif YouTube 16:9 (3–20 menit) yang dirakit dari naskah skill `script-forge` + aset berlisensi (arsip/CC/stok gratis/AI) — **belum divalidasi produksi**. Skill ini ditulis dan divalidasi lewat produksi nyata per kelas kasus: setiap aturan bertanda **[D]** (terverifikasi di produksi), **[T]** (butuh tes), atau **[A]** (asumsi), dan klaim status per kasus hanya diajukan sejauh bukti produksinya.

Dokumen utama: [`SKILL.md`](SKILL.md) — baca itu dulu; semua resep per kasus dan skrip dirujuk dari sana. Versi kini: **v0.33.12** (riwayat: [`changelog.md`](changelog.md)).

**Gerbang posting tunggal v0.33.12 ([T]):** satu formulir fail-closed per klip × per platform (brief, empat jalur, caption, resolusi, official sound, akun/privasi/submit) wajib terisi bukti sebelum upload dibuka/didelegasikan — tanpa bukti tidak posting, tugas posting tanpa formulir tidak sah (`templates/posting-checklist.md`, SKILL.md §2 Prinsip 11).

**Preventif tidak menganggap-anggap v0.33.11 ([T]):** repo skill acuan wajib dibaca sebelum produksi/QC/laporan siap (SKILL.md §2 Prinsip 10) dan checklist QC empat jalur (§7a) wajib sebelum kata siap/beres/lolos — audit brief saja tidak cukup, kanal belum_dinilai = TAHAN.

**Acuan engagement empat jalur v0.33.6, penyerapan caption v0.33.8, caption-algoritma v0.33.9 ([T]):** `references/acuan-engagement.md` — stack poin belajar engagement (studi, tonton 24 klip, ronde caption/tempo/loop) jadi acuan tetap produksi + checklist sebelum posting; tiap ronde loop belajar menambah/mengoreksi stack itu, caption posting wajib baris-1 frasa kata kunci search + konteks momen + pertanyaan spesifik/prompt kirim + 4–5 hashtag spesifik selama brief tidak melarang eksplisit; brief campaign tetap menang atas acuan.

**Sumber video di atas 720p v0.33.1 ([T]):** aturan umum semua use case (K1–K10) — cari/ambil format resmi tertinggi yang tersedia, target di atas 720p (≥1080 diutamakan), jangan terima default 720p bila format lebih tinggi ada; `ffprobe` sebelum edit, faktor upscale tercatat, hanya ≤720p = deviasi tercatat dan upscale >2× TAHAN/blurpad (`SKILL.md` §2 Prinsip 9 + S1 + §6a).

**Klip musik K10 v0.33.0 ([T], belum divalidasi produksi):** `references/K10-musik.md` — audio-first, jendela hook lagu dipilih dulu, mode audio brief, banner janji persisten.

**Rekomendasi 60 kandidat Hunter + target 10 post/hari v0.33.3, diperbaiki v0.33.4 ([T]):** gate saring 2.000 terpisah dari median EV 1.000; penyusun rekomendasi `scripts/rekomendasi_hunter.py`. **Rincian:** `references/campaign-hunter.md` §3.8 — laporan harian Hunter memuat 10 campaign berbeda per kombinasi top 6 klaster niche × bahasa (target 60); saringan dilonggarkan terbatas (sisa budget ≥$150, views-to-pay ≤2.000) dan slot kosong karena kombinasi top 6 kurang ditutup pengisi niche/bahasa lain berlabel jelas, kekurangan kombinasi tetap dilaporkan; pengulangan antarhari maksimal 4 hari berturut-turut; target eksekusi 10 klip berbeda terposting+tersubmit per hari, stok siap minimum 20.

**Gerbang kelayakan v0.31.0 ([T]):** `references/playbook-clipper-sukses.md` §2 langkah 0 — enam gerbang (accepting terbukti di sesi login, content type cocok, creator requirements terpenuhi, brief terbaca, akun bahasa ada, gerbang bayar masuk akal) wajib lolos dengan bukti sebelum produksi; satu belum terbukti = campaign ditahan.

**Naskah produk v0.30.0 ([T], belum divalidasi produksi):** `references/naskah-produk.md` — saduran script-forge (atlas-chronicle-v2) + beegnyc-editing-taste, diperketat review Sonnet: tabel baris klaim (klaim lebih kuat dari sumber = veto naskah), bukti produk input→hasil asli wajib (generatif berlabel bukan pengganti = veto visual), gaya belum dinilai = TAHAN, contoh Stylit ditandai belum lolos.

**Lapisan campaign berbayar v0.12.0 ([T], belum divalidasi produksi):** `references/campaign-rewards.md` — peta platform campaign (Whop Content Rewards, Clipster, Vyro, Whop Bounties, papan Indonesia), ranking expected value (playbook) + views-to-pay gate, aturan campaign sebagai hard gate ter-encode, pre-upload check fail-closed, submit + catat earnings; disadur dan ditulis ulang dari skill `clipping-rewards`, tanpa posting/submit otonom. **Campaign Hunter ([T]):** `references/campaign-hunter.md` + `scripts/campaign_hunter.py` — discovery publik, shortlist payment, celah bahasa/negara + celah media (platform/format/kategori), tracking harian snapshot/diff. **Dashboard portabel ([T]):** `dashboard/server.py` — clone repo lalu `python3 dashboard/server.py`, dashboard hidup di server lokal peng-clone (http://127.0.0.1:8765) membaca snapshot tracking mesin itu sendiri; data tidak ikut repo (`campaign-hunter/`, `produksi/`, `riset/` di `.gitignore`). Cara jalan: `dashboard/README.md`. **Playbook clipper sukses v0.12.4 ([T]):** `references/playbook-clipper-sukses.md` — ekonomi median, EV campaign, hook detik-0, geo audiens, unoriginal, volume, warming, retainer, metrik mingguan dari riset 127 sumber.

**Editing v0.13.0 ([T], belum teruji produksi):** `references/editing-hook-cut-transisi.md` + `scripts/taste_check.py` — cari hook dari payoff, cut dan transisi beralasan, sinyal subtitle, jenis hening, contact sheet, peta bocor, ukur referensi. Hasilnya WARN; FAIL hanya untuk larangan musik/efek tambahan yang dinyatakan brief.

**Perbaikan taste v0.12.3 ([T], belum teruji produksi):** `references/taste-sambungan-qc.md` — beat map tertulis, aturan sambungan/aliran mata, sound bridge/beat accent, checklist QC tonton (mute/audio-only/small-screen), pilihan ending tercatat, decision log, loop pasca-posting; dari review lensa `beegnyc-editing-taste` (7/10), tanpa mengubah lock.

**Modul v0.10.0 ([T], opt-in, tidak mengubah lock maupun klaim validasi):** `scripts/caption_layout.py` (cek tata letak kartu subtitle; lapis L pada `sub_voice_check.py`), `scripts/moment_score.py` (skor + klaster momen VOD; rubrik di `references/rubrik-skor-momen.md`), `scripts/speaker_crop.py` (usulan crop pembicara via deteksi wajah YuNet). Ketiganya saduran konsep AutoClip (repo-map #23), ditulis ulang mandiri.

## Peta per use case (mulai di sini)

Tentukan tipe di `SKILL.md` §4, lalu `python3 scripts/cek_manifest.py tampil <K>` (K1–K10, `campaign`, `hunter`): pintu itu berisi resep, teknik, script berurutan, templat, QC, larangan, dan `belum_pasti` [T]. Pakai hanya script di pintu itu. Peta: `manifest.json` root (katalog 46 script) + `kasus/K*/manifest.json` + `lapisan/campaign|hunter/manifest.json`; resep tetap di `references/` (pindah resep ditunda menunggu keputusan pemilik sesudah uji agen). Drift peta membuat `python3 scripts/cek_manifest.py cek` dan selftest merah.

## Status validasi per kasus

| Kasus | Isi | Status |
|---|---|---|
| K1 | Klip trailer film | Production grade **dengan batasnya** (bukan submission-valid; K1 hanya bersandar pada F7 K1 v2) |
| K2 | Materi statis + voice-over | Production grade **dengan batasnya** (bukan submission-valid) |
| K3 | Video panjang / VOD satu pembicara | Partially validated |
| K4 | Klip dialog banyak pembicara | Partially validated |
| K5 | Klip gameplay | Production grade (n=1) |
| K6 | Modul angka (doktrin angka di kartu) | Terpakai nyata, mengikuti kasus asal |
| K7 — cabang repurpose | Footage brand dipakai ulang sesuai brief | Partially validated |
| K7 — cabang UGC | Rekam sendiri sesuai brief | **Belum tervalidasi** |
| K8 | Revisi klip ditolak | Proses; status mengikuti kasus asal |
| Lapisan campaign berbayar | Discovery/ranking campaign, hard gate aturan, submit + earnings (v0.12.0) + Hunter/dashboard/playbook | **[T] Beroperasi (join pertama 26 Des 2026; submission klip pertama dihapus pemilik 27 Des, klip sama tidak bisa disubmit ulang), belum terbukti cair** |
| **K10** | Klip musik/MV campaign, audio-first (v0.33.0) | **[T] Belum divalidasi produksi** — dua klip pertama ditahan |
| **K9** | Edutainment/dokumenter naratif YouTube 16:9, 3–20 mnt (v0.9.0) | **[T] Belum ada produksi nyata** — hanya bukti kode sintetis; bukan production grade |

Rincian bukti, cakupan, dan daftar yang belum teruji untuk tiap klaim ada di blok STATUS `SKILL.md` dan di header tiap berkas resep di `references/`. **Catatan:** klaim [D] pada K1–K8 merujuk arsip bukti (`evidence.md`, laporan fase, `f2-run/…`) yang **berada di luar repo ini** dan tidak ikut dikirim — tidak dapat diperiksa dari sini.

**Rasio:** mengikuti brief atau target market (`rasio_target` + alasan; 9:16 default, 16:9 YouTube, 1:1/4:5 feed, atau ukuran eksplisit brief — v0.21.0). Jalur landscape 16:9 (1920×1080, 30 fps) **tervalidasi n=1** untuk K2 materi statis dari sumber landscape (F11, v0.8.0) — bukan production grade; rasio/kasus lain belum divalidasi produksi [T]. Lihat `references/K2-statis.md` bagian "Format & orientasi".

## Struktur folder

```
.
├── SKILL.md                # dokumen utama: pipeline S0–S13, lock, gerbang QC
├── manifest.json           # peta root: katalog 46 script + daftar pintu
├── kasus/                  # pintu K1–K10 (manifest.json per tipe; resep tetap di references/)
├── lapisan/                # pintu campaign + hunter (manifest.json)
├── changelog.md            # riwayat versi dan lipatan per fase
├── THIRD_PARTY_LICENSES.md # lisensi perangkat lunak & pustaka pihak ketiga
├── requirements.txt        # dependensi Python (jsonschema, Pillow; opsional OpenCV)
├── references/             # resep per kasus (K1–K10) + campaign/hunter/playbook/akun
├── scripts/                # perkakas Python: render, QC, audit, selftest, adaptor K9
├── templates/              # skema brief + contoh production.json, kartu, naskah contoh K9
├── dashboard/              # dashboard Hunter portabel (server lokal + uji)
├── models/                 # model YuNet deteksi wajah (speaker_crop)
└── loop-negara-bahasa.md   # checklist loop negara/bahasa Hunter
```

## Kebutuhan

- **Python 3.12+** (`render.py` memakai backslash di dalam ekspresi f-string, sah hanya di 3.12+; diuji 3.13). Skrip produksi inti memakai **pustaka standar** saja; untuk uji dan fitur opsional: `pip install -r requirements.txt` — **`jsonschema`** (selftest memvalidasi `brief.schema.json`), **`Pillow`** (kartu_lint mengukur lebar teks; tanpa ini jatuh ke estimasi), OpenCV opsional (`env_check` + `speaker_crop` YuNet); dashboard standalone Python 3.10+.
- **ffmpeg + ffprobe** (libx264, aac, drawtext, loudnorm, sidechaincompress, libass, xfade) — render, probe, QC audio/video.
- **Font tebal** (TTF/OTF) untuk kartu: set `CAPTION_FONT`, atau biarkan selftest mencari (DejaVu/Liberation di Linux, Arial/Verdana/Segoe di Windows, Arial di macOS).
- **whisper.cpp** (`whisper-cli` + model) — transkripsi dan verifikasi lapis C; **tidak wajib untuk K9**.
- **TTS** — perintah dapat diatur (`CLIPPER_TTS_CMD_JSON`, atau `project.json` `vo.tts_cmd`); Helio (`/opt/hatch/bin/tts`) hanya default terakhir bila ada. Lihat `references/K9-edutainment.md` §9.
- **Windows:** bisa dipakai dengan catatan jalur, `setsid`, font, venv di `references/lingkungan-dan-routing.md` §9 (render K9 belum diuji di Windows [T]).

## Menjalankan selftest

Selftest memeriksa konsistensi internal skill (rujukan, lock, dan perilaku perkakas pada kasus uji bawaan):

```bash
pip install -r requirements.txt
cd scripts
python3 selftest.py            # pemeriksaan dokumen + logika + uji K9 (mandiri: fixture sintetis dibangkitkan saat uji)
python3 selftest.py --render   # ditambah uji render perkakas
python3 test_k9.py             # hanya uji K9 (adaptor, ledger, SRT, chapter, TTS dapat diatur)
```

Selftest harus 100% sesuai; angka terukur per versi dicatat di `changelog.md` agar tidak basi di sini.

Hasil terukur modul v0.10.0 (dijalankan ulang 2 Des 2026): `test_caption_layout.py` **SEMUA PASS** (21/21), `test_moment_score.py` **SEMUA PASS** (23/23), `test_vod_tools.py` **SEMUA PASS** (28 baris PASS), `test_speaker_crop.py` **SEMUA PASS** (23/23, dengan Python venv yang memiliki `cv2` + model YuNet; dengan Python sistem tanpa `cv2`, bagian YuNet ditulis SKIP — bukan lulus).

## Lisensi

Kode dan dokumen di repositori ini **tidak dilisensikan** — semua hak cipta dipertahankan oleh pembuatnya; tanpa izin tertulis, orang lain tidak berhak memakai ulang, menyalin, atau menyebarluaskannya. Komponen dan pustaka pihak ketiga yang dipakai perkakasnya tunduk pada lisensi masing-masing — daftar lengkapnya ada di [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md).
