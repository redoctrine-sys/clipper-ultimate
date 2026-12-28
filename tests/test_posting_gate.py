#!/usr/bin/env python3
"""test_posting_gate.py — gerbang posting tunggal jadi mesin (T4 review 29 Des). Tanpa jaringan."""
import copy, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import _jalur
import posting_gate as G

FAILS = []
def expect(nama, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" (dapat {got!r}, mau {want!r})"))
    if not ok: FAILS.append(nama)

CAP = "Hong Kong live moment — which voice hits harder? #TheWeeknd #fayewong #HongKong #LivePerformance"
SHA = "a" * 64
PROBE = {"lebar": 1080, "tinggi": 1920, "fps": 30.0, "bitrate_kbps": 8500}

def gerbang_ok():
    return {"platform": "instagram", "video_sha256": SHA, "caption": CAP,
            "hashtag_wajib": ["#TheWeeknd", "#fayewong"],
            "butir": {str(i): {"vonis": "lolos", "bukti": f"bukti butir {i} tercatat 12,4 dtk"} for i in range(1, 9)},
            "ffprobe": dict(PROBE),
            "kanal": {k: {"vonis": "lolos", "skor": 72} for k in ("naskah", "audio", "visual", "gabungan")}}

def vonis(g, sha=SHA, cap=CAP, probe=None):
    return G.verdict(G.cek_gerbang(g, sha, cap, PROBE if probe is None else probe))

def main():
    expect("gerbang lengkap -> LOLOS", vonis(gerbang_ok()), "LOLOS")
    g = gerbang_ok(); g["butir"]["1"]["bukti"] = ""
    expect("bukti kosong -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["butir"]["3"]["vonis"] = "tahan"
    expect("butir tahan -> TAHAN", vonis(g), "TAHAN")
    expect("caption beda satu karakter -> TAHAN", vonis(gerbang_ok(), cap=CAP + "!"), "TAHAN")
    expect("sha256 beda -> TAHAN", vonis(gerbang_ok(), sha="b" * 64), "TAHAN")
    g = gerbang_ok(); g["kanal"]["audio"] = {"vonis": "belum_dinilai"}
    expect("kanal belum_dinilai -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["kanal"]["visual"]["skor"] = 55
    expect("kanal skor <60 -> TAHAN", vonis(g), "TAHAN")
    g = gerbang_ok(); g["caption"] = CAP + " #fyp"; 
    expect("hashtag #fyp -> TAHAN", vonis(g, cap=g["caption"]), "TAHAN")
    g = gerbang_ok(); g["caption"] = "Singkat #TheWeeknd #fayewong"
    expect("hashtag <4 -> TAHAN", vonis(g, cap=g["caption"]), "TAHAN")
    g = gerbang_ok(); g["hashtag_wajib"] = ["#WajibBrief"]
    expect("hashtag wajib brief hilang -> TAHAN", vonis(g), "TAHAN")
    expect("ffprobe tidak cocok file -> TAHAN", vonis(gerbang_ok(), probe=dict(PROBE, lebar=720)), "TAHAN")
    g = gerbang_ok(); g["ffprobe"] = {"lebar": 1080, "tinggi": 1920}
    expect("angka ffprobe butir 4 tidak lengkap -> TAHAN", vonis(g), "TAHAN")
    # T6: profil encode ig_tinggi + ambang bitrate gerbang
    import render
    ig = render.encode_args({"encode": {"profil": "ig_tinggi"}})
    expect("T6 profil ig_tinggi CRF18 slow maxrate12M", ("-crf" in ig and ig[ig.index("-crf") + 1] == "18"
           and ig[ig.index("-preset") + 1] == "slow" and ig[ig.index("-maxrate") + 1] == "12M"), True)
    bawaan = render.encode_args({})
    expect("T6 bawaan tidak berubah 3200k veryfast", (bawaan[bawaan.index("-b:v") + 1], bawaan[bawaan.index("-preset") + 1]), ("3200k", "veryfast"))
    g = gerbang_ok(); g["bitrate_min_kbps"] = 6000; g["ffprobe"]["bitrate_kbps"] = 3200
    expect("T6 bitrate di bawah ambang IG -> TAHAN", vonis(g, probe=dict(PROBE, bitrate_kbps=3200)), "TAHAN")
    print("\nSEMUA PASS" if not FAILS else f"\n{len(FAILS)} GAGAL: {FAILS}")
    return 1 if FAILS else 0

if __name__ == "__main__":
    sys.exit(main())
