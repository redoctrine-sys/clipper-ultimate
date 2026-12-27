#!/usr/bin/env python3
"""test_campaign_tracker.py — uji campaign_tracker.py (v0.12.2). Fixture sintetis, tanpa jaringan.
Cara pakai: python3 test_campaign_tracker.py   (exit 1 bila ada FAIL)."""
import datetime, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import campaign_tracker as ct

FAILS = []


def expect(nama, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" (dapat {got!r}, mau {want!r})"))
    if not ok:
        FAILS.append(nama)


def T(s):
    return ct.parse_t(s)


def main():
    led = ct.new_ledger()
    a = ct.add_clip(led, "c1", "content-rewards", "ch1", "https://example.invalid/a", "2026-12-21T20:00")
    b = ct.add_clip(led, "c1", "content-rewards", "ch1", "https://example.invalid/b", "2026-12-21T20:10", window_min=1440)
    expect("id berurutan", (a, b), (1, 2))
    expect("status awal belum_submit", led["klip"][0]["status"], "belum_submit")
    expect("waktu tanpa zona dibaca WIB", T("2026-12-21T20:00"), datetime.datetime(2026, 12, 21, 13, 0, tzinfo=datetime.timezone.utc))
    try:
        ct.add_clip(led, "c1", "p", "ch", "u", "bukan-tanggal"); expect("NEGATIF tanggal rusak ditolak", False, True)
    except ValueError:
        expect("NEGATIF tanggal rusak ditolak", True, True)

    # pengingat jendela submit
    r = {kid: (lbl, m) for kid, lbl, m in ct.reminders(led, T("2026-12-21T20:10"))}
    expect("pengingat: 20 mnt tersisa dari 30", (r[1][0], "sisa 20 mnt" in r[1][1]), ("SUBMIT", True))
    r = {kid: lbl for kid, lbl, _ in ct.reminders(led, T("2026-12-21T20:31"))}
    expect("pengingat: jendela 30 mnt lewat -> LEWAT; jendela 24 jam masih SUBMIT", (r[1], r[2]), ("LEWAT", "SUBMIT"))
    r = {kid: lbl for kid, lbl, _ in ct.reminders(led, T("2026-12-21T20:30"))}
    expect("pengingat: tepat di batas 30 mnt masih SUBMIT", r[1], "SUBMIT")

    # submit
    telat = ct.submit(led, 1, "2026-12-21T20:25")
    expect("submit dalam jendela: telat <= 0, status pending", (telat <= 0, led["klip"][0]["status"]), (True, "pending"))
    c = ct.add_clip(led, "c1", "content-rewards", "ch1", "https://example.invalid/c", "2026-12-21T21:00")
    telat = ct.submit(led, c, "2026-12-21T21:45")
    expect("submit lewat jendela: telat 15 mnt", round(telat), 15)
    ids = {kid for kid, _, _ in ct.reminders(led, T("2026-12-21T22:00"))}
    expect("klip yang sudah submit tidak diingatkan lagi", (1 in ids, c in ids), (False, False))

    # semantik status + earnings
    ct.set_status(led, 1, "tracking")
    expect("tracking tidak dihitung earnings; audit diam bila $0", ct.audit(led), [])
    led["klip"][0]["earn_usd"] = 2.5
    expect("NEGATIF audit: earnings > 0 saat tracking", len(ct.audit(led)), 1)
    ct.set_status(led, 1, "review_required")
    expect("review_required -> pengingat REVIEW", any(l == "REVIEW" for _, l, _ in ct.reminders(led, T("2026-12-22T09:00"))), True)
    expect("NEGATIF audit: earnings > 0 saat review_required", len(ct.audit(led)), 1)
    ct.set_status(led, 1, "approved", "2026-12-22T09:00")
    expect("approved: audit bersih", ct.audit(led), [])
    try:
        ct.set_status(led, 1, "setuju"); expect("NEGATIF status tak dikenal ditolak", False, True)
    except ValueError:
        expect("NEGATIF status tak dikenal ditolak", True, True)
    try:
        ct.set_status(led, 99, "paid"); expect("NEGATIF id tak ada ditolak", False, True)
    except KeyError:
        expect("NEGATIF id tak ada ditolak", True, True)
    ct.set_status(led, 2, "approved")
    expect("NEGATIF audit: approved tanpa tanggal approve", any("tanpa tanggal approve" in m for m in ct.audit(led)), True)

    # jadwal cair
    expect("jadwal cair = approve + 7 + 3 hari", ct.payout_date(led, led["klip"][0]).date(), datetime.date(2027, 1, 1))
    expect("belum approve -> tanpa jadwal cair", ct.payout_date(led, led["klip"][2]), None)
    led["pengaturan"]["hold_days"] = 5
    expect("jadwal cair mengikuti pengaturan (7+5)", ct.payout_date(led, led["klip"][0]).date(), datetime.date(2027, 1, 3))
    led["pengaturan"]["hold_days"] = 3
    expect("belum waktunya cair: tanpa pengingat CAIR", any(l == "CAIR" for _, l, _ in ct.reminders(led, T("2026-12-31T00:00"))), False)
    expect("sudah waktunya cair: pengingat CAIR", any(l == "CAIR" for _, l, _ in ct.reminders(led, T("2027-01-01T12:00"))), True)

    # pending-clip cap
    L = ct.new_ledger()
    for i, st in enumerate(["pending", "rejected", "deleted", "approved", "belum_submit", "tracking"]):
        k = ct.add_clip(L, "cx", "content-rewards", "ch1", f"u{i}", "2026-12-21T10:00", grup="grupA")
        ct.set_status(L, k, st)
    ct.add_clip(L, "cy", "content-rewards", "ch1", "uz", "2026-12-21T10:00", grup="grupB")
    expect("pending dihitung: pending+rejected+deleted+tracking (bukan approved/belum_submit)", ct.count_pending(L, "grupA"), 4)
    n, cap, msg = ct.pending_report(L, "grupA")
    expect("NEGATIF batas belum diisi = tidak diketahui, anggap penuh", (n, cap, "TIDAK DIKETAHUI" in msg), (4, None, True))
    L["grup"]["grupA"] = {"pending_cap": 4}
    expect("NEGATIF cap tercapai -> PENUH", "PENUH" in ct.pending_report(L, "grupA")[2], True)
    L["grup"]["grupA"] = {"pending_cap": 5}
    expect("cap belum tercapai -> sisa 1", ct.pending_report(L, "grupA")[2], "sisa 1")
    expect("grup lain terpisah", ct.count_pending(L, "grupB"), 0)

    # ringkasan + impor
    L2 = ct.new_ledger()
    n = ct.import_json(L2, [{"campaign": "c1", "platform": "clipster", "channel": "ch1", "url": "u1", "posted_at": "2026-12-20T10:00", "status": "approved", "views": 1500, "earn_usd": 1.5, "approved_at": "2026-12-21T10:00"},
                            {"campaign": "c1", "platform": "clipster", "channel": "ch1", "url": "u2", "posted_at": "2026-12-20T11:00", "status": "rejected", "views": 10}])
    s = ct.summary(L2)[("c1", "clipster", "ch1")]
    expect("impor JSON + ringkasan", (n, s["klip"], s["views"], s["earn_usd"], s["approved"], s["rejected"]), (2, 2, 1510, 1.5, 1, 1))
    for nama, bad in [("entri tanpa url", [{"campaign": "c", "platform": "p", "channel": "ch", "posted_at": "2026-12-20T10:00"}]),
                      ("status impor tak dikenal", [{"campaign": "c", "platform": "p", "channel": "ch", "url": "u", "posted_at": "2026-12-20T10:00", "status": "ok"}])]:
        try:
            ct.import_json(ct.new_ledger(), bad); expect("NEGATIF impor " + nama, False, True)
        except ValueError:
            expect("NEGATIF impor " + nama, True, True)

    # loop retensi pasca-posting: catat + validasi
    L3 = ct.new_ledger()
    r1 = ct.add_clip(L3, "c1", "clipster", "ch1", "ur1", "2026-12-20T10:00")
    expect("klip baru: field retensi bawaan", (L3["klip"][0]["completion_pct"], L3["klip"][0]["diagnosis_bocor"], L3["klip"][0]["variabel_hook"]), (None, "", ""))
    ct.set_retensi(L3, r1, completion_pct=62.5, diagnosis_bocor="cliff", variabel_hook="hook: pertanyaan di detik 0")
    expect("retensi tercatat", (L3["klip"][0]["completion_pct"], L3["klip"][0]["diagnosis_bocor"], L3["klip"][0]["variabel_hook"]),
           (62.5, "cliff", "hook: pertanyaan di detik 0"))
    ct.set_retensi(L3, r1, diagnosis_bocor="bleed")
    expect("retensi sebagian: field lain tidak berubah", (L3["klip"][0]["completion_pct"], L3["klip"][0]["diagnosis_bocor"]), (62.5, "bleed"))
    for nama, kw in [("completion -1", {"completion_pct": -1}), ("completion 101", {"completion_pct": 101}),
                     ("diagnosis di luar enum", {"diagnosis_bocor": "jatuh"}), ("tanpa field", {})]:
        try:
            ct.set_retensi(L3, r1, **kw); expect("NEGATIF retensi " + nama, False, True)
        except ValueError:
            expect("NEGATIF retensi " + nama, True, True)
    try:
        ct.set_retensi(L3, r1, completion_pct=10, diagnosis_bocor="jatuh"); expect("NEGATIF retensi campuran invalid", False, True)
    except ValueError:
        expect("NEGATIF retensi campuran invalid tidak mengubah apa pun", L3["klip"][0]["completion_pct"], 62.5)
    try:
        ct.set_retensi(L3, 99, completion_pct=10); expect("NEGATIF retensi id tak ada", False, True)
    except KeyError:
        expect("NEGATIF retensi id tak ada", True, True)
    ct.set_retensi(L3, r1, completion_pct=0); ct.set_retensi(L3, r1, completion_pct=100)
    expect("retensi batas 0 dan 100 diterima", L3["klip"][0]["completion_pct"], 100)

    # median views klip sendiri: n terakhir urut posted_at (bukan urut id), views 0 = belum tercatat
    L4 = ct.new_ledger()
    for i in range(12, 0, -1):  # id terbalik terhadap posted_at; views 100..1200 mengikuti tanggal
        k = ct.add_clip(L4, "c1", "clipster", "ch1", f"um{i}", f"2026-12-{i:02d}T10:00")
        ct._get(L4, k)["views"] = i * 100
    k = ct.add_clip(L4, "c1", "clipster", "ch1", "um0", "2026-12-13T10:00")  # terbaru tapi views belum tercatat
    h = ct.median_views(L4)
    expect("median 10 terakhir views>0 (300..1200)", (h["median"], h["n"]), (750, 10))
    expect("median urut posted_at lama->baru", [x["views"] for x in h["klip"]], [i * 100 for i in range(3, 13)])
    expect("median n=3", (ct.median_views(L4, 3)["median"], ct.median_views(L4, 3)["n"]), (1100, 3))
    expect("median n melebihi data: n aktual", (ct.median_views(L4, 99)["median"], ct.median_views(L4, 99)["n"]), (650, 12))
    expect("median ledger kosong", (ct.median_views(ct.new_ledger())["median"], ct.median_views(ct.new_ledger())["n"]), (None, 0))
    try:
        ct.median_views(L4, 0); expect("NEGATIF median n=0 ditolak", False, True)
    except ValueError:
        expect("NEGATIF median n=0 ditolak", True, True)

    # ledger lama tanpa field retensi tetap terbaca (load + median + retensi)
    w0 = tempfile.mkdtemp(prefix="ct_lama_")
    try:
        lp0 = os.path.join(w0, "lama.json")
        json.dump({"versi": 1, "klip": [{"id": 7, "campaign": "c1", "grup": "c1", "platform": "clipster", "channel": "ch1",
                                         "url": "u7", "posted_at": "2026-12-19T10:00", "window_min": 30, "submitted_at": None,
                                         "status": "approved", "views": 500, "earn_usd": 1.0, "approved_at": "2026-12-20T10:00",
                                         "alasan": "", "catatan": ""}]}, open(lp0, "w"))
        lama = ct.load(lp0)
        expect("ledger lama: field retensi diisi bawaan saat load",
               (lama["klip"][0]["completion_pct"], lama["klip"][0]["diagnosis_bocor"], lama["klip"][0]["variabel_hook"]), (None, "", ""))
        expect("ledger lama: median jalan", (ct.median_views(lama)["median"], ct.median_views(lama)["n"]), (500, 1))
        ct.set_retensi(lama, 7, diagnosis_bocor="late-cliff")
        expect("ledger lama: retensi bisa dicatat", lama["klip"][0]["diagnosis_bocor"], "late-cliff")
        expect("ledger lama: field hasil diisi bawaan None saat load",
               (lama["klip"][0]["geo_persen"], lama["klip"][0]["engagement_persen"], lama["klip"][0]["views_48jam"],
                lama["klip"][0]["views_7hari"], lama["klip"][0]["menit_produksi"]), (None, None, None, None, None))
        expect("ledger lama: tanpa syarat geo campaign", (lama["campaign"], ct.geo_report(lama)), ({}, []))
        ct.set_hasil(lama, 7, geo_persen={"US": 42.5}, menit_produksi=25)
        expect("ledger lama: hasil bisa dicatat", (lama["klip"][0]["geo_persen"], lama["klip"][0]["menit_produksi"]), ({"US": 42.5}, 25))
    finally:
        shutil.rmtree(w0, ignore_errors=True)

    # impor membawa field retensi + validasinya
    L5 = ct.new_ledger()
    ct.import_json(L5, [{"campaign": "c1", "platform": "clipster", "channel": "ch1", "url": "ui1", "posted_at": "2026-12-20T10:00",
                         "views": 800, "completion_pct": 41.0, "diagnosis_bocor": "bleed", "variabel_hook": "hook: angka besar"},
                        {"campaign": "c1", "platform": "clipster", "channel": "ch1", "url": "ui2", "posted_at": "2026-12-20T11:00",
                         "completion_pct": None, "diagnosis_bocor": "", "variabel_hook": ""}])
    expect("impor field retensi terbawa", (L5["klip"][0]["completion_pct"], L5["klip"][0]["diagnosis_bocor"], L5["klip"][0]["variabel_hook"]),
           (41.0, "bleed", "hook: angka besar"))
    expect("impor retensi kosong/null = belum dicatat", (L5["klip"][1]["completion_pct"], L5["klip"][1]["diagnosis_bocor"]), (None, ""))
    for nama, bad in [("diagnosis impor tak dikenal", {"diagnosis_bocor": "jatuh"}), ("completion impor > 100", {"completion_pct": 150})]:
        try:
            ct.import_json(ct.new_ledger(), [dict(campaign="c", platform="p", channel="ch", url="u", posted_at="2026-12-20T10:00", **bad)])
            expect("NEGATIF impor " + nama, False, True)
        except ValueError:
            expect("NEGATIF impor " + nama, True, True)

    # tracker geo/hasil: catat sah + validasi
    L6 = ct.new_ledger()
    g1 = ct.add_clip(L6, "cg", "clipster", "ch1", "ug1", "2026-12-20T10:00", geo_min_persen=40, geo_negara="us")
    expect("klip baru: field hasil bawaan None",
           (L6["klip"][0]["geo_persen"], L6["klip"][0]["engagement_persen"], L6["klip"][0]["views_48jam"],
            L6["klip"][0]["views_7hari"], L6["klip"][0]["menit_produksi"]), (None, None, None, None, None))
    expect("syarat geo tersimpan per campaign (negara dinormalisasi)", L6["campaign"]["cg"], {"geo_min_persen": 40, "geo_negara": "US"})
    ct.set_hasil(L6, g1, geo_persen={"US": 42.5, "ID": 30}, engagement_persen=1.8, views_48jam=1200, views_7hari=3400, menit_produksi=35)
    expect("hasil tercatat semua field",
           (L6["klip"][0]["geo_persen"], L6["klip"][0]["engagement_persen"], L6["klip"][0]["views_48jam"],
            L6["klip"][0]["views_7hari"], L6["klip"][0]["menit_produksi"]),
           ({"US": 42.5, "ID": 30}, 1.8, 1200, 3400, 35))
    ct.set_hasil(L6, g1, geo_persen={"US": 44})
    expect("hasil sebagian: geo digabung per negara, field lain utuh",
           (L6["klip"][0]["geo_persen"], L6["klip"][0]["engagement_persen"]), ({"US": 44, "ID": 30}, 1.8))
    ct.set_hasil(L6, g1, engagement_persen=0, views_48jam=0)
    expect("hasil batas 0 diterima (persen + views)", (L6["klip"][0]["engagement_persen"], L6["klip"][0]["views_48jam"]), (0, 0))
    for nama, kw in [("geo > 100", {"geo_persen": {"US": 101}}), ("geo negatif", {"geo_persen": {"US": -1}}),
                     ("geo bukan dict", {"geo_persen": 42.5}), ("geo dict kosong", {"geo_persen": {}}),
                     ("geo kode negara invalid", {"geo_persen": {"USA": 10}}),
                     ("engagement > 100", {"engagement_persen": 100.1}), ("engagement negatif", {"engagement_persen": -0.1}),
                     ("views_48jam negatif", {"views_48jam": -1}), ("views_7hari pecahan", {"views_7hari": 1.5}),
                     ("menit 0", {"menit_produksi": 0}), ("menit negatif", {"menit_produksi": -5}), ("tanpa field", {})]:
        try:
            ct.set_hasil(L6, g1, **kw); expect("NEGATIF hasil " + nama, False, True)
        except ValueError:
            expect("NEGATIF hasil " + nama, True, True)
    try:
        ct.set_hasil(L6, g1, engagement_persen=9, views_7hari=-1); expect("NEGATIF hasil campuran invalid", False, True)
    except ValueError:
        expect("NEGATIF hasil campuran invalid tidak mengubah apa pun", L6["klip"][0]["engagement_persen"], 0)
    try:
        ct.set_hasil(L6, 99, engagement_persen=1); expect("NEGATIF hasil id tak ada", False, True)
    except KeyError:
        expect("NEGATIF hasil id tak ada", True, True)
    for nama, kw in [("geo-min tanpa negara", {"geo_min_persen": 40}), ("negara tanpa geo-min", {"geo_negara": "US"}),
                     ("geo-min > 100", {"geo_min_persen": 101, "geo_negara": "US"}),
                     ("negara syarat invalid", {"geo_min_persen": 40, "geo_negara": "USA"})]:
        try:
            ct.add_clip(ct.new_ledger(), "cg", "p", "ch", "u", "2026-12-20T10:00", **kw)
            expect("NEGATIF add syarat geo " + nama, False, True)
        except ValueError:
            expect("NEGATIF add syarat geo " + nama, True, True)
    ct.add_clip(L6, "cg", "clipster", "ch1", "ug2", "2026-12-20T11:00")  # tanpa syarat: syarat campaign tidak terhapus
    expect("add tanpa syarat tidak menghapus syarat campaign", L6["campaign"]["cg"]["geo_min_persen"], 40)

    # stop rule geo: < 3 terukur = belum cukup data; 3 gagal berturut-turut = STOP (summary report + remind)
    L7 = ct.new_ledger()
    for i, us in enumerate([30, 25]):
        k = ct.add_clip(L7, "cg", "clipster", "ch1", f"us{i}", f"2026-12-2{i}T10:00",
                        geo_min_persen=40 if i == 0 else None, geo_negara="US" if i == 0 else None)
        ct.set_hasil(L7, k, geo_persen={"US": us})
    g = ct.geo_report(L7)[0]
    expect("geo 2 klip gagal: belum cukup data, bukan STOP",
           (g["status"], g["terukur"], "belum cukup data" in g["pesan"], "STOP" in g["pesan"]),
           ("belum_cukup_data", 2, True, False))
    expect("geo 2 klip gagal: remind tanpa STOP", any(l == "STOP" for _, l, _ in ct.reminders(L7, T("2026-12-22T10:00"))), False)
    k = ct.add_clip(L7, "cg", "clipster", "ch1", "us2", "2026-12-22T10:00")
    ct.set_hasil(L7, k, geo_persen={"US": 20})
    g = ct.geo_report(L7)[0]
    expect("geo 3 klip gagal berturut-turut: STOP",
           (g["status"], g["terukur"], g["gagal_berturut"], g["pesan"].startswith("STOP GEO cg")), ("stop", 3, 3, True))
    expect("geo STOP muncul di remind", any(l == "STOP" and "STOP GEO" in m for _, l, m in ct.reminders(L7, T("2026-12-23T10:00"))), True)
    k = ct.add_clip(L7, "cg", "clipster", "ch1", "us3", "2026-12-23T10:00")
    ct.set_hasil(L7, k, geo_persen={"US": 55})
    g = ct.geo_report(L7)[0]
    expect("geo lolos setelah STOP: run putus, status ok", (g["status"], g["gagal_berturut"]), ("ok", 0))
    # urutan berturut-turut menurut posted_at, bukan id; negara syarat tak disebut = belum terukur
    L8 = ct.new_ledger()
    for i, (tgl, geo) in enumerate([("2026-12-23T10:00", {"US": 10}), ("2026-12-20T10:00", {"US": 90}),
                                    ("2026-12-21T10:00", {"US": 10}), ("2026-12-22T10:00", {"ID": 80}),
                                    ("2026-12-24T10:00", {"US": 10})]):
        k = ct.add_clip(L8, "cg", "clipster", "ch1", f"uo{i}", tgl,
                        geo_min_persen=40 if i == 0 else None, geo_negara="US" if i == 0 else None)
        ct.set_hasil(L8, k, geo_persen=geo)
    g = ct.geo_report(L8)[0]
    expect("geo urut posted_at: 3 terukur terakhir (21,23,24) gagal -> STOP; tanpa US tidak terhitung",
           (g["status"], g["terukur"]), ("stop", 4))
    expect("ambang stop geo tertulis 3 [T]", ct.GEO_STOP_AMBANG, 3)

    # summary: rata-rata engagement/views 48jam/7hari/menit per klip, hanya dari data tercatat
    L9 = ct.new_ledger()
    for i, (eng, v48, v7, menit) in enumerate([(2.0, 100, 300, 30), (4.0, 300, 500, 50), (None, None, None, None)]):
        k = ct.add_clip(L9, "cg", "clipster", "ch1", f"ur{i}", f"2026-12-2{i}T10:00")
        if eng is not None:
            ct.set_hasil(L9, k, engagement_persen=eng, views_48jam=v48, views_7hari=v7, menit_produksi=menit)
    s = ct.summary(L9)[("cg", "clipster", "ch1")]
    expect("summary rata-rata hasil (n=2 dari 3 klip)",
           (s["engagement_persen_rata2"], s["views_48jam_rata2"], s["views_7hari_rata2"], s["menit_produksi_rata2"],
            s["engagement_persen_n"], s["menit_produksi_n"]),
           (3.0, 200.0, 400.0, 40.0, 2, 2))
    s = ct.summary(ct.new_ledger())
    L10 = ct.new_ledger(); ct.add_clip(L10, "cg", "clipster", "ch1", "ux", "2026-12-20T10:00")
    s = ct.summary(L10)[("cg", "clipster", "ch1")]
    expect("summary tanpa data hasil: rata-rata None",
           (s["engagement_persen_rata2"], s["views_48jam_rata2"], s["views_7hari_rata2"], s["menit_produksi_rata2"]),
           (None, None, None, None))

    # impor membawa field hasil + syarat geo, dengan validasi yang sama
    L11 = ct.new_ledger()
    ct.import_json(L11, [{"campaign": "cg", "platform": "clipster", "channel": "ch1", "url": "ui9", "posted_at": "2026-12-20T10:00",
                          "geo_min_persen": 40, "geo_negara": "US", "geo_persen": {"US": 42.5}, "engagement_persen": 1.5,
                          "views_48jam": 100, "views_7hari": 250, "menit_produksi": 20}])
    expect("impor field hasil + syarat geo terbawa",
           (L11["campaign"]["cg"], L11["klip"][0]["geo_persen"], L11["klip"][0]["views_7hari"], L11["klip"][0]["menit_produksi"]),
           ({"geo_min_persen": 40, "geo_negara": "US"}, {"US": 42.5}, 250, 20))
    try:
        ct.import_json(ct.new_ledger(), [{"campaign": "cg", "platform": "p", "channel": "ch", "url": "u",
                                          "posted_at": "2026-12-20T10:00", "geo_persen": {"US": 150}}])
        expect("NEGATIF impor geo > 100", False, True)
    except ValueError:
        expect("NEGATIF impor geo > 100", True, True)

    # CLI end-to-end + simpan atomik
    w = tempfile.mkdtemp(prefix="ct_test_")
    try:
        lp = os.path.join(w, "led.json")
        base = [sys.executable, os.path.join(HERE, "campaign_tracker.py"), "--ledger", lp, "--now", "2026-12-21T20:40"]
        def run(*args):
            return subprocess.run(base + list(args), capture_output=True, text=True)
        p = run("add", "--campaign", "c1", "--platform", "content-rewards", "--channel", "ch1", "--url", "https://example.invalid/x", "--posted-at", "2026-12-21T20:00")
        expect("CLI add", (p.returncode, p.stdout.strip()), (0, "id 1"))
        p = run("remind")
        expect("CLI remind: LEWAT", (p.returncode, "LEWAT" in p.stdout), (0, True))
        p = run("submit", "--id", "1", "--at", "2026-12-21T20:40")
        expect("CLI submit lewat jendela memperingatkan", (p.returncode, "PERINGATAN" in p.stdout), (0, True))
        p = run("pending", "--grup", "c1", "--cap", "1")
        expect("CLI pending cap=1 dengan 1 pending -> PENUH", "PENUH" in p.stdout, True)
        p = run("pending", "--grup", "c1")
        expect("CLI pending membaca cap tersimpan", "batas 1" in p.stdout, True)
        run("status", "--id", "1", "--set", "approved", "--at", "2026-12-21T21:00")
        p = run("payout")
        expect("CLI payout: approve 21 Des + 7 + 3 hari = 31 Des", "±2026-12-31" in p.stdout, True)
        p = run("views", "--id", "1", "--views", "1200"); p = run("earn", "--id", "1", "--usd", "1.4"); p = run("summary")
        expect("CLI summary", ("1200 views" in p.stdout, "$1.4" in p.stdout, "PERIKSA" in p.stdout), (True, True, False))
        p = run("retensi", "--id", "1", "--completion-pct", "55", "--diagnosis", "cliff", "--variabel-hook", "hook A")
        expect("CLI retensi tercatat", (p.returncode, "diagnosis_bocor=cliff" in p.stdout, "variabel_hook=hook A" in p.stdout), (0, True, True))
        p = run("median")
        expect("CLI median n=1 + diagnosis/variabel_hook per klip",
               (p.returncode, "n=1" in p.stdout, ": 1200" in p.stdout, "diagnosis cliff" in p.stdout, "variabel_hook hook A" in p.stdout),
               (0, True, True, True, True))
        p = subprocess.run([sys.executable, os.path.join(HERE, "campaign_tracker.py"), "--ledger", os.path.join(w, "kosong.json"), "median"],
                           capture_output=True, text=True)
        expect("CLI median ledger kosong: pesan jelas, rc 0", (p.returncode, "belum ada klip" in p.stdout), (0, True))
        p = run("retensi", "--id", "1", "--completion-pct", "101")
        expect("NEGATIF CLI retensi completion 101 -> rc 1", (p.returncode, "GAGAL" in p.stderr), (1, True))
        p = run("retensi", "--id", "1", "--diagnosis", "jatuh")
        expect("NEGATIF CLI retensi diagnosis invalid -> rc != 0", p.returncode != 0, True)
        p = run("retensi", "--id", "99", "--diagnosis", "cliff")
        expect("NEGATIF CLI retensi id tak ada -> rc 1", (p.returncode, "GAGAL" in p.stderr), (1, True))
        p = run("median", "--n", "0")
        expect("NEGATIF CLI median n=0 -> rc 1", (p.returncode, "GAGAL" in p.stderr), (1, True))
        p = run("status", "--id", "9", "--set", "paid")
        expect("NEGATIF CLI id tak ada -> rc 1", (p.returncode, "GAGAL" in p.stderr), (1, True))
        sebelum = open(lp).read(); run("remind"); run("list"); run("median")
        expect("perintah baca-saja tidak mengubah berkas", open(lp).read(), sebelum)
        open(lp, "w").write("{rusak")
        p = run("list")
        expect("NEGATIF CLI ledger rusak -> rc 1 bukan crash", p.returncode, 1)
        expect("tidak ada berkas sisa .tmp", [f for f in os.listdir(w) if f.endswith(".tmp")], [])
    finally:
        shutil.rmtree(w, ignore_errors=True)

    # CLI geo: add bersyarat -> hasil -> summary/remind stop rule
    w2 = tempfile.mkdtemp(prefix="ct_geo_")
    try:
        lp2 = os.path.join(w2, "led.json")
        base2 = [sys.executable, os.path.join(HERE, "campaign_tracker.py"), "--ledger", lp2, "--now", "2026-12-25T10:00"]
        def run2(*args):
            return subprocess.run(base2 + list(args), capture_output=True, text=True)
        p = run2("add", "--campaign", "cg", "--platform", "clipster", "--channel", "ch1", "--url", "ug1",
                 "--posted-at", "2026-12-20T10:00", "--geo-min-persen", "40", "--geo-negara", "US")
        expect("CLI add syarat geo", (p.returncode, p.stdout.strip()), (0, "id 1"))
        p = run2("add", "--campaign", "cg", "--platform", "clipster", "--channel", "ch1", "--url", "ugx",
                 "--posted-at", "2026-12-20T11:00", "--geo-min-persen", "40")
        expect("NEGATIF CLI add geo-min tanpa negara -> rc 1", (p.returncode, "GAGAL" in p.stderr), (1, True))
        p = run2("hasil", "--id", "1", "--geo", "US=30,ID=50", "--engagement-persen", "2",
                 "--views-48jam", "100", "--views-7hari", "300", "--menit-produksi", "30")
        expect("CLI hasil tercatat", (p.returncode, "geo_persen=ID=50%,US=30%" in p.stdout, "menit_produksi=30" in p.stdout), (0, True, True))
        p = run2("hasil", "--id", "1", "--geo", "US=101")
        expect("NEGATIF CLI hasil geo 101 -> rc 1", (p.returncode, "GAGAL" in p.stderr), (1, True))
        p = run2("hasil", "--id", "1", "--views-48jam", "-1")
        expect("NEGATIF CLI hasil views negatif -> rc != 0", p.returncode != 0, True)
        p = run2("hasil", "--id", "1", "--geo", "US30")
        expect("NEGATIF CLI hasil geo tanpa = -> rc 1", (p.returncode, "GAGAL" in p.stderr), (1, True))
        p = run2("summary")
        expect("CLI summary: rata-rata hasil + geo belum cukup data (1/3), tanpa STOP",
               ("engagement rata-rata 2%" in p.stdout, "views 48jam rata-rata 100" in p.stdout,
                "views 7hari rata-rata 300" in p.stdout, "menit per klip 30" in p.stdout,
                "belum cukup data (1/3" in p.stdout, "STOP GEO" in p.stdout),
               (True, True, True, True, True, False))
        for i, us in enumerate([25, 20], start=2):
            run2("add", "--campaign", "cg", "--platform", "clipster", "--channel", "ch1", "--url", f"ug{i}",
                 "--posted-at", f"2026-12-2{i}T10:00")
            run2("hasil", "--id", str(i), "--geo", f"US={us}")
        p = run2("summary")
        expect("CLI summary: 3 gagal berturut-turut -> STOP GEO", "STOP GEO cg" in p.stdout, True)
        p = run2("remind")
        expect("CLI remind: STOP geo muncul", ("STOP" in p.stdout, "STOP GEO cg" in p.stdout), (True, True))
        sebelum = open(lp2).read(); run2("summary"); run2("remind")
        expect("CLI summary/remind geo baca-saja tidak mengubah berkas", open(lp2).read(), sebelum)
    finally:
        shutil.rmtree(w2, ignore_errors=True)

    # tanpa jaringan: modul tidak mengimpor apa pun yang berbau jaringan
    import ast
    for mod in ("campaign_tracker.py", "campaign_rules_check.py"):
        imp = set()
        for n_ in ast.walk(ast.parse(open(os.path.join(HERE, mod)).read())):
            if isinstance(n_, ast.Import): imp |= {x.name.split(".")[0] for x in n_.names}
            elif isinstance(n_, ast.ImportFrom): imp.add((n_.module or "").split(".")[0])
        expect(f"{mod} tanpa impor jaringan", imp & {"urllib", "socket", "http", "requests", "httpx", "ftplib", "smtplib"}, set())

    nf = len(FAILS)
    print("\nSEMUA PASS" if not nf else f"\n{nf} GAGAL: {FAILS}")
    return 1 if nf else 0


if __name__ == "__main__":
    sys.exit(main())
