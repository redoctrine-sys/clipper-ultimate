#!/usr/bin/env python3
"""campaign_rank.py — saring + ranking campaign dari DATA JSON yang sudah Anda simpan (v0.12.2 [T]).

FUNGSI MURNI, READ-ONLY: tidak ada pengambilan jaringan di sini, tanpa login, tanpa endpoint di-hardcode.
Anda menyimpan keluaran daftar publik platform sendiri (endpoint & cara: lapisan/campaign/campaign-rewards.md §2,
semuanya [T] — verifikasi ulang) lalu memberikannya lewat --input. Script hanya menghitung §3–§4:
  expected $/clip = (totalViews / approvedSubmissionCount / 1000) × CPM
  views-to-pay    = min_payout ÷ CPM × 1000   (gate: harus ≤ --views-realistis; WAJIB diberikan, tanpa nilai bawaan)
Urutan memakai EV bersih (papan.ev_bersih, rumus yang sama dengan Hunter; v0.14.0). expected $/clip = angka bruto per klip approved.
Keputusan mengambil campaign tetap Skipper (§0, §4). Nama field mentah = yang tercatat di referensi [T]; bila
platform mengubah bentuk, data TIDAK DIKENAL dilaporkan sebagai ditolak/tak-dapat-dihitung, bukan ditebak.
Asumsi [T]: rateCents (Content Rewards) = sen per 1.000 views untuk payoutType cpm.
Format --format: cr (mentah Content Rewards) | clipster (mentah Clipster publik) | normal (lihat NORMAL_KEYS).
"""
import argparse, json, sys
import papan as papan_data

NORMAL_KEYS = ("papan", "cap_usd", "id","nama", "platform_diterima", "cpm_usd", "min_payout_usd", "views_to_pay", "sisa_budget_usd",
               "budget_terpakai_persen", "total_views", "approved_count", "butuh_aplikasi", "draft_first", "budget_progress_bps",
               "min_followers", "geo", "teks", "tipe_payout")
DEF_MIN_BUDGET_USD = 150      # longgar terbatas Skipper 28 Des 2026 dari $300, sama dengan Hunter
DEF_BANNED_WORDS = ("gambling", "casino", "betting", "judi", "togel", "slot gacor", "adult", "18+", "porn")  # heuristik [T]
SAMPEL_KECIL = 20             # approved < ±20 = tidak andal (§4)
BPS_TUTUP = 9800              # budgetProgressBps ≥ 9800 = hampir tutup (v0.12.2 [T])
PAKAI_TINGGI_PERSEN = 80      # budget terpakai ≥ ±80% = sinyal lemah (§4)


def _items(data):
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for k in ("campaigns", "items", "data", "results"):
            if isinstance(data.get(k), list):
                return data[k]
    raise ValueError("masukan harus daftar campaign (atau objek dengan campaigns/items/data/results)")


def norm_cr(it, platform):
    m = it.get("metrics") or {}
    pay = next((p for p in (it.get("payouts") or []) if isinstance(p, dict) and p.get("platform") == platform), None)
    tipe = it.get("payoutType")
    rate = pay.get("rateCents") if pay else None
    bud, spent = it.get("budgetCents"), m.get("budgetSpentCents")
    cfg = ((it.get("configuration") or {}).get("requirement") or {})
    return {"papan": "content-rewards", "cap_usd": pay["maxPayoutCents"] / 100 if pay and isinstance(pay.get("maxPayoutCents"), (int, float)) else None,
            "id": it.get("id"), "nama": it.get("name") or it.get("title") or "",
            "platform_diterima": platform in (it.get("platforms") or []) and pay is not None,
            "cpm_usd": rate / 100 if isinstance(rate, (int, float)) else None,
            "min_payout_usd": pay["minPayoutCents"] / 100 if pay and isinstance(pay.get("minPayoutCents"), (int, float)) else None,
            "views_to_pay": None,
            "sisa_budget_usd": (bud - spent) / 100 if isinstance(bud, (int, float)) and isinstance(spent, (int, float)) else None,
            "budget_terpakai_persen": spent / bud * 100 if isinstance(bud, (int, float)) and bud > 0 and isinstance(spent, (int, float)) else None,
            "total_views": m.get("totalViews", it.get("totalViews")),
            "approved_count": m.get("approvedSubmissionCount", it.get("approvedSubmissionCount")),
            "butuh_aplikasi": bool(it.get("requiresApplication")), "draft_first": bool(cfg.get("preApproval")),
            "budget_progress_bps": it.get("budgetProgressBps", m.get("budgetProgressBps")),
            "min_followers": None, "geo": None, "teks": str(it.get("description") or ""), "tipe_payout": tipe}


def norm_clipster(it, platform):
    return {"papan": "clipster", "cap_usd": None, "id": it.get("id"), "nama": it.get("name") or it.get("title") or "",
            "platform_diterima": platform in (it.get("allowed_platforms") or []),
            "cpm_usd": it.get("rate_per_one_thousand_views"), "min_payout_usd": None,
            "views_to_pay": it.get("minimum_views_for_earnings"), "sisa_budget_usd": None, "budget_terpakai_persen": None,
            "total_views": None, "approved_count": None, "butuh_aplikasi": bool(it.get("is_application_only")), "draft_first": False,
            "budget_progress_bps": None, "min_followers": it.get("minimum_followers"), "geo": it.get("geo_rules"),
            "teks": str(it.get("guidelines") or ""), "tipe_payout": "cpm"}


def norm_normal(it, platform):
    d = {k: it.get(k) for k in NORMAL_KEYS}
    d["platform_diterima"] = bool(it.get("platform_diterima", True))
    d["teks"] = str(d["teks"] or "")
    return d


NORMALIZERS = {"cr": norm_cr, "clipster": norm_clipster, "normal": norm_normal}


def rank(data, fmt, platform, views_realistis, min_budget_usd=DEF_MIN_BUDGET_USD, banned_words=DEF_BANNED_WORDS, followers=None, approval=None, geo_akun=None, views_median_ev=papan_data.MEDIAN_VIEWS_EV):
    """-> {"shortlist": [...], "ditolak": [{id, alasan}], "di_luar_ranking": [...], "parameter": {...}}. Dedupe per id."""
    if not isinstance(views_realistis, (int, float)) or views_realistis <= 0:
        raise ValueError("views_realistis wajib angka > 0 (p75 channel tujuan, atau angka konservatif + asumsinya) — tanpa nilai bawaan")
    norm = NORMALIZERS[fmt]
    seen, shortlist, ditolak, luar = set(), [], [], []
    for it in _items(data):
        if not isinstance(it, dict):
            ditolak.append({"id": None, "alasan": ["entri bukan objek"]}); continue
        c = norm(it, platform)
        if c["id"] in seen:
            continue
        seen.add(c["id"])
        alasan, flag = [], []
        if not c["platform_diterima"]:
            alasan.append(f"platform {platform} tidak diterima/ tidak ada entri payout")
        bobot, _terbaik = papan_data.bobot_platform([platform])
        if bobot == 0:
            alasan.append("platform Meta diskip pemilik (bobot 0)")
        kena = papan_data.kena_terlarang(c["teks"], banned_words)
        if kena:
            alasan.append("kata gambling/adult di deskripsi: " + ", ".join(kena) + " (periksa manual; heuristik)")
        sisa = c["sisa_budget_usd"]
        if sisa is not None and sisa < min_budget_usd:
            alasan.append(f"sisa budget ${sisa:.0f} < ambang ${min_budget_usd}")
        if sisa is None:
            # v0.34.16: antrean cek halaman campaign asli; flag ini bukan
            # izin masuk rekomendasi (rekomendasi_hunter mengeluarkannya).
            flag.append("budget_tidak_diketahui_wajib_cek_halaman_asli")
        bps = c["budget_progress_bps"]
        if isinstance(bps, (int, float)) and bps >= BPS_TUTUP:
            alasan.append(f"budgetProgressBps {bps} ≥ {BPS_TUTUP} (hampir tutup)")
        if c["tipe_payout"] not in (None, "cpm"):
            luar.append({"id": c["id"], "nama": c["nama"], "tipe_payout": c["tipe_payout"], "catatan": "bukan CPM: expected $/clip & views-to-pay tidak berlaku, nilai manual"})
            continue
        cpm, mp, vtp = c["cpm_usd"], c["min_payout_usd"], c["views_to_pay"]
        if not isinstance(cpm, (int, float)) or cpm <= 0:
            alasan.append("CPM tidak ada/0: tidak bisa dihitung")
        elif vtp is None:
            if isinstance(mp, (int, float)):
                vtp = mp / cpm * 1000
            else:
                alasan.append("min payout/views minimum tidak ada: views-to-pay tak bisa dihitung")
        if isinstance(vtp, (int, float)) and vtp > views_realistis:
            alasan.append(f"views-to-pay {vtp:.0f} > views realistis {views_realistis:.0f} (gate §4)")
        exp = None
        tv, ap = c["total_views"], c["approved_count"]
        if isinstance(tv, (int, float)) and isinstance(ap, (int, float)) and ap > 0 and isinstance(cpm, (int, float)):
            exp = tv / ap / 1000 * cpm
            if ap < SAMPEL_KECIL:
                flag.append("sampel_kecil_tidak_andal")
        else:
            flag.append("expected_tidak_diketahui")
        if c["butuh_aplikasi"]:
            flag.append("butuh_keputusan_Skipper(aplikasi)")
        if c["draft_first"]:
            flag.append("draft_first(submit butuh draft disetujui)")
        pt = c["budget_terpakai_persen"]
        if isinstance(pt, (int, float)) and pt >= PAKAI_TINGGI_PERSEN:
            flag.append(f"budget_terpakai_{pt:.0f}%")
        if c["geo"]:
            flag.append("cek_geo_rules")
        mf = c["min_followers"]
        if isinstance(mf, (int, float)) and mf > 0 and (followers is None or followers < mf):
            if followers is not None:
                alasan.append(f"minimum followers {mf} > {followers}")
            else:
                flag.append(f"min_followers_{int(mf)}(cek akun)")
        if alasan:
            ditolak.append({"id": c["id"], "nama": c["nama"], "alasan": alasan}); continue
        # Langkah 8 geo: EV hanya dipenalti geo_rules resmi; tebakan teks = flag [T] saja.
        geo = papan_data.geo_dari_aturan(c["geo"])
        if not geo and papan_data.geo_dari_teks(c["teks"]):
            flag.append("geo_dari_teks_[T]_belum_dikonfirmasi_tidak_mengurangi_EV")
        if pt is None and isinstance(bps, (int, float)):
            pt = bps / 100
        ev = papan_data.ev_bersih(c["papan"], cpm, vtp, cap=c["cap_usd"], rata_views=tv / ap if exp is not None else None, approved=ap,
                                  approval=approval, geo=geo, geo_akun=geo_akun, terpakai_persen=pt, views_median_ev=views_median_ev)
        shortlist.append({"id": c["id"], "nama": c["nama"], "papan": c["papan"], "ev_bersih_usd": ev["ev_usd"],
                          "payment_score": round(ev["ev_usd"] * bobot, 4) if ev["ev_usd"] is not None else None,
                          "bobot_platform": bobot, "ev_faktor": ev["faktor"],
                          "ev_asumsi": ev["asumsi"], "cpm_usd": cpm, "min_payout_usd": mp,
                          "views_to_pay": round(vtp) if vtp is not None else None,
                          "expected_usd_per_clip": round(exp, 4) if exp is not None else None,
                          "sisa_budget_usd": sisa, "flag": flag})
    shortlist.sort(key=lambda r: (r["payment_score"] is None, -(r["payment_score"] or 0), r["views_to_pay"] or 0))
    return {"parameter": {"format": fmt, "platform": platform, "views_gate": views_realistis, "views_median_ev": views_median_ev, "views_realistis": views_realistis, "min_budget_usd": min_budget_usd,
                          "ambang_bps_tutup": BPS_TUTUP, "catatan": "semua ambang [T]; keputusan mengambil campaign = Skipper"},
            "shortlist": shortlist, "ditolak": ditolak, "di_luar_ranking": luar}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Saring + ranking campaign dari JSON lokal (tanpa jaringan).")
    ap.add_argument("--input", required=True, help="JSON daftar campaign yang Anda simpan sendiri")
    ap.add_argument("--format", choices=sorted(NORMALIZERS), required=True)
    ap.add_argument("--platform", required=True, help="platform tujuan klip, mis. youtube / tiktok")
    ap.add_argument("--views-realistis", type=float, required=True, help="ambang saring views-to-pay (gate, mis. 2000); wajib — bukan asumsi median EV")
    ap.add_argument("--views-median-ev", type=float, default=papan_data.MEDIAN_VIEWS_EV, help="asumsi median views EV (bawaan 1000, terpisah dari gate)")
    ap.add_argument("--min-budget-usd", type=float, default=DEF_MIN_BUDGET_USD)
    ap.add_argument("--followers", type=int); ap.add_argument("--out")
    ap.add_argument("--approval", type=float, help="approval kita sendiri 0-1 (bawaan 0,03 = pemula [T])")
    ap.add_argument("--geo-akun", action="append", metavar="US=45", help="persen views akun kita per negara; boleh diulang")
    a = ap.parse_args(argv)
    if a.approval is not None and not 0 <= a.approval <= 1:
        print("GAGAL: --approval harus 0-1", file=sys.stderr); return 1
    try:
        res = rank(json.load(open(a.input, encoding="utf-8")), a.format, a.platform, a.views_realistis, a.min_budget_usd, followers=a.followers, views_median_ev=a.views_median_ev,
                   approval=a.approval, geo_akun=papan_data.baca_geo_akun(a.geo_akun))
    except (ValueError, OSError) as e:
        print(f"GAGAL: {e}", file=sys.stderr); return 1
    print(f"shortlist {len(res['shortlist'])} | ditolak {len(res['ditolak'])} | di luar ranking {len(res['di_luar_ranking'])}")
    for i, r in enumerate(res["shortlist"], 1):
        print(f"{i:2}. {r['id']} {r['nama'][:30]:30} CPM ${r['cpm_usd']} v2p {r['views_to_pay']} EV$/klip {r['ev_bersih_usd']} exp$/klip {r['expected_usd_per_clip']} sisa ${r['sisa_budget_usd']} {','.join(r['flag'])}")
        print(f"      EV = {papan_data.teks_faktor(r['ev_faktor'])}" + (f" | asumsi: {'; '.join(r['ev_asumsi'])}" if r["ev_asumsi"] else ""))
    if a.out:
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
