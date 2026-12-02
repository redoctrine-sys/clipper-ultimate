#!/usr/bin/env python3
"""test_caption_layout.py — Tes untuk caption_layout.py + lapis L sub_voice_check (v0.10.0).

Cara pakai: python3 test_caption_layout.py
Fixture sintetis buatan sendiri (pola test_vod_tools.py): potong klausa, batas 2 baris,
kata fungsi menggantung, larangan awal/akhir baris, paginasi, alokasi durasi.
Tanpa jaringan, tanpa media nyata.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FAILS = []


def expect(nama, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" (dapat {got!r}, mau {want!r})"))
    if not ok:
        FAILS.append(nama)


def expect_true(nama, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + nama + ("" if cond else f" ({detail})"))
    if not cond:
        FAILS.append(nama)


def main():
    import caption_layout as cl

    # --- potong klausa di tanda baca ---
    expect("klausa: tanda baca menempel ke klausa sebelumnya",
           cl.split_clauses("Halo, dunia! Apa kabar? Baik."),
           ["Halo,", "dunia!", "Apa kabar?", "Baik."])
    expect("klausa: titik koma & em-dash adalah sambungan klausa",
           cl.split_clauses("Satu; dua — tiga: empat"),
           ["Satu;", "dua —", "tiga:", "empat"])

    # --- batas keras: <=42 karakter per baris, <=2 baris per layar ---
    teks_panjang = ("Pemerintah mengumumkan kebijakan baru yang sangat penting "
                    "bagi seluruh rakyat Indonesia pada hari Senin pagi ini")
    layar = cl.layout_screens(teks_panjang)
    expect_true("layout: semua baris <= 42 karakter",
                all(len(b) <= 42 for sc in layar for b in sc),
                str(layar))
    expect_true("layout: semua layar <= 2 baris", all(len(sc) <= 2 for sc in layar), str(layar))
    gabung = " ".join(" ".join(sc) for sc in layar).split()
    expect("layout: urutan kata utuh (tidak ada kata pecah/hilang)",
           gabung, teks_panjang.split())

    # --- paginasi: teks sangat panjang -> lebih dari satu layar ---
    teks_sangat_panjang = " ".join(["Kalimat contoh nomor %d berisi kata secukupnya." % i for i in range(12)])
    layar2 = cl.layout_screens(teks_sangat_panjang)
    expect_true("paginasi: teks panjang menjadi >1 layar", len(layar2) > 1, str(len(layar2)))
    expect_true("paginasi: tiap layar tetap <= 2 baris dan <= 42 karakter",
                all(len(sc) <= 2 and all(len(b) <= 42 for b in sc) for sc in layar2), str(layar2))

    # --- kata fungsi tidak menggantung di ujung baris ---
    # Dengan max_chars=24, pengisian rakus akan mengakhiri baris 1 dengan "yang".
    layar3 = cl.layout_screens("Kebijakan baru yang sangat penting bagi rakyat", max_chars=24)
    gantung = [b for sc in layar3 for b in sc[:-1] if cl._kata_terakhir(b) in cl.KATA_FUNGSI]
    expect("kata fungsi: tidak ada yang menggantung di ujung baris", gantung, [])

    # --- larangan awal/akhir baris (kinsoku) ---
    pel = cl.check_layout([",halo dunia", "tutup)"], max_chars=42)
    expect_true("kinsoku: baris diawali tanda tutup terdeteksi",
                any("diawali tanda tutup" in p for p in pel), str(pel))
    pel2 = cl.check_layout(["dia berkata ("], max_chars=42)
    expect_true("kinsoku: baris diakhiri tanda buka terdeteksi",
                any("diakhiri tanda buka" in p for p in pel2), str(pel2))
    pel3 = cl.check_layout(["satu", "dua", "tiga"], max_chars=42)
    expect_true("batas: 3 baris terdeteksi sebagai pelanggaran",
                any("> maks 2" in p for p in pel3), str(pel3))
    pel4 = cl.check_layout(["x" * 50], max_chars=42)
    expect_true("batas: baris 50 karakter terdeteksi",
                any("> 42" in p for p in pel4), str(pel4))
    expect("layout bersih: tanpa pelanggaran",
           cl.check_layout(["Halo dunia,", "apa kabar?"], max_chars=42), [])

    # --- durasi layar sebanding lebar tampilan ---
    layar_a = [["pendek"]]
    layar_b = [["kalimat yang jauh lebih panjang dari yang pertama"]]
    d = cl.allocate_durations(4.0, layar_a + layar_b)
    expect_true("durasi: jumlah sama dengan total", abs(sum(d) - 4.0) < 1e-6, str(d))
    expect_true("durasi: layar lebih lebar dapat waktu lebih lama", d[1] > d[0], str(d))

    # --- CLI pada cards.json (tambah kunci tata_letak) + lapis L sub_voice_check ---
    with tempfile.TemporaryDirectory() as td:
        cards = {"cards": [
            {"id": 1, "kind": "caption", "text": "Halo, dunia! Apa kabar hari ini?", "start": 0.0, "end": 2.0},
            {"id": 2, "kind": "caption", "text": " ".join(["kata"] * 40), "start": 2.0, "end": 6.0},
        ]}
        cp = os.path.join(td, "cards.json")
        json.dump(cards, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
        out = os.path.join(td, "cards_layout.json")
        p = subprocess.run([sys.executable, os.path.join(HERE, "caption_layout.py"),
                            "--cards", cp, "--out", out], capture_output=True, text=True)
        expect("CLI caption_layout: rc 0", p.returncode, 0)
        hasil = json.load(open(out, encoding="utf-8"))
        expect_true("CLI: kunci tata_letak ditambahkan per kartu",
                    all("tata_letak" in c for c in hasil["cards"]), str(hasil)[:200])
        expect_true("CLI: kartu panjang ditandai butuh >1 layar",
                    any("layar" in x for x in hasil["cards"][1]["tata_letak"]["pelanggaran"]),
                    str(hasil["cards"][1]["tata_letak"]))
        # lapis L opt-in: tanpa --layout laporan tidak punya L; dengan --layout ada dan tidak FAIL
        rep1 = os.path.join(td, "svc1.json")
        p1 = subprocess.run([sys.executable, os.path.join(HERE, "sub_voice_check.py"),
                             "--cards", cp, "--out", rep1], capture_output=True, text=True)
        r1 = json.load(open(rep1, encoding="utf-8"))
        expect_true("lapis L: mati secara bawaan (perilaku lama tidak berubah)",
                    "L_tata_letak" not in r1, str(list(r1.keys())))
        rep2 = os.path.join(td, "svc2.json")
        p2 = subprocess.run([sys.executable, os.path.join(HERE, "sub_voice_check.py"),
                             "--cards", cp, "--layout", "--out", rep2], capture_output=True, text=True)
        r2 = json.load(open(rep2, encoding="utf-8"))
        expect("lapis L: rc tetap 0 (maks WARN, tidak pernah FAIL)", p2.returncode, 0)
        expect_true("lapis L: aktif dengan --layout dan menemukan pelanggaran kartu panjang",
                    r2.get("L_tata_letak", {}).get("total_pelanggaran", 0) >= 1, str(r2.get("L_tata_letak"))[:200])

    print()
    if FAILS:
        print(f"{len(FAILS)} FAIL: {FAILS}")
        return 1
    print("SEMUA PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
