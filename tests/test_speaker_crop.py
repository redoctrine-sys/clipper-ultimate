#!/usr/bin/env python3
"""test_speaker_crop.py — Tes untuk speaker_crop.py (v0.10.0).

Cara pakai: python3 test_speaker_crop.py   (jalur YuNet butuh venv cv2 + model di ../models)
Fixture sintetis: deteksi terskrip (ScriptedDetector) untuk logika murni —
wajah dominan, penghalusan moving-average, penjepitan jendela, format segmen
render.py — plus verifikasi API cv2.FaceDetectorYN yang SUNGGUHAN bila cv2 dan
model tersedia (dilewati dengan catatan SKIP bila tidak, tidak dianggap PASS).
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); import _jalur
FAILS = []
SKIPS = []


def expect(nama, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" (dapat {got!r}, mau {want!r})"))
    if not ok:
        FAILS.append(nama)


def expect_true(nama, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + nama + ("" if cond else f" ({detail})"))
    if not cond:
        FAILS.append(nama)


def muka(cx, cy, w=100, h=100):
    return {"x": cx - w / 2, "y": cy - h / 2, "w": w, "h": h, "skor": 0.95}


def main():
    import speaker_crop as sc

    # --- wajah dominan = terluas ---
    kecil = muka(100, 100, 50, 50)
    besar = muka(500, 300, 200, 200)
    expect("dominan: wajah terluas dipilih", sc.wajah_dominan([kecil, besar]), besar)
    expect("dominan: daftar kosong -> None", sc.wajah_dominan([]), None)

    # --- penghalusan mengurangi sentakan ---
    mentah = [(100.0, 200.0), (140.0, 200.0), (100.0, 200.0), (140.0, 200.0), (100.0, 200.0)]
    halus = sc.haluskan(mentah, jendela=3)
    lompat = lambda s: max(abs(s[i + 1][0] - s[i][0]) for i in range(len(s) - 1))
    expect_true("halus: lompatan maks sesudah < sebelum (40)",
                lompat(halus) < lompat(mentah), f"{lompat(halus)} vs {lompat(mentah)}")
    # jeda singkat ditahan, jeda panjang putus
    seri = [(100.0, 100.0), None, None, (110.0, 100.0), None, None, None, None, (120.0, 100.0)]
    hs = sc.haluskan(seri, jendela=2, tahan=3)
    expect_true("halus: hilang <= tahan ditahan dari pusat terakhir", hs[1] is not None and hs[2] is not None, str(hs))
    expect_true("halus: hilang > tahan menjadi None", hs[7] is None, str(hs))

    # --- ukuran & posisi crop ---
    expect("crop: 1920x1080 -> 9:16 tinggi penuh", sc.ukuran_crop(1920, 1080), (608, 1080))
    expect("crop: 1080x1920 -> penuh", sc.ukuran_crop(1080, 1920), (1080, 1920))
    expect("posisi: wajah di tepi kiri dijepit ke 0", sc.posisi_crop(10, 540, 1920, 1080, 608, 1080)[0], 0)
    expect("posisi: wajah di tepi kanan dijepit ke W-cw",
           sc.posisi_crop(1910, 540, 1920, 1080, 608, 1080)[0], 1920 - 608)
    expect("posisi: wajah di tengah", sc.posisi_crop(960, 540, 1920, 1080, 608, 1080)[0], 960 - 304)

    # --- rencana: format segmen siap render.py + statistik ---
    sampel = [{"t": i * 0.5, "wajah": [muka(400 + (30 if i % 2 else -30), 300)]} for i in range(10)]
    segmen, baris, stat = sc.bangun_rencana(sampel, 1920, 1080, jendela=3)
    expect_true("rencana: minimal satu segmen", len(segmen) >= 1, str(segmen))
    c = segmen[0]["crop"]
    expect_true("rencana: crop.x berbentuk {from,to} (pan linear render.py)",
                isinstance(c["x"], dict) and "from" in c["x"] and "to" in c["x"], str(c))
    expect("rencana: crop w/h = jendela 9:16", (c["w"], c["h"]), (608, 1080))
    expect("rencana: rasio frame berwajah 1,0", stat["rasio_frame_berwajah"], 1.0)
    expect_true("rencana: lompatan halus < mentah pada data bergoyang",
                stat["lompatan_maks_px"] < stat["lompatan_maks_px_mentah"], str(stat))
    expect_true("rencana: semua crop_x di dalam frame",
                all(0 <= b["crop_x"] <= 1920 - 608 for b in baris if b["crop_x"] is not None), str(baris))

    # --- ScriptedDetector: antarmuka detektor bisa diganti ---
    det = sc.ScriptedDetector({0: [muka(100, 100)], 1: []})
    expect("scripted: frame 0 memberi wajah", len(det.detect(0)), 1)
    expect("scripted: frame 1 kosong", det.detect(1), [])

    # --- CLI jalur deteksi terskrip ---
    with tempfile.TemporaryDirectory() as td:
        dp = os.path.join(td, "det.json")
        json.dump({"lebar": 1920, "tinggi": 1080, "sampel": sampel}, open(dp, "w", encoding="utf-8"))
        out = os.path.join(td, "plan.json")
        p = subprocess.run([sys.executable, _jalur.S("speaker_crop.py"),
                            "--detections", dp, "--out", out], capture_output=True, text=True)
        expect("CLI: rc 0", p.returncode, 0)
        plan = json.load(open(out, encoding="utf-8"))
        expect("CLI: target 9:16 tercatat", plan["target"], "9:16")
        expect_true("CLI: segmen tertulis", len(plan["segmen"]) >= 1, str(plan)[:200])

    # --- YuNet SUNGGUHAN (bila cv2 + model ada) ---
    model = os.path.join(HERE, "..", "models", "face_detection_yunet_2023mar.onnx")
    try:
        import cv2
        import numpy as np
        ada_cv2 = True
    except Exception:
        ada_cv2 = False
    if ada_cv2 and os.path.exists(model):
        det = sc.YuNetDetector(model)
        kosong = np.zeros((240, 320, 3), dtype=np.uint8)
        expect("yunet: gambar kosong -> tanpa wajah, tanpa crash", det.detect(kosong), [])
        # wajah digambar sederhana (elips kulit + dua mata) TIDAK dijamin terdeteksi;
        # yang diuji di sini hanya jalur API penuh pada citra berwarna nyata.
        img = np.full((480, 640, 3), 40, dtype=np.uint8)
        cv2.ellipse(img, (320, 240), (90, 120), 0, 0, 360, (180, 160, 140), -1)
        hasil = det.detect(img)
        expect_true("yunet: detect pada citra berwarna berjalan (list)", isinstance(hasil, list), str(type(hasil)))
        print(f"      (gambar wajah gambar-tangan: {len(hasil)} wajah — bukan bukti deteksi)")
    else:
        SKIPS.append("yunet")
        print("SKIP yunet: cv2/model tidak tersedia di python ini (bukan PASS)")

    print()
    if SKIPS:
        print(f"SKIP: {SKIPS}")
    if FAILS:
        print(f"{len(FAILS)} FAIL: {FAILS}")
        return 1
    print("SEMUA PASS" + (" (dengan SKIP)" if SKIPS else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
