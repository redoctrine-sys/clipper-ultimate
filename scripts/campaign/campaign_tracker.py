#!/usr/bin/env python3
"""campaign_tracker.py — pelacak submission/earnings campaign LOKAL (v0.12.2 [T]).

Buku catatan JSON di disk (--ledger). Dicatat manual atau diimpor dari JSON; TIDAK menyentuh akun/platform,
tanpa jaringan, tanpa token/cookie, tanpa submit otomatis — hanya pengingat dan hitungan.
Mencatat: waktu tayang, jendela submit (bawaan 30 mnt untuk Content Rewards [T]), status
(belum_submit/pending/tracking/review_required/approved/rejected/deleted/paid), views, earnings, batas
pending-clip per kelompok campaign, jadwal cair (earn + hold; bawaan 7+3 hari [T]).
Semantik status (lapisan/campaign/campaign-rewards.md §9): `tracking` = belum lewat views minimum;
`review_required` = sudah lewat, menunggu persetujuan brand; earnings $0 sampai keduanya terjadi.
Waktu tanpa zona dibaca sebagai WIB (+07:00). Semua angka bawaan [T] — verifikasi di halaman platform.
Loop pasca-posting (catatan manual, bukan data platform otomatis [T]): catat completion_pct (0-100, null bila
tidak tersedia) + diagnosis_bocor (cliff = jatuh di awal, bleed = bocor merata, late-cliff = jatuh di akhir,
terpenuhi, tidak-tahu) + variabel_hook (satu variabel hook yang diubah pada iterasi itu) lewat `retensi`,
lalu bandingkan dengan `median`: median views dari maks n klip terakhir (urut posted_at, lalu id) yang views-nya
tercatat (> 0; views 0 dianggap belum tercatat, bukan nol sungguhan [T]) — keputusan edit dihubungkan ke hasil
klip sendiri, bukan patokan luar [T]. Ledger lama tanpa field retensi tetap terbaca (diisi bawaan saat dimuat).
Tracker geo/hasil (catatan manual [T]): per klip geo_persen (dict kode negara 2 huruf -> persen, mis.
{"US": 42.5}), engagement_persen, views_48jam, views_7hari, menit_produksi — bawaan None (belum dicatat),
diisi lewat `hasil` (hanya field yang disebut yang diubah; entri geo digabung per negara). Syarat geo campaign
opsional dicatat saat `add` (--geo-min-persen + --geo-negara, harus sepasang) dan tersimpan per campaign.
Stop rule geo: klip terukur = geo_persen memuat negara syarat (negara yang tidak disebut = belum terukur,
bukan 0%); urut posted_at lalu id. Bila GEO_STOP_AMBANG (= 3 [T]) klip terukur terakhir berturut-turut semuanya
di bawah syarat, summary + remind menampilkan peringatan STOP geo; klip terukur < 3 = belum cukup data.
Summary juga menampilkan rata-rata engagement, views 48jam/7hari, dan menit per klip bila datanya ada.
Ledger lama tanpa field hasil/syarat geo tetap terbaca (diisi bawaan saat dimuat).

Perintah: add | submit | status | views | earn | retensi | hasil | median | import | remind | pending | payout | summary | list
Contoh:   python3 campaign_tracker.py --ledger ledger.json add --campaign c-001 --platform content-rewards \\
              --channel ch1 --url https://... --posted-at 2026-12-21T20:00 --geo-min-persen 40 --geo-negara US
          python3 campaign_tracker.py --ledger ledger.json hasil --id 1 --geo US=42.5 --engagement-persen 1.8 \\
              --views-48jam 1200 --views-7hari 3400 --menit-produksi 35
"""
import argparse, datetime, json, math, os, sys, tempfile

WIB = datetime.timezone(datetime.timedelta(hours=7))
STATUSES = ("belum_submit", "pending", "tracking", "review_required", "approved", "rejected", "deleted", "paid")
HITUNG_CAP = ("pending", "tracking", "review_required", "rejected", "deleted")  # belum disetujui, ikut dihitung (§3/§6) [T]
BELUM_CAIR = ("belum_submit", "pending", "tracking", "review_required", "rejected", "deleted")
DEF_WINDOW_MIN, DEF_EARN_DAYS, DEF_HOLD_DAYS = 30, 7, 3
DIAGNOSIS_BOCOR = ("cliff", "bleed", "late-cliff", "terpenuhi", "tidak-tahu")
RETENSI_BAWAAN = {"completion_pct": None, "diagnosis_bocor": "", "variabel_hook": ""}
HASIL_BAWAAN = {"geo_persen": None, "engagement_persen": None, "views_48jam": None, "views_7hari": None, "menit_produksi": None}
GEO_STOP_AMBANG = 3  # [T] klip terukur terakhir berturut-turut di bawah syarat geo -> STOP; di bawah ini = belum cukup data


def parse_t(s):
    d = datetime.datetime.fromisoformat(str(s))
    return d if d.tzinfo else d.replace(tzinfo=WIB)


def new_ledger():
    return {"versi": 1, "pengaturan": {"earn_days": DEF_EARN_DAYS, "hold_days": DEF_HOLD_DAYS}, "grup": {}, "campaign": {}, "klip": []}


def load(path):
    if not os.path.exists(path):
        return new_ledger()
    d = json.load(open(path, encoding="utf-8"))
    if not isinstance(d, dict) or not isinstance(d.get("klip"), list):
        raise ValueError("ledger rusak: kunci `klip` (daftar) tidak ada")
    d.setdefault("pengaturan", {"earn_days": DEF_EARN_DAYS, "hold_days": DEF_HOLD_DAYS}); d.setdefault("grup", {})
    if not isinstance(d.get("campaign"), dict):
        d["campaign"] = {}  # ledger lama tanpa syarat geo campaign tetap terbaca
    for k in d["klip"]:
        _bawaan(k)  # ledger lama tanpa field retensi/hasil tetap terbaca
    return d


def _bawaan(k):
    for f, v in {**RETENSI_BAWAAN, **HASIL_BAWAAN}.items():
        k.setdefault(f, v)
    return k


_retensi_bawaan = _bawaan  # nama lama, dipertahankan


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


def _angka(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _persen(nama, v):
    if not _angka(v) or not 0 <= v <= 100:
        raise ValueError(f"{nama} harus angka 0-100, dapat {v!r}")
    return v


def _negara(v):
    if not isinstance(v, str) or len(v.strip()) != 2 or not v.strip().isalpha():
        raise ValueError(f"kode negara harus 2 huruf (mis. US), dapat {v!r}")
    return v.strip().upper()


def _syarat_geo(geo_min_persen, geo_negara):
    """Validasi pasangan syarat geo campaign; keduanya kosong -> None, hanya satu -> error."""
    if geo_min_persen is None and geo_negara is None:
        return None
    if geo_min_persen is None or geo_negara is None:
        raise ValueError("syarat geo harus sepasang: --geo-min-persen dan --geo-negara")
    return {"geo_min_persen": _persen("geo_min_persen", geo_min_persen), "geo_negara": _negara(geo_negara)}


def add_clip(led, campaign, platform, channel, url, posted_at, grup=None, window_min=DEF_WINDOW_MIN, catatan="",
             geo_min_persen=None, geo_negara=None):
    parse_t(posted_at)  # validasi
    syarat = _syarat_geo(geo_min_persen, geo_negara)  # validasi sebelum mengubah apa pun
    kid = max([k["id"] for k in led["klip"]] + [0]) + 1
    led["klip"].append({"id": kid, "campaign": campaign, "grup": grup or campaign, "platform": platform, "channel": channel,
                        "url": url, "posted_at": posted_at, "window_min": window_min, "submitted_at": None,
                        "status": "belum_submit", "views": 0, "earn_usd": 0.0, "approved_at": None, "alasan": "", "catatan": catatan,
                        "completion_pct": None, "diagnosis_bocor": "", "variabel_hook": "",
                        "geo_persen": None, "engagement_persen": None, "views_48jam": None, "views_7hari": None,
                        "menit_produksi": None})
    if syarat:  # syarat tersimpan per campaign; add berikutnya tanpa syarat tidak menghapusnya, dengan syarat baru menggantinya
        led.setdefault("campaign", {})[campaign] = syarat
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


def set_hasil(led, kid, geo_persen=None, engagement_persen=None, views_48jam=None, views_7hari=None, menit_produksi=None):
    """Catat hasil/geo satu klip; hanya field yang diisi (bukan None) yang diubah, entri geo digabung per negara.

    Validasi semua dulu, baru ubah: persen 0-100, views bilangan bulat >= 0, menit_produksi > 0."""
    if all(v is None for v in (geo_persen, engagement_persen, views_48jam, views_7hari, menit_produksi)):
        raise ValueError("tidak ada field hasil yang diisi (--geo/--engagement-persen/--views-48jam/--views-7hari/--menit-produksi)")
    geo = None
    if geo_persen is not None:
        if not isinstance(geo_persen, dict) or not geo_persen:
            raise ValueError(f"geo_persen harus dict negara->persen tidak kosong, dapat {geo_persen!r}")
        geo = {_negara(n): _persen(f"geo_persen[{n}]", v) for n, v in geo_persen.items()}
    if engagement_persen is not None:
        _persen("engagement_persen", engagement_persen)
    for nama, v in (("views_48jam", views_48jam), ("views_7hari", views_7hari)):
        if v is not None and (isinstance(v, bool) or not isinstance(v, int) or v < 0):
            raise ValueError(f"{nama} harus bilangan bulat >= 0, dapat {v!r}")
    if menit_produksi is not None and (not _angka(menit_produksi) or menit_produksi <= 0):
        raise ValueError(f"menit_produksi harus angka > 0, dapat {menit_produksi!r}")
    k = _get(led, kid)
    if geo is not None:
        k["geo_persen"] = {**(k.get("geo_persen") or {}), **geo}
    for nama, v in (("engagement_persen", engagement_persen), ("views_48jam", views_48jam),
                    ("views_7hari", views_7hari), ("menit_produksi", menit_produksi)):
        if v is not None:
            k[nama] = v
    return k


def _urut_klip(klip):
    def kunci(k):
        try:
            t = parse_t(k.get("posted_at"))
        except (ValueError, TypeError):
            t = datetime.datetime.min.replace(tzinfo=WIB)
        return (t, k.get("id", 0))
    return sorted(klip, key=kunci)


def geo_report(led):
    """Stop rule geo per campaign bersyarat: GEO_STOP_AMBANG (3 [T]) klip terukur terakhir berturut-turut
    di bawah syarat -> status "stop"; klip terukur < ambang -> "belum_cukup_data"; selain itu "ok".
    Terukur = geo_persen memuat negara syarat; urut posted_at, lalu id."""
    out = []
    for campaign, syarat in sorted((led.get("campaign") or {}).items()):
        if not isinstance(syarat, dict) or syarat.get("geo_min_persen") is None or not syarat.get("geo_negara"):
            continue
        negara, minimum = syarat["geo_negara"], syarat["geo_min_persen"]
        def nilai_geo(k):
            if not isinstance(k.get("geo_persen"), dict):
                return None
            v = {str(n).strip().upper(): x for n, x in k["geo_persen"].items()}.get(str(negara).strip().upper())
            return v if _angka(v) else None
        terukur = [(k, nilai_geo(k)) for k in _urut_klip(_bawaan(k) for k in led["klip"] if k.get("campaign") == campaign)
                   if nilai_geo(k) is not None]
        run = 0
        for _, v in reversed(terukur):
            if v >= minimum:
                break
            run += 1
        status = "stop" if run >= GEO_STOP_AMBANG else ("belum_cukup_data" if len(terukur) < GEO_STOP_AMBANG else "ok")
        nilai = ", ".join(f"{v:g}%" for _, v in terukur[-GEO_STOP_AMBANG:])
        if status == "stop":
            pesan = (f"STOP GEO {campaign}: {GEO_STOP_AMBANG} klip terukur terakhir berturut-turut di bawah syarat "
                     f"{negara} >= {minimum:g}% (nilai terakhir: {nilai}) — hentikan campaign ini [ambang {GEO_STOP_AMBANG} T]")
        elif status == "belum_cukup_data":
            pesan = (f"GEO {campaign}: syarat {negara} >= {minimum:g}% — belum cukup data "
                     f"({len(terukur)}/{GEO_STOP_AMBANG} klip terukur geo [T])")
        else:
            pesan = (f"GEO {campaign}: syarat {negara} >= {minimum:g}% — belum STOP, "
                     f"gagal berturut-turut terakhir {run}/{GEO_STOP_AMBANG} [T]")
        out.append({"campaign": campaign, "geo_negara": negara, "geo_min_persen": minimum, "terukur": len(terukur),
                    "gagal_berturut": run, "status": status, "pesan": pesan,
                    "klip_terakhir_id": terukur[-1][0]["id"] if terukur else None})
    return out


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
    for g in geo_report(led):  # stop rule geo juga muncul di remind, bukan hanya summary
        if g["status"] == "stop":
            out.append((g["klip_terakhir_id"], "STOP", g["pesan"]))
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
        _bawaan(k)
        key = (k["campaign"], k["platform"], k["channel"])
        a = agg.setdefault(key, {"klip": 0, "views": 0, "earn_usd": 0.0, "approved": 0, "rejected": 0,
                                 "_engagement": [], "_v48": [], "_v7": [], "_menit": []})
        a["klip"] += 1; a["views"] += k["views"]; a["earn_usd"] = round(a["earn_usd"] + k["earn_usd"], 4)
        a["approved"] += k["status"] in ("approved", "paid"); a["rejected"] += k["status"] == "rejected"
        for field, daftar in (("engagement_persen", "_engagement"), ("views_48jam", "_v48"),
                              ("views_7hari", "_v7"), ("menit_produksi", "_menit")):
            if _angka(k.get(field)):
                a[daftar].append(k[field])
    for a in agg.values():  # rata-rata hanya dari klip yang datanya tercatat; None bila belum ada data
        for daftar, nama in (("_engagement", "engagement_persen"), ("_v48", "views_48jam"),
                             ("_v7", "views_7hari"), ("_menit", "menit_produksi")):
            v = a.pop(daftar)
            a[nama + "_rata2"] = round(sum(v) / len(v), 2) if v else None
            a[nama + "_n"] = len(v)
    return agg


def import_json(led, data):
    """Impor daftar klip dari JSON luar; entri wajib punya campaign, platform, channel, url, posted_at. Mengembalikan jumlah masuk."""
    items = data["klip"] if isinstance(data, dict) else data
    n = 0
    for it in items:
        miss = [f for f in ("campaign", "platform", "channel", "url", "posted_at") if not it.get(f)]
        if miss:
            raise ValueError(f"entri impor tanpa {miss}: {it}")
        kid = add_clip(led, it["campaign"], it["platform"], it["channel"], it["url"], it["posted_at"], it.get("grup"), it.get("window_min", DEF_WINDOW_MIN), it.get("catatan", ""),
                       geo_min_persen=it.get("geo_min_persen"), geo_negara=it.get("geo_negara"))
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
        # field hasil/geo ikut terbawa bila ada; null/kosong = belum dicatat, sisanya divalidasi seperti `hasil`
        hasil = {f: it[f] for f in ("engagement_persen", "views_48jam", "views_7hari", "menit_produksi") if it.get(f) is not None}
        if it.get("geo_persen"):
            hasil["geo_persen"] = it["geo_persen"]
        if hasil:
            set_hasil(led, kid, **hasil)
        if it.get("status"):
            if it["status"] not in STATUSES:
                raise ValueError(f"status impor tak dikenal: {it['status']}")
            k["status"] = it["status"]
        n += 1
    return n


def parse_geo_args(items):
    """--geo US=42.5 (boleh diulang / dipisah koma: US=42.5,ID=10) -> dict negara->persen."""
    if not items:
        return None
    geo = {}
    for item in items:
        for bagian in str(item).split(","):
            negara, sep, nilai = bagian.partition("=")
            if not sep:
                raise ValueError(f"--geo harus NEGARA=PERSEN (mis. US=42.5), dapat {bagian!r}")
            try:
                geo[_negara(negara)] = float(nilai)
            except ValueError:
                raise ValueError(f"--geo harus NEGARA=PERSEN (mis. US=42.5), dapat {bagian!r}")
    return geo


def main(argv=None):
    ap = argparse.ArgumentParser(description="Pelacak submission/earnings campaign lokal (tanpa jaringan/akun).")
    ap.add_argument("--ledger", required=True); ap.add_argument("--now", help="ISO (uji); bawaan = sekarang")
    sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("add"); [a.add_argument(f"--{x}", required=True) for x in ("campaign", "platform", "channel", "url", "posted-at")]
    a.add_argument("--grup"); a.add_argument("--window-min", type=int, default=DEF_WINDOW_MIN); a.add_argument("--catatan", default="")
    a.add_argument("--geo-min-persen", type=float, help="syarat geo campaign (sepasang dengan --geo-negara)")
    a.add_argument("--geo-negara", help="kode negara syarat geo, mis. US")
    s = sp.add_parser("submit"); s.add_argument("--id", type=int, required=True); s.add_argument("--at")
    t = sp.add_parser("status"); t.add_argument("--id", type=int, required=True); t.add_argument("--set", required=True, choices=STATUSES)
    t.add_argument("--at"); t.add_argument("--alasan", default="")
    v = sp.add_parser("views"); v.add_argument("--id", type=int, required=True); v.add_argument("--views", type=int, required=True)
    e = sp.add_parser("earn"); e.add_argument("--id", type=int, required=True); e.add_argument("--usd", type=float, required=True)
    r = sp.add_parser("retensi"); r.add_argument("--id", type=int, required=True)
    r.add_argument("--completion-pct", type=float); r.add_argument("--diagnosis", choices=DIAGNOSIS_BOCOR); r.add_argument("--variabel-hook")
    h = sp.add_parser("hasil"); h.add_argument("--id", type=int, required=True)
    h.add_argument("--geo", action="append", help="NEGARA=PERSEN, mis. US=42.5; boleh diulang/dipisah koma")
    h.add_argument("--engagement-persen", type=float); h.add_argument("--views-48jam", type=int)
    h.add_argument("--views-7hari", type=int); h.add_argument("--menit-produksi", type=float)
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
            print("id", add_clip(led, x.campaign, x.platform, x.channel, x.url, x.posted_at, x.grup, x.window_min, x.catatan,
                                 geo_min_persen=x.geo_min_persen, geo_negara=x.geo_negara))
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
        elif x.cmd == "hasil":
            k = set_hasil(led, x.id, geo_persen=parse_geo_args(x.geo), engagement_persen=x.engagement_persen,
                          views_48jam=x.views_48jam, views_7hari=x.views_7hari, menit_produksi=x.menit_produksi)
            geo = ",".join(f"{n}={v:g}%" for n, v in sorted((k["geo_persen"] or {}).items())) or "-"
            print(f"ok klip {k['id']}: geo_persen={geo} engagement_persen={k['engagement_persen']} "
                  f"views_48jam={k['views_48jam']} views_7hari={k['views_7hari']} menit_produksi={k['menit_produksi']}")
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
                baris = f"{c} | {pl} | {ch}: {a_['klip']} klip, {a_['views']} views, ${a_['earn_usd']}, approved {a_['approved']}, rejected {a_['rejected']}"
                if a_["engagement_persen_rata2"] is not None:
                    baris += f", engagement rata-rata {a_['engagement_persen_rata2']:g}% (n={a_['engagement_persen_n']})"
                if a_["views_48jam_rata2"] is not None:
                    baris += f", views 48jam rata-rata {a_['views_48jam_rata2']:g} (n={a_['views_48jam_n']})"
                if a_["views_7hari_rata2"] is not None:
                    baris += f", views 7hari rata-rata {a_['views_7hari_rata2']:g} (n={a_['views_7hari_n']})"
                if a_["menit_produksi_rata2"] is not None:
                    baris += f", menit per klip {a_['menit_produksi_rata2']:g} (n={a_['menit_produksi_n']})"
                print(baris)
            for g in geo_report(led):
                print(g["pesan"])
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
