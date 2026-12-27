#!/usr/bin/env python3
"""shots_detect.py — pendeteksi batas shot gabungan [T] v0.16.0.

Kombinasi terbaik dari uji enam materi Cloud Girl 27 Des 2026
(references/editing-hook-cut-transisi.md §3a): PySceneDetect detect-content
(BSD-3-Clause) + ffmpeg select gt(scene,0.3). Batas yang disepakati kedua
mesin = yakin; batas sepihak ditandai `perlu_cek_visual` karena uji
menemukan false cut sepihak (whip pan, isi layar berubah) dan cut montage
cepat yang terlewat satu mesin. LeanScene (MIT) belum dijalankan: paketnya
gagal cek risiko eksekusi di mesin ini, menunggu persetujuan pemilik.
Render tetap ffmpeg frame-accurate; berkas ini hanya menghasilkan shots.json.

Pakai: shots_detect.py video.mp4 [--out shots.json] [--scenedetect PATH]
Tanpa PySceneDetect, jatuh ke ffmpeg saja dan menulis peringatan di keluaran.
"""
import argparse, json, re, shutil, subprocess, sys

TOL = 0.15  # detik; dua batas dalam jendela ini dianggap batas yang sama [T]

def ffmpeg_batas(path, ambang=0.3):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf",
                        f"select='gt(scene,{ambang})',metadata=print", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    return [round(float(x), 3) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]

def scenedetect_batas(path, exe):
    r = subprocess.run([exe, "-i", path, "detect-content", "list-scenes", "-n"],
                       capture_output=True, text=True)
    baris = [l.strip() for l in r.stdout.splitlines() if l.strip().startswith("00:")]
    out = []
    if baris:
        for tc in baris[0].split(","):
            h, mi, s = tc.split(":")
            out.append(round(int(h) * 3600 + int(mi) * 60 + float(s), 3))
    return out

def gabung(psd, ff, tol=TOL):
    """Union dua daftar batas; tiap batas ditandai sumbernya."""
    hasil = []
    for t in sorted(set(psd) | set(ff)):
        if hasil and t - hasil[-1]["detik"] <= tol:
            for s in (("scenedetect",) if t in psd else ()) + (("ffmpeg",) if t in ff else ()):
                if s not in hasil[-1]["sumber"]:
                    hasil[-1]["sumber"].append(s)
            continue
        sumber = [s for s, daftar in (("scenedetect", psd), ("ffmpeg", ff)) if t in daftar]
        hasil.append({"detik": t, "sumber": sumber})
    for h in hasil:
        h["perlu_cek_visual"] = len(h["sumber"]) == 1
    return hasil

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--out", default="shots.json")
    ap.add_argument("--scenedetect", default=shutil.which("scenedetect") or "")
    a = ap.parse_args()
    ff = ffmpeg_batas(a.video)
    peringatan = []
    if a.scenedetect:
        psd = scenedetect_batas(a.video, a.scenedetect)
    else:
        psd = []; peringatan.append("PySceneDetect tidak ditemukan; hanya ffmpeg scene 0.3, batas montage cepat dan gradual bisa terlewat")
    batas = gabung(psd, ff)
    dok = {"video": a.video, "mesin": ["ffmpeg-scene-0.3"] + (["pyscenedetect-content"] if a.scenedetect else []),
           "leanscene": "belum dijalankan, menunggu persetujuan pemilik (cek risiko eksekusi)",
           "peringatan": peringatan, "batas": batas,
           "ringkasan": {"total": len(batas), "sepakat": sum(1 for b in batas if not b["perlu_cek_visual"]),
                          "perlu_cek_visual": sum(1 for b in batas if b["perlu_cek_visual"])}}
    with open(a.out, "w") as f:
        json.dump(dok, f, indent=1)
    print(json.dumps(dok["ringkasan"]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
