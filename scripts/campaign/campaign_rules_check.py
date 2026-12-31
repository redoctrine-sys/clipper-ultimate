#!/usr/bin/env python3
"""campaign_rules_check.py — hard gate aturan campaign, ditegakkan mesin (v0.12.2 [T]).

Membaca `campaign-rules.json` (skema: templates/campaign-rules.example.json) dan menahan klip
yang melanggar. FAIL-CLOSED: berkas hilang/rusak/masih templat, data yang dibutuhkan tidak
diberikan, atau butir manual belum di-ack terverifikasi = DITAHAN (exit 1). Hanya exit 0 yang berarti lolos.
Tanpa jaringan, tanpa login, tanpa kredensial; membaca berkas lokal saja, menulis hanya --out bila diminta.

Tahap:
  --tahap produksi   cek berkas aturan + status/deadline/budget campaign (sebelum memilih momen; tanpa data klip)
  --tahap pra-upload (bawaan) tambah cek klip: durasi, teks wajib/terlarang, ucapan wajib, platform, ack manual
                     (lapisan/campaign/campaign-rewards.md §5 dan §6)

Contoh:
  python3 campaign_rules_check.py --rules campaign-rules.json --tahap produksi
  python3 campaign_rules_check.py --rules campaign-rules.json --video final.mp4 --title "..." \\
      --caption caption_tiktok.txt --platform youtube --transcript work/transcript.json \\
      --hook-s 4.9 --ack ack.json [--submit-hari-ini 1]
v0.14.0 [T]: semua papan di papan.py dikenal; deadline/sisa budget "tidak diketahui" = FAIL sejak N5 keputusan pemilik 29 Des 2026 (dulu WARN); "tanpa deadline"/"tanpa batas" eksplisit + bukti = PASS;
`geo` {negara, min_persen} + `engagement_min_persen` dibandingkan dengan --geo-persen/--engagement akun (di bawah syarat = FAIL, belum
terukur = WARN); `caption_must` = token utuh di CAPTION saja; jendela submit = yang terpendek antara berkas aturan dan papan;
--qc qc_report.json: sha256 video final harus sama dengan --video, tanpa FAIL/PENDING (`wajib_qc: true` = laporan wajib ada).
v0.23.4 [T]: --brief-audit brief-audit.json; PENDING/FAIL = DITAHAN. Review 29 Des T1/T5: pra-upload tanpa --qc/--brief-audit/--video = FAIL bawaan; durasi selalu ffprobe, --duration beda >1 frame = FAIL.
N1 lanjutan 29 Des: --tanpa-qc/--tanpa-brief-audit/--geo-risiko-diterima hanya berlaku bila berkas aturan `boleh_pengecualian: true` dan alasan '<Nama> YYYY-MM-DD: <alasan>' >=20 karakter; selain itu FAIL pengecualian_tidak_sah.
Exit: 0 = LOLOS, 1 = DITAHAN, 2 = salah pakai (argumen).
"""
import argparse, datetime, hashlib, json, os, re, subprocess, sys
import papan as papan_data

SUBMIT_MODES = ("tempel_url", "picker_akun_terhubung", "wizard_platform")
PLATFORMS_CAMPAIGN = tuple(papan_data.PAPAN)
TAK_TAHU = papan_data.TAK_TAHU
TANPA_DEADLINE = papan_data.TANPA_DEADLINE
TANPA_BATAS = papan_data.TANPA_BATAS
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
    ekor = r"(?!\w|\.\w)" if term.startswith("@") else r"(?!\w)"   # @merek bukan @merek.id
    return re.search(r"(?<!\w)" + re.escape(term) + ekor, text, flags) is not None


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


def _tak_tahu(v):
    return isinstance(v, str) and v.strip().casefold() == TAK_TAHU


def _khusus(v, nilai):
    return isinstance(v, str) and v.strip().casefold() == nilai


def _bukti_khusus(camp, kunci):
    v = camp.get(kunci)
    return v.strip() if isinstance(v, str) and len(v.strip()) >= 10 and not PLACEHOLDER.search(v) else None


def sha256_berkas(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def jendela_submit_menit(rules):
    """(menit efektif|None, galat|None, konflik|None): yang TERPENDEK antara berkas aturan dan data papan."""
    v = rules.get("submit_deadline_jam_setelah_tayang")
    p = papan_data.jendela_submit((rules.get("campaign") or {}).get("platform"))
    if v is not None and not _tak_tahu(v) and not (_num(v) and v > 0):
        return None, f"submit_deadline_jam_setelah_tayang={v!r} tidak sah (angka > 0 atau {TAK_TAHU!r})", None
    r = v * 60 if _num(v) else None
    tahu = [x for x in (r, p) if x is not None]
    konflik = f"berkas aturan {r:g} mnt, papan ±{p} mnt" if r is not None and p is not None and r > p else None
    return (min(tahu) if tahu else None), None, konflik


IZIN_PENGECUALIAN = re.compile(r"^\s*([A-Za-z][A-Za-z .'-]{1,}?)\s+(\d{4}-\d{2}-\d{2})\s*:\s*(\S.*)$")


def pengecualian_sah(rules, alasan, today=None):
    """N1 lanjutan 29 Des: flag pengecualian hanya berlaku bila berkas aturan
    `boleh_pengecualian: true` DAN alasan berbentuk '<Nama> YYYY-MM-DD: <alasan>'
    >= 20 karakter. -> (sah, sebab_tidak_sah)."""
    if rules.get("boleh_pengecualian") is not True:
        return False, "berkas aturan tidak mengizinkan pengecualian (boleh_pengecualian bukan true)"
    if not isinstance(alasan, str) or len(alasan.strip()) < 20:
        return False, "alasan pengecualian < 20 karakter"
    m = IZIN_PENGECUALIAN.match(alasan.strip())
    if not m or _parse_date(m.group(2)) is None:
        return False, "alasan pengecualian wajib '<Nama pemberi izin> YYYY-MM-DD: <alasan>'"
    if m.group(1).strip().casefold() not in ("skipper", "pemilik", "ridho"):
        return False, "pemberi izin pengecualian wajib pemilik sah (Skipper/pemilik)"
    if today is not None and _parse_date(m.group(2)) > today:
        return False, "tanggal izin pengecualian di masa depan"
    return True, ""


def _cek_pengecualian(rules, clip, kunci, flag, nama_cek, pesan_hilang, add):
    """True bila pengecualian sah (WARN tercatat); False bila FAIL sudah dicatat."""
    alasan = clip.get(kunci)
    if not (isinstance(alasan, str) and alasan.strip()):
        add("FAIL", nama_cek, pesan_hilang)
        return False
    sah, sebab = pengecualian_sah(rules, alasan, clip.get("_today"))
    if sah:
        add("WARN", nama_cek, f"TIDAK DIPERIKSA — pengecualian {flag}: {alasan.strip()}")
    else:
        add("FAIL", "pengecualian_tidak_sah", f"{flag} {alasan.strip()!r} tidak berlaku: {sebab}")
    return sah


def cek_qc(rules, clip, add):
    """Laporan qc_all untuk file yang benar-benar diunggah."""
    q, bmin = clip.get("qc"), rules.get("bitrate_min_kbps")
    if q is None:
        # T1 review 29 Des: pra-upload tanpa --qc = FAIL secara bawaan; N1: jalan keluar
        # hanya pengecualian sah (boleh_pengecualian + izin bernama bertanggal).
        _cek_pengecualian(rules, clip, "tanpa_qc", "--tanpa-qc", "qc_final",
                          "--qc tidak diberikan: ditahan (beri --qc qc_report.json; pengecualian --tanpa-qc hanya bila boleh_pengecualian=true + izin '<Nama> YYYY-MM-DD: <alasan>')", add)
        return
    cek = q.get("cek") if isinstance(q, dict) else None
    if not isinstance(cek, list) or not cek:
        add("FAIL", "qc_final", "laporan QC kosong atau rusak"); return
    sq, sv = q.get("video_sha256"), clip.get("video_sha256")
    buruk = [f"{c.get('id')}={c.get('status')}" for c in cek
             if not isinstance(c, dict)
             or str(c.get("status") or "").strip().upper() not in ("PASS", "WARN", "N/A")]
    if not sq:
        add("FAIL", "qc_final", "laporan QC tanpa video_sha256 (versi lama): ulangi qc_all pada file final")
    elif not sv:
        add("FAIL", "qc_final", "sha256 tidak bisa dicocokkan: beri --video file yang akan diunggah")
    elif sq != sv:
        add("FAIL", "qc_final", f"laporan QC milik file lain (QC {sq[:12]}…, video {sv[:12]}…)")
    elif buruk:
        add("FAIL", "qc_final", "QC belum bersih: " + ", ".join(buruk))
    else:
        add("PASS", "qc_final", f"sha256 {sv[:12]}… cocok, tanpa FAIL/PENDING")
    if _num(bmin) and bmin > 0:
        mb = next(((c.get("bukti") or {}).get("mbps") for c in cek if isinstance(c, dict) and c.get("id") == "bitrate"), None)
        if not _num(mb):
            add("FAIL", "bitrate_min", "bitrate tidak ada di laporan QC: ditahan")
        else:
            add("PASS" if mb * 1000 >= bmin else "FAIL", "bitrate_min", f"{mb * 1000:.0f} kbps, syarat brief ≥ {bmin:g}")


def cek_brief_audit(rules, clip, add):
    """brief_audit PENDING/FAIL -> pra-upload DITAHAN [T v0.23.4, Sonnet ronde-3: rules LOLOS saat audit
    PENDING=1]. Tanpa laporan: WARN, kecuali rules wajib_brief_audit=true -> FAIL. Jangan klaim lolos penuh."""
    au = clip.get("brief_audit")
    if au is None:
        _cek_pengecualian(rules, clip, "tanpa_brief_audit", "--tanpa-brief-audit", "brief_audit",
                          "--brief-audit tidak diberikan: ditahan (beri --brief-audit work/brief-audit.json; pengecualian --tanpa-brief-audit hanya bila boleh_pengecualian=true + izin '<Nama> YYYY-MM-DD: <alasan>')", add)
        return
    item = au.get("item") if isinstance(au, dict) else None
    if not isinstance(item, list) or not item:
        add("FAIL", "brief_audit", "laporan brief_audit kosong atau rusak: ditahan"); return
    buruk = [f"{x.get('id')}={x.get('hasil')}" for x in item
             if not isinstance(x, dict)
             or str(x.get("hasil") or "").strip().upper() not in ("PASS", "N/A")]
    masukan = au.get("masukan") if isinstance(au, dict) else None
    if isinstance(masukan, dict):
        import hashlib as _hl
        for kunci, kini in (("brief_sha256", clip.get("brief_sha256")),):
            if masukan.get(kunci) and kini and masukan[kunci] != kini:
                buruk.append(f"masukan.{kunci} beda dari berkas kini")
    if buruk:
        add("FAIL", "brief_audit", "brief_audit belum bersih (" + ", ".join(buruk) + "): pra-upload DITAHAN, jangan klaim lolos penuh (lock #11)")
    else:
        add("PASS", "brief_audit", "brief_audit tanpa FAIL/PENDING")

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
        add("FAIL", "berkas_aturan", "campaign tanpa berkas aturan ter-encode = ditahan (lapisan/campaign/campaign-rewards.md §5.3)")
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
    # N5 keputusan pemilik 29 Des 2026: deadline/budget "tidak diketahui" = FAIL;
    # "memang tidak ada" = nilai eksplisit + bukti kutipan/lokasi di halaman campaign.
    dl = _parse_date(camp.get("deadline"))
    if _tak_tahu(camp.get("deadline")) or camp.get("deadline") in (None, ""):
        add("FAIL", "campaign.deadline", "tidak diketahui/kosong = ditahan (keputusan pemilik 29 Des 2026); isi tanggal YYYY-MM-DD, atau 'tanpa deadline' + bukti_tanpa_deadline bila halaman campaign memang menyatakan tidak ada batas waktu")
    elif _khusus(camp.get("deadline"), TANPA_DEADLINE):
        bukti = _bukti_khusus(camp, "bukti_tanpa_deadline")
        if bukti:
            add("PASS", "campaign.deadline", f"tanpa deadline (bukti: {bukti})")
        else:
            add("FAIL", "campaign.deadline", "'tanpa deadline' wajib bukti_tanpa_deadline >=10 karakter (kutipan/lokasi di halaman campaign)")
    elif dl is None:
        add("FAIL", "campaign.deadline", f"tanggal tidak terbaca ({camp.get('deadline')!r}); format YYYY-MM-DD atau 'tanpa deadline' + bukti")
    elif dl < today:
        add("FAIL", "campaign.deadline", f"{dl} sudah lewat (hari ini {today})")
    else:
        add("PASS", "campaign.deadline", str(dl))
    sb = camp.get("sisa_budget_usd")
    if _tak_tahu(sb) or sb in (None, ""):
        add("FAIL", "campaign.sisa_budget_usd", "tidak diketahui/kosong = ditahan (keputusan pemilik 29 Des 2026); isi angka > 0, atau 'tanpa batas' + bukti_tanpa_batas_budget bila halaman campaign memang menyatakan tidak ada batas budget")
    elif _khusus(sb, TANPA_BATAS):
        bukti = _bukti_khusus(camp, "bukti_tanpa_batas_budget")
        if bukti:
            add("PASS", "campaign.sisa_budget_usd", f"tanpa batas (bukti: {bukti})")
        else:
            add("FAIL", "campaign.sisa_budget_usd", "'tanpa batas' wajib bukti_tanpa_batas_budget >=10 karakter (kutipan/lokasi di halaman campaign)")
    elif not _num(sb) or sb <= 0:
        add("FAIL", "campaign.sisa_budget_usd", f"{sb!r}: habis atau belum diisi")
    else:
        add("PASS", "campaign.sisa_budget_usd", str(sb))
    btp = camp.get("budget_terpakai_persen")
    if _khusus(btp, TANPA_BATAS):
        if _khusus(sb, TANPA_BATAS):
            add("PASS", "campaign.budget_terpakai_persen", "tanpa batas (sisa_budget_usd juga tanpa batas)")
        else:
            add("FAIL", "campaign.budget_terpakai_persen", "'tanpa batas' hanya sah bila sisa_budget_usd juga 'tanpa batas'")
    elif _num(btp) and 0 <= btp <= 100:
        if _khusus(sb, TANPA_BATAS):
            add("FAIL", "campaign.budget_terpakai_persen", "persentase angka tidak konsisten dengan sisa_budget_usd 'tanpa batas'")
        elif btp >= 98:
            add("FAIL", "campaign.budget_terpakai_persen", f"{btp:g}% terpakai ≥98%: ditahan (T8)")
        else:
            add("PASS", "campaign.budget_terpakai_persen", f"{btp:g}% terpakai")
    elif (btp is None or _tak_tahu(btp) or btp == "") and _num(sb) and _num(camp.get("total_budget_usd")) and camp["total_budget_usd"] > 0:
        hitung = max(0.0, (camp["total_budget_usd"] - sb) / camp["total_budget_usd"] * 100)
        if hitung >= 98:
            add("FAIL", "campaign.budget_terpakai_persen", f"{hitung:.1f}% terpakai (dihitung dari sisa+total budget) ≥98%: ditahan (T8)")
        else:
            add("PASS", "campaign.budget_terpakai_persen", f"{hitung:.1f}% terpakai (dihitung dari sisa {sb:g} + total {camp['total_budget_usd']:g} USD)")
    elif btp is None or _tak_tahu(btp) or btp == "":
        add("FAIL", "campaign.budget_terpakai_persen", "tidak diketahui/kosong = ditahan (keputusan pemilik 29 Des 2026); isi angka 0-100 (hitung dari sisa+total budget bila papan menampilkan keduanya), atau 'tanpa batas' bila sisa_budget_usd juga 'tanpa batas'")
    else:
        add("FAIL", "campaign.budget_terpakai_persen", f"{btp!r} tidak sah (angka 0-100 atau 'tanpa batas')")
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
    for fld in ("text_must", "must_text", "text_banned", "text_must_case_sensitive", "must_spoken", "platforms", "manual", "caption_must"):
        if fld in rules and not isinstance(rules[fld], list):
            add("FAIL", f"aturan.{fld}", "harus berupa daftar")
        elif fld != "manual" and fld in rules and any(not isinstance(x, str) for x in rules[fld]):
            add("FAIL", f"aturan.{fld}", "butir daftar wajib string (tipe salah tidak diabaikan diam-diam)")
    if not isinstance(rules.get("wajib_qc", False), bool):
        add("FAIL", "aturan.wajib_qc", "harus true/false")
    if not isinstance(rules.get("boleh_pengecualian", False), bool):
        add("FAIL", "aturan.boleh_pengecualian", "harus true/false (bawaan false: flag pengecualian tidak berlaku)")
    if rules.get("bitrate_min_kbps") is not None and not (_num(rules["bitrate_min_kbps"]) and rules["bitrate_min_kbps"] >= 0):
        add("FAIL", "aturan.bitrate_min_kbps", f"{rules['bitrate_min_kbps']!r}: harus angka kbps (0 = tidak disyaratkan)")
    menit, galat, konflik = jendela_submit_menit(rules)
    if galat:
        add("FAIL", "aturan.jendela_submit", galat)
    elif menit is None:
        add("WARN", "aturan.jendela_submit", "tidak diketahui untuk papan ini; baca di halaman campaign, submit segera sesudah tayang")
    else:
        add("WARN" if konflik else "PASS", "aturan.jendela_submit", f"submit ≤{menit:g} mnt sesudah tayang" + (f" ({konflik}; dipakai yang terpendek)" if konflik else ""))
    # syarat audiens: null/"tidak diketahui" = belum tahu (WARN); {"negara": [], "min_persen": 0} = brief memang tidak mensyaratkan
    geo, eng = rules.get("geo"), rules.get("engagement_min_persen")
    geo_min = eng_min = None
    if geo is None or _tak_tahu(geo):
        add("WARN", "aturan.geo", "syarat negara belum diketahui; baca brief, isi {negara, min_persen}")
    elif not (isinstance(geo, dict) and isinstance(geo.get("negara"), list) and _num(geo.get("min_persen")) and 0 <= geo["min_persen"] <= 100
              and all(isinstance(x, str) and re.fullmatch(r"[A-Z]{2}", x) for x in geo["negara"]) and bool(geo["negara"]) == (geo["min_persen"] > 0)):
        add("FAIL", "aturan.geo", f"{geo!r}: harus {{\"negara\": [\"US\"], \"min_persen\": 40}}, atau [] dan 0 bila tanpa syarat")
    else:
        geo_min = geo["min_persen"]
        add("PASS", "aturan.geo", f"≥{geo_min:g}% views {'/'.join(geo['negara'])}" if geo_min else "tanpa syarat negara")
    if eng is None or _tak_tahu(eng):
        add("WARN", "aturan.engagement", "syarat engagement belum diketahui; isi engagement_min_persen (0 = tanpa syarat)")
    elif not (_num(eng) and 0 <= eng <= 100):
        add("FAIL", "aturan.engagement", f"engagement_min_persen={eng!r} tidak sah")
    else:
        eng_min = eng
        add("PASS", "aturan.engagement", f"≥{eng:g}%" if eng else "tanpa syarat engagement")
    plats = rules.get("platforms") if isinstance(rules.get("platforms"), list) else []
    if not plats:
        add("FAIL", "aturan.platforms", "kosong: platform tujuan tidak ditetapkan")

    if tahap == "produksi":
        add("WARN", "tahap", "tahap produksi: cek klip (durasi/teks/ucapan/ack) dilewati; jalankan --tahap pra-upload sebelum posting")
        return out

    # ---------- tahap pra-upload: data klip ----------
    clip = clip or {}
    if not clip.get("video_sha256"):
        add("FAIL", "klip.video", "--video file final wajib di pra-upload (sha256 + durasi ffprobe); tanpa video = ditahan (T5)")
    dk, dp = clip.get("durasi_ketik"), clip.get("durasi_probe")
    if _num(dk) and _num(dp) and abs(dk - dp) > 1 / 30:
        add("FAIL", "klip.durasi_ketik", f"--duration {dk:g} dtk beda dari ffprobe {dp:.3f} dtk (>1 frame): durasi diukur, bukan diketik (T5)")
    d = clip.get("durasi_s")
    if not _num(d):
        add("FAIL", "klip.durasi", "durasi tidak diketahui (beri --video atau --duration): tidak diketahui = ditahan")
    elif _num(dmin) and _num(dmax) and dmin <= dmax:
        if d < dmin or d > dmax:
            add("FAIL", "klip.durasi", f"{d:.2f} dtk di luar {dmin}–{dmax} dtk")
        else:
            add("PASS", "klip.durasi", f"{d:.2f} dtk dalam {dmin}–{dmax}")

    pl, pl_dikenal = papan_data.normal_platform(clip.get("platform"))   # v0.34.2: satu normalisasi bersama
    plats_n = [papan_data.normal_platform(x)[0] for x in plats]
    if not pl:
        add("FAIL", "klip.platform", "platform tujuan tidak diberikan (--platform)")
    elif pl not in plats_n:
        add("FAIL", "klip.platform", f"{clip.get('platform')!r} ({pl}) tidak ada di platforms campaign {plats}")
    else:
        if pl not in ("tiktok", "youtube", "instagram", "facebook", "threads"):
            add("FAIL", "klip.platform", f"platform {pl!r} tidak sah untuk posting (X/snapchat/typo = TAHAN)")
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
        teks_semua = "\n".join(x for x in (title, cap, clip.get("teks_kartu"), clip.get("ucapan")) if x)  # M5
        miss = [t for t in must if not _find_token(teks, t, False)] + [t for t in must_cs if not _find_token(teks, t, True)]
        hit = [t for t in banned if t.casefold() in teks_semua.casefold()]  # terlarang: substring, sengaja konservatif
        if miss:
            add("FAIL", "teks_wajib", "tidak ada di judul+caption: " + ", ".join(miss))
        elif must or must_cs:
            add("PASS", "teks_wajib", f"{len(must) + len(must_cs)} butir ada")
        if hit:
            add("FAIL", "teks_terlarang", "ada di judul/caption/kartu/ucapan: " + ", ".join(hit))
        elif banned:
            add("PASS", "teks_terlarang", f"{len(banned)} butir tidak muncul")

    cm = [t for t in _lst(rules, "caption_must") if isinstance(t, str) and t]
    if cm:   # hashtag/mention yang harus ada di CAPTION; judul tidak dihitung
        miss = [t for t in cm if not _find_token(cap or "", t, False)]
        add("FAIL" if miss else "PASS", "caption_wajib", ("tidak ada utuh di caption: " + ", ".join(miss)) if miss else f"{len(cm)} butir ada di caption")

    for nama, syarat, nilai, opsi in (("klip.geo", geo_min, clip.get("geo_persen"), "--geo-persen"), ("klip.engagement", eng_min, clip.get("engagement_pct"), "--engagement")):
        if not syarat:
            continue
        if not _num(nilai):
            # T2 review 29 Des: syarat aktif + angka kosong = FAIL; N1: risiko diterima
            # hanya pengecualian sah (boleh_pengecualian + izin bernama bertanggal) = WARN.
            alasan = clip.get("geo_risiko_diterima")
            if isinstance(alasan, str) and alasan.strip():
                sah, sebab = pengecualian_sah(rules, alasan, today)
                if sah:
                    add("WARN", nama, f"akun belum terukur ({opsi}); syarat ≥{syarat:g}% — risiko diterima: {alasan.strip()}")
                else:
                    add("FAIL", "pengecualian_tidak_sah", f"--geo-risiko-diterima {alasan.strip()!r} tidak berlaku: {sebab}")
            else:
                add("FAIL", nama, f"akun belum terukur ({opsi}); syarat ≥{syarat:g}% = ditahan. Ukur di analytics; pengecualian --geo-risiko-diterima hanya bila boleh_pengecualian=true + izin '<Nama> YYYY-MM-DD: <alasan>'")
        elif not 0 <= nilai <= 100:
            add("FAIL", nama, f"nilai {nilai:g}% di luar rentang 0-100")
        else:
            add("PASS" if nilai >= syarat else "FAIL", nama, f"akun {nilai:g}%, syarat ≥{syarat:g}%")
    clip["_today"] = today
    cek_qc(rules, clip, add)
    cek_brief_audit(rules, clip, add)
    # T4 review 29 Des: gerbang posting tunggal wajib dicek mesin di pra-upload
    gerbang = clip.get("gerbang")
    if gerbang is None:
        add("FAIL", "klip.gerbang_posting", "--gerbang gerbang-posting-<platform>.json wajib: tanpa formulir = DILARANG POSTING (T4)")
    else:
        import posting_gate as _pg
        # N2: formulir dicocokkan ke laporan QC + platform tujuan + berkas aturan.
        # Tanpa QC hanya lewat pengecualian sah N1 (cek qc_final sudah mencatatnya).
        hasil_g = _pg.cek_gerbang(gerbang, clip.get("video_sha256"), clip.get("caption"), clip.get("probe"),
                                  qc=clip.get("qc"), platform=clip.get("platform"), rules=rules,
                                  qc_dikecualikan=clip.get("qc") is None and pengecualian_sah(rules, clip.get("tanpa_qc"), today)[0],
                                  ledger_posting=clip.get("ledger_posting"), delegasi=clip.get("delegasi"),
                                  brief_sha256=clip.get("brief_sha256"),
                                  sekarang=clip.get("sekarang"), brief_path=clip.get("brief_path"))
        buruk_g = [f"{n}: {d}" for st, n, d in hasil_g if st == "FAIL"]
        if buruk_g: add("FAIL", "klip.gerbang_posting", "; ".join(buruk_g[:6]))
        else: add("PASS", "klip.gerbang_posting", "8/8 butir + sha/caption/ffprobe/kanal + izin pemilik/rate limit/delegasi/stop condition lolos mesin")
    # T8 review 29 Des: pending cap / budget terpakai / draft-first (campaign-rewards §5-6)
    led, grup = clip.get("ledger"), clip.get("grup")
    if not isinstance(led, dict) or not grup:
        add("FAIL", "klip.pending", "--ledger + --grup wajib di pra-upload: batas pending tidak diketahui = anggap penuh (T8)")
    else:
        try:
            import campaign_tracker as _ct
            n, cap, pesan = _ct.pending_report(led, grup)
        except Exception as e:
            add("FAIL", "klip.pending", f"ledger tidak terbaca: {e}")
        else:
            if cap is None or n >= cap: add("FAIL", "klip.pending", f"pending {n}/{cap}: {pesan}")
            else: add("PASS", "klip.pending", f"pending {n}/{cap}: {pesan}")
    if camp.get("pre_approval") is True or rules.get("pre_approval") is True:
        if clip.get("draft_id"): add("PASS", "klip.draft_id", str(clip["draft_id"]))
        else: add("FAIL", "klip.draft_id", "campaign draft-first (pre_approval) tanpa --draft-id: ditahan (T8)")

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
        if not _num(hs) or hs < 0 or not _num(d) or d <= 0:
            add("FAIL", "hook", "hook_maks_persen diisi tetapi --hook-s/durasi tidak diketahui: ditahan")
        elif hs / d * 100 > hm:
            add("FAIL", "hook", f"hook {hs / d * 100:.1f}% > {hm}%")
        else:
            add("PASS", "hook", f"{hs / d * 100:.1f}% ≤ {hm}%")

    mpd = rules.get("max_per_day")
    if _num(mpd) and mpd > 0:
        n = clip.get("submit_hari_ini")
        if not _num(n) or n < 0:
            add("FAIL", "kuota_harian", "max_per_day diisi tetapi --submit-hari-ini tidak diberikan/negatif: ditahan")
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
    import posting_gate as _pg_ack
    bad = []
    for kid, asal in perlu:
        rec = ack.get(kid) if isinstance(ack, dict) else None
        bukti = rec.get("bukti") if isinstance(rec, dict) else None
        # M6 lanjutan: aturan bukti yang sama dengan gerbang posting (bukti_sah bersama):
        # wajib detik/angka bersatuan/kutipan/URL https; "sudah dicek ok.jpg" ditolak.
        sah = isinstance(bukti, str) and len(bukti.strip()) >= BUKTI_MIN_CHARS and _pg_ack.bukti_sah(bukti)
        if not (isinstance(rec, dict) and rec.get("diverifikasi") is True and sah):
            bad.append(kid)
    if bad:
        add("FAIL", "ack_manual", "belum di-ack terverifikasi (butuh {diverifikasi:true, bukti:'≥10 karakter + detik/angka bersatuan/kutipan/URL'}): " + ", ".join(bad))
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
    ap.add_argument("--qc", help="qc_report.json dari qc_all untuk file --video yang sama")
    ap.add_argument("--brief-audit", help="brief-audit.json dari brief_audit.py; PENDING/FAIL = DITAHAN (v0.23.4)")
    ap.add_argument("--geo-persen", type=float, help="persen views akun dari negara yang disyaratkan (analytics)")
    ap.add_argument("--cards", help="cards.json: teks kartu ikut cek teks terlarang (M5)")
    ap.add_argument("--gerbang", help="gerbang-posting-<platform>.json wajib pra-upload (T4)")
    ap.add_argument("--ledger", help="ledger campaign_tracker.json untuk batas pending (T8)")
    ap.add_argument("--ledger-posting", help="ledger timestamp posting lokal JSON: rate limit + stop condition gerbang (v0.34.4)")
    ap.add_argument("--delegasi", help="delegasi JSON hasil posting_gate --buat-delegasi; dicocokkan mesin (v0.34.4)")
    ap.add_argument("--brief", help="berkas brief lengkap tersimpan workspace; sha dicocokkan checklist_brief gerbang (v0.34.5)")
    ap.add_argument("--grup", help="grup di ledger (T8)")
    ap.add_argument("--draft-id", help="id draf untuk campaign draft-first/pre_approval (T8)")
    ap.add_argument("--geo-risiko-diterima", help="syarat geo/engagement aktif tetapi akun belum terukur; wajib alasan (T2)")
    ap.add_argument("--tanpa-qc", help="jalan keluar eksplisit tanpa --qc; wajib alasan, tercatat di --out (T1)")
    ap.add_argument("--tanpa-brief-audit", help="jalan keluar eksplisit tanpa --brief-audit; wajib alasan, tercatat di --out (T1)")
    ap.add_argument("--engagement", type=float, help="engagement akun, persen")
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
    if a.today and os.environ.get("CLIPPER_UJI") != "1":
        print("--today hanya untuk uji (CLIPPER_UJI=1); tanggal produksi tidak boleh digeser", file=sys.stderr)
        return 2
    today = _parse_date(a.today) if a.today else datetime.date.today()
    if today is None:
        print("--today harus YYYY-MM-DD", file=sys.stderr)
        return 2

    clip = {"platform": a.platform, "judul": a.title, "hook_s": a.hook_s, "submit_hari_ini": a.submit_hari_ini,
            "geo_persen": a.geo_persen, "engagement_pct": a.engagement,
            "tanpa_qc": a.tanpa_qc, "tanpa_brief_audit": a.tanpa_brief_audit, "geo_risiko_diterima": a.geo_risiko_diterima, "grup": a.grup, "draft_id": a.draft_id}
    if a.tahap == "pra-upload" and rules is not None:
        if a.video and os.path.isfile(a.video):
            clip["video_sha256"] = sha256_berkas(a.video)
        if a.qc:
            try:
                clip["qc"] = json.load(open(a.qc, encoding="utf-8"))
            except (ValueError, OSError):
                clip["qc"] = {}   # hilang/rusak -> FAIL di cek_qc
        if a.gerbang:
            try: clip["gerbang"] = json.load(open(a.gerbang, encoding="utf-8"))
            except (ValueError, OSError): clip["gerbang"] = {}
        if a.video and os.path.isfile(a.video):
            try:
                import posting_gate as _pg2; clip["probe"] = _pg2.probe_video(a.video)
            except Exception: clip["probe"] = None
        if a.ledger:
            try: clip["ledger"] = json.load(open(a.ledger, encoding="utf-8"))
            except (ValueError, OSError): clip["ledger"] = {}
        if a.ledger_posting:
            try: clip["ledger_posting"] = json.load(open(a.ledger_posting, encoding="utf-8"))
            except (ValueError, OSError): clip["ledger_posting"] = {"rusak": True}
        if a.delegasi:
            try: clip["delegasi"] = json.load(open(a.delegasi, encoding="utf-8"))
            except (ValueError, OSError): clip["delegasi"] = {}
        if a.brief and os.path.isfile(a.brief):
            clip["brief_sha256"] = sha256_berkas(a.brief); clip["brief_path"] = a.brief
        if a.brief_audit:
            try:
                clip["brief_audit"] = json.load(open(a.brief_audit, encoding="utf-8"))
            except (ValueError, OSError):
                clip["brief_audit"] = {}   # hilang/rusak -> FAIL di cek_brief_audit
        d = None
        if a.video and os.path.isfile(a.video):
            try:
                d = probe_duration(a.video)
            except Exception as e:
                print(f"WARN ffprobe gagal ({e}); durasi tidak diketahui", file=sys.stderr)
        clip["durasi_s"] = d
        clip["durasi_ketik"], clip["durasi_probe"] = a.duration, d
        if a.caption is not None:
            clip["caption"] = open(a.caption, encoding="utf-8").read() if os.path.isfile(a.caption) else a.caption
        if a.transcript:
            clip["ucapan"] = load_spoken(a.transcript)
        if a.cards:
            try:
                cj = json.load(open(a.cards, encoding="utf-8"))
                kartu = cj["cards"] if isinstance(cj, dict) else cj
                clip["teks_kartu"] = "\n".join(str(c.get("text", "")) for c in kartu if isinstance(c, dict))
            except (ValueError, OSError, KeyError, TypeError):
                clip["teks_kartu"] = open(a.cards, encoding="utf-8", errors="replace").read() if os.path.isfile(a.cards) else ""
        if a.ack:
            try:
                ad = json.load(open(a.ack, encoding="utf-8"))
                clip["ack"] = ad.get("rules_ack", ad) if isinstance(ad, dict) else {}
            except (ValueError, OSError) as e:
                clip["ack"] = {}; clip["ack_rusak"] = str(e)  # M4: FAIL tercatat, --out tetap ditulis
    res = check_rules(rules, clip, today, a.tahap, a.max_umur_cek_hari, a.skipper_putuskan)
    if clip.get("ack_rusak"):
        res = [("FAIL", "ack_rusak", f"berkas --ack rusak: {clip['ack_rusak']}")] + res
    if err:
        res = [("FAIL", "berkas_aturan", err + " — campaign tanpa berkas aturan ter-encode = ditahan")]
    for s, n, dtl in res:
        print(f"{s:4} {n}" + (f": {dtl}" if dtl else ""))
    v = verdict(res)
    peng = "; ".join(f"--{k.replace('_', '-')} {v2}" for k, v2 in
                     (("tanpa_qc", a.tanpa_qc), ("tanpa_brief_audit", a.tanpa_brief_audit), ("geo_risiko_diterima", a.geo_risiko_diterima)) if v2)
    print(f"VONIS: {v}" + (f" (pengecualian: {peng})" if peng else "")
          + ("" if v == "LOLOS" else " — klip/campaign TIDAK boleh lanjut sampai semua FAIL dibetulkan (fail-closed)"))
    if a.out:
        json.dump({"vonis": v, "tahap": a.tahap, "pengecualian": {k: v2 for k, v2 in (("tanpa_qc", a.tanpa_qc), ("tanpa_brief_audit", a.tanpa_brief_audit), ("geo_risiko_diterima", a.geo_risiko_diterima)) if v2}, "hasil": [{"status": s, "cek": n, "detail": d} for s, n, d in res]},
                  open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 0 if v == "LOLOS" else 1


if __name__ == "__main__":
    sys.exit(main())
