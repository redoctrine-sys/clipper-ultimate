#!/usr/bin/env python3
"""k9_tools.py v0.10.0 [T: belum divalidasi produksi] — pemeriksa + ekspor untuk K9 Edutainment/dokumenter (YouTube 16:9).
Subperintah (semua hanya pustaka standar; hasil JSON + kode keluar 1 bila ada FAIL):
  ledger   --ledger aset_ledger.json [--root DIR] [--attribusi-out attribusi.txt] [--prev-ledger lama.json]
           Daftar putih/daftar hitam lisensi + sumber, atribusi, sha256 (cocok dengan berkas bila --root), bendera AI (realistis -> pengungkapan YouTube).
  coverage --shot-plan shot_plan.json [--ledger aset_ledger.json] [--tahap skeleton|final] [--max-tanpa-narasi 8]
           Tiap shot punya aset + `narasi_menambah` (bukan sekadar mendeskripsikan gambar); hening-narasi beruntun; variasi dalam video.
  srt      --cards cards.json --out teks.srt [--vtt] [--max-chars 42]       kartu pause_anchor -> SRT/VTT (unggah ke YouTube; bukan burned-in)
  chapters --shot-plan shot_plan.json [--out bab.txt]                      daftar chapter YouTube (mulai 0:00, >=3 bab, >=10 dtk)
  project  --shot-plan shot_plan.json --ledger aset_ledger.json --root DIR --script-cards script_cards.json --out project.json [--music bed.wav] [--lufs -16] [--tp -1.5] [--xfade 0.5] [--hening hening.json]
           Rakit project.json (skema 2, 1920x1080, 30 fps, still_fast) untuk render.py dari shot plan yang SUDAH berisi `aset` + ledger. Gerak Ken Burns bergantian (zoom masuk/pan kanan/zoom keluar/pan kiri).
v0.10.0 (perbaikan tahap 3 Sonnet B1, 2026-12-03): DUA kontrak rencana dibaca lewat plan_shots() — kontrak
story-and-shots `shots[]` (id/durasi/gerak/klaim_narasi) DAN kontrak warisan K9 `ids[].shots[]` (shot/mulai_s).
Sebelumnya `project`/`coverage` hanya membaca `ids[].shots`, sehingga rencana story-and-shots menghasilkan
"OK 0 segmen" rc=0 (sukses senyap). Kini: rencana 0 shot = masalah keras (project rc 1; coverage FAIL
`rencana_kosong`). Nilai `gerak` diteruskan sampai render: kamera/ken_burns -> Ken Burns terukur; bangun ->
segmen still `reveal` (ungkap sapuan, render.py v5.1); parallax -> segmen `parallax` berlapis (wajib kolom
`lapis` >= 2 aset, belakang->depan); isi pada still / gerak tak dikenal / gerak kosong pada kontrak shots[]
= masalah keras — tidak ada lagi still mati yang lolos diam-diam. `hening` (dari --hening / plan["hening"])
diteruskan ke project.json dan dihormati render.py (bed turun ke ~-60 dB pada rentang terdeklarasi).
Ambang di sini adalah HEURISTIK kebijakan (K9 §5) yang belum dikalibrasi pada kanal nyata [T] — bukan jaminan lolos tinjauan YouTube."""
import argparse, hashlib, json, os, re, sys
from urllib.parse import urlparse

# ---------------------------------------------------------------- lisensi
LISENSI_OK = {  # kunci ternormalisasi -> (butuh_atribusi, catatan)
    "CC0": (False, ""), "CC0-1.0": (False, ""), "PDM": (False, "Public Domain Mark"), "PUBLIC-DOMAIN": (False, "buktikan status PD di halaman berkas"),
    "PD-US-GOV": (False, "karya pemerintah AS; periksa per berkas"), "NASA-MEDIA": (False, "pedoman media NASA: tanpa kesan dukungan NASA; logo/orang tertentu bisa dibatasi"),
    "PEXELS": (False, "Pexels License: baca ulang pada hari unduh"), "PIXABAY": (False, "Pixabay Content License: baca ulang pada hari unduh"),
    "UNSPLASH": (False, "Unsplash License"), "CC-BY-4.0": (True, ""), "CC-BY-3.0": (True, ""), "CC-BY-2.0": (True, ""),
    "CC-BY-SA-4.0": (True, "SHARE-ALIKE: karya turunan bisa wajib berlisensi sama — hindari kecuali sadar akibatnya"),
    "CC-BY-SA-3.0": (True, "SHARE-ALIKE: idem"), "BUATAN-SENDIRI": (False, ""), "AI-GENERATED": (False, "ikuti ToS alat AI; catat alat + tanggal"),
}
SA_KEYS = {"CC-BY-SA-4.0", "CC-BY-SA-3.0"}
LISENSI_TOLAK = re.compile(r"(?:^|-)(NC|ND)(?:-|$)|ALL-?RIGHTS|FAIR-?USE|EDITORIAL|UNKNOWN|TIDAK-?TAHU|TANPA-?LISENSI|STANDAR-?YOUTUBE|STANDARD-?YOUTUBE|COPYRIGHT", re.I)
DOMAIN_DILARANG = ("youtube.com", "youtu.be", "tiktok.com", "instagram.com", "facebook.com", "fb.watch", "twitter.com", "x.com", "netflix.com",
                   "hbomax.com", "max.com", "disneyplus.com", "primevideo.com", "hulu.com", "vimeo.com", "dailymotion.com", "twitch.tv", "bilibili.com")
KELAS_OK = {"publik_arsip", "cc", "stock_gratis", "buatan_sendiri", "ai"}
HEX64 = re.compile(r"^[0-9a-f]{64}$")

def norm_lic(s): return re.sub(r"[\s_]+", "-", str(s or "").strip().upper())

def host_dilarang(url):
    try: h = (urlparse(url).hostname or "").lower()
    except Exception: return None
    return next((d for d in DOMAIN_DILARANG if h == d or h.endswith("." + d)), None)

def chk(cid, status, detail, **ev): return {"id": cid, "status": status, "detail": detail, **({"bukti": ev} if ev else {})}

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""): h.update(b)
    return h.hexdigest()

def check_ledger(led, root=None, prev=None):
    """-> (daftar cek, ringkasan). Murni: bisa dipanggil dari tes."""
    items = led.get("aset") or []; fail, warn = [], []; ai_rows, attr = [], []
    if not items: return [chk("ledger", "FAIL", "aset kosong")], {}
    seen_id, seen_sha = {}, {}
    for a in items:
        aid = a.get("id") or "?"
        if aid in seen_id: fail.append(f"{aid}: id ganda")
        seen_id[aid] = a
        kelas = a.get("sumber_kelas"); lic = norm_lic(a.get("lisensi")); url = a.get("sumber_url") or ""
        if kelas not in KELAS_OK: fail.append(f"{aid}: sumber_kelas '{kelas}' tidak sah {sorted(KELAS_OK)}")
        d = host_dilarang(url) if url else None
        if d: fail.append(f"{aid}: sumber {d} DILARANG (klip kreator lain / platform / film-TV — K9 §4)")
        if kelas in ("publik_arsip", "cc", "stock_gratis") and not url: fail.append(f"{aid}: sumber_url wajib untuk kelas {kelas}")
        if not lic: fail.append(f"{aid}: lisensi kosong")
        elif LISENSI_TOLAK.search(lic) and lic not in LISENSI_OK: fail.append(f"{aid}: lisensi {a.get('lisensi')} DITOLAK (NC/ND/hak cipta penuh/tidak jelas)")
        elif lic not in LISENSI_OK: fail.append(f"{aid}: lisensi '{a.get('lisensi')}' tidak ada di daftar putih (tambahkan hanya lewat keputusan tertulis)")
        else:
            need, note = LISENSI_OK[lic]
            if lic in SA_KEYS: warn.append(f"{aid}: {note}")
            if kelas in ("publik_arsip", "cc", "stock_gratis"):
                if not a.get("halaman_lisensi_url"): fail.append(f"{aid}: halaman_lisensi_url wajib (bukti lisensi per berkas)")
                if not a.get("tanggal_baca_lisensi"): fail.append(f"{aid}: tanggal_baca_lisensi wajib")
            if need and not str(a.get("atribusi_teks") or "").strip(): fail.append(f"{aid}: lisensi {a.get('lisensi')} butuh atribusi_teks")
            if str(a.get("atribusi_teks") or "").strip(): attr.append(f"{a.get('atribusi_teks').strip()}")
        if kelas == "ai" and lic != "AI-GENERATED": fail.append(f"{aid}: kelas ai harus berlisensi AI-GENERATED")
        if a.get("ai_generated") is True and kelas != "ai": fail.append(f"{aid}: ai_generated=true tetapi sumber_kelas '{kelas}'")
        if kelas == "ai" and a.get("ai_generated") is not True: fail.append(f"{aid}: kelas ai tetapi ai_generated bukan true")
        sh = str(a.get("sha256") or "").lower()
        if not HEX64.match(sh): fail.append(f"{aid}: sha256 tidak sah")
        else:
            if sh in seen_sha: warn.append(f"{aid}: sha256 sama dengan {seen_sha[sh]} (aset ganda)")
            seen_sha[sh] = aid
            if root and a.get("berkas"):
                fp = os.path.join(root, a["berkas"])
                if not os.path.exists(fp): warn.append(f"{aid}: berkas {a['berkas']} tidak ada di --root (sha256 tidak diverifikasi)")
                elif sha256_file(fp) != sh: fail.append(f"{aid}: sha256 TIDAK cocok dengan berkas {a['berkas']}")
        if a.get("ai_generated") is True:
            ai = a.get("ai") or {}
            if not ai.get("tool"): fail.append(f"{aid}: ai.tool wajib")
            re_ = ai.get("realistis")
            if not isinstance(re_, bool): fail.append(f"{aid}: ai.realistis harus true/false (keputusan produser; K9 §6)")
            else:
                need_disc = re_ is True
                row = {"id": aid, "realistis": re_, "menggambarkan": ai.get("menggambarkan"), "perlu_pengungkapan_youtube": need_disc, "label_layar": ai.get("label_layar")}
                ai_rows.append(row)
                if need_disc and not str(ai.get("label_layar") or "").strip(): fail.append(f"{aid}: AI realistis -> label_layar wajib (mis. 'REKONSTRUKSI AI')")
                if (not need_disc) and ai.get("menggambarkan") in ("orang_nyata", "peristiwa_nyata", "tempat_nyata") and not str(ai.get("label_layar") or "").strip():
                    warn.append(f"{aid}: ilustrasi AI non-realistis tentang hal nyata — beri label 'ILUSTRASI AI' (anjuran)")
                if need_disc and ai.get("menggambarkan") == "orang_nyata": warn.append(f"{aid}: wajah/tubuh orang NYATA oleh AI realistis — risiko tertinggi; pertimbangkan tanpa wajah/siluet")
    perlu = any(r["perlu_pengungkapan_youtube"] for r in ai_rows)
    res = []
    res.append(chk("lisensi_sumber_atribusi_sha", "FAIL" if fail else ("WARN" if warn else "PASS"), "; ".join(fail + warn) or f"{len(items)} aset sesuai", gagal=fail, peringatan=warn))
    res.append(chk("pengungkapan_ai_youtube", "MANUAL" if perlu else "PASS",
                   ("WAJIB set 'altered or synthetic content' = Ya di YouTube Studio (ada aset AI realistis: " + ", ".join(r["id"] for r in ai_rows if r["perlu_pengungkapan_youtube"]) + ") + label di layar")
                   if perlu else "tidak ada aset AI realistis (verifikasi manusia di G-HUMAN tetap berlaku)", aset_ai=ai_rows))
    if prev:
        pk = {(x.get("sha256") or "").lower() for x in prev.get("aset", [])} | {x.get("sumber_url") for x in prev.get("aset", []) if x.get("sumber_url")}
        reused = [a.get("id") for a in items if (a.get("sha256") or "").lower() in pk or (a.get("sumber_url") and a.get("sumber_url") in pk)]
        frac = len(reused) / len(items)
        res.append(chk("variasi_antar_video", "WARN" if frac > 0.25 else "PASS", f"{len(reused)}/{len(items)} aset ({frac:.0%}) sama dengan video sebelumnya (ambang WARN 25% [T])", sama=reused))
    summary = {"n_aset": len(items), "perlu_pengungkapan_ai": perlu, "atribusi": sorted(set(attr))}
    return res, summary

# ---------------------------------------------------------------- rencana: dua kontrak -> satu bentuk
VIDEO_EXT = (".mp4", ".mov", ".webm", ".ogv", ".mkv")
GERAK_SAH = ("diam", "kamera", "ken_burns", "isi", "bangun", "parallax")

def plan_shots(plan):
    """Normalisasi DUA kontrak rencana menjadi daftar shot seragam (perbaikan B1, 2026-12-03).
    Kontrak story-and-shots: plan["shots"][] {id, durasi, aset, gerak, kelas/jenis_beat, klaim_narasi, bukti_visual, lapis}.
    Kontrak warisan K9:      plan["ids"][].shots[] {shot, mulai_s, aset, gerak, jenis, narasi_menambah, niat_visual}.
    -> [{shot, durasi_s, mulai_s, aset, gerak, jenis, narasi_menambah, niat_visual, lapis, src_in, format}]
    Durasi shots[] dari kolom `durasi` (mulai kumulatif); warisan dari selisih `mulai_s` (+ durasi_estimasi_s)."""
    out = []
    if isinstance(plan.get("shots"), list):
        t = 0.0
        for sh in plan["shots"]:
            d = float(sh.get("durasi") or sh.get("durasi_s") or 0.0)
            out.append({"shot": sh.get("id") or sh.get("shot"), "durasi_s": round(d, 3), "mulai_s": round(t, 3),
                        "aset": sh.get("aset"), "gerak": sh.get("gerak"),
                        "jenis": sh.get("jenis") or sh.get("kelas") or sh.get("jenis_beat"),
                        "narasi_menambah": sh.get("narasi_menambah") or sh.get("klaim_narasi"),
                        "niat_visual": sh.get("niat_visual") or sh.get("bukti_visual"),
                        "lapis": sh.get("lapis"), "src_in": sh.get("src_in", 0.0), "format": "shots"})
            t += d
        return out
    shots = [sh for it in plan.get("ids", []) for sh in it.get("shots", [])]
    tot = float(plan.get("durasi_estimasi_s") or 0.0)
    starts = [float(x.get("mulai_s") or 0.0) for x in shots] + [tot]
    for si, sh in enumerate(shots):
        out.append({"shot": sh.get("shot") or sh.get("id"), "durasi_s": round(starts[si + 1] - starts[si], 3),
                    "mulai_s": starts[si], "aset": sh.get("aset"), "gerak": sh.get("gerak"), "jenis": sh.get("jenis"),
                    "narasi_menambah": sh.get("narasi_menambah"), "niat_visual": sh.get("niat_visual"),
                    "lapis": sh.get("lapis"), "src_in": sh.get("src_in", 0.0), "format": "ids"})
    return out

# ---------------------------------------------------------------- coverage
def words(s): return set(re.findall(r"\w+", str(s or "").lower()))

def check_coverage(plan, ledger=None, tahap="skeleton", max_gap=8.0, max_run_jenis=5):
    lvl = "FAIL" if tahap == "final" else "WARN"
    ushots = plan_shots(plan)
    if not ushots:
        return [chk("rencana_kosong", "FAIL", "0 shot terbaca dari rencana (kontrak shots[] maupun ids[].shots kosong) — cakupan tidak dapat dinilai; PASS hampa dilarang (perbaikan B1, 2026-12-03)")]
    miss_aset, miss_add, desc, bad_ref = [], [], [], []
    ledger_ids = {a.get("id") for a in (ledger or {}).get("aset", [])}
    use, seq = {}, []
    for sh in ushots:
            sid = sh.get("shot"); ref = sh.get("aset"); refs = ref if isinstance(ref, list) else ([ref] if ref else [])
            if not refs and sh.get("jenis") != "belum_ditentukan": miss_aset.append(sid)
            elif not refs: miss_aset.append(sid)
            for r in refs:
                use[r] = use.get(r, 0) + 1
                if ledger is not None and r not in ledger_ids: bad_ref.append(f"{sid}->{r}")
            add = str(sh.get("narasi_menambah") or "").strip()
            if len(add.split()) < 3: miss_add.append(sid)
            elif words(add) and words(sh.get("niat_visual")) and len(words(add) & words(sh["niat_visual"])) / len(words(add)) > 0.8: desc.append(sid)
            seq.append(sh.get("jenis"))
    res = []
    res.append(chk("shot_punya_aset", lvl if (miss_aset or bad_ref) else "PASS", f"tanpa aset: {len(miss_aset)} · rujukan ledger tidak ada: {bad_ref}" if (miss_aset or bad_ref) else "semua shot punya aset di ledger", tanpa_aset=miss_aset[:40]))
    if bad_ref: res[-1]["status"] = "FAIL"
    res.append(chk("narasi_menambah_info", lvl if (miss_add or desc) else "PASS",
                   (f"{len(miss_add)} shot belum menyatakan apa yang narasi tambahkan (>=3 kata)" if miss_add else "") + ("; " if miss_add and desc else "") +
                   (f"{len(desc)} shot: 'narasi_menambah' hanya mengulang niat visual (narasi yang cuma mendeskripsikan gambar = risiko reused/inauthentic)" if desc else "") or "tiap shot punya penambah informasi tertulis",
                   belum=miss_add[:40], mengulang=desc[:40]))
    # hening-narasi beruntun
    total = plan.get("durasi_estimasi_s") or 0.0
    iv = sorted((v["mulai_s"], v["akhir_s"]) for it in plan.get("ids", []) for v in it.get("vo", []))
    gaps, t = [], 0.0
    for a, b in iv:
        if a - t > 1e-6: gaps.append((t, a))
        t = max(t, b)
    if total - t > 1e-6: gaps.append((t, total))
    longest = max(gaps, key=lambda g: g[1] - g[0], default=(0, 0))
    if not iv: res.append(chk("tanpa_narasi_beruntun", "WARN", "shot_plan tanpa blok `vo` (jalankan naskah_to_clipper.py v0.9.0)"))
    else:
        ln = longest[1] - longest[0]
        res.append(chk("tanpa_narasi_beruntun", "FAIL" if ln > max_gap else "PASS",
                       f"rentang visual tanpa narasi terpanjang {ln:.1f} dtk ({longest[0]:.1f}–{longest[1]:.1f}); maks {max_gap:.0f} dtk [heuristik T]", terpanjang=[round(x, 2) for x in longest]))
    # hook <= 15 dtk pertama, premis <= 30 dtk (hanya WAKTU; isi hook dimiliki script-forge, K9 §13). ID penutup ditetapkan produser di shot_plan.
    ends = {it["id"]: max((v["akhir_s"] for v in it.get("vo", [])), default=None) for it in plan.get("ids", [])}
    hp, bad_hp, miss_hp = [], [], []
    for key, lim, nm in (("hook_akhir_id", 15.0, "hook"), ("premis_akhir_id", 30.0, "premis")):
        rid = plan.get(key)
        if not rid: miss_hp.append(key)
        elif ends.get(rid) is None: bad_hp.append(f"{key}={rid} tidak ada di shot_plan")
        else:
            hp.append(f"{nm} selesai {ends[rid]:.1f} dtk (maks {lim:.0f})")
            if ends[rid] > lim: bad_hp.append(f"{nm} selesai {ends[rid]:.1f} dtk > {lim:.0f}")
    res.append(chk("hook_premis_waktu", "FAIL" if bad_hp else (lvl if miss_hp else "PASS"),
                   ("; ".join(bad_hp) if bad_hp else "") + (("; " if bad_hp else "") + f"belum ditetapkan: {miss_hp} (isi ID penutup hook/premis di shot_plan.json)" if miss_hp else "") or "; ".join(hp) + " — isi/rumusan hook dinilai di G-SCRIPT-IN (script-forge), bukan di sini"))
    run = best = 1
    for a, b in zip(seq, seq[1:]):
        run = run + 1 if (a == b and a) else 1; best = max(best, run)
    res.append(chk("variasi_dalam_video", "WARN" if best > max_run_jenis else "PASS", f"deret terpanjang jenis shot sama: {best} (WARN > {max_run_jenis}) [T]"))
    over = {k: v for k, v in use.items() if v > 2}
    res.append(chk("aset_dipakai_ulang", "WARN" if over else "PASS", f"aset dipakai > 2x: {over}" if over else "tidak ada aset dipakai > 2x"))
    return res

# ---------------------------------------------------------------- SRT / VTT / chapters
def ts(t, vtt=False):
    ms = int(round(float(t) * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}{'.' if vtt else ','}{ms:03d}"

def wrap2(text, n):
    if len(text) <= n: return text
    ws = text.split(); best, bi, acc = None, 0, 0
    for i, w in enumerate(ws[:-1]):
        acc += len(w) + (1 if i else 0)
        if best is None or abs(acc - len(text) / 2) < best: best, bi = abs(acc - len(text) / 2), i
    return " ".join(ws[:bi + 1]) + "\n" + " ".join(ws[bi + 1:])

def cards_to_cues(cards, max_chars=42):
    cs = sorted(cards, key=lambda c: c["start"]); out = []
    for c in cs:
        if c.get("kind", "caption") != "caption": continue
        out.append((float(c["start"]), float(c["end"]), wrap2(c["text"], max_chars)))
    return out

def make_srt(cards, vtt=False, max_chars=42):
    cues = cards_to_cues(cards, max_chars); out = ["WEBVTT", ""] if vtt else []
    for k, (a, b, t) in enumerate(cues, 1):
        if not vtt: out.append(str(k))
        out += [f"{ts(a, vtt)} --> {ts(b, vtt)}", t, ""]
    return "\n".join(out)

def fmt_chap(t):
    t = int(t); h, r = divmod(t, 3600); m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

def make_chapters(plan, min_s=10):
    chs = plan.get("chapters") or []; probs = []
    lines = []
    for k, c in enumerate(chs):
        start = 0 if k == 0 else c["mulai_s"]
        lines.append((start, (c.get("judul") or "").strip()))
        if c.get("judul_perlu_diisi") or not (c.get("judul") or "").strip(): probs.append(f"bab {c.get('bab')}: judul belum diisi")
        if c.get("akhir_s") is not None and c["akhir_s"] - c["mulai_s"] < min_s: probs.append(f"bab {c.get('bab')}: < {min_s} dtk (YouTube mengabaikan daftar chapter bila ada bab < 10 dtk)")
    if len(chs) < 3: probs.append("YouTube butuh >= 3 chapter (dan yang pertama di 0:00)")
    if not plan.get("durasi_terukur", False): probs.append("durasi masih ESTIMASI — timestamp harus dihitung ulang dari video final (ekspor ulang setelah render)")
    return "\n".join(f"{fmt_chap(t)} {j}" for t, j in lines), probs

# ---------------------------------------------------------------- project.json untuk render.py
KB = [  # siklus gerak Ken Burns (deterministik per indeks shot) — zoom dan pan bergantian agar tidak monoton
    {"zoom": [1.0, 1.10], "focus": [0.5, 0.5]},
    {"zoom": [1.12, 1.12], "focus": {"from": [0.15, 0.5], "to": [0.85, 0.5]}},
    {"zoom": [1.10, 1.0], "focus": [0.5, 0.5]},
    {"zoom": [1.12, 1.12], "focus": {"from": [0.85, 0.5], "to": [0.15, 0.5]}},
]

def build_project(plan, ledger, root, script_cards, music=None, lufs=-16.0, tp=-1.5, xfade=0.5, final="final.mp4", vbitrate="8000k", hening=None):
    """-> (project dict, daftar masalah). Masalah non-kosong = rakit GAGAL (pemanggil keluar 1).
    v0.10.0 (B1): membaca plan_shots() (dua kontrak); nilai `gerak` diterjemahkan ke segmen render yang
    BENAR-BENAR bergerak (kamera/ken_burns -> Ken Burns; bangun -> still `reveal`; parallax -> segmen
    `parallax` berlapis dari kolom `lapis`); gerak tak dikenal / isi pada still / gerak kosong pada
    kontrak shots[] / rencana 0 shot = masalah keras, bukan still mati senyap."""
    led = {a["id"]: a for a in ledger.get("aset", [])}; segs, probs, k = [], [], 0
    ushots = plan_shots(plan)
    if not ushots:
        probs.append("rencana kosong: 0 shot terbaca (kontrak shots[] maupun ids[].shots) — 0 segmen BUKAN sukses; rakit dibatalkan")
    # Total linimasa = JUMLAH durasi shot (kebenaran linimasa video), BUKAN target_durasi/durasi_estimasi_s:
    # keduanya boleh basi terhadap shot-nya sendiri (contoh resmi story-and-shots: target 72,0 vs jumlah
    # shot 73,1 — memakai target membuat bed berhenti 1,1 dtk sebelum video usai = ekor hening digital
    # tak terencana, temuan uji resmi tahap 3). Untuk format warisan jumlah ini sama dengan total lama
    # menurut konstruksi (selisih mulai_s meneleskop). Selisih terhadap total terdeklarasi dicatat, bukan fatal.
    tot = round(sum(s["durasi_s"] for s in ushots), 3)
    diny = plan.get("durasi_estimasi_s") or plan.get("target_durasi")
    for sh in ushots:
        ref = sh.get("aset"); ref = ref[0] if isinstance(ref, list) and ref else ref
        a = led.get(ref)
        if not a or not a.get("berkas"): probs.append(f"{sh.get('shot')}: aset '{ref}' tidak ada di ledger / tanpa berkas"); continue
        gerak = sh.get("gerak")
        if gerak is not None and gerak not in GERAK_SAH:
            probs.append(f"{sh.get('shot')}: gerak '{gerak}' tidak dikenal (sah: { '/'.join(GERAK_SAH) }) — ditolak, bukan dirender diam senyap"); continue
        if gerak is None and sh.get("format") == "shots":
            probs.append(f"{sh.get('shot')}: kolom gerak kosong pada kontrak shots[] — rencana wajib menyebut gerak tiap shot"); continue
        is_clip = a.get("jenis") == "clip" or str(a.get("berkas") or "").lower().endswith(VIDEO_EXT)
        td = xfade if (segs and xfade > 0) else 0.0
        seg = {"src": os.path.join(root, a["berkas"]), "dur": round(sh["durasi_s"] + td, 3), "_shot": sh["shot"], "_gerak": gerak}
        if td: seg["transition_in"] = {"type": "fade", "dur": td}
        if is_clip:
            if gerak == "diam":   # klip yang direncanakan diam = bekukan frame-nya (freeze), bukan putar
                seg.update({"type": "freeze", "src_in": float(sh.get("src_in", 0.0)), "mode": "cover"})
            else:                 # klip sudah bergerak dari dalam (isi/kamera/bangun oleh renderer spec-nya)
                seg.update({"type": "clip", "src_in": float(sh.get("src_in", 0.0)), "mode": "cover"})
        elif gerak == "parallax":
            lapis = sh.get("lapis")
            if not lapis or len(lapis) < 2:
                probs.append(f"{sh.get('shot')}: gerak=parallax butuh kolom lapis (>= 2 id aset lapis, belakang->depan) — tanpa lapis, parallax tidak dapat dirender jujur"); continue
            layers, gagal_lapis = [], False
            for li, lp in enumerate(lapis):
                lid = lp.get("aset") if isinstance(lp, dict) else lp
                la = led.get(lid)
                if not la or not la.get("berkas"): probs.append(f"{sh.get('shot')}: lapis '{lid}' tidak ada di ledger / tanpa berkas"); gagal_lapis = True; break
                depth = lp.get("kedalaman") if isinstance(lp, dict) else None
                layers.append({"src": os.path.join(root, la["berkas"]),
                               "depth": float(depth) if depth is not None else (li / (len(lapis) - 1) if len(lapis) > 1 else 0.0)})
            if gagal_lapis: continue
            seg.pop("src"); seg.update({"type": "parallax", "layers": layers})
        elif gerak == "isi":
            probs.append(f"{sh.get('shot')}: gerak=isi pada aset still '{ref}' — isi bergerak butuh aset klip; still tidak bergerak dari dalam"); continue
        else:
            seg["type"] = "still"
            if gerak in ("kamera", "ken_burns"):
                seg.update(KB[k % len(KB)]); k += 1
            elif gerak == "bangun":
                seg["reveal"] = True
            # gerak diam / None (warisan) -> still diam, memang itu maknanya
        segs.append(seg)
    items = [{"role": "vo", "src": g["audio"], "at": g["offset"]} for g in script_cards.get("groups", [])]
    total = tot
    audio = {"items": items, "master": {"fade_out": {"start": round(max(total - 1.5, 0), 3), "dur": 1.5}}}
    if music:
        items.append({"role": "music", "src": music, "loop": True, "dur": round(total, 3), "gain_db": -20.0})
        audio["duck"] = {"key": ["vo"], "target": ["music"], "threshold": 0.025, "ratio": 6, "attack": 80, "release": 400, "makeup": 1}
    proj = {"_catatan": "dirakit k9_tools.py project [T]. Loudness = keputusan per-proyek K9 (BUKAN lock #3); caption = SRT terpisah (tanpa kartu burned-in).",
            "schema": 2, "out": final, "work": "work", "size": [1920, 1080], "fps": 30, "still_fast": True, "chunk_segments": 8, "segments": segs, "audio": audio,
            "encode": {"preset": "veryfast", "vbitrate": vbitrate, "maxrate": "10000k", "bufsize": "16000k", "abitrate": "192k"},
            "loudness": {"I": lufs, "TP": tp, "TP_pass1": tp, "LRA": 11}}
    hen = hening if hening is not None else plan.get("hening")
    if hen: proj["hening"] = hen
    if diny and abs(float(diny) - tot) > 0.5:
        proj["_peringatan_total"] = (f"total terdeklarasi di rencana ({diny} dtk) berbeda dari jumlah durasi shot "
                                     f"({tot} dtk); yang dipakai = jumlah shot (kebenaran linimasa). Periksa rencana.")
    return proj, probs

def report(res, out=None):
    for x in res: print(f"{x['status']:<6} {x['id']:<28} {x['detail']}")
    if out: json.dump({"cek": res}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 1 if any(x["status"] == "FAIL" for x in res) else 0

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); sp = ap.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("ledger"); a.add_argument("--ledger", required=True); a.add_argument("--root"); a.add_argument("--attribusi-out"); a.add_argument("--prev-ledger"); a.add_argument("--out")
    b = sp.add_parser("coverage"); b.add_argument("--shot-plan", required=True); b.add_argument("--ledger"); b.add_argument("--tahap", choices=["skeleton", "final"], default="skeleton")
    b.add_argument("--max-tanpa-narasi", type=float, default=8.0); b.add_argument("--out")
    c = sp.add_parser("srt"); c.add_argument("--cards", required=True); c.add_argument("--out", required=True); c.add_argument("--vtt", action="store_true"); c.add_argument("--max-chars", type=int, default=42)
    e = sp.add_parser("project"); e.add_argument("--shot-plan", required=True); e.add_argument("--ledger", required=True); e.add_argument("--root", required=True)
    e.add_argument("--script-cards", required=True); e.add_argument("--out", required=True); e.add_argument("--music"); e.add_argument("--hening"); e.add_argument("--lufs", type=float, default=-16.0)
    e.add_argument("--tp", type=float, default=-1.5); e.add_argument("--xfade", type=float, default=0.5); e.add_argument("--final", default="final.mp4")
    d = sp.add_parser("chapters"); d.add_argument("--shot-plan", required=True); d.add_argument("--out"); d.add_argument("--min-s", type=float, default=10)
    x = ap.parse_args(); L = lambda p: json.load(open(p, encoding="utf-8"))
    if x.cmd == "ledger":
        res, summ = check_ledger(L(x.ledger), x.root, L(x.prev_ledger) if x.prev_ledger else None)
        if x.attribusi_out: open(x.attribusi_out, "w", encoding="utf-8").write("\n".join(summ.get("atribusi", [])) + "\n")
        sys.exit(report(res, x.out))
    if x.cmd == "coverage":
        sys.exit(report(check_coverage(L(x.shot_plan), L(x.ledger) if x.ledger else None, x.tahap, x.max_tanpa_narasi), x.out))
    if x.cmd == "srt":
        cj = L(x.cards); cards = cj["cards"] if isinstance(cj, dict) else cj
        open(x.out, "w", encoding="utf-8", newline="\n").write(make_srt(cards, x.vtt, x.max_chars)); print(f"OK {len(cards_to_cues(cards))} cue -> {x.out}"); return
    if x.cmd == "project":
        proj, probs = build_project(L(x.shot_plan), L(x.ledger), x.root, L(x.script_cards), x.music, x.lufs, x.tp, x.xfade, x.final,
                                    hening=(L(x.hening) if x.hening else None))
        for p in probs: print("MASALAH:", p, file=sys.stderr)
        if probs: sys.exit(1)
        if not proj["segments"]: print("MASALAH: project 0 segmen — ditolak (0 segmen bukan sukses)", file=sys.stderr); sys.exit(1)
        json.dump(proj, open(x.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f"OK {len(proj['segments'])} segmen -> {x.out}"); return
    if x.cmd == "chapters":
        txt, probs = make_chapters(L(x.shot_plan), x.min_s); print(txt)
        for p in probs: print("PERINGATAN:", p, file=sys.stderr)
        if x.out: open(x.out, "w", encoding="utf-8", newline="\n").write(txt + "\n")
        sys.exit(1 if any(("< " in p or "butuh" in p) for p in probs) else 0)

if __name__ == "__main__":
    main()
