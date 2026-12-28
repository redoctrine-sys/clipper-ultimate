#!/usr/bin/env python3
"""Tes union tiga engine shots_detect v0.17.0: sumber per batas, jenis
gradual LeanScene menang, batas sepihak perlu cek visual, toleransi 0,15."""
import _jalur
import shots_detect as sd

def run():
    hasil = sd.gabung({
        "leanscene": [(1.0, "cut"), (5.0, "gradual"), (9.0, "cut")],
        "pyscenedetect": [(1.1, None), (7.0, None)],
        "ffmpeg": [(1.05, None), (5.1, None)],
    })
    assert [h["detik"] for h in hasil] == [1.0, 5.0, 7.0, 9.0], hasil
    assert hasil[0]["sumber"] == ["ffmpeg", "leanscene", "pyscenedetect"]
    assert not hasil[0]["perlu_cek_visual"] and hasil[0]["jenis"] == "cut"
    assert hasil[1]["jenis"] == "gradual" and not hasil[1]["perlu_cek_visual"]
    assert hasil[2]["perlu_cek_visual"] and hasil[3]["perlu_cek_visual"]
    assert sd.gabung({}) == []
    print("test_shots_detect OK")
    return 0

if __name__ == "__main__":
    raise SystemExit(run())
