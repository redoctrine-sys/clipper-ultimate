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
            "niche_utama": niche, "bahasa_terdeteksi": bahasa, "ev_bersih_usd": ev,
            "sisa_budget_usd": 5000}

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
    # v0.34.15 payout platform daftar jelek gugur walau TikTok bagus; skor baris per daftar
    x = c(900, "musik", "inggris", 10.0); x.update(platforms=["youtube", "tiktok"], cpm_usd=2.0,
        sisa_budget_usd=5000, payout_per_platform={"tiktok": {"cpm_usd": 2.0, "min_payout_usd": 2.0},
        "youtube": {"cpm_usd": 0.1, "min_payout_usd": 5.0}})
    rp2 = R.susun_per_platform([x], [], tgl)
    expect("v0.34.15 payout YouTube views-to-pay 50.000 gugur dari daftar YouTube, TikTok tetap",
           (rp2["per_platform"]["youtube"]["total"], rp2["per_platform"]["tiktok"]["total"]), (0, 1))
    y = c(901, "musik", "inggris", 10.0); y.update(platforms=["youtube", "tiktok"], cpm_usd=1.0,
        sisa_budget_usd=5000, payment_score=15.0, bobot_platform=1.5,
        payout_per_platform={"tiktok": {"cpm_usd": 1.0, "min_payout_usd": 1.0},
        "youtube": {"cpm_usd": 1.0, "min_payout_usd": 1.0}})
    rp3 = R.susun_per_platform([y], [], tgl)
    expect("v0.34.15 baris TikTok skor x1,0 bukan x1,5 platform terbaik",
           (rp3["per_platform"]["tiktok"]["rekomendasi"][0]["payment_score"],
            rp3["per_platform"]["youtube"]["rekomendasi"][0]["payment_score"]), (10.0, 15.0))
    z = c(902, "musik", "inggris", 99.0); z.update(platforms=["instagram"])
    expect("v0.34.15 susun gabungan Meta saja tanpa bobot tidak masuk",
           R.susun([z], [], tgl)["total"], 0)
    # v0.34.16 perintah pemilik 31 Des 2026: budget tak diketahui wajib dicari
    # tahu dari halaman campaign asli dulu; berlabel saja tidak boleh masuk
    # rekomendasi, walau EV tertinggi dan slot kosong.
    for sisa in (None, "tidak diketahui", True, 149.99):
        u = c(910, "musik", "inggris", 999.0)
        u.update(platforms=["youtube", "tiktok"], sisa_budget_usd=sisa)
        rp_u = R.susun_per_platform([u], [], tgl)
        expect(f"v0.34.16 budget {sisa!r} tidak masuk rekomendasi YouTube/TikTok/gabungan",
               (rp_u["per_platform"]["youtube"]["total"],
                rp_u["per_platform"]["tiktok"]["total"],
                R.susun([u], [], tgl)["total"]), (0, 0, 0))
    u = c(911, "musik", "inggris", 999.0); u.update(platforms=["youtube"], sisa_budget_usd=None)
    expect("v0.34.16 budget tak diketahui dihitung sebagai antrean cek halaman asli",
           R.susun_per_platform([u], [], tgl)["per_platform"]["youtube"]
           ["dikeluarkan_budget_tidak_diketahui"], 1)
    # sesudah dicari tahu di halaman asli: angka >=$150 + bukti sumber masuk
    v = c(912, "musik", "inggris", 999.0)
    v.update(platforms=["youtube"], sisa_budget_usd=150,
             budget_sumber={"url_halaman": "https://contoh.invalid/campaign/912",
                            "dicek_pada": "2026-12-31T07:40:00+07:00",
                            "bukti": "sisa budget $150 di halaman campaign"})
    baris_v = R.susun_per_platform([v], [], tgl)["per_platform"]["youtube"]["rekomendasi"]
    expect("v0.34.16 budget hasil cek halaman asli >=$150 masuk + bukti terbawa",
           (len(baris_v), baris_v[0]["budget_terverifikasi"],
            baris_v[0]["budget_sumber"]["url_halaman"]),
           (1, True, "https://contoh.invalid/campaign/912"))
    # bukti sumber rusak = angka tidak dipercaya, tetap di luar
    w = dict(v, id="913", budget_sumber={"url_halaman": "bukan-url", "bukti": ""})
    expect("v0.34.16 budget_sumber rusak tidak masuk rekomendasi",
           R.susun_per_platform([w], [], tgl)["per_platform"]["youtube"]["total"], 0)
    print("\nSEMUA PASS" if not FAILS else f"\n{len(FAILS)} GAGAL: {FAILS}")
    return 1 if FAILS else 0

if __name__ == "__main__":
    sys.exit(main())
