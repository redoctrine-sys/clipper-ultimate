#!/usr/bin/env python3
"""naskah_to_clipper.py [T: belum divalidasi produksi] — adaptor script-forge -> clipper (K9 Edutainment/dokumenter).

Membaca `naskah-<slug>.md` keluaran skill script-forge (§10: tabel `ID | Bab | Narasi / Dialog | Catatan sutradara | Niat visual | Sumber | Kata | Est. dtk`,
opsional bagian `## Naskah bersih untuk TTS`) dan menulis ke direktori --out:
  naskah.txt          teks bersih siap-TTS, SATU BARIS PER UNIT SUARA (unit = ID; ID yang punya `[HENING ...]` di tengah dibelah jadi S10_1, S10_2 — warisan format v1;
                      format resmi v2 menulis jeda sebagai tag `jeda=` di blok tag Catatan sutradara, dan tag itu yang mengisi `jeda_sesudah_dtk`).
                      Tanpa penanda, tanpa arahan — sah sebagai `--script` untuk sub_voice_check.py.
  naskah_index.json   baris ke-n naskah.txt = unit apa (ID, berkas VO yang diharapkan, jeda sesudah).
  script_cards.json   masukan `pause_anchor.py --script` (timing prop; satu grup per unit; `audio` = <vo-dir>/<unit>.wav; offset = jam kumulatif).
  shot_plan.json      kerangka rencana shot dari kolom `Niat visual` (belum final: aset, lisensi, label AI diisi produser) + bab/chapter.
  konversi_laporan.json  peringatan, status kunci naskah, jumlah, sha256 sumber.

DURASI: bila <vo-dir>/<unit>.wav ada -> diukur (ffprobe); bila belum -> pakai `Est. dtk` dan ditandai `_estimasi: true`.
Alur benar: (1) jalankan sekali (estimasi) -> (2) TTS per baris naskah.txt -> `vo/<unit>.wav` -> (3) jalankan ULANG dengan --vo-dir (durasi terukur) -> (4) pause_anchor.
GERBANG MASUK: naskah harus berstatus TERKUNCI (gerbang persetujuan script-forge §7.4). Berstatus BELUM -> berhenti (rc 2) kecuali --allow-unlocked (hanya untuk uji).
Pakai (dari luar repo): python3 -I naskah_to_clipper.py naskah-<slug>.md --out DIR [--vo-dir vo] [--gap 0.35] [--lead 0.5] [--max-shot-s 8] [--allow-unlocked]
Hanya pustaka standar (+ ffprobe bila --vo-dir berisi wav)."""
import argparse, hashlib, json, math, os, re, subprocess, sys

HENING = re.compile(r"\[\s*HENING(?:\s*±?\s*([\d.,]+)\s*(?:dtk|detik|s)?)?\s*\]", re.I)
ARAHAN = re.compile(r"\[[^\]]*\]")          # sisa penanda [..] lain = arahan, bukan ucapan
BOLD = re.compile(r"\*\*|__")

class NaskahError(ValueError):
    pass

def _num(x, default=None):
    try: return float(str(x).replace(",", ".").strip())
    except Exception: return default

def split_row(line):
    s = line.strip()
    if s.startswith("|"): s = s[1:]
    if s.endswith("|"): s = s[:-1]
    return [c.strip() for c in s.split("|")]

def is_sep(line):
    return bool(re.fullmatch(r"\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*", line))

def parse_tables(md):
    """-> list of (judul_bagian, header[], rows[list]) untuk semua tabel pipa."""
    out, sec, i, L = [], "", 0, md.splitlines()
    while i < len(L):
        ln = L[i]
        if ln.startswith("#"): sec = ln.lstrip("#").strip()
        if ln.strip().startswith("|") and i + 1 < len(L) and is_sep(L[i + 1]):
            head = split_row(ln); rows = []; i += 2
            while i < len(L) and L[i].strip().startswith("|"):
                rows.append((i + 1, split_row(L[i]))); i += 1
            out.append((sec, head, rows)); continue
        i += 1
    return out

def col_index(head, *names):
    low = [h.lower() for h in head]
    for n in names:
        for k, h in enumerate(low):
            if n in h: return k
    return None

def parse_header(md):
    h = {"judul": None, "status_terkunci": None, "status_teks": None}
    m = re.search(r"^#\s*Naskah:\s*(.+)$", md, re.M)
    if m: h["judul"] = m.group(1).strip()
    for k, pat in (("format_target", r"^Format target:\s*(.+)$"), ("durasi_target", r"^Durasi target:\s*(.+?)(?:\s+·|$)"),
                   ("register", r"Register:\s*(\S+)"), ("narator", r"^Narator[^:]*:\s*(.+)$"), ("mode_dokumenter", r"^Mode dokumenter:\s*(.+)$"),
                   ("jenis", r"JENIS:\s*([A-Z\-]+)"), ("mode_tutur", r"MODE TUTUR:\s*([A-Z]+)")):
        m = re.search(pat, md, re.M | re.I)
        if m: h[k] = m.group(1).strip()
    hits = re.findall(r"(?:^|\n)[^\n]*\b[Ss]tatus[^\n]*", md)
    for ln in hits:
        t = re.findall(r"\b(TERKUNCI|BELUM)\b", ln)
        if t: h["status_terkunci"] = (t[-1] == "TERKUNCI"); h["status_teks"] = ln.strip()[:160]
    return h

def clean_cell(text):
    """Sel narasi -> (segmen[], jeda_sesudah). segmen = list teks ucapan yang dipisah oleh [HENING] di TENGAH; [HENING] di ujung -> jeda_sesudah."""
    t = BOLD.sub("", text).replace("<br>", " ").strip()
    parts, last, pauses = [], 0, []
    for m in HENING.finditer(t):
        parts.append(t[last:m.start()]); pauses.append(_num(m.group(1), 1.0) or 1.0); last = m.end()
    parts.append(t[last:])
    segs = [ARAHAN.sub(" ", p) for p in parts]
    segs = [re.sub(r"\s+", " ", p).strip() for p in segs]
    # buang tanda kutip pembungkus utuh (baris dialog: "Sekarang ...")
    segs = [re.sub(r'^[\"“”]\s*(.*?)\s*[\"“”]$', r"\1", p) if re.fullmatch(r'[\"“”][^\"“”]*[\"“”]', p) else p for p in segs]
    keep = [(p, None) for p in segs]
    out_segs, out_pauses, trailing = [], [], 0.0
    for idx, p in enumerate(segs):
        pj = pauses[idx] if idx < len(pauses) else 0.0
        if p: out_segs.append(p); out_pauses.append(pj)
        elif out_pauses: out_pauses[-1] += pj
    if out_segs: trailing = out_pauses[-1]; out_pauses = out_pauses[:-1]
    return out_segs, out_pauses, trailing

def words(s): return re.findall(r"\w+", s.lower())

def parse_bersih(md):
    """Bagian '## Naskah bersih untuk TTS' -> daftar kata (urut). None bila tak ada.
    Format resmi script-forge v2: baris `S01 | teks` di bawah judul bab `### Bab n` — awalan ID dan judul bab BUKAN kata ucapan.
    Format warisan v1 (teks polos + baris `(jeda ...)`) tetap diterima."""
    m = re.search(r"^##\s*Naskah bersih[^\n]*\n(.*?)(?=^##\s|\Z)", md, re.M | re.S)
    if not m: return None
    toks = []
    for ln in m.group(1).splitlines():
        t = ln.strip()
        if not t or t.startswith("#") or t.lower().startswith("catatan"): continue
        mm = re.match(r"^[SD]\d+\s*\|\s*(.*)$", t)
        if mm: t = mm.group(1)
        elif re.fullmatch(r"\(jeda[^)]*\)", t, re.I) or re.fullmatch(r"Bab\s+\w+.*", t): continue
        toks += words(HENING.sub(" ", t))
    return toks

def jeda_dari_catatan(cat):
    """Tag `jeda=<dtk>` di blok tag Catatan sutradara (format resmi script-forge v2) -> jeda sesudah baris, dtk. None bila tak ada."""
    if not cat: return None
    m = re.match(r"\s*\[([^\]]*)\]", cat)
    scope = m.group(1) if m else cat
    mm = re.search(r"jeda\s*=\s*([\d.,]+)", scope)
    return _num(mm.group(1)) if mm else None

# ---------------------------------------------------------------- niat visual -> kerangka shot
JENIS = [  # (kata kunci, jenis, kelas_sumber_awal) — tebakan awal untuk produser; BUKAN keputusan
    (r"kartu (kutipan|judul|label|teks)|kartu:|layar (gelap|putih)|hard cut|dissolve|fade out|fade", "kartu_teks", "buatan_sendiri"),
    (r"gambar generate|generate|ai\b", "ai_image", "ai"),
    (r"foto arsip|arsip|poster|foto\b", "arsip", "publik_atau_cc"),
    (r"peta|diagram|grafis|insert|meteran|ikon|inventaris|montase", "grafis", "buatan_sendiri"),
    (r"stock|video|klip|footage", "stock_clip", "publik_atau_cc"),
]
RISIKO = [(r"poster|film|cuplikan|trailer|serial", "hak cipta karya film/TV — dilarang (K9 §4); pakai pengganti buatan sendiri/AI non-realistis"),
          (r"foto arsip|arsip|foto\b", "foto arsip: butuh lisensi per-berkas (PD/CC0/CC-BY) — periksa halaman berkas"),
          (r"wajah|orang|tokoh", "bila AI realistis tentang orang nyata -> pengungkapan AI wajib (K9 §6)")]

def guess_jenis(t):
    tl = t.lower()
    for pat, j, kls in JENIS:
        if re.search(pat, tl): return j, kls
    return "belum_ditentukan", None

def split_visual(niat):
    """Niat visual -> list shot kandidat. ';' memisahkan shot; fragmen 'bila tidak, ...' = FALLBACK dari shot sebelumnya, bukan shot baru."""
    parts = [p.strip() for p in re.split(r"\s*;\s*", niat) if p.strip() and p.strip() != "—"]
    shots = []
    for p in parts:
        if re.match(r"(?i)bila tidak|jika tidak|kalau tidak", p) and shots: shots[-1]["fallback"] = re.sub(r"(?i)^(bila|jika|kalau) tidak,?\s*", "", p)
        elif re.match(r"(?i)(zoom|pan|tilt|kamera|transisi|tutup|tanpa|bunyi|lalu|dissolve ke)\b", p) and shots: shots[-1].setdefault("gerak_catatan", []).append(p)  # pengubah, bukan shot baru
        else: shots.append({"niat": p})
    return shots

def probe_dur(path):
    try:
        p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True, timeout=60)
        return float(p.stdout.strip()) if p.returncode == 0 and p.stdout.strip() else None
    except Exception:
        return None

def convert(md_text, vo_dir=None, gap=0.35, lead=0.5, max_shot_s=8.0, allow_unlocked=False, src_name="naskah.md", min_words=2, max_words=7):
    head = parse_header(md_text); warns = []
    tabs = parse_tables(md_text)
    t_rows = next(((sec, h, r) for sec, h, r in tabs if col_index(h, "narasi") is not None and col_index(h, "id") is not None and col_index(h, "niat") is not None), None)
    if not t_rows: raise NaskahError("tabel baris per beat (kolom ID, Narasi/Dialog, Niat visual) tidak ditemukan — format script-forge §10")
    sec, h, rows = t_rows
    ci = {"id": col_index(h, "id"), "bab": col_index(h, "bab", "segmen"), "narasi": col_index(h, "narasi"), "cat": col_index(h, "catatan"),
          "niat": col_index(h, "niat"), "sumber": col_index(h, "sumber"), "kata": col_index(h, "kata"), "est": col_index(h, "est")}
    if head["status_terkunci"] is not True and not allow_unlocked:
        raise NaskahError("naskah BELUM TERKUNCI (script-forge §7.4: persetujuan user belum ada). K9 hanya menerima naskah TERKUNCI. "
                          f"Status terbaca: {head['status_teks'] or 'tidak ditemukan'}. (--allow-unlocked hanya untuk uji.)")
    if head["status_terkunci"] is not True: warns.append("naskah BELUM terkunci — keluaran hanya untuk uji, bukan produksi")
    # bab -> judul dari peta beat (kolom pertama tabel yang punya 'peristiwa')
    bab_judul = {}
    for sec2, h2, r2 in tabs:
        if h2 and h2[0].lower().startswith("bab") and col_index(h2, "peristiwa") is not None:
            for _, c in r2:
                m = re.match(r"\s*(\d+)\s*[·\-:.]?\s*(.*)", c[0]);
                if m: bab_judul[m.group(1)] = (m.group(2) or "").strip()
    ids, seen = [], set()
    for lineno, c in rows:
        if len(c) != len(h):
            if c and re.match(r"\*?\*?Total", c[0], re.I): continue
            raise NaskahError(f"baris {lineno}: {len(c)} kolom, tajuk {len(h)} (sel berisi '|'? gunakan format §10)")
        rid = BOLD.sub("", c[ci["id"]]).strip()
        if not re.fullmatch(r"[SD]\d+", rid):
            if re.match(r"total", rid, re.I): continue
            warns.append(f"baris {lineno}: ID '{rid}' bukan S<nn>/D<nn> — dilewati"); continue
        if rid in seen: raise NaskahError(f"ID ganda: {rid} (baris {lineno})")
        seen.add(rid)
        segs, ipauses, trailing = clean_cell(c[ci["narasi"]])
        if not segs: warns.append(f"{rid}: tidak ada teks ucapan setelah pembersihan — dilewati"); continue
        jt = jeda_dari_catatan(c[ci["cat"]] if ci["cat"] is not None else "")
        if jt is not None: trailing = jt   # tag jeda= (format resmi v2) mengalahkan [HENING] di ujung baris (warisan v1)
        ids.append({"id": rid, "bab": c[ci["bab"]].strip() if ci["bab"] is not None else "", "segs": segs, "ipauses": ipauses, "trailing": trailing,
                    "cat": c[ci["cat"]] if ci["cat"] is not None else "", "niat": c[ci["niat"]], "sumber": c[ci["sumber"]] if ci["sumber"] is not None else "",
                    "kata": _num(c[ci["kata"]]) if ci["kata"] is not None else None, "est": _num(c[ci["est"]]) if ci["est"] is not None else None,
                    "dialog": rid.startswith("D")})
    if not ids: raise NaskahError("tidak ada baris S<nn>/D<nn> yang terbaca")
    # unit suara
    units, t = [], lead
    for it in ids:
        n = len(it["segs"]); tot_w = sum(len(words(s)) for s in it["segs"]) or 1
        for k, seg in enumerate(it["segs"]):
            uid = it["id"] if n == 1 else f"{it['id']}_{k + 1}"
            fn = os.path.join(vo_dir, uid + ".wav") if vo_dir else None
            d = probe_dur(fn) if fn and os.path.exists(fn) else None
            est = False
            if d is None:
                est = True
                base = it["est"] if it["est"] is not None else len(words(seg)) / 2.32
                d = base * (len(words(seg)) / tot_w) if n > 1 else base
            pause = (it["ipauses"][k] if k < n - 1 else it["trailing"])
            units.append({"unit": uid, "id": it["id"], "text": seg, "dur": round(d, 3), "estimasi": est, "jeda_sesudah": pause,
                          "audio": (vo_dir.rstrip("/\\") + "/" if vo_dir else "vo/") + uid + ".wav", "dialog": it["dialog"]})
    # offset kumulatif
    t = lead
    for k, u in enumerate(units):
        u["offset"] = round(t, 3); t += u["dur"] + u["jeda_sesudah"] + (gap if k < len(units) - 1 else 0.0)
    total = units[-1]["offset"] + units[-1]["dur"] + units[-1]["jeda_sesudah"]
    # cek silang kata
    for it in ids:
        w = sum(len(words(s)) for s in it["segs"])
        if it["kata"] and abs(w - it["kata"]) > max(3, 0.15 * it["kata"]):
            warns.append(f"{it['id']}: kolom Kata={int(it['kata'])} vs hitung={w} (selisih besar; periksa naskah)")
    bersih = parse_bersih(md_text)
    if bersih is not None:
        mine = [w for u in units for w in words(u["text"])]
        if mine != bersih:
            k = next((i for i, (a, b) in enumerate(zip(mine, bersih)) if a != b), min(len(mine), len(bersih)))
            warns.append(f"bagian 'Naskah bersih untuk TTS' TIDAK sama dengan kolom Narasi (mulai kata ke-{k + 1}: tabel='{' '.join(mine[k:k + 4])}' vs bersih='{' '.join(bersih[k:k + 4])}'; "
                         f"jumlah {len(mine)} vs {len(bersih)}). Tabel dipakai sebagai kanon.")
    else:
        warns.append("bagian 'Naskah bersih untuk TTS' tidak ada — tidak ada cek silang (opsional)")
    # naskah.txt, index, script_cards
    naskah_txt = "\n".join(u["text"] for u in units) + "\n"
    index = [{"baris": k + 1, "unit": u["unit"], "id": u["id"], "vo": u["audio"], "jeda_sesudah_dtk": u["jeda_sesudah"]} for k, u in enumerate(units)]
    sc = {"_catatan": "dihasilkan naskah_to_clipper.py [T]. Masukan pause_anchor.py --script. offset = jam kumulatif (durasi VO + jeda + gap); "
                      "grup `_estimasi: true` memakai Est. dtk — jalankan ulang dengan --vo-dir setelah TTS agar offset terukur.",
          "min_dur": 1.0, "min_words": min_words, "max_words": max_words, "cuts": [], "groups": []}
    for u in units:
        g = {"timing": "prop", "audio": u["audio"], "offset": u["offset"], "text": u["text"], "hold": 0.0, "_unit": u["unit"]}
        if u["estimasi"]: g["_estimasi"] = True
        sc["groups"].append(g)
    # shot plan
    starts = {}
    for u in units:
        s = starts.setdefault(u["id"], {"start": u["offset"], "end": 0.0}); s["end"] = u["offset"] + u["dur"] + u["jeda_sesudah"]
    order = [it["id"] for it in ids]
    starts[order[0]]["start"] = 0.0   # gambar mulai di detik 0 (lead VO = gambar tanpa suara; shot pertama menutupnya)
    for k, rid in enumerate(order):   # tutup celah: shot menutup sampai awal ID berikutnya (gambar tak pernah kosong)
        starts[rid]["end"] = starts[order[k + 1]]["start"] if k + 1 < len(order) else total
    plan_ids, chapters, cur = [], [], None
    for it in ids:
        a, b = starts[it["id"]]["start"], starts[it["id"]]["end"]; span = b - a
        cand = split_visual(it["niat"])
        need = max(1, math.ceil(span / max_shot_s))
        extra = False
        if not cand: cand = [{"niat": ""}]; warns.append(f"{it['id']}: niat visual kosong — visual harus diputuskan produser")
        n = max(len(cand), need)
        if need > len(cand): extra = True
        shots = []
        for j in range(n):
            base = cand[j] if j < len(cand) else {"niat": cand[-1]["niat"], "variasi_dari": f"{it['id']}-{chr(97 + len(cand) - 1)}"}
            jenis, kls = guess_jenis(base["niat"])
            risk = [r for pat, r in RISIKO if re.search(pat, base["niat"].lower())]
            sd = {"shot": f"{it['id']}-{chr(97 + j)}", "mulai_s": round(a + span * j / n, 3), "durasi_s": round(span / n, 3), "niat_visual": base["niat"],
                  "jenis": jenis, "kelas_sumber_awal": kls, "gerak": "ken_burns" if jenis in ("arsip", "ai_image", "stock_clip") else None,
                  "aset": None, "label_layar": None, "narasi_menambah": None, "risiko": risk}
            if base.get("fallback"): sd["fallback"] = base["fallback"]
            if base.get("gerak_catatan"): sd["gerak_catatan"] = base["gerak_catatan"]
            if base.get("variasi_dari"): sd["catatan"] = "durasi > batas shot: PERLU visual berbeda dari shot sebelumnya (jangan ulang gambar yang sama)"
            if re.search(r"bila (berlisensi|ada lisensi)", base["niat"].lower()): sd["kondisional_lisensi"] = True
            shots.append(sd)
        if extra: warns.append(f"{it['id']}: durasi {span:.1f} dtk > {max_shot_s:.0f} dtk/shot — butuh {n} shot, niat visual hanya {len(cand)}; tambahkan visual berbeda")
        bab = re.match(r"\s*(\d+)", it["bab"]); bab = bab.group(1) if bab else it["bab"]
        if cur is None or cur["bab"] != bab:
            cur = {"bab": bab, "judul": bab_judul.get(bab) or "", "mulai_id": it["id"], "mulai_s": round(a, 3), "judul_perlu_diisi": not bab_judul.get(bab)}
            chapters.append(cur)
        plan_ids.append({"id": it["id"], "bab": bab, "mulai_s": round(a, 3), "akhir_s": round(b, 3), "narasi": " ".join(it["segs"]),
                         "catatan_sutradara": it["cat"], "sumber_fakta": it["sumber"], "dialog": it["dialog"],
                         "vo": [{"unit": u["unit"], "mulai_s": u["offset"], "akhir_s": round(u["offset"] + u["dur"], 3)} for u in units if u["id"] == it["id"]], "shots": shots})
    for k, ch in enumerate(chapters):
        ch["akhir_s"] = chapters[k + 1]["mulai_s"] if k + 1 < len(chapters) else round(total, 3)
    plan = {"_catatan": "KERANGKA dari naskah_to_clipper.py [T]. Belum final: produser mengisi `aset` (id di aset_ledger.json), `label_layar` (bila AI realistis), "
                        "`narasi_menambah` (apa yang diucapkan narasi dan TIDAK terlihat di layar — wajib, K9 §5).",
            "judul": head["judul"], "orientasi": "landscape", "size": [1920, 1080], "fps": 30, "durasi_estimasi_s": round(total, 3),
            "durasi_terukur": all(not u["estimasi"] for u in units),
            "hook_akhir_id": None, "premis_akhir_id": None, "_hook_catatan": "isi ID baris penutup hook (maks 15 dtk pertama) dan premis (maks 30 dtk) — K9 §13; rumusan hook milik script-forge",
            "chapters": chapters, "ids": plan_ids}
    n_est = sum(u["estimasi"] for u in units)
    if n_est: warns.append(f"{n_est}/{len(units)} unit memakai Est. dtk (belum ada VO terukur) — offset/durasi masih ESTIMASI")
    rep = {"sumber": src_name, "judul": head["judul"], "status_terkunci": head["status_terkunci"], "status_teks": head["status_teks"],
           "n_id": len(ids), "n_unit_suara": len(units), "n_shot": sum(len(p["shots"]) for p in plan_ids), "n_kata": sum(len(words(u["text"])) for u in units),
           "durasi_estimasi_s": round(total, 3), "durasi_terukur": plan["durasi_terukur"], "peringatan": warns}
    return {"naskah.txt": naskah_txt, "naskah_index.json": index, "script_cards.json": sc, "shot_plan.json": plan, "konversi_laporan.json": rep}

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("naskah"); ap.add_argument("--out", required=True)
    ap.add_argument("--vo-dir", default=None, help="folder VO per unit (<unit>.wav); ada -> durasi diukur, tidak ada -> Est. dtk")
    ap.add_argument("--gap", type=float, default=0.35, help="celah antar-unit suara, dtk (default 0,35)")
    ap.add_argument("--lead", type=float, default=0.5, help="awal VO pertama di timeline, dtk")
    ap.add_argument("--max-shot-s", type=float, default=8.0)
    ap.add_argument("--min-words", type=int, default=2); ap.add_argument("--max-words", type=int, default=7)
    ap.add_argument("--allow-unlocked", action="store_true")
    a = ap.parse_args()
    raw = open(a.naskah, "rb").read()
    try:
        res = convert(raw.decode("utf-8"), a.vo_dir, a.gap, a.lead, a.max_shot_s, a.allow_unlocked, os.path.basename(a.naskah), a.min_words, a.max_words)
    except NaskahError as e:
        print("GAGAL:", e, file=sys.stderr); sys.exit(2)
    res["konversi_laporan.json"]["sumber_sha256"] = hashlib.sha256(raw).hexdigest()
    os.makedirs(a.out, exist_ok=True)
    # Konversi ulang (K9-S4) tidak boleh menimpa isian produser di shot_plan lama.
    _lama = os.path.join(a.out, "shot_plan.json")
    if os.path.isfile(_lama):
        try:
            old = json.load(open(_lama, encoding="utf-8")); new = res["shot_plan.json"]
            for k in ("hook_akhir_id", "premis_akhir_id"):
                if old.get(k) is not None: new[k] = old[k]
            def _shots(plan):
                out={}
                for grp in plan.get("ids",[]):
                    for sh in grp.get("shots",[]): out[sh.get("id") or sh.get("shot")] = sh
                for sh in plan.get("shots",[]): out[sh.get("id") or sh.get("shot")] = sh
                return out
            old_shots=_shots(old)
            for sid, sh in _shots(new).items():
                o=old_shots.get(sid)
                if o:
                    for k in ("aset","narasi_menambah","label_layar","src_in","gerak","lapis"):
                        if o.get(k) not in (None,""): sh[k]=o[k]
            print("shot_plan lama: isian produser dipertahankan pada konversi ulang", file=sys.stderr)
        except Exception as e:
            print(f"PERINGATAN: shot_plan lama tidak terbaca, tidak dipertahankan: {e}", file=sys.stderr)
    for name, val in res.items():
        with open(os.path.join(a.out, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(val if isinstance(val, str) else json.dumps(val, ensure_ascii=False, indent=1) + "\n")
    r = res["konversi_laporan.json"]
    print(f"OK {r['n_id']} ID -> {r['n_unit_suara']} unit suara, {r['n_shot']} shot, {r['n_kata']} kata, durasi {'terukur' if r['durasi_terukur'] else 'ESTIMASI'} {r['durasi_estimasi_s']:.1f} dtk -> {a.out}")
    for w in r["peringatan"]: print("PERINGATAN:", w, file=sys.stderr)

if __name__ == "__main__":
    main()
