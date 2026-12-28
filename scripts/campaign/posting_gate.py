#!/usr/bin/env python3
"""posting_gate.py — gerbang posting tunggal ditegakkan mesin (T4 review 29 Des 2026).

Formulir JSON per klip × per platform (templates/gerbang-posting.example.json), 8 butir
templates/posting-checklist.md. Fail-closed: butir/bukti kosong, sha256 beda, caption tidak
persis, hashtag bukan 4–5 / ada #fyp/#viral / wajib brief hilang, angka ffprobe butir 4 tidak
cocok file, kanal empat jalur belum_dinilai/tahan/skor<60 = TAHAN (exit 1).
  python3 posting_gate.py --gerbang gerbang-posting-instagram.json --video final.mp4 --caption caption.txt
"""
import argparse, hashlib, json, os, re, subprocess, sys

KANAL = ("naskah", "audio", "visual", "gabungan")
HASHTAG = re.compile(r"#[\w]+", re.UNICODE)

def _num(x): return isinstance(x, (int, float)) and not isinstance(x, bool)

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

def cek_gerbang(g, sha256=None, caption=None, probe=None):
    """-> [(status, nama, detail)] PASS|FAIL. probe = dict probe_video() file yang diunggah."""
    out = []
    def add(st, nama, det=""): out.append((st, nama, det))
    if not isinstance(g, dict):
        add("FAIL", "gerbang", "formulir gerbang hilang/rusak: DILARANG POSTING"); return out
    butir = g.get("butir") if isinstance(g.get("butir"), dict) else {}
    for i in range(1, 9):
        b = butir.get(str(i)) if isinstance(butir.get(str(i)), dict) else {}
        bukti = b.get("bukti")
        if b.get("vonis") != "lolos":
            add("FAIL", f"butir_{i}", f"vonis {b.get('vonis')!r} bukan lolos")
        elif not (isinstance(bukti, str) and len(bukti.strip()) >= 8):
            add("FAIL", f"butir_{i}", "bukti kosong/terlalu pendek: klaim tanpa bukti = DILARANG POSTING")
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
    elif cap_g != cap:
        add("FAIL", "caption", "caption tidak persis sama dengan formulir butir 1")
    else:
        tags = HASHTAG.findall(cap)
        rendah = [t.casefold() for t in tags]
        wajib = [t for t in (g.get("hashtag_wajib") or []) if isinstance(t, str)]
        miss = [t for t in wajib if t.casefold() not in rendah]
        if not 4 <= len(tags) <= 5:
            add("FAIL", "caption", f"{len(tags)} hashtag, wajib 4–5 spesifik")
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
        # Ambang bitrate per platform (T6): IG 1080x1920 bitrate tinggi; angka minimum di formulir bila ada.
        min_br = g.get("bitrate_min_kbps")
        if _num(min_br) and probe["bitrate_kbps"] < min_br:
            add("FAIL", "ffprobe", f"bitrate {probe['bitrate_kbps']} kbps < ambang {min_br:g} kbps")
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
    return out

def verdict(res):
    return "TAHAN" if any(s == "FAIL" for s, _, _ in res) else "LOLOS"

def main(argv=None):
    ap = argparse.ArgumentParser(description="Gerbang posting tunggal fail-closed (T4).")
    ap.add_argument("--gerbang", required=True); ap.add_argument("--video", required=True)
    ap.add_argument("--caption", help="berkas teks caption ATAU teks langsung")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    try: g = json.load(open(a.gerbang, encoding="utf-8"))
    except (ValueError, OSError) as e: g = None; print(f"FAIL gerbang: {e}")
    cap = None
    if a.caption is not None:
        cap = open(a.caption, encoding="utf-8").read() if os.path.isfile(a.caption) else a.caption
    sha = sha256_berkas(a.video) if os.path.isfile(a.video) else None
    probe = probe_video(a.video) if sha else None
    res = cek_gerbang(g, sha, cap, probe)
    for s, n, d in res: print(f"{s:4} {n}" + (f": {d}" if d else ""))
    v = verdict(res); print(f"VONIS GERBANG: {v}" + ("" if v == "LOLOS" else " — DILARANG POSTING"))
    if a.out:
        json.dump({"vonis": v, "hasil": [{"status": s, "cek": n, "detail": d} for s, n, d in res]},
                  open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0 if v == "LOLOS" else 1

if __name__ == "__main__":
    sys.exit(main())
