#!/usr/bin/env python3
"""cek_manifest.py — penjaga peta per use case (manifest.json root + kasus/*/manifest.json).

Plan: riset/plan-tata-repo-per-use-case-opus-2026-12-28.md fase 1 (pilot K1).
Script produksi ada di scripts/<kelompok>/ dan uji di tests/ (v0.34.0); katalog
root mencatat `jalur` tiap script, manifest pintu memakai {S}/<kelompok>/<nama>.py.
Peta yang menyebut file, flag, atau kutipan status yang tidak cocok dengan repo = merah.

Pakai:
  python3 scripts/cek_manifest.py cek            periksa seluruh peta (exit 1 bila ada FAIL)
  python3 scripts/cek_manifest.py tampil K1      cetak pintu K1 dengan jalur absolut
  (--root DIR untuk menguji salinan repo lain; bawaan = folder induk scripts/ ini)
"""
import argparse, json, os, re, shlex, subprocess, sys

STATUS_SCRIPT = {"inti", "opt-in", "uji", "modul", "warisan"}
# Nilai flag ambang Hunter yang wajib sama dengan bawaan script (review Sonnet
# 28 Des 2026: cek nama flag saja tidak menangkap angka basi 1000 di manifest).
NILAI_FLAG_WAJIB = {"--views-gate": "2000", "--views-realistis": "2000",
                    "--views-median-ev": "1000", "--min-budget-usd": "150"}
FIELD_PINTU = ["id", "nama", "jenis", "pakai_bila", "bukan_bila", "status_validasi",
               "resep", "baca", "teknik", "script", "jangan_pakai", "templat",
               "qc", "larangan", "belum_pasti"]


def akar_bawaan():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _muat(path, galat, label):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        galat.append(f"{label}: tidak bisa dibaca sebagai JSON ({e})")
        return None


def _di_disk(root):
    """{nama: [jalur relatif]} semua *.py di scripts/ dan tests/ (termasuk subfolder)."""
    hasil = {}
    for awal in ("scripts", "tests"):
        for d, sub, berkas in os.walk(os.path.join(root, awal), followlinks=True):
            sub[:] = sorted(x for x in sub if x != "__pycache__")
            for f in sorted(berkas):
                if f.endswith(".py"):
                    hasil.setdefault(f, []).append(
                        os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/"))
    return hasil


def _ada(root, rel):
    return os.path.isfile(os.path.join(root, rel))


def _flag_help(script_path, sub=None):
    """Flag --xxx yang disebut --help script (atau subcommand-nya). None bila --help gagal."""
    cmd = [sys.executable, script_path] + ([sub] if sub else []) + ["--help"]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    except Exception:
        return None
    if r.returncode != 0:
        return None
    return set(re.findall(r"--[a-z0-9][a-z0-9-]*", r.stdout + r.stderr))


def _cek_perintah(root, katalog, perintah, label, galat, cache_help):
    try:
        token = shlex.split(perintah)
    except ValueError as e:
        galat.append(f"{label}: perintah tidak terparse ({e}): {perintah}")
        return
    idx = [i for i, t in enumerate(token) if t.startswith("{S}/") and t.endswith(".py")]
    if not idx:
        # Satu pengecualian sah: biner TTS Helio bawaan K2 (lock #45).
        if token and token[0] == "/opt/hatch/bin/tts":
            return
        galat.append(f"{label}: perintah tanpa script {{S}}/*.py: {perintah}")
        return
    i = idx[0]
    nama = os.path.basename(token[i])
    if nama not in katalog:
        galat.append(f"{label}: script {nama} tidak ada di katalog root manifest")
    rel = "scripts/" + token[i][len("{S}/"):]
    path = os.path.join(root, *rel.split("/"))
    if not os.path.isfile(path):
        galat.append(f"{label}: script {nama} tidak ada di {rel}")
        return
    # subcommand: token kata sesudah script (boleh sesudah flag global, mis.
    # campaign_tracker.py --ledger x pending) yang --help-nya benar-benar jalan;
    # nilai flag/argumen posisional gagal --help dan dilewati. Flag sah = gabungan
    # --help script + --help subcommand.
    sub = None
    for t in token[i + 1:]:
        if re.fullmatch(r"[a-z][a-z-]*", t):
            kunci_c = (nama, t)
            if kunci_c not in cache_help:
                cache_help[kunci_c] = _flag_help(path, t)
            if cache_help[kunci_c] is not None:
                sub = t
                break
    kunci = (nama, None)
    if kunci not in cache_help:
        cache_help[kunci] = _flag_help(path)
    flag_sah = cache_help[kunci]
    if flag_sah is not None and sub:
        sebelum = token[i + 1:token.index(sub, i + 1)] if sub in token[i + 1:] else []
        flag_sah = cache_help[(nama, sub)] | {t.split("=")[0] for t in sebelum if t.startswith("--")}
    if flag_sah is None:
        galat.append(f"{label}: --help {nama} gagal dijalankan, flag tidak bisa diverifikasi")
        return
    for i, t in enumerate(token):
        if t.startswith("--"):
            flag_n, _, nilai = t.partition("=")
            if flag_n in NILAI_FLAG_WAJIB:
                v = nilai or (token[i + 1] if i + 1 < len(token) else "")
                if v != NILAI_FLAG_WAJIB[flag_n]:
                    galat.append(f"{label}: nilai {flag_n} {v!r} != bawaan {NILAI_FLAG_WAJIB[flag_n]} (angka basi?)")
    for t in token:
        if t.startswith("--"):
            flag = t.split("=")[0]
            if flag not in flag_sah:
                galat.append(f"{label}: flag {flag} tidak ada di --help {nama}"
                             + (f" {sub}" if sub else ""))


def cek(root):
    """-> daftar galat (kosong = peta cocok dengan repo)."""
    galat = []
    root_m = _muat(os.path.join(root, "manifest.json"), galat, "manifest.json root")
    if root_m is None:
        return galat
    pintu = root_m.get("pintu") or []
    katalog = root_m.get("katalog_script") or {}

    # katalog: semua *.py di scripts/ + tests/ terdaftar, semua entri nyata dan lengkap
    di_disk = _di_disk(root)
    for nama in sorted(set(di_disk) - set(katalog)):
        galat.append(f"katalog: {di_disk[nama][0]} tidak terdaftar di manifest.json root")
    for nama, info in sorted(katalog.items()):
        if nama not in di_disk:
            galat.append(f"katalog: {nama} terdaftar tetapi tidak ada di scripts/ atau tests/")
        elif di_disk[nama] != [(info or {}).get("jalur")]:
            galat.append(f"katalog: {nama} jalur {(info or {}).get('jalur')!r} "
                         f"!= letak di disk {di_disk[nama]}")
        for field in ("peran", "status", "venv"):
            if not str((info or {}).get(field) or "").strip():
                galat.append(f"katalog: {nama} field {field} kosong")
        if (info or {}).get("status") not in STATUS_SCRIPT:
            galat.append(f"katalog: {nama} status {(info or {}).get('status')!r} "
                         f"bukan salah satu {sorted(STATUS_SCRIPT)}")

    ids = [p.get("id") for p in pintu]
    wajib = ["K1","K2","K3","K4","K5","K6","K7","K8","K9","K10","campaign","hunter"]
    if ids != wajib:
        galat.append(f"pintu: daftar wajib {wajib}, ditemukan {ids}")
    for pid in sorted({x for x in ids if ids.count(x) > 1}):
        galat.append(f"pintu: id {pid} ganda")
    jalur_belum = {p.get("manifest") for p in pintu if p.get("status") == "belum_dibuat"}

    cache_help = {}
    for p in pintu:
        label = f"pintu {p.get('id')}"
        rel = p.get("manifest") or ""
        if p.get("status") == "belum_dibuat":
            if _ada(root, rel):
                galat.append(f"{label}: ditandai belum_dibuat tetapi {rel} sudah ada; "
                             "naikkan statusnya jadi aktif")
            continue
        if p.get("status") != "aktif":
            galat.append(f"{label}: status {p.get('status')!r} bukan aktif/belum_dibuat")
            continue
        if not _ada(root, rel):
            galat.append(f"{label}: manifest {rel} tidak ada")
            continue
        m = _muat(os.path.join(root, rel), galat, rel)
        if m is None:
            continue
        for field in FIELD_PINTU:
            if field not in m:
                galat.append(f"{label}: field wajib {field} hilang")
        if m.get("id") != p.get("id"):
            galat.append(f"{label}: id manifest {m.get('id')!r} != id pintu root")
        sv = m.get("status_validasi") or {}
        sumber = sv.get("sumber") or ""
        if not _ada(root, sumber):
            galat.append(f"{label}: sumber status_validasi {sumber} tidak ada")
        else:
            teks = open(os.path.join(root, sumber), encoding="utf-8").read()
            if not sv.get("kutipan") or sv["kutipan"] not in teks:
                galat.append(f"{label}: kutipan status_validasi tidak ditemukan persis di {sumber}")
        if not _ada(root, m.get("resep") or ""):
            galat.append(f"{label}: resep {m.get('resep')} tidak ada")
        for b in m.get("baca") or []:
            if not _ada(root, b.get("file") or ""):
                galat.append(f"{label}: baca {b.get('file')} tidak ada")
        for t in m.get("templat") or []:
            if not _ada(root, t):
                galat.append(f"{label}: templat {t} tidak ada")
        if not m.get("script"):
            galat.append(f"{label}: script kosong")
        for s in m.get("script") or []:
            _cek_perintah(root, katalog, s.get("perintah") or "",
                          f"{label} tahap {s.get('tahap')}", galat, cache_help)
        for j in m.get("jangan_pakai") or []:
            for nama in re.findall(r"[\w-]+\.py", j.get("script") or ""):
                if nama not in katalog:
                    galat.append(f"{label}: jangan_pakai menyebut {nama} yang tidak di katalog")
        for bp in m.get("belum_pasti") or []:
            if not bp.get("butir") or not bp.get("bukti"):
                galat.append(f"{label}: belum_pasti tanpa butir/bukti: {bp}")
        lap = (m.get("lapisan") or {}).get("pintu")
        if lap and lap not in jalur_belum and not _ada(root, lap):
            galat.append(f"{label}: pintu lapisan {lap} tidak ada dan tidak ditandai belum_dibuat")
    return galat


def tampil(root, pid):
    """Teks pintu satu tipe dengan jalur absolut (benar dari salinan mana pun)."""
    root_m = json.load(open(os.path.join(root, "manifest.json"), encoding="utf-8"))
    pintu = {p["id"]: p for p in root_m.get("pintu") or []}
    if pid not in pintu:
        raise SystemExit(f"pintu {pid} tidak dikenal; ada: {', '.join(sorted(pintu))}")
    p = pintu[pid]
    if p.get("status") != "aktif":
        return (f"{pid} {p.get('nama')}: pintu belum dibuat (status {p.get('status')}, "
                f"rencana {os.path.join(root, p.get('manifest') or '')}). "
                "Pakai SKILL.md §4 + resep kasus/ atau lapisan/ sampai pintunya dibuat.")
    m = json.load(open(os.path.join(root, p["manifest"]), encoding="utf-8"))
    S = os.path.join(root, "scripts")
    abs_ = lambda rel: os.path.join(root, rel)
    baris = [f"# {m['id']} — {m['nama']} ({m['jenis']})",
             f"manifest: {abs_(p['manifest'])}",
             f"resep: {abs_(m['resep'])}",
             f"status validasi: \"{m['status_validasi']['kutipan']}\" ({abs_(m['status_validasi']['sumber'])})",
             "", "Pakai bila:"] + [f"- {x}" for x in m["pakai_bila"]] \
        + ["Bukan bila:"] + [f"- {x['jika']} -> {x['ke']}" for x in m["bukan_bila"]] \
        + ["", "Baca:"] + [f"- {abs_(b['file'])} {b.get('bagian','')} ({b.get('kapan','')})"
                           for b in m["baca"]] \
        + ["", "Teknik:"] + [f"- {k}: {v}" for k, v in m["teknik"].items()] \
        + ["", "Script (berurutan):"] \
        + [f"- [{s['tahap']}/{s['status']}] {s['perintah'].replace('{S}', S)}"
           f"  # {s.get('syarat','')}" for s in m["script"]] \
        + ["", "Jangan pakai:"] + [f"- {j['script']}: {j['alasan']}" for j in m["jangan_pakai"]] \
        + ["", "Templat:"] + [f"- {abs_(t)}" for t in m["templat"]] \
        + ["", f"QC gate: {', '.join(m['qc']['gate'])}; khusus: {m['qc'].get('khusus','')}"] \
        + [f"- lolos bila: {x}" for x in m["qc"].get("lolos_bila") or []] \
        + ["", "Larangan:"] + [f"- {x}" for x in m["larangan"]] \
        + ["", "Belum pasti [T] (jangan diputus sendiri):"] \
        + [f"- {b['butir']} (bukti: {b['bukti']})" for b in m["belum_pasti"]]
    if m.get("lapisan"):
        baris += ["", f"Lapisan: bila {m['lapisan']['bila']} -> {abs_(m['lapisan']['pintu'])}"]
    return "\n".join(baris)


def main():
    ap = argparse.ArgumentParser(description="cek/tampil manifest per use case")
    ap.add_argument("aksi", choices=["cek", "tampil"])
    ap.add_argument("pintu", nargs="?", help="id pintu untuk tampil, mis. K1")
    ap.add_argument("--root", default=akar_bawaan())
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    if a.aksi == "tampil":
        if not a.pintu:
            ap.error("tampil butuh id pintu, mis. tampil K1")
        print(tampil(root, a.pintu))
        return 0
    galat = cek(root)
    for g in galat:
        print(f"FAIL {g}")
    if galat:
        print(f"\n{len(galat)} FAIL")
        return 1
    root_m = json.load(open(os.path.join(root, "manifest.json"), encoding="utf-8"))
    aktif = [p["id"] for p in root_m["pintu"] if p["status"] == "aktif"]
    belum = [p["id"] for p in root_m["pintu"] if p["status"] == "belum_dibuat"]
    print(f"PASS peta cocok: {len(root_m['katalog_script'])} script terdaftar, "
          f"pintu aktif {aktif}, belum dibuat {belum}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
