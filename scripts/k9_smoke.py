#!/usr/bin/env python3
"""k9_smoke.py v0.9.0 [T] — uji ujung-ke-ujung SINTETIS jalur K9 (naskah -> adaptor -> VO sinus -> kartu -> SRT -> ledger -> project -> render 1920x1080 -> QC).
Bukan uji kualitas: isinya gambar uji + nada sinus. Membuktikan RANTAI SKRIP jalan pada durasi menit-an dan memberi angka waktu render.
Pakai (dari luar repo):  python3 -I k9_smoke.py --out DIR [--minutes 3] [--keep]
Waktu dinding ≈ 1× durasi video pada 2 CPU (still_fast) — 3 menit video ≈ 3–4 menit."""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import naskah_to_clipper as n2c, k9_tools as k9, qc_all

def sh(cmd, **kw):
    p = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if p.returncode: raise RuntimeError("gagal: " + " ".join(map(str, cmd))[:160] + "\n" + p.stderr[-500:])
    return p

def synth_naskah(n_id, n_bab=4):
    head = ("# Naskah: Uji sintetis K9\n\nFormat target: dokumenter pendek\nDurasi target: uji\nRegister: santai\n\nStatus: TERKUNCI (sintetis)\n\n"
            "## Peta beat\n\n| Bab | Tekanan masuk | Peristiwa (satu) |\n|---|---|---|\n" + "".join(f"| {b} · Bagian {b} | 2 | peristiwa uji {b} |\n" for b in range(1, n_bab + 1)) +
            "\n## Tabel baris per beat\n\n| ID | Bab/Segmen | Narasi / Dialog | Catatan sutradara | Niat visual | Sumber | Kata | Est. dtk |\n|---|---|---|---|---|---|---|---|\n")
    rows = []
    for i in range(1, n_id + 1):
        bab = 1 + (i - 1) * n_bab // n_id
        text = f"Ini kalimat uji nomor {i} yang cukup panjang untuk mengisi sekitar enam detik suara sintetis. Kalimat kedua menambahkan angka {i * 7} dan sebab uji."
        rows.append(f"| S{i:02d} | {bab} | {text} | dominan: tenang | gambar generate: pemandangan uji {i}; zoom pelan | F{i} | 24 | 10,3 |")
    return head + "\n".join(rows) + "\n"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--minutes", type=float, default=3.0); ap.add_argument("--keep", action="store_true"); a = ap.parse_args()
    d = os.path.abspath(a.out); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); T = {}
    def tick(k, t0): T[k] = round(time.time() - t0, 1); print(f"  [{k}] {T[k]} dtk")
    n_id = max(4, int(round(a.minutes * 60 / 10.3)))
    # 1 naskah -> konversi (estimasi) -> VO sinus per unit -> konversi terukur -> kartu -> SRT
    t0 = time.time(); md = os.path.join(d, "naskah-uji.md"); open(md, "w", encoding="utf-8").write(synth_naskah(n_id))
    r = n2c.convert(open(md, encoding="utf-8").read(), None); vo = os.path.join(d, "vo"); os.makedirs(vo)
    for u, g in zip(r["naskah_index.json"], r["script_cards.json"]["groups"]):
        dur = [x for x in r["shot_plan.json"]["ids"] if x["id"] == u["id"]][0]["vo"][0]; du = dur["akhir_s"] - dur["mulai_s"]
        sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"sine=f=220:d={du:.3f}:r=24000", "-c:a", "pcm_s16le", os.path.join(vo, u["unit"] + ".wav")])
    conv = os.path.join(d, "conv"); sh([sys.executable, os.path.join(HERE, "naskah_to_clipper.py"), md, "--out", conv, "--vo-dir", os.path.join(d, "vo"), "--max-shot-s", "5"])
    sh([sys.executable, os.path.join(HERE, "pause_anchor.py"), "--script", os.path.join(conv, "script_cards.json"), "--out", os.path.join(conv, "cards.json")], cwd=d)
    cards = json.load(open(os.path.join(conv, "cards.json"))); cards = cards["cards"] if isinstance(cards, dict) else cards
    open(os.path.join(conv, "teks.srt"), "w", encoding="utf-8").write(k9.make_srt(cards)); open(os.path.join(conv, "teks.vtt"), "w", encoding="utf-8").write(k9.make_srt(cards, vtt=True))
    tick("naskah->kartu->SRT", t0)
    # 2 aset sintetis (gambar 2400x1600 JPG) + ledger + shot plan terisi
    t0 = time.time(); plan = json.load(open(os.path.join(conv, "shot_plan.json"))); shots = [s for it in plan["ids"] for s in it["shots"]]
    ad = os.path.join(d, "aset"); os.makedirs(ad); led = {"aset": []}
    for k, s in enumerate(shots):
        fn = f"a{k:03d}.jpg"; sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"testsrc2=s=2400x1600:r=1:d=1,hue=h={(k * 23) % 360}", "-frames:v", "1", os.path.join(ad, fn)])
        sha = hashlib.sha256(open(os.path.join(ad, fn), "rb").read()).hexdigest()
        led["aset"].append({"id": f"A{k:03d}", "jenis": "still", "sumber_kelas": "buatan_sendiri", "lisensi": "buatan-sendiri", "berkas": fn, "sha256": sha, "ai_generated": False})
        s["aset"] = f"A{k:03d}"; s["narasi_menambah"] = "angka dan sebab uji yang tidak terlihat di layar"; s["gerak"] = "ken_burns"
    plan["hook_akhir_id"], plan["premis_akhir_id"] = "S01", "S02"
    json.dump(led, open(os.path.join(d, "aset_ledger.json"), "w"), indent=1); json.dump(plan, open(os.path.join(conv, "shot_plan.json"), "w"), indent=1)
    lres, _ = k9.check_ledger(led, ad); cres = k9.check_coverage(plan, led, "final")
    print("  ledger:", [(x["id"], x["status"]) for x in lres]); print("  coverage:", [(x["id"], x["status"]) for x in cres])
    tick("aset+ledger+coverage", t0)
    # 3 project + render
    t0 = time.time(); bed = os.path.join(d, "bed.wav")
    sh(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"anoisesrc=color=brown:d={plan['durasi_estimasi_s'] + 5:.0f}:r=48000", "-af", "lowpass=f=300,volume=0.2", "-c:a", "pcm_s16le", bed])
    sc = json.load(open(os.path.join(conv, "script_cards.json")))
    prj, probs = k9.build_project(plan, led, ad, sc, music=bed); assert not probs, probs
    prj["out"] = os.path.join(d, "final.mp4"); prj["work"] = os.path.join(d, "work")
    pj = os.path.join(d, "project.json"); json.dump(prj, open(pj, "w"), indent=1)
    tick("project.json", t0); t0 = time.time()
    p = subprocess.run([sys.executable, os.path.join(HERE, "render.py"), "--config", pj], capture_output=True, text=True, cwd=d)
    tick("render", t0)
    if p.returncode: print(p.stderr[-1500:]); sys.exit(1)
    dur = float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", prj["out"]]).stdout)
    print(f"  final.mp4: {dur:.1f} dtk; {os.path.getsize(prj['out']) / 1e6:.1f} MB; rasio waktu render/durasi = {T['render'] / dur:.2f}")
    # 4 QC
    t0 = time.time(); q = subprocess.run([sys.executable, os.path.join(HERE, "qc_all.py"), "--video", prj["out"], "--project", pj, "--duration-range", f"{dur - 5:.0f},{dur + 5:.0f}",
                                          "--target-lufs", "-16", "--tp-max", "-1.0", "--bitrate", "8", "--out", os.path.join(d, "qc.json")], capture_output=True, text=True)
    print(q.stdout); tick("qc_all", t0)
    ch, probs = k9.make_chapters(plan); print("chapters:\n" + ch, "\nmasalah chapter:", probs)
    json.dump({"waktu_dtk": T, "durasi_final_dtk": dur, "n_shot": len(shots), "n_kartu": len(cards), "qc_rc": q.returncode}, open(os.path.join(d, "smoke_hasil.json"), "w"), indent=1)
    if not a.keep: shutil.rmtree(os.path.join(d, "work"), ignore_errors=True)
    sys.exit(0 if q.returncode == 0 else 1)

if __name__ == "__main__":
    main()
