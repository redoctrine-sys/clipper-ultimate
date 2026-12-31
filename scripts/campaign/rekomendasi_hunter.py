#!/usr/bin/env python3
"""rekomendasi_hunter.py — penyusun rekomendasi 60 kandidat Hunter §3.8 [T].

Masukan: hasil-normalisasi.json Hunter (shortlist lolos saringan $150/gate
2.000) + riwayat rekomendasi-harian.json. Keluar: 10 campaign berbeda per
kombinasi top 6 niche x bahasa; slot kosong menuju 60 hanya pengisi
niche/bahasa lain di luar top 6 (surplus top 6 BUKAN pengisi); campaign yang
sudah 4 hari berturut-turut direkomendasikan dikeluarkan hari ke-5.
v0.34.10 (perintah pemilik 30 Des 2026 malam: "Anggap 2 platform ini adalah
perankingan berbeda aja. Jadi sort by platform"): perangkingan TERPISAH per
platform — daftar YouTube dan daftar TikTok masing-masing 60 kandidat dari
campaign yang menerima platform itu, diurut payment_score platform itu
(EV bersih x bobot platform: YouTube 1,5x, TikTok 1,0x); campaign yang
menerima keduanya boleh masuk kedua daftar; Meta diskip, tidak ada daftar
Meta. Eksekusi maks 5 post/hari per platform, total 10 (gerbang posting).
v0.34.16 (perintah pemilik 31 Des 2026: budget tak diketahui "harus dicari
tahu"): sisa budget wajib angka terbukti >= $150 sebelum masuk rekomendasi.
Budget kosong/non-angka/<$150 dikeluarkan (dihitung sebagai antrean cek),
tidak cukup berlabel "budget tidak diketahui" dan tidak ditaruh di belakang.
Agent wajib membuka halaman campaign asli, mengisi sisa_budget_usd +
budget_sumber {url_halaman, dicek_pada, bukti}, lalu menjalankan ulang;
halaman asli pun tidak menampilkan budget = tetap di luar, kekurangan
dilaporkan apa adanya (lapisan/hunter/campaign-hunter.md §2.2/§3.8).
Tanpa jaringan, tanpa join/posting/submit. Gerbang kelayakan tidak dinilai
di sini — status tetap "belum terbukti" sampai dibuktikan sesi login.
"""
import argparse, json, os, sys
from datetime import date, timedelta
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import papan as papan_data

TOP6 = [
    (1, "hiburan x inggris", {"film/entertainment", "musik"}, "inggris"),
    (2, "edukasi/keuangan x inggris", {"edukasi", "keuangan/trading"}, "inggris"),
    (3, "aplikasi/edukasi x jerman", {"aplikasi/produk", "edukasi"}, "jerman"),
    (4, "produk/teknologi x belanda", {"aplikasi/produk", "teknologi/AI"}, "belanda"),
    (5, "hiburan/aplikasi x arab", {"film/entertainment", "aplikasi/produk"}, "arab"),
    (6, "musik/hiburan x spanyol", {"musik", "film/entertainment"}, "spanyol"),
]
KUOTA, TARGET, MAKS_ULANG = 10, 60, 4
PLATFORM_RANKING = ("youtube", "tiktok")  # perangkingan terpisah per platform; Meta diskip


def kunci(c, platform=None):
    return (platform or c.get("platform"), c.get("papan"),
            str(c.get("id") or c.get("nama") or c.get("campaign") or ""))


def rentetan(riwayat, tanggal):
    """{kunci: hari berturut-turut berakhir kemarin} dari baris riwayat."""
    per = {}
    for r in riwayat or []:
        try:
            d = date.fromisoformat(str(r.get("tanggal")))
        except ValueError:
            continue
        if d < tanggal:
            per.setdefault(kunci(r), set()).add(d)
            if r.get("platform") is None:  # riwayat lama tanpa platform berlaku untuk semua platform
                for pl in PLATFORM_RANKING:
                    per.setdefault(kunci(r, pl), set()).add(d)
    out = {}
    for k, hari in per.items():
        n, d = 0, tanggal - timedelta(days=1)
        while d in hari:
            n, d = n + 1, d - timedelta(days=1)
        if n:
            out[k] = n
    return out


def _payout_platform(c, platform):
    """(cpm, min_payout) platform daftar dari payout_per_platform; (None,None) bila tak ada data."""
    if not platform:
        return c.get("cpm_usd"), c.get("min_payout_usd")
    for k, v in (c.get("payout_per_platform") or {}).items():
        if papan_data.normal_platform(k)[0] == platform and isinstance(v, dict):
            return v.get("cpm_usd"), v.get("min_payout_usd")
    return None, None

def _ev_platform(c, platform):
    ev = c.get("ev_bersih_usd")
    if ev is None:
        return None
    cpm_pl, _ = _payout_platform(c, platform)
    cpm_run = c.get("cpm_usd")
    if platform and cpm_pl and cpm_run:
        return ev * cpm_pl / cpm_run
    return ev

def _budget_terbukti(c):
    """Sisa budget terbukti >= $150 (v0.34.16): angka saja; kosong/non-angka/
    bool/<150 = belum terbukti, wajib dicari tahu di halaman campaign asli
    dulu. budget_sumber bila ada (hasil cek halaman asli) wajib utuh
    {url_halaman http(s), dicek_pada, bukti} — bukti rusak = tidak dipercaya."""
    sisa = c.get("sisa_budget_usd")
    if isinstance(sisa, bool) or not isinstance(sisa, (int, float)) or sisa < 150:
        return False
    sumber = c.get("budget_sumber")
    if sumber is not None:
        if not isinstance(sumber, dict):
            return False
        url = str(sumber.get("url_halaman") or "")
        if not url.startswith(("https://", "http://")):
            return False
        if not str(sumber.get("dicek_pada") or "").strip():
            return False
        if len(str(sumber.get("bukti") or "").strip()) < 10:
            return False
    return True

def _lolos_platform(c, platform):
    """Revalidasi gerbang di rekomendasi: budget belum terbukti >=$150 gugur
    (v0.34.16, termasuk tak diketahui — cari tahu di halaman asli dulu);
    payout platform daftar jelek (cpm kosong / views-to-pay >2.000) gugur
    walau payout platform run Hunter bagus."""
    if not _budget_terbukti(c):
        return False
    if platform and c.get("payout_per_platform"):
        cpm, min_pay = _payout_platform(c, platform)
        if not cpm or cpm <= 0:
            return False
        if min_pay is not None and min_pay / cpm * 1000 > 2000:
            return False
    return True

def _baris(c, jenis, peringkat, klaster, urutan, ulang, platform=None):
    cpm_pl, min_pl = _payout_platform(c, platform)
    ev = _ev_platform(c, platform)
    bobot = papan_data.BOBOT_PLATFORM.get(platform) if platform else c.get("bobot_platform")
    return {"platform": platform, "jenis": jenis, "peringkat_top6": peringkat, "klaster": klaster,
            "niche": c.get("niche_utama"), "bahasa": c.get("bahasa_terdeteksi"),
            "urutan": urutan, "papan": c.get("papan"), "id": c.get("id"),
            "campaign": c.get("nama"), "cpm_usd": cpm_pl if platform else c.get("cpm_usd"),
            "views_to_pay": (min_pl / cpm_pl * 1000 if cpm_pl and min_pl is not None
                             else c.get("views_to_pay")),
            "ev_bersih_usd": ev,
            "payment_score": (ev * bobot if ev is not None and bobot is not None
                              else c.get("payment_score")),
            "bobot_platform": bobot,
            "budget_terverifikasi": _budget_terbukti(c),
            "sisa_budget_usd": c.get("sisa_budget_usd"),
            "budget_sumber": c.get("budget_sumber"),
            "burn_usd_per_hari": c.get("burn_usd_per_hari"),
            "pengulangan_berturut": ulang, "status_gerbang": "belum terbukti"}


def susun(shortlist, riwayat=None, tanggal=None, platform=None):
    tanggal = tanggal or date.today()
    ulang = rentetan(riwayat, tanggal)
    # urut payment_score turun = EV bersih x bobot platform (YouTube 1,5x, TikTok 1,0x,
    # Meta 0/diskip [T]); snapshot lama tanpa payment_score jatuh-balik ke EV bersih.
    # Campaign bobot 0 (Meta saja) tidak masuk rekomendasi.
    # v0.34.10: platform diisi = perangkingan platform itu saja: hanya campaign yang
    # menerima platform itu, skor = EV bersih x bobot platform itu.
    def menerima(c):
        plats = {papan_data.normal_platform(x)[0] for x in (c.get("platforms") or [])}
        return platform in plats
    def skor(c):
        if platform:
            ev = _ev_platform(c, platform)
            return None if ev is None else ev * papan_data.BOBOT_PLATFORM.get(platform, 0.0)
        return c.get("payment_score", c.get("ev_bersih_usd"))
    if platform:
        calon = [c for c in (shortlist or []) if menerima(c)]
    else:
        def _bukan_meta_saja(c):
            plats = {papan_data.normal_platform(x)[0] for x in (c.get("platforms") or [])} - {None}
            return not plats or bool(plats & set(PLATFORM_RANKING))
        calon = [c for c in (shortlist or []) if _bukan_meta_saja(c)]
    # v0.34.16: budget tak diketahui/belum terbukti >=$150 TIDAK masuk
    # rekomendasi (bukan berlabel, bukan di belakang) — antrean cek halaman
    # campaign asli, dihitung supaya laporan menyebut jumlahnya.
    dikeluarkan_budget = sum(1 for c in calon if not _budget_terbukti(c))
    pool = [c for c in calon if _lolos_platform(c, platform)]
    kandidat = sorted(enumerate(pool),
                      key=lambda t: (skor(t[1]) is None, -(skor(t[1]) or 0), t[0]))
    kandidat = [c for _, c in kandidat if c.get("bobot_platform") != 0]
    dipakai, baris, ringkas = set(), [], []
    def cocok_top6(c):
        return next((t for t in TOP6 if c.get("niche_utama") in t[2]
                     and c.get("bahasa_terdeteksi") == t[3]), None)
    for peringkat, klaster, niches, bahasa in TOP6:
        isi = []
        for c in kandidat:
            if len(isi) >= KUOTA:
                break
            if kunci(c, platform) in dipakai or ulang.get(kunci(c, platform), 0) >= MAKS_ULANG:
                continue
            if c.get("niche_utama") in niches and c.get("bahasa_terdeteksi") == bahasa:
                isi.append(c); dipakai.add(kunci(c, platform))
        baris += [_baris(c, "top6", peringkat, klaster, i + 1, ulang.get(kunci(c, platform), 0) + 1, platform)
                  for i, c in enumerate(isi)]
        ringkas.append({"peringkat_top6": peringkat, "klaster": klaster,
                        "terisi": len(isi), "kuota": KUOTA, "kurang": KUOTA - len(isi)})
    pengisi = []
    for c in kandidat:
        if len(baris) + len(pengisi) >= TARGET:
            break
        if kunci(c, platform) in dipakai or ulang.get(kunci(c, platform), 0) >= MAKS_ULANG:
            continue
        if cocok_top6(c):  # surplus top 6 bukan pengisi
            continue
        pengisi.append(c); dipakai.add(kunci(c, platform))
    baris += [_baris(c, "pengisi", None, "pengisi di luar top 6", i + 1,
                     ulang.get(kunci(c, platform), 0) + 1, platform) for i, c in enumerate(pengisi)]
    return {"platform": platform, "tanggal": tanggal.isoformat(), "target": TARGET, "total": len(baris),
            "kurang_total": TARGET - len(baris), "per_kombinasi": ringkas,
            "dikeluarkan_budget_tidak_diketahui": dikeluarkan_budget,
            "pengisi": len(pengisi), "rekomendasi": baris}


def susun_per_platform(shortlist, riwayat=None, tanggal=None):
    """Perangkingan terpisah YouTube dan TikTok (v0.34.10): masing-masing daftar
    60 kandidat sendiri; campaign penerima keduanya boleh ada di kedua daftar."""
    per = {pl: susun(shortlist, riwayat, tanggal, platform=pl) for pl in PLATFORM_RANKING}
    return {"tanggal": (tanggal or date.today()).isoformat(),
            "platform_ranking": list(PLATFORM_RANKING),
            "per_platform": per,
            "total": sum(v["total"] for v in per.values()),
            "rekomendasi": [r for pl in PLATFORM_RANKING for r in per[pl]["rekomendasi"]]}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Susun rekomendasi 60 kandidat Hunter §3.8 dari shortlist lolos.")
    ap.add_argument("--input", required=True, help="hasil-normalisasi.json Hunter")
    ap.add_argument("--riwayat", required=True, help="rekomendasi-harian.json (batas 4 hari berturut-turut; wajib)")
    ap.add_argument("--tanggal", help="YYYY-MM-DD, bawaan hari ini")
    ap.add_argument("--out", help="tulis JSON rekomendasi ke sini")
    ap.add_argument("--tulis-riwayat", action="store_true", default=True,
                    help="ganti baris riwayat tanggal ini (bawaan; batas 4 hari tidak boleh senyap)")
    ap.add_argument("--tanpa-tulis-riwayat", dest="tulis_riwayat", action="store_false",
                    help="jangan tulis riwayat (hanya pratinjau)")
    a = ap.parse_args(argv)
    try:
        data = json.load(open(a.input, encoding="utf-8"))
        riwayat = json.load(open(a.riwayat, encoding="utf-8")) if a.riwayat and os.path.isfile(a.riwayat) else []
        tanggal = date.fromisoformat(a.tanggal) if a.tanggal else date.today()
    except (ValueError, OSError) as e:
        print(f"GAGAL: {e}", file=sys.stderr); return 1
    res = susun_per_platform(data.get("shortlist") or [], riwayat, tanggal)
    for pl in PLATFORM_RANKING:
        sub = res["per_platform"][pl]
        print(f"== perangkingan {pl} ==")
        for r in sub["per_kombinasi"]:
            print(f"top{r['peringkat_top6']} {r['klaster']}: {r['terisi']}/{r['kuota']}"
                  + (f" kurang {r['kurang']}" if r["kurang"] else ""))
        print(f"pengisi di luar top 6: {sub['pengisi']} · total {sub['total']}/{sub['target']}"
              + (f" kurang {sub['kurang_total']} (apa adanya)" if sub["kurang_total"] else "")
              + (f" · {sub['dikeluarkan_budget_tidak_diketahui']} dikeluarkan budget belum terbukti "
                 f"(cek halaman campaign asli dulu)" if sub["dikeluarkan_budget_tidak_diketahui"] else ""))
    if a.out:
        json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    if a.tulis_riwayat:
        if not a.riwayat:
            print("GAGAL: --tulis-riwayat butuh --riwayat", file=sys.stderr); return 1
        baru = [dict(tanggal=res["tanggal"], **{k: r[k] for k in
                ("platform", "jenis", "peringkat_top6", "klaster", "niche", "bahasa", "urutan", "papan", "id", "campaign", "status_gerbang")})
                for r in res["rekomendasi"]]
        simpan = [r for r in riwayat if r.get("tanggal") != res["tanggal"]] + baru
        json.dump(simpan, open(a.riwayat, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
