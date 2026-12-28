# scripts/render-qc/

Dari kartu sampai file final lolos audit. Naik: [scripts/](../README.md) · [README root](../../README.md) · [changelog](../changelog.md)

| Berkas | Isi | Kapan dipakai |
|---|---|---|
| [pause_anchor.py](pause_anchor.py) | Kartu yang tertambat ke ucapan; kandidat jeda dialog | S7 |
| [caption_layout.py](caption_layout.py) | Tata letak kartu, dipakai juga `sub_voice_check.py` | S7, opsional [T] |
| [render.py](render.py) | Satu-satunya renderer: `project.json` ke video | S8 |
| [qc_all.py](qc_all.py) | Gerbang otomatis G-AUTO file final | S9 |
| [sub_voice_check.py](sub_voice_check.py) | Kecocokan subtitle dan suara, tiga lapis | S9 |
| [taste_check.py](taste_check.py) | Cek hook, cut, audio, skor empat kanal; ikut `qc_all` | S9–S10 [T] |
| [brief_audit.py](brief_audit.py) | Audit final per butir brief, G-FINAL | S11 |

Urutan impor: `taste_check.py` → `qc_all.py` → `render.py`, dan `sub_voice_check.py` → `pause_anchor.py` + `caption_layout.py`. Karena itu ketujuhnya satu folder.
