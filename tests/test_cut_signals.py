#!/usr/bin/env python3
"""Tes cut_signals: parser ASR bentuk produksi, akhir frasa, terdekat."""
import json, os, tempfile
import _jalur
import cut_signals as cs

def run():
    d = [{"start": 0.0, "end": 1.0, "text": " halo dunia",
          "words": [{"w": " halo", "s": 0.0, "e": 0.4}, {"w": " dunia", "s": 0.5, "e": 1.0}]},
         {"start": 2.0, "end": 2.5, "text": " lagi",
          "words": [{"w": " lagi", "s": 2.0, "e": 2.5}]}]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(d, f); p = f.name
    try:
        kata = cs.kata_asr(p)
    finally:
        os.unlink(p)
    assert kata == [(0.0, 0.4, "halo"), (0.5, 1.0, "dunia"), (2.0, 2.5, "lagi")], kata
    frasa = cs.frasa_dari_kata(kata)
    assert [f["selesai"] for f in frasa] == [1.0, 2.5], frasa
    assert cs.terdekat([1.0, 2.5], 2.4) == {"detik": 2.5, "selisih": 0.1}
    assert cs.terdekat([], 1.0) is None
    print("test_cut_signals OK")
    return 0

if __name__ == "__main__":
    raise SystemExit(run())
