# scripts/

Script produksi, dikelompokkan menurut tahap kerja. Naik: [README root](../README.md) · Perubahan: [changelog](changelog.md)

| Berkas | Isi | Kapan dipakai |
|---|---|---|
| [cek_manifest.py](cek_manifest.py) | Pintu masuk: `tampil <K>` mencetak urutan perintah, `cek` menjaga peta | Selalu, sebelum memilih script lain |
| [env_check.py](env_check.py) | Memeriksa ffmpeg, font, venv, dan whisper | Sebelum produksi di mesin baru |

| Kelompok | Isi | Tahap |
|---|---|---|
| [render-qc/](render-qc/README.md) | Kartu, render, QC, audit brief | S7–S11 |
| [materi/](materi/README.md) | Deteksi shot, sinyal cut, momen, crop | S2–S5 |
| [campaign/](campaign/README.md) | Hunter, gerbang aturan dan posting, tracker | S0, S12, S13, dan Hunter harian |
| [k9/](k9/README.md) | Adaptor dan alat jalur edutainment | Hanya K9 |

**Aturan letak:** script hanya mengimpor script di folder yang sama. Script baru didaftarkan di `manifest.json` root beserta `jalur`-nya, dan ujinya ditaruh di [tests/](../tests/README.md).

Mencari letak lama? Lihat [peta pindah](../riwayat/README.md#peta-pindah-berkas).
