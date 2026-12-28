#!/usr/bin/env python3
"""caption_layout.py — mesin tata letak kartu caption (v0.10.0).

Sadur KONSEP dari AutoClip (repo-map #23): pemotongan klausa-dulu, maks 2 baris per
layar, aturan larangan posisi awal/akhir baris (pola kinsoku), dan larangan kata
fungsi menggantung — semuanya DITULIS ULANG mandiri dan diturunkan untuk Bahasa
Indonesia. Tidak ada kode AutoClip yang disalin.

Peran di pipeline: `pause_anchor.py` tetap pemilik WAKTU kartu (jangkar jeda
ucapan). Modul ini hanya mengatur PEMENGGALAN BARIS di dalam kartu, di dalam
default modul [T] opt-in (maks 42 karakter per baris, maks 2 baris per
layar; konteks VOD, BUKAN gerbang terkunci — lock #4 hanya mengunci kartu
2–7 kata). Sifatnya tambahan/opt-in: tidak ada perilaku lama yang berubah
tanpa modul ini dipanggil.

API:
  split_clauses(text)                 -> [klausa] (tanda baca menempel di klausa sebelumnya)
  layout_screens(text, ...)           -> [[baris, ...], ...]  (daftar layar; tiap layar <= max_lines baris)
  check_layout(lines, ...)            -> [pelanggaran] untuk satu layar yang sudah dibelah manual
  layout_card(text, ...)              -> {"layar": ..., "bobot_lebar": [...], "pelanggaran": [...]}
  allocate_durations(total, screens)  -> durasi per layar sebanding bobot lebar tampilan

CLI:
  python3 caption_layout.py --text "...." [--max-chars 42] [--max-lines 2]
  python3 caption_layout.py --cards cards.json [--out cards_layout.json]   # tambah kunci "tata_letak" per kartu caption
  python3 caption_layout.py --check cards.json                             # cetak pelanggaran tata letak per kartu
"""
import argparse, json, re, sys, unicodedata

MAX_CHARS = 42
MAX_LINES = 2

# Baris tidak boleh DIAWALI tanda tutup / tanda baca penutup.
AWAL_TERLARANG = set(",.;:!?%)]}…") | {"”", "’", "»"}
# Baris tidak boleh DIAKHIRI tanda buka.
AKHIR_TERLARANG = set("([{") | {"«", "“", "‘"}
# Kata fungsi Bahasa Indonesia: tidak boleh menggantung sendirian di ujung baris
# (pindah ke baris berikut bila masih bisa dihindari) dan layar tidak boleh hanya berisi kata ini.
KATA_FUNGSI = {
    "yang", "dan", "atau", "tetapi", "tapi", "namun", "karena", "agar", "supaya",
    "jika", "kalau", "ketika", "saat", "untuk", "dengan", "dari", "di", "ke",
    "pada", "dalam", "oleh", "akan", "sudah", "telah", "belum", "tidak", "bukan",
    "juga", "pun", "ini", "itu", "ada", "adalah", "ialah", "sangat", "lebih",
    "para", "bisa", "dapat", "harus", "ingin", "mau", "lagi", "saja", "hanya",
    "seperti", "antara", "tentang", "sejak", "hingga", "sampai", "tanpa",
    "secara", "atas", "ia", "dia", "mereka", "kita", "kami",
}

_CLAUSE = re.compile(r"[^,;:—–.!?…]+[,;:—–.!?…]*[\"'”’»)]*")
_TOKEN = re.compile(r"\S+")


def _bersih(s):
    return re.sub(r"[^\w]", "", s.lower())


def split_clauses(text):
    """Potong teks menjadi klausa pada tanda baca. Tanda baca menempel pada klausa SEBELUMNYA."""
    out = []
    for m in _CLAUSE.finditer(text or ""):
        c = m.group(0).strip()
        if c:
            out.append(c)
    sisa = (text or "").strip()
    if sisa and not out:
        out = [sisa]
    return out


def display_width(s):
    """Lebar tampilan: karakter lebar-penuh (W/F Asia Timur) = 1,0; lainnya = 0,55 (konsep bobot lebar)."""
    w = 0.0
    for ch in s:
        w += 1.0 if unicodedata.east_asian_width(ch) in ("W", "F") else 0.55
    return round(w, 3)


def _kata_terakhir(line):
    ws = line.split()
    return _bersih(ws[-1]) if ws else ""


def _kata_pertama(line):
    ws = line.split()
    return _bersih(ws[0]) if ws else ""


def _pecah_klausa_panjang(clause, max_chars):
    """Klausa lebih lebar dari satu baris -> potong di batas kata (tidak pernah di tengah kata).
    Titik potong dipilih agar kata terakhir potongan bukan kata fungsi bila ada pilihan lain."""
    words = clause.split()
    potongan, cur = [], ""
    for w in words:
        calon = (cur + " " + w).strip()
        if len(calon) <= max_chars or not cur:
            cur = calon
            continue
        # cur penuh: pertimbangkan memindah kata fungsi terakhir ke potongan berikut
        ws = cur.split()
        if len(ws) > 1 and _bersih(ws[-1]) in KATA_FUNGSI and len(" ".join(ws[:-1])) >= 1:
            potongan.append(" ".join(ws[:-1]))
            cur = (ws[-1] + " " + w).strip()
        else:
            potongan.append(cur)
            cur = w
    if cur:
        potongan.append(cur)
    return potongan


def _seimbangkan(lines, max_chars):
    """Dua baris yang timpang: geser kata dari baris panjang ke baris pendek bila aturan tidak dilanggar."""
    if len(lines) != 2:
        return lines
    a, b = lines
    while len(a) - len(b) > 8:
        wa = a.split()
        if len(wa) < 2:
            break
        kata = wa[-1]
        calon_b = (kata + " " + b).strip()
        if len(calon_b) > max_chars:
            break
        sisa = " ".join(wa[:-1])
        if _kata_terakhir(sisa) in KATA_FUNGSI and len(wa) > 2:
            break  # memindah akan membuat baris pertama berakhir kata fungsi
        a, b = sisa, calon_b
    return [a, b]


def layout_screens(text, max_chars=MAX_CHARS, max_lines=MAX_LINES):
    """Teks -> daftar layar; tiap layar = daftar baris (<= max_lines, tiap baris <= max_chars bila kata muat)."""
    units = []
    for klausa in split_clauses(text):
        if len(klausa) <= max_chars:
            units.append(klausa)
        else:
            units.extend(_pecah_klausa_panjang(klausa, max_chars))
    screens, layar, baris = [], [], ""
    for u in units:
        calon = (baris + " " + u).strip()
        if len(calon) <= max_chars:
            baris = calon
            continue
        # unit tidak muat di baris berjalan -> tutup baris
        if baris:
            layar.append(baris)
        if len(layar) >= max_lines:
            screens.append(_seimbangkan(layar, max_chars))
            layar = []
        baris = u
        # unit tunggal masih lebih lebar dari max_chars (kata sangat panjang): terima apa adanya;
        # check_layout akan menandainya.
    if baris:
        layar.append(baris)
    if layar:
        screens.append(_seimbangkan(layar, max_chars))
    return screens


def check_layout(lines, max_chars=MAX_CHARS, max_lines=MAX_LINES):
    """Periksa SATU layar (daftar baris). Return daftar pelanggaran (string)."""
    out = []
    if len(lines) > max_lines:
        out.append(f"{len(lines)} baris > maks {max_lines}")
    for i, ln in enumerate(lines, 1):
        if len(ln) > max_chars:
            out.append(f"baris {i}: {len(ln)} karakter > {max_chars}")
        s = ln.strip()
        if not s:
            out.append(f"baris {i}: kosong")
            continue
        if s[0] in AWAL_TERLARANG:
            out.append(f"baris {i}: diawali tanda tutup '{s[0]}'")
        if s[-1] in AKHIR_TERLARANG:
            out.append(f"baris {i}: diakhiri tanda buka '{s[-1]}'")
        if i < len(lines) and _kata_terakhir(s) in KATA_FUNGSI:
            out.append(f"baris {i}: kata fungsi '{_kata_terakhir(s)}' menggantung di ujung baris")
        if all(_bersih(w) in KATA_FUNGSI for w in s.split()):
            out.append(f"baris {i}: hanya berisi kata fungsi")
    return out


def layout_card(text, max_chars=MAX_CHARS, max_lines=MAX_LINES):
    layar = layout_screens(text, max_chars, max_lines)
    pel = []
    for si, sc in enumerate(layar, 1):
        for p in check_layout(sc, max_chars, max_lines):
            pel.append(f"layar {si}: {p}")
    return {"layar": layar,
            "bobot_lebar": [round(sum(display_width(ln) for ln in sc), 3) for sc in layar],
            "pelanggaran": pel}


def allocate_durations(total, screens, min_dur=0.4):
    """Bagi `total` detik ke layar sebanding bobot lebar tampilan, lantai min_dur (iteratif)."""
    n = len(screens)
    if n == 0:
        return []
    weights = [max(sum(display_width(ln) for ln in sc), 0.55) for sc in screens]
    if n * min_dur > total:
        return [total / n] * n
    fixed = set()
    while True:
        rem = total - min_dur * len(fixed)
        ws = sum(weights[i] for i in range(n) if i not in fixed) or 1.0
        d = [min_dur if i in fixed else rem * weights[i] / ws for i in range(n)]
        baru = [i for i in range(n) if i not in fixed and d[i] < min_dur - 1e-9]
        if not baru:
            return d
        fixed.update(baru)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--text")
    ap.add_argument("--cards", help="cards.json (format pause_anchor: dict 'cards' atau list)")
    ap.add_argument("--check", action="store_true", help="dengan --cards: cetak pelanggaran saja, tidak menulis berkas")
    ap.add_argument("--out")
    ap.add_argument("--max-chars", type=int, default=MAX_CHARS)
    ap.add_argument("--max-lines", type=int, default=MAX_LINES)
    a = ap.parse_args(argv)
    if a.text:
        r = layout_card(a.text, a.max_chars, a.max_lines)
        for i, sc in enumerate(r["layar"], 1):
            print(f"layar {i} (bobot {r['bobot_lebar'][i-1]}):")
            for ln in sc:
                print(f"  |{ln}| ({len(ln)})")
        for p in r["pelanggaran"]:
            print(" !", p)
        return 0
    if a.cards:
        data = json.load(open(a.cards, encoding="utf-8"))
        cards = data["cards"] if isinstance(data, dict) else data
        total_pel = 0
        for c in cards:
            if c.get("kind", "caption") != "caption":
                continue
            r = layout_card(c.get("text", ""), a.max_chars, a.max_lines)
            if len(r["layar"]) > 1:
                r["pelanggaran"].append(f"teks butuh {len(r['layar'])} layar (1 kartu = 1 layar)")
            c["tata_letak"] = r
            total_pel += len(r["pelanggaran"])
            if a.check:
                for p in r["pelanggaran"]:
                    print(f"#{c.get('id')} {p}")
        if a.check:
            print(f"{total_pel} pelanggaran tata letak pada {len(cards)} kartu")
            return 0
        if not a.out:
            print("--out wajib (atau pakai --check)", file=sys.stderr)
            return 2
        json.dump(data, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"tata letak ditambahkan -> {a.out}; {total_pel} pelanggaran")
        return 0
    print("butuh --text atau --cards", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
