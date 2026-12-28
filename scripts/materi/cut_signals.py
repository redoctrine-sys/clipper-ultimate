#!/usr/bin/env python3
"""cut_signals.py — laporan sinyal cut presisi per materi [T] v0.18.0.

Satu laporan JSON untuk decision log memilih titik cut frame-presisi,
menggabungkan: batas shot tiga engine (shots_detect: LeanScene utama +
PySceneDetect adaptive + ffmpeg 0,3), timestamp kata ASR (JSON whisper:
words[]/segments[].words[]/transcription[] dengan start/end), silence/jeda
ffmpeg silencedetect, beat + onset + frasa lagu librosa (ISC), dan optical
flow OpenCV Farneback (Apache-2.0) arah gerak sebelum/sesudah tiap kandidat
cut. Tiap batas shot diperkaya: akhir kata/frasa terdekat, beat terdekat,
jeda terdekat, arah gerak sebelum dan sesudah. Sinyal yang tidak tersedia
ditulis sebagai peringatan jujur, bukan dikarang.

Pasang persisten: venv ~/workspace/tools/cutengines (lihat shots_detect.py)
+ `pip install librosa` di venv itu. ASR tidak dijalankan di sini; berikan
--asr transkrip.json dari whisper yang sudah ada.

Pakai: cut_signals.py video.mp4 [--asr transkrip.json] [--out sinyal.json]
       [--shots shots.json]  (pakai ulang batas shot, hemat waktu)
"""
import argparse, json, math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shots_detect as sd

def silence_jeda(path, noise="-35dB", dur=0.25):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af",
                        f"silencedetect=noise={noise}:d={dur}", "-f", "null", "-"],
                       capture_output=True, text=True)
    jeda, mulai = [], None
    for m in re.finditer(r"silence_(start|end): ([0-9.]+)", r.stderr):
        if m.group(1) == "start":
            mulai = float(m.group(2))
        elif mulai is not None:
            jeda.append({"mulai": round(mulai, 3), "selesai": round(float(m.group(2)), 3)})
            mulai = None
    return jeda

def kata_asr(path):
    """[(mulai, selesai, kata)] dari JSON whisper berbagai bentuk."""
    if not path:
        return []
    d = json.load(open(path))
    if isinstance(d, list):  # bentuk produksi kita: [{start,end,text,words:[{w,s,e}]}]
        d = {"segments": d}
    kata = []
    def ambil(w):
        if isinstance(w, dict) and ("start" in w or "s" in w):
            kata.append((float(w.get("start", w.get("s"))),
                         float(w.get("end", w.get("e"))),
                         str(w.get("word") or w.get("w") or w.get("text") or "").strip()))
    for w in d.get("words", []):
        ambil(w)
    for seg in d.get("segments", []) + d.get("transcription", []):
        for w in seg.get("words", []):
            ambil(w)
        if not seg.get("words") and "start" in seg:
            ambil(seg)
    return sorted(kata)

def frasa_dari_kata(kata, jeda_min=0.35):
    """Akhir frasa = akhir kata yang diikuti jeda >= jeda_min atau kata terakhir."""
    out = []
    for i, (a, b, w) in enumerate(kata):
        berikut = kata[i + 1][0] if i + 1 < len(kata) else None
        if berikut is None or berikut - b >= jeda_min:
            out.append({"selesai": round(b, 3), "kata_terakhir": w})
    return out

def beat_lagu(path):
    """Tempo, beat, onset, dan batas frasa kasar (segmentasi) via librosa."""
    import librosa, numpy as np, tempfile
    # librosa/soundfile tidak membuka mp4; ekstrak wav mono lewat ffmpeg.
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav = tf.name
    try:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path,
                        "-vn", "-ac", "1", "-ar", "22050", wav], check=True)
        y, sr = librosa.load(wav, sr=22050, mono=True)
    finally:
        os.unlink(wav)
    tempo, beat_frame = librosa.beat.beat_track(y=y, sr=sr)
    beat = [round(float(t), 3) for t in librosa.frames_to_time(beat_frame, sr=sr)]
    onset = [round(float(t), 3) for t in
             librosa.onset.onset_detect(y=y, sr=sr, units="time", backtrack=True)]
    # Frasa kasar: onset kuat yang berjarak >=2 dtk dari frasa sebelumnya [T]
    env = librosa.onset.onset_strength(y=y, sr=sr)
    frasa, terakhir = [], -9.0
    for t in onset:
        f = min(int(t * sr / 512), len(env) - 1)
        if env[f] >= np.percentile(env, 90) and t - terakhir >= 2.0:
            frasa.append(t); terakhir = t
    return {"tempo_bpm": round(float(np.atleast_1d(tempo)[0]), 1),
            "beat": beat, "onset": onset, "frasa_kasar": frasa}

def arah_gerak(path, titik, fps):
    """Optical flow Farneback 0,4 dtk sebelum dan sesudah tiap titik.
    Arah dominan dari median flow frame tengah jendela, diperkecil 320px."""
    import cv2, numpy as np
    cap = cv2.VideoCapture(path)
    def frame(t):
        cap.set(cv2.CAP_PROP_POS_MSEC, max(t, 0) * 1000)
        ok, f = cap.read()
        if not ok:
            return None
        f = cv2.resize(f, (320, int(320 * f.shape[0] / f.shape[1])))
        return cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
    def flow(t0, t1):
        a, b = frame(t0), frame(t1)
        if a is None or b is None:
            return None
        fl = cv2.calcOpticalFlowFarneback(a, b, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        # Median seluruh frame selalu diam di latar statis; arah diambil dari
        # piksel yang benar-benar bergerak (magnitudo > 1 px).
        m = np.hypot(fl[..., 0], fl[..., 1])
        gerak = m > 1.0
        fraksi = round(float(gerak.mean()), 3)
        if fraksi < 0.005:
            return {"arah": "diam", "dx": 0.0, "dy": 0.0, "magnitudo": 0.0,
                    "fraksi_bergerak": fraksi}
        dx = float(np.median(fl[..., 0][gerak])); dy = float(np.median(fl[..., 1][gerak]))
        arah = ("kanan" if dx > 0 else "kiri") if abs(dx) >= abs(dy) else \
               ("bawah" if dy > 0 else "atas")
        return {"arah": arah, "dx": round(dx, 2), "dy": round(dy, 2),
                "magnitudo": round(math.hypot(dx, dy), 2), "fraksi_bergerak": fraksi}
    out = []
    for t in titik:
        out.append({"detik": t,
                    "sebelum": flow(t - 0.4, t - 0.05),
                    "sesudah": flow(t + 0.05, t + 0.4)})
    cap.release()
    return out

def terdekat(daftar, t):
    if not daftar:
        return None
    x = min(daftar, key=lambda v: abs(v - t))
    return {"detik": x, "selisih": round(x - t, 3)}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--asr", default="")
    ap.add_argument("--shots", default=""); ap.add_argument("--out", default="sinyal.json")
    a = ap.parse_args()
    try:
        sd._cek_video(a.video)
        for _f in (a.asr, a.shots):
            if _f and not os.path.isfile(_f):
                raise FileNotFoundError(f"file tidak ada: {_f}")
    except Exception as e:
        print(f"GAGAL: {e}", file=sys.stderr); return 2
    # Re-exec ke venv persisten bila librosa/cv2 belum ada di python ini.
    try:
        import librosa, cv2  # noqa
    except Exception:
        py = os.path.join(sd.VENV, "bin", "python")
        if not os.environ.get("CUT_SIGNALS_REEXEC") and os.path.exists(py) \
                and os.path.realpath(sd.VENV) != os.path.realpath(sys.prefix):
            os.environ["CUT_SIGNALS_REEXEC"] = "1"
            os.execv(py, [py, os.path.abspath(__file__)] + sys.argv[1:])
    peringatan = []
    if a.shots:
        batas = json.load(open(a.shots))["batas"]
    else:
        daftar = {}
        try:
            daftar["leanscene"] = sd.leanscene_batas(a.video)
        except Exception as e:
            peringatan.append(f"LeanScene tidak tersedia ({type(e).__name__})")
        try:
            daftar["pyscenedetect"] = [(t, None) for t in sd.pyscene_batas(a.video)]
        except Exception as e:
            peringatan.append(f"PySceneDetect tidak tersedia ({type(e).__name__})")
        try:
            daftar["ffmpeg"] = [(t, None) for t in sd.ffmpeg_batas(a.video)]
        except Exception as e:
            print(f"GAGAL: {e}", file=sys.stderr); return 2
        batas = sd.gabung(daftar)
    kata = kata_asr(a.asr)
    if not kata:
        peringatan.append("timestamp kata ASR tidak diberikan (--asr); akhir kata/frasa kosong")
    frasa_kata = frasa_dari_kata(kata)
    jeda = silence_jeda(a.video)
    try:
        lagu = beat_lagu(a.video)
    except Exception as e:
        lagu = {"tempo_bpm": None, "beat": [], "onset": [], "frasa_kasar": []}
        peringatan.append(f"beat librosa gagal ({type(e).__name__}: {e})")
    titik = [b["detik"] for b in batas]
    try:
        gerak = {g["detik"]: g for g in arah_gerak(a.video, titik, sd.fps_video(a.video))}
    except Exception as e:
        gerak = {}
        peringatan.append(f"optical flow gagal ({type(e).__name__}: {e})")
    kandidat = []
    for b in batas:
        t = b["detik"]
        g = gerak.get(t, {})
        kandidat.append({**b,
            "akhir_kata_terdekat": terdekat([k[1] for k in kata], t),
            "akhir_frasa_terdekat": terdekat([f["selesai"] for f in frasa_kata], t),
            "beat_terdekat": terdekat(lagu["beat"], t),
            "frasa_lagu_terdekat": terdekat(lagu["frasa_kasar"], t),
            "jeda_terdekat": terdekat([j["mulai"] for j in jeda], t),
            "gerak_sebelum": g.get("sebelum"), "gerak_sesudah": g.get("sesudah")})
    dok = {"video": a.video, "peringatan": peringatan,
           "batas_shot": batas, "kata": [{"mulai": x[0], "selesai": x[1], "kata": x[2]} for x in kata],
           "akhir_frasa": frasa_kata, "jeda": jeda, "lagu": lagu,
           "kandidat_cut": kandidat,
           "ringkasan": {"batas_shot": len(batas), "kata": len(kata),
                         "akhir_frasa": len(frasa_kata), "jeda": len(jeda),
                         "beat": len(lagu["beat"]), "tempo_bpm": lagu["tempo_bpm"],
                         "frasa_lagu": len(lagu["frasa_kasar"])}}
    with open(a.out, "w") as f:
        json.dump(dok, f, indent=1)
    print(json.dumps(dok["ringkasan"]))
    return 0

if __name__ == "__main__":
    sys.exit(main())
