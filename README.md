# Clipper Ultimate

Skill produksi video dengan gerbang QC otomatis dan review manusia. Versi: **v0.34.20** ([changelog](changelog.md)).

- **Klip campaign (K1–K8, K10):** dari brief sampai file final dan paket posting, dengan rasio mengikuti brief (9:16 default).
- **K9, belum divalidasi produksi:** video edutainment YouTube 16:9, 3–20 menit, dari naskah `script-forge` dan aset berlisensi.

Tiap aturan bertanda **[D]** (terverifikasi di produksi), **[T]** (butuh tes), atau **[A]** (asumsi).

## Mulai di sini

1. Baca [SKILL.md](SKILL.md): pipeline S0–S13, lock, dan gerbang QC.
2. Tentukan tipe materi di `SKILL.md` §4.
3. Tampilkan pintunya, lalu pakai hanya script di pintu itu:

```bash
python3 scripts/cek_manifest.py tampil K1   # K1–K10, campaign, atau hunter
```

## Peta folder

| Folder | Isi | Buka bila |
|---|---|---|
| [kasus/](kasus/README.md) | Pintu dan resep K1–K10, satu folder per kasus | Tipe materi sudah diketahui |
| [lapisan/](lapisan/README.md) | Campaign berbayar dan Campaign Hunter | Klip untuk campaign, atau mencari campaign |
| [references/](references/README.md) | Acuan lintas kasus: naskah, editing, musik, QC, lingkungan | Pintu merujuk ke sana |
| [scripts/](scripts/README.md) | Script produksi per tahap | Menjalankan atau mengubah script |
| [tests/](tests/README.md) | Semua uji script | Sebelum produksi dan sesudah mengubah kode |
| [templates/](templates/README.md) | Skema brief dan contoh isian | Memulai folder produksi baru |
| [dashboard/](dashboard/README.md) | Dashboard Hunter lokal | Melihat hasil Hunter |
| [models/](models/README.md) | Model deteksi wajah | Jarang; dibaca `speaker_crop.py` |
| [riwayat/](riwayat/README.md) | Changelog lama yang utuh dan peta pindah berkas | Butuh bukti versi lama atau path lama |

Berkas di root: `manifest.json` (daftar pintu dan katalog script), `requirements.txt`, dan [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md). Folder `campaign-hunter/` menyimpan data Hunter di mesin masing-masing; yang ikut repo hanya `akun.json`.

Peta ini dijaga dua uji: `python3 scripts/cek_manifest.py cek` untuk pintu dan script, `python3 tests/test_dokumen.py` untuk README, changelog, dan tautan.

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

Rincian bukti, cakupan, dan daftar yang belum teruji untuk tiap klaim ada di blok STATUS `SKILL.md` dan di header tiap resep di `kasus/`. **Catatan:** klaim [D] pada K1–K8 merujuk arsip bukti (`evidence.md`, laporan fase, `f2-run/…`) yang **berada di luar repo ini** dan tidak ikut dikirim — tidak dapat diperiksa dari sini.

**Rasio:** mengikuti brief atau target market (`rasio_target` + alasan; 9:16 default, 16:9 YouTube, 1:1/4:5 feed, atau ukuran eksplisit brief — v0.21.0). Jalur landscape 16:9 (1920×1080, 30 fps) **tervalidasi n=1** untuk K2 materi statis dari sumber landscape (F11, v0.8.0) — bukan production grade; rasio/kasus lain belum divalidasi produksi [T]. Lihat `kasus/K2-statis/K2-statis.md` bagian "Format & orientasi".

## Kebutuhan

- **Python 3.12+** (`render.py` memakai backslash di dalam ekspresi f-string, sah hanya di 3.12+; diuji 3.13). Skrip produksi inti memakai **pustaka standar** saja; untuk uji dan fitur opsional: `pip install -r requirements.txt` — **`jsonschema`** (selftest memvalidasi `brief.schema.json`), **`Pillow`** (kartu_lint mengukur lebar teks; tanpa ini jatuh ke estimasi), OpenCV opsional (`env_check` + `speaker_crop` YuNet); dashboard standalone Python 3.10+.
- **ffmpeg + ffprobe** (libx264, aac, drawtext, loudnorm, sidechaincompress, libass, xfade) — render, probe, QC audio/video.
- **Font tebal** (TTF/OTF) untuk kartu: set `CAPTION_FONT`, atau biarkan selftest mencari (DejaVu/Liberation di Linux, Arial/Verdana/Segoe di Windows, Arial di macOS).
- **whisper.cpp** (`whisper-cli` + model) — transkripsi dan verifikasi lapis C; **tidak wajib untuk K9**.
- **TTS** — perintah dapat diatur (`CLIPPER_TTS_CMD_JSON`, atau `project.json` `vo.tts_cmd`); Helio (`/opt/hatch/bin/tts`) hanya default terakhir bila ada. Lihat `kasus/K9-edutainment/K9-edutainment.md` §9.
- **Windows:** bisa dipakai dengan catatan jalur, `setsid`, font, venv di `references/lingkungan-dan-routing.md` §9 (render K9 belum diuji di Windows [T]).

## Menjalankan selftest

```bash
pip install -r requirements.txt
python3 tests/selftest.py            # dokumen + logika + uji K9
python3 tests/selftest.py --render   # ditambah uji render
```

Selftest harus 100% sesuai. Daftar uji lain ada di [tests/](tests/README.md).

## Lisensi

Kode dan dokumen di repositori ini **tidak dilisensikan** — semua hak cipta dipertahankan oleh pembuatnya; tanpa izin tertulis, orang lain tidak berhak memakai ulang, menyalin, atau menyebarluaskannya. Komponen dan pustaka pihak ketiga yang dipakai perkakasnya tunduk pada lisensi masing-masing — daftar lengkapnya ada di [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md).
