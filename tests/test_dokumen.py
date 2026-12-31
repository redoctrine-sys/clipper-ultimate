#!/usr/bin/env python3
"""test_dokumen.py — penjaga README dan changelog bertingkat (v0.34.0). Tanpa jaringan.

  python3 tests/test_dokumen.py   (exit 1 bila ada FAIL)
Diperiksa: tiap folder punya README yang memuat semua berkasnya; tautan relatif dan
jangkar hidup; path repo yang disebut dokumen dan kode nyata; changelog root dan
changelog folder saling menunjuk; riwayat lama utuh (sha256).
"""
import hashlib, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []
LEWAT_FOLDER = {".git", "__pycache__", "campaign-hunter", "produksi", "riset", "work", "venv", ".venv"}
FOLDER_ISI = ("dashboard", "kasus", "lapisan", "models", "references", "riwayat", "scripts", "templates", "tests")
KOMPONEN = ("kasus", "lapisan", "references", "scripts", "tests", "templates", "dashboard")
RIWAYAT = ["v0.33.md", "v0.26-v0.32.md", "v0.19-v0.25.md", "v0.13-v0.18.md", "v0.12.md",
           "v0.9-v0.11.md", "v0.1-v0.8.md", "arsip-status-skill.md"]
SHA_RIWAYAT = "3f4019f4a32131b1dac71033521437ec139a2664d47bd77ce314069d1cc791e2"
PENANDA = "<!-- AWAL SALINAN UTUH: jangan ubah apa pun di bawah baris ini -->\n"
# Path yang memang bukan milik repo ini: skill lain, endpoint, atau frasa dengan garis miring.
BUKAN_REPO = {"references/standar-lintas-skill.md", "references/psychology.md",
              "dashboard/submit", "dashboard/manifest", "kasus/K"}


def expect(nama, buruk):
    print(("PASS " if not buruk else "FAIL ") + nama + ("" if not buruk else ": " + "; ".join(sorted(buruk)[:12])))
    if buruk: FAILS.append(nama)


def baca(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f: return f.read()


def berkas():
    out = []
    for d, sub, fs in os.walk(ROOT):
        sub[:] = sorted(x for x in sub if x not in LEWAT_FOLDER)
        out += [os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/") for f in sorted(fs)]
    return out


def slug(judul):
    return re.sub(r"[^\w\- ]", "", judul.strip().lower()).replace(" ", "-")


def tanpa_kode(teks):
    return re.sub(r"`[^`\n]*`", "", re.sub(r"```.*?```", "", teks, flags=re.S))


def main():
    semua = berkas(); ada = set(semua); folder = {os.path.dirname(f) for f in semua} | {os.path.dirname(os.path.dirname(f)) for f in semua}
    isi = [f for f in semua if f.split("/")[0] in FOLDER_ISI and "/" in f and not f.endswith((".pyc",))]

    # 1. README tiap folder memuat semua berkas di folder itu
    buruk = set()
    for f in isi:
        d, nama = os.path.split(f)
        if nama == "README.md": continue
        rumah = d if d + "/README.md" in ada else os.path.dirname(d)   # fixtures/ ditulis di README induknya
        if rumah + "/README.md" not in ada: buruk.add(f"{d} tanpa README.md"); continue
        if not re.search(r"\]\(" + re.escape(os.path.relpath(f, rumah).replace(os.sep, "/")) + r"\)", baca(rumah + "/README.md")):
            buruk.add(f"{rumah}/README.md tidak menautkan {nama}")
    expect("tiap folder punya README yang memuat semua berkasnya", buruk)
    expect("README root menautkan tiap folder", {d for d in FOLDER_ISI if f"]({d}/README.md)" not in baca("README.md")})
    expect("tiap README folder menautkan ke atas",
           {f for f in semua if f.endswith("/README.md") and "](../" not in baca(f)})

    # 2. tautan relatif + jangkar (salinan beku di riwayat/ dilewati)
    buruk, jangkar = set(), {}
    for f in semua:
        if not f.endswith(".md"): continue
        teks = baca(f).split(PENANDA)[0]
        for tuj in re.findall(r"\]\((?!https?:|mailto:)([^)\s]+)\)", tanpa_kode(teks)):
            p, _, jk = tuj.partition("#")
            t = os.path.normpath(os.path.join(os.path.dirname(f), p)).replace(os.sep, "/") if p else f
            if t not in ada and t not in folder: buruk.add(f"{f} -> {tuj}"); continue
            if jk:
                if t not in jangkar: jangkar[t] = {slug(h) for h in re.findall(r"(?m)^#+ (.+)$", baca(t))}
                if jk not in jangkar[t]: buruk.add(f"{f} -> {tuj} (jangkar)")
    expect("tautan relatif dan jangkar hidup", buruk)

    # 3. path repo yang disebut dokumen/kode (riwayat = path lama, sengaja dilewati)
    buruk = set()
    pola = re.compile(r"(?<![\w/~.*>-])((?:scripts|references|templates|kasus|lapisan|dashboard|models|tests|riwayat)/[\w./-]+)")
    for f in semua:
        if f.startswith("riwayat/") or not f.endswith((".md", ".json", ".py", ".txt")): continue
        teks = baca(f)
        for m in pola.finditer(teks):
            if teks[m.end():m.end() + 1] in ("*", "<", "{"): continue   # pola, bukan satu berkas
            p = m.group(1).rstrip("./-")
            if p not in ada and p not in folder and p not in BUKAN_REPO: buruk.add(f"{f}: {p}")
    expect("path repo yang disebut dokumen dan kode nyata", buruk)

    # 3b. perintah berbentuk S/<berkas>.py atau {S}/<berkas>.py (S = scripts/) menunjuk script yang ada (v0.34.2)
    buruk = set()
    pola_s = re.compile(r"(?<![\w/.$-])\{?S\}?/([\w./-]+\.py)\b")
    for f in semua:
        if f.startswith("riwayat/") or not f.endswith((".md", ".json")): continue
        for m in pola_s.finditer(baca(f)):
            if "scripts/" + m.group(1) not in ada: buruk.add(f"{f}: S/{m.group(1)}")
    expect("perintah S/<script>.py menunjuk script yang ada", buruk)

    # 4. changelog: root <-> folder
    root = baca("changelog.md"); buruk = set(); versi = lambda s: tuple(int(x) for x in re.findall(r"\d+", s)[:3])
    baris = {m.group(1): m.group(0) for m in re.finditer(r"(?m)^\| \[?(v\d+\.\d+\.\d+[\w.-]*)\]?.*$", root)}
    for k in KOMPONEN:
        for v in re.findall(r"(?m)^## (v\d+\.\d+\.\d+)", baca(f"{k}/changelog.md")):
            if f"]({k}/changelog.md#" not in baris.get(v, ""): buruk.add(f"{k} {v} belum ada di changelog root")
    for v, b in baris.items():
        if versi(v) >= (0, 34, 0) and "/changelog.md#" not in b: buruk.add(f"{v} di root tanpa tautan changelog folder")
    expect("changelog root dan changelog folder saling menunjuk", buruk)
    lama = "".join(baca("riwayat/" + f).split(PENANDA, 1)[1] for f in RIWAYAT)
    expect("semua versi di riwayat ada di changelog root",
           {v for v in re.findall(r"(?m)^## (v\d+\.\d+\.\d+[\w.-]*)", lama) if v not in baris})
    expect("riwayat lama utuh (sha256 gabungan)",
           set() if hashlib.sha256(lama.encode("utf-8")).hexdigest() == SHA_RIWAYAT else {"isi riwayat/ berubah"})
    v = next(iter(baris))
    expect(f"versi terbaru ({v}) sama di SKILL.md dan README",
           {f for f, s in (("SKILL.md", f"# Clipper Ultimate — {v}\n"), ("README.md", f"**{v}**")) if s not in baca(f)})

    # 5. JSON tanpa kunci duplikat (nilai pertama hilang diam-diam) + akun.json whitelist
    buruk = set()
    for f in semua:
        if not f.endswith(".json"): continue
        def _dup(pairs, f=f):
            kunci = [k for k, _ in pairs]
            if len(kunci) != len(set(kunci)): buruk.add(f"{f}: kunci duplikat")
            return dict(pairs)
        try: json.loads(baca(f), object_pairs_hook=_dup)
        except ValueError: buruk.add(f"{f}: JSON rusak")
    expect("semua JSON repo tanpa kunci duplikat", buruk)
    akun_path = os.path.join(ROOT, "campaign-hunter", "akun.json")
    buruk = set()
    if os.path.isfile(akun_path):
        data = json.load(open(akun_path, encoding="utf-8"))
        rows = data.get("akun", []) if isinstance(data, dict) else data
        sah = {"nama", "media", "niche", "region_akun", "bahasa", "bahasa_pengaturan",
               "klaster", "kombinasi_rekomendasi"}
        for r in rows or []:
            if isinstance(r, dict) and set(r) - sah:
                buruk.add("akun.json kunci di luar whitelist: " + ",".join(sorted(set(r) - sah)))
    expect("campaign-hunter/akun.json hanya akun+niche+region/bahasa/klaster", buruk)

    print("\nSEMUA PASS" if not FAILS else f"\n{len(FAILS)} GAGAL: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
