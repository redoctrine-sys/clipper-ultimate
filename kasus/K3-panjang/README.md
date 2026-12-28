# K3: Video panjang / VOD

Naik: [kasus/](../README.md) · [README root](../../README.md) · [changelog](../changelog.md)

- **Pakai bila:** VOD, podcast, atau wawancara satu pembicara jadi beberapa klip highlight.
- **Bukan bila:** >=2 pembicara panel → K4; aksi layar/gameplay yang bicara → K5; trailer film 1-3 menit → K1; user menolak versi sebelumnya → K8 di atas K3.
- **Status:** Partially validated.

| Berkas | Isi |
|---|---|
| [manifest.json](manifest.json) | Pintu: urutan script, teknik, templat, QC, larangan |
| [K3-panjang.md](K3-panjang.md) | Resep lengkap |

Tampilkan pintu dengan jalur absolut:

```bash
python3 scripts/cek_manifest.py tampil K3
```
