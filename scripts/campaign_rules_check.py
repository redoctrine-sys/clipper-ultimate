#!/usr/bin/env python3
"""campaign_rules_check.py — hard gate aturan campaign, ditegakkan mesin (v0.12.2 [T]).

Membaca `campaign-rules.json` (skema: templates/campaign-rules.example.json) dan menahan klip
yang melanggar. FAIL-CLOSED: berkas hilang/rusak/masih templat, data yang dibutuhkan tidak
diberikan, atau butir manual belum di-ack terverifikasi = DITAHAN (exit 1). Hanya exit 0 yang berarti lolos.
Tanpa jaringan, tanpa login, tanpa kredensial; membaca berkas lokal saja, menulis hanya --out bila diminta.

Tahap:
  --tahap produksi   cek berkas aturan + status/deadline/budget campaign (sebelum memilih momen; tanpa data klip)
  --tahap pra-upload (bawaan) tambah cek klip: durasi, teks wajib/terlarang, ucapan wajib, platform, ack manual
                     (references/campaign-rewards.md §5 dan §6)

Contoh:
  python3 campaign_rules_check.py --rules campaign-rules.json --tahap produksi
  python3 campaign_rules_check.py --rules campaign-rules.json --video final.mp4 --title "..." \\
      --caption caption_tiktok.txt --platform youtube --transcript work/transcript.json \\
      --hook-s 4.9 --ack ack.json [--submit-hari-ini 1]
Exit: 0 = LOLOS, 1 = DITAHAN, 2 = salah pakai (argumen).
"""
import argparse, datetime, json, os, re, subprocess, sys

SUBMIT_MODES = ("tempel_url", "picker_akun_terhubung", "wizard_platform")
PLATFORMS_CAMPAIGN = ("content-rewards", "clipster", "konten.com", "vyro", "whop-bounties")
PLACEHOLDER = re.compile(r"<[^<>]+>|YYYY-MM-DD")
BUKTI_MIN_CHARS = 10  # ambang jaga-jaga terhadap ack "ok"/"-" [T]
SPEC_KEYS = ("logo", "watermark", "end_card", "larangan_ai_voice")


# ---------- util ----------
def _norm_spoken(s):
    s = re.sub(r"[^\w\s]", " ", str(s).casefold())
    return " ".join(s.split())


def _find_token(text, term, case_sensitive):
    """Cocok bila `term` muncul sebagai token utuh (tidak menempel pada huruf/angka di kanan/kiri), agar #ad tidak lolos oleh #adventure."""
    flags = 0 if case_sensitive else re.IGNORECASE
    return re.search(r"(?<!\w)" + re.escape(term) + r"(?!\w)", text, flags) is not None


def _parse_date(s):
    try:
        return datetime.date.fromisoformat(str(s))
    except (ValueError, TypeError):
        return None


def _walk_strings(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if str(k).startswith("_"):
                continue
            yield from _walk_strings(v, f"{path}.{k}" if path else str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _walk_strings(v, f"{path}[{i}]")
    elif isinstance(o, str):
        yield path, o


def _lst(d, k):
    """Daftar dari rules[k]; bukan daftar -> [] (kesalahan tipe sudah dicatat FAIL terpisah, tidak boleh membuat crash)."""
    v = d.get(k)
    return v if isinstance(v, list) else []


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def load_spoken(path):
    """Teks ucapan dari transkrip: teks polos, atau JSON whisper-cli (`transcription[].text`), `segments[].text`, `text`."""
    raw = open(path, encoding="utf-8").read()
    try:
        d = json.loads(raw)
    except ValueError:
        return raw
    if isinstance(d, dict):
        for key in ("transcription", "segments"):
            if isinstance(d.get(key), list):
                return " ".join(str(x.get("text", "")) for x in d[key] if isinstance(x, dict))
        if isinstance(d.get("text"), str):
            return d["text"]
    if isinstance(d, list):
        return " ".join(str(x.get("text", "")) if isinstance(x, dict) else str(x) for x in d)
    return raw


def probe_duration(video):
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", video],
                       capture_output=True, text=True, timeout=60)
    return float(p.stdout.strip())


# ---------- inti: fungsi murni ----------
def check_rules(rules, clip=None, today=None, tahap="pra-upload", max_umur_cek_hari=1, skipper_putuskan=False):
    """Kembalikan daftar (status, nama, detail); status PASS | FAIL | WARN. Ada FAIL = DITAHAN. rules=None -> berkas hilang."""
    out = []

    def add(st, nama, det=""):
        out.append((st, nama, det))

    today = today or datetime.date.today()
    if rules is None:
        add("FAIL", "berkas_aturan", "campaign tanpa berkas aturan ter-encode = ditahan (campaign-rewards.md §5.3)")
        return out
    if not isinstance(rules, dict) or not isinstance(rules.get("campaign"), dict):
        add("FAIL", "berkas_aturan", "bukan objek campaign-rules yang sah (kunci `campaign` hilang)")
        return out
    camp = rules["campaign"]

    # templat belum diisi
    sisa = [p for p, s in _walk_strings(rules) if PLACEHOLDER.search(s)]
    for fld in ("platform", "status_terakhir_dicek"):
        v = camp.get(fld)
        if isinstance(v, str) and " | " in v:
            sisa.append(f"campaign.{fld}")
    if isinstance(rules.get("submit_mode"), str) and " | " in rules["submit_mode"]:
        sisa.append("submit_mode")
    if sisa:
        add("FAIL", "templat_belum_diisi", "masih berisi isian templat: " + ", ".join(sorted(set(sisa))[:8]))
    else:
        add("PASS", "templat_belum_diisi", "")

    # identitas + status campaign (§6: aktif, budget, deadline)
    for fld in ("id", "nama", "url"):
        v = camp.get(fld)
        if not (isinstance(v, str) and v.strip()):
            add("FAIL", f"campaign.{fld}", "kosong")
    if camp.get("platform") not in PLATFORMS_CAMPAIGN:
        add("FAIL", "campaign.platform", f"harus salah satu dari {PLATFORMS_CAMPAIGN}, dapat {camp.get('platform')!r}")
    if camp.get("status_terakhir_dicek") != "aktif":
        add("FAIL", "campaign.status", f"status_terakhir_dicek={camp.get('status_terakhir_dicek')!r}, harus 'aktif'")
    else:
        add("PASS", "campaign.status", "aktif")
    dl = _parse_date(camp.get("deadline"))
    if dl is None:
        add("FAIL", "campaign.deadline", f"tanggal tidak terbaca ({camp.get('deadline')!r}); format YYYY-MM-DD")
    elif dl < today:
        add("FAIL", "campaign.deadline", f"{dl} sudah lewat (hari ini {today})")
    else:
        add("PASS", "campaign.deadline", str(dl))
    sb = camp.get("sisa_budget_usd")
    if not _num(sb) or sb <= 0:
        add("FAIL", "campaign.sisa_budget_usd", f"{sb!r}: habis atau belum diisi")
    else:
        add("PASS", "campaign.sisa_budget_usd", str(sb))
    tc = _parse_date(camp.get("tanggal_cek"))
    if tc is None:
        add("FAIL", "campaign.tanggal_cek", "tidak terbaca; status campaign wajib dicek ulang di halaman platform hari dipakai")
    elif (today - tc).days > max_umur_cek_hari or tc > today:
        add("FAIL", "campaign.tanggal_cek", f"{tc} basi/tidak masuk akal (hari ini {today}, batas umur {max_umur_cek_hari} hari)")
    else:
        add("PASS", "campaign.tanggal_cek", str(tc))
    aksi = camp.get("butuh_aksi_user")
    if aksi:
        if skipper_putuskan:
            add("WARN", "campaign.butuh_aksi_user", f"{aksi} — diputuskan Skipper (--skipper-putuskan)")
        else:
            add("FAIL", "campaign.butuh_aksi_user", f"{aksi} — butuh keputusan Skipper (§0.4); lewati hanya dengan --skipper-putuskan")
    else:
        add("PASS", "campaign.butuh_aksi_user", "tidak ada")

    # aturan klip yang wajib ada
    dmin, dmax = rules.get("dur_min_s"), rules.get("dur_max_s")
    if not (_num(dmin) and _num(dmax) and 0 < dmin <= dmax):
        add("FAIL", "aturan.durasi", f"dur_min_s={dmin!r}, dur_max_s={dmax!r} tidak sah")
    if rules.get("submit_mode") not in SUBMIT_MODES:
        add("FAIL", "aturan.submit_mode", f"harus salah satu dari {SUBMIT_MODES}, dapat {rules.get('submit_mode')!r}")
    for fld in ("text_must", "must_text", "text_banned", "text_must_case_sensitive", "must_spoken", "platforms", "manual"):
        if fld in rules and not isinstance(rules[fld], list):
            add("FAIL", f"aturan.{fld}", "harus berupa daftar")
    plats = rules.get("platforms") if isinstance(rules.get("platforms"), list) else []
    if not plats:
        add("FAIL", "aturan.platforms", "kosong: platform tujuan tidak ditetapkan")

    if tahap == "produksi":
        add("WARN", "tahap", "tahap produksi: cek klip (durasi/teks/ucapan/ack) dilewati; jalankan --tahap pra-upload sebelum posting")
        return out

    # ---------- tahap pra-upload: data klip ----------
    clip = clip or {}
    d = clip.get("durasi_s")
    if not _num(d):
        add("FAIL", "klip.durasi", "durasi tidak diketahui (beri --video atau --duration): tidak diketahui = ditahan")
    elif _num(dmin) and _num(dmax) and dmin <= dmax:
        if d < dmin or d > dmax:
            add("FAIL", "klip.durasi", f"{d:.2f} dtk di luar {dmin}–{dmax} dtk")
        else:
            add("PASS", "klip.durasi", f"{d:.2f} dtk dalam {dmin}–{dmax}")

    pl = clip.get("platform")
    if not pl:
        add("FAIL", "klip.platform", "platform tujuan tidak diberikan (--platform)")
    elif pl not in plats:
        add("FAIL", "klip.platform", f"{pl!r} tidak ada di platforms campaign {plats}")
    else:
        add("PASS", "klip.platform", pl)

    title, cap = clip.get("judul"), clip.get("caption")
    must = [t for t in _lst(rules, "text_must") + _lst(rules, "must_text") if isinstance(t, str) and t]
    must_cs = [t for t in _lst(rules, "text_must_case_sensitive") if isinstance(t, str) and t]
    banned = [t for t in _lst(rules, "text_banned") if isinstance(t, str) and t]
    if (must or must_cs or banned) and title is None and cap is None:
        add("FAIL", "klip.teks", "ada aturan teks tetapi judul/caption tidak diberikan (--title/--caption)")
    else:
        teks = "\n".join(x for x in (title, cap) if x)
        miss = [t for t in must if not _find_token(teks, t, False)] + [t for t in must_cs if not _find_token(teks, t, True)]
        hit = [t for t in banned if t.casefold() in teks.casefold()]  # terlarang: substring, sengaja konservatif
        if miss:
            add("FAIL", "teks_wajib", "tidak ada di judul+caption: " + ", ".join(miss))
        elif must or must_cs:
            add("PASS", "teks_wajib", f"{len(must) + len(must_cs)} butir ada")
        if hit:
            add("FAIL", "teks_terlarang", "ada di judul/caption: " + ", ".join(hit))
        elif banned:
            add("PASS", "teks_terlarang", f"{len(banned)} butir tidak muncul")

    spoken_rules = [t for t in _lst(rules, "must_spoken") if isinstance(t, str) and t]
    if spoken_rules:
        sp = clip.get("ucapan")
        if sp is None:
            add("FAIL", "ucapan_wajib", "must_spoken diisi tetapi transkrip tidak diberikan (--transcript): TIDAK DIPERIKSA = ditahan")
        else:
            n = _norm_spoken(sp)
            miss = [t for t in spoken_rules if _norm_spoken(t) not in n]
            add("FAIL" if miss else "PASS", "ucapan_wajib", ("tidak terucap: " + ", ".join(miss)) if miss else f"{len(spoken_rules)} frasa terucap")

    hm = rules.get("hook_maks_persen")
    if _num(hm) and hm > 0:
        hs = clip.get("hook_s")
        if not _num(hs) or not _num(d) or d <= 0:
            add("FAIL", "hook", "hook_maks_persen diisi tetapi --hook-s/durasi tidak diketahui: ditahan")
        elif hs / d * 100 > hm:
            add("FAIL", "hook", f"hook {hs / d * 100:.1f}% > {hm}%")
        else:
            add("PASS", "hook", f"{hs / d * 100:.1f}% ≤ {hm}%")

    mpd = rules.get("max_per_day")
    if _num(mpd) and mpd > 0:
        n = clip.get("submit_hari_ini")
        if not _num(n):
            add("FAIL", "kuota_harian", "max_per_day diisi tetapi --submit-hari-ini tidak diberikan: ditahan")
        elif n >= mpd:
            add("FAIL", "kuota_harian", f"sudah {int(n)} submit hari ini, batas {int(mpd)}")
        else:
            add("PASS", "kuota_harian", f"{int(n)}/{int(mpd)}")

    # ack manual: tidak pernah ack buta (§5.5)
    ack = clip.get("ack")
    if ack is None:
        ack = rules.get("rules_ack") if isinstance(rules.get("rules_ack"), dict) else {}
    perlu = []
    for m in _lst(rules, "manual"):
        if isinstance(m, dict) and m.get("id"):
            perlu.append((str(m["id"]), "manual"))
        else:
            add("FAIL", "manual", f"butir manual tanpa `id`: {m!r}")
    sp = rules.get("spec_must") if isinstance(rules.get("spec_must"), dict) else {}
    for k in SPEC_KEYS:
        v = sp.get(k)
        if v not in (None, False, "", {}, []):
            perlu.append((f"spec_{k}", "spec_must"))
    bad = []
    for kid, asal in perlu:
        rec = ack.get(kid) if isinstance(ack, dict) else None
        if not (isinstance(rec, dict) and rec.get("diverifikasi") is True
                and isinstance(rec.get("bukti"), str) and len(rec["bukti"].strip()) >= BUKTI_MIN_CHARS):
            bad.append(kid)
    if bad:
        add("FAIL", "ack_manual", "belum di-ack terverifikasi (butuh {diverifikasi:true, bukti:'≥10 karakter'}): " + ", ".join(bad))
    elif perlu:
        add("PASS", "ack_manual", f"{len(perlu)} butir ber-ack")
    ids = {k for k, _ in perlu}
    extra = [k for k in (ack or {}) if not str(k).startswith("_") and k not in ids]
    if extra:
        add("WARN", "ack_tak_dikenal", "ack untuk id yang tidak ada di manual/spec_must: " + ", ".join(map(str, extra)))
    return out


def verdict(results):
    return "DITAHAN" if any(s == "FAIL" for s, _, _ in results) else "LOLOS"


# ---------- CLI ----------
def main(argv=None):
    ap = argparse.ArgumentParser(description="Hard gate aturan campaign (fail-closed).")
    ap.add_argument("--rules", help="campaign-rules.json; tanpa/hilang = DITAHAN")
    ap.add_argument("--tahap", choices=("produksi", "pra-upload"), default="pra-upload")
    ap.add_argument("--video"); ap.add_argument("--duration", type=float)
    ap.add_argument("--title"); ap.add_argument("--caption", help="berkas teks caption ATAU teks langsung")
    ap.add_argument("--platform"); ap.add_argument("--transcript", help="teks polos atau JSON whisper-cli")
    ap.add_argument("--hook-s", type=float); ap.add_argument("--submit-hari-ini", type=int)
    ap.add_argument("--ack", help="JSON data klip: {\"rules_ack\": {id: {diverifikasi:true, bukti:'...'}}} atau langsung {id: {...}}")
    ap.add_argument("--today", help="YYYY-MM-DD (uji)"); ap.add_argument("--max-umur-cek-hari", type=int, default=1)
    ap.add_argument("--skipper-putuskan", action="store_true", help="catat bahwa Skipper sudah memutuskan butir butuh_aksi_user")
    ap.add_argument("--out", help="tulis laporan JSON")
    a = ap.parse_args(argv)

    rules, err = None, None
    if not a.rules:
        err = "tidak ada --rules"
    elif not os.path.isfile(a.rules):
        err = f"berkas tidak ditemukan: {a.rules}"
    else:
        try:
            rules = json.load(open(a.rules, encoding="utf-8"))
        except (ValueError, OSError) as e:
            err = f"berkas rusak: {e}"
    today = _parse_date(a.today) if a.today else datetime.date.today()
    if today is None:
        print("--today harus YYYY-MM-DD", file=sys.stderr)
        return 2

    clip = {"platform": a.platform, "judul": a.title, "hook_s": a.hook_s, "submit_hari_ini": a.submit_hari_ini}
    if a.tahap == "pra-upload" and rules is not None:
        d = a.duration
        if d is None and a.video:
            try:
                d = probe_duration(a.video)
            except Exception as e:
                print(f"WARN ffprobe gagal ({e}); durasi tidak diketahui", file=sys.stderr)
        clip["durasi_s"] = d
        if a.caption is not None:
            clip["caption"] = open(a.caption, encoding="utf-8").read() if os.path.isfile(a.caption) else a.caption
        if a.transcript:
            clip["ucapan"] = load_spoken(a.transcript)
        if a.ack:
            ad = json.load(open(a.ack, encoding="utf-8"))
            clip["ack"] = ad.get("rules_ack", ad) if isinstance(ad, dict) else {}
    res = check_rules(rules, clip, today, a.tahap, a.max_umur_cek_hari, a.skipper_putuskan)
    if err:
        res = [("FAIL", "berkas_aturan", err + " — campaign tanpa berkas aturan ter-encode = ditahan")]
    for s, n, dtl in res:
        print(f"{s:4} {n}" + (f": {dtl}" if dtl else ""))
    v = verdict(res)
    print(f"VONIS: {v}" + ("" if v == "LOLOS" else " — klip/campaign TIDAK boleh lanjut sampai semua FAIL dibetulkan (fail-closed)"))
    if a.out:
        json.dump({"vonis": v, "tahap": a.tahap, "hasil": [{"status": s, "cek": n, "detail": d} for s, n, d in res]},
                  open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0 if v == "LOLOS" else 1


if __name__ == "__main__":
    sys.exit(main())
