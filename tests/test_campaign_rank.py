#!/usr/bin/env python3
"""test_campaign_rank.py — uji campaign_rank.py (v0.12.2). Data sintetis; TANPA jaringan.
Cara pakai: python3 test_campaign_rank.py   (exit 1 bila ada FAIL)."""
import ast, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); import _jalur
import campaign_rank as cr

FAILS = []


def expect(nama, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" (dapat {got!r}, mau {want!r})"))
    if not ok:
        FAILS.append(nama)


def cri(id, rate=100, minp=100, bud=100000, spent=10000, views=300000, appr=100, platforms=("youtube",), tipe="cpm", **kw):
    d = {"id": id, "name": id, "platforms": list(platforms), "payoutType": tipe,
         "payouts": [{"platform": p, "rateCents": rate, "minPayoutCents": minp} for p in platforms] if rate is not None else [{"platform": p, "minPayoutCents": minp} for p in platforms],
         "budgetCents": bud, "metrics": {"budgetSpentCents": spent, "totalViews": views, "approvedSubmissionCount": appr},
         "requiresApplication": False, "description": "klip podcast"}
    d.update(kw)
    return d


def ids(res, k="shortlist"):
    return [r["id"] for r in res[k]]


def main():
    R = lambda data, **kw: cr.rank(data, "cr", "youtube", kw.pop("v", 2000), **kw)

    # rumus: CPM $1 (100 sen), min payout $1 -> v2p 1000; avg views 3000 -> expected $3
    r = R([cri("a")])
    s = r["shortlist"][0]
    expect("views-to-pay = min_payout ÷ CPM × 1000", s["views_to_pay"], 1000)
    expect("expected $/klip = (total/approved/1000) × CPM", s["expected_usd_per_clip"], 3.0)
    expect("sisa budget = budgetCents - spent", s["sisa_budget_usd"], 900.0)

    # urutan ranking
    r = R([cri("rendah", views=100000), cri("tinggi", views=900000), cri("tengah", views=300000)])
    expect("ranking turun menurut expected $/klip", ids(r), ["tinggi", "tengah", "rendah"])

    # gate views-to-pay
    r = R([cri("mahal", minp=2000)], v=2000)  # v2p = 20.000
    expect("NEGATIF gate: views-to-pay 20.000 > 2.000 ditolak", (ids(r), ids(r, "ditolak")), ([], ["mahal"]))
    r = R([cri("pas", minp=200)], v=2000)    # v2p = 2.000 tepat
    expect("gate: views-to-pay = views realistis lolos", ids(r), ["pas"])
    for bad in (None, 0, -5, "banyak"):
        try:
            cr.rank([cri("a")], "cr", "youtube", bad); expect(f"NEGATIF views_realistis={bad!r} ditolak", False, True)
        except ValueError:
            expect(f"NEGATIF views_realistis={bad!r} ditolak", True, True)

    # filter budget / bps / platform / gambling
    expect("NEGATIF sisa budget < $150 ditolak", ids(R([cri("kering", bud=10000, spent=0)]), "ditolak"), ["kering"])
    expect("ambang budget dapat diubah", ids(R([cri("kering", bud=10000, spent=0)], min_budget_usd=100)), ["kering"])
    expect("NEGATIF budgetProgressBps ≥ 9800 ditolak", ids(R([cri("hampir", budgetProgressBps=9800)]), "ditolak"), ["hampir"])
    expect("budgetProgressBps 9799 masih lolos", ids(R([cri("masih", budgetProgressBps=9799)])), ["masih"])
    expect("NEGATIF platform tujuan tak diterima", ids(R([cri("tt", platforms=("tiktok",))]), "ditolak"), ["tt"])
    expect("NEGATIF deskripsi gambling ditolak", ids(R([cri("judi", description="Promote our CASINO app")]), "ditolak"), ["judi"])

    # tipe payout bukan CPM, CPM hilang, duplikat
    r = R([cri("pp", tipe="perPost", rate=None)])
    expect("perPost di luar ranking (bukan ditebak)", (ids(r), ids(r, "di_luar_ranking")), ([], ["pp"]))
    expect("NEGATIF CPM hilang pada cpm -> tak bisa dihitung = ditolak", ids(R([cri("nol", rate=None)]), "ditolak"), ["nol"])
    expect("dedupe per id", len(R([cri("d"), cri("d"), cri("e")])["shortlist"]), 2)

    # flag
    f = R([cri("ap", requiresApplication=True, configuration={"requirement": {"preApproval": True}}, appr=5)])["shortlist"][0]["flag"]
    expect("flag: aplikasi, draft-first, sampel kecil", (any("aplikasi" in x for x in f), any("draft_first" in x for x in f), "sampel_kecil_tidak_andal" in f), (True, True, True))
    f = R([cri("pakai", bud=400000, spent=340000)])["shortlist"][0]["flag"]  # 85% terpakai, sisa $600
    expect("flag: budget terpakai ≥80%", any("budget_terpakai_85" in x for x in f), True)
    f = R([cri("tanpa", views=None, appr=None)])["shortlist"][0]["flag"]
    expect("expected tidak diketahui -> flag, tetap tidak dikarang", ("expected_tidak_diketahui" in f, R([cri("tanpa", views=None, appr=None)])["shortlist"][0]["expected_usd_per_clip"]), (True, None))
    r = R([cri("tanpa", views=None, appr=None), cri("ada", views=300000)])
    expect("expected tidak diketahui diurutkan terakhir", ids(r), ["ada", "tanpa"])

    # format Clipster
    ck = {"data": [{"id": "k1", "name": "K1", "allowed_platforms": ["youtube"], "rate_per_one_thousand_views": 2, "minimum_views_for_earnings": 1500,
                    "minimum_followers": 1000, "is_application_only": True, "geo_rules": {"allow": ["ID"]}, "guidelines": "podcast"},
                   {"id": "k2", "name": "K2", "allowed_platforms": ["youtube"], "rate_per_one_thousand_views": 2, "minimum_views_for_earnings": 50000, "guidelines": ""}]}
    r = cr.rank(ck, "clipster", "youtube", 2000)
    expect("Clipster: gate pakai minimum_views_for_earnings; k2 ditolak", (ids(r), ids(r, "ditolak")), (["k1"], ["k2"]))
    expect("Clipster: min followers dan geo menjadi flag; budget tak diketahui = antrean cek halaman asli", (any("min_followers_1000" in x for x in r["shortlist"][0]["flag"]), "cek_geo_rules" in r["shortlist"][0]["flag"], "budget_tidak_diketahui_wajib_cek_halaman_asli" in r["shortlist"][0]["flag"]), (True, True, True))
    expect("Clipster: followers diberikan & kurang -> ditolak", ids(cr.rank(ck, "clipster", "youtube", 2000, followers=200), "ditolak"), ["k1", "k2"])

    # format normal + masukan rusak
    nm = [{"id": "n1", "nama": "N1", "cpm_usd": 1.5, "min_payout_usd": 3, "sisa_budget_usd": 1000, "total_views": 200000, "approved_count": 50}]
    s = cr.rank(nm, "normal", "youtube", 5000)["shortlist"][0]
    expect("format normal: v2p 2000, expected 6", (s["views_to_pay"], s["expected_usd_per_clip"]), (2000, 6.0))
    for nama, bad in [("masukan bukan daftar", {"x": 1}), ("masukan string", "abc")]:
        try:
            cr.rank(bad, "cr", "youtube", 2000); expect("NEGATIF " + nama, False, True)
        except ValueError:
            expect("NEGATIF " + nama, True, True)
    expect("entri bukan objek dilaporkan, tidak crash", len(R([cri("z"), 5, None])["ditolak"]), 2)

    # CLI
    w = tempfile.mkdtemp(prefix="cr_test_")
    try:
        ip = os.path.join(w, "in.json"); json.dump({"campaigns": [cri("a"), cri("b", minp=99999)]}, open(ip, "w"))
        op = os.path.join(w, "out.json")
        p = subprocess.run([sys.executable, _jalur.S("campaign_rank.py"), "--input", ip, "--format", "cr", "--platform", "youtube", "--views-realistis", "2000", "--out", op], capture_output=True, text=True)
        expect("CLI rc 0 + ringkasan", (p.returncode, "shortlist 1 | ditolak 1" in p.stdout), (0, True))
        expect("CLI --out JSON", json.load(open(op))["shortlist"][0]["id"], "a")
        p = subprocess.run([sys.executable, _jalur.S("campaign_rank.py"), "--input", ip, "--format", "cr", "--platform", "youtube"], capture_output=True, text=True)
        expect("NEGATIF CLI tanpa --views-realistis -> rc 2 (wajib)", p.returncode, 2)
        p = subprocess.run([sys.executable, _jalur.S("campaign_rank.py"), "--input", os.path.join(w, "tidak.json"), "--format", "cr", "--platform", "youtube", "--views-realistis", "1"], capture_output=True, text=True)
        expect("NEGATIF CLI masukan hilang -> rc 1", p.returncode, 1)
    finally:
        import shutil; shutil.rmtree(w, ignore_errors=True)

    # Langkah 8 geo: syarat dari teks = flag [T] saja, EV tidak turun tanpa geo_rules resmi.
    ev_polos = R([cri("polos")])["shortlist"][0]
    ev_geo = R([cri("bergeo", description="klip podcast, 50% of views from US")])["shortlist"][0]
    expect("Langkah8 rank: geo teks tidak mengurangi EV, flag [T] muncul",
           (ev_geo["ev_bersih_usd"] == ev_polos["ev_bersih_usd"],
            any("[T]" in f and "geo" in f for f in ev_geo["flag"])), (True, True))

    # read-only / tanpa jaringan: tidak ada impor jaringan, tidak ada literal URL
    src = open(_jalur.S("campaign_rank.py")).read()
    imp = set()
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Import): imp |= {x.name.split(".")[0] for x in n.names}
        elif isinstance(n, ast.ImportFrom): imp.add((n.module or "").split(".")[0])
    expect("campaign_rank tanpa impor jaringan", imp & {"urllib", "socket", "http", "requests", "httpx"}, set())
    expect("campaign_rank tanpa endpoint di-hardcode", "https://" in src or "http://" in src, False)

    nf = len(FAILS)
    print("\nSEMUA PASS" if not nf else f"\n{nf} GAGAL: {FAILS}")
    return 1 if nf else 0


if __name__ == "__main__":
    sys.exit(main())
