#!/usr/bin/env python3
"""Uji logika campaign_hunter dengan fixture lokal, tanpa jaringan."""
import campaign_hunter as ch
CR=[{"id":"a","name":"Podcast Clips","status":"active","private":False,"platforms":["tiktok"],"payoutType":"cpm",
     "payouts":[{"platform":"tiktok","rateCents":200,"minPayoutCents":200,"maxPayoutCents":10000}],
     "budgetCents":100000,"description":"clip podcast","requiresApplication":False,
     "metrics":{"budgetSpentCents":10000,"budgetProgressBps":1000,"totalViews":100000,"approvedSubmissionCount":50}},
    {"id":"a","name":"duplikat","status":"active","platforms":["tiktok"],"payouts":[]},
    {"id":"b","name":"Casino Gambling","status":"active","private":False,"platforms":["tiktok"],"payoutType":"cpm",
     "payouts":[{"platform":"tiktok","rateCents":500,"minPayoutCents":100}],"budgetCents":100000,"description":"casino",
     "metrics":{"budgetSpentCents":0,"totalViews":1000,"approvedSubmissionCount":30}},
    {"id":"c","name":"Budget habis","status":"active","private":False,"platforms":["tiktok"],"payoutType":"cpm",
     "payouts":[{"platform":"tiktok","rateCents":100,"minPayoutCents":100}],"budgetCents":10000,"description":"",
     "metrics":{"budgetSpentCents":9900,"budgetProgressBps":9900,"totalViews":1000,"approvedSubmissionCount":30}}]
CL=[{"id":"d","name":"Music Edit","status":"CAMPAIGN_STATUS_ACTIVE","type":"CAMPAIGN_TYPE_MUSIC","category":"CAMPAIGN_CATEGORY_MUSIC",
     "allowed_platforms":["SOCIAL_MEDIA_PLATFORM_TIKTOK"],"rate_per_one_thousand_views":"1","minimum_views_for_earnings":1000,
     "max_earnings_per_submission":"300","require_sound_usage":True,"is_application_only":True,"minimum_followers":0,
     "guidelines":[{"kind":"DO","content":"use official sound"}],"statistics":{"approved_view_count":50000,"approved_submissions":25}},
    {"id":"e","name":"Ambang tinggi","status":"CAMPAIGN_STATUS_ACTIVE","type":"CAMPAIGN_TYPE_CLIPPING",
     "allowed_platforms":["SOCIAL_MEDIA_PLATFORM_TIKTOK"],"rate_per_one_thousand_views":"2","minimum_views_for_earnings":10000,
     "guidelines":[],"statistics":{"approved_view_count":0,"approved_submissions":0}}]
def main():
    r=ch.hunt(CR,CL,"tiktok",1000,300)
    assert r["total_unik"]==5, r["total_unik"]
    names=[x["nama"] for x in r["shortlist"]]
    assert names[0]=="Podcast Clips" and "Music Edit" in names, names
    top=r["shortlist"][0]; assert top["expected_usd_per_clip"]==4.0 and top["views_to_pay"]==1000, top
    music=[x for x in r["shortlist"] if x["nama"]=="Music Edit"][0]
    assert any("sound resmi" in l for l in music["label"]) and any("keputusan Skipper" in l for l in music["label"]), music
    assert r["gugur"]==3 and r["gugur_per_sebab"], r
    # pagination berhenti saat cursor null / total tercapai, tanpa jaringan
    pages=[{"data":[{"id":"1"}],"pagination":{"nextCursor":"x"}},{"data":[{"id":"2"}],"pagination":{"nextCursor":None}}]
    items,meta,_=ch.fetch_cr(fetch=lambda u:(200,pages.pop(0))); assert len(items)==2 and meta["halaman"]==2
    assert ch.detect_bahasa("Gana dinero creando clips para la campaña de México","[EASY] SPANISH TIKTOK")=="spanyol"
    assert ch.detect_bahasa("Buat klip untuk penonton Indonesia, harus pakai bahasa Indonesia","Klip Indonesia")=="indonesia"
    assert ch.detect_bahasa("xyz qqq","")=="tidak diketahui"
    assert "bahasa_total" in r and "bahasa_lolos" in r
    # diff tracking: baru/hilang/berubah/budget menipis/celah terisi, tanpa jaringan
    import copy
    r2=copy.deepcopy(r)
    r2["semua"]=[h for h in r2["semua"] if h["id"]!="e"]  # e hilang
    for h in r2["semua"]:
        if h["id"]=="a":
            h["cpm_usd"]=2.5; h["sisa_budget_usd"]=450.0; h["approved_count"]=75; h["creator_count"]=30
    r2["semua"].append({**r2["semua"][0],"id":"z","nama":"Baru Spanyol","bahasa_terdeteksi":"spanyol"})
    r2["total_unik"]=len(r2["semua"]); r2["celah_bahasa"]=ch.analisis_celah(r2["semua"])
    d=ch.diff_snapshots(r,r2)
    assert [x["id"] for x in d["baru"]]==["z"] and [x["id"] for x in d["hilang"]]==["e"], d["ringkasan_angka"]
    assert any(x["id"]=="a" and x["delta"]["cpm_usd"]==[2.0,2.5] for x in d["berubah"]), d["berubah"]
    assert [x["id"] for x in d["budget_menipis"]]==["a"], d["budget_menipis"]
    assert any(x["id"]=="a" and x["approved_naik"]==25 for x in d["celah_mulai_terisi"]), d["celah_mulai_terisi"]
    assert any(g["bahasa"]=="spanyol" for g in d["celah_bahasa"])
    md=ch.markdown_tracking(r2,{"tanggal":"2026-12-24"},d,"2026-12-23")
    assert "Tracking: diff vs 2026-12-23" in md and "Baru Spanyol" in md and "Celah bahasa" in md
    assert "baseline" in ch.markdown_tracking(r,{"tanggal":"2026-12-23"},None,None)
    # celah media: platform/format/kategori/durasi
    cm=r["celah_media"]
    assert set(cm)>={"platform","format","kategori","durasi_min"}
    assert any(g["kelompok"]=="tiktok" and g["campaign"]==5 for g in cm["platform"]), cm["platform"]
    assert any(g["kelompok"]=="musik/sound resmi" for g in cm["format"]), cm["format"]
    assert any(g["kelompok"]=="podcast/dialog" for g in cm["format"]), cm["format"]
    r2["celah_media"]=ch.analisis_celah_media(r2["semua"],1000)
    d2=ch.diff_snapshots(r,r2)
    assert "celah_media" in d2 and d2["celah_media"]["platform"]
    md2=ch.markdown_tracking(r2,{"tanggal":"2026-12-24"},d2,"2026-12-23")
    assert "Celah media Platform" in md2 and "Celah media: Format" in md2
    # snapshot earnings + akun: kosong jujur, lalu ledger/akun contoh sementara
    import json, os, tempfile
    e0=ch.earnings_snapshot(None); assert e0["ada_ledger"] is False and e0["total_earnings_usd"]==0
    a0=ch.akun_snapshot(None); assert a0["ada_file"] is False and a0["total_akun"]==0 and "akun.json" in a0["catatan"]
    with tempfile.TemporaryDirectory() as td:
        lp=os.path.join(td,"ledger.json"); ap=os.path.join(td,"akun.json")
        json.dump({"pengaturan":{"earn_days":7,"hold_days":3},"klip":[
          {"id":1,"campaign":"Cloud Girl","platform":"content-rewards","url":"https://www.tiktok.com/@a/video/1","status":"paid","views":10000,"earn_usd":35.0,"approved_at":"2026-01-02T10:00"},
          {"id":2,"campaign":"Cloud Girl","platform":"content-rewards","url":"https://www.youtube.com/shorts/2","status":"approved","views":5000,"earn_usd":12.5,"approved_at":"2026-01-04T10:00"},
          {"id":3,"campaign":"Spanish","platform":"clipster","url":"https://www.instagram.com/reel/3","status":"rejected","views":100,"earn_usd":0.0,"approved_at":None}]},open(lp,"w"))
        json.dump({"akun":[
          {"nama":"@klip.es","media":"tiktok","niche":"film","bahasa":"spanyol","followers":120,"status":"aktif","dibuat":"2026-01-01","catatan":""},
          {"nama":"Klip ES","media":"facebook","niche":"film","bahasa":"spanyol","followers":30,"status":"aktif","dibuat":"2026-01-02","catatan":"Page"}]},open(ap,"w"))
        e1=ch.earnings_snapshot(lp); a1=ch.akun_snapshot(ap)
        assert e1["total_earnings_usd"]==47.5 and e1["cair_usd"]==35.0 and e1["menunggu_cair_usd"]==12.5
        assert {r["nama"]:r["earn_usd"] for r in e1["per_media"]}=={"tiktok":35.0,"youtube":12.5,"instagram":0.0}
        assert e1["jadwal_cair"][0]["jadwal_cair"]=="2026-01-14"
        assert a1["total_akun"]==2 and a1["per_media"]["tiktok"]==1 and a1["per_media"]["facebook"]==1
        assert a1["followers_per_media"]["tiktok"]==120 and "Page per niche" in a1["aturan"]["facebook"]
        de=ch.diff_earnings(e0,e1)
        assert de["total_berubah_usd"]==47.5 and de["cair_baru_usd"]==35.0 and de["submission_baru"]==3
        assert de["approved_baru"]==2 and de["rejected_baru"]==1
        assert de["per_papan"]["content-rewards"]==[0,47.5]
        a2=json.loads(json.dumps(a1)); a2["akun"][0]["followers"]=200; a2["followers_per_media"]["tiktok"]=200
        da=ch.diff_akun(a1,a2)
        assert da["followers_berubah"][0]["followers_berubah"]==80, da
        # diff snapshot utuh memuat earnings+akun, ringkasan memuat bagiannya
        r3=dict(r); r3["earnings"]=e1; r3["akun"]=a1
        r0=dict(r); r0["earnings"]=e0; r0["akun"]=a0
        d3=ch.diff_snapshots(r0,r3)
        assert d3["earnings"]["total_berubah_usd"]==47.5 and d3["akun"]["total"]==[0,2]
        md3=ch.markdown_tracking(r3,{"tanggal":"2026-01-05"},d3,"2026-01-04")
        assert "## Earnings" in md3 and "## Akun" in md3 and "@klip.es" in md3 and "Earnings berubah" in md3
    print("SEMUA PASS")
if __name__=="__main__": main()
