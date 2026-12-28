#!/usr/bin/env python3
"""shots_detect.py — pendeteksi batas shot tiga engine [T] v0.17.0.

Kombinasi dari uji enam materi Cloud Girl 27 Des 2026
(references/editing-hook-cut-transisi.md §3a): LeanScene (MIT) pendeteksi
utama lewat backend ONNX bobot resmi, PySceneDetect detect-adaptive
(BSD-3-Clause) pelengkap wajib union, ffmpeg select gt(scene,0.3) pemeriksa
silang. Tiap batas ditandai `sumber` per engine dan `jenis` (cut/gradual
dari LeanScene); batas sepihak `perlu_cek_visual` karena uji menemukan cut
asli solo dan false cut solo di semua engine. Render tetap ffmpeg
frame-accurate; berkas ini hanya menghasilkan shots.json.

Pasang persisten di mesin ini (venv di luar repo):
  python3 -m venv ~/workspace/tools/cutengines
  ~/workspace/tools/cutengines/bin/pip install --no-deps leanscene==0.2.0 onnxruntime
  ~/workspace/tools/cutengines/bin/pip install scenedetect
Torch tidak dipasang: paket leanscene mengimpor torch di level modul walau
backend CPU-nya ONNX, jadi torch di-stub minimal hanya untuk import di
bawah; inferensi sungguhan jalan di onnxruntime dengan bobot resmi paket.
Bila engine tidak tersedia di python yang menjalankan, skrip mencoba
re-exec ke venv itu; bila tetap gagal, fallback berjenjang dengan
peringatan jujur di keluaran: LeanScene+adaptive+ffmpeg -> adaptive+ffmpeg
-> ffmpeg saja.

Pakai: shots_detect.py video.mp4 [--out shots.json] [--tanpa-leanscene]
"""
import argparse, json, os, re, shutil, subprocess, sys

TOL = 0.15  # detik; dua batas dalam jendela ini dianggap batas yang sama [T]
VENV = os.path.expanduser(os.environ.get("CLIPPER_CUT_VENV", "~/workspace/tools/cutengines"))

def _stub_torch():
    """Stub torch minimal hanya agar import leanscene lewat; backend ONNX
    tidak memakainya. Backend torch sengaja meledak bila benar-benar dipakai."""
    import types, functools
    if "torch" in sys.modules:
        return
    torch = types.ModuleType("torch")
    class _Device:
        def __init__(self, t="cpu"): self.type = str(t).split(":")[0]
    torch.device = _Device
    torch.cuda = types.SimpleNamespace(is_available=lambda: False)
    def _inference_mode():
        def deco(fn):
            @functools.wraps(fn)
            def wrap(*a, **k): return fn(*a, **k)
            return wrap
        return deco
    torch.inference_mode = _inference_mode
    def _ledak(*a, **k):
        raise RuntimeError("torch stub: backend torch tidak tersedia, pakai ONNX")
    torch.load = torch.from_numpy = torch.cat = _ledak
    nn = types.ModuleType("torch.nn")
    class _Module:
        def __init__(self, *a, **k): pass
        def __call__(self, *a, **k): raise RuntimeError("torch stub")
    for n in ["Module", "Sequential", "Conv2d", "Conv1d", "BatchNorm2d",
              "BatchNorm1d", "ReLU", "Linear", "Dropout"]:
        setattr(nn, n, type(n, (_Module,), {}))
    nn.functional = types.ModuleType("torch.nn.functional")
    torch.nn = nn
    sys.modules.update({"torch": torch, "torch.nn": nn,
                        "torch.nn.functional": nn.functional})

def fps_video(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=avg_frame_rate", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    num, den = r.stdout.strip().split("/")
    return float(num) / float(den)

def leanscene_batas(path):
    """[(detik, jenis)] dari LeanScene backend ONNX; jenis cut/gradual."""
    _stub_torch()
    import leanscene
    fps = fps_video(path)
    res = leanscene.detect(path)
    return [(round(tr.start / fps, 3), tr.kind) for tr in res.transitions]

def pyscene_batas(path):
    from scenedetect import detect, AdaptiveDetector
    scenes = detect(path, AdaptiveDetector())
    return [round(s[0].seconds, 3) for s in scenes[1:]]

def _cek_video(path):
    if not os.path.isfile(path):
        raise FileNotFoundError(f"video tidak ada: {path}")
    r = subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=codec_type","-of","csv=p=0",path],capture_output=True,text=True)
    if r.returncode or "video" not in r.stdout:
        raise ValueError(f"bukan video terbaca ffprobe: {path}: {r.stderr.strip()[-300:]}")

def ffmpeg_batas(path, ambang=0.3):
    # -fps_mode vfr, bukan -vsync: ffmpeg 9.1 menghapus -vsync dan perintah
    # lama diam-diam menghasilkan nol batas (uji 27 Des 2026).
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf",
                        f"select='gt(scene,{ambang})',showinfo",
                        "-fps_mode", "vfr", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"ffmpeg scene gagal ({r.returncode}): {r.stderr.strip()[-300:]}")
    return [round(float(x), 3) for x in
            re.findall(r"showinfo.*pts_time:([0-9.]+)", r.stderr)]

def gabung(daftar, tol=TOL):
    """Union {nama_engine: [(detik, jenis|None)]}; tanda sumber per batas."""
    titik = sorted((t, nama, jenis) for nama, batas in daftar.items()
                   for t, jenis in batas)
    hasil = []
    for t, nama, jenis in titik:
        if hasil and t - hasil[-1]["detik"] <= tol:
            h = hasil[-1]
            if nama not in h["sumber"]:
                h["sumber"].append(nama)
            if jenis == "gradual":
                h["jenis"] = "gradual"
            continue
        hasil.append({"detik": t, "sumber": [nama],
                      "jenis": jenis or "cut"})
    for h in hasil:
        h["sumber"].sort()
        h["perlu_cek_visual"] = len(h["sumber"]) == 1
    return hasil

def _engine_tersedia():
    try:
        _stub_torch(); import leanscene  # noqa
        from scenedetect import detect  # noqa
        return True
    except Exception:
        return False

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--out", default="shots.json")
    ap.add_argument("--tanpa-leanscene", action="store_true")
    a = ap.parse_args()
    try:
        _cek_video(a.video)
    except Exception as e:
        print(f"GAGAL: {e}", file=sys.stderr); return 2
    # Re-exec ke venv persisten bila engine belum tersedia di python ini.
    if not os.environ.get("SHOTS_DETECT_REEXEC") and not _engine_tersedia():
        py = os.path.join(VENV, "bin", "python")
        if os.path.exists(py) and os.path.realpath(VENV) != os.path.realpath(sys.prefix):
            os.environ["SHOTS_DETECT_REEXEC"] = "1"
            os.execv(py, [py, os.path.abspath(__file__)] + sys.argv[1:])
    peringatan, daftar, mesin = [], {}, []
    if not a.tanpa_leanscene:
        try:
            daftar["leanscene"] = leanscene_batas(a.video)
            mesin.append("leanscene-onnx")
        except Exception as e:
            peringatan.append(f"LeanScene tidak tersedia ({type(e).__name__}: {e}); "
                              "gradual dan cut cepat bisa terlewat")
    try:
        daftar["pyscenedetect"] = [(t, None) for t in pyscene_batas(a.video)]
        mesin.append("pyscenedetect-adaptive")
    except Exception as e:
        peringatan.append(f"PySceneDetect adaptive tidak tersedia ({type(e).__name__}: {e}); "
                          "cut layar-dalam-frame bisa terlewat")
    try:
        daftar["ffmpeg"] = [(t, None) for t in ffmpeg_batas(a.video)]
    except Exception as e:
        print(f"GAGAL: {e}", file=sys.stderr); return 2
    mesin.append("ffmpeg-scene-0.3")
    if len(daftar) == 1:
        peringatan.append("hanya ffmpeg scene 0.3 yang jalan; hasil jauh di bawah "
                          "union tiga engine, jangan dipakai tanpa pair-check visual")
    batas = gabung(daftar)
    dok = {"video": a.video, "mesin": mesin, "peringatan": peringatan,
           "batas": batas,
           "ringkasan": {"total": len(batas),
                         "sepakat": sum(1 for b in batas if not b["perlu_cek_visual"]),
                         "perlu_cek_visual": sum(1 for b in batas if b["perlu_cek_visual"]),
                         "gradual": sum(1 for b in batas if b["jenis"] == "gradual"),
                         "per_engine": {k: len(v) for k, v in daftar.items()}}}
    with open(a.out, "w") as f:
        json.dump(dok, f, indent=1)
    print(json.dumps(dok["ringkasan"]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
