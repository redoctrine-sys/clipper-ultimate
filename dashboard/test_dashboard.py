#!/usr/bin/env python3
"""Uji fixture dashboard portabel: tanpa jaringan, snapshot buatan di tmp."""
import json, os, sys, tempfile, threading, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import server as dash
from http.server import ThreadingHTTPServer

PASS = []
def check(name, cond):
    PASS.append(cond); print(("PASS " if cond else "FAIL ") + name)

snap = {"parameter": {"platform": "tiktok", "views_realistis": 1000},
        "total_unik": 3, "lolos": 1, "gugur": 2,
        "gugur_per_sebab": {"CPM kosong/0": 2},
        "shortlist": [{"papan": "content-rewards", "id": "x", "nama": "Uji",
                       "url": "https://contoh.invalid/x", "cpm_usd": 2.0,
                       "min_payout_usd": 2.0, "views_to_pay": 1000,
                       "expected_usd_per_clip": 10.0, "sisa_budget_usd": 900,
                       "approved_count": 30, "bahasa_terdeteksi": "belanda",
                       "format_media": "UGC", "niche_utama": "film/entertainment",
                       "platforms": ["tiktok"], "label": [], "semua_field_mentah": 1}],
        "ranking_niche": [{"peringkat": 1, "niche": "film/entertainment", "campaign": 3,
                           "lolos": 1, "skor_potensi": 2.5,
                           "top": [{"nama": "Uji", "papan": "content-rewards"}]}],
        "per_papan": {"content-rewards": {"total": 3, "lolos": 1},
                      "clippo": {"total": 2, "lolos": 1}},
        "celah_bahasa": [{"bahasa": "belanda", "campaign": 4, "lolos": 3, "skor_celah": 3.192}],
        "celah_media": {"platform": [{"kelompok": "facebook", "campaign": 59, "lolos": 16}],
                        "format": [], "kategori": [], "durasi_min": [], "catatan": "[T]"},
        "meta": {"tanggal": "2026-01-02", "papan": {
            "content-rewards": {"status": "ok", "mentah": 3},
            "clipping-net": {"status": "tidak terbaca publik", "mentah": 0,
                             "bukti": "HTTP 429 checkpoint"}}},
        "tracking": {"dibandingkan_dengan": "2026-01-01",
                     "diff": {"ringkasan_angka": {"baru": 1, "hilang": 0},
                              "baru": [], "hilang": [], "berubah": [],
                              "budget_menipis": [], "celah_mulai_terisi": []}}}

with tempfile.TemporaryDirectory() as td:
    check("kosong: tidak ada snapshot", dash.list_snapshots(td) == [])
    check("kosong: tren kosong", dash.tren_payload(td) == [])
    for tgl, total, earn, nakun in (("2026-01-01", 2, 0.0, 0), ("2026-01-02", 3, 47.5, 2)):
        os.makedirs(os.path.join(td, tgl))
        d = dict(snap, total_unik=total)
        json.dump(d, open(os.path.join(td, tgl, "hasil-normalisasi.json"), "w"))
        json.dump({"total_earnings_usd": earn, "cair_usd": 35.0 if earn else 0.0,
                   "menunggu_cair_usd": 12.5 if earn else 0.0,
                   "total_klip": 3 if earn else 0, "total_views": 15100 if earn else 0},
                  open(os.path.join(td, tgl, "earnings.json"), "w"))
        json.dump({"total_akun": nakun, "per_media": {"tiktok": nakun},
                   "followers_per_media": {"tiktok": 120 if nakun else 0}},
                  open(os.path.join(td, tgl, "akun.json"), "w"))
    os.makedirs(os.path.join(td, "bukan-tanggal"))
    check("snapshot terdaftar urut", dash.list_snapshots(td) == ["2026-01-01", "2026-01-02"])
    p = dash.dashboard_payload(td, "2026-01-02")
    check("payload total/lolos", p["total_unik"] == 3 and p["lolos"] == 1)
    check("shortlist dipangkas field mentah", "semua_field_mentah" not in p["shortlist"][0])
    check("celah bahasa+media ikut", p["celah_bahasa"][0]["bahasa"] == "belanda"
          and p["celah_media"]["platform"][0]["kelompok"] == "facebook")

    check("ranking niche ikut", p["ranking_niche"][0]["niche"] == "film/entertainment")
    check("niche di shortlist", p["shortlist"][0]["niche_utama"] == "film/entertainment")
    pi = {r["papan"]: r for r in p["papan_info"]}
    check("papan info keterbatasan clippo", "budget rupiah" in pi["clippo"]["keterbatasan"])
    check("papan tidak terbaca + bukti", pi["clipping-net"]["status"] == "tidak terbaca publik"
          and "429" in pi["clipping-net"]["bukti"])
    check("diff ikut", p["tracking"]["ringkasan_angka"]["baru"] == 1)
    check("tren dua snapshot", [r["total_unik"] for r in dash.tren_payload(td)] == [2, 3])
    check("tren earnings+akun antar-snapshot",
          [r["earnings_total_usd"] for r in dash.tren_payload(td)] == [0.0, 47.5]
          and [r["akun_total"] for r in dash.tren_payload(td)] == [0, 2])
    check("tren earnings snapshot", [r["total_earnings_usd"]
          for r in dash.tren_earnings_snapshot(td)] == [0.0, 47.5])
    ak0 = dash.akun_payload(os.path.join(td, "akun.json"), td)
    check("akun kosong jujur + aturan", ak0["ada_file"] is False and ak0["total_akun"] == 0
          and "Page per klaster" in ak0["aturan"]["facebook"] and "akun.json" in ak0["catatan"])
    check("tren akun snapshot", [r["total_akun"] for r in ak0["tren_snapshot"]] == [0, 2])

    srv = ThreadingHTTPServer(("127.0.0.1", 0), dash.make_handler(td))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{srv.server_address[1]}"
    page = urllib.request.urlopen(base + "/").read().decode()
    check("halaman filter+niche+papan", all(x in page for x in
          ("f-papan", "f-niche", "f-bahasa", "f-media", "Ranking per niche",
           "keterbatasan data", "Ringkasan celah", "data-niche")))
    check("halaman tanpa CDN eksternal", "Campaign Hunter" in page
          and "http://" not in page.replace("http://127.0.0.1", "")
          and "https://" not in page)
    st = json.load(urllib.request.urlopen(base + "/api/status"))
    check("api status", st["latest"] == "2026-01-02" and len(st["snapshots"]) == 2)
    try:
        urllib.request.urlopen(base + "/api/data?tanggal=1999-01-01"); ok = False
    except urllib.error.HTTPError as e:
        ok = e.code == 404
    check("api data tanggal asing 404", ok)
    e0 = json.load(urllib.request.urlopen(base + "/api/earnings"))
    check("earnings kosong nol jujur", e0["ada_ledger"] is False
          and e0["total_earnings_usd"] == 0 and e0["total_klip"] == 0
          and "campaign_tracker" in e0["catatan"])
    check("halaman memuat bagian Earnings", "Earnings" in page and "/api/earnings" in page)
    aka = json.load(urllib.request.urlopen(base + "/api/akun"))
    check("api akun kosong", aka["total_akun"] == 0 and aka["ada_file"] is False)
    check("halaman memuat bagian Akun", "Akun" in page and "/api/akun" in page)
    # M7 review 29 Des: POST hunter/run dari Origin asing ditolak 403
    req = urllib.request.Request(base + "/api/hunter/run", data=b"", method="POST",
                                 headers={"Origin": "https://contoh.com"})
    try:
        urllib.request.urlopen(req); kode = 200
    except urllib.error.HTTPError as e:
        kode = e.code
    check("M7 POST hunter/run Origin asing -> 403", kode == 403)
    srv.shutdown()

# --- Earnings: ledger contoh sementara (bukan data asli) ---
ledger = {"versi": 1, "pengaturan": {"earn_days": 7, "hold_days": 3}, "grup": {},
          "klip": [
            {"id": 1, "campaign": "Cloud Girl", "platform": "content-rewards",
             "channel": "ch1", "url": "https://www.tiktok.com/@a/video/1",
             "posted_at": "2026-01-01T20:00", "status": "paid", "views": 10000,
             "earn_usd": 35.0, "approved_at": "2026-01-02T10:00"},
            {"id": 2, "campaign": "Cloud Girl", "platform": "content-rewards",
             "channel": "ch1", "url": "https://www.youtube.com/shorts/2",
             "posted_at": "2026-01-03T20:00", "status": "approved", "views": 5000,
             "earn_usd": 12.5, "approved_at": "2026-01-04T10:00"},
            {"id": 3, "campaign": "Spanish Trend", "platform": "clipster",
             "channel": "ch2", "url": "https://www.instagram.com/reel/3",
             "posted_at": "2026-01-04T20:00", "status": "pending", "views": 800,
             "earn_usd": 0.0, "approved_at": None},
            {"id": 4, "campaign": "Spanish Trend", "platform": "clipster",
             "channel": "ch2", "url": "https://www.tiktok.com/@a/video/4",
             "posted_at": "2026-01-04T21:00", "status": "rejected", "views": 100,
             "earn_usd": 0.0, "approved_at": None}]}
with tempfile.TemporaryDirectory() as td2:
    lp = os.path.join(td2, "ledger.json")
    json.dump(ledger, open(lp, "w"))
    e = dash.earnings_payload(lp)
    check("earnings total/cair/menunggu", e["total_earnings_usd"] == 47.5
          and e["cair_usd"] == 35.0 and e["menunggu_cair_usd"] == 12.5
          and e["earn_status_lain_usd"] == 0)
    check("earnings per papan", {r["nama"]: r["earn_usd"] for r in e["per_papan"]}
          == {"content-rewards": 47.5, "clipster": 0.0})
    check("earnings per campaign", e["per_campaign"][0]["nama"] == "Cloud Girl"
          and e["per_campaign"][0]["klip"] == 2)
    check("earnings per media dari URL", {r["nama"]: r["earn_usd"] for r in e["per_media"]}
          == {"tiktok": 35.0, "youtube": 12.5, "instagram": 0.0})
    check("earnings status", e["per_status"]["paid"] == 1
          and e["per_status"]["approved"] == 1 and e["per_status"]["pending"] == 1
          and e["per_status"]["rejected"] == 1 and e["menunggu_keputusan"] == 1)
    check("earnings jadwal cair approve+10 hari",
          e["jadwal_cair"] == [{"klip_id": 2, "campaign": "Cloud Girl",
                                "earn_usd": 12.5, "jadwal_cair": "2026-01-14"}])
    check("earnings tren kumulatif", [(r["tanggal"], r["kumulatif_usd"]) for r in e["tren"]]
          == [("2026-01-02", 35.0), ("2026-01-04", 47.5)])
    srv = ThreadingHTTPServer(("127.0.0.1", 0), dash.make_handler(td2, lp))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    ea = json.load(urllib.request.urlopen(
        f"http://127.0.0.1:{srv.server_address[1]}/api/earnings"))
    check("api earnings ledger contoh", ea["total_earnings_usd"] == 47.5
          and ea["total_klip"] == 4)
    srv.shutdown()

# --- Akun: file contoh sementara (bukan data asli) ---
with tempfile.TemporaryDirectory() as td3:
    ap = os.path.join(td3, "akun.json")
    json.dump({"akun": [
        {"nama": "@klip.es", "media": "tiktok", "niche": "film", "bahasa": "spanyol",
         "followers": 120, "status": "aktif", "dibuat": "2026-01-01", "catatan": ""},
        {"nama": "Klip ES", "media": "facebook", "niche": "film", "bahasa": "spanyol",
         "followers": 30, "status": "aktif", "dibuat": "2026-01-02", "catatan": "Page"},
        {"nama": "@klipx", "media": "x", "niche": "film", "bahasa": "spanyol",
         "followers": None, "status": "baru", "dibuat": "2026-01-03", "catatan": ""}]},
        open(ap, "w"))
    a = dash.akun_payload(ap, td3)
    check("akun per media", a["total_akun"] == 3 and a["per_media"]["tiktok"] == 1
          and a["per_media"]["facebook"] == 1 and a["per_media"]["youtube"] == 0)
    check("akun followers per media", a["followers_per_media"]["tiktok"] == 120
          and a["followers_per_media"]["facebook"] == 30)
    check("akun aturan+rekomendasi", "maks 10" in a["aturan"]["x"].casefold()
          and "Page per klaster" in a["rekomendasi"])
    srv = ThreadingHTTPServer(("127.0.0.1", 0), dash.make_handler(td3, akun_path=ap))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    aa = json.load(urllib.request.urlopen(
        f"http://127.0.0.1:{srv.server_address[1]}/api/akun"))
    check("api akun contoh", aa["total_akun"] == 3 and aa["akun"][0]["nama"] == "@klip.es")
    srv.shutdown()

print(f"\n{sum(PASS)}/{len(PASS)} PASS")
sys.exit(0 if all(PASS) else 1)
