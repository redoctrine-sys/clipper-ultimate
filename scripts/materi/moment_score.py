#!/usr/bin/env python3
"""moment_score.py — gerbang ambang skor rubrik + clustering kandidat momen (v0.10.0).

Sadur KONSEP dari AutoClip (repo-map #23): gerbang ambang dengan hierarki override
dan langkah clustering/dedupe kandidat yang tumpang tindih — DITULIS ULANG mandiri.
Tidak ada kode AutoClip yang disalin, dan skrip ini TIDAK memanggil LLM apa pun.

Doktrin (kasus/K3-panjang/K3-panjang.md §5): skor adalah penilaian agen yang dicatat sebagai DATA.
Skrip ini hanya (1) menormalkan skor rubrik 6 butir x 0-2 (total 12) ke 0..1,
(2) membuang kandidat di bawah ambang (gerbang), (3) menggabung kandidat yang
tumpang tindih >50% (clustering/dedupe), (4) mengurutkan hasil menurut skor.
Skor TIDAK PERNAH menjadi vonis: keputusan akhir tetap G-STORY (manusia).

Masukan:
  --kandidat kandidat.json   keluaran vod_signals.py ({"kandidat": [{abs_start, abs_end, sinyal, skor, ...}]})
  --scores scores.json       penilaian per kandidat: list, dipasangkan menurut urutan ATAU kunci
                             "indeks" (0-based) / rentang abs_start-abs_end yang sama. Isi per entri:
                             {"rubrik": {"hook": 0-2, "pernyataan_kuat": 0-2, "kejutan": 0-2,
                                          "emosi": 0-2, "utuh": 0-2, "layak_tayang": 0-2},
                              "alasan": "satu baris"}  — atau {"skor_norm": 0..1, "alasan": ...}
Ambang (hierarki): --min-score (CLI) > production.json {"moment_score": {"min_score": x}} > bawaan 0,7.
Keluaran: moments.json (momen lolos terurut skor menurun + di_bawah_ambang + tanpa_skor + parameter).
"""
import argparse, json, sys

RUBRIK = ("hook", "pernyataan_kuat", "kejutan", "emosi", "utuh", "layak_tayang")
RUBRIK_MAKS = 2 * len(RUBRIK)          # 12
AMBANG_BAWAAN = 0.7
GABUNG_TUMPANG_TINDIH = 0.5            # gabung bila tumpang tindih > 50% durasi kandidat terpendek


def skor_dari_entri(entri):
    """Entri skor -> (skor_norm 0..1, total_rubrik|None, rubrik|None). ValueError bila bentuk salah."""
    if not isinstance(entri, dict):
        raise ValueError("entri skor bukan objek")
    if "rubrik" in entri:
        r = entri["rubrik"]
        if not isinstance(r, dict):
            raise ValueError("rubrik bukan objek")
        total = 0
        for k in RUBRIK:
            v = r.get(k)
            if v is None:
                raise ValueError(f"rubrik tidak lengkap: butir '{k}' hilang")
            if not (0 <= float(v) <= 2):
                raise ValueError(f"rubrik '{k}' = {v} di luar 0..2")
            total += float(v)
        return total / RUBRIK_MAKS, total, {k: r[k] for k in RUBRIK}
    if "skor_norm" in entri:
        v = float(entri["skor_norm"])
        if not (0.0 <= v <= 1.0):
            raise ValueError(f"skor_norm {v} di luar 0..1")
        return v, None, None
    raise ValueError("entri skor tanpa 'rubrik' atau 'skor_norm'")


def pasangkan(kandidat, skor_list):
    """Pasangkan entri skor ke kandidat: kunci 'indeks' menang, lalu rentang waktu sama, lalu urutan."""
    sisa = list(range(len(kandidat)))
    hasil = {}
    for entri in skor_list:
        idx = None
        if isinstance(entri, dict) and "indeks" in entri:
            i = int(entri["indeks"])
            if 0 <= i < len(kandidat):
                idx = i
        if idx is None and isinstance(entri, dict) and "abs_start" in entri and "abs_end" in entri:
            for i in sisa:
                k = kandidat[i]
                if abs(float(k["abs_start"]) - float(entri["abs_start"])) < 0.11 and \
                   abs(float(k["abs_end"]) - float(entri["abs_end"])) < 0.11:
                    idx = i
                    break
        if idx is None and sisa:
            idx = sisa[0]
        if idx is not None:
            hasil[idx] = entri
            if idx in sisa:
                sisa.remove(idx)
    return hasil


def resolve_threshold(cli, production):
    """Hierarki ambang: CLI > production.json moment_score.min_score > bawaan. Return (nilai, sumber)."""
    if cli is not None:
        return float(cli), "cli"
    if production:
        ms = production.get("moment_score") or {}
        if ms.get("min_score") is not None:
            return float(ms["min_score"]), "production.json"
    return AMBANG_BAWAAN, "bawaan"


def tumpang_tindih(a, b):
    """Fraksi tumpang tindih terhadap durasi kandidat TERPENDEK (0..1)."""
    ov = max(0.0, min(a["abs_end"], b["abs_end"]) - max(a["abs_start"], b["abs_start"]))
    pendek = min(a["abs_end"] - a["abs_start"], b["abs_end"] - b["abs_start"])
    return ov / pendek if pendek > 0 else 0.0


def _jejak(m):
    """Penanda anggota klaster: _jejak internal (dari proses) atau ringkasan rentang."""
    return m.get("_jejak") or {"abs_start": m["abs_start"], "abs_end": m["abs_end"]}


def cluster(momen, ambang_gabung=GABUNG_TUMPANG_TINDIH):
    """Gabung momen yang tumpang tindih > ambang_gabung (berantai menurut urutan waktu).
    Klaster: rentang = gabungan; skor/alasan = anggota terbaik; sinyal = gabungan; anggota tercatat."""
    urut = sorted(momen, key=lambda m: (m["abs_start"], m["abs_end"]))
    hasil = []
    for m in urut:
        if hasil and tumpang_tindih(hasil[-1], m) > ambang_gabung:
            k = hasil[-1]
            anggota = (k.get("klaster_anggota") or [_jejak(k)]) + [_jejak(m)]
            gab = dict(k)
            gab["abs_start"] = min(k["abs_start"], m["abs_start"])
            gab["abs_end"] = max(k["abs_end"], m["abs_end"])
            if m["skor_norm"] > k["skor_norm"]:
                for kunci in ("skor_norm", "skor_total", "rubrik", "alasan"):
                    gab[kunci] = m.get(kunci)
            gab["sinyal"] = sorted(set(k.get("sinyal", [])) | set(m.get("sinyal", [])))
            gab["klaster_anggota"] = anggota
            gab["_jejak"] = _jejak(k)
            hasil[-1] = gab
        else:
            hasil.append(dict(m))
    for k in hasil:
        k.pop("_jejak", None)
        if "klaster_anggota" in k:
            k["klaster_anggota"] = [a for a in k["klaster_anggota"] if a]
    return hasil


def proses(kandidat, skor_list, ambang):
    """-> (momen_lolos_terklaster, di_bawah_ambang, tanpa_skor). Murni, tanpa I/O."""
    pasangan = pasangkan(kandidat, skor_list or [])
    lolos, bawah, tanpa = [], [], []
    for i, k in enumerate(kandidat):
        dasar = dict(k)
        dasar["_jejak"] = {"indeks_kandidat": i, "abs_start": k["abs_start"], "abs_end": k["abs_end"]}
        entri = pasangan.get(i)
        if entri is None:
            tanpa.append(dasar)
            continue
        norm, total, rubrik = skor_dari_entri(entri)
        dasar.update({"skor_norm": round(norm, 3), "skor_total": total, "rubrik": rubrik,
                      "alasan": entri.get("alasan", "")})
        (lolos if norm >= ambang else bawah).append(dasar)
    lolos = cluster(lolos)
    for m in lolos + bawah:
        m.pop("_jejak", None)
    for t in tanpa:
        t.pop("_jejak", None)
    lolos.sort(key=lambda m: -m["skor_norm"])
    bawah.sort(key=lambda m: -m["skor_norm"])
    return lolos, bawah, tanpa


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kandidat", required=True, help="kandidat.json dari vod_signals.py")
    ap.add_argument("--scores", required=True, help="scores.json: list penilaian rubrik/skor_norm per kandidat")
    ap.add_argument("--production", help="production.json (moment_score.min_score) untuk hierarki ambang")
    ap.add_argument("--min-score", type=float, help="ambang CLI (menang atas production.json dan bawaan 0,7)")
    ap.add_argument("--out", required=True, help="moments.json keluaran")
    a = ap.parse_args(argv)
    kj = json.load(open(a.kandidat, encoding="utf-8"))
    kandidat = kj["kandidat"] if isinstance(kj, dict) else kj
    skor_list = json.load(open(a.scores, encoding="utf-8"))
    if isinstance(skor_list, dict):
        skor_list = skor_list.get("skor") or skor_list.get("penilaian") or []
    production = json.load(open(a.production, encoding="utf-8")) if a.production else None
    ambang, sumber = resolve_threshold(a.min_score, production)
    try:
        lolos, bawah, tanpa = proses(kandidat, skor_list, ambang)
    except ValueError as e:
        print(f"SKOR DITOLAK: {e}", file=sys.stderr)
        return 2
    out = {"sumber": kj.get("sumber") if isinstance(kj, dict) else None,
           "parameter": {"min_score": ambang, "sumber_ambang": sumber,
                         "gabung_tumpang_tindih_di_atas": GABUNG_TUMPANG_TINDIH,
                         "rubrik": list(RUBRIK), "rubrik_maks": RUBRIK_MAKS,
                         "catatan": "skor = penyaring + pengurut; vonis akhir tetap G-STORY"},
           "momen": lolos, "di_bawah_ambang": bawah, "tanpa_skor": tanpa}
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(lolos)} momen lolos gerbang (ambang {ambang}, dari {sumber}); "
          f"{len(bawah)} di bawah ambang; {len(tanpa)} tanpa skor -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
