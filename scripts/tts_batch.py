#!/usr/bin/env python3
"""tts_batch.py v0.9.0 [T] — jalankan TTS per unit suara (naskah_index.json) dan ukur pace. PERINTAH TTS DAPAT DIATUR (bukan Helio terkunci).
Urutan sumber perintah (yang pertama ada menang):
  1. --tts-cmd '<perintah>' atau --tts-cmd-json '["prog","arg",...]'
  2. env CLIPPER_TTS_CMD (string) / CLIPPER_TTS_CMD_JSON (daftar JSON — disarankan di Windows)
  3. project.json (--project) kunci `vo.tts_cmd` (daftar atau string) [+ `vo.tts_stdin`, `vo.lang`, `vo.voice`]
  4. DEFAULT = Helio (hanya bila /opt/hatch/bin/tts ada): /opt/hatch/bin/tts speak --language {lang} --voice avocado_v2:MAI_03 --text-stdin --output {out}
Penampung (placeholder) dalam argumen: {text} (teks inline) · {text_file} (berkas UTF-8 sementara) · {out} (wav keluaran) · {lang} · {voice} · {unit}.
Teks dikirim lewat stdin bila `--stdin` / `vo.tts_stdin: true` / perintah memuat `--text-stdin`. TIDAK memakai shell (tanpa shell=True) — string dipecah dengan shlex
(posix di Linux/macOS; non-posix di Windows — di Windows lebih aman memakai daftar JSON).
Pakai (dari luar repo): python3 -I tts_batch.py --index conv/naskah_index.json --out-dir vo --lang id [--project project.json] [--only S01,S02] [--dry-run]
Keluaran: <out-dir>/<unit>.wav + <out-dir>/vo_ukur.json (durasi + pace kata/dtk per unit dan agregat; CATATAN: pace berguna bila >= 20 unit, lock #45).
Setelah selesai: jalankan ulang naskah_to_clipper.py dengan --vo-dir (durasi terukur)."""
import argparse, json, os, re, shlex, subprocess, sys, tempfile

HELIO = ["/opt/hatch/bin/tts", "speak", "--language", "{lang}", "--voice", "avocado_v2:MAI_03", "--text-stdin", "--output", "{out}"]

def resolve_cmd(a, project=None):
    """-> (daftar argumen, sumber, stdin?)"""
    stdin = bool(a.stdin)
    if a.tts_cmd_json: return json.loads(a.tts_cmd_json), "--tts-cmd-json", stdin
    if a.tts_cmd: return shlex.split(a.tts_cmd, posix=(os.name != "nt")), "--tts-cmd", stdin
    if os.environ.get("CLIPPER_TTS_CMD_JSON"): return json.loads(os.environ["CLIPPER_TTS_CMD_JSON"]), "env CLIPPER_TTS_CMD_JSON", stdin
    if os.environ.get("CLIPPER_TTS_CMD"): return shlex.split(os.environ["CLIPPER_TTS_CMD"], posix=(os.name != "nt")), "env CLIPPER_TTS_CMD", stdin
    vo = (project or {}).get("vo") or {}
    if vo.get("tts_cmd"):
        c = vo["tts_cmd"]; return (c if isinstance(c, list) else shlex.split(c, posix=(os.name != "nt"))), "project.json vo.tts_cmd", stdin or bool(vo.get("tts_stdin"))
    if os.path.exists(HELIO[0]): return list(HELIO), "default Helio (/opt/hatch/bin/tts)", True
    return None, "tidak ada", False

def fill(cmd, **kv):
    out = []
    for x in cmd:
        for k, v in kv.items(): x = x.replace("{" + k + "}", str(v))
        out.append(x)
    return out

def dur(path):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    try: return float(p.stdout.strip())
    except Exception: return None

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--index", required=True); ap.add_argument("--out-dir", required=True); ap.add_argument("--lang", default=None); ap.add_argument("--voice", default=None)
    ap.add_argument("--project"); ap.add_argument("--tts-cmd"); ap.add_argument("--tts-cmd-json"); ap.add_argument("--stdin", action="store_true")
    ap.add_argument("--only"); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--texts", help="naskah.txt (baris ke-n = unit ke-n); default: sebelah naskah_index.json")
    a = ap.parse_args()
    proj = json.load(open(a.project, encoding="utf-8")) if a.project else None
    idx = json.load(open(a.index, encoding="utf-8")); tp = a.texts or os.path.join(os.path.dirname(os.path.abspath(a.index)), "naskah.txt")
    lines = open(tp, encoding="utf-8").read().rstrip("\n").split("\n")
    if len(lines) != len(idx): sys.exit(f"naskah.txt ({len(lines)} baris) tidak cocok dengan naskah_index.json ({len(idx)} unit)")
    vo = (proj or {}).get("vo") or {}; lang = a.lang or vo.get("lang") or "id"; voice = a.voice or vo.get("voice") or ""
    cmd, src, stdin = resolve_cmd(a, proj)
    if not cmd: sys.exit("perintah TTS tidak ditemukan: set --tts-cmd(-json), env CLIPPER_TTS_CMD(_JSON), atau project.json vo.tts_cmd (lihat --help)")
    if any("--text-stdin" in x for x in cmd): stdin = True
    print(f"TTS: {src}: {shlex.join(cmd)}  (stdin={stdin}, lang={lang})")
    only = set(a.only.split(",")) if a.only else None
    os.makedirs(a.out_dir, exist_ok=True); rows = []
    for it, text in zip(idx, lines):
        if only and it["unit"] not in only: continue
        outp = os.path.join(a.out_dir, it["unit"] + ".wav")
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as tf: tf.write(text + "\n"); tfn = tf.name
        try:
            full = fill(cmd, text=text, text_file=tfn, out=outp, lang=lang, voice=voice, unit=it["unit"])
            if a.dry_run: print("$", shlex.join(full)); continue
            p = subprocess.run(full, input=(text + "\n") if stdin else None, capture_output=True, text=True)
            if p.returncode or not os.path.exists(outp): sys.exit(f"TTS gagal pada {it['unit']} (rc {p.returncode}): {(p.stderr or '')[-400:]}")
        finally:
            os.unlink(tfn)
        d = dur(outp); n = len(re.findall(r"\w+", text))
        rows.append({"unit": it["unit"], "kata": n, "durasi_dtk": d, "kata_per_dtk": round(n / d, 3) if d else None})
        print(f"  {it['unit']}: {n} kata, {d:.2f} dtk" if d else f"  {it['unit']}: durasi tak terbaca")
    if rows:
        ok = [r for r in rows if r["durasi_dtk"]]; tw, td = sum(r["kata"] for r in ok), sum(r["durasi_dtk"] for r in ok)
        rep = {"sumber_perintah": src, "lang": lang, "voice": voice, "n_unit": len(rows), "pace_kata_per_dtk": round(tw / td, 3) if td else None,
               "cukup_untuk_kalibrasi": len(ok) >= 20, "catatan": "pace sah sebagai kalibrasi lock #45 bila >= 20 unit dan telinga user menerima di G-HUMAN [T]; ukur ulang per suara/bahasa", "unit": rows}
        json.dump(rep, open(os.path.join(a.out_dir, "vo_ukur.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"pace agregat: {rep['pace_kata_per_dtk']} kata/dtk dari {len(ok)} unit" + ("" if rep["cukup_untuk_kalibrasi"] else " (< 20 unit: belum cukup untuk kalibrasi)"))

if __name__ == "__main__":
    main()
