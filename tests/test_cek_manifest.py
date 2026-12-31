#!/usr/bin/env python3
"""test_cek_manifest.py — uji peta manifest (fase 2 semua pintu). Tanpa jaringan.

Positif: peta repo ini hijau, tampil K1-K10/campaign/hunter berjalur absolut.
Negatif (harus merah): script palsu, flag palsu, kutipan status diubah,
script di scripts/ yang tidak terdaftar di katalog.
  python3 test_cek_manifest.py   (exit 1 bila ada FAIL)
"""
import json, os, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import _jalur
import cek_manifest as cm

ROOT = cm.akar_bawaan()
FAILS = []


def expect(nama, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" ({detail})"))
    if not ok:
        FAILS.append(nama)


def salinan():
    """Salinan minimal repo di /tmp: manifest + SKILL.md asli + stub file yang
    dirujuk + symlink semua *.py scripts/ dan tests/ (help tetap jalan, repo asli utuh)."""
    tmp = tempfile.mkdtemp(prefix="cek-manifest-")
    shutil.copy(os.path.join(ROOT, "manifest.json"), tmp)
    shutil.copy(os.path.join(ROOT, "SKILL.md"), tmp)
    k1_rel = os.path.join("kasus", "K1-trailer", "manifest.json")
    root_m = json.load(open(os.path.join(ROOT, "manifest.json"), encoding="utf-8"))
    dirujuk = {"SKILL.md"}
    for pintu in root_m["pintu"]:
        rel = pintu["manifest"]
        os.makedirs(os.path.join(tmp, os.path.dirname(rel)), exist_ok=True)
        shutil.copy(os.path.join(ROOT, rel), os.path.join(tmp, rel))
        m = json.load(open(os.path.join(ROOT, rel), encoding="utf-8"))
        dirujuk |= {m["resep"], m["status_validasi"]["sumber"]}
        dirujuk |= {b["file"] for b in m["baca"]} | set(m["templat"])
    for rel in sorted(dirujuk):
        p = os.path.join(tmp, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        if not os.path.exists(p):
            shutil.copy(os.path.join(ROOT, rel), p)
    for jalur in [j for js in cm._di_disk(ROOT).values() for j in js]:
        os.makedirs(os.path.dirname(os.path.join(tmp, jalur)), exist_ok=True)
        os.symlink(os.path.join(ROOT, jalur), os.path.join(tmp, jalur))
    return tmp, k1_rel


def ubah_k1(tmp, k1_rel, fn):
    p = os.path.join(tmp, k1_rel)
    m = json.load(open(p, encoding="utf-8"))
    fn(m)
    json.dump(m, open(p, "w", encoding="utf-8"), ensure_ascii=False)


def main():
    galat = cm.cek(ROOT)
    expect("peta repo ini hijau (cek)", galat == [], "; ".join(galat))
    teks = cm.tampil(ROOT, "K1")
    expect("tampil K1 jalur absolut, tanpa {S}",
           _jalur.S("render.py") in teks and "{S}" not in teks)
    expect("tampil K1 memuat belum_pasti [T]", "Belum pasti" in teks)
    root_m = json.load(open(os.path.join(ROOT, "manifest.json"), encoding="utf-8"))
    aktif = [p["id"] for p in root_m["pintu"] if p["status"] == "aktif"]
    expect("semua pintu aktif K1-K10+campaign+hunter",
           aktif == ["K1", "K2", "K3", "K4", "K5", "K6", "K7", "K8", "K9", "K10",
                     "campaign", "hunter"], str(aktif))
    for pid in aktif:
        t = cm.tampil(ROOT, pid)
        expect(f"tampil {pid} jalur absolut, tanpa {{S}}",
               os.path.join(ROOT, "scripts") in t and "{S}" not in t
               and "Belum pasti" in t)

    # N3 langkah 3: perintah pra-upload terdokumentasi harus lengkap, posting_gate di pintu campaign.
    camp_m = json.load(open(os.path.join(ROOT, "lapisan", "campaign", "manifest.json"), encoding="utf-8"))
    pra = [s["perintah"] for s in camp_m["script"] if "campaign_rules_check.py" in s["perintah"] and "--tahap produksi" not in s["perintah"]]
    wajib_flag = ("--video", "--caption", "--platform", "--qc", "--brief-audit", "--gerbang", "--ledger", "--grup", "--ledger-posting", "--delegasi", "--brief")
    expect("N3 perintah pra-upload manifest campaign memuat flag lengkap",
           bool(pra) and all(f in pra[0] for f in wajib_flag), str(pra))
    expect("N3 posting_gate.py ada di pintu campaign",
           any("posting_gate.py" in s["perintah"] for s in camp_m["script"]), str([s["perintah"] for s in camp_m["script"]]))
    skill = open(os.path.join(ROOT, "SKILL.md"), encoding="utf-8").read()
    baris_pra = [b for b in skill.splitlines() if "campaign_rules_check.py" in b and "--rules" in b and "--tahap produksi" not in b]
    expect("N3 perintah pra-upload SKILL.md §8 memuat flag lengkap",
           bool(baris_pra) and all(f in baris_pra[0] for f in wajib_flag), str(baris_pra[:1]))

    tmp, k1_rel = salinan()
    try:
        expect("salinan uji hijau sebelum dimutasi", cm.cek(tmp) == [],
               "; ".join(cm.cek(tmp)))

        ubah_k1(tmp, k1_rel, lambda m: m["script"].append(
            {"tahap": "S8", "status": "inti", "syarat": "uji negatif",
             "perintah": "python3 {S}/script_palsu.py --config project.json"}))
        g = cm.cek(tmp)
        expect("NEGATIF script palsu merah", any("script_palsu" in x for x in g), "; ".join(g))
        shutil.copy(os.path.join(ROOT, k1_rel), os.path.join(tmp, k1_rel))

        ubah_k1(tmp, k1_rel, lambda m: m["script"].__setitem__(3, dict(
            m["script"][3], perintah="python3 {S}/render-qc/render.py --config project.json --flag-palsu")))
        g = cm.cek(tmp)
        expect("NEGATIF flag palsu merah", any("--flag-palsu" in x for x in g), "; ".join(g))
        shutil.copy(os.path.join(ROOT, k1_rel), os.path.join(tmp, k1_rel))

        ubah_k1(tmp, k1_rel, lambda m: m["status_validasi"].__setitem__(
            "kutipan", m["status_validasi"]["kutipan"] + " dan submission-valid"))
        g = cm.cek(tmp)
        expect("NEGATIF kutipan status diubah merah",
               any("kutipan" in x for x in g), "; ".join(g))
        shutil.copy(os.path.join(ROOT, k1_rel), os.path.join(tmp, k1_rel))

        open(os.path.join(tmp, "scripts", "script_tak_terdaftar.py"), "w").write("# uji\n")
        g = cm.cek(tmp)
        expect("NEGATIF script tak terdaftar merah",
               any("script_tak_terdaftar" in x for x in g), "; ".join(g))
        os.remove(os.path.join(tmp, "scripts", "script_tak_terdaftar.py"))

        expect("salinan hijau lagi sesudah mutasi dibatalkan", cm.cek(tmp) == [],
               "; ".join(cm.cek(tmp)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print("\nSEMUA PASS" if not FAILS else f"\n{len(FAILS)} GAGAL: {FAILS}")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
