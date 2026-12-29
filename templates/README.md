# templates/

Skema dan contoh isian. Salin ke folder produksi, jangan diisi di sini. Naik: [README root](../README.md) · Perubahan: [changelog](changelog.md)

| Berkas | Isi | Kapan dipakai |
|---|---|---|
| [serah-materi.md](serah-materi.md) | Manifest dan protokol serah materi | S1 |
| [brief.schema.json](brief.schema.json) | Skema `brief.json` | S0 |
| [campaign-rules.example.json](campaign-rules.example.json) | Aturan campaign yang ter-encode | S0, campaign berbayar |
| [moments.example.json](moments.example.json) | Daftar momen dan skor | S3–S4, K3–K5 |
| [decision-log.example.json](decision-log.example.json) | Catatan hook, sambungan, dan skor empat kanal | S4–S10 |
| [script.example.json](script.example.json) | Input `pause_anchor.py` | S7, narasi |
| [cards.dialog.example.json](cards.dialog.example.json) | Kartu dialog manual | S7, dialog |
| [project.example.json](project.example.json) | Input `render.py` | S8 |
| [review-sheet.md](review-sheet.md) | Lembar review manusia | S10 |
| [production.example.json](production.example.json) | Tool AI, VO, SFX, hook | S11 |
| [production-log.md](production-log.md) | Log produksi | Sepanjang produksi |
| [posting-checklist.md](posting-checklist.md) | Gerbang posting tunggal, 8 butir | S12 |
| [gerbang-posting.example.json](gerbang-posting.example.json) | Formulir gerbang untuk `posting_gate.py` (izin pemilik, rate limit, delegasi, stop condition v0.34.4) | S12 |
| [checklist-brief.example.json](checklist-brief.example.json) | Checklist based brief mendetail per butir, wajib sebelum produksi/delegasi (v0.34.5) | S0/S12 |
| [ledger-posting.example.json](ledger-posting.example.json) | Ledger timestamp posting lokal untuk rate limit + stop condition `posting_gate.py --ledger-posting` | S12 |
| [naskah-contoh-k9.md](naskah-contoh-k9.md) | Contoh naskah script-forge (fiktif) | K9 |
| [aset_ledger.example.json](aset_ledger.example.json) | Ledger lisensi aset | K9 |
| [production.k9.example.json](production.k9.example.json) | Blok tambahan `production.json` | K9 |
