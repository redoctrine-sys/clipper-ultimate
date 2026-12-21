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
        p = run("status", "--id", "9", "--set", "paid")
        expect("NEGATIF CLI id tak ada -> rc 1", (p.returncode, "GAGAL" in p.stderr), (1, True))
        sebelum = open(lp).read(); run("remind"); run("list")
        expect("perintah baca-saja tidak mengubah berkas", open(lp).read(), sebelum)
        open(lp, "w").write("{rusak")
        p = run("list")
        expect("NEGATIF CLI ledger rusak -> rc 1 bukan crash", p.returncode, 1)
        expect("tidak ada berkas sisa .tmp", [f for f in os.listdir(w) if f.endswith(".tmp")], [])
    finally:
        shutil.rmtree(w, ignore_errors=True)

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
