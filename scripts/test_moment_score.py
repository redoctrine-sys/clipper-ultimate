#!/usr/bin/env python3
"""test_moment_score.py — Tes untuk moment_score.py (v0.10.0).

Cara pakai: python3 test_moment_score.py
Fixture sintetis: gerbang ambang, hierarki override (CLI > production.json > bawaan),
clustering tumpang tindih >50%, dedupe rentang sama, normalisasi rubrik 6x0-2.
Skor masuk sebagai DATA (tidak ada LLM yang dipanggil) — yang diuji gerbang +
clustering deterministiknya.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FAILS = []


def expect(nama, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" (dapat {got!r}, mau {want!r})"))
    if not ok:
        FAILS.append(nama)


def expect_true(nama, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + nama + ("" if cond else f" ({detail})"))
    if not cond:
        FAILS.append(nama)


def rubrik(total_target):
    """Bangun rubrik 6 butir dengan total tertentu (disebar dari depan)."""
    r, sisa = {}, total_target
    for k in ("hook", "pernyataan_kuat", "kejutan", "emosi", "utuh", "layak_tayang"):
        v = min(2, sisa)
        r[k] = v
        sisa -= v
    return r


def main():
    import moment_score as ms

    # --- normalisasi rubrik ---
    n, tot, _ = ms.skor_dari_entri({"rubrik": rubrik(11)})
    expect("rubrik: total 11 -> norm 11/12", (round(n, 3), tot), (0.917, 11.0))
    n2, _, _ = ms.skor_dari_entri({"skor_norm": 0.5})
    expect("skor_norm langsung diterima", n2, 0.5)
    try:
        ms.skor_dari_entri({"rubrik": {"hook": 3}})
        expect_true("rubrik di luar 0..2 ditolak", False)
    except ValueError:
        expect_true("rubrik di luar 0..2 ditolak", True)
    try:
        ms.skor_dari_entri({"rubrik": {"hook": 1}})
        expect_true("rubrik tidak lengkap ditolak", False)
    except ValueError:
        expect_true("rubrik tidak lengkap ditolak", True)

    # --- hierarki ambang ---
    expect("ambang: bawaan 0,7", ms.resolve_threshold(None, None), (0.7, "bawaan"))
    expect("ambang: production.json menang atas bawaan",
           ms.resolve_threshold(None, {"moment_score": {"min_score": 0.6}}), (0.6, "production.json"))
    expect("ambang: CLI menang atas production.json",
           ms.resolve_threshold(0.8, {"moment_score": {"min_score": 0.6}}), (0.8, "cli"))

    # --- gerbang: lolos / bawah / tanpa skor ---
    kandidat = [
        {"abs_start": 100.0, "abs_end": 160.0, "sinyal": ["a"], "skor": 5.0},
        {"abs_start": 300.0, "abs_end": 360.0, "sinyal": ["b"], "skor": 4.0},
        {"abs_start": 500.0, "abs_end": 560.0, "sinyal": ["c"], "skor": 3.0},
    ]
    skor = [{"rubrik": rubrik(11), "alasan": "kuat"}, {"rubrik": rubrik(6), "alasan": "lemah"}]
    lolos, bawah, tanpa = ms.proses(kandidat, skor, 0.7)
    expect("gerbang: 1 lolos", len(lolos), 1)
    expect("gerbang: 1 di bawah ambang (6/12 = 0,5)", len(bawah), 1)
    expect("gerbang: 1 tanpa skor (tidak dibuang, tidak lolos)", len(tanpa), 1)
    expect("gerbang: yang lolos adalah kandidat pertama", lolos[0]["abs_start"], 100.0)

    # --- clustering: >50% gabung, <=50% pisah, duplikat tergabung ---
    a = {"abs_start": 100.0, "abs_end": 160.0, "skor_norm": 0.9, "sinyal": ["x"]}
    b = {"abs_start": 130.0, "abs_end": 190.0, "skor_norm": 0.8, "sinyal": ["y"]}   # tumpang 30/60 = 0,5 -> PISAH
    c = {"abs_start": 105.0, "abs_end": 155.0, "skor_norm": 0.95, "sinyal": ["z"]}  # tumpang 50/50 = 1,0 thd a -> GABUNG
    d = {"abs_start": 100.0, "abs_end": 160.0, "skor_norm": 0.7, "sinyal": ["x"]}   # duplikat rentang a -> GABUNG
    hasil = ms.cluster([a, b, c, d])
    expect("clustering: 4 kandidat -> 2 klaster", len(hasil), 2)
    klaster_a = [k for k in hasil if k["abs_start"] == 100.0][0]
    expect("clustering: rentang gabungan a+c+d", (klaster_a["abs_start"], klaster_a["abs_end"]), (100.0, 160.0))
    expect("clustering: skor klaster = anggota terbaik", klaster_a["skor_norm"], 0.95)
    expect("clustering: anggota tercatat (3)", len(klaster_a.get("klaster_anggota", [])), 3)
    expect("clustering: sinyal tergabung", sorted(klaster_a["sinyal"]), ["x", "z"])
    expect_true("clustering: b tetap pisah (tumpang tepat 0,5 tidak digabung)",
                any(k["abs_start"] == 130.0 for k in hasil), str(hasil))

    # --- urutan hasil: skor menurun, bukan waktu ---
    kandidat2 = [
        {"abs_start": 0.0, "abs_end": 60.0, "sinyal": [], "skor": 1.0},
        {"abs_start": 1000.0, "abs_end": 1060.0, "sinyal": [], "skor": 1.0},
    ]
    skor2 = [{"skor_norm": 0.75, "alasan": "awal"}, {"skor_norm": 0.99, "alasan": "akhir"}]
    lolos2, _, _ = ms.proses(kandidat2, skor2, 0.7)
    expect("urutan: skor tertinggi dulu walau waktunya akhir",
           [m["abs_start"] for m in lolos2], [1000.0, 0.0])

    # --- CLI ujung-ke-ujung ---
    with tempfile.TemporaryDirectory() as td:
        kp = os.path.join(td, "kandidat.json")
        json.dump({"sumber": "uji", "kandidat": kandidat}, open(kp, "w", encoding="utf-8"))
        sp = os.path.join(td, "scores.json")
        json.dump(skor, open(sp, "w", encoding="utf-8"))
        pp = os.path.join(td, "production.json")
        json.dump({"moment_score": {"min_score": 0.95}}, open(pp, "w", encoding="utf-8"))
        out = os.path.join(td, "moments.json")
        p = subprocess.run([sys.executable, os.path.join(HERE, "moment_score.py"),
                            "--kandidat", kp, "--scores", sp, "--production", pp,
                            "--out", out], capture_output=True, text=True)
        expect("CLI: rc 0", p.returncode, 0)
        m = json.load(open(out, encoding="utf-8"))
        expect("CLI: ambang dari production.json tercatat", m["parameter"]["min_score"], 0.95)
        expect("CLI: sumber ambang tercatat", m["parameter"]["sumber_ambang"], "production.json")
        expect("CLI: 0,917 < 0,95 -> tidak ada yang lolos", len(m["momen"]), 0)
        p2 = subprocess.run([sys.executable, os.path.join(HERE, "moment_score.py"),
                             "--kandidat", kp, "--scores", sp, "--min-score", "0.7",
                             "--out", out], capture_output=True, text=True)
        m2 = json.load(open(out, encoding="utf-8"))
        expect("CLI: --min-score CLI menang -> 1 lolos", len(m2["momen"]), 1)

    print()
    if FAILS:
        print(f"{len(FAILS)} FAIL: {FAILS}")
        return 1
    print("SEMUA PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
