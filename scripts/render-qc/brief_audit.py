#!/usr/bin/env python3
"""brief_audit.py v2 — audit file FINAL terhadap brief.json, item per item, dengan bukti. Menulis <out>.md/.json.
Exit 0 = semua PASS/N-A-sah; 1 = ada FAIL (termasuk KONFLIK otomatis↔manual); 2 = ada item PENDING; 3 = brief.json melanggar
skema (pesan per butir di stderr, laporan tidak ditulis; v0.12.6).

Pemetaan 1:1: tiap butir brief.manual_items {id, requirement, auto?} punya SATU baris. `auto` = id cek otomatis yang setara:
  durasi · format · loudness · digital_silence · frame_hitam · kartu_lint · teks_kartu (svc lapis A) · hashtag · tag · cta · larangan_ai · hook ·
  hook_frame0 · celah_kartu · cakupan_ucapan · kartu_sumber (v0.12.6, dari qc_all; tampil bila aktif di laporan, diminta brief, atau dipetakan) ·
  audio_tambahan · efek_tambahan (v0.13.0, larangan brief `prohibitions`) · profil_ketat · materi_resmi (profil campaign_ketat)
Profil `campaign_ketat` (brief `"profil": "campaign_ketat"`): `hook.overlay_wajib` dan `prohibitions.audio_tambahan`/
`efek_tambahan` WAJIB true, `subtitle.cakupan` WAJIB "penuh"; kunci hilang/salah, item SFX tercatat, atau VO narasi tercatat
(termasuk suara kanonik Helio) = baris `profil_ketat` FAIL, bukan WARN, dan tidak bisa ditimpa manual/`overrides_auto`.
Manifest materi resmi: brief `"materi_resmi": [{"nama": .., "sha256": ..}]`; production.json
`"sumber_dipakai": [{"nama": .., "sha256": .., "peran": "video|audio"}]`. Profil ketat mewajibkan kedua blok tidak kosong dan
tiap sumber (termasuk peran audio) cocok nama+sha256 dengan manifest; di luar profil ketat cek yang sama jalan bila kedua blok ada.
Hashtag wajib (`tiktok.hashtags_required`) harus token utuh persis di teks caption — case-sensitive sesuai brief
(#CloudGirl tidak lolos oleh #cloudgirlmovie) dan judul tidak dihitung.
Hasil efektif: manual (bila ada bukti) selaras dengan otomatis; bila BEDA -> KONFLIK (FAIL) kecuali manual memuat `overrides_auto` (alasan).
Butir tanpa `auto` hanya dinilai manual (PENDING bila belum). Cek otomatis yang tak dipetakan ke butir tampil sebagai baris tambahan.

Pakai: python3 brief_audit.py --brief brief.json --qc qc_report.json [--svc svc_report.json] [--caption caption_tiktok.txt]
                              [--production production.json] [--manual manual_audit.json] --out brief_audit
production.json: {"tools":[{"name":"whisper.cpp","category":"analytic-ml"},{"name":"ffmpeg","category":"none"},{"name":"<tts>","category":"generative"}],
                  "ai_waiver":{"granted":true,"by":"user","date":"2026-11-21T20:40","scope":"tools AI","note":"..."}, "hook_time_s":2.7}
   category: generative (VO/musik/visual/edit generatif) | analytic-ml (transkrip, deteksi wajah, dll) | none.
   Blok "sfx" (C21, lock #43, F8.5-d): {"jumlah":0,"catatan":"..."} -> N/A beralasan; {"items":[{"nama":..,"sumber":..,"lisensi":..,"sha256":..}]} -> PASS bila tiap aset
   punya sumber+lisensi+sha256, FAIL bila ada yang kurang; {"jumlah":N>0} tanpa daftar -> FAIL.
   Blok "vo" (lock #45, F8.5-b): {"suara":"Helio (avocado_v2:MAI_03)"} = kanonik (tidak dibuatkan baris — default yang benar tidak butuh baris,
   pola yang sama dengan hashtag/tag tanpa item). Suara lain WAJIB {"alasan_override":..,"tanggal_override":..,"pace_terukur_kata_dtk":..}
   -> lengkap = PASS (status [T] sampai disetujui G-HUMAN), kurang = FAIL. Bila "suara" tidak ada, disimpulkan dari catatan "tts"/tools
   (produksi lama); bila tidak bisa disimpulkan dan ada VO -> PENDING; bila tidak ada VO sama sekali -> tidak ada baris.
   --review-sheet review-sheet.md (F8.3-d, lock #11): membaca bagian "Pertanyaan dengar [T]" (§2a template); pertanyaan terbuka = PENDING
   (persetujuan tidak sah), semua tertutup = PASS, bagian tidak ada = PENDING, 0 pertanyaan = PASS.
manual_audit.json: {"M1":{"result":"PASS|FAIL|N/A","evidence":"...","reason":"...","waiver_by":"user","overrides_auto":"alasan"}}"""
import argparse, json, re, sys

def L(path): return json.load(open(path, encoding="utf-8")) if path else None

AUTO_IDS = ("durasi", "format", "loudness", "digital_silence", "frame_hitam", "kartu_lint", "teks_kartu", "hashtag", "tag", "cta", "larangan_ai", "hook",
            "sfx", "vo_suara", "t_dengar", "hook_frame0", "celah_kartu", "cakupan_ucapan", "kartu_sumber",
            "audio_tambahan", "efek_tambahan", "profil_ketat", "materi_resmi", "rasio", "kanal_lengkap", "kanal_gagal")

import re as _re
_BUKTI_RE = _re.compile(r"https://\S+|[\"“][^\"”]{2,}[\"”]|\b\d{1,2}:\d{2}(:\d{2})?\b|\d+(?:[.,]\d+)?\s*(?:(?:dtk|detik|frame|fps|kbps|mbps|px|views?|kata|butir|skor|menit|jam)\b|%)|\b(?:frame|detik|dtk|skor\w*|butir)\s*\d+|\d+\s*[x×]\s*\d+|\d+\s*(?:/|dari)\s*\d+", _re.IGNORECASE)
def _bukti_sah(x):
    return isinstance(x, str) and len(x.strip()) >= 8 and bool(_BUKTI_RE.search(x))

def galat_brief(B):
    """Pelanggaran skema yang membuat audit salah atau crash (v0.12.6). [] = sah. Tidak butuh paket jsonschema."""
    if not isinstance(B, dict): return ["brief.json harus objek JSON"]
    g = [f"`{k}` harus objek, bukan {type(B[k]).__name__}" + (" (isi kunci `pilihan` dan `alasan`)" if k == "ending" else "")
         for k in ("duration", "tiktok", "cta", "prohibitions", "ai_waiver", "hook", "subtitle", "ending") if k in B and not isinstance(B[k], dict)]
    items = B.get("manual_items", [])
    if not isinstance(items, list): return g + ["`manual_items` harus daftar"]
    if not items and not any(k in B for k in ("duration", "tiktok", "profil")):
        g.append("brief kosong/tanpa manual_items+duration/tiktok/profil: tidak bisa lolos audit")
    for i, it in enumerate(items):
        if not isinstance(it, dict): g.append(f"manual_items[{i}] harus objek"); continue
        lab = f"manual_items[{i}] ({it.get('id', 'tanpa id')})"
        if not isinstance(it.get("id"), str) or not it["id"].strip(): g.append(f"{lab}: kunci wajib `id` (string) tidak ada")
        if not isinstance(it.get("requirement"), str) or not it["requirement"].strip():
            g.append(f"{lab}: kunci wajib `requirement` tidak ada" + (" — ditemukan `text`; ganti namanya menjadi `requirement`" if "text" in it else ""))
        if "auto" in it and it["auto"] not in AUTO_IDS:
            g.append(f"{lab}: `auto` = {it['auto']!r} tidak sah; isi id cek ({', '.join(AUTO_IDS)}) atau hapus kuncinya bila hanya manual")
    return g

def check_sfx(P):
    """C21 (lock #43, F8.5-d): tiap SFX punya sumber + lisensi tercatat (sha256 ikut dicek)."""
    sfx = (P or {}).get("sfx")
    if sfx is None:
        return ("N/A", "tidak ada blok sfx di production.json — klip menyatakan tidak memakai SFX")
    if isinstance(sfx, dict):
        items = next((sfx[k] for k in ("items", "daftar", "aset") if k in sfx), None)
        if isinstance(items, list):
            if not items:
                return ("N/A", "blok sfx ada, daftar kosong — " + (str(sfx.get("catatan") or "tidak ada SFX").strip()))
            bad = [str(x.get("nama") or x.get("sumber") or "?") for x in items if not (isinstance(x, dict) and x.get("sumber") and x.get("lisensi") and x.get("sha256"))]
            if bad: return ("FAIL", f"SFX tanpa sumber/lisensi/sha256: {bad}")
            return ("PASS", f"{len(items)} SFX tercatat lengkap (sumber+lisensi+sha256)")
        n = sfx.get("jumlah")
        if n == 0:
            return ("N/A", "blok sfx: jumlah 0 — " + (str(sfx.get("catatan") or "tidak ada SFX").strip()))
        if isinstance(n, int) and n > 0:
            return ("FAIL", f"blok sfx jumlah {n} tanpa daftar aset (sumber/lisensi/sha256 tidak tercatat)")
        return ("PENDING", "blok sfx tanpa jumlah/daftar — tidak bisa dinilai")
    if isinstance(sfx, list):
        if not sfx: return ("N/A", "daftar sfx kosong — tidak ada SFX")
        bad = [str(x.get("nama") or x.get("sumber") or "?") for x in sfx if not (isinstance(x, dict) and x.get("sumber") and x.get("lisensi") and x.get("sha256"))]
        if bad: return ("FAIL", f"SFX tanpa sumber/lisensi/sha256: {bad}")
        return ("PASS", f"{len(sfx)} SFX tercatat lengkap (sumber+lisensi+sha256)")
    return ("PENDING", "format blok sfx tidak dikenal")

def check_vo_suara(P):
    """Lock #45 (F8.5-b): suara kanonik Helio; suara lain hanya lewat override lengkap. Mengembalikan None bila tidak ada baris
    (Helio terverifikasi, atau tidak ada VO sama sekali) — default yang benar tidak butuh baris."""
    P = P or {}
    vo = P.get("vo") if isinstance(P.get("vo"), dict) else {}
    suara = str(vo.get("suara") or "").strip()
    if not suara:
        hay = " ".join([str(P.get("tts") or "")] + [str(t.get("dipakai_untuk") or "") + " " + str(t.get("name") or "") for t in (P.get("tools") or []) if isinstance(t, dict)])
        if "avocado_v2:MAI_03" in hay or "Helio" in hay:
            return None  # produksi lama tanpa field vo.suara; catatan tts/tools menyebut Helio
        import re as _re
        if _re.search(r"\b(tts|voice|suara|narasi|gemini|charon)\b", hay, _re.I):
            # ada jejak VO/TTS tapi suaranya tidak bisa dipastikan — produser wajib mencatat vo.suara
            return ("PENDING", "suara VO tidak tercatat sebagai vo.suara dan tidak bisa disimpulkan dari catatan tts/tools — catat vo.suara di production.json")
        return None  # tidak ada VO narasi tercatat (mis. K1 dialog trailer)
    if "avocado_v2:MAI_03" in suara or suara.strip().lower().startswith("helio"):
        return None
    kurang = [k for k in ("alasan_override",) if not str(vo.get(k) or "").strip()]
    if not str(vo.get("tanggal_override") or vo.get("tanggal") or "").strip(): kurang.append("tanggal_override")
    pace = vo.get("pace_terukur_kata_dtk")
    if pace is None: kurang.append("pace_terukur_kata_dtk")
    if kurang:
        return ("FAIL", f"vo.suara '{suara}' bukan Helio tanpa override lengkap (kurang: {', '.join(kurang)}) — lihat lock #45")
    return ("PASS", f"override suara '{suara}': alasan + tanggal + pace terukur {pace} kata/dtk tercatat; status [T] sampai disetujui G-HUMAN")

def check_t_dengar(review_text):
    """F8.3-d / lock #11: persetujuan tidak sah selama pertanyaan dengar [T] terbuka. review_text None -> None (tanpa --review-sheet)."""
    if review_text is None: return None
    lines = review_text.splitlines()
    start = next((i for i, l in enumerate(lines) if l.startswith("#") and "pertanyaan dengar" in l.lower()), None)
    if start is None:
        return ("PENDING", "review-sheet tanpa bagian 'Pertanyaan dengar [T]' — tambah §2a sebelum meminta persetujuan")
    rows = []
    for l in lines[start + 1:]:
        if l.startswith("#"): break
        s = l.strip()
        if s.startswith("|") and "---" not in s and not s.startswith("| #"):
            cells = [c.strip() for c in s.strip("|").split("|")]
            if any(cells): rows.append(cells)
    if not rows:
        return ("PASS", "bagian [T] dengar ada, 0 pertanyaan")
    tutup = ("tertutup", "dijawab", "diputus", "selesai", "✓", "√")
    terbuka = []
    for cells in rows:
        status = cells[-1] if len(cells) >= 6 else ""  # template §2a: kolom terakhir = Status; format lama (5 kolom) = tanpa status
        if not any(m in status.lower() for m in tutup):
            terbuka.append(cells[0] if cells else "?")
    if terbuka:
        return ("PENDING", f"pertanyaan dengar [T] masih terbuka: {terbuka} — tanyakan dulu, baru minta 'setuju?' (lock #11)")
    return ("PASS", f"{len(rows)} pertanyaan dengar [T] tertutup oleh telinga user")

def _obj(x):
    return x if isinstance(x, dict) else {}

def _sfx_tercatat(P):
    """(ada, bukti): item SFX tercatat di production.json. Blok kosong/jumlah 0 = tidak ada; bentuk tak terbaca =
    dianggap ada (profil ketat fail-closed: kekosongan SFX harus bisa dibuktikan dari catatan)."""
    sfx = _obj(P).get("sfx")
    if sfx is None: return (False, "")
    if isinstance(sfx, list):
        return (True, f"{len(sfx)} item SFX tercatat") if sfx else (False, "")
    if isinstance(sfx, dict):
        items = next((sfx[k] for k in ("items", "daftar", "aset") if k in sfx), None)
        if isinstance(items, list):
            if items: return (True, f"{len(items)} item SFX tercatat")
            n = sfx.get("jumlah")
            if isinstance(n, int) and not isinstance(n, bool) and n > 0:
                return (True, f"blok sfx jumlah {n} walau daftar kosong")
            return (False, "")
        if items is not None:
            return (True, "blok sfx daftar asetnya bukan daftar — kekosongan SFX tidak bisa dibuktikan")
        n = sfx.get("jumlah")
        if n == 0 and not isinstance(n, bool): return (False, "")
        if isinstance(n, int) and not isinstance(n, bool) and n > 0:
            return (True, f"blok sfx jumlah {n}")
        return (True, "blok sfx tanpa jumlah/daftar yang sah — kekosongan SFX tidak bisa dibuktikan")
    return (True, "format blok sfx tidak dikenal — kekosongan SFX tidak bisa dibuktikan")

def _vo_tercatat(P):
    """(ada, bukti): VO narasi tercatat di production.json (blok vo bermakna, catatan tts, atau tool TTS/VO).
    Suara kanonik Helio tetap VO tambahan di profil ketat. Kunci berawalan '_' adalah catatan, bukan bukti VO."""
    P = _obj(P); vo = P.get("vo")
    if isinstance(vo, dict):
        kunci = [k for k in ("suara", "berkas", "file", "path", "durasi_dtk", "kata", "pace_kata_dtk",
                             "pace_terukur_kata_dtk", "alasan_override", "tanggal_override", "teks", "naskah")
                 if vo.get(k) not in (None, "", [], {})]
        if kunci: return (True, "VO narasi tercatat (vo." + ", vo.".join(kunci) + ")")
        if vo.get("jumlah") == 0 and not isinstance(vo.get("jumlah"), bool): pass
        elif vo.get("ada") is False: pass
        else:
            sisa = [k for k, v in vo.items() if not k.startswith("_") and v not in (None, "", [], {})]
            if sisa: return (True, f"blok vo berisi {sisa} — ketiadaan VO narasi tidak bisa dibuktikan")
    elif isinstance(vo, (list, str)) and vo:
        return (True, "VO narasi tercatat di blok vo")
    elif vo is True:
        return (True, "VO narasi tercatat di blok vo")
    if P.get("tts") not in (None, "", [], {}):
        return (True, "catatan tts tercatat di production.json")
    for t in P.get("tools") or []:
        if not isinstance(t, dict) or t.get("category") == "analytic-ml": continue  # deteksi suara analitik bukan VO
        hay = str(t.get("name") or "") + " " + str(t.get("dipakai_untuk") or "")
        if "avocado_v2:MAI_03" in hay or re.search(r"\b(tts|text-to-speech|voiceover|voice|narasi)\b", hay, re.I):
            return (True, f"tool VO/TTS tercatat: {t.get('name') or hay.strip()}")
    return (False, "")

def check_profil_ketat(B, P):
    """Profil campaign_ketat: kunci qc P0 opt-in wajib menyala + tanpa SFX/VO tambahan. None bila profil bukan ketat
    (perilaku lama: tidak ada baris). Kunci hilang/salah = FAIL, bukan WARN."""
    if _obj(B).get("profil") != "campaign_ketat": return None
    B = _obj(B); masalah = []
    syarat = (("hook.overlay_wajib", _obj(B.get("hook")).get("overlay_wajib", "<hilang>"), True),
              ("subtitle.cakupan", _obj(B.get("subtitle")).get("cakupan", "<hilang>"), "penuh"),
              ("prohibitions.audio_tambahan", _obj(B.get("prohibitions")).get("audio_tambahan", "<hilang>"), True),
              ("prohibitions.efek_tambahan", _obj(B.get("prohibitions")).get("efek_tambahan", "<hilang>"), True))
    for nama, nilai, wajib in syarat:
        if not (nilai is True if wajib is True else nilai == wajib):
            masalah.append(f"{nama} = {nilai!r}, wajib {wajib!r}")
    for ada, bukti in (_sfx_tercatat(P), _vo_tercatat(P)):
        if ada: masalah.append(bukti + " — audio tambahan dilarang di profil ketat")
    if masalah:
        return ("FAIL", "profil campaign_ketat dilanggar: " + "; ".join(masalah))
    return ("PASS", "profil campaign_ketat: hook.overlay_wajib=true, subtitle.cakupan=penuh, "
                    "prohibitions.audio_tambahan=efek_tambahan=true, tanpa item SFX/VO narasi tercatat")

_SHA256 = re.compile(r"[0-9a-fA-F]{64}\Z")

def check_materi_resmi(B, P):
    """Manifest materi resmi vs sumber_dipakai. Profil ketat: kedua blok wajib ada dan tidak kosong.
    Di luar profil ketat: dicek sama hanya bila kedua blok ada; selain itu None (perilaku lama, tanpa baris).
    Tiap sumber_dipakai (peran video maupun audio) harus cocok nama+sha256 persis dengan satu entri manifest."""
    B, P = _obj(B), _obj(P); ketat = B.get("profil") == "campaign_ketat"
    ada_manifest, ada_sumber = "materi_resmi" in B, "sumber_dipakai" in P
    if not ketat and not (ada_manifest and ada_sumber): return None
    masalah = []
    manifest, sumber = B.get("materi_resmi"), P.get("sumber_dipakai")
    if not ada_manifest: masalah.append("materi_resmi tidak ada di brief (wajib di profil ketat)")
    elif not isinstance(manifest, list): masalah.append("materi_resmi bukan daftar")
    elif not manifest: masalah.append("materi_resmi kosong")
    if not ada_sumber: masalah.append("sumber_dipakai tidak ada di production.json (wajib di profil ketat)")
    elif not isinstance(sumber, list): masalah.append("sumber_dipakai bukan daftar")
    elif not sumber: masalah.append("sumber_dipakai kosong")
    resmi, per_nama = set(), {}
    for i, x in enumerate(manifest if isinstance(manifest, list) else []):
        if not (isinstance(x, dict) and isinstance(x.get("nama"), str) and x["nama"].strip()
                and isinstance(x.get("sha256"), str) and _SHA256.match(x["sha256"])):
            masalah.append(f"materi_resmi[{i}] tidak sah (wajib nama + sha256 64 hex): {x!r}"); continue
        resmi.add((x["nama"], x["sha256"].lower())); per_nama.setdefault(x["nama"], set()).add(x["sha256"].lower())
    for nama, shas in sorted(per_nama.items()):
        if len(shas) > 1: masalah.append(f"materi_resmi nama {nama!r} punya {len(shas)} sha256 berbeda — manifest ambigu")
    cocok = {"video": 0, "audio": 0}
    for i, x in enumerate(sumber if isinstance(sumber, list) else []):
        if not (isinstance(x, dict) and isinstance(x.get("nama"), str) and x["nama"].strip()
                and isinstance(x.get("sha256"), str) and _SHA256.match(x["sha256"])
                and x.get("peran") in ("video", "audio")):
            masalah.append(f"sumber_dipakai[{i}] tidak sah (wajib nama + sha256 64 hex + peran video|audio): {x!r}"); continue
        if (x["nama"], x["sha256"].lower()) not in resmi:
            masalah.append(f"sumber_dipakai[{i}] peran {x['peran']} di luar manifest: {x['nama']!r} sha256 {x['sha256'].lower()}")
        else: cocok[x["peran"]] += 1
    if masalah:
        return ("FAIL", "materi resmi dilanggar: " + "; ".join(masalah))
    return ("PASS", f"{len(sumber)} sumber_dipakai cocok nama+sha256 dengan manifest materi_resmi "
                    f"({cocok['video']} video, {cocok['audio']} audio; manifest {len(manifest)} materi)")

def _token_utuh(item, teks):
    """Token utuh persis, case-sensitive: tidak didahului karakter kata/# dan tidak diikuti karakter kata
    (#CloudGirl tidak lolos oleh #cloudgirlmovie, #CloudGirlMovie, atau x#CloudGirl; tanda baca sesudahnya boleh)."""
    return isinstance(item, str) and bool(item) and isinstance(teks, str) and \
        re.search(r"(?<![\w#])" + re.escape(item) + r"(?!\w)", teks) is not None

def auto_checks(B, Q, S, P, cap, review_text=None):
    qc = {c["id"]: c for c in (Q or {"cek": []})["cek"]}; A = {}
    for cid in ("durasi", "format", "loudness", "digital_silence", "frame_hitam", "kartu_lint"):
        c = qc.get(cid)
        if not c: A[cid] = ("PENDING", "qc_report tidak berisi cek ini"); continue
        st = c["status"]
        if st == "WARN" and cid in ("digital_silence", "frame_hitam"): st = "PASS"; ev = c["detail"] + " (pengecualian dideklarasikan)"
        elif st == "WARN": st, ev = "PENDING", c["detail"]
        else: ev = c["detail"]
        A[cid] = (st, ev)
    penuh = str(B.get("subtitle", {}).get("cakupan") or "sebagian") != "sebagian"; dipetakan = {it.get("auto") for it in B.get("manual_items", [])}
    minta = {"hook_frame0": bool(B.get("hook", {}).get("overlay_wajib")), "celah_kartu": penuh, "cakupan_ucapan": penuh, "kartu_sumber": False}
    minta.update({k: B.get("prohibitions", {}).get(k) is True for k in ("audio_tambahan", "efek_tambahan")})   # v0.13.0
    for cid in minta:   # v0.12.6
        c = qc.get(cid)
        if c and c.get("bukti", {}).get("aktif") is not False:
            st, ev = c["status"], c["detail"]
            if st == "WARN": st, ev = ("PASS", ev + " (pengecualian dideklarasikan)") if cid == "celah_kartu" else ("PENDING", ev)
            A[cid] = (st, ev)
        elif minta[cid] or cid in dipetakan: A[cid] = ("PENDING", "cek diminta brief tetapi tidak dijalankan di qc_report — ulangi qc_all dengan --brief, --project, dan --cards")
    if S and isinstance(S.get("A_teks_vs_naskah"), dict) and "ada_fail" in S["A_teks_vs_naskah"]:
        bad = [k["id"] for k in S["A_teks_vs_naskah"]["kartu"] if k["status"] == "FAIL"]
        A["teks_kartu"] = ("FAIL" if bad else "PASS", f"kartu tak cocok naskah: {bad}" if bad else "semua kartu cocok naskah (svc lapis A)")
    else: A["teks_kartu"] = ("PENDING", "svc_report lapis A tidak ada")
    t = _obj(B.get("tiktok"))
    hashtags = t.get("hashtags_required", [])
    if hashtags:
        if not isinstance(hashtags, list):
            A["hashtag"] = ("FAIL", f"tiktok.hashtags_required bukan daftar: {hashtags!r}")
        elif cap is None: A["hashtag"] = ("PENDING", "caption_tiktok.txt tidak diberikan")
        else:
            # Token utuh persis, case-sensitive, hanya dari teks caption (judul tidak dibaca di sini).
            miss = [x for x in hashtags if not _token_utuh(x, cap)]
            A["hashtag"] = ("FAIL", f"hashtag hilang/tidak utuh persis di caption: {miss} "
                                    "(wajib token utuh case-sensitive sesuai brief; judul tidak dihitung)") if miss else \
                           ("PASS", f"semua hashtag ada sebagai token utuh persis di caption: {hashtags}")
    tags = t.get("tag_accounts", [])
    if tags:
        if cap is None: A["tag"] = ("PENDING", "caption_tiktok.txt tidak diberikan")
        else:
            miss = [x for x in tags if not (isinstance(x, str) and isinstance(cap, str) and x.lower() in cap.lower())]
            A["tag"] = ("FAIL" if miss else "PASS", f"tag akun hilang: {miss}" if miss else f"semua tag akun ada: {tags}")
    cta = _obj(B.get("cta"))
    if cta.get("text") and cta.get("where", "caption") in ("caption", "keduanya"):
        A["cta"] = ("PENDING", "caption tidak diberikan") if cap is None else \
            (("PASS", "CTA ada di caption") if isinstance(cap, str) and str(cta["text"]).lower() in cap.lower()
             else ("FAIL", "CTA tidak ada di caption"))
    if B.get("prohibitions", {}).get("ai_content"):
        tools = (P or {}).get("tools"); wv = (P or {}).get("ai_waiver") or B.get("ai_waiver") or {}
        valid = bool(wv.get("granted") and wv.get("by") == "user" and wv.get("date") and wv.get("scope"))
        if tools is None: A["larangan_ai"] = ("PENDING", "production.json tidak memuat daftar tools (kategori generative|analytic-ml|none)")
        else:
            cats = {x.get("category") for x in tools}
            if cats - {"generative", "analytic-ml", "none"}: A["larangan_ai"] = ("PENDING", "ada tool tanpa kategori valid")
            elif cats <= {"none"}: A["larangan_ai"] = ("PASS", "tidak ada tool AI")
            elif valid: A["larangan_ai"] = ("N/A", f"waiver user {wv.get('date')} lingkup '{wv.get('scope')}': {wv.get('note','')}; tool: " + ", ".join(f"{x['name']}[{x['category']}]" for x in tools if x['category'] != 'none'))
            elif "generative" in cats: A["larangan_ai"] = ("FAIL", "tool generatif dipakai tanpa waiver user (granted+by=user+date+scope)")
            else: A["larangan_ai"] = ("PASS", "hanya ML analitik (bukan generatif); dicatat; konfirmasi di G-HUMAN: " + ", ".join(x["name"] for x in tools if x["category"] == "analytic-ml"))
    mf = B.get("hook", {}).get("max_fraction", 0.2); d = (Q or {}).get("durasi")
    if P and "hook_time_s" in P and d: A["hook"] = ("PASS" if P["hook_time_s"] <= mf * d else "FAIL", f"hook di {P['hook_time_s']}s dari {d}s (batas {mf:.0%})")
    A["sfx"] = check_sfx(P)
    v = check_vo_suara(P)
    if v is not None: A["vo_suara"] = v
    t = check_t_dengar(review_text)
    if t is not None: A["t_dengar"] = t
    for cid, hasil in (("profil_ketat", check_profil_ketat(B, P)), ("materi_resmi", check_materi_resmi(B, P))):
        if hasil is not None: A[cid] = hasil
    # T3 review 29 Des: empat jalur ikut audit. Absen di qc_report = PENDING (belum dinilai != lolos),
    # WARN/PENDING dari qc_all = PENDING, FAIL tetap FAIL.
    for cid in ("kanal_lengkap", "kanal_gagal"):
        c = qc.get(cid)
        if not c: A[cid] = ("PENDING", "qc_report tidak berisi cek empat jalur ini — ulangi qc_all dengan --project ber-decision-log")
        elif c["status"] == "PASS": A[cid] = ("PASS", c["detail"])
        elif c["status"] == "FAIL": A[cid] = ("FAIL", c["detail"])
        else: A[cid] = ("PENDING", c["detail"])
    return A

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for k in ("brief", "qc", "svc", "caption", "production", "manual"): ap.add_argument("--" + k)
    ap.add_argument("--review-sheet")
    ap.add_argument("--out", default="brief_audit"); a = ap.parse_args()
    B, Q, S, P, M = L(a.brief), L(a.qc), L(a.svc), L(a.production), (L(a.manual) or {})
    g = galat_brief(B)
    if g:
        print(f"BRIEF DITOLAK: {a.brief} melanggar templates/brief.schema.json ({len(g)} masalah); audit tidak dijalankan:\n" + "\n".join("  - " + x for x in g), file=sys.stderr)
        sys.exit(3)
    cap = open(a.caption, encoding="utf-8").read() if a.caption else None  # huruf asli: hashtag case-sensitive
    review_text = open(a.review_sheet, encoding="utf-8").read() if a.review_sheet else None
    A = auto_checks(B, Q, S, P, cap, review_text); used, rows = set(), []
    for it in B.get("manual_items", []):
        au = A.get(it.get("auto")) if it.get("auto") else None
        if it.get("auto"): used.add(it["auto"])
        m = M.get(it["id"]); man = None
        if m:
            if m.get("result") == "N/A" and not (m.get("reason") and m.get("waiver_by")): man = ("FAIL", "N/A tanpa reason+waiver_by")
            elif m.get("result") in ("PASS", "FAIL", "N/A") and _bukti_sah(m.get("evidence")): man = (m["result"], m["evidence"])
            else: man = ("FAIL", "bukti (evidence) wajib angka/detik/kutipan atau hasil tak valid")
        eff, ev, same = None, [], None
        if man and au and au[0] not in ("PENDING",):
            same = man[0] == au[0]
            if same: eff = man[0]
            elif it.get("auto") in ("profil_ketat", "materi_resmi", "kanal_lengkap", "kanal_gagal"):
                eff = "FAIL"; ev.append(f"KONFLIK otomatis={au[0]} vs manual={man[0]}; cek ini tidak bisa ditimpa manual")
            elif isinstance(m.get("overrides_auto"), str) and len(m["overrides_auto"].strip()) >= 20 and m.get("waiver_by") in ("user", "Skipper", "pemilik"):
                eff = man[0]; ev.append(f"manual menimpa otomatis: {m['overrides_auto']}")
            elif m.get("overrides_auto"):
                eff = "FAIL"; ev.append("overrides_auto wajib alasan >=20 karakter + waiver_by pemilik")
            else: eff = "FAIL"; ev.append(f"KONFLIK otomatis={au[0]} vs manual={man[0]}")
        elif man and au and au[0] == "PENDING" and it.get("auto"):
            # T7 + v0.34.15: bukti manual tidak menutup cek mesin yang belum jalan,
            # termasuk kanal empat jalur; override hanya waiver pemilik beralasan.
            if it.get("auto") in ("profil_ketat", "materi_resmi", "kanal_lengkap", "kanal_gagal"):
                eff = "PENDING"; ev.append("cek mesin PENDING ini tidak bisa ditutup manual")
            elif isinstance(m.get("overrides_auto"), str) and len(m["overrides_auto"].strip()) >= 20 and m.get("waiver_by") in ("user", "Skipper", "pemilik"):
                eff = man[0]; ev.append(f"manual menimpa PENDING mesin: {m['overrides_auto']}")
            else: eff = "PENDING"; ev.append("cek mesin PENDING belum jalan; manual PASS tanpa waiver pemilik tidak menutupnya (T7)")
        elif man: eff = man[0]
        elif au and au[0] != "PENDING": eff = au[0]
        else: eff = "PENDING"
        rows.append({"id": it["id"], "syarat": it["requirement"], "otomatis": au[0] if au else "-", "manual": man[0] if man else "-", "selaras": same, "hasil": eff,
                     "bukti": " | ".join(ev + ([f"otomatis: {au[1]}"] if au else []) + ([f"manual: {man[1]}"] if man else []))})
    for k, (st, e) in A.items():
        if k not in used: rows.append({"id": "AUTO-" + k, "syarat": "cek otomatis (tak dipetakan ke butir)", "otomatis": st, "manual": "-", "selaras": None, "hasil": st if st != "N/A" else "N/A", "bukti": e})
    cnt = {k: sum(r["hasil"] == k for r in rows) for k in ("PASS", "FAIL", "N/A", "PENDING")}
    cnt["selaras_otomatis_manual"] = f"{sum(r['selaras'] is True for r in rows)}/{sum(r['selaras'] is not None for r in rows)}"
    # F8-1 (port dari draft-v4 v0.5.2-F8): catat sha256 tiap masukan — G-FINAL harus bisa direproduksi dari berkas beku.
    # (Pelajaran F7 K2 v6: rerun memberi 18 PASS/2 PENDING karena manual_audit.json di disk
    # sudah bukan yang dipakai saat G-FINAL; arsip brief_audit.json saat itu tidak memuat sha masukan.)
    import hashlib
    def _sha(p):
        return hashlib.sha256(open(p, "rb").read()).hexdigest() if p else None
    masukan = {}
    for _kunci, _path in (("brief", a.brief), ("qc", a.qc), ("svc", a.svc), ("caption", a.caption),
                          ("production", a.production), ("manual_audit", a.manual), ("review_sheet", a.review_sheet)):
        if _path: masukan[_kunci + "_sha256"] = _sha(_path)
    json.dump({"ringkasan": cnt, "masukan": masukan, "item": rows}, open(a.out + ".json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(a.out + ".md", "w", encoding="utf-8") as f:
        f.write(f"# Audit brief\n\nRingkasan: PASS={cnt['PASS']} FAIL={cnt['FAIL']} N/A={cnt['N/A']} PENDING={cnt['PENDING']} · selaras otomatis↔manual: {cnt['selaras_otomatis_manual']}\n\n")
        if masukan: f.write("Masukan (sha256, F8-1 — bekukan berkas-berkas ini bersama audit ini): " + "; ".join(f"{k}={v}" for k, v in masukan.items()) + "\n\n")
        f.write("| ID | Syarat | Otomatis | Manual | Hasil | Bukti |\n|---|---|---|---|---|---|\n")
        for r in rows: f.write(f"| {r['id']} | {r['syarat']} | {r['otomatis']} | {r['manual']} | **{r['hasil']}** | {r['bukti']} |\n")
    print(cnt); sys.exit(1 if cnt["FAIL"] else 2 if cnt["PENDING"] else 0)

if __name__ == "__main__": main()
