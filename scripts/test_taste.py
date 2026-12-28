#!/usr/bin/env python3
"""test_taste.py — regresi cek editing v0.30.0 (taste_check.py + sambungannya di qc_all/brief_audit). Ikut selftest.py.
Tiap cacat mengubah SATU hal dari kontrol yang lolos: cek yang dituju harus menangkapnya dan cek lain tidak boleh ikut berubah.
Cacat taste -> WARN (qc_all tetap exit 0); cacat larangan brief -> FAIL (exit 1)."""
import copy, json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import _testkit, brief_audit, qc_all, taste_check as T

FONT = _testkit.find_font()
STYLE = {"font": FONT, "size": 40, "title_size": 54, "wrap": 28, "boxborderw": 20, "boxcolor": "black@0.6", "y": "1200", "line_spacing": 8}
KETAT = {"prohibitions": {"audio_tambahan": True, "efek_tambahan": True}}

def proyek():
    """20 dtk: A 0–6, B 6–12,5, fade 0,5 -> C 12–18, end card D 18–20. Sama dengan templates/decision-log.example.json."""
    return {"size": [1080, 1920], "style": dict(STYLE), "end_card": {"from": 18.0},
            "segments": [{"type": "clip", "src": "a.mp4", "src_in": 1, "dur": 6}, {"type": "clip", "src": "a.mp4", "src_in": 20, "dur": 6.5},
                         {"type": "clip", "src": "b.mp4", "src_in": 3, "dur": 6, "transition_in": {"type": "fade", "dur": 0.5}}, {"type": "clip", "src": "b.mp4", "src_in": 50, "dur": 2}],
            "audio": {"items": [{"role": "source", "src": "a.mp4", "src_in": 1, "at": 0, "dur": 6}, {"role": "source", "src": "a.mp4", "src_in": 20, "at": 6, "dur": 6}, {"role": "source", "src": "b.mp4", "src_in": 3, "at": 12, "dur": 6.4}, {"role": "source", "src": "b.mp4", "src_in": 50.4, "at": 18.4, "dur": 1.6}]},   # L-cut 0,4 dtk di 18,0 = klaim templat
            "transkrip_qc": [{"src": "a.mp4", "berkas": ["x.json", "y.json"]}, {"src": "b.mp4", "berkas": ["x.json", "y.json"]}]}
KARTU = [{"id": 1, "kind": "title", "lane": "hook", "text": "SIAPA YANG MEMBUKA KANDANG INI", "lines": ["SIAPA YANG", "MEMBUKA KANDANG INI"], "size": 48, "y": "300", "start": 0.0, "end": 2.5, "spoken": False, "sumber_klaim": "footage a.mp4 1–3 dtk"},
         {"id": 2, "kind": "caption", "text": "kandangnya kosong semua", "start": 0.0, "end": 2.0}, {"id": 3, "kind": "caption", "text": "cari di luar", "start": 7.0, "end": 9.0}]

def run(w, expect, skip):
    if not FONT: return skip("taste v0.13.0", "font tidak ditemukan")
    w = os.path.join(w, "taste"); os.makedirs(w); P = lambda f: os.path.join(w, f)
    def J(nama, x): json.dump(x, open(P(nama), "w", encoding="utf-8"), ensure_ascii=False); return P(nama)
    contoh = json.load(open(os.path.join(HERE, "..", "templates", "decision-log.example.json"), encoding="utf-8")); log0 = {k: v for k, v in contoh.items() if k != "_contoh"}
    kata = lambda *iv: [{"start": iv[0][0], "end": iv[-1][1], "text": "x", "words": [{"w": "kata", "s": s, "e": e} for s, e in iv]}]
    J("x.json", kata((1.2, 1.6), (6.0, 6.8), (20.3, 20.8), (30.0, 30.4))); J("y.json", kata((1.25, 1.6), (6.1, 6.85), (20.3, 20.8), (30.0, 30.4)))
    os.makedirs(os.path.join(w,"work","bukti-beat"),exist_ok=True); open(os.path.join(w,"work","bukti-beat","beat-1.jpg"),"wb").write(b"\xff\xd8\xff")
    def baris(ubah=None, brief=None, **k):
        pj, log, cards = proyek(), copy.deepcopy(log0), copy.deepcopy(KARTU)
        if ubah: ubah(pj, log, cards)
        pj["decision_log"] = log; return {c["id"]: c["status"] for c in T.semua(pj, brief or {}, cards, w, d=20.0, **k)}
    dasar = baris()
    expect("TASTE KONTROL templat decision log + project contoh: semua cek PASS", dasar, {k: "PASS" for k in ("audio_tambahan", "efek_tambahan", "hook_kandidat", "hook_kanal", "sambungan", "bukti_beat", "bridge_judul", "premis_awal", "transisi_end_card", "sebab_akibat", "durasi_cerita", "reaksi_payoff", "jl_cut", "teknik", "log_taste", "kanal_lengkap", "kanal_gagal", "segmen_visual", "area_aman", "sinyal_tunggal", "potong_kata", "peta_sambungan", "lubang_audio", "kata_tumpuk", "napas_sambungan", "perintah_aksi", "ritme_shot", "payoff_utuh", "naskah_produk")})
    def cacat(nama, cid, f, status=None, brief=None):
        if status is None: status = "PENDING" if cid in ("kanal_lengkap", "kanal_gagal") else "WARN"  # review 29 Des T3: empat jalur menahan
        got = baris(f, brief); dasar_b = baris(None, brief)
        expect(f"TASTE cacat | {nama}", {k: v for k, v in got.items() if v != dasar_b.get(k)}, {c: status for c in ([cid] if isinstance(cid, str) else cid)})
    K = lambda log, n: log["hook"]["kandidat"][n]; KEL = lambda l: l["kelengkapan"]
    # 1. hook
    cacat("payoff belum ditulis", ("hook_kandidat","bukti_beat"), lambda p, l, c: l["hook"].pop("payoff"))
    cacat("payoff jatuh di end card", "hook_kandidat", lambda p, l, c: (l["hook"]["payoff"].update(mulai=18.2, selesai=19.5), KEL(l).update(reaksi_payoff={"tidak_berlaku_alasan": "payoff digeser untuk tes ini"})))
    cacat("hanya dua kandidat hook", "hook_kandidat", lambda p, l, c: l["hook"]["kandidat"].pop())
    cacat("kandidat ditolak tanpa alasan", "hook_kandidat", lambda p, l, c: K(l, 1).update(alasan=""))
    cacat("dua kandidat berstatus pilih", "hook_kandidat", lambda p, l, c: K(l, 1).update(putusan="pilih"))
    cacat("memilih skor lebih rendah tanpa alasan_kalah_skor", "hook_kandidat", lambda p, l, c: K(l, 0)["skor"].update(gerak_frame0=0, pertanyaan_spesifik=0, konteks_minimum=0))
    cacat("hook tidak terbaca tanpa suara", "hook_kandidat", lambda p, l, c: K(l, 0)["skor"].update(terbaca_mute=0))
    cacat("potongan mengubah makna dialog", "hook_kandidat", lambda p, l, c: K(l, 0).update(makna_utuh=False))
    cacat("pertanyaan tidak pernah dibayar", "hook_kandidat", lambda p, l, c: l["hook"]["rantai_pertanyaan"][0].update(dibayar=None))
    cacat("overlay log beda dari kartu hook yang dirender", "hook_kandidat", lambda p, l, c: K(l, 0).update(overlay="JUDUL LAIN SAMA SEKALI"))
    # 2–3. cut dan transisi
    S = lambda l, n: l["sambungan"][n]
    cacat("sambungan tidak tercatat", "sambungan", lambda p, l, c: l["sambungan"].pop(0))
    cacat("transisi tanpa uji_tanpa", "sambungan", lambda p, l, c: S(l, 1).pop("uji_tanpa"))
    cacat("arah mata tidak diaudit", "sambungan", lambda p, l, c: S(l, 2).pop("mata_b"))
    cacat("match cut beda pusat 6%", "sambungan", lambda p, l, c: S(l, 0).update(mata_b=[0.58, 0.45]))
    cacat("match cut arah berbalik", "sambungan", lambda p, l, c: S(l, 0).update(arah_b=180))
    cacat("sambungan ragu tanpa kandidat geser", "sambungan", lambda p, l, c: S(l, 0).update(kandidat_frame=[0]))
    cacat("rasio kecepatan 2x", "sambungan", lambda p, l, c: S(l, 0).update(rasio_kecepatan=2.0))
    cacat("lagu dipotong 9 frame dari akhir frasa", "sambungan", lambda p, l, c: S(l, 2).update(lagu=True, frasa_s=17.7))
    expect("TASTE KONTROL lagu dipotong 1 frame dari downbeat; arah 350° vs 0°", baris(lambda p, l, c: (S(l, 2).update(lagu=True, frasa_s=18.03), S(l, 0).update(arah_a=350, arah_b=0)))["sambungan"], "PASS")
    cacat("ujung potongan di tengah kata (2 ASR sepakat)", ("potong_kata", "lubang_audio"),lambda p, l, c: p["audio"]["items"][0].update(dur=5.4))
    expect("TASTE KONTROL ujung di tengah kata hanya menurut 1 ASR", (J("y.json", kata((1.25, 1.6), (6.6, 6.85), (20.3, 20.8), (30.0, 30.4))), baris(lambda p, l, c: p["audio"]["items"][0].update(dur=5.4))["potong_kata"])[1], "PASS")
    # sumber yang bersambung bukan potongan
    p2 = proyek(); p2["segments"][1]["src_in"] = 7; expect("TASTE sumber bersambung tidak dihitung sebagai potongan", [b[0] for b in T.batas_segmen(p2)], [12.0, 18.0])

    # 3c. kelengkapan cerita v0.19.0 (masukan pemilik atas 4 klip Cloud Girl v0.18; semua WARN)
    cacat("bridge ke judul hilang (klip-1 v0.18)", "bridge_judul", lambda p, l, c: KEL(l).pop("bridge_judul"))
    cacat("bridge selesai di dalam end card", "bridge_judul", lambda p, l, c: KEL(l)["bridge_judul"].update(mulai=17.5, selesai=18.5))
    cacat("premis belum terbaca 3 dtk pertama (klip-2 v0.18)", "premis_awal", lambda p, l, c: KEL(l)["premis"].update(terbaca_sampai=4.5))
    cacat("end card bersuara tanpa napas (klip-3 v0.18)", "transisi_end_card", lambda p, l, c: KEL(l)["end_card"].update(napas_dtk=0.0))
    cacat("sambungan tanpa sebab-akibat (klip-4 v0.18)", "sebab_akibat", lambda p, l, c: S(l, 0).pop("sebab_akibat"))
    cacat("durasi tanpa alasan kelengkapan cerita", "durasi_cerita", lambda p, l, c: KEL(l).pop("durasi"))
    cacat("reaksi payoff tidak ditahan", "reaksi_payoff", lambda p, l, c: KEL(l)["reaksi_payoff"].update(selesai=17.7))
    # v0.26.0 §7a.7(e): napas sambungan antar kalimat (klip-4 revisi verdict jeda -0,20 dtk)
    def napas_pj(at_masuk, src_masuk=20.0):
        pj = proyek(); pj["audio"]["items"][1].update(at=at_masuk, src_in=src_masuk, dur=6.0)
        return T.cek_napas_sambungan(pj, w)["status"]
    # kontrol proyek(): kalimat keluar selesai 5,8s, masuk mulai 6,3s -> jeda 0,5 PASS (di daftar kontrol)
    expect("TASTE napas sambungan jeda negatif kalimat bertumpuk WARN (§7a.7(e))", napas_pj(5.5), "WARN")
    expect("TASTE napas sambungan jeda 0,15 dtk tanpa L-cut reaksi WARN (§7a.7(e))", napas_pj(5.7), "WARN")
    # v0.27.0 §7a.7(c) dua arah + (f) ritme shot
    expect("TASTE perintah tanpa eksekusi tercatat WARN (§7a.7(c))", T.cek_perintah_aksi({"rantai_sebab":[{"pemicu":{"kata":"go","mulai":4.2,"selesai":5.4},"subjek":"polisi"}]})["status"], "WARN")
    expect("TASTE perintah dibayar aksi dalam jendela PASS (§7a.7(c))", T.cek_perintah_aksi({"rantai_sebab":[{"pemicu":{"kata":"go","mulai":4.2,"selesai":5.4},"subjek":"polisi","aksi_mulai_dtk":5.7,"aksi_terbaca_dtk":0.8,"bukti_frame":"work/go.jpg"}]})["status"], "PASS")
    expect("TASTE perintah eksekusi telat 8 dtk WARN (§7a.7(c))", T.cek_perintah_aksi({"rantai_sebab":[{"pemicu":{"kata":"go","mulai":4.2,"selesai":5.4},"subjek":"polisi","aksi_mulai_dtk":13.4,"bukti_frame":"work/go.jpg"}]})["status"], "WARN")
    expect("TASTE ritme kilatan 0,05 + shot pendek berurutan WARN (§7a.7(f))", T.cek_ritme_shot({"ritme_shot":{"shot":[{"dari":0,"sampai":0.05},{"dari":0.05,"sampai":0.71,"info_baru":True},{"dari":0.71,"sampai":2.5}]}})["status"], "WARN")
    expect("TASTE ritme shot terbaca PASS (§7a.7(f))", T.cek_ritme_shot({"ritme_shot":{"shot":[{"dari":0,"sampai":1.5},{"dari":1.5,"sampai":3.2}]}})["status"], "PASS")
    # v0.28.0 §7a.7(c) payoff utuh: cakupan sumber beat + bukti_detik + uji mundur (WARN; kontak vonis mata)
    def beat(**kw):
        b={"id":"tangan-pegang-kaki","pelaku":"polisi","aksi":"memegang","sasaran":"kaki Providence","kontak":True,
           "sumber":{"berkas":"a.mp4","dari":2.0,"sampai":3.0},"rentang_final":[1.0,2.0],"bukti_detik":1.5,
           "bukti_strip":"work/bukti-beat/beat-1.jpg","status_uji_mundur":"utuh"}; b.update(kw); return {"inventaris_beat":[b]}
    expect("TASTE payoff utuh cakupan penuh PASS (§7a.7(c))", T.cek_payoff_utuh(beat(), proyek(), w)["status"], "PASS")
    expect("TASTE payoff beat sumber dibuang cakupan 0% WARN (§7a.7(c))", T.cek_payoff_utuh(beat(sumber={"berkas":"a.mp4","dari":61.9,"sampai":62.917}), proyek(), w)["status"], "WARN")
    expect("TASTE payoff bukti_detik di luar rentang WARN (§7a.7(c))", T.cek_payoff_utuh(beat(bukti_detik=12.5), proyek(), w)["status"], "WARN")
    expect("TASTE payoff uji mundur hilang WARN (§7a.7(c))", T.cek_payoff_utuh(beat(status_uji_mundur="hilang"), proyek(), w)["status"], "WARN")
    expect("TASTE payoff beat kontak tanpa strip WARN (§7a.7(c))", T.cek_payoff_utuh(beat(bukti_strip=""), proyek(), w)["status"], "WARN")
    # v0.25.0 §7a.7(b): pita WARN reaksi wajib alasan+bukti emosi selesai
    cacat("reaksi pita WARN tanpa alasan/bukti emosi selesai (§7a.7(b))", "reaksi_payoff",
          lambda p, l, c: (KEL(l)["reaksi_payoff"].pop("alasan"), KEL(l)["reaksi_payoff"].pop("bukti_emosi_selesai")))
    # v0.25.0 §7a.7(c): sebab_akibat templat berulang dihitung kosong
    cacat("sebab_akibat templat berulang antar sambungan (§7a.7(c))", "sebab_akibat",
          lambda p, l, c: [x.update(sebab_akibat=f"karena beat sebelumnya selesai, maka beat berikut terjadi ({x['di']}s)") for x in l["sambungan"]])
    cacat("bridge hanya overlay awal tanpa bukti pencarian beat resmi (ronde-1)", "bridge_judul", lambda p, l, c: KEL(l)["bridge_judul"].update(mulai=0.0, selesai=2.6, bukti_pencarian=""))
    cacat("premis tanpa bukti per butir (ronde-1)", "premis_awal", lambda p, l, c: KEL(l)["premis"].pop("bukti"))
    cacat("sebab-akibat tanpa detik bukti (ronde-1)", "sebab_akibat", lambda p, l, c: S(l, 0).update(sebab_akibat="karena sesuatu, maka adegan berikut"))
    cacat("kartu subtitle melewati end_card.from (ronde-1 klip-4)", "transisi_end_card", lambda p, l, c: c[-1].update(end=18.5))
    expect("TASTE KONTROL bridge/reaksi tidak berlaku beralasan", [baris(lambda p, l, c: KEL(l).update(bridge_judul={"tidak_berlaku_alasan": "bukan campaign film"}, reaksi_payoff={"tidak_berlaku_alasan": "materi tanpa tokoh lain"}))[k] for k in ("bridge_judul", "reaksi_payoff")], ["PASS", "PASS"])
    expect("TASTE J/L-cut tidak dipakai tanpa alasan -> PASS (opsi setara, bukan kewajiban)", baris(lambda p, l, c: l.pop("jl_cut"))["jl_cut"], "PASS")
    cacat("j_cut offset positif (tanda salah; data project L)", ("jl_cut", "peta_sambungan"),lambda p, l, c: l["jl_cut"]["dipakai"][0].update(jenis="j_cut"))
    cacat("L-cut dari berkas lain", "jl_cut", lambda p, l, c: l["jl_cut"]["dipakai"][0].update(sumber_sama=False))
    expect("TASTE J/L-cut dipakai padahal brief melarang -> FAIL; tidak dipakai -> PASS", [baris(f, {"prohibitions": {"jl_cut": True}})["jl_cut"] for f in (None, lambda p, l, c: l.pop("jl_cut"))], ["FAIL", "PASS"])
    cacat("teknik tak dikenal", "teknik", lambda p, l, c: l["teknik"]["dipakai"][0].update(teknik="zoom_punch"))
    cacat("whip pan blur buatan", "teknik", lambda p, l, c: l["teknik"]["dipakai"].append({"teknik": "whip_pan", "di": 6.0, "alasan": "pindah tempat cepat", "sumber_sama": True, "makna_utuh": True}))
    cacat("speed ramp di dialog", "teknik", lambda p, l, c: l["teknik"]["dipakai"].append({"teknik": "speed_ramp", "di": 6.0, "alasan": "aksen gerak lari", "sumber_sama": True, "makna_utuh": True, "di_dialog": True}))
    cacat("freeze frame kelamaan (tanpa segmen freeze di project)", ("teknik", "peta_sambungan"),lambda p, l, c: l["teknik"]["dipakai"].append({"teknik": "freeze_frame", "di": 17.6, "durasi_dtk": 2.0, "alasan": "tahan reaksi", "sumber_sama": True, "makna_utuh": True}))
    expect("TASTE teknik efek dipakai padahal brief melarang efek tambahan -> FAIL", baris(lambda p, l, c: l["teknik"]["dipakai"].append({"teknik": "freeze_frame", "di": 17.6, "durasi_dtk": 0.5, "alasan": "tahan reaksi", "sumber_sama": True, "makna_utuh": True}), {"prohibitions": {"efek_tambahan": True}})["teknik"], "FAIL")
    # v0.23.0: lubang audio, kata bertumpuk, peta sambungan, freeze
    A = lambda p: p["audio"]["items"]
    def fade(p, l, c): A(p)[0].update(fade_out=0.12); A(p)[1].update(fade_in=0.12)
    def overlap(p, l, c): fade(p, l, c); A(p)[0].update(dur=6.167)
    def hening(p, l, c): fade(p, l, c); l["hening"] = [{"dari": 5.8, "sampai": 6.2, "jenis": "teredam", "alasan": "sunyi disengaja untuk tes"}]
    expect("TASTE lubang audio: fade tanpa overlap WARN; overlap pendek PASS; hening terdeklarasi PASS", [baris(f)["lubang_audio"] for f in (fade, overlap, hening)], ["WARN", "PASS", "PASS"])
    expect("TASTE overlap pendek tidak memicu kata bertumpuk", baris(overlap)["kata_tumpuk"], "PASS")
    J("xt.json", kata((7.35, 7.45), (20.3, 20.8))); J("yt.json", kata((7.35, 7.45), (20.3, 20.8)))
    def tumpuk(p, l, c): A(p)[0].update(dur=6.5); p["transkrip_qc"] = [{"src": "a.mp4", "berkas": ["xt.json", "yt.json"]}]
    def tumpuk_tanpa_asr(p, l, c): A(p)[0].update(dur=7); p["transkrip_qc"] = []
    expect("TASTE kata bertumpuk: 2 ASR sepakat WARN; overlap panjang tanpa ASR WARN", [baris(f)["kata_tumpuk"] for f in (tumpuk, tumpuk_tanpa_asr)], ["WARN", "WARN"])
    cacat("offset L-cut di log 0,8 padahal data 0,4", "peta_sambungan", lambda p, l, c: l["jl_cut"]["dipakai"][0].update(offset_dtk=0.8))
    lengkap = dict(alasan="klaim untuk tes", masalah="payoff jauh dari hook", kalah="clean cut", biaya_dtk=0, sumber_sama=True, makna_utuh=True)
    cacat("cold open diklaim tanpa urutan mundur", "peta_sambungan", lambda p, l, c: l["teknik"]["dipakai"].append(dict(lengkap, teknik="cold_open_flashback", di=6.0, kembali_di=12.0)))
    cacat("teknik tanpa masalah/kalah/biaya_dtk", "teknik", lambda p, l, c: l["teknik"]["dipakai"][0].pop("masalah"))
    jl_tk = lambda p, l, c: (l.pop("jl_cut"), l["teknik"]["dipakai"].append(dict(lengkap, teknik="l_cut", di=18.0, offset_dtk=0.4, sumber="b.mp4")))
    expect("TASTE l_cut di blok teknik setara blok jl_cut; brief melarang -> FAIL", [(baris(jl_tk, b)["jl_cut"], baris(jl_tk, b)["teknik"]) for b in ({}, {"prohibitions": {"jl_cut": True}})], [("PASS", "PASS"), ("FAIL", "PASS")])
    def beku_tengah(p, l, c): tanpa = p["segments"]; tanpa[2].pop("transition_in"); tanpa[1]["dur"] = 6; tanpa[1]["type"] = "freeze"
    def beku_end(p, l, c): tanpa = p["segments"]; tanpa[2].pop("transition_in"); tanpa[1]["dur"] = 6; tanpa[3]["type"] = "freeze"
    expect("TASTE brief ketat: segmen freeze FAIL; freeze di end card WARN", [baris(f, KETAT)["efek_tambahan"] for f in (beku_tengah, beku_end)], ["FAIL", "WARN"])
    # v0.23.3 catatan Sonnet ronde-2
    cacat("mata identik semua sambungan templat", "sambungan", lambda p,l,c: [x.update(mata_a=[0.5,0.45],mata_b=[0.5,0.45]) for x in l["sambungan"]])
    cacat("alasan tolak identik templat", "hook_kandidat", lambda p,l,c: [k.update(alasan="alasan templat sama persis") for k in l["hook"]["kandidat"] if k["putusan"]=="tolak"])
    cacat("payoff tanpa bukti_frame", "bukti_beat", lambda p,l,c: l["hook"]["payoff"].pop("bukti_frame"))
    cacat("rantai_sebab kosong tanpa bukti beat", "bukti_beat", lambda p,l,c: l.update(rantai_sebab=[]))
    cacat("selisih audio-gambar 2,38 tanpa label J/L (klip-2 ronde-2)", "peta_sambungan", lambda p,l,c: (p["audio"]["items"][1].update(src_in=22.38,at=6.0,dur=6.0), l.pop("jl_cut",None)))
    # v0.23.4 catatan Sonnet ronde-3: selisih menetap per segmen vs audio dominan
    def selisih_menetap(p,l,c):  # klip-1 ronde-3: gambar src41,6 mulai 14,15, audio 14,85
        p["segments"]=[{"type":"clip","src":"a.mp4","src_in":35.125,"dur":0.85},{"type":"clip","src":"a.mp4","src_in":41.6,"dur":8.6}]
        p["audio"]["items"]=[{"role":"source","src":"a.mp4","src_in":35.125,"at":0,"dur":1.6,"fade_out":0.15},{"role":"source","src":"a.mp4","src_in":41.6,"at":1.55,"dur":8.05,"fade_in":0.15}]
        l["sambungan"]=[dict(l["sambungan"][0], di=0.85, alasan="selisih audio disengaja untuk tes ini", lompatan_alasan="selisih audio disengaja untuk tes ini")]
        l.pop("jl_cut",None); l.pop("inventaris_beat",None)  # project diganti utuh: beat templat tidak berlaku
    cacat("selisih menetap 0,7 per segmen, alasan tidak menghapus (klip-1 ronde-3)", "peta_sambungan", selisih_menetap)
    def selisih_jujur(p,l,c):
        selisih_menetap(p,l,c); l["jl_cut"]={"dipakai":[{"di":0.85,"jenis":"l_cut","offset_dtk":0.7,"rentang":[0.85,9.45],"sumber":"a.mp4","sumber_sama":True,"makna_utuh":True,"tujuan":"tes rentang selisih jujur"}]}
    expect("TASTE selisih menetap dicatat J/L offset+rentang jujur -> PASS", baris(selisih_jujur)["peta_sambungan"], "PASS")
    def lompat_audio(p,l,c):  # klip-3 ronde-3: jump 0,5 di atas audio menerus, alasan memuat kata selisih/audio
        p["segments"]=[{"type":"clip","src":"a.mp4","src_in":11.417,"dur":3.583},{"type":"clip","src":"a.mp4","src_in":15.5,"dur":3.5}]
        p["audio"]["items"]=[{"role":"source","src":"a.mp4","src_in":11.417,"at":0,"dur":7.083}]
        l["sambungan"]=[dict(l["sambungan"][0], di=3.583, alasan="jump buang gambar kosong, selisih audio dicatat di sini")]
        l.pop("jl_cut",None); l.pop("inventaris_beat",None)
    cacat("jump 0,5 audio menerus, kata selisih di alasan tidak membungkam (klip-3 ronde-3)", "peta_sambungan", lompat_audio)
    log_t = lambda skor, alasan: {"hook":{"kandidat":[{"id":"H2","putusan":"tolak","skor_kanal":skor,"alasan":alasan}]},"sambungan":[]}
    sk = {"seen":14,"said":12,"text":10,"selaras":7}
    expect("TASTE templat lintas klip: skor ditolak identik WARN; beda PASS; bukti manual identik WARN",
           [T.cek_templat_lintas(x)["status"] for x in (
               [("k1",log_t(sk,"alasan satu nyata"),None),("k2",log_t(sk,"alasan dua nyata"),None)],
               [("k1",log_t(sk,"alasan satu nyata"),None),("k2",log_t(dict(sk,seen=9),"alasan dua nyata"),None)],
               [("k1",log_t(sk,"alasan satu nyata"),{"A":{"bukti":"paragraf bukti sama persis untuk semua butir"},"B":{"bukti":"paragraf bukti sama persis untuk semua butir"}})])],
           ["WARN","PASS","WARN"])
    expect("TASTE disposisi WARN: tanpa baris WARN, berdisposisi PASS",
           [T.cek_disposisi_warn([{"id":"area_aman","status":"WARN"}], t)["status"] for t in ("tidak ada", "| area_aman | disposisi diterima: overlay 40px, mata cek frame 0 |")],
           ["WARN","PASS"])
    # v0.24.0 skor empat kanal §7a (usul Sonnet disetujui pemilik; semua WARN, tanpa skor total)
    KN = lambda l, n: l["kanal"][n]
    def produk_ok(p,l,c):
        l.update(produk=True, klaim=[{"baris_vo":"up to four looks","kutipan_sumber":"up to four complete looks","status":"PASS","lebih_kuat_dari_sumber":False}],
                 bukti_produk={"segmen":[{"dari":3.0,"sampai":8.0,"jenis":"produk_asli","input_hasil":True,"bukti_frame":"work/bukti-beat/beat-1.jpg","video_sha256":l.get("video_sha256")}],
                               "gaya_visual":{"status":"dinilai_pemilik","frame_contoh":["work/bukti-beat/beat-1.jpg"]},"pengecualian":{}})
    expect("TASTE klip produk baris klaim + bukti asli input->hasil -> PASS", baris(produk_ok)["naskah_produk"], "PASS")
    cacat("produk generatif berlabel saja tanpa bukti asli = veto visual diabaikan", "naskah_produk",
          lambda p,l,c: (produk_ok(p,l,c), l["bukti_produk"].update(segmen=[{"dari":3.0,"sampai":8.0,"jenis":"generatif_berlabel","input_hasil":True}])))
    cacat("klaim lebih kuat dari sumber = veto naskah diabaikan", "naskah_produk",
          lambda p,l,c: (produk_ok(p,l,c), l["klaim"][0].update(lebih_kuat_dari_sumber=True)))
    cacat("gaya visual belum_dinilai = TAHAN", "naskah_produk",
          lambda p,l,c: (produk_ok(p,l,c), l["bukti_produk"]["gaya_visual"].update(status="belum_dinilai")))
    cacat("gaya visual ditolak pemilik tetap ditolak", "naskah_produk",
          lambda p,l,c: (produk_ok(p,l,c), l["bukti_produk"]["gaya_visual"].update(status="ditolak_pemilik")))
    cacat("bukti frame hash render lain TIDAK TERVERIFIKASI", "bukti_beat",
          lambda p,l,c: l["rantai_sebab"][0].update(video_sha256="hash-render-lama"))
    cacat("blok kanal empat kanal hilang", "kanal_lengkap", lambda p, l, c: l.pop("kanal"))
    cacat("kanal audio belum_dinilai bukan lolos", "kanal_lengkap", lambda p, l, c: KN(l, "audio").update(vonis="belum_dinilai"))
    cacat("skor total dilarang, vonis vektor kanal terburuk", "kanal_lengkap", lambda p, l, c: l["kanal"].update(skor_total=78))
    cacat("butir kanal tidak berjumlah skor", "kanal_lengkap", lambda p, l, c: KN(l, "naskah")["butir"].update(premis=10))
    cacat("skor kanal di bawah 60 vonis lolos", "kanal_lengkap", lambda p, l, c: KN(l, "gabungan").update(butir={"gambar_ucapan": 10, "timing": 10, "teks_terbaca": 10, "judul_payoff": 10}, skor=40))
    cacat("visual vonis tanpa bukti frame", "kanal_lengkap", lambda p, l, c: KN(l, "visual").pop("bukti_frame"))
    cacat("kanal tidak_berlaku tanpa alasan", "kanal_lengkap", lambda p, l, c: KN(l, "naskah").update(vonis="tidak_berlaku"))
    expect("TASTE kanal naskah tidak_berlaku beralasan (lirik lagu) -> PASS", baris(lambda p, l, c: KN(l, "naskah").update(vonis="tidak_berlaku", tidak_berlaku_alasan="klip lagu, lirik bukan naskah cerita"))["kanal_lengkap"], "PASS")
    def veto_visual(p, l, c):  # klip-1 ronde-4: 21,9-22,6 subjek hilang/langit polos, skor pas ambang tetap veto
        KN(l, "visual").update(butir={"subjek_terbaca": 15, "ada_peristiwa": 15, "sebab_terlihat": 15, "tanpa_ulangan": 15}, skor=60,
                               segmen_gagal=[{"dari": 21.9, "sampai": 22.6, "alasan": "subjek hilang, lalu langit polos", "bukti_frame": "work/kanal/v-22.0.jpg"}])
    cacat("veto segmen visual 0,7 dtk diabaikan vonis lolos (klip-1 ronde-4)", "kanal_gagal", veto_visual)
    def tahan_visual(p, l, c):
        veto_visual(p, l, c); KN(l, "visual").update(vonis="tahan", veto=True, veto_alasan="segmen 21,9-22,6 tidak menyampaikan apa-apa",
                                                     disposisi="ditahan: ganti gambar saja 21,9-22,6, audio tetap")
    cacat("kanal visual TAHAN berdisposisi = PENDING menahan, vonis klip kanal terburuk", "kanal_gagal", tahan_visual)
    cacat("kanal tahan tanpa disposisi", "kanal_gagal", lambda p, l, c: (tahan_visual(p, l, c), KN(l, "visual").pop("disposisi")))
    expect("TASTE vektor kanal tanpa total; belum dinilai terbaca apa adanya",
           (T.vektor_kanal(log0), T.vektor_kanal({})), ({"naskah": "lolos", "audio": "lolos", "visual": "lolos", "gabungan": "lolos"},
                                                       {"naskah": "belum_dinilai", "audio": "belum_dinilai", "visual": "belum_dinilai", "gabungan": "belum_dinilai"}))
    def sumber_ganda(p, l, c): p["segments"][1].update(src_in=3)   # rentang a.mp4 3-7 tayang lagi di 6-10
    cacat("kandidat sumber ganda belum dilihat penilai", ("segmen_visual", "peta_sambungan"), sumber_ganda)
    def sumber_ganda_dilihat(p, l, c):
        sumber_ganda(p, l, c); KN(l, "visual")["kandidat_dilihat"] = [{"dari": 6.0, "sampai": 10.0, "putusan": "dilihat frame penuh: ulangan disengaja sebagai rima, subjek terbaca", "bukti_frame": "work/kanal/v-8.0.jpg"}]
    expect("TASTE kandidat sumber ganda sudah dilihat + bukti frame -> PASS", baris(sumber_ganda_dilihat)["segmen_visual"], "PASS")
    cacat("shot sangat pendek belum dilihat penilai", ("segmen_visual", "sambungan", "peta_sambungan"), lambda p, l, c: p["segments"].insert(1, {"type": "clip", "src": "a.mp4", "src_in": 30, "dur": 0.3}))
    # korpus tujuh klip (angka/EDL ringkas, tanpa video)
    korpus = json.load(open(os.path.join(HERE, "fixtures", "korpus_tujuh_klip.json"), encoding="utf-8"))["klip"]
    dekat = lambda a, b: len(a) == len(b) and all(abs(x - y) <= 0.002 for x, y in zip(a, b))
    n_cut = n_lubang_cut = 0
    for nama, k in korpus.items():
        pj = {"end_card": {"from": k["end_card"]},
              "segments": [dict({"type": "clip", "src": m + ".mp4", "src_in": s, "dur": d}, **({"mode": "crop", "crop": {"h": h}} if h else {"mode": "blurpad"})) for m, s, d, h in k["seg"]],
              "audio": {"items": [{"role": "source", "src": m + ".mp4", "src_in": s, "at": at, "dur": d, "fade_in": fi, "fade_out": fo} for m, s, at, d, fi, fo in k["audio"]]}}
        h = k["harap"]; lb = T.cek_lubang_audio(pj, {}); pt = T.cek_peta(pj, None, {}); peta = pt["bukti"]["peta"]
        potong = [c["di"] for c in peta if c["potong"]]; n_cut += len(potong); n_lubang_cut += sum(any(abs(t - x) <= 0.002 for x in lb["bukti"]["data"]) for t in potong)
        expect(f"KORPUS {nama}: lubang audio", (dekat(lb["bukti"]["data"], h["lubang"]), sum("menerus" in m for m in lb["bukti"]["temuan"])), (True, h["menerus"]))
        expect(f"KORPUS {nama}: lompatan, bingkai, mundur, offset J/L",
               (dekat([c["di"] for c in peta if (c["lompatan"] or 0) >= T.LOMPATAN_BESAR and not c["end_card"]], h["loncat"]),
                dekat([c["di"] for c in peta if c["bingkai"]], h["bingkai"]), dekat([c["di"] for c in peta if c["mundur"]], h["mundur"]),
                [[c["di"], o] for c in peta for o in c["offsets"]], pt["status"]),
               (True, True, True, h["offset"], "WARN" if h["loncat"] or h["bingkai"] else "PASS"))
    expect("KORPUS total: 22 sambungan gambar, 21 berlubang", (n_cut, n_lubang_cut), (22, 21))
    resmi = {"segments": [{"type": "clip", "src": "a.mp4", "src_in": 0, "dur": 3}, {"type": "clip", "src": "a.mp4", "src_in": 30, "dur": 3}], "audio": {"items": [{"role": "source", "src": "a.mp4", "src_in": 0, "at": 0, "dur": 6}]}}
    # v0.25.0 §7a.7(d): montase audio menerus selisih 27 dtk tanpa catatan = WARN (celah klip-4 ditutup);
    # dengan catatan selisih_sumber rentang+alasan = PASS; label insert saja tanpa rentang tetap WARN.
    expect("KORPUS montase audio menerus selisih besar tanpa catatan: peta WARN (§7a.7(d))", [T.cek_lubang_audio(resmi, {})["status"], T.cek_peta(resmi, None, {})["status"]], ["PASS", "WARN"])
    expect("KORPUS montase selisih besar dicatat selisih_sumber rentang+alasan: PASS",
           T.cek_peta(resmi, {"selisih_sumber": [{"rentang": [3.0, 6.0], "selisih_dtk": 27.0, "alasan": "ucapan menerus milik adegan yang tampak; gambar insert disengaja"}]}, {})["status"], "PASS")
    expect("KORPUS label insert_shot tanpa rentang tidak membungkam selisih besar: WARN",
           T.cek_peta(resmi, {"teknik": {"dipakai": [{"teknik": "insert_shot", "di": 3.0, "alasan": "insert disengaja untuk tes ini"}]}}, {})["status"], "WARN")
    expect("KORPUS insert_shot ber-rentang+alasan menutup segmen: PASS",
           T.cek_peta(resmi, {"teknik": {"dipakai": [{"teknik": "insert_shot", "di": 3.0, "rentang": [3.0, 6.0], "alasan": "insert disengaja, ucapan tetap milik adegan"}]}}, {})["status"], "PASS")
    def ikut(*it): return dict(resmi, audio={"items": [{"role": "source", "src": "a.mp4", "src_in": s, "at": at, "dur": d} for s, at, d in it]})
    expect("KORPUS lompatan 27 dtk, audio ikut gambar: peta tetap WARN", T.cek_peta(ikut((0, 0, 3), (30, 3, 3)), None, {})["status"], "WARN")
    expect("KORPUS lompatan 27 dtk, L-cut 0,4 dtk lalu ikut gambar: peta tetap WARN", T.cek_peta(ikut((0, 0, 3.4), (30.4, 3.4, 2.6)), None, {})["status"], "WARN")
    expect("KORPUS lompatan 27 dtk, J-cut 1 dtk (audio sudah segaris gambar b): peta tetap WARN", T.cek_peta(ikut((0, 0, 2), (29, 2, 4)), None, {})["status"], "WARN")
    # 4. subtitle dan sinyal
    cacat("subtitle di wilayah UI bawah (y=h-280 bawaan)", "area_aman", lambda p, l, c: c[1].update(y="h-280"))
    cacat("teks melewati sisi kanan", "area_aman", lambda p, l, c: c[1].update(text="kalimat kartu yang jelas terlalu lebar sekali", lines=["kalimat kartu yang jelas terlalu lebar sekali"]))
    cacat("overlay mengulang subtitle bersamaan", "sinyal_tunggal", lambda p, l, c: c[1].update(text="siapa yang membuka kandang ini"))
    cacat("dua kata kunci berwarna di satu kartu", "sinyal_tunggal", lambda p, l, c: c[2].update(keywords=["cari", "luar"]))
    # 6. log
    cacat("uji mute belum dijalankan", "log_taste", lambda p, l, c: l["uji_tonton"].pop("mute"))
    cacat("penilai uji internal kosong", "log_taste", lambda p, l, c: l["uji_tonton"].update(penilai=""))
    cacat("kelas bocor tak dikenal", "log_taste", lambda p, l, c: l["bocor"][0].update(kelas="membosankan"))
    cacat("salinan templat belum diisi ulang", "log_taste", lambda p, l, c: l.update(_contoh=True))
    tiga = lambda p, l, c: l.update(pasangan_kontras=[dict(l["pasangan_kontras"][0], ditolak=f"r{i} @ 6 dtk") for i in range(3)])
    pj = proyek(); l3 = copy.deepcopy(log0); tiga(pj, l3, None); expect("TASTE tiga pasangan kontras: hanya DIUSULKAN naik, bukan otomatis", ("DIUSULKAN" in T.cek_log(l3, 18.0)["detail"], "DIUSULKAN" in T.cek_log(log0, 18.0)["detail"]), (True, False))
    # larangan brief: satu-satunya yang boleh FAIL
    musik = lambda p, l, c: p["audio"]["items"].append({"role": "music", "src": "lagu.mp3", "at": 0})
    def tanpa_fade(p, l, c): p["segments"][2].pop("transition_in"); p["segments"][1]["dur"] = 6; S(l, 1).update(jenis="cut")
    B = lambda **k: {"prohibitions": k}
    cacat("musik tambahan, brief melarang", "audio_tambahan", musik, "FAIL", B(audio_tambahan=True))
    cacat("SFX tambahan, brief melarang", "audio_tambahan", lambda p, l, c: p["audio"]["items"].append({"role": "sfx", "src": "whoosh.wav", "at": 6}), "FAIL", B(audio_tambahan=True))
    cacat("musik tambahan, larangan belum dinyatakan", "audio_tambahan", musik)
    asing = lambda p, l, c: p["audio"]["items"].append({"role": "source", "src": "lagu.mp3", "at": 0, "dur": 5})
    expect("TASTE audio asing menyamar role=source -> WARN; terdaftar di berkas_resmi -> PASS", [baris(asing, dict(B(audio_tambahan=True), **x))["audio_tambahan"] for x in ({}, {"footage": {"berkas_resmi": ["lagu.mp3"]}})], ["WARN", "PASS"])
    expect("TASTE brief ketat: fade FAIL, clean cut PASS", [baris(f, KETAT)["efek_tambahan"] for f in (None, tanpa_fade)], ["FAIL", "PASS"])
    expect("TASTE K9 dan tanpa log: tidak ada cek hook/sambungan palsu", [(x["decision_log"], "sambungan" in x) for x in ({c["id"]: c["status"] for c in T.semua(p, {}, [], w, d=20.0)} for p in (dict(proyek(), still_fast=True), proyek()))], [("PASS", False), ("PENDING", False)])
    rusak = {"hook": [], "sambungan": {"a": 1}, "uji_tonton": "x", "bocor": "x", "hening": 3, "pasangan_kontras": [1], "sebelum_sesudah": None, "ab_subtitle": []}
    pj = proyek(); pj["decision_log"] = rusak; expect("TASTE log berbentuk rusak: WARN, bukan crash", {c["status"] for c in T.semua(pj, {}, KARTU, w, d=20.0) if c["id"] in ("hook_kandidat", "sambungan", "bukti_beat", "bridge_judul", "premis_awal", "transisi_end_card", "sebab_akibat", "durasi_cerita", "reaksi_payoff", "log_taste")}, {"WARN"})
    # --- cek pada video
    def buat(nama, vf, af, d=6):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", vf, "-f", "lavfi", "-i", af, "-t", str(d), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", P(nama)], check=True); return P(nama)
    import render
    def bakar(nama, latar, kartu, st):
        dt = ",".join(render.cards_filters({"cards": kartu, "style": st}, w, 6, True)); return buat(nama, f"color=c={latar}:s=1080x1920:r=30:d=6,{dt}", "sine=f=440:r=48000:d=6")
    ks = [{"id": 7, "text": "teks di atas langit", "start": 0.5, "end": 3.0}]; kontras = lambda nama, latar, st: T.cek_kontras(ks, {"size": [1080, 1920], "style": st}, bakar(nama, latar, ks, st), 6.0)["status"]
    expect("TASTE kontras teks putih: latar putih kotak 0,45 WARN; kotak 0,6 PASS; tanpa kotak di latar terang WARN, gelap PASS", (kontras("k1.mp4", "white", dict(STYLE, boxcolor="black@0.45")), kontras("k2.mp4", "white", STYLE), kontras("k3.mp4", "0xC0C0C0", dict(STYLE, box=False)), kontras("k4.mp4", "0x202020", dict(STYLE, box=False))), ("WARN", "PASS", "WARN", "PASS"))
    hpj = {"size": [1080, 1920], "style": STYLE}; hk = [copy.deepcopy(KARTU[0])]
    hp_teks = bakar("hp-teks.mp4", "0x202020", hk, STYLE)
    hp_kosong = buat("hp-kosong.mp4", "color=c=0x202020:s=1080x1920:r=30:d=6", "sine=f=440:r=48000:d=6")
    hp_putih = buat("hp-putih.mp4", "color=c=white:s=1080x1920:r=30:d=6", "sine=f=440:r=48000:d=6")
    open(P("hp-rusak.mp4"), "wb").write(b"bukan video")
    hp = lambda kartu, vid: T.cek_hook_piksel(kartu, hpj, vid)
    expect("TASTE hook piksel frame 0: teks terang ter-render PASS; kosong polos gelap/putih WARN (tidak pernah FAIL)",
           (hp(hk, hp_teks)["status"], hp(hk, hp_kosong)["status"], hp(hk, hp_putih)["status"]), ("PASS", "WARN", "WARN"))
    expect("TASTE hook piksel: fraksi ter-render di dalam ambang [T], kosong gelap 0",
           (T.HOOK_PIKSEL_MIN <= hp(hk, hp_teks)["bukti"]["fraksi"] <= T.HOOK_PIKSEL_MAKS, hp(hk, hp_kosong)["bukti"]["fraksi"]), (True, 0.0))
    expect("TASTE hook piksel tanpa kartu hook / video hilang / video rusak: WARN TIDAK DIPERIKSA",
           [(x["status"], "TIDAK DIPERIKSA" in x["detail"]) for x in (hp([KARTU[1]], hp_teks), hp(hk, P("tidak-ada.mp4")), hp(hk, P("hp-rusak.mp4")))],
           [("WARN", True)] * 3)
    diam = "aevalsrc='0.3*sin(2*PI*440*t)*(lt(t,2)+gt(t,3))':s=48000:d=6"; hv = buat("hening.mp4", "testsrc2=s=320x568:r=30:d=6", diam); hl = lambda *j: {"hening": [{"dari": 1.9, "sampai": 3.1, "jenis": x, "alasan": "napas sebelum benturan"} for x in j]}
    expect("TASTE hening 1 dtk: tanpa jenis WARN; jenis karangan WARN; berjenis PASS; audio penuh PASS", [T.cek_hening(v, l, 6.0)["status"] for v, l in ((hv, None), (hv, hl("estetik")), (hv, hl("sebelum_bunyi_penting")), (P("k1.mp4"), None))], ["WARN", "WARN", "PASS", "PASS"])
    bv = buat("beku.mp4", "testsrc2=s=320x568:r=30:d=2,tpad=stop_mode=clone:stop_duration=4", "sine=f=440:r=48000:d=6"); clip = {"segments": [{"type": "clip", "dur": 6}]}; frz = {"segments": [{"type": "clip", "dur": 2}, {"type": "freeze", "dur": 4}]}
    expect("TASTE gambar beku 4 dtk: WARN; segmen freeze PASS; deklarasi beralasan PASS; gerak penuh PASS", [T.cek_beku(v, p, x, 6.0)["status"] for v, p, x in ((bv, clip, []), (bv, frz, []), (bv, clip, [{"check": "frame_beku", "from": 1.9, "to": 6, "reason": "tahan reaksi sesuai brief"}]), (hv, clip, []))], ["WARN", "PASS", "PASS", "PASS"])
    # waveform: lubang 80 md di 3,0 dtk pada berkas hasil, data project tampak bersih
    dua = {"segments": [{"type": "clip", "dur": 6}], "audio": {"items": [{"role": "source", "src": "a.mp4", "src_in": 0, "at": 0, "dur": 3}, {"role": "source", "src": "a.mp4", "src_in": 9, "at": 3, "dur": 3}]}}
    lv = buat("lubang.mp4", "testsrc2=s=320x568:r=30:d=6", "aevalsrc='0.3*sin(2*PI*440*t)*(lt(t,2.96)+gt(t,3.04))':s=48000:d=6")
    utuh = buat("utuh.mp4", "testsrc2=s=320x568:r=30:d=6", "sine=f=440:r=48000:d=6")
    diam_sah = {"hening": [{"dari": 2.9, "sampai": 3.1, "jenis": "teredam", "alasan": "sunyi disengaja untuk tes"}]}
    expect("TASTE lubang waveform: dip WARN; audio utuh PASS; hening terdeklarasi PASS", [T.cek_lubang_audio(dua, l, v)["status"] for v, l in ((lv, {}), (utuh, {}), (lv, diam_sah))], ["WARN", "PASS", "PASS"])
    # kandidat entropi rendah: bidang polos menerus ditandai mesin, penilai yang memvonis (bukan FAIL)
    polos = buat("polos.mp4", "color=c=0x2e7d6b:s=320x568:r=30:d=6", "sine=f=440:r=48000:d=6")
    pj_polos = {"segments": [{"type": "clip", "src": "a.mp4", "src_in": 0, "dur": 6}]}
    log_polos = copy.deepcopy(log0)
    expect("TASTE segmen_visual entropi: bidang polos 6 dtk kandidat WARN; testsrc2 bergerak PASS; end card dikecualikan",
           [T.cek_segmen_visual(pj_polos, log_polos, v, t)["status"] for v, t in ((polos, 6.0), (hv, 6.0), (polos, 0.0))],
           ["WARN", "PASS", "PASS"])
    log_polos["kanal"]["visual"]["kandidat_dilihat"] = [{"dari": 0.0, "sampai": 6.0, "putusan": "dilihat frame penuh untuk tes entropi", "bukti_frame": "work/kanal/v-3.0.jpg"}]
    expect("TASTE segmen_visual entropi: kandidat sudah dilihat + bukti frame -> PASS",
           T.cek_segmen_visual(pj_polos, log_polos, polos, 6.0)["status"], "PASS")
    # --- alat bantu
    def shot(nama, durs):
        f = "".join(f"color=c={'red' if i % 2 else 'blue'}:s=320x568:r=30:d={x}[c{i}];" for i, x in enumerate(durs)) + "".join(f"[c{i}]" for i in range(len(durs))) + f"concat=n={len(durs)}:v=1:a=0"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f, "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", P(nama)], check=True); return P(nama)
    r1, r2, cepat = shot("r1.mp4", [2, 2, 0.5, 1.5]), shot("r2.mp4", [3, 1, 2]), shot("cepat.mp4", [0.5] * 6); s = T.statistik(r1)
    expect("TASTE ukur: 4 shot, ASL 1,5, median 1,75, 25% < 1 dtk", (s["shot"], s["asl"], s["median"], s["persen_di_bawah_1s"]), (4, 1.5, 1.75, 25.0))
    u = T.ukur([r1, r2], klip=cepat); expect("TASTE ukur: 1 referensi (atau berkas sama dua kali) belum sah; 2 referensi memberi rentang; tidak pernah gerbang", (T.ukur([r1])["kalibrasi"], T.ukur([r1, r1])["kalibrasi"], u["kalibrasi"]["asl"], u["posisi_klip"]["asl"], u["gerbang"]), (None, None, [1.5, 2.0], "di bawah", False))
    ts = T.lembar(r1, P("lembar.jpg"), 12); expect("TASTE contact sheet: 12 frame, ada awal dan sesudah tiap potongan, berkas tertulis", (len(ts), ts[0], all(any(abs(t - x) < 0.05 for t in ts) for x in (2.1, 4.1, 4.6)), os.path.getsize(P("lembar.jpg")) > 1000), (12, 0.0, True, True))
    # audio lebih panjang dari gambar: tiap detik di daftar harus punya frame nyata (dulu label 16, gambar 15)
    pj_a = P("audio-panjang.mp4"); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", r1, "-f", "lavfi", "-i", "sine=f=440:r=48000:d=6.4", "-c:v", "copy", "-c:a", "aac", pj_a], check=True)
    expect("TASTE contact sheet: audio lebih panjang dari gambar -> detik terakhir masih punya frame", (T.durasi(pj_a) > 6.3, T.lembar(pj_a, P("lembar2.jpg"), 12)[-1] < 6.0), (True, True))
    m, a = T.tonton(hv, P("uji")); jenis = lambda f: [x["codec_type"] for x in qc_all.probe(f)["streams"]]; expect("TASTE salinan uji: mute hanya video, audio-only hanya audio", (jenis(m), jenis(a)), (["video"], ["audio"]))
    kt = [(0.0, 0.3, "satu"), (0.35, 0.7, "dua"), (1.1, 1.5, "tiga"), (2.2, 2.6, "empat")]; expect("TASTE penggal A/B: jeda 0,30 -> 3 kartu, 0,60 -> 2 kartu", ([x[2] for x in T.penggal(kt, 0.3)], [x[2] for x in T.penggal(kt, 0.6)]), (["satu dua", "tiga", "empat"], ["satu dua tiga", "empat"]))
    # --- ujung ke ujung lewat qc_all + brief_audit
    vid = _testkit.make_av(P("v.mp4"), dur=20) or P("v.mp4"); pj = proyek(); pj["cards"] = "cards.json"; J("cards.json", {"cards": KARTU}); J("log.json", log0); pj["decision_log"] = "log.json"
    def qc(tag, pj, brief):
        subprocess_out = P(f"qc_{tag}.json"); p = subprocess.run([sys.executable, os.path.join(HERE, "qc_all.py"), "--video", vid, "--project", J(f"p_{tag}.json", pj), "--brief", J(f"b_{tag}.json", dict(_testkit.mini_brief(), **brief)), "--cards", P("cards.json"), "--tol-lufs", "40", "--tp-max", "0", "--out", subprocess_out], capture_output=True, text=True)
        return p.returncode, {c["id"]: c["status"] for c in json.load(open(subprocess_out, encoding="utf-8"))["cek"]}
    pj_buruk = copy.deepcopy(pj); pj_buruk["decision_log"] = "tidak-ada.json"; pj_musik = copy.deepcopy(pj); musik(pj_musik, None, None)
    with ThreadPoolExecutor(3) as ex:   # tiga qc_all mandiri, berkas keluaran terpisah
        a, b, c = [f.result() for f in (ex.submit(qc, "baik", pj, {}), ex.submit(qc, "taste", pj_buruk, {}), ex.submit(qc, "musik", pj_musik, dict(B(audio_tambahan=True), manual_items=[{"id": "B2", "requirement": "tanpa musik/SFX/VO tambahan", "auto": "audio_tambahan"}])))]
    expect("TASTE qc_all: log lengkap -> PASS, exit 0", (a[0], a[1]["hook_kandidat"], a[1]["sambungan"], a[1]["bridge_judul"], a[1]["sebab_akibat"], a[1]["log_taste"], a[1]["frame_beku"]), (0, "PASS", "PASS", "PASS", "PASS", "PASS", "PASS"))
    expect("TASTE qc_all: hook_piksel ikut dilaporkan (WARN/PASS saja, tidak mengubah kode keluar)", ("hook_piksel" in a[1], a[1].get("hook_piksel") in ("PASS", "WARN")), (True, True))
    expect("TASTE qc_all: decision log hilang -> PENDING, exit 2 (T3)", (b[0], b[1]["decision_log"]), (2, "PENDING"))
    expect("TASTE qc_all: musik terlarang -> FAIL, exit 1", (c[0], c[1]["audio_tambahan"]), (1, "FAIL"))
    au = lambda tag: (subprocess.run([sys.executable, os.path.join(HERE, "brief_audit.py"), "--brief", P(f"b_{tag}.json"), "--qc", P(f"qc_{tag}.json"), "--out", P("au_" + tag)], capture_output=True), {r["id"]: r["hasil"] for r in json.load(open(P(f"au_{tag}.json"), encoding="utf-8"))["item"]})[1]
    expect("TASTE brief_audit: butir larangan musik FAIL; kanal_lengkap/gagal tampil PASS di audit baik (T3)", (au("musik")["B2"], au("baik").get("AUTO-kanal_lengkap"), au("baik").get("AUTO-kanal_gagal")), ("FAIL", "PASS", "PASS"))
    try: import jsonschema
    except ImportError: return skip("TASTE skema brief", "jsonschema tidak terpasang")
    sk = json.load(open(os.path.join(HERE, "..", "templates", "brief.schema.json"), encoding="utf-8")); sah = lambda x: not list(jsonschema.Draft202012Validator(sk).iter_errors(dict(_testkit.mini_brief(), **x)))
    expect("TASTE skema brief: kunci baru sah, tipe salah ditolak", (sah(dict(KETAT, area_aman="tiktok", footage={"berkas_resmi": ["a.mp3"]})), sah({"prohibitions": {"audio_tambahan": "ya"}})), (True, False))

def main():
    res, lewat = [], []
    def expect(name, got, want): res.append(got == want); print(("OK    " if got == want else "SALAH ") + name + ("" if got == want else f": hasil={got} diharapkan={want}"))
    def skip(name, why): lewat.append(name); print(f"LEWAT {name}: {why}")
    with tempfile.TemporaryDirectory(prefix="taste_") as w: run(w, expect, skip)
    print(f"\n{sum(res)}/{len(res)} sesuai" + (f" · LEWAT: {lewat}" if lewat else "")); sys.exit(0 if res and all(res) else 1)

if __name__ == "__main__": main()
