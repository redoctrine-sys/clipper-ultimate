#!/usr/bin/env python3
"""test_brief_audit_ketat.py — uji profil campaign_ketat di brief_audit.py: kunci P0 opt-in wajib menyala,
manifest materi_resmi vs production.json sumber_dipakai, larangan SFX/VO tambahan, hashtag token utuh persis.
Fixture sintetis; tanpa jaringan. Cara pakai: python3 test_brief_audit_ketat.py (exit 1 bila ada FAIL)."""
import copy, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); import _jalur
import brief_audit

FAILS = []
SHA_A, SHA_B, SHA_C, SHA_D = "a" * 64, "b" * 64, "c" * 64, "d" * 64


def expect(nama, got, want):
    ok = got == want
    print(("PASS " if ok else "FAIL ") + nama + ("" if ok else f" (dapat {got!r}, mau {want!r})"))
    if not ok:
        FAILS.append(nama)


def brief_ketat():
    return {
        "campaign": {"name": "Cloud Girl #CloudGirl"},  # hashtag di nama/judul tidak boleh dihitung
        "duration": {"min_s": 15, "max_s": 60},
        "profil": "campaign_ketat",
        "tiktok": {"hashtags_required": ["#CloudGirl"], "tag_accounts": ["@merek"]},
        "cta": {"text": "Tonton sampai habis", "where": "caption"},
        "hook": {"overlay_wajib": True},
        "subtitle": {"cakupan": "penuh"},
        "prohibitions": {"audio_tambahan": True, "efek_tambahan": True},
        "materi_resmi": [{"nama": "trailer.mp4", "sha256": SHA_A},
                         {"nama": "lagu.mp3", "sha256": SHA_B},
                         {"nama": "cadangan.mp4", "sha256": SHA_C}],
        "manual_items": [],
    }


def prod_ok():
    return {
        "tools": [{"name": "ffmpeg", "category": "none"}],
        "sfx": {"jumlah": 0, "catatan": "tidak ada SFX"},
        "sumber_dipakai": [{"nama": "trailer.mp4", "sha256": SHA_A, "peran": "video"},
                           {"nama": "lagu.mp3", "sha256": SHA_B, "peran": "audio"}],
    }


def qc_ok():
    ids = ("durasi", "format", "loudness", "digital_silence", "frame_hitam", "kartu_lint",
           "hook_frame0", "celah_kartu", "cakupan_ucapan", "audio_tambahan", "efek_tambahan", "kanal_lengkap", "kanal_gagal")  # T3: empat jalur wajib di qc_report
    return {"durasi": 30.0, "cek": [{"id": c, "status": "PASS", "detail": "ok"} for c in ids]}


SVC_OK = {"A_teks_vs_naskah": {"ada_fail": False, "kartu": []}}
CAPTION_OK = "TONTON SAMPAI HABIS #CloudGirl @MEREK"


def audit(B, P=None, cap=CAPTION_OK):
    return brief_audit.auto_checks(B, qc_ok(), copy.deepcopy(SVC_OK), prod_ok() if P is None else P, cap)


def st(A, cid):
    return A.get(cid, (None, ""))[0]


def main():
    # --- kontrol positif profil ketat ---
    A = audit(brief_ketat())
    expect("KONTROL profil ketat lengkap -> profil_ketat PASS", st(A, "profil_ketat"), "PASS")
    expect("KONTROL manifest cocok (video+audio, materi cadangan tak terpakai boleh) -> materi_resmi PASS",
           st(A, "materi_resmi"), "PASS")
    expect("KONTROL hashtag token utuh + tag/CTA tetap tak peduli huruf besar",
           (st(A, "hashtag"), st(A, "tag"), st(A, "cta")), ("PASS", "PASS", "PASS"))

    # --- 1. kunci profil ketat hilang/salah = FAIL (bukan WARN) ---
    for nama, mut, kunci in [
        ("hook.overlay_wajib hilang", lambda b: b["hook"].pop("overlay_wajib"), "hook.overlay_wajib"),
        ("hook.overlay_wajib false", lambda b: b["hook"].update(overlay_wajib=False), "hook.overlay_wajib"),
        ("hook.overlay_wajib string 'true'", lambda b: b["hook"].update(overlay_wajib="true"), "hook.overlay_wajib"),
        ("subtitle.cakupan hilang", lambda b: b["subtitle"].pop("cakupan"), "subtitle.cakupan"),
        ("subtitle.cakupan sebagian", lambda b: b["subtitle"].update(cakupan="sebagian"), "subtitle.cakupan"),
        ("prohibitions.audio_tambahan hilang", lambda b: b["prohibitions"].pop("audio_tambahan"), "prohibitions.audio_tambahan"),
        ("prohibitions.audio_tambahan false", lambda b: b["prohibitions"].update(audio_tambahan=False), "prohibitions.audio_tambahan"),
        ("prohibitions.efek_tambahan hilang", lambda b: b["prohibitions"].pop("efek_tambahan"), "prohibitions.efek_tambahan"),
        ("prohibitions.efek_tambahan false", lambda b: b["prohibitions"].update(efek_tambahan=False), "prohibitions.efek_tambahan"),
        ("blok hook hilang sama sekali", lambda b: b.pop("hook"), "hook.overlay_wajib"),
    ]:
        b = brief_ketat(); mut(b); A = audit(b)
        expect("NEGATIF profil ketat: " + nama, (st(A, "profil_ketat"), kunci in A["profil_ketat"][1]), ("FAIL", True))

    # profil lain / tidak ada = perilaku lama (tanpa baris profil/materi, kunci salah tidak dihukum)
    for nama, profil in [("tanpa profil", None), ("profil lain", "longgar"), ("profil beda huruf besar", "Campaign_Ketat")]:
        b = brief_ketat(); b.pop("materi_resmi")
        b["hook"]["overlay_wajib"] = False; b["subtitle"]["cakupan"] = "sebagian"
        b["prohibitions"] = {"audio_tambahan": False, "efek_tambahan": False}
        if profil is None: b.pop("profil")
        else: b["profil"] = profil
        p = prod_ok(); p.pop("sumber_dipakai")
        A = audit(b, p)
        expect(f"KONTROL {nama} -> tanpa baris profil_ketat/materi_resmi",
               ("profil_ketat" in A, "materi_resmi" in A), (False, False))

    # --- 3. audio hanya dari source: SFX/VO tercatat = FAIL di profil ketat ---
    p = prod_ok(); p["sfx"] = {"items": [{"nama": "whoosh", "sumber": "Pixabay", "lisensi": "Pixabay", "sha256": SHA_D}]}
    A = audit(brief_ketat(), p)
    expect("NEGATIF profil ketat: item SFX lengkap tercatat -> profil FAIL (cek sfx sendiri tetap PASS)",
           (st(A, "profil_ketat"), st(A, "sfx")), ("FAIL", "PASS"))
    p = prod_ok(); p["sfx"] = {"jumlah": 2}
    expect("NEGATIF profil ketat: sfx jumlah>0 -> profil FAIL", st(audit(brief_ketat(), p), "profil_ketat"), "FAIL")
    p = prod_ok(); p["sfx"] = {"items": []}
    expect("KONTROL profil ketat: daftar sfx kosong -> profil PASS", st(audit(brief_ketat(), p), "profil_ketat"), "PASS")
    p = prod_ok(); p["vo"] = {"suara": "Helio (avocado_v2:MAI_03)", "berkas": "vo.wav"}
    A = audit(brief_ketat(), p)
    expect("NEGATIF profil ketat: VO Helio tercatat -> profil FAIL (tanpa baris vo_suara)",
           (st(A, "profil_ketat"), "vo_suara" in A), ("FAIL", False))
    p = prod_ok(); p["vo"] = {"suara": "Charon", "alasan_override": "uji", "tanggal_override": "2026-12-27",
                              "pace_terukur_kata_dtk": 2.1}
    A = audit(brief_ketat(), p)
    expect("NEGATIF profil ketat: VO override lengkap -> profil FAIL (cek vo_suara sendiri PASS)",
           (st(A, "profil_ketat"), st(A, "vo_suara")), ("FAIL", "PASS"))
    p = prod_ok(); p["tts"] = "tts speak --voice avocado_v2:MAI_03"
    expect("NEGATIF profil ketat: catatan tts -> profil FAIL", st(audit(brief_ketat(), p), "profil_ketat"), "FAIL")
    p = prod_ok(); p["vo"] = {"_catatan": "tidak ada VO narasi di klip ini"}
    expect("KONTROL profil ketat: blok vo hanya _catatan -> profil PASS", st(audit(brief_ketat(), p), "profil_ketat"), "PASS")
    p = prod_ok(); p["sfx"] = {"jumlah": 2, "items": []}
    expect("NEGATIF profil ketat: sfx jumlah>0 walau daftar kosong -> profil FAIL",
           st(audit(brief_ketat(), p), "profil_ketat"), "FAIL")
    p = prod_ok(); p["vo"] = {"jumlah": 0, "suara": "Helio (avocado_v2:MAI_03)"}
    expect("NEGATIF profil ketat: vo jumlah 0 tapi suara tercatat -> profil FAIL",
           st(audit(brief_ketat(), p), "profil_ketat"), "FAIL")
    p = prod_ok(); p["tools"] = [{"name": "vad", "category": "analytic-ml", "dipakai_untuk": "deteksi voice activity"}]
    expect("KONTROL profil ketat: tool analitik deteksi suara bukan VO -> profil PASS",
           st(audit(brief_ketat(), p), "profil_ketat"), "PASS")

    # --- 2. manifest materi resmi ---
    for nama, mut_b, mut_p, bukti in [
        ("manifest hilang", lambda b: b.pop("materi_resmi"), None, "materi_resmi tidak ada"),
        ("manifest kosong", lambda b: b.update(materi_resmi=[]), None, "materi_resmi kosong"),
        ("sumber_dipakai hilang", None, lambda p: p.pop("sumber_dipakai"), "sumber_dipakai tidak ada"),
        ("sumber_dipakai kosong", None, lambda p: p.update(sumber_dipakai=[]), "sumber_dipakai kosong"),
        ("sumber video di luar manifest", None,
         lambda p: p["sumber_dipakai"][0].update(nama="bajakan.mp4"), "di luar manifest"),
        ("nama cocok sha256 beda", None,
         lambda p: p["sumber_dipakai"][0].update(sha256=SHA_D), "di luar manifest"),
        ("sumber audio di luar manifest", None,
         lambda p: p["sumber_dipakai"][1].update(nama="musik-luar.mp3", sha256=SHA_D), "peran audio di luar manifest"),
        ("peran tidak sah", None, lambda p: p["sumber_dipakai"][0].update(peran="musik"), "tidak sah"),
        ("peran hilang", None, lambda p: p["sumber_dipakai"][0].pop("peran"), "tidak sah"),
        ("manifest sha256 pendek", lambda b: b["materi_resmi"][0].update(sha256="abc"), None, "tidak sah"),
        ("manifest tanpa nama", lambda b: b["materi_resmi"][0].pop("nama"), None, "tidak sah"),
        ("sumber tanpa sha256", None, lambda p: p["sumber_dipakai"][0].pop("sha256"), "tidak sah"),
        ("manifest ambigu (nama sama, sha beda)",
         lambda b: b["materi_resmi"].append({"nama": "trailer.mp4", "sha256": SHA_D}), None, "ambigu"),
    ]:
        b, p = brief_ketat(), prod_ok()
        if mut_b: mut_b(b)
        if mut_p: mut_p(p)
        A = audit(b, p)
        expect("NEGATIF materi resmi: " + nama, (st(A, "materi_resmi"), bukti in A["materi_resmi"][1]), ("FAIL", True))

    p = prod_ok(); p["sumber_dipakai"][0]["sha256"] = SHA_A.upper()
    expect("KONTROL materi resmi: sha256 huruf besar = hash yang sama -> PASS",
           st(audit(brief_ketat(), p), "materi_resmi"), "PASS")

    # di luar profil ketat: kedua blok ada tetap dicek sama; satu blok saja = perilaku lama
    b = brief_ketat(); b.pop("profil")
    expect("KONTROL non-ketat, kedua blok ada dan cocok -> materi PASS", st(audit(b), "materi_resmi"), "PASS")
    p = prod_ok(); p["sumber_dipakai"][1].update(nama="musik-luar.mp3", sha256=SHA_D)
    expect("NEGATIF non-ketat, kedua blok ada, audio di luar manifest -> materi FAIL",
           st(audit(b, p), "materi_resmi"), "FAIL")
    b2 = brief_ketat(); b2.pop("profil"); b2.update(materi_resmi=[])
    expect("NEGATIF non-ketat, kedua blok ada tapi kosong -> materi FAIL",
           st(audit(b2, dict(prod_ok(), sumber_dipakai=[])), "materi_resmi"), "FAIL")
    p = prod_ok(); p.pop("sumber_dipakai")
    expect("KONTROL non-ketat, hanya manifest -> tanpa baris materi", "materi_resmi" in audit(b, p), False)
    b3 = brief_ketat(); b3.pop("profil"); b3.pop("materi_resmi")
    expect("KONTROL non-ketat, hanya sumber_dipakai -> tanpa baris materi", "materi_resmi" in audit(b3), False)

    # --- 4. hashtag token utuh persis di caption ---
    for nama, cap, want in [
        ("token utuh", "nonton #CloudGirl sekarang", "PASS"),
        ("token utuh + tanda baca", "(#CloudGirl).", "PASS"),
        ("substring huruf kecil #cloudgirlmovie", "nonton #cloudgirlmovie", "FAIL"),
        ("token lebih panjang #CloudGirlMovie", "nonton #CloudGirlMovie", "FAIL"),
        ("beda huruf besar #cloudgirl", "nonton #cloudgirl", "FAIL"),
        ("menempel kata x#CloudGirl", "nonton x#CloudGirl", "FAIL"),
        ("sufiks garis bawah #CloudGirl_2026", "nonton #CloudGirl_2026", "FAIL"),
        ("hanya di nama campaign/judul, caption kosong dari hashtag", "nonton sekarang @merek", "FAIL"),
    ]:
        expect("hashtag " + nama, st(audit(brief_ketat(), cap=cap), "hashtag"), want)
    b = brief_ketat(); b["tiktok"]["hashtags_required"] = ["#CloudGirl", "#FilmBaru"]
    expect("hashtag dua wajib, satu hilang -> FAIL",
           st(audit(b, cap="#CloudGirl tayang"), "hashtag"), "FAIL")
    expect("KONTROL hashtag dua wajib, keduanya utuh -> PASS",
           st(audit(b, cap="#FilmBaru #CloudGirl tayang"), "hashtag"), "PASS")
    expect("hashtag tanpa caption -> PENDING", st(audit(brief_ketat(), cap=None), "hashtag"), "PENDING")

    # --- 5. skema ---
    skema = json.load(open(os.path.join(HERE, "..", "templates", "brief.schema.json"), encoding="utf-8"))["properties"]
    expect("skema: profil string + materi_resmi array nama/sha256 wajib",
           (skema["profil"]["type"], skema["materi_resmi"]["type"],
            skema["materi_resmi"]["items"]["required"],
            skema["materi_resmi"]["items"]["properties"]["sha256"]["pattern"]),
           ("string", "array", ["nama", "sha256"], "^[0-9a-fA-F]{64}$"))
    expect("skema: enum auto = AUTO_IDS (termasuk profil_ketat/materi_resmi)",
           sorted(skema["manual_items"]["items"]["properties"]["auto"]["enum"]), sorted(brief_audit.AUTO_IDS))

    # --- CLI end-to-end (exit code + baris laporan) ---
    w = tempfile.mkdtemp(prefix="brief_ketat_test_")
    try:
        def tulis(nama, isi):
            path = os.path.join(w, nama)
            if isinstance(isi, str): open(path, "w", encoding="utf-8").write(isi)
            else: json.dump(isi, open(path, "w", encoding="utf-8"))
            return path

        def cli(B, P, cap, manual=None, qc=None):
            out = os.path.join(w, "audit")
            cmd = [sys.executable, _jalur.S("brief_audit.py"),
                   "--brief", tulis("brief.json", B), "--qc", tulis("qc.json", qc or qc_ok()),
                   "--svc", tulis("svc.json", SVC_OK)] + ([] if cap is None else ["--caption", tulis("caption.txt", cap)]) + [
                   "--production", tulis("production.json", P),
                   "--manual", tulis("manual.json", manual or {}), "--out", out]
            r = subprocess.run(cmd, capture_output=True, text=True)
            rows = {x["id"]: x for x in json.load(open(out + ".json", encoding="utf-8"))["item"]}
            return r.returncode, rows

        rc, rows = cli(brief_ketat(), prod_ok(), CAPTION_OK)
        expect("CLI profil ketat bersih -> rc 0, baris AUTO-profil_ketat/materi_resmi/hashtag PASS",
               (rc, rows["AUTO-profil_ketat"]["hasil"], rows["AUTO-materi_resmi"]["hasil"],
                rows["AUTO-hashtag"]["hasil"]), (0, "PASS", "PASS", "PASS"))

        b = brief_ketat(); b["hook"]["overlay_wajib"] = False
        rc, rows = cli(b, prod_ok(), CAPTION_OK)
        expect("CLI kunci profil salah -> rc 1, AUTO-profil_ketat FAIL",
               (rc, rows["AUTO-profil_ketat"]["hasil"]), (1, "FAIL"))

        rc, rows = cli(brief_ketat(), prod_ok(), "Tonton sampai habis #cloudgirlmovie @merek")
        expect("CLI hashtag substring -> rc 1, AUTO-hashtag FAIL, profil tetap PASS",
               (rc, rows["AUTO-hashtag"]["hasil"], rows["AUTO-profil_ketat"]["hasil"]), (1, "FAIL", "PASS"))

        b = brief_ketat()
        b["manual_items"] = [{"id": "P1", "requirement": "profil ketat", "auto": "profil_ketat"},
                             {"id": "M1", "requirement": "materi resmi saja", "auto": "materi_resmi"}]
        rc, rows = cli(b, prod_ok(), CAPTION_OK)
        expect("CLI manual_items memetakan profil_ketat/materi_resmi -> rc 0, tanpa baris AUTO ganda",
               (rc, rows["P1"]["hasil"], rows["M1"]["hasil"],
                "AUTO-profil_ketat" in rows, "AUTO-materi_resmi" in rows), (0, "PASS", "PASS", False, False))

        b["hook"]["overlay_wajib"] = False
        p = prod_ok(); p["sumber_dipakai"][1].update(nama="musik-luar.mp3", sha256=SHA_D)
        manual = {k: {"result": "PASS", "evidence": "frame 0:02 dilihat 3 dtk", "overrides_auto": "alasan manual cukup panjang sekali", "waiver_by": "user"}
                  for k in ("P1", "M1")}
        rc, rows = cli(b, p, CAPTION_OK, manual)
        expect("CLI override manual tidak bisa menimpa profil_ketat/materi_resmi FAIL -> rc 1",
               (rc, rows["P1"]["hasil"], rows["M1"]["hasil"],
                "tidak bisa ditimpa" in rows["P1"]["bukti"], "tidak bisa ditimpa" in rows["M1"]["bukti"]),
               (1, "FAIL", "FAIL", True, True))

        # T7 review 29 Des: manual PASS tidak menutup cek mesin PENDING (hashtag tanpa caption)
        b = brief_ketat(); b["manual_items"] = [{"id": "H1", "requirement": "hashtag wajib", "auto": "hashtag"}]
        rc, rows = cli(b, prod_ok(), None, {"H1": {"result": "PASS", "evidence": "ada"}})
        expect("T7 manual PASS atas hashtag PENDING -> tetap PENDING rc 2", (rc, rows["H1"]["hasil"]), (2, "PENDING"))
        rc, rows = cli(b, prod_ok(), None, {"H1": {"result": "PASS", "evidence": "caption dicek di layar 12,4 dtk", "overrides_auto": "caption tidak diekspor, dicek visual pemilik", "waiver_by": "user"}})
        expect("T7 manual + overrides_auto beralasan -> H1 PASS (rc 2: tag/cta tetap PENDING tanpa caption)", (rc, rows["H1"]["hasil"]), (2, "PASS"))

        b = brief_ketat()
        for k in ("profil", "materi_resmi"): b.pop(k)
        b["hook"]["overlay_wajib"] = False; b["subtitle"]["cakupan"] = "sebagian"
        b["prohibitions"] = {"audio_tambahan": False, "efek_tambahan": False}
        b["tiktok"]["hashtags_required"] = []
        p = prod_ok(); p.pop("sumber_dipakai")
        qc_dasar = {"durasi": 30.0, "cek": [c for c in qc_ok()["cek"]
                                            if c["id"] in ("durasi", "format", "loudness", "digital_silence",
                                                           "frame_hitam", "kartu_lint", "kanal_lengkap", "kanal_gagal")]}  # T3
        rc, rows = cli(b, p, CAPTION_OK, qc=qc_dasar)
        expect("CLI non-ketat tanpa profil/materi, kanal lengkap -> rc 0, tanpa baris profil/materi",
               (rc, "AUTO-profil_ketat" in rows, "AUTO-materi_resmi" in rows), (0, False, False))
    finally:
        shutil.rmtree(w, ignore_errors=True)

    n_fail = len(FAILS)
    print("\nSEMUA PASS" if not n_fail else f"\n{n_fail} GAGAL: {FAILS}")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())
