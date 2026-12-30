# scripts/campaign/

Mencari campaign, menahan klip yang melanggar, dan mencatat hasil. Naik: [scripts/](../README.md) · [README root](../../README.md) · [changelog](../changelog.md)

| Berkas | Isi | Kapan dipakai |
|---|---|---|
| [campaign_hunter.py](campaign_hunter.py) | Discovery publik, shortlist, tracking harian | Hunter harian [T] |
| [rekomendasi_hunter.py](rekomendasi_hunter.py) | Menyusun 60 kandidat rekomendasi per platform (YouTube/TikTok terpisah) | Sesudah Hunter |
| [papan.py](papan.py) | Data papan dan rumus EV; modul bersama | Dipanggil script lain |
| [campaign_rules_check.py](campaign_rules_check.py) | Hard gate aturan campaign | S0 dan S12 |
| [posting_gate.py](posting_gate.py) | Gerbang posting per klip dan platform | S12 |
| [campaign_tracker.py](campaign_tracker.py) | Submission, views, dan earnings lokal | S12–S13 |
| [campaign_rank.py](campaign_rank.py) | WARISAN: ranking dari JSON tersimpan | Jangan pakai untuk ranking baru |
