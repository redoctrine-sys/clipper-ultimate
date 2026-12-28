# tests/

Semua uji script. Uji dashboard tetap di [dashboard/](../dashboard/README.md). Naik: [README root](../README.md) · Perubahan: [changelog](changelog.md)

```bash
pip install -r requirements.txt
python3 tests/selftest.py            # dokumen + logika
python3 tests/selftest.py --render   # ditambah uji render, wajib sebelum produksi
for t in tests/test_*.py; do python3 "$t" </dev/null || echo "GAGAL $t"; done
```

## Suite induk dan pembantu

| Berkas | Isi |
|---|---|
| [selftest.py](selftest.py) | Suite induk; menjalankan juga uji K9, QC P0, taste, hook, shot, sinyal, dan manifest |
| [selftest_render.py](selftest_render.py) | Uji regresi render, dipanggil `selftest.py --render` |
| [k9_smoke.py](k9_smoke.py) | Uji ujung ke ujung K9 dengan materi sintetis; dijalankan manual |
| [_testkit.py](_testkit.py) | Font dan fixture bersama |
| [_jalur.py](_jalur.py) | Peta lokasi script untuk semua uji |
| [fixtures/korpus_tujuh_klip.json](fixtures/korpus_tujuh_klip.json) | Angka EDL tujuh klip untuk `test_taste.py` |

## Uji per script

| Berkas | Yang diuji |
|---|---|
| [test_dokumen.py](test_dokumen.py) | README, changelog, tautan, path, dan keutuhan riwayat |
| [test_cek_manifest.py](test_cek_manifest.py) | `scripts/cek_manifest.py` |
| [test_qc_p0.py](test_qc_p0.py) | `qc_all.py` dan `brief_audit.py`, versi lama lawan baru |
| [test_taste.py](test_taste.py) | `taste_check.py` |
| [test_hook_kanal.py](test_hook_kanal.py) | rubrik hook tiga kanal di `taste_check.py` |
| [test_caption_layout.py](test_caption_layout.py) | `caption_layout.py` |
| [test_brief_audit_ketat.py](test_brief_audit_ketat.py) | profil `campaign_ketat` di `brief_audit.py` |
| [test_shots_detect.py](test_shots_detect.py) | `shots_detect.py` |
| [test_cut_signals.py](test_cut_signals.py) | `cut_signals.py` |
| [test_vod_tools.py](test_vod_tools.py) | `vod_signals.py` dan `vod_chunks.py` |
| [test_moment_score.py](test_moment_score.py) | `moment_score.py` |
| [test_speaker_crop.py](test_speaker_crop.py) | `speaker_crop.py`; bagian YuNet butuh OpenCV |
| [test_campaign_hunter.py](test_campaign_hunter.py) | `campaign_hunter.py` |
| [test_rekomendasi_hunter.py](test_rekomendasi_hunter.py) | `rekomendasi_hunter.py` |
| [test_papan.py](test_papan.py) | `papan.py` dan tabel `payout-papan.md` |
| [test_campaign_rules_check.py](test_campaign_rules_check.py) | `campaign_rules_check.py` |
| [test_posting_gate.py](test_posting_gate.py) | `posting_gate.py` |
| [test_campaign_tracker.py](test_campaign_tracker.py) | `campaign_tracker.py` |
| [test_campaign_rank.py](test_campaign_rank.py) | `campaign_rank.py` |
| [test_k9.py](test_k9.py) | tiga script `scripts/k9/` |
