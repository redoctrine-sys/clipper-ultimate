# scripts/materi/

Membaca materi sumber sebelum diedit. Naik: [scripts/](../README.md) · [README root](../../README.md) · [changelog](../changelog.md)

| Berkas | Isi | Kapan dipakai |
|---|---|---|
| [shots_detect.py](shots_detect.py) | Batas shot dari tiga engine | S2 [T] |
| [cut_signals.py](cut_signals.py) | Laporan sinyal cut; memakai `shots_detect.py` | S4 [T] |
| [vod_signals.py](vod_signals.py) | Sinyal non-transkrip jadi `kandidat.json` | K3, opsional |
| [vod_chunks.py](vod_chunks.py) | Manifest kandidat jadi perintah unduh dan peta waktu | K3, opsional |
| [moment_score.py](moment_score.py) | Ambang skor rubrik dan klaster momen | K3–K5, opsional [T] |
| [speaker_crop.py](speaker_crop.py) | Rencana crop mengikuti penutur; memakai [models/](../../models/README.md) | S5, opsional [T] |
