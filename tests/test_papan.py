#!/usr/bin/env python3
"""test_papan.py — uji data papan + rumus EV bersih (v0.14.0). Tanpa jaringan.  python3 test_papan.py (exit 1 bila ada FAIL)."""
import ast, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import _jalur
import papan as P

FAILS = []


def expect(nama, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" (dapat {got!r}, mau {want!r})"))
    if not ok: FAILS.append(nama)


def main():
    dasar = dict(papan="content-rewards", cpm=5, views_to_pay=1000, views_median_ev=1000, cap=750, rata_views=4000, approved=100, approval=0.5, terpakai_persen=50)
    ev = lambda **k: P.ev_bersih(**dict(dasar, **k))
    r = ev()
    expect("EV dihitung tangan: 20 × 0,5 floor × 0,5 approval × 0,9", (r["ev_usd"], r["asumsi"]), (4.5, []))
    f = r["faktor"]
    expect("faktor yang dilaporkan bila dikalikan = EV", round(f["bruto_usd"] * f["lewat_floor"] * f["approval"] * f["geo"] * f["budget"] * (1 - f["fee"]) * (1 - f["relay"]), 4), r["ev_usd"])
    # tiap faktor yang memburuk menurunkan EV (dulu approval, cap, fee, geo tidak dihitung)
    expect("cap memotong bruto", ev(cap=10)["ev_usd"], 2.25)
    expect("approval pemula 3% bila tidak diberikan, tercatat sebagai asumsi", (ev(approval=None)["ev_usd"], any("approval" in x for x in ev(approval=None)["asumsi"])), (0.27, True))
    expect("fee TryBuzzer 20% dikurangkan", ev(papan="trybuzzer")["ev_usd"], 4.0)
    expect("fee tidak diketahui: asumsi ditulis", any("fee papan tidak diketahui" in x for x in ev(papan="vyro")["asumsi"]), True)
    expect("relay ClipHub 2%", (ev(papan="cliphub")["faktor"]["relay"], ev(papan="cliphub")["ev_usd"]), (0.02, 4.41))
    expect("floor 10x views realistis menurunkan peluang", ev(views_to_pay=10000)["faktor"]["lewat_floor"], 0.091)
    # gate saring 2000 tidak menaikkan EV: median EV tetap 1000 (review Sonnet 28 Des)
    lemah = dict(papan="content-rewards", cpm=1, views_to_pay=1000, cap=None, rata_views=None, approved=0, approval=0.5, terpakai_persen=50)
    ev_gate = P.ev_bersih(**lemah, views_median_ev=P.MEDIAN_VIEWS_EV)
    expect("median EV bawaan 1000, floor vtp=1000 = 0,5, bruto 1000 views",
           (P.MEDIAN_VIEWS_EV, ev_gate["faktor"]["lewat_floor"], ev_gate["faktor"]["views"]), (1000, 0.5, 1000))
    expect("median EV eksplisit 2000 menaikkan bruto floor",
           P.ev_bersih(**lemah, views_median_ev=2000)["faktor"]["views"], 2000)
    US = {"negara": ["US"], "min_persen": 40}
    expect("M2 geo: terpenuhi 1; terukur di bawah syarat = 0 (FAIL bayaran 0); belum terukur = penalti + asumsi",
           (ev(geo=US, geo_akun={"US": 45})["faktor"]["geo"], ev(geo=US, geo_akun={"US": 20})["faktor"]["geo"], ev(geo=US)["faktor"]["geo"], any("belum terukur" in x for x in ev(geo=US)["asumsi"])), (1.0, 0.0, 0.5, True))
    expect("M2 geo tier-1 jumlah 45 < 60 -> 0; 65 >= 60 -> 1",
           (P.faktor_geo({"negara": list(P.TIER1), "min_persen": 60}, {"US": 30, "GB": 15})[0],
            P.faktor_geo({"negara": list(P.TIER1), "min_persen": 60}, {"US": 40, "GB": 25})[0]), (0.0, 1.0))
    expect("M1 bruto bersyarat floor: CPM $1 floor 2000 median 1000 -> bruto $2",
           P.ev_bersih("content-rewards", 1, 2000, cap=750, approval=0.5, terpakai_persen=50)["faktor"]["bruto_usd"], 2.0)
    expect("M3 rata-rata views juara dibatasi median x4", ev(rata_views=900000, approved=100)["faktor"]["views"], 4000)
    expect("budget: 80% aman, 89% separuh, 98% nol", [round(P.faktor_budget(x)[0], 3) for x in (80, 89, 98, 100)], [1.0, 0.5, 0.0, 0.0])
    expect("budget: sisa 3,5 hari = 0,5 walau baru 10% terpakai", P.faktor_budget(10, 3.5)[0], 0.5)
    expect("sampel kecil: rata-rata viral tidak dipakai", (ev(approved=5, rata_views=900000)["faktor"]["views"], ev()["faktor"]["views"]), (1000, 4000))
    expect("NEGATIF CPM/floor tidak diketahui -> None, bukan 0", (ev(cpm=None)["ev_usd"], ev(views_to_pay=None)["ev_usd"]), (None, None))
    # syarat geo dari teks/aturan
    g = P.geo_dari_teks
    expect("geo teks: AS, U.S., UK, tier 1", [(x or {}).get("negara", [None])[0] if x else None for x in (g("40%+ views from the US"), g("40% of views from U.S. only"), g("70% UK traffic"), g("50% Tier 1 audience"))], ["US", "US", "GB", "US"])
    expect("geo teks: ambang terberat dipakai", g("30% german audience. 55% views from the US")["min_persen"], 55)
    expect("KONTROL bukan syarat geo", [g(x) for x in ("60% of viewers follow us", "100% original clips", "keep 20% of the US flag visible", "")], [None] * 4)
    expect("geo Clipster: gte dipakai, lte diabaikan", P.geo_dari_aturan([{"countries": ["us"], "operator": "gte", "threshold": 40}, {"countries": ["IN"], "operator": "lte", "threshold": 70}]), {"negara": ["US"], "min_persen": 40.0})
    expect("kata terlarang: young adult & Judith lolos; adult & judi kena", [P.kena_terlarang(t, ("adult", "judi", "casino")) for t in ("Young adult fantasy film", "Judith movie", "adult content", "situs judi")], [[], [], ["adult"], ["judi"]])
    expect("geo akun CLI", P.baca_geo_akun(["us=45", "GB=10.5"]), {"US": 45.0, "GB": 10.5})
    for x in ("US", "US=120", "USA=3"):
        try: P.baca_geo_akun([x]); expect(f"NEGATIF geo akun {x}", False, True)
        except ValueError: expect(f"NEGATIF geo akun {x}", True, True)
    # data papan: lengkap, jujur, sama dengan dokumen
    import campaign_hunter as ch
    expect("semua papan Hunter ada di data papan", [x for x in ch.URUTAN_PAPAN if x not in P.PAPAN], [])
    expect("jendela submit per papan; tidak diketahui = None", [P.jendela_submit(x) for x in ("content-rewards", "clipster", "konten.com", "vyro", "entah")], [30, 1440, 1440, None, None])
    dok = open(os.path.join(HERE, "..", "lapisan", "hunter", "payout-papan.md"), encoding="utf-8").read()
    expect("lapisan/hunter/payout-papan.md = keluaran papan.py --markdown", P.markdown_matriks() in dok, True)
    imp = {(x.name if isinstance(n, ast.Import) else n.module).split(".")[0] for n in ast.walk(ast.parse(open(_jalur.S("papan.py"), encoding="utf-8").read())) if isinstance(n, (ast.Import, ast.ImportFrom)) for x in n.names}
    expect("papan.py hanya re + sys (tanpa jaringan)", imp, {"re", "sys"})
    # bobot platform perangkingan (keputusan pemilik 30 Des 2026) [T] n=2
    expect("bobot: YouTube 1,5 TikTok 1,0 Meta 0",
           (P.BOBOT_PLATFORM["youtube"], P.BOBOT_PLATFORM["tiktok"], P.BOBOT_PLATFORM["instagram"],
            P.BOBOT_PLATFORM["facebook"], P.BOBOT_PLATFORM["threads"]), (1.5, 1.0, 0.0, 0.0, 0.0))
    expect("bobot campaign dari platform terbaik; Meta/snapchat 0; kosong netral",
           [P.bobot_platform(x) for x in (["tiktok", "youtube"], ["tiktok", "instagram"],
            ["instagram", "facebook"], ["YouTube Shorts"], [], ["snapchat"])],
           [(1.5, "youtube"), (1.0, "tiktok"), (0.0, "instagram"), (1.5, "youtube"), (1.0, None), (0.0, "snapchat")])
    print("\nSEMUA PASS" if not FAILS else f"\n{len(FAILS)} GAGAL: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__": sys.exit(main())
