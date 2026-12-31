# Campaign Hunter

Naik: [lapisan/](../README.md) · [README root](../../README.md) · [changelog](../changelog.md)

| Berkas | Isi | Kapan dipakai |
|---|---|---|
| [manifest.json](manifest.json) | Pintu Hunter | Sebelum mencari campaign |
| [campaign-hunter.md](campaign-hunter.md) | Cara mencari per papan, aturan saring, rekomendasi 60 YouTube + 60 TikTok terpisah (§3.8), tracking harian | Setiap kali Hunter dijalankan |
| [hunter-sumber-lain.md](hunter-sumber-lain.md) | Papan lain, open source, sumber data, hasil loop negara | Menambah papan atau negara |
| [payout-papan.md](payout-papan.md) | Matriks payout dan rumus EV bersih, dihasilkan `papan.py --markdown` | Membandingkan campaign antar papan |
| [loop-negara-bahasa.md](loop-negara-bahasa.md) | Checklist loop negara dan bahasa | Melanjutkan riset negara |

Script Hunter ada di [scripts/campaign/](../../scripts/campaign/README.md), tampilannya di [dashboard/](../../dashboard/README.md). Snapshot harian tersimpan di `campaign-hunter/` di mesin masing-masing dan tidak ikut repo, kecuali `akun.json`.

```bash
python3 scripts/cek_manifest.py tampil hunter
```
