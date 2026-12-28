#!/usr/bin/env python3
"""qc_all.py v2 — gate otomatis G-AUTO untuk file FINAL. Menulis qc_report.json; exit 1 bila ada FAIL.
Pakai: python3 qc_all.py --video final.mp4 [--brief brief.json] [--cards cards.json] [--cuts 3.0,4.5]
                         [--exceptions project.json|exceptions.json] [--frames-dir qc_frames] [--out qc_report.json]
Perubahan v2 (dari golden ronde 1): celah kartu min 0,04 dtk — F8.2-c menegakkan lock #9 (dulu: celah 0 SAH,
FAIL hanya bila tumpang-tindih); durasi min dengan toleransi 1 frame;
blackdetect pix_th 0,02 + tahap 2 YMAX (v3: hitam murni FAIL walau dideklarasikan; gelap-berkonten harus dideklarasikan -> WARN); bitrate hanya WARN; pengecualian per-proyek -> WARN (wajib alasan).
Pengecualian: daftar {"check":"digital_silence|frame_hitam","from":s,"to":s,"reason":"..."} (atau kunci `qc_exceptions` di project.json).
Hasil PASS tidak menggantikan G-HUMAN: QC subagent PASS dua kali tetapi user tetap menolak (v1 & v2).
F8.2-b (F7-20): kartu_lint memeriksa LEBAR tiap baris (wrap yang sama dengan render.py, atau lines
eksplisit) dengan metrik font sungguhan (PIL getlength; jatuh-balik 0,62*size*jumlah huruf bila PIL/font
tak ada). Lebar > 1080 -> FAIL; > 1080-2*(boxborderw+20) -> WARN. Cek lebar hanya jalan bila style
diberikan (parameter `style` / CLI --project); tanpa style, perilaku lama (tanpa cek lebar).
F8.2-c (an): celah antar-kartu min 0,04 dtk (lock #9 ditegakkan kartu_lint); celah < 0,04-1e-3 -> FAIL
(toleransi 1e-3: celah 0,04 yang terhitung 0,0399999... dari pembulatan 3 desimal bukan FAIL).
Pengecualian legacy: kartu dengan `legacy_gap0: true` + `legacy_gap0_reason` tak kosong -> WARN
(khusus GR-1 golden); penanda tanpa alasan -> tetap FAIL.
F11 (jalur landscape) + v0.21.0 (rasio mengikuti brief/target market, koreksi pemilik 27 Des 2026):
rasio dan ukuran harapan dibaca dari brief/project, BUKAN daftar putih dua ukuran. Blok `rasio_target`
di brief.json (menang) atau project.json: {rasio: "9:16"|"1:1"|"4:5"|"16:9"|..., ukuran: [W,H] eksplisit,
sumber: "brief"|"target_market", target: platform/pasar, alasan}. Preset ukuran: 9:16=1080x1920,
16:9=1920x1080, 1:1=1080x1080, 4:5=1080x1350, 3:4=1080x1440; rasio lain sah, ukuran eksplisit menang,
tanpa ukuran yang dicek rasionya saja. `size` project yang bertabrakan dengan rasio/ukuran brief -> FAIL.
Brief lama `orientasi` tetap dibaca (portrait=9:16, landscape=16:9). Brief tidak menyebut rasio dan
tidak ada catatan target market beralasan -> default 1080x1920 (atau `size` project) + baris `rasio` WARN.
Hasil tidak cocok rasio/ukuran brief -> FAIL (baris `rasio` dan/atau `format`). Nilai rasio/ukuran
tidak terbaca -> FAIL, bukan lolos diam-diam. Pemanggil langsung tanpa atribut exp_* -> default lama.
v0.9.0 (K9): `--target-lufs` (default -18, tidak berubah), `--duration-range MIN,MAX` (tanpa brief), `--bitrate` sudah ada. TP --tp-max default -3,5 sejak v0.12.5, disamakan ke lock #3/#42 (sebelumnya -3,0, lebih longgar dari lock). K9 memakai --tp-max eksplisit per proyek.
Perbaikan bukti 2026-12-03 (review Sonnet penutup T2 + rekomendasi 3): cek `srt_timing` — timing berkas
subtitle sidecar (.srt/.vtt) kini bagian dari G-AUTO untuk SEMUA lane lewat `--srt <berkas>` (boleh diulang):
FAIL bila ada pasangan kartu tumpang-tindih, durasi <= 0, atau urutan waktu mundur. Tanpa `--srt`, laporan
tetap memuat baris srt_timing berstatus WARN "TIDAK DIPERIKSA" — ketiadaan cek terlihat di laporan, tidak
terlewat diam-diam (kasus Lane B 2026-12-02: SRT 31/45 pasangan tumpang-tindih lolos karena cek ini tidak ada).
Perluasan 2026-12-03 (re-skor Sonnet penutup, residu T2): `srt_timing` kini juga menegakkan dua aturan
KARTU dari kartu_lint pada sidecar — durasi minimum 1,0 dtk (toleransi 1 frame, sama seperti check_cards)
dan celah antar-kartu minimum 0,04 dtk (GAP_MIN/GAP_TOL lock #9, F8.2-c) — keduanya FAIL; kartu satu kata
menjadi WARN (gaya baca; kartu_lint menuntut 2–7 kata untuk kartu bakar, sidecar cukup diperingatkan).
Pemicunya: kartu Lane B hasil perbaikan T2 lolos srt_timing lama tetapi FAIL kartu_lint (30 celah < 0,04,
8 kartu < 1,0 dtk, 5 kartu satu kata) — PASS timing tidak boleh lagi diam soal mutu kartu.
v0.12.6 (QC P0, review 2026-12-27; ambang baru [T]): kartu punya `lane` ("subtitle" bawaan | "hook"). Tumpang-tindih/celah min
dinilai PER LANE; dua lane boleh bersamaan bila kotaknya tidak beririsan. Cek baru, aktif lewat brief.json ATAU project.json
(bukan flag CLI; salah satu cukup): `hook.overlay_wajib: true` -> `hook_frame0`; `subtitle.cakupan: "penuh"` -> `celah_kartu` +
`cakupan_ucapan` (transkrip ASR mentah di project `transkrip_qc`). `kartu_sumber`: --cards harus sama dengan kartu yang dirender
project (berkas QC tidak boleh membuang hook). Brief meminta kartu tetapi --cards tidak ada -> FAIL.
v0.13.0: cek editing dari taste_check.py ikut dilaporkan bila --project ada. Semua cek taste WARN [T], tidak mengubah kode keluar; hanya
larangan brief yang dinyatakan (`prohibitions.audio_tambahan` / `efek_tambahan`: true) yang bisa FAIL.
Kode keluar: 1 = ada FAIL · 2 = tanpa FAIL tetapi ada PENDING (belum boleh lolos G-AUTO) · 0 = selain itu."""
import argparse, hashlib, json, os, re, subprocess, sys

try:
    from render import wrap as _render_wrap
except ImportError:  # qc_all disalin tanpa render.py: salinan wrap yang sama (jangan diubah terpisah)
    def _render_wrap(text, n):
        if len(text) <= n: return [text]
        ws, tot, acc, best, bi = text.split(), len(text), 0, None, 0
        for i, w in enumerate(ws[:-1]):
            acc += len(w) + (1 if i else 0)
            if best is None or abs(acc - tot / 2) < best: best, bi = abs(acc - tot / 2), i
        return [" ".join(ws[:bi + 1]), " ".join(ws[bi + 1:])]

_FONT_CACHE = {}
def line_width(line, size, font):
    """Lebar satu baris teks (px) + metode ukur ('PIL' / 'estimasi-0.62'). F8.2-b."""
    key = (size, str(font))
    if key not in _FONT_CACHE:
        f = None
        try:
            from PIL import ImageFont
            if font and os.path.exists(str(font)):
                f = ImageFont.truetype(str(font), int(size))
        except Exception:
            f = None
        _FONT_CACHE[key] = f
    f = _FONT_CACHE[key]
    if f is not None:
        return f.getlength(line), "PIL"
    return 0.62 * size * len(line), "estimasi-0.62"

FPS = 30.0
def run(cmd): p = subprocess.run(cmd, capture_output=True, text=True); return p.returncode, p.stdout, p.stderr

def probe(path):
    rc, out, err = run(["ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,codec_name,width,height,r_frame_rate,pix_fmt,sample_rate:format=duration,bit_rate", "-of", "json", path])
    if rc: sys.exit("ffprobe gagal: " + err[:300])
    return json.loads(out)

def ratio(s): a, b = s.split("/"); return float(a) / float(b) if float(b) else 0.0
def chk(cid, status, detail, **ev): return {"id": cid, "status": status, "detail": detail, "bukti": ev}

# v0.21.0: rasio mengikuti brief/target market (koreksi pemilik 27 Des 2026), bukan daftar putih dua ukuran.
RASIO_PRESET = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350), "3:4": (1080, 1440)}
RASIO_TOL = 0.01   # toleransi relatif rasio hasil vs target [T] (pembulatan ukuran ganjil/genap)

def _rasio_parse(v):
    """'4:5'/'4/5'/[4,5] -> (4.0, 5.0); None bila tidak terbaca."""
    try:
        if isinstance(v, str):
            m = re.fullmatch(r"\s*([\d.]+)\s*[:/x]\s*([\d.]+)\s*", v)
            if not m: return None
            a, b = float(m.group(1)), float(m.group(2))
        elif isinstance(v, (list, tuple)) and len(v) == 2:
            a, b = float(v[0]), float(v[1])
        else: return None
    except (TypeError, ValueError): return None
    return (a, b) if a > 0 and b > 0 else None

def _ukuran_parse(v):
    """[1080,1350]/'1080x1350' -> (1080, 1350); None bila tidak terbaca."""
    try:
        if isinstance(v, str):
            m = re.fullmatch(r"\s*(\d+)\s*[x×]\s*(\d+)\s*", v)
            if not m: return None
            w, h = int(m.group(1)), int(m.group(2))
        elif isinstance(v, (list, tuple)) and len(v) == 2:
            w, h = int(v[0]), int(v[1])
        else: return None
    except (TypeError, ValueError): return None
    return (w, h) if w > 0 and h > 0 else None

def _rasio_cocok(w, h, r): return bool(w and h and r) and abs(w / h - r[0] / r[1]) <= RASIO_TOL * (r[0] / r[1])
def _rasio_nama(r): return f"{r[0]:g}:{r[1]:g}"

def target_rasio(brief, pj):
    """Harapan rasio/ukuran dari brief/project. -> dict(exp_size, exp_rasio, sumber, alasan, warn, err).
    Prioritas: brief.rasio_target > project.rasio_target > brief.orientasi (legacy) > project.size > default.
    brief.rasio (string) juga diterima sebagai singkatan rasio_target.rasio."""
    brief, pj = brief or {}, pj or {}
    blok_b = brief.get("rasio_target") or ({"rasio": brief["rasio"]} if brief.get("rasio") else None)
    blok_p = pj.get("rasio_target")
    blok, dari_brief = (blok_b, True) if blok_b else (blok_p, False)
    if isinstance(blok, str): blok = {"rasio": blok}
    pj_size = _ukuran_parse(pj.get("size")) if pj.get("size") else None
    err = []
    if pj.get("size") and not pj_size: err.append(f"size project {pj.get('size')!r} tidak terbaca sebagai [lebar, tinggi]")
    if blok:
        if not isinstance(blok, dict): return dict(exp_size=None, exp_rasio=None, sumber=None, alasan=None, warn=None, err="rasio_target harus objek {rasio, ukuran, sumber, target, alasan}")
        r = _rasio_parse(blok.get("rasio")) if blok.get("rasio") else None
        if blok.get("rasio") and not r: err.append(f"rasio {blok.get('rasio')!r} tidak terbaca (tulis mis. \"4:5\")")
        uk = _ukuran_parse(blok.get("ukuran")) if blok.get("ukuran") else None
        if blok.get("ukuran") and not uk: err.append(f"ukuran {blok.get('ukuran')!r} tidak terbaca (tulis [lebar, tinggi])")
        if not r and not uk: err.append("rasio_target tanpa rasio maupun ukuran")
        if r and uk and not _rasio_cocok(uk[0], uk[1], r): err.append(f"ukuran {uk[0]}x{uk[1]} tidak cocok dengan rasio {_rasio_nama(r)} di rasio_target yang sama")
        if not r and uk: r = (float(uk[0]), float(uk[1]))
        exp = uk or RASIO_PRESET.get(_rasio_nama(r)) if r else None
        if pj_size and exp and pj_size != exp and uk: err.append(f"size project {pj_size[0]}x{pj_size[1]} tidak cocok dengan ukuran brief {exp[0]}x{exp[1]}")
        elif pj_size and r and not _rasio_cocok(pj_size[0], pj_size[1], r): err.append(f"size project {pj_size[0]}x{pj_size[1]} tidak cocok dengan rasio target {_rasio_nama(r)}")
        elif pj_size and not uk: exp = pj_size   # rasio dari brief, ukuran eksplisit dari project yang rasionya cocok
        sumber = blok.get("sumber") or ("brief" if dari_brief else "target_market")
        alasan = str(blok.get("alasan") or "").strip() or None
        warn = None if alasan else "alasan rasio belum dicatat (tulis rasio_target.alasan: brief atau target market apa)"
        return dict(exp_size=exp, exp_rasio=r, sumber=sumber, target=blok.get("target"), alasan=alasan, warn=warn, err="; ".join(err) or None)
    ori = brief.get("orientasi")
    if ori:
        if ori not in ("portrait", "landscape"): err.append(f"orientasi brief {ori!r} tidak dikenal (portrait|landscape, atau pakai rasio_target)")
        r = (9.0, 16.0) if ori == "portrait" else (16.0, 9.0)
        if pj_size and not _rasio_cocok(pj_size[0], pj_size[1], r): err.append(f"size project {pj_size[0]}x{pj_size[1]} tidak cocok dengan orientasi brief '{ori}' (rasio {_rasio_nama(r)})")
        return dict(exp_size=pj_size or RASIO_PRESET[_rasio_nama(r)], exp_rasio=r, sumber="brief (orientasi)", target=None, alasan=None, warn=None, err="; ".join(err) or None)
    if pj_size:
        return dict(exp_size=pj_size, exp_rasio=(float(pj_size[0]), float(pj_size[1])), sumber="project", target=None, alasan=None,
                    warn="brief tidak menyebut rasio dan tidak ada catatan target market; memakai size project — catat rasio_target + alasan (brief atau target market)", err="; ".join(err) or None)
    return dict(exp_size=(1080, 1920), exp_rasio=(9.0, 16.0), sumber="default", target=None, alasan=None,
                warn="brief tidak menyebut rasio; default 9:16 1080x1920 dipakai — sesuaikan dengan brief/target market dan catat rasio_target + alasan", err="; ".join(err) or None)

def check_format(pr, a):
    v = next((s for s in pr["streams"] if s["codec_type"] == "video"), {}); au = next((s for s in pr["streams"] if s["codec_type"] == "audio"), {})
    fps = ratio(v.get("r_frame_rate", "0/1")); br = float(pr["format"].get("bit_rate", 0)) / 1e6; bad = []
    exp = getattr(a, "exp_size", (1080, 1920)); experr = getattr(a, "exp_err", None)  # v0.21.0: harapan dari brief/project (target_rasio); exp None = cek rasio saja
    exp_r = getattr(a, "exp_rasio", (9.0, 16.0)); rwarn = getattr(a, "rasio_warn", None)
    if v.get("codec_name") != "h264": bad.append(f"video={v.get('codec_name')}")
    if au.get("codec_name") != "aac": bad.append(f"audio={au.get('codec_name')}")
    if experr: bad.append(experr)
    if exp and (v.get("width"), v.get("height")) != tuple(exp): bad.append(f"ukuran={v.get('width')}x{v.get('height')} (harap {exp[0]}x{exp[1]})")
    if abs(fps - 30) > 0.01: bad.append(f"fps={fps:.2f}")
    if v.get("pix_fmt") != "yuv420p": bad.append(f"pix_fmt={v.get('pix_fmt')}")
    uk = f"{exp[0]}x{exp[1]}" if exp else (f"rasio {_rasio_nama(exp_r)}" if exp_r else "rasio tidak terbaca")
    r = [chk("format", "FAIL" if bad else "PASS", "; ".join(bad) or f"h264+aac {uk} 30fps yuv420p", fps=fps)]
    w, h = v.get("width"), v.get("height"); cocok = _rasio_cocok(w, h, exp_r)
    sumber = getattr(a, "rasio_sumber", None); alasan = getattr(a, "rasio_alasan", None)
    ket = f"{w}x{h} vs target {_rasio_nama(exp_r) if exp_r else '?'} " + (f"({sumber}" + (f": {alasan}" if alasan else "") + ")" if sumber else "")
    if experr or not cocok: r.append(chk("rasio", "FAIL", ket + (f"; {experr}" if experr else "; rasio hasil tidak cocok dengan brief/target market"), sumber=sumber, alasan=alasan))
    elif rwarn: r.append(chk("rasio", "WARN", ket + f"; {rwarn}", sumber=sumber, alasan=alasan))
    else: r.append(chk("rasio", "PASS", ket, sumber=sumber, alasan=alasan))
    lo, hi = a.bitrate * (1 - a.tol_bitrate), a.bitrate * (1 + a.tol_bitrate)
    ok = lo <= br <= hi
    r.append(chk("bitrate", "PASS" if ok else "WARN",
                 f"{br:.2f} Mbps (target {a.bitrate}±{a.tol_bitrate*100:.0f}%; diukur dari konten gerak — konten dominan stills wajar lebih rendah; bitrate tidak pernah FAIL)", mbps=round(br, 3)))
    return r, float(pr["format"]["duration"])

def check_duration(d, brief):
    dd = (brief or {}).get("duration", {}); lo, hi = dd.get("min_s"), dd.get("max_s")
    if lo is None and hi is None: return chk("durasi", "WARN", f"{d:.2f}s — brief tidak diberikan/tanpa batas durasi")
    ok = (lo is None or d >= lo) and (hi is None or d <= hi)
    return chk("durasi", "PASS" if ok else "FAIL", f"{d:.2f}s (brief {lo}–{hi}s)", durasi=round(d, 3))

def check_loudness(path, a):
    rc, _, err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "loudnorm=I=-18:TP=-3.5:LRA=11:print_format=json", "-f", "null", "-"])
    js = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", err, re.S)
    if not js: return chk("loudness", "FAIL", "tidak bisa mengukur loudness")
    m = json.loads(js[-1]); i, tp = float(m["input_i"]), float(m["input_tp"]); bad = []
    tgt = getattr(a, "target_lufs", -18.0)   # v0.9.0: K9 boleh menetapkan target per-proyek (--target-lufs); default tetap -18 (lock #3)
    if abs(i - tgt) > a.tol_lufs: bad.append(f"I={i:.1f} LUFS (target {tgt:g}±{a.tol_lufs})")
    if tp > a.tp_max: bad.append(f"TP={tp:.1f} dBTP (maks {a.tp_max})")
    return chk("loudness", "FAIL" if bad else "PASS", "; ".join(bad) or f"I={i:.2f} LUFS, TP={tp:.2f} dBTP", I=i, TP=tp, LRA=m.get("input_lra"))

def apply_exceptions(cid, spans, exc, label):
    """spans [(s,e)] -> (uncovered, covered[(s,e,alasan)]). Pengecualian tanpa alasan diabaikan."""
    unc, cov = [], []
    for s, e in spans:
        m = next((x for x in exc if x.get("check") == cid and x.get("reason") and x["from"] - 0.15 <= s and e <= x["to"] + 0.15), None)
        (cov.append((s, e, m["reason"])) if m else unc.append((s, e)))
    if unc: return chk(cid, "FAIL", f"{len(unc)} rentang {label} TANPA pengecualian: " + ", ".join(f"{s:.2f}–{e:.2f}" for s, e in unc), rentang=unc, dikecualikan=cov)
    if cov: return chk(cid, "WARN", f"{len(cov)} rentang {label} DIKECUALIKAN (dideklarasikan): " + "; ".join(f"{s:.2f}–{e:.2f} ({r})" for s, e, r in cov), dikecualikan=cov)
    return chk(cid, "PASS", f"tidak ada {label}")

def silence_spans(path, d):
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "silencedetect=n=-90dB:d=0.3", "-vn", "-f", "null", "-"])[2]
    res, s = [], None
    for l in err.splitlines():
        m = re.search(r"silence_start: (-?[\d.]+)", l)
        if m: s = max(float(m.group(1)), 0.0); continue
        m = re.search(r"silence_end: ([\d.]+)", l)
        if m and s is not None: res.append((s, float(m.group(1)))); s = None
    if s is not None: res.append((s, d))  # hening sampai akhir file
    return res

def black_spans(path, pix_th, d_min=0.04):
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vf", f"blackdetect=d={d_min}:pic_th=0.98:pix_th={pix_th}", "-an", "-f", "null", "-"])[2]
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", err)]

def check_silence(path, d, exc): return apply_exceptions("digital_silence", silence_spans(path, d), exc, "hening digital ≥0,3s (−90 dB)")

def ymax_samples(path, s, e):
    """YMAX (luma maks) frame-frame pada rentang [s,e] — tahap 2 deteksi hitam. Rentang pendek: semua frame; panjang: 5 fps."""
    vf = ("" if e - s <= 1.5 else "fps=5,") + "signalstats,metadata=print:key=lavfi.signalstats.YMAX:file=-"
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-loglevel", "error", "-ss", f"{max(s,0):.3f}", "-t", f"{max(e-s,0.04):.3f}", "-i", path,
                        "-vf", vf, "-an", "-f", "null", "-"], capture_output=True, text=True)
    return [float(x) for x in re.findall(r"lavfi\.signalstats\.YMAX=([\d.]+)", p.stdout)]

def check_black(path, exc, pix_th=0.02, ymax_th=64.0, d_min=0.04):
    """Dua tahap. (1) blackdetect -> rentang kandidat. (2) YMAX per rentang membedakan:
         hitam_murni    : tidak ada piksel terang (mis. freeze tpad hitam)          -> FAIL, deklarasi TIDAK menyelamatkan
         gelap_berkonten: ≥50% sampel punya YMAX ≥ ymax_th (poster gelap + teks/logo) -> FAIL bila tak dideklarasikan, WARN bila dideklarasikan
       Deklarasi = qc_exceptions {"check":"frame_hitam","from","to","reason"} (alasan wajib; rentang ±0,15). Ambang YMAX 64 [T: kalibrasi di VM]."""
    rows, bad, warn = [], [], []
    for s, e in black_spans(path, pix_th, d_min):
        ys = ymax_samples(path, s, e); frac = sum(y >= ymax_th for y in ys) / len(ys) if ys else 0.0
        kelas = "gelap_berkonten" if ys and frac >= 0.5 else "hitam_murni"
        m = next((x for x in exc if x.get("check") == "frame_hitam" and x.get("reason") and x["from"] - 0.15 <= s and e <= x["to"] + 0.15), None)
        rows.append({"dari": round(s, 3), "sampai": round(e, 3), "kelas": kelas, "sampel": len(ys), "ymax_maks": max(ys) if ys else None, "frac_konten": round(frac, 2), "deklarasi": m["reason"] if m else None})
        if kelas == "hitam_murni": bad.append(f"{s:.2f}–{e:.2f} HITAM MURNI (YMAX maks {max(ys) if ys else '?'} < {ymax_th}; deklarasi tidak berlaku)")
        elif not m: bad.append(f"{s:.2f}–{e:.2f} gelap-berkonten TANPA deklarasi")
        else: warn.append(f"{s:.2f}–{e:.2f} gelap-berkonten dideklarasikan ({m['reason']})")
    if bad: return chk("frame_hitam", "FAIL", "; ".join(bad), rentang=rows)
    if warn: return chk("frame_hitam", "WARN", "; ".join(warn) + " — periksa frame di G-HUMAN", rentang=rows)
    return chk("frame_hitam", "PASS", "tidak ada frame hitam")

GAP_MIN = 0.04   # F8.2-c (an): celah antar-kartu minimum, lock #9 — ditegakkan kartu_lint
GAP_TOL = 1e-3   # toleransi float: celah 0,04 yang terhitung 0,0399999... dari pembulatan 3 desimal bukan FAIL

LANES = ("subtitle", "hook")
HOOK_START_MAX = 1.0 / 30      # v0.12.6 [T]: overlay hook mulai paling lambat 1/30 dtk
HOOK_DUR_MIN = 1.5
HOOK_SIZE_RATIO = 1.4          # terhadap kartu subtitle TERBESAR
HOOK_WORDS = (5, 9)
CELAH_MAX = 2.0                # celah subtitle maksimum sebelum end card
UCAPAN_MIN = 0.7               # ucapan tanpa kartu yang sudah dianggap hilang
UCAPAN_SAMBUNG = 0.35          # jeda antar-kata yang masih satu rentang ucapan
END_CARD_MAX = 5.0             # end card terdeklarasi lebih panjang dari ini tidak boleh jadi alasan melewati cek
JENIS_CELAH = ("instrumental", "aksi", "reaksi")

def lane_of(c): return c.get("lane") or "subtitle"
def _sub(j, key):
    v = j.get(key) if isinstance(j, dict) else None
    return v if isinstance(v, dict) else dict()
def _num(x): return isinstance(x, (int, float)) and not isinstance(x, bool)

def card_size(c, style):
    """Ukuran font kartu — aturan yang sama dengan render.py."""
    return c.get("size") or (style.get("title_size", 54) if c.get("kind") == "title" else style.get("size", 46))

def card_box_y(c, style, H=1920):
    """(atas, bawah) kotak kartu dalam piksel, atau None bila ekspresi y tak dikenal. Tinggi baris = ascent+descent font
    (diukur 27 Des 2026: selalu >= kotak drawtext nyata, jadi perkiraan ini di sisi aman)."""
    size = card_size(c, style); lines = c.get("lines") or _render_wrap(c["text"], style.get("wrap", 28)); lh = 1.17 * size
    try:
        from PIL import ImageFont
        lh = sum(ImageFont.truetype(str(style.get("font") or os.environ.get("CAPTION_FONT")), int(size)).getmetrics())
    except Exception: pass
    th = len(lines) * lh + (len(lines) - 1) * style.get("line_spacing", 8)
    e = re.sub(r"\b(?:text_h|th)\b", f"({th})", str(c.get("y") or style.get("y", "h-640"))); e = re.sub(r"\b(?:main_h|h)\b", str(H), e)
    if not re.fullmatch(r"[0-9+\-*/(). ]+", e): return None
    try: y = float(eval(e, {"__builtins__": {}}, {}))   # charset sudah dibatasi di atas
    except Exception: return None
    pad = c.get("boxborderw", style.get("boxborderw", 20)) if style.get("box", True) else 0
    return y - pad, y + th + pad

def hook_isi_salah(c):
    """Syarat isi overlay hook (SKILL lock #5/#6, pengecualian sempit v0.12.6): 5-9 kata; bila tidak diucapkan -> sumber_klaim
    + tidak berpura-pura jadi kutipan dialog. `spoken` hanya dianggap true bila ditulis eksplisit."""
    bad, n = [], len(c["text"].split())
    if not HOOK_WORDS[0] <= n <= HOOK_WORDS[1]: bad.append(f"{n} kata (hook harus {HOOK_WORDS[0]}–{HOOK_WORDS[1]})")
    if c.get("spoken") is not True:
        if len(str(c.get("sumber_klaim") or "").strip()) < 10: bad.append("hook tak diucapkan tanpa sumber_klaim (tulis adegan + detik di footage, ≥10 karakter)")
        if re.search(r'["“”„«»]', c["text"]): bad.append("hook tak diucapkan memakai tanda kutip (meniru dialog)")
    return bad

def lane_irisan(cards, style, H):
    """Pasangan kartu beda lane yang tampil bersamaan: kotak beririsan (atau tak bisa dihitung) -> pesan FAIL."""
    bad = []
    for h in (c for c in cards if lane_of(c) == "hook"):
        for c in (c for c in cards if lane_of(c) == "subtitle"):
            if min(h["end"], c["end"]) - max(h["start"], c["start"]) <= 1e-3: continue
            if style is None: return [f"lane hook & subtitle bersamaan (#{h['id']}/#{c['id']}): posisi tidak bisa diperiksa tanpa --project"]
            a, b = card_box_y(h, style, H), card_box_y(c, style, H)
            if a is None or b is None: bad.append(f"#{h['id']}/#{c['id']}: ekspresi y tidak bisa dihitung, irisan kotak tak terperiksa")
            elif a[0] < b[1] and b[0] < a[1]: bad.append(f"#{h['id']} (hook, y {a[0]:.0f}–{a[1]:.0f}) KOTAK BERIRISAN dengan #{c['id']} (subtitle, y {b[0]:.0f}–{b[1]:.0f})")
    return bad

def check_cards(cards, cuts, d, fps=FPS, zones=None, style=None, W=1080, H=1920):
    """Aturan terkunci v2: 2–7 kata; min 1,0s (judul 1,5s) dengan toleransi 1 frame; FAIL bila tumpang-tindih;
    F8.2-c: celah antar-kartu < GAP_MIN - GAP_TOL -> FAIL (pengecualian legacy_gap0 + alasan -> WARN).
    F8.2-b: bila `style` diberikan, lebar tiap baris (lines eksplisit, atau wrap yang sama dengan render.py)
    diukur dengan metrik font sungguhan; lebar > W -> FAIL, > W - 2*(boxborderw+20) -> WARN.
    Tanpa `style` -> cek lebar dilewati (perilaku lama).
    v4.2-zona (F6-A2, Opus-8): satu kartu = satu panel — kartu yang melewati zona panel/xfade
    (parameter `zones`, list [start,end]; toleransi 1e-3 sama seperti hard cut) = FAIL. Tanpa zones -> perilaku lama.
    v0.12.6: tumpang-tindih + celah min dinilai per `lane`; lane hook = 5–9 kata, ≥1,5s, sumber_klaim; beda lane boleh bersamaan
    selama kotaknya tidak beririsan. Kartu tanpa `lane` = subtitle (perilaku lama)."""
    tol, bad, warns = 1.0 / fps + 1e-6, [], []
    cs = sorted(cards, key=lambda c: c["start"]); prev_lane = dict()
    bad += [f"#{c['id']}: lane {c['lane']!r} tidak dikenal (hanya {'/'.join(LANES)})" for c in cs if lane_of(c) not in LANES]
    kembar = {str(c["id"]) for c in cs if lane_of(c) == "hook"} & {str(c["id"]) for c in cs if lane_of(c) == "subtitle"}
    if kembar: bad.append(f"id dipakai di dua lane: {sorted(kembar)} (render menimpa teks kartu ber-id sama)")
    bad += lane_irisan(cs, style, H)
    for c in cs:
        n, du = len(c["text"].split()), c["end"] - c["start"]; prev = prev_lane.get(lane_of(c)); prev_lane[lane_of(c)] = c
        if lane_of(c) == "hook":
            bad += [f"#{c['id']}: {x}" for x in hook_isi_salah(c)]
            if du < HOOK_DUR_MIN - tol: bad.append(f"#{c['id']}: hook {du:.3f}s < 1,5s")
        elif c.get("kind", "caption") == "caption":
            if not 2 <= n <= 7: bad.append(f"#{c['id']}: {n} kata (harus 2–7)")
            if du < 1.0 - tol: bad.append(f"#{c['id']}: {du:.3f}s < 1,0s (toleransi 1 frame)")
        elif du < 1.5 - tol: bad.append(f"#{c['id']}: judul {du:.3f}s < 1,5s (harus sempat terbaca)")
        if c["end"] > d + tol: bad.append(f"#{c['id']}: melewati akhir video")
        if prev:
            gap = c["start"] - prev["end"]
            if gap < -1e-3: bad.append(f"#{c['id']}: TUMPANG-TINDIH dengan #{prev['id']} ({prev['end']-c['start']:.3f}s)")
            elif gap < GAP_MIN - GAP_TOL:
                if c.get("legacy_gap0") is True and str(c.get("legacy_gap0_reason") or "").strip():
                    warns.append(f"#{c['id']}: celah {gap:.3f}s < 0,04 DIKECUALIKAN legacy_gap0 ({c['legacy_gap0_reason']})")
                elif c.get("legacy_gap0") is True:
                    bad.append(f"#{c['id']}: celah {gap:.3f}s < 0,04; legacy_gap0 TANPA alasan (alasan wajib)")
                else:
                    bad.append(f"#{c['id']}: celah {gap:.3f}s < 0,04 (min lock #9)")
        for t in cuts:
            if c["start"] + 1e-3 < t < c["end"] - 1e-3: bad.append(f"#{c['id']}: melewati hard cut {t}s")
        for z0, z1 in (zones or []):
            if c["start"] + 1e-3 < z1 and c["end"] - 1e-3 > z0: bad.append(f"#{c['id']}: melewati zona panel/xfade {z0}–{z1}s")
        if style is not None:  # F8.2-b: lebar baris (hanya bila style diberikan)
            size = card_size(c, style)
            lines = c.get("lines") or _render_wrap(c["text"], style.get("wrap", 28))
            font = style.get("font") or os.environ.get("CAPTION_FONT")
            bbw = c.get("boxborderw", style.get("boxborderw", 20))
            for ln in lines:
                wpx, meth = line_width(ln, size, font)
                if wpx > W: bad.append(f"#{c['id']}: baris {ln!r} {wpx:.0f}px > {W}px (lebar frame; ukur {meth})")
                elif wpx > W - 2 * (bbw + 20): warns.append(f"#{c['id']}: baris {ln!r} {wpx:.0f}px > {W - 2*(bbw+20):.0f}px (kotak mepet tepi; ukur {meth})")
    if bad: return chk("kartu_lint", "FAIL", "; ".join(bad), gagal=bad, peringatan=warns)
    if warns: return chk("kartu_lint", "WARN", "; ".join(warns) + f" — {len(cs)} kartu", peringatan=warns)
    return chk("kartu_lint", "PASS", f"{len(cs)} kartu sesuai aturan terkunci")

# ------------------------------------------------------------------ v0.12.6: hook frame-0, celah, cakupan ucapan
def tuntutan(brief, pj):
    """Apa yang diminta brief ATAU project (project tidak bisa mematikan permintaan brief). Nilai cakupan yang tidak dikenal
    (salah ketik) dibaca "penuh": lebih baik cek berjalan daripada mati diam-diam."""
    hook = any(bool(_sub(j, "hook").get("overlay_wajib")) for j in (brief, pj))
    penuh = any(str(_sub(j, "subtitle").get("cakupan") or "sebagian").strip().lower() != "sebagian" for j in (brief, pj))
    items = brief.get("manual_items") if isinstance(brief, dict) else None
    butir = any(isinstance(x, dict) and x.get("auto") in ("kartu_lint", "teks_kartu", "hook_frame0", "celah_kartu", "cakupan_ucapan") for x in (items if isinstance(items, list) else []))
    return {"hook": hook, "penuh": penuh, "kartu": hook or penuh or butir}

def check_hook_frame0(cards, style):
    """Kartu lane hook pertama: mulai <=1/30s, >=1,5s, ukuran >=1,4x subtitle terbesar, 5–9 kata, sumber_klaim bila tak diucapkan."""
    hooks = sorted((c for c in cards if lane_of(c) == "hook"), key=lambda c: c["start"])
    if not hooks: return chk("hook_frame0", "FAIL", "tidak ada kartu lane hook (kartu subtitle/dialog di frame 0 tidak dihitung sebagai hook)")
    h, bad, rasio = hooks[0], [], None; du = h["end"] - h["start"]
    if h["start"] > HOOK_START_MAX + 1e-6: bad.append(f"mulai {h['start']:.3f}s > 1/30s")
    if du < HOOK_DUR_MIN - 1e-3: bad.append(f"durasi {du:.3f}s < 1,5s")
    bad += hook_isi_salah(h)
    if style is None: bad.append("ukuran tidak bisa diperiksa tanpa --project (style)")
    else:
        sub = max([card_size(c, style) for c in cards if lane_of(c) == "subtitle" and c.get("kind", "caption") == "caption"] or [style.get("size", 46)])
        rasio = card_size(h, style) / sub
        if rasio < HOOK_SIZE_RATIO - 1e-6: bad.append(f"ukuran {card_size(h, style)} = {rasio:.2f}x subtitle {sub} (min 1,4x)")
    ev = dict(kartu=h["id"], mulai=h["start"], rasio_ukuran=None if rasio is None else round(rasio, 3))
    if bad: return chk("hook_frame0", "FAIL", f"#{h['id']}: " + "; ".join(bad), gagal=bad, **ev)
    return chk("hook_frame0", "PASS", f"#{h['id']} mulai {h['start']:.3f}s, {du:.2f}s, {rasio:.2f}x subtitle (dari data kartu; piksel frame 0 tetap dicek mata)", **ev)

def merge_iv(iv):
    out = []
    for s, e in sorted((s, e) for s, e in iv if e > s):
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return [tuple(x) for x in out]

def kurang_iv(iv, tutup):
    """iv dikurangi tutup (keduanya daftar interval)."""
    out, tutup = [], merge_iv(tutup)
    for s, e in merge_iv(iv):
        for a, b in tutup:
            if b <= s or a >= e: continue
            if a > s: out.append((s, a))
            s = max(s, b)
        if e > s: out.append((s, e))
    return out

def end_card_start(cards, pj, d):
    """(detik awal end card, galat). Sumber: project `end_card` = objek berkunci `from` (harus tepat di awal segmen); tanpa itu kartu
    judul terakhir yang menutup video. Tidak ada -> akhir video. End card >5 dtk ditolak supaya bukan jalan melewati cek."""
    ec = pj.get("end_card") if pj else None
    if ec is not None:
        s = ec.get("from") if isinstance(ec, dict) else None
        if not _num(s) or not 0 < s < d: return d, "project end_card butuh `from` (detik) di dalam durasi video"
        if d - s > END_CARD_MAX: return d, f"end_card {d - s:.2f}s > {END_CARD_MAX:g}s"
        if pj.get("segments"):
            t, mulai = 0.0, []
            for k, g in enumerate(pj["segments"]):
                if k: t -= _sub(g, "transition_in").get("dur", 0)
                mulai.append(t); t += g["dur"] if "dur" in g else g.get("end", 0) - g.get("start", 0)
            if min(abs(s - x) for x in mulai) > 1.0 / FPS + 1e-3: return d, f"end_card.from {s} bukan awal segmen project"
        return s, None
    t = [c["start"] for c in cards if lane_of(c) == "subtitle" and c.get("kind") == "title" and c["end"] >= d - 0.25 and d - c["start"] <= END_CARD_MAX]
    return (min(t) if t else d), None

_ASR_RAGU = re.compile(r"\b(?:tak|tidak|tdk|belum|kurang|gak|nggak)\s+(?:\w+\s+)?(?:sepakat|pasti|yakin|jelas|terdengar|cocok|terbaca|terverifikasi)\b"
                       r"|\b(?:asr|whisper|model|transkrip)\b.*\b(?:beda|berbeda|ragu|gagal)\b|\bdisagree|\bunclear\b|\buncertain\b|\[T\]", re.I)

def check_celah(cards, exc, t_end):
    """Celah lane subtitle >2,0s sebelum end card. Pengecualian: check=celah_kartu, from, to, jenis (instrumental|aksi|reaksi), reason
    -> WARN; harus pas pada celahnya (±0,15s; deklarasi yang melintasi kartu ditolak). Alasan ASR ragu tidak sah -> PENDING."""
    lebar = lambda iv: [g for g in iv if g[1] - g[0] > CELAH_MAX + 1e-3]
    celah = lebar(kurang_iv([(0.0, t_end)], [(c["start"], c["end"]) for c in cards if lane_of(c) == "subtitle"]))
    fail, pend, warn, tolak, dipakai = [], [], [], [], set()
    dek = [x for x in exc if isinstance(x, dict) and x.get("check") == "celah_kartu"]
    for s, e in celah:
        sah, ragu = [], []
        for i, x in enumerate(dek):
            if not (_num(x.get("from")) and _num(x.get("to"))) or x["to"] <= s or x["from"] >= e: continue
            dipakai.add(i); al = str(x.get("reason") or "").strip(); label = f"{x['from']}–{x['to']}"
            if x["from"] < s - 0.15 or x["to"] > e + 0.15: tolak.append(f"deklarasi {label} melewati batas celah {s:.2f}–{e:.2f}")
            elif not al: tolak.append(f"deklarasi {label} tanpa reason")
            elif _ASR_RAGU.search(al): ragu.append((x["from"], x["to"], al))
            elif x.get("jenis") not in JENIS_CELAH: tolak.append(f"deklarasi {label}: jenis harus {'/'.join(JENIS_CELAH)}")
            else: sah.append((x["from"], x["to"], f"{x['jenis']}: {al}"))
        sisa = lambda iv: lebar(kurang_iv([(s, e)], [(a, b) for a, b, _ in iv]))
        if sisa(sah + ragu): fail += sisa(sah + ragu)
        elif sisa(sah): pend.append((s, e, "; ".join(x[2] for x in ragu)))
        else: warn.append((s, e, "; ".join(x[2] for x in sah)))
    tolak += [f"deklarasi {x.get('from')}–{x.get('to')} tidak cocok dengan celah mana pun" for i, x in enumerate(dek) if i not in dipakai]
    ket = ("; deklarasi ditolak/tak terpakai: " + "; ".join(tolak)) if tolak else ""; ev = dict(celah=celah, sampai=round(t_end, 3), dikecualikan=warn, ditolak=tolak)
    fmt = lambda r: ", ".join(f"{x[0]:.2f}–{x[1]:.2f} ({x[1]-x[0]:.2f}s)" + (f" [{x[2]}]" if len(x) > 2 else "") for x in r)
    if fail: return chk("celah_kartu", "FAIL", f"celah subtitle > {CELAH_MAX:g}s tanpa pengecualian sah: " + fmt(fail) + ket, **ev)
    if pend: return chk("celah_kartu", "PENDING", "alasan ASR ragu/tak sepakat TIDAK SAH; tulis ke review-sheet §2a, tunggu telinga user: " + fmt(pend) + ket, **ev)
    if warn: return chk("celah_kartu", "WARN", "celah dideklarasikan: " + fmt(warn) + ket, **ev)
    return chk("celah_kartu", "PASS", f"tidak ada celah subtitle > {CELAH_MAX:g}s sampai {t_end:.2f}s" + ket, **ev)

def _nk(t): return re.sub(r"[^\w]+", " ", str(t).lower()).strip()

def asr_baca(path):
    """Keluaran ASR mentah -> (kata [(s,e)], segmen [(s,e,teks)]). Dikenal: faster-whisper/stable-ts (daftar atau kunci `segments`; kata
    s/e atau start/end), `words`, whisper.cpp `transcription`. Daftar kosong = sah (ASR tak mendengar apa pun). Selain itu ValueError."""
    j = json.load(open(path, encoding="utf-8")); rows = j
    if isinstance(j, dict):
        if "cards" in j: raise ValueError("berkas kartu, bukan keluaran ASR")
        rows = next((j[k] for k in ("segments", "transcription", "words") if k in j), None)
    if not isinstance(rows, list): raise ValueError("bentuk transkrip tidak dikenal (butuh JSON ASR ber-waktu)")
    def waktu(x):
        o = x.get("offsets")
        if isinstance(o, dict): return o["from"] / 1000.0, o["to"] / 1000.0
        return float(x["start"] if "start" in x else x["s"]), float(x["end"] if "end" in x else x["e"])
    kata, seg = [], []
    for r in rows:
        if not isinstance(r, dict): raise ValueError("entri transkrip bukan objek")
        if {"kind", "lane", "group"} & set(r): raise ValueError("entri memuat kunci kartu (kind/lane/group): turunan kartu, bukan keluaran ASR")
        teks = str(r.get("text", r.get("word", r.get("w", "")))).strip()
        try: s, e = waktu(r); ws = [waktu(w) for w in r.get("words") or []]
        except (KeyError, TypeError, ValueError): raise ValueError("entri transkrip tanpa waktu mulai/selesai")
        if not re.search(r"\w", teks) or (not ws and re.fullmatch(r"[\[(*♪].*[\])*♪]", teks)): continue   # [Music], (tertawa), ♪
        seg.append((s, e, teks)); kata += ws or [(s, e)]
    return kata, seg

def check_cakupan(cards, pj, pj_dir, t_end):
    """Ucapan menurut GABUNGAN >=2 ASR yang tidak tertutup kartu subtitle terucap >=0,7s. Project `transkrip_qc` = daftar objek
    {src, berkas:[a,b], mulai}: `mulai` (bawaan 0) = detik sumber tempat transkrip potongan dimulai. Waktu sumber dipetakan ke waktu final
    lewat audio.items (src_in -> at). Transkrip hilang, <2 berkas, kembar, atau turunan kartu -> FAIL. Kata tak sepakat tetap dihitung ucapan."""
    F = lambda m, **ev: chk("cakupan_ucapan", "FAIL", m, **ev)
    if pj is None: return F("brief meminta cakupan penuh tetapi --project (transkrip_qc + audio.items) tidak diberikan")
    items = [it for it in _sub(pj, "audio").get("items") or [] if it.get("role", "source") not in ("music", "sfx") and it.get("at", 0) < t_end - 1e-3]
    if not items: return F("project tanpa audio.items ucapan (source/vo): ucapan tidak bisa dipetakan")
    cari = lambda p: next((q for q in (os.path.join(pj_dir, str(p)), str(p)) if os.path.isfile(q)), None)
    kunci = lambda p: os.path.normpath(os.path.join(pj_dir, str(p)))
    tq = pj.get("transkrip_qc"); peta = {kunci(x["src"]): x for x in (tq if isinstance(tq, list) else []) if isinstance(x, dict) and x.get("src")}
    kartu = [c for c in cards if lane_of(c) == "subtitle" and c.get("kind", "caption") == "caption" and c.get("spoken", True)]
    bad, ucap, bukti = [], [], []
    for src in dict.fromkeys(kunci(it.get("src")) for it in items):
        nama = os.path.basename(src); x = peta.get(src)
        if not x: bad.append(f"{nama}: tidak ada transkrip_qc"); continue
        fs = x.get("berkas") if isinstance(x.get("berkas"), list) else []; sha, mulai = dict(), x.get("mulai", 0)
        if len(fs) < 2: bad.append(f"{nama}: butuh 2 berkas ASR, ada {len(fs)}")
        for f in fs:
            q = cari(f)
            if not q: bad.append(f"{nama}: transkrip hilang: {f}"); continue
            try: kata, seg = asr_baca(q)
            except (ValueError, OSError) as e: bad.append(f"{f}: DITOLAK ({e})"); continue
            h = hashlib.sha256(open(q, "rb").read()).hexdigest()
            if h in sha and (seg or sha[h] == f): bad.append(f"{f}: identik dengan {sha[h]} (harus dua ASR berbeda)")
            sha[h] = f; bukti.append({"berkas": str(f), "sha256": h, "segmen": len(seg)}); klip = []
            for it in items:
                if kunci(it.get("src")) != src: continue
                a = it.get("at", 0); off = a - it.get("src_in", 0) + mulai; b = min(a + it["dur"] if it.get("dur") else t_end, t_end)
                ucap += [(max(s + off, a), min(e + off, b)) for s, e in kata]
                klip += [(s + off, e + off, t) for s, e, t in seg if s + off < b and e + off > a]
            # turunan kartu: hampir semua segmen = kartu yang sama (teks + kedua tepi waktu <=0,02s); ASR nyata tidak setepat itu
            for calon in (klip, seg):
                sama = sum(any(_nk(t) == _nk(c["text"]) and abs(s - c["start"]) <= 0.02 and abs(e - c["end"]) <= 0.02 for c in kartu) for s, e, t in calon)
                if sama >= max(2, 0.8 * len(calon)): bad.append(f"{f}: DITOLAK, {sama}/{len(calon)} segmen identik dengan kartu (transkrip turunan kartu)"); break
    if bad: return F("; ".join(bad), transkrip=bukti)
    ucap = merge_iv(ucap); lepas = kurang_iv(ucap, [(c["start"], c["end"]) for c in kartu]); grup = []
    for s, e in lepas:   # jeda antar-kata <=0,35s tidak memecah rentang; yang dijumlah hanya ucapannya, dan kartu di antaranya memutus
        if grup and s - grup[-1][1] <= UCAPAN_SAMBUNG and not any(c["start"] < s and c["end"] > grup[-1][1] for c in kartu): grup[-1][1] = e; grup[-1][2] += e - s
        else: grup.append([s, e, e - s])
    hilang = [tuple(round(v, 2) for v in g) for g in grup if g[2] >= UCAPAN_MIN - 1e-6]; total = sum(e - s for s, e in ucap)
    cov = 1 - sum(e - s for s, e in lepas) / total if total else 1.0; ev = dict(hilang=hilang, cakupan=round(cov, 3), transkrip=bukti)
    if hilang: return F(f"ucapan tanpa kartu ≥ {UCAPAN_MIN:g}s: " + ", ".join(f"{s:.2f}–{e:.2f} ({n:.2f}s)" for s, e, n in hilang) + f"; cakupan {cov:.0%}. Kata belum pasti = tanyakan di review-sheet §2a, bukan hapus kartu", **ev)
    return chk("cakupan_ucapan", "PASS", f"cakupan {cov:.0%} dari {total:.1f}s ucapan (gabungan ASR), tidak ada sisa ≥ {UCAPAN_MIN:g}s", **ev)

def check_kartu_sumber(cards, pj, pj_dir):
    """Kartu yang di-QC harus sama dengan kartu yang dirender project. None bila project tidak memakai kartu."""
    src = pj.get("cards") if pj else None
    if not src: return None
    if isinstance(src, str):
        q = next((q for q in (os.path.join(pj_dir, src), src) if os.path.isfile(q)), None)
        if not q: return chk("kartu_sumber", "WARN", f"TIDAK DIPERIKSA — kartu project tidak ditemukan: {src}")
        src = json.load(open(q, encoding="utf-8"))
    src = src["cards"] if isinstance(src, dict) else src
    K = lambda c: json.dumps([c.get("text"), c["start"], c["end"], lane_of(c), c.get("kind", "caption"), c.get("size"), str(c.get("y")), c.get("lines")], ensure_ascii=False)
    A, B = {K(c): c for c in cards}, {K(c): c for c in src}; buang = [B[k] for k in B if k not in A]; asing = [A[k] for k in A if k not in B]
    lab = lambda r: ", ".join(f"#{c.get('id')} {c.get('text')!r}" for c in r[:4]) + (" …" if len(r) > 4 else "")
    beda = ([f"{len(buang)} tidak ikut di-QC: {lab(buang)}"] if buang else []) + ([f"{len(asing)} tidak dirender: {lab(asing)}"] if asing else [])
    if beda: return chk("kartu_sumber", "FAIL", "--cards berbeda dari kartu yang dirender project: " + "; ".join(beda))
    return chk("kartu_sumber", "PASS", f"{len(B)} kartu sama dengan project")

def kartu_checks(cards, brief, pj, pj_dir, exc, cuts, d, zones=None):
    """Semua baris laporan yang menyangkut kartu. cards None = --cards tidak diberikan."""
    mau, r = tuntutan(brief, pj), []
    if not cards and mau["kartu"]:
        r.append(chk("kartu_lint", "FAIL", "brief/project meminta kartu tetapi " + ("--cards tidak diberikan" if cards is None else "berkas kartu kosong")))
    elif cards is None:
        if pj is None or pj.get("cards"): r.append(chk("kartu_lint", "WARN", "TIDAK DIPERIKSA — --cards tidak diberikan"))
        return r
    cards = cards or []; style = (pj.get("style") or dict()) if pj is not None else None; W, H = ((pj.get("size") if pj else None) or [1080, 1920])[:2]
    if cards or not mau["kartu"]: r.append(check_cards(cards, cuts, d, zones=zones, style=style, W=W, H=H))
    ks = check_kartu_sumber(cards, pj, pj_dir) if cards else None
    if ks: r.append(ks)
    r.append(check_hook_frame0(cards, style) if mau["hook"] else chk("hook_frame0", "WARN", "TIDAK DIPERIKSA — brief/project tidak menyetel hook.overlay_wajib", aktif=False))
    t_end, galat = end_card_start(cards, pj, d); c = check_celah(cards, exc if mau["penuh"] else [], t_end)
    if mau["penuh"]:
        if galat: c = chk("celah_kartu", "FAIL", f"{galat}; " + c["detail"], **c["bukti"])
        return r + [c, check_cakupan(cards, pj, pj_dir, t_end)]
    ce = c["bukti"]["celah"]
    r.append(chk("celah_kartu", "WARN", "TIDAK DITEGAKKAN (juga cakupan_ucapan) — brief/project tidak menyetel subtitle.cakupan=penuh" +
                 (f"; ada {len(ce)} celah > 2,0s, terpanjang {max(e - s for s, e in ce):.2f}s" if ce else ""), aktif=False))
    return r

_TS_PAT = re.compile(r"(\d{1,2}):(\d{2}):(\d{2})[.,](\d{3})\s*-->\s*(\d{1,2}):(\d{2}):(\d{2})[.,](\d{3})")

def parse_subtitle_file(path):
    """Baca berkas .srt/.vtt -> [(start, end, teks)] urut berkas. Blok dipisah baris kosong;
    teks = baris-baris sesudah baris timing dalam blok yang sama (nomor urut SRT diabaikan)."""
    out = []
    for blok in re.split(r"\n\s*\n", open(path, encoding="utf-8").read()):
        m = _TS_PAT.search(blok)
        if not m: continue
        g = [int(x) for x in m.groups()]
        teks = " ".join(l.strip() for l in blok[m.end():].splitlines() if l.strip())
        out.append((g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000, g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000, teks))
    return out

DUR_MIN_SIDECAR = 1.0   # sama dengan kartu_lint (check_cards): caption minimum 1,0 dtk, toleransi 1 frame

def check_srt_timing(path):
    """Cek timing + mutu kartu dasar subtitle sidecar (G-AUTO semua lane, 2026-12-03; diperluas
    re-skor penutup 2026-12-03). FAIL bila: pasangan berurutan tumpang-tindih (>1e-3 dtk), durasi <= 0,
    start mundur dari kartu sebelumnya, durasi < 1,0 dtk (toleransi 1 frame — angka kartu_lint), atau
    celah antar-kartu < 0,04 dtk (GAP_MIN/GAP_TOL lock #9 — angka kartu_lint F8.2-c). WARN bila ada kartu
    satu kata (gaya baca; kartu_lint menuntut 2–7 kata untuk kartu bakar/cards.json). Aturan isi lain
    (batas 7 kata, lebar baris, zona, hard cut) tetap wilayah kartu_lint untuk kartu bakar/cards.json."""
    try:
        cards = parse_subtitle_file(path)
    except Exception as e:
        return chk("srt_timing", "FAIL", f"{os.path.basename(path)}: tidak bisa dibaca ({e})")
    if not cards:
        return chk("srt_timing", "FAIL", f"{os.path.basename(path)}: 0 kartu terbaca — berkas kosong/rusak")
    tol = 1.0 / FPS + 1e-6
    ov, dur_bad, mundur, pendek, sempit, satu = [], 0, 0, [], [], []
    for i, (s, e, teks) in enumerate(cards):
        if e <= s: dur_bad += 1
        elif e - s < DUR_MIN_SIDECAR - tol: pendek.append((i, e - s))
        if len(teks.split()) == 1: satu.append(i)
        if i:
            gap = s - cards[i - 1][1]
            if s < cards[i - 1][0] - 1e-3: mundur += 1
            if gap < -1e-3: ov.append((i, -gap))
            elif gap < GAP_MIN - GAP_TOL: sempit.append((i, gap))
    bad = []
    if ov: bad.append(f"{len(ov)}/{len(cards) - 1} pasangan tumpang-tindih (maks {max(x[1] for x in ov):.3f} dtk pada kartu #{ov[0][0] + 1})")
    if dur_bad: bad.append(f"{dur_bad} kartu durasi <= 0")
    if mundur: bad.append(f"{mundur} kartu start mundur dari kartu sebelumnya")
    if pendek: bad.append(f"{len(pendek)} kartu durasi < 1,0s (minimum kartu_lint; terpendek {min(x[1] for x in pendek):.3f}s pada kartu #{pendek[0][0] + 1})")
    if sempit: bad.append(f"{len(sempit)} celah < 0,04s (minimum lock #9; tersempit {min(x[1] for x in sempit):.3f}s sebelum kartu #{sempit[0][0] + 1})")
    warns = []
    if satu: warns.append(f"{len(satu)} kartu satu kata (gaya; kartu_lint menuntut 2–7 kata): " + ", ".join(f"#{i + 1}" for i in satu))
    ev = dict(kartu=len(cards), tumpang_tindih=len(ov), durasi_pendek=len(pendek), celah_sempit=len(sempit), satu_kata=len(satu))
    nama = os.path.basename(path)
    if bad: return chk("srt_timing", "FAIL", f"{nama}: " + "; ".join(bad + warns), **ev)
    if warns: return chk("srt_timing", "WARN", f"{nama}: {len(cards)} kartu, timing sah; " + "; ".join(warns), **ev)
    return chk("srt_timing", "PASS", f"{nama}: {len(cards)} kartu, 0 tumpang-tindih, durasi ≥ 1,0s, celah ≥ 0,04s, urutan sah", **ev)

def frames(path, cuts, d, outdir):
    os.makedirs(outdir, exist_ok=True); ts = [0.0] + [x for t in cuts for x in (t - 0.06, t + 0.06)] + [max(d - 0.1, 0)]; made = []
    for t in ts:
        f = os.path.join(outdir, f"t{t:07.3f}.jpg")
        if run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{max(t,0):.3f}", "-i", path, "-frames:v", "1", "-q:v", "3", f])[0] == 0: made.append(f)
    return chk("frame_junction", "MANUAL", f"{len(made)} frame untuk diperiksa mata (awal, tiap junction ±0,06s, akhir): kartu tidak menutupi objek kunci, scene akhir utuh, tidak ada tempelan", frames=made)

def load_exceptions(path):
    if not path: return []
    j = json.load(open(path, encoding="utf-8")); return j.get("qc_exceptions", []) if isinstance(j, dict) else j

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--video", required=True); ap.add_argument("--brief"); ap.add_argument("--cards")
    ap.add_argument("--cuts", default=""); ap.add_argument("--frames-dir"); ap.add_argument("--out", default="qc_report.json"); ap.add_argument("--exceptions")
    ap.add_argument("--zones", help="file JSON list [start,end] zona panel/xfade (satu kartu = satu panel; kartu yang melewatinya = FAIL)")
    ap.add_argument("--project", help="project.json: style (font/wrap/size/boxborderw) + size dipakai kartu_lint untuk cek lebar baris (F8.2-b); tanpa ini cek lebar dilewati")
    ap.add_argument("--target-lufs", type=float, default=-18.0, help="target loudness (default -18 = lock #3; K9 YouTube: keputusan per-proyek, lihat kasus/K9-edutainment/K9-edutainment.md §9)")
    ap.add_argument("--duration-range", help="MIN,MAX detik — pengganti batas durasi brief bila tanpa --brief (K9)")
    ap.add_argument("--bitrate", type=float, default=3.4); ap.add_argument("--tol-bitrate", type=float, default=0.10)
    ap.add_argument("--tol-lufs", type=float, default=1.0); ap.add_argument("--tp-max", type=float, default=-3.5)
    ap.add_argument("--black-pix-th", type=float, default=0.02); ap.add_argument("--black-ymax", type=float, default=64.0)
    ap.add_argument("--srt", action="append", help="berkas subtitle sidecar .srt/.vtt (boleh diulang): cek srt_timing WAJIB di G-AUTO semua lane; tanpa argumen ini laporan memuat srt_timing WARN 'TIDAK DIPERIKSA'")
    a = ap.parse_args(); brief = json.load(open(a.brief)) if a.brief else None
    dbrief = brief   # brief yang dipakai HANYA untuk batas durasi (--duration-range tidak memicu cek orientasi brief)
    if a.duration_range and brief is None:
        _lo, _hi = (float(x) for x in a.duration_range.split(",")); dbrief = {"duration": {"min_s": _lo, "max_s": _hi}}
    cuts = [float(x) for x in a.cuts.split(",") if x]; exc = load_exceptions(a.exceptions)
    zones = [tuple(map(float, z)) for z in json.load(open(a.zones, encoding="utf-8"))] if a.zones else None
    pj = json.load(open(a.project, encoding="utf-8")) if a.project else None  # F11: project dimuat sekali, dipakai format + kartu_lint
    # v0.21.0: rasio/ukuran harapan dari brief/project (rasio_target > orientasi legacy > size project > default+WARN).
    _t = target_rasio(brief, pj)
    a.exp_size, a.exp_rasio, a.exp_err = _t["exp_size"], _t["exp_rasio"], _t["err"]
    a.rasio_warn, a.rasio_sumber, a.rasio_alasan = _t["warn"], _t["sumber"], _t["alasan"]
    if pj is not None and not pj.get("size") and _t["exp_size"]: pj = {**pj, "size": list(_t["exp_size"])}  # cek kartu/area aman memakai canvas target brief
    r, d = check_format(probe(a.video), a)
    r += [check_duration(d, dbrief), check_loudness(a.video, a), check_silence(a.video, d, exc), check_black(a.video, exc, a.black_pix_th, a.black_ymax)]
    cj = json.load(open(a.cards, encoding="utf-8")) if a.cards else None
    kexc = exc if a.exceptions or pj is None else pj.get("qc_exceptions") or []   # celah_kartu: deklarasi di project terbaca walau tanpa --exceptions
    r += kartu_checks(cj["cards"] if isinstance(cj, dict) else cj, brief, pj, os.path.dirname(os.path.abspath(a.project)) if a.project else ".", kexc, cuts, d, zones)
    try: import taste_check   # v0.13.0: impor di sini karena taste_check memakai fungsi modul ini
    except ImportError as e: r.append(chk("taste", "WARN", f"TIDAK DIPERIKSA — taste_check.py tidak bisa dimuat ({e})", aktif=False))
    else: r += taste_check.semua(pj, brief, cj["cards"] if isinstance(cj, dict) else cj, os.path.dirname(os.path.abspath(a.project)) if a.project else ".", a.video, d, kexc)
    if a.srt:
        for sp in a.srt: r.append(check_srt_timing(sp))
    else:
        r.append(chk("srt_timing", "WARN", "TIDAK DIPERIKSA — tidak ada --srt diberikan; timing subtitle sidecar belum terverifikasi (cek ini wajib untuk G-AUTO semua lane)"))
    if a.frames_dir: r.append(frames(a.video, cuts, d, a.frames_dir))
    r.append(chk("G-HUMAN", "MANUAL", "wajib: review manusia (review-sheet.md). Hasil otomatis tidak menggantikan keputusan user."))
    json.dump({"video": os.path.basename(a.video), "video_sha256": hashlib.sha256(open(a.video, "rb").read()).hexdigest(), "durasi": round(d, 3), "pengecualian": exc, "cek": r}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for x in r: print(f"{x['status']:<6} {x['id']:<16} {x['detail']}")
    sys.exit(1 if any(x["status"] == "FAIL" for x in r) else 2 if any(x["status"] == "PENDING" for x in r) else 0)
