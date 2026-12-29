#!/usr/bin/env python3
"""posting_gate.py — gerbang posting tunggal ditegakkan mesin (T4 review 29 Des 2026).

Formulir JSON per klip × per platform (templates/gerbang-posting.example.json), 8 butir
templates/posting-checklist.md. Fail-closed: butir/bukti kosong, sha256 beda, caption tidak
persis, hashtag bukan 4–5 / ada #fyp/#viral / wajib brief hilang, angka ffprobe butir 4 tidak
cocok file, kanal empat jalur belum_dinilai/tahan/skor<60 = TAHAN (exit 1).
N2 lanjutan 29 Des: formulir tidak menilai dirinya sendiri — bukti butir wajib angka/detik/
kutipan (klaim "sudah dicek" ditolak), vektor+skor kanal dicocokkan ke kanal_lengkap/
kanal_gagal PASS di laporan QC (--qc), hashtag wajib juga dari berkas aturan (--rules:
caption_must + text_must berawalan #; hashtag_jumlah_brief mengalahkan hitungan 4–5),
ambang bitrate minimum per platform di kode (formulir hanya boleh menaikkan), dan
platform formulir wajib ada serta sama dengan --platform.
v0.34.3 (IG kelupaan 29 Des 2026, delegasi hanya TikTok): formulir wajib memuat
platform_demand_brief = SEMUA platform yang dituntut brief untuk klip itu (TikTok ya
TikTok, Instagram ya IG); demand tidak boleh menyusut dari platforms berkas aturan.
Batch hanya boleh ditutup sesudah --kelengkapan membuktikan satu formulir per platform
demand (tidak ada yang hilang, tidak ganda, sha+demand sama antar formulir).
  python3 posting_gate.py --gerbang gerbang-posting-instagram.json --video final.mp4 \\
      --caption caption.txt --platform instagram --qc qc_report.json --rules campaign-rules.json
"""
import argparse, hashlib, json, os, re, subprocess, sys
from papan import normal_platform, PLATFORM_POSTING  # v0.34.2: satu normalisasi platform bersama

KANAL = ("naskah", "audio", "visual", "gabungan")
HASHTAG = re.compile(r"#[\w]+", re.UNICODE)
BITRATE_MIN_KBPS = {"instagram": 6000}  # [T] T6/N2; Langkah 4 uji unggah nyata tertunda, angka belum dikunci hasil Reel

def _num(x): return isinstance(x, (int, float)) and not isinstance(x, bool)

# Bukti sah (N2 butir 1, dipakai juga ack manual Langkah 7): wajib detik, angka
# dengan satuan, kutipan teks, atau URL https. Frasa klaim saja tidak cukup.
_BUKTI_POLOS = (
    r"https://\S+",
    r"[\"“][^\"”]{2,}[\"”]",
    r"\b\d{1,2}:\d{2}(?::\d{2})?\b",
    r"\d+(?:[.,]\d+)?\s*(?:(?:dtk|detik|frame|fps|kbps|mbps|px|views?|kata|butir|skor|menit|jam)\b|%)",  # v0.34.2: % tanpa \b (\b sesudah % tak pernah cocok di akhir teks/sebelum spasi)
    r"\b(?:frame|detik|dtk|skor\w*|butir)\s*\d+(?:[.,]\d+)?",
    r"\d+\s*[x×]\s*\d+",
    r"\d+\s*(?:/|dari)\s*\d+",
)
BUKTI_SAH_RE = re.compile("|".join(_BUKTI_POLOS), re.IGNORECASE)

def bukti_sah(bukti):
    """True bila bukti memuat angka/detik/kutipan/URL, bukan hanya klaim.
    BATAS (v0.34.2): ini cek BENTUK, bukan kebenaran. "ok 3 detik" atau "sudah dicek 0:03" lolos
    karena memuat angka bersatuan/detik; mesin tidak bisa tahu angkanya benar. Daftar frasa terlarang
    sengaja tidak ditambah (mudah diakali dan menolak bukti sah). Kebenaran bukti = tanggung jawab
    pengisi + G-HUMAN."""
    return isinstance(bukti, str) and len(bukti.strip()) >= 8 and bool(BUKTI_SAH_RE.search(bukti))

def probe_video(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height,r_frame_rate,bit_rate:format=bit_rate",
                        "-of", "json", path], capture_output=True, text=True, timeout=60)
    d = json.loads(p.stdout); st = (d.get("streams") or [{}])[0]
    fps = st.get("r_frame_rate", "0/1")
    try:
        a, b = fps.split("/"); fps = float(a) / float(b) if float(b) else 0.0
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    br = st.get("bit_rate") or (d.get("format") or {}).get("bit_rate")
    return {"lebar": st.get("width"), "tinggi": st.get("height"), "fps": round(fps, 3),
            "bitrate_kbps": round(int(br) / 1000) if br else None}

def sha256_berkas(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def _jumlah_hashtag_sah(rules):
    """(min, maks) hashtag dari hashtag_jumlah_brief aturan, atau (4, 5) bawaan.
    Bentuk sah: angka bulat (persis), [min, maks], atau {"min":..,"maks":..}. Salah bentuk -> None."""
    v = (rules or {}).get("hashtag_jumlah_brief")
    if v is None:
        return 4, 5
    if isinstance(v, int) and not isinstance(v, bool) and v >= 0:
        return v, v
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, int) and not isinstance(x, bool) for x in v) \
            and 0 <= v[0] <= v[1]:
        return v[0], v[1]
    if isinstance(v, dict) and isinstance(v.get("min"), int) and isinstance(v.get("maks"), int) \
            and 0 <= v["min"] <= v["maks"]:
        return v["min"], v["maks"]
    return None

def _cek_kanal_qc(g, qc, qc_dikecualikan, add):
    """Vektor+skor kanal formulir harus sama dengan laporan QC (N2 butir 2)."""
    if qc is None:
        if not qc_dikecualikan:
            add("FAIL", "kanal_qc", "laporan QC tidak diberikan: vektor kanal formulir tidak bisa dicocokkan (beri --qc qc_report.json)")
        return
    cek = qc.get("cek") if isinstance(qc, dict) else None
    entri = {c.get("id"): c for c in cek if isinstance(c, dict)} if isinstance(cek, list) else {}
    buruk = [f"{cid}={entri[cid].get('status')}" if cid in entri else f"{cid} tidak ada"
             for cid in ("kanal_lengkap", "kanal_gagal")
             if (entri.get(cid) or {}).get("status") != "PASS"]
    if buruk:
        add("FAIL", "kanal_qc", "cek kanal laporan QC belum PASS: " + ", ".join(buruk) + " (ulangi qc_all sampai empat jalur dinilai)")
        return
    bukti = (entri["kanal_lengkap"].get("bukti") or {})
    vektor, skor_qc = bukti.get("vektor"), bukti.get("skor_kanal")
    if not isinstance(vektor, dict) or not isinstance(skor_qc, dict):
        add("FAIL", "kanal_qc", "laporan QC tanpa vektor/skor kanal (versi lama): ulangi qc_all pada file final")
        return
    kanal = g.get("kanal") if isinstance(g.get("kanal"), dict) else {}
    beda = []
    for nama in KANAL:
        e = kanal.get(nama) if isinstance(kanal.get(nama), dict) else {}
        if e.get("vonis") != vektor.get(nama):
            beda.append(f"{nama} vonis formulir {e.get('vonis')!r} != QC {vektor.get(nama)!r}")
        sf, sq = e.get("skor"), skor_qc.get(nama)
        if _num(sf) or _num(sq):
            if not (_num(sf) and _num(sq) and sf == sq):
                beda.append(f"{nama} skor formulir {sf!r} != QC {sq!r}")
    if beda:
        add("FAIL", "kanal_qc", "kanal formulir beda dari laporan QC: " + "; ".join(beda))
    else:
        add("PASS", "kanal_qc", "vektor+skor kanal cocok laporan QC (kanal_lengkap/kanal_gagal PASS)")

def _demand_platform(g):
    """Set platform demand brief ternormalkan, atau None bila field hilang/salah bentuk."""
    v = g.get("platform_demand_brief") if isinstance(g, dict) else None
    if not isinstance(v, list) or not v:
        return None
    out = set()
    for x in v:
        n, _ = normal_platform(x)
        if n is None:
            return None
        out.add(n)
    return out

def cek_kelengkapan_platform(formulir):
    """Penutup batch per klip: satu formulir per platform demand brief, tidak kurang/lebih.
    Semua formulir wajib sha video sama dan demand sama. -> [(status, nama, detail)]"""
    out = []
    def add(st, nama, det=""): out.append((st, nama, det))
    if not isinstance(formulir, list) or not formulir or not all(isinstance(g, dict) for g in formulir):
        add("FAIL", "kelengkapan_platform", "daftar formulir kosong/rusak: batch belum bisa ditutup"); return out
    demands = [_demand_platform(g) for g in formulir]
    if any(d is None for d in demands):
        add("FAIL", "kelengkapan_platform", "ada formulir tanpa platform_demand_brief sah"); return out
    if len({frozenset(d) for d in demands}) != 1:
        add("FAIL", "kelengkapan_platform", "platform_demand_brief beda antar formulir: " +
            "; ".join(",".join(sorted(d)) for d in demands)); return out
    demand = demands[0]
    shas = {g.get("video_sha256") for g in formulir}
    if len(shas) != 1 or None in shas or "" in shas:
        add("FAIL", "kelengkapan_platform", "video_sha256 beda/hilang antar formulir (bukan satu klip)"); return out
    plats = [normal_platform(g.get("platform"))[0] for g in formulir]
    if None in plats:
        add("FAIL", "kelengkapan_platform", "ada formulir tanpa platform"); return out
    ganda = sorted({x for x in plats if plats.count(x) > 1})
    hilang = sorted(demand - set(plats)); lebih = sorted(set(plats) - demand)
    if ganda:
        add("FAIL", "kelengkapan_platform", "formulir ganda platform: " + ", ".join(ganda))
    if hilang:
        add("FAIL", "kelengkapan_platform", "platform demand brief belum ada formulirnya: " + ", ".join(hilang) +
            " — batch BELUM selesai, jangan lapor terposting penuh")
    if lebih:
        add("FAIL", "kelengkapan_platform", "formulir platform di luar demand brief: " + ", ".join(lebih))
    if not (ganda or hilang or lebih):
        add("PASS", "kelengkapan_platform",
            f"{len(plats)}/{len(demand)} platform demand lengkap: " + ", ".join(sorted(demand)))
    return out

def cek_gerbang(g, sha256=None, caption=None, probe=None, qc=None, platform=None, rules=None,
                qc_dikecualikan=False):
    """-> [(status, nama, detail)] PASS|FAIL|WARN (WARN tidak menahan; v0.34.2: platform tak dikenal). probe = dict probe_video() file yang diunggah.
    qc = laporan qc_all; platform = platform tujuan; rules = berkas aturan campaign."""
    out = []
    def add(st, nama, det=""): out.append((st, nama, det))
    if not isinstance(g, dict):
        add("FAIL", "gerbang", "formulir gerbang hilang/rusak: DILARANG POSTING"); return out
    plat_form, form_dikenal = normal_platform(g.get("platform"))
    plat_tuju, tuju_dikenal = normal_platform(platform)
    if plat_form is None:
        add("FAIL", "platform", "platform formulir wajib ada")
    elif plat_tuju and plat_form != plat_tuju:
        add("FAIL", "platform", f"formulir untuk {g.get('platform')!r} ({plat_form}) dipakai untuk {platform!r} ({plat_tuju})")
    else:
        add("PASS", "platform", plat_form)
    plat_efektif = plat_tuju or plat_form
    if plat_efektif and not (tuju_dikenal if plat_tuju else form_dikenal):
        # v0.34.2: platform di luar daftar tidak punya ambang bitrate bawaan; tandai, jangan diam.
        add("WARN", "platform_dikenal", f"platform {plat_efektif!r} tidak dikenal ({', '.join(PLATFORM_POSTING)}): ambang bitrate platform tidak berlaku, cek manual")
    demand = _demand_platform(g)
    if demand is None:
        add("FAIL", "platform_demand_brief",
            "wajib daftar semua platform demand brief klip ini (mis. [\"tiktok\", \"instagram\"]); tanpa itu platform bisa kelupaan")
    elif plat_form and plat_form not in demand:
        add("FAIL", "platform_demand_brief", f"platform formulir {plat_form} tidak ada di demand {sorted(demand)}")
    else:
        aturan = (rules or {}).get("platforms") if isinstance(rules, dict) else None
        if isinstance(aturan, list) and aturan:
            set_aturan = {normal_platform(x)[0] for x in aturan} - {None}
            if set_aturan and set_aturan != demand:
                add("FAIL", "platform_demand_brief",
                    f"demand formulir {sorted(demand)} != platforms aturan {sorted(set_aturan)} (demand tidak boleh menyusut)")
            else:
                add("PASS", "platform_demand_brief", ", ".join(sorted(demand)) + " cocok platforms aturan")
        else:
            add("PASS", "platform_demand_brief", ", ".join(sorted(demand)))
    butir = g.get("butir") if isinstance(g.get("butir"), dict) else {}
    for i in range(1, 9):
        b = butir.get(str(i)) if isinstance(butir.get(str(i)), dict) else {}
        bukti = b.get("bukti")
        if b.get("vonis") != "lolos":
            add("FAIL", f"butir_{i}", f"vonis {b.get('vonis')!r} bukan lolos")
        elif not bukti_sah(bukti):
            add("FAIL", f"butir_{i}", "bukti wajib memuat angka/detik/kutipan (klaim 'sudah dicek'/'sesuai brief'/'ok'/'aman'/'beres' tanpa itu = DILARANG POSTING)")
        else:
            add("PASS", f"butir_{i}", bukti.strip()[:80])
    if not g.get("video_sha256") or not sha256:
        add("FAIL", "video_sha256", "sha256 formulir/file tidak ada")
    elif g["video_sha256"] != sha256:
        add("FAIL", "video_sha256", "formulir milik file lain")
    else:
        add("PASS", "video_sha256", sha256[:12] + "… cocok")
    cap_g, cap = g.get("caption"), caption
    if not isinstance(cap_g, str) or cap is None:
        add("FAIL", "caption", "caption formulir/file caption tidak ada")
    elif cap_g.rstrip("\n") != cap.rstrip("\n"):  # N4: baris baru akhir berkas bukan beda; spasi/karakter lain tetap persis
        add("FAIL", "caption", "caption tidak persis sama dengan formulir butir 1")
    else:
        tags = HASHTAG.findall(cap)
        rendah = [t.casefold() for t in tags]
        wajib = [t for t in (g.get("hashtag_wajib") or []) if isinstance(t, str) and t.startswith("#")]
        if isinstance(rules, dict):  # N2 butir 3: hashtag wajib dari aturan, bukan hanya formulir
            for kunci in ("caption_must", "text_must", "must_text"):
                wajib += [t for t in (rules.get(kunci) or []) if isinstance(t, str) and t.startswith("#")]
        wajib = list({t.casefold(): t for t in wajib}.values())
        miss = [t for t in wajib if t.casefold() not in rendah]
        rentang = _jumlah_hashtag_sah(rules)
        if rentang is None:
            add("FAIL", "caption", "hashtag_jumlah_brief di berkas aturan tidak sah (angka, [min,maks], atau {min,maks})")
        elif not rentang[0] <= len(tags) <= rentang[1]:
            add("FAIL", "caption", f"{len(tags)} hashtag, wajib {rentang[0]}–{rentang[1]} spesifik"
                + (" (hashtag_jumlah_brief)" if rentang != (4, 5) else ""))
        elif "#fyp" in rendah or "#viral" in rendah:
            add("FAIL", "caption", "#fyp/#viral dilarang acuan engagement")
        elif miss:
            add("FAIL", "caption", "hashtag wajib brief hilang: " + ", ".join(miss))
        else:
            add("PASS", "caption", f"persis, {len(tags)} hashtag, wajib brief ada")
    fp = g.get("ffprobe") if isinstance(g.get("ffprobe"), dict) else {}
    if not all(_num(fp.get(k)) for k in ("lebar", "tinggi", "fps", "bitrate_kbps")):
        add("FAIL", "ffprobe", "butir 4 wajib angka lebar/tinggi/fps/bitrate_kbps")
    elif not isinstance(probe, dict):
        add("FAIL", "ffprobe", "probe file tidak diberikan")
    elif (fp["lebar"] != probe.get("lebar") or fp["tinggi"] != probe.get("tinggi")
          or abs(fp["fps"] - (probe.get("fps") or 0)) > 0.1
          or abs(fp["bitrate_kbps"] - (probe.get("bitrate_kbps") or 0)) > max(50, 0.05 * fp["bitrate_kbps"])):
        add("FAIL", "ffprobe", f"angka formulir {fp} tidak cocok file {probe}")
    else:
        # N2 butir 4: ambang bitrate per platform di kode; formulir hanya boleh menaikkan.
        min_form = g.get("bitrate_min_kbps")
        if min_form is not None and not _num(min_form):
            add("FAIL", "ffprobe", f"bitrate_min_kbps formulir {min_form!r} tidak sah")
        else:
            min_br = max(BITRATE_MIN_KBPS.get(plat_efektif, 0), min_form or 0)
            if min_br and (probe.get("bitrate_kbps") or 0) < min_br:
                add("FAIL", "ffprobe", f"bitrate {probe.get('bitrate_kbps')} kbps < ambang {min_br:g} kbps ({plat_efektif})")
            else:
                add("PASS", "ffprobe", f"{probe['lebar']}x{probe['tinggi']} {probe['fps']:g}fps {probe['bitrate_kbps']} kbps cocok")
    kanal = g.get("kanal") if isinstance(g.get("kanal"), dict) else {}
    for nama in KANAL:
        e = kanal.get(nama) if isinstance(kanal.get(nama), dict) else {}
        v, skor = e.get("vonis"), e.get("skor")
        if v == "tidak_berlaku" and isinstance(e.get("tidak_berlaku_alasan"), str) and e["tidak_berlaku_alasan"].strip():
            add("PASS", f"kanal_{nama}", "tidak_berlaku beralasan")
        elif v != "lolos":
            add("FAIL", f"kanal_{nama}", f"vonis {v!r}: belum_dinilai/tahan = TAHAN")
        elif not _num(skor) or skor < 60:
            add("FAIL", f"kanal_{nama}", f"skor {skor!r} < 60")
        else:
            add("PASS", f"kanal_{nama}", f"lolos {skor:g}")
    _cek_kanal_qc(g, qc, qc_dikecualikan, add)
    return out

def verdict(res):
    return "TAHAN" if any(s == "FAIL" for s, _, _ in res) else "LOLOS"

def main(argv=None):
    ap = argparse.ArgumentParser(description="Gerbang posting tunggal fail-closed (T4/N2).")
    ap.add_argument("--gerbang"); ap.add_argument("--video")
    ap.add_argument("--kelengkapan", nargs="+", metavar="FORMULIR",
                    help="mode penutup batch: semua gerbang-posting-<platform>.json satu klip; exit 0 hanya bila tiap platform demand brief ada tepat satu formulir")
    ap.add_argument("--caption", help="berkas teks caption ATAU teks langsung")
    ap.add_argument("--platform", help="platform tujuan; wajib sama dengan platform formulir")
    ap.add_argument("--qc", help="qc_report.json dari qc_all; vektor+skor kanal dicocokkan ke formulir")
    ap.add_argument("--rules", help="campaign-rules.json; hashtag wajib + hashtag_jumlah_brief dari aturan")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.kelengkapan:
        formulir = []
        for path in a.kelengkapan:
            try: formulir.append(json.load(open(path, encoding="utf-8")))
            except (ValueError, OSError) as e: formulir.append(None); print(f"FAIL kelengkapan_platform: {path}: {e}")
        res = cek_kelengkapan_platform(formulir)
        for s, n, d in res: print(f"{s:4} {n}" + (f": {d}" if d else ""))
        v = verdict(res); print(f"VONIS KELENGKAPAN PLATFORM: {v}" + ("" if v == "LOLOS" else " — batch BELUM selesai"))
        return 0 if v == "LOLOS" else 1
    if not a.gerbang or not a.video:
        ap.error("--gerbang dan --video wajib (atau pakai --kelengkapan)")
    try: g = json.load(open(a.gerbang, encoding="utf-8"))
    except (ValueError, OSError) as e: g = None; print(f"FAIL gerbang: {e}")
    cap = None
    if a.caption is not None:
        cap = open(a.caption, encoding="utf-8").read() if os.path.isfile(a.caption) else a.caption
    sha = sha256_berkas(a.video) if os.path.isfile(a.video) else None
    probe = probe_video(a.video) if sha else None
    qc = rules = None
    if a.qc:
        try: qc = json.load(open(a.qc, encoding="utf-8"))
        except (ValueError, OSError): qc = {}
    if a.rules:
        try: rules = json.load(open(a.rules, encoding="utf-8"))
        except (ValueError, OSError): rules = {}
    res = cek_gerbang(g, sha, cap, probe, qc=qc, platform=a.platform, rules=rules)
    for s, n, d in res: print(f"{s:4} {n}" + (f": {d}" if d else ""))
    v = verdict(res); print(f"VONIS GERBANG: {v}" + ("" if v == "LOLOS" else " — DILARANG POSTING"))
    if a.out:
        json.dump({"vonis": v, "hasil": [{"status": s, "cek": n, "detail": d} for s, n, d in res]},
                  open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0 if v == "LOLOS" else 1

if __name__ == "__main__":
    sys.exit(main())
