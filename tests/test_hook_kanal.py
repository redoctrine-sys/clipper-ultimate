#!/usr/bin/env python3
"""Tes regresi rubrik hook tiga kanal v0.15.0 [T] (references/editing-hook-cut-transisi.md §2a).

Kalibrasi awal dari enam klip nyata 27 Des 2026, dinilai dari frame-0 dan decision log-nya:
klip lama hook miss (klip-2/3/4) harus di pita miss/sedang, klip editor-v2 (a/b/c) pita kuat.
Bila rubrik atau ambang berubah sampai tidak membedakan keduanya, tes ini gagal.
"""
import _jalur
import taste_check as tc

# (nama, seen/35, said/30, text/20, selaras/15, pita harapan)
KALIBRASI = [
    ("klip-2 lama: nenek membungkuk kecil, teks soal Providence yang tak terlihat", 12, 14, 16, 4, "miss"),
    ("klip-3 lama: pemandangan kosong, overlay mengulang lirik subtitle", 8, 20, 11, 8, "miss"),
    ("klip-4 lama: helikopter blurpad band kecil, gadis mungil", 19, 20, 17, 10, "sedang"),
    ("editor-v2 klip-a: wajah marmut memenuhi frame, narator", 33, 28, 19, 15, "kuat"),
    ("editor-v2 klip-b: Providence melangkah di awan", 30, 22, 18, 13, "kuat"),
    ("editor-v2 klip-c: close-up tangan polisi memegang pergelangan kaki", 32, 24, 19, 14, "kuat"),
]

def pita(total):
    return "miss" if total < 55 else "sedang" if total < 75 else "kuat"

def log_dari(seen, said, text, selaras):
    kand = [{"id": "H1", "putusan": "pilih", "alasan": "terpilih untuk uji",
             "skor_kanal": {"seen": seen, "said": said, "text": text, "selaras": selaras},
             "janji_kanal": {"seen": "subjek terlihat", "said": "taruhan terucap", "text": "overlay menjanjikan"}}]
    kand += [{"id": f"H{i}", "putusan": "tolak", "alasan": "kalah uji",
              "skor_kanal": {"seen": 5, "said": 5, "text": 5, "selaras": 3},
              "janji_kanal": {"seen": "lemah", "said": "lemah", "text": "lemah"}} for i in (2, 3)]
    return {"hook": {"kandidat": kand}}

def main():
    gagal = 0
    for nama, seen, said, text, selaras, harap in KALIBRASI:
        total = seen + said + text + selaras
        ok = pita(total) == harap
        hasil = tc.cek_hook_kanal(log_dari(seen, said, text, selaras))
        # pita miss/sedang lemah harus WARN; pita kuat harus PASS
        ok = ok and ((hasil["status"] == "WARN") if harap == "miss" else (hasil["status"] == "PASS"))
        print(("OK  " if ok else "GAGAL"), nama, f"total={total} pita={pita(total)} cek={hasil['status']}")
        gagal += 0 if ok else 1
    # kanal kosong pada hook terpilih -> WARN walau total tinggi
    r = tc.cek_hook_kanal(log_dari(35, 30, 20, 2))
    ok = r["status"] == "WARN"; print(("OK  " if ok else "GAGAL"), "selaras rendah -> WARN", r["status"]); gagal += 0 if ok else 1
    # skor kanal hilang -> WARN, bukan diam
    r = tc.cek_hook_kanal({"hook": {"kandidat": [{"id": "H1", "putusan": "pilih", "alasan": "uji saja"}]}})
    ok = r["status"] == "WARN"; print(("OK  " if ok else "GAGAL"), "skor kanal hilang -> WARN", r["status"]); gagal += 0 if ok else 1
    print(f"{8-gagal}/8 sesuai")
    return 1 if gagal else 0

if __name__ == "__main__":
    raise SystemExit(main())
