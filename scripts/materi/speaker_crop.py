#!/usr/bin/env python3
"""speaker_crop.py — rencana crop potret mengikuti penutur (v0.10.0).

Sadur KONSEP dari AutoClip (repo-map #23): rantai deteksi wajah -> pelacakan ->
penghalusan jendela crop -> render. DITULIS ULANG mandiri; model YuNet diambil
dari rumah kanonisnya opencv_zoo (repo-map #03), BUKAN dari AutoClip.
Melengkapi rantai yang sudah direncanakan di repo-map: #03 (YuNet lewat
cv2.FaceDetectorYN) + #12 (smoothing; di sini moving-average — alternatif yang
sudah tercatat di #12; Norfair hanya bila terpasang bersih di produksi nyata).

Lingkup v1 (dari rencana sadur): SATU penutur dominan per jendela (wajah terluas).
Dialog multi-penutur dengan logika pergantian penutur = di luar lingkup v1.
Deteksi berjalan pada frame CONTOH (fps sampel rendah), bukan setiap frame.

Antarmuka detektor bisa diganti:
  - YuNetDetector   : cv2.FaceDetectorYN + model .onnx (impor cv2 malas; butuh venv).
  - ScriptedDetector: deteksi yang sudah dihitung di tempat lain / anotasi manual
                      (berkas JSON) — juga dipakai uji tanpa cv2.

Keluaran (JSON): rencana crop per segmen waktu dalam format yang langsung bisa
disalin ke segmen clip render.py (mode "crop": x boleh {"from","to"} = pan linear):
  {"sumber": ..., "ukuran_sumber": [W, H], "target": "9:16",
   "segmen": [{"start": t0, "end": t1,
               "crop": {"x": {"from": x0, "to": x1}, "y": y, "w": cw, "h": ch},
               "pusat_muka": [cx, cy]}],
   "sampel": [{"t": ..., "pusat": [cx, cy] | null, "crop_x": ...}],
   "statistik": {"rasio_frame_berwajah": ..., "lompatan_maks_px": ..., "lompatan_maks_px_mentah": ...},
   "parameter": {...}}
Integrasi render.py = menyalin "crop" segmen ini ke segmen clip project.json;
render.py sendiri TIDAK diubah oleh modul ini.

CLI:
  python3 speaker_crop.py --detections det.json --out plan.json
      det.json = {"lebar": W, "tinggi": H, "sampel": [{"t": 0.0, "wajah": [{"x":..,"y":..,"w":..,"h":..,"skor":..}]}]}
  python3 speaker_crop.py --video sumber.mp4 --model models/face_detection_yunet_2023mar.onnx --out plan.json [--fps-sampel 2]
"""
import argparse, json, os, subprocess, sys, tempfile

TARGET_W, TARGET_H = 9, 16
JENDELA_HALUS = 5          # sampel untuk moving-average pusat wajah
TAHAN_HILANG = 3           # sampel tanpa wajah yang masih ditahan (pakai pusat terakhir)
LOMPAT_BELAH = 0.40        # belah segmen bila pusat halus bergeser > 40% lebar crop antar sampel


# ---------------------------------------------------------------- detektor
class YuNetDetector:
    """Detektor wajah YuNet lewat cv2.FaceDetectorYN (cv2 diimpor malas)."""

    def __init__(self, model, score_threshold=0.9, nms_threshold=0.3, top_k=5000):
        import cv2
        self._cv2 = cv2
        if not os.path.exists(model):
            raise FileNotFoundError("model YuNet tidak ada: " + model + " (unduh dari opencv_zoo, repo-map #03)")
        self._det = cv2.FaceDetectorYN.create(model, "", (320, 320),
                                              float(score_threshold), float(nms_threshold), int(top_k))

    def detect(self, frame):
        """frame = citra BGR (numpy). Return [{x,y,w,h,skor}] koordinat piksel."""
        h, w = frame.shape[:2]
        self._det.setInputSize((w, h))
        _, faces = self._det.detect(frame)
        out = []
        for f in (faces if faces is not None else []):
            out.append({"x": float(f[0]), "y": float(f[1]), "w": float(f[2]), "h": float(f[3]),
                        "skor": float(f[-1])})
        return out


class ScriptedDetector:
    """Detektor dari data terskrip: {indeks_sampel: [wajah, ...]}. Untuk uji & anotasi luar."""

    def __init__(self, per_sampel):
        self._data = per_sampel

    def detect(self, frame):
        return list(self._data.get(frame, []))


# ---------------------------------------------------------------- inti (murni)
def wajah_dominan(wajah):
    """Wajah terluas (lingkup v1: satu penutur dominan). None bila kosong."""
    if not wajah:
        return None
    return max(wajah, key=lambda f: f["w"] * f["h"])


def pusat(f):
    return (f["x"] + f["w"] / 2.0, f["y"] + f["h"] / 2.0)


def haluskan(sampel_pusat, jendela=JENDELA_HALUS, tahan=TAHAN_HILANG):
    """sampel_pusat = [(cx, cy) | None] -> pusat halus per sampel (moving-average;
    None ditahan dari pusat terakhir maks `tahan` sampel, sesudah itu tetap None)."""
    out, hilang = [], 0
    for i, p in enumerate(sampel_pusat):
        if p is None:
            hilang += 1
            out.append(out[-1] if (out and hilang <= tahan) else None)
            continue
        hilang = 0
        lo = max(0, i - jendela + 1)
        pts = [q for q in sampel_pusat[lo:i + 1] if q is not None]
        out.append((sum(q[0] for q in pts) / len(pts), sum(q[1] for q in pts) / len(pts)))
    return out


def ukuran_crop(W, H, tw=TARGET_W, th=TARGET_H):
    """Jendela crop terbesar berasio tw:th di dalam frame W x H."""
    if W * th > H * tw:      # sumber lebih lebar dari target -> tinggi penuh
        return int(round(H * tw / th)), int(H)
    return int(W), int(round(W * th / tw))


def posisi_crop(cx, cy, W, H, cw, ch):
    """Sudut kiri-atas jendela crop agar berpusat di (cx, cy), dijepit ke dalam frame."""
    x = min(max(cx - cw / 2.0, 0.0), max(W - cw, 0))
    y = min(max(cy - ch / 2.0, 0.0), max(H - ch, 0))
    return int(round(x)), int(round(y))


def bangun_rencana(sampel, W, H, jendela=JENDELA_HALUS, tahan=TAHAN_HILANG):
    """sampel = [{"t": detik, "wajah": [...]}] -> (segmen, baris_sampel, statistik). Murni."""
    mentah = []
    for s in sampel:
        d = wajah_dominan(s.get("wajah") or [])
        mentah.append(pusat(d) if d else None)
    halus = haluskan(mentah, jendela, tahan)
    cw, ch = ukuran_crop(W, H)
    baris, lompat_mentah, lompat_halus = [], 0.0, 0.0
    prev_m = prev_h = None
    for s, pm, ph in zip(sampel, mentah, halus):
        if pm is not None and prev_m is not None:
            lompat_mentah = max(lompat_mentah, abs(pm[0] - prev_m[0]))
        if ph is not None and prev_h is not None:
            lompat_halus = max(lompat_halus, abs(ph[0] - prev_h[0]))
        if pm is not None:
            prev_m = pm
        if ph is not None:
            prev_h = ph
        if ph:
            cx, cy = posisi_crop(ph[0], ph[1], W, H, cw, ch)
        else:
            cx = cy = None
        baris.append({"t": s["t"], "pusat": list(ph) if ph else None, "crop_x": cx, "crop_y": cy})
    # segmen: belah bila tanpa pusat, atau pusat halus melompat > LOMPAT_BELAH * cw
    segmen, cur = [], None
    for i, b in enumerate(baris):
        t = b["t"]
        t_end = sampel[i + 1]["t"] if i + 1 < len(sampel) else t
        if b["pusat"] is None:
            if cur:
                segmen.append(cur)
                cur = None
            continue
        if cur and abs(b["crop_x"] - cur["_x_akhir"]) > LOMPAT_BELAH * cw:
            segmen.append(cur)
            cur = None
        if cur is None:
            cur = {"start": t, "end": t_end, "_x_awal": b["crop_x"], "_x_akhir": b["crop_x"],
                   "_y": b["crop_y"], "_pusat": b["pusat"]}
        else:
            cur["end"] = t_end
            cur["_x_akhir"] = b["crop_x"]
    if cur:
        segmen.append(cur)
    out_seg = []
    for sgm in segmen:
        out_seg.append({"start": sgm["start"], "end": sgm["end"],
                        "crop": {"x": {"from": sgm["_x_awal"], "to": sgm["_x_akhir"]},
                                 "y": sgm["_y"], "w": cw, "h": ch},
                        "pusat_muka": [round(v, 1) for v in sgm["_pusat"]]})
    n_berwajah = sum(1 for p in mentah if p is not None)
    stat = {"rasio_frame_berwajah": round(n_berwajah / len(sampel), 3) if sampel else 0.0,
            "lompatan_maks_px": round(lompat_halus, 1), "lompatan_maks_px_mentah": round(lompat_mentah, 1)}
    return out_seg, baris, stat


# ---------------------------------------------------------------- jalur video
def sampel_dari_video(video, model, fps_sampel, tmp):
    """Ekstrak frame contoh dengan ffmpeg, deteksi YuNet per frame. Return (sampel, W, H)."""
    import cv2
    det = YuNetDetector(model)
    outdir = os.path.join(tmp, "frames")
    os.makedirs(outdir, exist_ok=True)
    p = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video,
                        "-vf", "fps=" + str(fps_sampel), os.path.join(outdir, "f%05d.jpg")],
                       capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError("ekstraksi frame gagal: " + p.stderr[-300:])
    berkas = sorted(f for f in os.listdir(outdir) if f.endswith(".jpg"))
    if not berkas:
        raise RuntimeError("tidak ada frame terekstrak")
    sampel, W, H = [], None, None
    for i, f in enumerate(berkas):
        img = cv2.imread(os.path.join(outdir, f))
        if img is None:
            continue
        H, W = img.shape[:2]
        sampel.append({"t": round(i / fps_sampel, 3), "wajah": det.detect(img)})
    return sampel, W, H


def _reexec_venv():
    try:
        import cv2  # noqa
        return
    except Exception:
        pass
    for venv in (os.path.expanduser(os.environ.get("CLIPPER_VENV", "~/venv-clipper")),
                 os.path.expanduser("~/workspace/tools/cutengines")):
        py = os.path.join(venv, "bin", "python")
        if not os.environ.get("SPEAKER_CROP_REEXEC") and os.path.exists(py) and os.path.realpath(venv) != os.path.realpath(sys.prefix):
            os.environ["SPEAKER_CROP_REEXEC"] = "1"
            os.execv(py, [py, os.path.abspath(__file__)] + sys.argv[1:])
    print("GAGAL: cv2 tidak ada dan venv ~/venv-clipper tidak ditemukan; pasang opencv-python-headless di venv itu", file=sys.stderr)
    sys.exit(2)

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--detections", help="JSON deteksi terskrip {lebar, tinggi, sampel:[{t, wajah:[...]}]}")
    ap.add_argument("--video", help="video sumber (butuh --model dan cv2 di venv)")
    ap.add_argument("--model", help="model YuNet .onnx dari opencv_zoo")
    ap.add_argument("--fps-sampel", type=float, default=2.0)
    ap.add_argument("--jendela", type=int, default=JENDELA_HALUS)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    if a.video:
        _reexec_venv()
        if not os.path.isfile(a.video):
            print(f"GAGAL: video tidak ada: {a.video}", file=sys.stderr); return 2
        if not a.model:
            a.model = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "models", "face_detection_yunet_2023mar.onnx")
        elif not os.path.isfile(a.model):
            alt = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), a.model)
            if os.path.isfile(alt): a.model = alt
    if a.detections:
        d = json.load(open(a.detections, encoding="utf-8"))
        sampel, W, H = d["sampel"], int(d["lebar"]), int(d["tinggi"])
        sumber = a.detections
    elif a.video:
        with tempfile.TemporaryDirectory(prefix="sc_") as tmp:
            sampel, W, H = sampel_dari_video(a.video, a.model, a.fps_sampel, tmp)
        sumber = a.video
    else:
        print("butuh --detections, atau --video [--model]", file=sys.stderr)
        return 2
    segmen, baris, stat = bangun_rencana(sampel, W, H, a.jendela)
    out = {"sumber": sumber, "ukuran_sumber": [W, H], "target": str(TARGET_W) + ":" + str(TARGET_H),
           "segmen": segmen, "sampel": baris, "statistik": stat,
           "parameter": {"jendela_halus": a.jendela, "tahan_hilang": TAHAN_HILANG,
                         "lompat_belah": LOMPAT_BELAH, "fps_sampel": a.fps_sampel if a.video else None,
                         "catatan": "v1: satu penutur dominan (wajah terluas); crop segmen siap disalin ke render.py mode crop"}}
    json.dump(out, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(str(len(segmen)) + " segmen crop dari " + str(len(sampel)) + " sampel; wajah pada "
          + format(stat["rasio_frame_berwajah"], ".0%") + " frame; lompatan maks "
          + str(stat["lompatan_maks_px"]) + " px (mentah " + str(stat["lompatan_maks_px_mentah"]) + ") -> " + a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
