#!/usr/bin/env python3
"""campaign_tracker.py — pelacak submission/earnings campaign LOKAL (v0.12.2 [T]).

Buku catatan JSON di disk (--ledger). Dicatat manual atau diimpor dari JSON; TIDAK menyentuh akun/platform,
tanpa jaringan, tanpa token/cookie, tanpa submit otomatis — hanya pengingat dan hitungan.
Mencatat: waktu tayang, jendela submit (bawaan 30 mnt untuk Content Rewards [T]), status
(belum_submit/pending/tracking/review_required/approved/rejected/deleted/paid), views, earnings, batas
pending-clip per kelompok campaign, jadwal cair (earn + hold; bawaan 7+3 hari [T]).
Semantik status (references/campaign-rewards.md §9): `tracking` = belum lewat views minimum;
`review_required` = sudah lewat, menunggu persetujuan brand; earnings $0 sampai keduanya terjadi.
Waktu tanpa zona dibaca sebagai WIB (+07:00). Semua angka bawaan [T] — verifikasi di halaman platform.
Loop pasca-posting (catatan manual, bukan data platform otomatis [T]): catat completion_pct (0-100, null bila
tidak tersedia) + diagnosis_bocor (cliff = jatuh di awal, bleed = bocor merata, late-cliff = jatuh di akhir,
terpenuhi, tidak-tahu) + variabel_hook (satu variabel hook yang diubah pada iterasi itu) lewat `retensi`,
lalu bandingkan dengan `median`: median views dari maks n klip terakhir (urut posted_at, lalu id) yang views-nya
tercatat (> 0; views 0 dianggap belum tercatat, bukan nol sungguhan [T]) — keputusan edit dihubungkan ke hasil
klip sendiri, bukan patokan luar [T]. Ledger lama tanpa field retensi tetap terbaca (diisi bawaan saat dimuat).

Perintah: add | submit | status | views | earn | retensi | median | import | remind | pending | payout | summary | list
Contoh:   python3 campaign_tracker.py --ledger ledger.json add --campaign c-001 --platform content-rewards \\
              --channel ch1 --url https://... --posted-at 2026-12-21T20:00
"""
import argparse, datetime, json, os, sys, tempfile

WIB = datetime.timezone(datetime.timedelta(hours=7))
STATUSES = ("belum_submit", "pending", "tracking", "review_required", "approved", "rejected", "deleted", "paid")
HITUNG_CAP = ("pending", "tracking", "review_required", "rejected", "deleted")  # belum disetujui, ikut dihitung (§3/§6) [T]
BELUM_CAIR = ("belum_submit", "pending", "tracking", "review_required", "rejected", "deleted")
DEF_WINDOW_MIN, DEF_EARN_DAYS, DEF_HOLD_DAYS = 30, 7, 3
DIAGNOSIS_BOCOR = ("cliff", "bleed", "late-cliff", "terpenuhi", "tidak-tahu")
RETENSI_BAWAAN = {"completion_pct": None, "diagnosis_bocor": "", "variabel_hook": ""}


def parse_t(s):
    d = datetime.datetime.fromisoformat(str(s))
    return d if d.tzinfo else d.replace(tzinfo=WIB)


def new_ledger():
    return {"versi": 1, "pengaturan": {"earn_days": DEF_EARN_DAYS, "hold_days": DEF_HOLD_DAYS}, "grup": {}, "klip": []}


def load(path):
    if not os.path.exists(path):
        return new_ledger()
    d = json.load(open(path, encoding="utf-8"))
    if not isinstance(d, dict) or not isinstance(d.get("klip"), list):
        raise ValueError("ledger rusak: kunci `klip` (daftar) tidak ada")
    d.setdefault("pengaturan", {"earn_days": DEF_EARN_DAYS, "hold_days": DEF_HOLD_DAYS}); d.setdefault("grup", {})
    for k in d["klip"]:
        _retensi_bawaan(k)  # ledger lama tanpa field retensi tetap terbaca
    return d


def _retensi_bawaan(k):
    for f, v in RETENSI_BAWAAN.items():
        k.setdefault(f, v)
    return k


def save(path, led):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(path)) or ".", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(led, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def _get(led, kid):
    for k in led["klip"]:
        if k["id"] == kid:
            return _retensi_bawaan(k)
    raise KeyError(f"klip id {kid} tidak ada")


def add_clip(led, campaign, platform, channel, url, posted_at, grup=None, window_min=DEF_WINDOW_MIN, catatan=""):
    parse_t(posted_at)  # validasi
    kid = max([k["id"] for k in led["klip"]] + [0]) + 1
    led["klip"].append({"id": kid, "campaign": campaign, "grup": grup or campaign, "platform": platform, "channel": channel,
                        "url": url, "posted_at": posted_at, "window_min": window_min, "submitted_at": None,
                        "status": "belum_submit", "views": 0, "earn_usd": 0.0, "approved_at": None, "alasan": "", "catatan": catatan,
                        "completion_pct": None, "diagnosis_bocor": "", "variabel_hook": ""})
    return kid


def submit(led, kid, at):
    k = _get(led, kid); t = parse_t(at)
    k["submitted_at"] = at
    if k["status"] == "belum_submit":
        k["status"] = "pending"
    telat = (t - parse_t(k["posted_at"])).total_seconds() / 60 - k["window_min"]
    return telat  # > 0 = lewat jendela (views sebelum submit mungkin tidak dihitung [T])


def set_status(led, kid, status, at=None, alasan=""):
    if status not in STATUSES:
        raise ValueError(f"status harus salah satu dari {STATUSES}")
    k = _get(led, kid); k["status"] = status
    if alasan:
        k["alasan"] = alasan
    if status in ("approved", "paid") and not k["approved_at"]:
        k["approved_at"] = at
    return k


def set_retensi(led, kid, completion_pct=None, diagnosis_bocor=None, variabel_hook=None):
    """Catat loop pasca-posting satu klip; hanya field yang diisi (bukan None) yang diubah. Validasi dulu, baru ubah."""
    if completion_pct is None and diagnosis_bocor is None and variabel_hook is None:
        raise ValueError("tidak ada field retensi yang diisi (--completion-pct/--diagnosis/--variabel-hook)")
    if completion_pct is not None and (isinstance(completion_pct, bool) or not isinstance(completion_pct, (int, float))
                                       or not 0 <= completion_pct <= 100):
        raise ValueError(f"completion_pct harus angka 0-100, dapat {completion_pct!r}")
    if diagnosis_bocor is not None and diagnosis_bocor not in DIAGNOSIS_BOCOR:
        raise ValueError(f"diagnosis_bocor harus salah satu dari {DIAGNOSIS_BOCOR}, dapat {diagnosis_bocor!r}")
    if variabel_hook is not None and not isinstance(variabel_hook, str):
        raise ValueError(f"variabel_hook harus teks, dapat {variabel_hook!r}")
    k = _get(led, kid)
    if completion_pct is not None:
        k["completion_pct"] = completion_pct
    if diagnosis_bocor is not None:
        k["diagnosis_bocor"] = diagnosis_bocor
    if variabel_hook is not None:
        k["variabel_hook"] = variabel_hook
    return k


def median_views(led, n=10):
    """Median views maks n klip terakhir (urut posted_at, lalu id) yang views tercatat (> 0 [T]).

    Mengembalikan {"median": angka|None, "n": jumlah klip terpilih, "klip": daftar terpilih urut lama->baru}.
    Ledger kosong / belum ada views tercatat -> median None, n 0 (bukan error)."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        raise ValueError(f"n harus bilangan bulat >= 1, dapat {n!r}")
    def kunci(k):
        try:
            t = parse_t(k.get("posted_at"))
        except (ValueError, TypeError):
            t = datetime.datetime.min.replace(tzinfo=WIB)
        return (t, k.get("id", 0))
    terpilih = sorted((_retensi_bawaan(k) for k in led["klip"] if (k.get("views") or 0) > 0), key=kunci)[-n:]
    if not terpilih:
        return {"median": None, "n": 0, "klip": []}
    v = sorted(k["views"] for k in terpilih)
    m = len(v) // 2
    med = v[m] if len(v) % 2 else (v[m - 1] + v[m]) / 2
    return {"median": med, "n": len(terpilih), "klip": terpilih}


def count_pending(led, grup):
    return sum(1 for k in led["klip"] if k["grup"] == grup and k["status"] in HITUNG_CAP)


def pending_report(led, grup):
    cap = led["grup"].get(grup, {}).get("pending_cap")
    n = count_pending(led, grup)
    if cap is None:
        return n, None, "batas belum diisi (set --cap dari halaman platform): TIDAK DIKETAHUI — anggap penuh sampai diisi"
    return n, cap, ("PENUH — jangan submit lagi ('Clip limit reached'/HTTP 409); menghapus tidak membebaskan [T]" if n >= cap else f"sisa {cap - n}")


def reminders(led, now):
    out = []
    for k in led["klip"]:
        if k["status"] == "belum_submit" and not k["submitted_at"]:
            sisa = (parse_t(k["posted_at"]) + datetime.timedelta(minutes=k["window_min"]) - now).total_seconds() / 60
            if sisa < 0:
                out.append((k["id"], "LEWAT", f"jendela submit {k['window_min']} mnt lewat {-sisa:.0f} mnt; views sebelum submit mungkin tak dihitung [T] — cek brief"))
            else:
                out.append((k["id"], "SUBMIT", f"sisa {sisa:.0f} mnt dari {k['window_min']} mnt ({k['campaign']}/{k['channel']})"))
        elif k["status"] == "review_required":
            out.append((k["id"], "REVIEW", "views minimum terlewati; menunggu persetujuan brand — earnings $0 sampai disetujui"))
        d = payout_date(led, k)
        if d and k["status"] == "approved" and d <= now:
            out.append((k["id"], "CAIR", f"jadwal cair ±{d.date()} sudah tiba; cek saldo di platform"))
    return out


def payout_date(led, k):
    if not k.get("approved_at"):
        return None
    p = led["pengaturan"]
    return parse_t(k["approved_at"]) + datetime.timedelta(days=p["earn_days"] + p["hold_days"])


def audit(led):
    w = []
    for k in led["klip"]:
        if k["status"] not in STATUSES:
            w.append(f"klip {k['id']}: status tak dikenal {k['status']!r}")
        if k["earn_usd"] and k["status"] in ("belum_submit", "pending", "tracking", "review_required", "rejected", "deleted"):
            w.append(f"klip {k['id']}: earnings ${k['earn_usd']} padahal status {k['status']} (earnings $0 sampai views minimum + persetujuan) — periksa")
        if k["status"] in ("approved", "paid") and not k.get("approved_at"):
            w.append(f"klip {k['id']}: approved tanpa tanggal approve — jadwal cair tak bisa dihitung")
    return w


def summary(led):
    agg = {}
    for k in led["klip"]:
        key = (k["campaign"], k["platform"], k["channel"])
        a = agg.setdefault(key, {"klip": 0, "views": 0, "earn_usd": 0.0, "approved": 0, "rejected": 0})
        a["klip"] += 1; a["views"] += k["views"]; a["earn_usd"] = round(a["earn_usd"] + k["earn_usd"], 4)
        a["approved"] += k["status"] in ("approved", "paid"); a["rejected"] += k["status"] == "rejected"
    return agg


def import_json(led, data):
    """Impor daftar klip dari JSON luar; entri wajib punya campaign, platform, channel, url, posted_at. Mengembalikan jumlah masuk."""
    items = data["klip"] if isinstance(data, dict) else data
    n = 0
    for it in items:
        miss = [f for f in ("campaign", "platform", "channel", "url", "posted_at") if not it.get(f)]
        if miss:
            raise ValueError(f"entri impor tanpa {miss}: {it}")
        kid = add_clip(led, it["campaign"], it["platform"], it["channel"], it["url"], it["posted_at"], it.get("grup"), it.get("window_min", DEF_WINDOW_MIN), it.get("catatan", ""))
        k = _get(led, kid)
        for f in ("submitted_at", "views", "earn_usd", "approved_at", "alasan"):
            if f in it:
                k[f] = it[f]
        # field retensi ikut terbawa bila ada; nilai kosong/null = belum dicatat, sisanya divalidasi seperti `retensi`
        ret = {}
        if it.get("completion_pct") is not None:
            ret["completion_pct"] = it["completion_pct"]
        if it.get("diagnosis_bocor"):
            ret["diagnosis_bocor"] = it["diagnosis_bocor"]
        if it.get("variabel_hook") is not None:
            ret["variabel_hook"] = it["variabel_hook"]
        if ret:
            set_retensi(led, kid, **ret)
        if it.get("status"):
            if it["status"] not in STATUSES:
                raise ValueError(f"status impor tak dikenal: {it['status']}")
            k["status"] = it["status"]
        n += 1
    return n


def main(argv=None):
    ap = argparse.ArgumentParser(description="Pelacak submission/earnings campaign lokal (tanpa jaringan/akun).")
    ap.add_argument("--ledger", required=True); ap.add_argument("--now", help="ISO (uji); bawaan = sekarang")
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("add"); [a.add_argument(f"--{x}", required=True) for x in ("campaign", "platform", "channel", "url", "posted-at")]
    a.add_argument("--grup"); a.add_argument("--window-min", type=int, default=DEF_WINDOW_MIN); a.add_argument("--catatan", default="")
    s = sp.add_parser("submit"); s.add_argument("--id", type=int, required=True); s.add_argument("--at")
    t = sp.add_parser("status"); t.add_argument("--id", type=int, required=True); t.add_argument("--set", required=True, choices=STATUSES)
    t.add_argument("--at"); t.add_argument("--alasan", default="")
    v = sp.add_parser("views"); v.add_argument("--id", type=int, required=True); v.add_argument("--views", type=int, required=True)
    e = sp.add_parser("earn"); e.add_argument("--id", type=int, required=True); e.add_argument("--usd", type=float, required=True)
    r = sp.add_parser("retensi"); r.add_argument("--id", type=int, required=True)
    r.add_argument("--completion-pct", type=float); r.add_argument("--diagnosis", choices=DIAGNOSIS_BOCOR); r.add_argument("--variabel-hook")
    m = sp.add_parser("median"); m.add_argument("--n", type=int, default=10)
    i = sp.add_parser("import"); i.add_argument("--file", required=True)
    sp.add_parser("remind")
    p = sp.add_parser("pending"); p.add_argument("--grup", required=True); p.add_argument("--cap", type=int)
    y = sp.add_parser("payout"); y.add_argument("--earn-days", type=int); y.add_argument("--hold-days", type=int)
    sp.add_parser("summary"); sp.add_parser("list")
    x = ap.parse_args(argv)
    now = parse_t(x.now) if x.now else datetime.datetime.now(WIB)
    try:
        led = load(x.ledger)
        mut = True
        if x.cmd == "add":
            print("id", add_clip(led, x.campaign, x.platform, x.channel, x.url, x.posted_at, x.grup, x.window_min, x.catatan))
        elif x.cmd == "submit":
            telat = submit(led, x.id, x.at or now.isoformat(timespec="minutes"))
            print("submit dicatat" + (f"; PERINGATAN lewat jendela {telat:.0f} mnt [T]" if telat > 0 else "; dalam jendela"))
        elif x.cmd == "status":
            set_status(led, x.id, x.set, x.at or now.isoformat(timespec="minutes"), x.alasan); print("ok")
        elif x.cmd == "views":
            _get(led, x.id)["views"] = x.views; print("ok")
        elif x.cmd == "earn":
            _get(led, x.id)["earn_usd"] = x.usd; print("ok")
        elif x.cmd == "retensi":
            k = set_retensi(led, x.id, x.completion_pct, x.diagnosis, x.variabel_hook)
            print(f"ok klip {k['id']}: completion_pct={k['completion_pct']} diagnosis_bocor={k['diagnosis_bocor'] or '-'} variabel_hook={k['variabel_hook'] or '-'}")
        elif x.cmd == "median":
            h = median_views(led, x.n); mut = False
            if h["median"] is None:
                print(f"belum ada klip dengan views tercatat (> 0) — median belum bisa dihitung (n=0 dari maks {x.n})")
            else:
                print(f"median views (n={h['n']} dari maks {x.n} klip terakhir views>0): {h['median']:g}")
                for k in h["klip"]:
                    print(f"klip {k['id']}: views {k['views']}, completion_pct {k['completion_pct'] if k['completion_pct'] is not None else '-'}, "
                          f"diagnosis {k['diagnosis_bocor'] or '-'}, variabel_hook {k['variabel_hook'] or '-'}")
        elif x.cmd == "import":
            print("diimpor", import_json(led, json.load(open(x.file, encoding="utf-8"))))
        elif x.cmd == "pending":
            if x.cap is not None:
                led["grup"].setdefault(x.grup, {})["pending_cap"] = x.cap
            n, cap, msg = pending_report(led, x.grup)
            print(f"grup {x.grup}: {n} belum disetujui / batas {cap if cap is not None else '?'} — {msg}")
            mut = x.cap is not None
        elif x.cmd == "payout":
            if x.earn_days is not None: led["pengaturan"]["earn_days"] = x.earn_days
            if x.hold_days is not None: led["pengaturan"]["hold_days"] = x.hold_days
            for k in led["klip"]:
                d = payout_date(led, k)
                if d:
                    print(f"klip {k['id']}: approve {k['approved_at']} -> cair ±{d.date()} (earn {led['pengaturan']['earn_days']} + hold {led['pengaturan']['hold_days']} hari [T])")
            mut = x.earn_days is not None or x.hold_days is not None
        elif x.cmd == "remind":
            r = reminders(led, now)
            [print(f"{lbl:6} klip {kid}: {m}") for kid, lbl, m in r]
            if not r: print("tidak ada pengingat")
            mut = False
        elif x.cmd == "summary":
            for (c, pl, ch), a_ in sorted(summary(led).items()):
                print(f"{c} | {pl} | {ch}: {a_['klip']} klip, {a_['views']} views, ${a_['earn_usd']}, approved {a_['approved']}, rejected {a_['rejected']}")
            [print("PERIKSA:", m) for m in audit(led)]
            mut = False
        elif x.cmd == "list":
            [print(json.dumps(k, ensure_ascii=False)) for k in led["klip"]]; mut = False
        if mut:
            save(x.ledger, led)
    except (ValueError, KeyError, OSError) as ex:
        print(f"GAGAL: {ex}", file=sys.stderr); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
