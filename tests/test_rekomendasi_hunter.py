#!/usr/bin/env python3
"""test_rekomendasi_hunter.py — uji kuota/pengisi/batas 4 hari §3.8."""
import os, sys
from datetime import date
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import _jalur
import rekomendasi_hunter as R
FAILS = []
def expect(nama, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" (dapat {got!r}, mau {want!r})"))
    if not ok: FAILS.append(nama)
def c(i, niche, bahasa, ev=1.0):
    return {"papan": "content-rewards", "id": str(i), "nama": f"c{i}",
            "niche_utama": niche, "bahasa_terdeteksi": bahasa, "ev_bersih_usd": ev}

def main():
    tgl = date(2026, 12, 29)
    # 12 hiburan inggris (surplus 2), 3 jerman, 50 pengisi bisnis inggris
    pool = [c(i, "musik", "inggris", 100 - i) for i in range(12)]
    pool += [c(100 + i, "edukasi", "jerman") for i in range(3)]
    pool += [c(200 + i, "bisnis", "inggris", 50 - i / 100) for i in range(50)]
    r = R.susun(pool, [], tgl)
    expect("kuota top1 10, surplus tidak jadi pengisi",
           (r["per_kombinasi"][0]["terisi"], any(x["id"] in ("10", "11") for x in r["rekomendasi"])), (10, False))
    expect("kekurangan jerman dilaporkan", r["per_kombinasi"][2]["kurang"], 7)
    expect("total 60 via pengisi berlabel",
           (r["total"], r["pengisi"], all(x["klaster"] == "pengisi di luar top 6"
            for x in r["rekomendasi"] if x["jenis"] == "pengisi")), (60, 47, True))
    expect("semua unik", len({(x["papan"], x["id"]) for x in r["rekomendasi"]}), 60)
    # batas 4 hari: c0 muncul 25-28 Des -> dikeluarkan 29 Des
    riwayat = [{"tanggal": f"2026-12-{d}", "papan": "content-rewards", "id": "0"} for d in (25, 26, 27, 28)]
    r2 = R.susun(pool, riwayat, tgl)
    expect("hari ke-5 berturut-turut dikeluarkan",
           any(x["id"] == "0" for x in r2["rekomendasi"]), False)
    expect("pengulangan tercatat", r2["rekomendasi"][0]["pengulangan_berturut"], 1)
    # kolam tipis: total apa adanya
    r3 = R.susun(pool[:5], [], tgl)
    expect("kurang dari 60 apa adanya", (r3["total"], r3["kurang_total"]), (5, 55))
    # v0.34.10 perangkingan terpisah per platform: YouTube dan TikTok daftar sendiri
    pool2 = []
    for i in range(12):
        x = c(300 + i, "musik", "inggris", 100 - i); x["platforms"] = ["youtube", "tiktok"]; pool2.append(x)
    for i in range(3):
        x = c(400 + i, "musik", "inggris", 200 - i); x["platforms"] = ["tiktok"]; pool2.append(x)
    for i in range(2):
        x = c(500 + i, "musik", "inggris", 300 - i); x["platforms"] = ["instagram"]; pool2.append(x)
    rp = R.susun_per_platform(pool2, [], tgl)
    yt = [x["id"] for x in rp["per_platform"]["youtube"]["rekomendasi"]]
    tt = [x["id"] for x in rp["per_platform"]["tiktok"]["rekomendasi"]]
    expect("v0.34.10 daftar YouTube hanya penerima YouTube, TikTok-saja/Meta tidak masuk",
           (len(yt), any(i.startswith("4") or i.startswith("5") for i in yt)), (10, False))
    expect("v0.34.10 daftar TikTok urut EV platform itu, TikTok-saja EV tinggi di depan",
           tt[:3], ["400", "401", "402"])
    expect("v0.34.10 campaign penerima keduanya boleh di kedua daftar, field platform tercatat",
           ("303" in yt and "303" in tt,
            {x["platform"] for x in rp["rekomendasi"]}), (True, {"youtube", "tiktok"}))
    print("\nSEMUA PASS" if not FAILS else f"\n{len(FAILS)} GAGAL: {FAILS}")
    return 1 if FAILS else 0

if __name__ == "__main__":
    sys.exit(main())
