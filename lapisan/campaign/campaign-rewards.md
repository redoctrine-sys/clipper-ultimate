# Lapisan campaign berbayar (campaign rewards) — [T] belum divalidasi produksi kita

Hierarki: perintah pemilik > gerbang mesin > brief tertulis > dokumen; brief tidak pernah mengalahkan izin/rate limit/stop-on-warning/owner-skip Meta.

> Ditambah v0.12.0 (20 Des 2026) atas perintah Skipper: lapisan bisnis/operasi
> disadur dari skill `clipping-rewards` v1.1.0 (zip yang Skipper kirim 13 Des 2026,
> audit di hari yang sama) dan **ditulis ulang** dalam tata kelola clipper-ultimate.
> Yang diambil hanya metodenya; memori operasional pemilik asli (nama channel/akun,
> cron, dashboard, aturan bertanggal) TIDAK disalin. Status seluruh lapisan ini
> **[T]**: campaign pertama sudah di-join 26 Des 2026 dan klip pertama
> diposting+disubmit 27 Des 2026, lalu submission dihapus pemilik sore itu juga (klip yang sama tidak bisa disubmit ulang; earnings $0) — lapisan
> ini belum terbukti cair; angka platform di bawah catatan sumber Nov–Des 2026,
> **wajib diverifikasi ulang di halaman platform pada hari dipakai**.
>
> **v0.12.2 (21 Des 2026):** ditambah tujuh fakta operasional dari review sintesis
> (§1, §2, §3, §5, §6, §8a, §9 — semuanya **[T]**, ditulis ulang dengan kata kita,
> bukan lock dan bukan klaim validasi) + tiga script lokal (§11). (Catatan historis 21 Des; campaign pertama jalan 26–27 Des 2026, lihat pembaruan di atas.)

Clipper-ultimate adalah lapisan **produksi + QC** (K1–K9, gate, G-HUMAN).
Dokumen ini lapisan **bisnisnya**: campaign mana yang layak dikerjakan, berapa
perkiraan bayarannya, aturan campaign sebagai gerbang keras, dan apa yang terjadi
sesudah klip tayang (submit + catat earnings). Produksi klipnya sendiri tetap
pipeline S0–S13 dan resep K1–K8 yang sudah ada — dokumen ini tidak menggantinya.

## 0. Batas tata kelola kita (menang atas semua aturan sumber)

Angka berlaku (kanonik: campaign-hunter.md §2.2-§2.3, §3.8; playbook §2 langkah-0):
sisa budget terbukti min $150 (tak diketahui wajib dicek di halaman campaign
asli sebelum rekomendasi, berlabel saja tidak masuk), views-to-pay maks 2.000, EV median views 1.000 terpisah,
bobot YouTube 1,5x/TikTok 1x/Meta 0 diskip, rekomendasi 60 YouTube + 60 TikTok
terpisah, posting maks 5/hari per platform + jeda min 30 menit + maks 2/jam +
stop-on-warning, izin pemilik per batch+platform (default TAHAN), brief lengkap
+ checklist per platform sebelum produksi, QC 4 kanal belum_dinilai = TAHAN.

Aturan sumber yang bertabrakan dengan daftar ini **tidak berlaku**, walau tertulis
di skill asal:

1. **Tidak ada posting/submit otonom.** Posting dan submit hanya sesudah
   persetujuan eksplisit Skipper per batch/campaign (G-HUMAN lock #11 tetap
   berlaku untuk tiap klip). "No approval gate" milik sumber ditolak.
2. **Tidak menyimpan API key/kredensial dari chat**, tidak menulisnya ke `.env`
   atau file mana pun. Kredensial hanya lewat Secure Vault/connector aman; login agen Google dulu baru vault (lock #12, #13).
3. **Tidak membuat akun/channel diam-diam**, tidak menghubungkan akun ke platform
   tanpa perintah Skipper. Login papan/akun dikerjakan agen atas perintah pemilik, Continue with Google dulu, vault/email-password hanya bila Google tidak ada/gagal, kelola akun tanpa konfirmasi berulang (lock #13); OTP telepon, CAPTCHA tak terlewati, dokumen identitas, persetujuan payout tetap tangan pemilik.
4. Campaign yang mensyaratkan **aksi Skipper** — link di bio, join Discord/
   Telegram/komunitas, toggle di studio platform, channel khusus/baru, verifikasi
   channel, aplikasi/interview, facecam/suara sendiri/rekam pakai HP (UGC klasik) —
   ditandai **"butuh keputusan Skipper"** di shortlist, bukan dijalankan dan bukan
   ditolak diam-diam. Faceless UGC (slideshow, footage/b-roll dari brand, repost
   UGC brand, explainer VO AI) boleh masuk shortlist dengan labelnya.
5. Tidak ada botting/naikkan views, tidak ada klip yang sama diposting di dua
   channel untuk campaign yang sama, tidak memalsukan hasil/earnings untuk
   campaign apa pun.
6. Angka kuota/stok di §7 adalah **pola**, bukan kewajiban. Volume mengikuti
   keputusan Skipper dan kapasitas produksi nyata.

## 1. Peta platform campaign

Catatan sumber (Nov–Des 2026) — verifikasi ulang sebelum dipakai; rate, fee,
minimum payout, dan dukungan payout Indonesia bisa berubah.

| Platform | Peran | Catatan sumber |
|---|---|---|
| **Whop Content Rewards** (contentrewards.com) | Papan utama, volume terbesar | campaign aktif berubah harian (snapshot historis 806 pada 23 Des 2026, bukan angka kini); median clipping murni **$1,00–1,10/1k** (playbook 127 sumber; angka $1,25 lama tanpa universum dinyatakan, jangan dipakai); fee clipper belum tuntas 10% lawan laporan 7% [T] — EV memakai 10% sampai terverifikasi di halaman papan hari dipakai; payout dari ±$1 sesudah masa earn + hold |
| **Clipster** (clipster.com) | Papan kedua | snapshot historis 117 campaign pada 23 Des 2026 (berubah harian), sebagian menerima YouTube; median ±$1/1k; fee ±5% saat withdraw; minimum payout ±$50; ada transfer bank IDR (menurut sumber — verifikasi). Batas submit harian dihitung **per akun yang terhubung** dalam jendela bergulir 24 jam; submit berstatus *Eligible* yang dihapus membebaskan jatah itu [T]. Sekitar dua pertiga campaign berupa musik (butuh sound resmi) dan campaign ber-logo tampaknya semuanya gambling/CS2 → praktis tersaring §3 butir 5 [T]. Syarat minimum followers dan wilayah ada di `geo_rules`/field minimum followers — baca sebelum menghubungkan akun |
| **Vyro** | Papan kedua Inggris | Median floor ±5.000 views/post (bukan minimum semua campaign; floor spesifik brief yang berlaku) — akun kecil hampir tidak pernah cair; payout lewat Whop |
| **Whop Bounties** | Bayaran tetap per klip diterima | Listing sangat berisik (±97% noise menurut sumber): saring lokal: status open, slot tersisa > 0, negara yang diizinkan. Peluang disetujui terlihat di halaman post (contoh sumber: penerima hanya puluhan berbanding penolakan ribuan) dan sebagian besar bounty menuntut bukti livestream — cek kedua hal itu sebelum menaruh waktu produksi [T] |
| **Papan Indonesia**: konten.com, TernakKlip, Lynk | Campaign lokal | konten.com sudah jadi jalur produksi kita (brief → K1/K2/K7, submit ≤24 jam, `templates/posting-checklist.md`); papan lain belum teruji di sini [T] |

Prinsip memilih papan: mulai dari yang volumenya besar dan ambang bayarnya
rendah (Content Rewards + Clipster), bukan yang CPM-nya paling tinggi di kertas.
CPM tinggi dengan ambang views yang tidak tercapai = bayaran nol.

## 2. Discovery campaign (publik, tanpa login)

Endpoint publik dari sumber — **tandai perlu verifikasi ulang saat dipakai**
(endpoint bisa berubah/ditutup; jangan mengarang penggantinya bila gagal, laporkan):

- **Content Rewards — daftar:** `GET https://contentrewards.com/api/campaign/campaigns/discover?collapseGroups=false&limit=50&view=summary[&cursor=<pagination.nextCursor>]`
  — ikuti `nextCursor` sampai null (±14 halaman); respons memuat duplikat, dedupe
  per `id`. Field berguna: `platforms`, `payouts[{platform, rateCents,
  minPayoutCents, maxPayoutCents}]` (ambil entri platform tujuan; entri `perPost`
  bisa tanpa `rateCents` — baca dengan `.get()`), sisa budget =
  `budgetCents - metrics.budgetSpentCents`, `requiresApplication`, `payoutType`
  (`cpm`/`perPost`/`pool`), `description`, metrik `totalViews` +
  `approvedSubmissionCount`; juga `budgetProgressBps` (persentase budget terpakai
  dalam basis poin — lihat §6) dan `configuration.requirement.preApproval` (campaign
  draft-first — lihat §5/§6) bila ada [T]. Detail: `GET /api/campaign/campaigns/<id>` (model
  payout + fee, **bukan** teks brief). Halaman campaign:
  `https://contentrewards.com/c/campaigns/<id>`.
- **Clipster — daftar publik:** `GET https://api.clipster.com/campaigns/public?page=N&limit=50`
  (tanpa auth; field `allowed_platforms`, `rate_per_one_thousand_views`,
  `minimum_views_for_earnings`, `minimum_followers`, batas submit/hari per akun,
  `geo_rules`, `is_application_only`, `guidelines`). Detail:
  `GET https://api.clipster.com/campaigns/<id>` (brief/tautan footage ada di teks
  guideline). Menurut sumber mayoritas campaign Clipster adalah musik (butuh
  sound resmi) dan banyak yang gambling/skins — saring keluar.
- **Vyro:** tidak ada API publik menurut sumber; data campaign tertanam di halaman
  `https://vyro.com/campaigns`. Perlakukan sebagai cek manual.
- Fetch dengan Python `urllib` + User-Agent browser; jangan loop fetch panjang
  lewat eksekusi browser (timeout).

Discovery hanya membaca data publik. Join campaign, menghubungkan akun, dan
submit adalah tindakan akun = butuh persetujuan Skipper (§0).

## 3. Saring shortlist (urutan tetap)

1. Status aktif, platform tujuan diterima campaign, tidak private.
2. Sisa budget cukup berarti (sumber memakai ambang ±$300–500; sesuaikan dan
   catat ambangnya — jangan ambil campaign yang budgetnya hampir habis).
3. Jenisnya clipping atau faceless UGC. UGC wajah/suara sendiri → label
   "butuh keputusan Skipper" (§0.4), bukan shortlist biasa.
4. Niche + bahasa cocok dengan channel tujuan; campaign khusus wilayah/bahasa
   lain tidak dipaksakan ke channel yang penontonnya beda.
5. Bukan gambling/adult/propaganda; campaign musik yang mewajibkan sound resmi
   ditandai khusus (sound tidak bisa ditempel lewat API/Buffer menurut sumber,
   dan lagu komersial berisiko Content ID — lock #38–#44 tetap menang).
6. `requiresApplication` / aplikasi / interview → label "butuh keputusan Skipper".
   Tambahan v0.12.2 [T]: di Content Rewards jatah submission yang **belum disetujui**
   dibatasi per kelompok campaign (lihat §6, "batas pending-clip"). Tuasnya bukan
   mengejar volume: pilih campaign dengan ambang views minimum rendah dan organisasi
   brand yang terverifikasi, supaya klip cepat berpindah dari pending ke keputusan.
7. Baru sesudah lolos 1–6: urutkan dengan §4.

## 4. Ranking: expected $/clip + views-to-pay gate (wajib)

Dua angka ini yang menentukan campaign layak atau tidak — bukan CPM sendirian.
Pelajaran sumber: klip awal mereka rata-rata puluhan views dan ambang bayar
per klip tidak pernah tercapai; yang mengubah hasil adalah memilih campaign
berdasarkan dua angka ini.

- **Expected value kanonik** = rumus EV bersih `lapisan/hunter/payout-papan.md`/`scripts/campaign/papan.py`: bruto × lewat floor × approval × geo × budget × (1 − fee) × (1 − relay). Rumus tanpa geo/relay di dokumen lama adalah bentuk dasar historis, bukan yang dipakai ranking. Approval pemula bisa 2–4%; jangan pakai rata-rata klip approved sebagai janji.
- **Gross conditional $/approved clip** (rumus lama, BUKAN expected value) =
  (rata-rata views klip yang **disetujui** ÷ 1.000) × CPM — bruto, kondisional
  bila sudah approved, sebelum fee/cap/geo.
  Rata-rata views disetujui = `metrics.totalViews / approvedSubmissionCount`
  (yang benar-benar didapat clipper lain, bukan janji brand). Sampel kecil
  (approved < ±20) ditandai tidak andal.
- **Views-to-pay** = `min_payout ÷ CPM × 1.000` — views minimum supaya satu klip
  mulai dibayar. **Gate:** views-to-pay harus ≤ views realistis kita per klip
  (pakai persentil atas riwayat channel tujuan, mis. p75; channel baru tanpa
  riwayat = pakai angka konservatif dan nyatakan asumsinya). Campaign ambang
  ±1.000 views yang realistis cair; ambang ±10.000 views untuk akun kecil =
  kerja gratis, tolak walau CPM-nya tinggi.
- Sinyal pendukung: budget terpakai < ±80% (80–98% = peringatan EV keras, ≥98% berhenti; nilai bersama sisa absolut + burn rate + waktu review), approved per creator tinggi (brand
  royal menyetujui), rata-rata views disetujui rendah (brand menyetujui klip
  views kecil seperti kita), sumber materi bisa diperbarui (kreator/podcast/stream
  yang terus posting) lebih baik daripada satu film/trailer sekali pakai.
- Shortlist yang diserahkan ke Skipper memuat per campaign: platform, niche,
  CPM, min payout, views-to-pay, expected $/clip, sisa budget, label aksi-user
  bila ada. Keputusan mengambil campaign = Skipper.

## 5. Campaign rules = hard gate ter-encode

Klip yang melanggar brief tidak dibayar — jadi aturan campaign dibaca **seluruhnya
sebelum memilih momen**, lalu ditulis dalam bentuk yang bisa dicek mesin.
Ini memperluas G-BRIEF (S0), bukan menggantikannya:

1. Baca brief utuh: fokus/narasi, elemen wajib (logo, produk tampil, tokoh
   ditonjolkan), CTA, daftar boleh/larang, durasi min–maks, batas hook
   (% durasi atau detik), hashtag wajib, @mention per platform, sumber yang
   diizinkan, kuota per clipper, status/budget/deadline, larangan AI voice/TTS.
2. Encode ke `campaign-rules.json` per campaign (templat:
   `templates/campaign-rules.example.json`): `dur_min_s`, `dur_max_s`,
   `text_must` (wajib di judul+caption), `text_must_case_sensitive`, `text_banned`,
   `spec_must` (watermark/logo/end card/CTA), `submit_mode`, `max_per_day`,
   `platforms`, dan `manual` = butir yang hanya bisa diverifikasi manusia.
3. **Campaign tanpa berkas aturan ter-encode = ditahan**, tidak diproduksi.
   Aturan berubah di tengah jalan → perbarui berkasnya, lalu cek ulang semua klip
   campaign itu yang belum tayang.
4. Caption beda per platform: mention/hashtag mengikuti platform tujuan; jangan
   hardcode satu handle untuk semua. Teks "caption wajib" di brief sering berupa
   instruksi ("sesuai narasi"), bukan teks literal — baca, jangan tempel buta.
5. Butir `manual` diverifikasi sungguhan (baca caption final, lihat frame)
   sebelum di-ack di data klip — **tidak pernah ack buta**. Ack tanpa verifikasi
   = cacat proses, sama kelasnya dengan melewati G-HUMAN.
6. Aturan narasi dinilai dari **audio**: angka/nama yang hanya ada di judul hook
   pernah ditolak reviewer sumber. Yang wajib disebut harus benar-benar terucap
   (selaras lock #5: teks kartu = kata yang diucapkan).
7. **Belajar dari penolakan:** tiap penolakan dicatat (kode alasan, teks alasan,
   deadline banding bila ada) dan diubah jadi aturan ter-encode
   (`must_spoken` = pola kata yang dicek ke ucapan nyata, `must_text` = judul+
   caption) sebelum klip berikutnya dari campaign itu dibuat. Tulis pola sebagai
   kata polos di JSON; escape regex yang rusak diam-diam adalah kegagalan nyata
   di sumber.
8. **Draft-first [T].** Sebagian campaign meminta klip disetujui sebagai draft
   sebelum dipublikasikan. Tandanya ada di data publik campaign
   (`configuration.requirement.preApproval`). `submit_mode` mengikuti data API itu,
   **bukan** tebakan dari teks brief. Submit live untuk klip yang drafnya sudah
   disetujui butuh `submissionDraftId`; tanpa itu submit live bisa ditolak. Catat
   id draf di log klip. Klip draft-first tidak diposting publik dulu "supaya cepat".

## 6. Pre-upload check fail-closed

Sebelum klip campaign dinyatakan siap posting, cek terakhir bersifat
**fail-closed**: satu butir gagal/tidak diketahui = klip **ditahan**, bukan
diteruskan dengan catatan. Yang dicek, di atas G-AUTO + G-HUMAN + brief_audit
yang sudah ada:

- campaign masih aktif, budget belum habis, deadline belum lewat; deadline/budget **tidak diketahui = ditahan** (keputusan pemilik 29 Des 2026), sedangkan **memang tidak ada** dinyatakan eksplisit di berkas aturan (`deadline: "tanpa deadline"` + `bukti_tanpa_deadline`, `sisa_budget_usd`/`budget_terpakai_persen: "tanpa batas"` + `bukti_tanpa_batas_budget`, bukti = kutipan/lokasi di halaman campaign); persen terpakai kosong juga ditahan — hitung dari sisa+total budget bila papan menampilkan keduanya;
- platform tujuan diterima campaign dan akun tujuan memang yang direncanakan;
- durasi, teks wajib/terlarang, spec (logo/watermark/end card) sesuai
  `campaign-rules.json`; semua butir `manual` sudah di-ack terverifikasi;
- kuota submit hari itu (per akun, per campaign) belum terlampaui;
- **batas pending-clip** kelompok campaign belum tercapai [T]: di Content Rewards,
  submission yang belum disetujui — pending, ditolak, bahkan yang sudah dihapus —
  semuanya ikut dihitung; menghapus **tidak** membebaskan jatah. Tanda batas tercapai:
  tombol "Clip limit reached" menggantikan "Submit clip", atau HTTP 409 saat submit.
  Angka batasnya tidak kita tetapkan (baca di platform, simpan lewat
  `campaign_tracker.py pending --cap`); batas tak diketahui = anggap penuh;
- campaign hampir tutup: `budgetProgressBps` ≥ 9800 (≥98% budget) = tahan, jangan
  produksi klip baru untuknya; cek ulang status lewat data publik sebelum upload [T];
- file yang akan diunggah = file final yang disetujui G-HUMAN (nama + sha256).

Perintah pra-upload lengkap (satu perintah yang sama di SKILL.md §8 dan pintu `lapisan/campaign`; tambah `--draft-id <id>` bila campaign draft-first/pre_approval):

```bash
python3 scripts/campaign/posting_gate.py --gerbang gerbang-posting-<platform>.json --video final.mp4 --caption caption_<platform>.txt --platform <platform> --qc qc_report.json --rules campaign-rules.json
python3 scripts/campaign/campaign_rules_check.py --rules campaign-rules.json --video final.mp4 --title "..." --caption caption_<platform>.txt --platform <platform> --transcript work/transcript.json --hook-s <dtk> --ack ack.json --qc qc_report.json --brief-audit brief_audit.json --gerbang gerbang-posting-<platform>.json --ledger ledger.json --grup <grup>
```

Flag pengecualian (`--tanpa-qc`/`--tanpa-brief-audit`/`--geo-risiko-diterima`) bukan jalan pintas: hanya berlaku bila berkas aturan `boleh_pengecualian: true` dan alasan `<Nama> YYYY-MM-DD: <alasan>` ≥20 karakter (N1).

Hasil cek dicatat per klip (lolos/ditahan + alasan). Klip ditahan tidak
diposting "sambil menunggu" — perbaiki atau batalkan, lalu cek ulang dari awal.

## 7. Multi-channel per klaster niche + pola kuota/stok

Model sumber: satu channel per klaster penonton (mis. podcast/bisnis, gaming,
health/lifestyle, streamer/viral), berhenti di **±4 channel**. Ini model
sumber; jumlah dan susunan akun kita mengikuti tabel aktif di
`setup-akun-clipper.md` (tabel itu yang menang). Alasan model sumber:

1. **Niche tidak dicampur** — campaign beda dunia dalam satu channel menjatuhkan
   retention, padahal bayaran dihitung dari views.
2. **Kuota upload per akun** — volume clipping dibatasi per channel; channel
   tambahan menaikkan volume total.
3. **Batas submit per akun** — di platform seperti Clipster batas submit harian
   campaign dihitung per akun terhubung; channel niche-cocok tambahan
   melipatgandakan jatah.
4. **Isolasi strike** — akun terpisah per channel, satu kena strike yang lain
   tidak ikut tumbang. Risiko nyata: materinya klip milik orang lain.

Di atas ±4, channel mulai berebut campaign yang sama dan risiko terdeteksi
jaringan spam naik. **Membuat/menghubungkan channel tetap keputusan Skipper**
(§0.3) — bagian ini pola perencanaan, bukan izin eksekusi. Klip yang sama tidak
pernah diposting di dua channel; satu postingan disubmit ke satu campaign saja.

Pola kuota/stok sumber lama (BUKAN rekomendasi; playbook v0.12.4: pita efisien
TikTok 2–5/minggu, Instagram 3–5/minggu; ritme campaign 1–3 klip/hari hanya
tiket lotere p90 selama budget race dan approval tidak jatuh): operator sumber
menjaga stok 12–18 video dan upload 6/hari — contoh operator lama, jangan
dijadikan target permanen. **Operasi sekarang: maks 5 post/hari per platform, total maks 10/hari
(YouTube 5 + TikTok 5) `lapisan/hunter/campaign-hunter.md` §3.8 butir 10
(keputusan Skipper 30 Des 2026 malam; tanpa ramp umur akun, jeda min 30 menit + maks 2/jam akun+platform sama +
stop-on-warning + skip Meta tetap) mengalahkan pita efisien 2–5/minggu di atas.** Waktu posting diacak wajar. Original dicampur supaya channel tidak murni klip orang dan views
original ikut mengangkat akun. Angka final = keputusan Skipper per operasi.

## 8. Retention-first untuk klip campaign

Bayaran mengikuti views, views mengikuti ditonton sampai habis. Untuk klip
campaign, di atas doktrin hook kita (lock #34–#37, `references/naskah-hook.md`):

- Hook/judul membuka pertanyaan yang hanya dijawab di akhir; payoff tidak
  dibocorkan di judul. Payoff diletakkan di 3–5 detik terakhir, klip berhenti
  tepat di punchline — tanpa ekor basa-basi/outro. Yang wajib menang atas
  pola ini: end card (lock #7/#27), CTA brief (lock #37), dan tahan reaksi
  payoff (`references/editing-hook-cut-transisi.md` §3c.6).
- Nol dead air: buang filler dan segmen yang tidak menaikkan taruhan; jeda
  > ±0,3 dtk dibuang KECUALI tahan reaksi (lama tahan: editing
  §7a.7(b); rentang uji 0,5–1,5 dtk, `references/taste-sambungan-qc.md` §2.5) dan lock
  yang berlaku — hierarki: lock + brief > playbook > pola sumber. Durasi
  mengikuti brief; patokan playbook momen tunggal lengkap terpendek 15–34 dtk,
  lebih panjang hanya bila brief/retention graph membuktikan (pola lama
  30–60 dtk bukan patokan). Kelengkapan cerita menang atas condong pendek
  (editing §3c.5).
- Akhir yang mengalir balik ke awal (loop) bila materi memungkinkan.
- QA sebelum antre: uji internal agen/pemilik (tidak ada uji tonton dingin,
  orang asing, atau uji buta) — cari detik yang tidak menaikkan taruhan atau
  tidak membawa informasi baru; ada = potong.

## 8a. Bukti operator, BUKAN bukti kita [T]

Angka berikut berasal dari catatan operator skill sumber, tidak bisa kita audit, dan
**bukan lock maupun klaim validasi**. Dipakai sebagai hipotesis untuk diuji di klip
kita sendiri (K3/K5), dan brief campaign selalu menang atas semuanya:

- Klip > ±35 dtk ditonton sampai habis ±51–54%, klip < ±25 dtk ±64–75% [A]. Untuk
  campaign yang durasinya fleksibel, statistik ini hanya pemecah seri: durasi mengikuti kelengkapan cerita menang atas condong pendek (`references/editing-hook-cut-transisi.md` §3c.5); durasi min/maks brief tetap batasnya.
- Hook berupa narator beku/TTS di awal malah menurunkan views di sumber (narasi
  dimatikan → views naik beberapa kali lipat pada sampel kecil mereka) [T]. Selaras
  dengan arah lock kita (#42 + doktrin hook), tidak mengubahnya.
- Teks caption pertama muncul ≤ ±2 dtk dari awal klip [A].
- Upscale AI hanya untuk sumber beresolusi rendah (< ±700 px); pada sumber 1080p
  wajah jadi seperti plastik [T]. Cocok dengan prinsip kita: jangan upscale sumber
  yang sudah cukup.

## 9. Sesudah tayang: submit + catat earnings

1. Posting hanya sesudah persetujuan Skipper (§0.1); verifikasi tayang publik
   (bukan "Only me"/private) dan catat URL + waktu tayang.
2. **Submit link ke campaign** sesudah tayang, dalam jendela yang brief tetapkan
   (konten.com ≤24 jam [D]; platform lain ikuti brief-nya — sumber mencatat
   sebagian platform meminta submit cepat sesudah posting). Views sebelum submit
   bisa tidak dihitung; jangan menunda tanpa alasan. Untuk **Content Rewards** jendela
   submit tercatat ±**30 menit** setelah posting [T, belum terverifikasi dari brief tertulis; verifikasi per campaign, bukan gerbang keras lintas papan] — jauh lebih sempit dari "jendela
   brief", jadi siapkan klip dan persetujuan Skipper **sebelum** menekan posting.
   `campaign_tracker.py remind` menghitung sisa jendela dari waktu tayang.
3. Catat per klip di log produksi: campaign, platform, channel, URL, waktu
   submit, status (pending/approved/rejected + alasan), views, earnings.
   Status awal "pending" bukan "disetujui" — jangan klaim sebelum ada bukti.
   Arti dua status antara [T]: `tracking` = views klip belum melewati views minimum
   campaign; `review_required` = sudah melewatinya dan kini menunggu persetujuan
   brand. Earnings tetap **$0** sampai kedua syarat terpenuhi (minimum terlewati +
   disetujui) — jangan mencatat earnings sebelum itu.
   Jadwal cair menurut sumber [T]: masa earn ±7 hari setelah disetujui, lalu hold
   ±3 hari, jadi cair sekitar hari ke-10; angkanya bisa berubah, `campaign_tracker.py
   payout` memakainya sebagai pengaturan yang bisa diganti.
4. Penolakan → §5.7 (jadi aturan) + banding hanya bila alasannya bisa dibetulkan
   dan deadline-nya masih jalan; keputusan banding yang butuh aksi akun =
   Skipper.
5. Earnings diringkas per campaign/platform/channel dari catatan itu — bukan
   dari ingatan. Campaign yang terbukti cair dicatat sebagai pembelajaran untuk
   ranking berikutnya (§4); campaign yang tidak pernah cair walau views bagus
   diturunkan prioritasnya dengan alasan tertulis.

## 10. Yang sengaja TIDAK diambil dari sumber

- Posting/submit/render otonom tanpa approval gate (§0.1).
- Menyimpan API key dari chat ke `.env` (§0.2).
- Memori operasional pemilik asli: nama channel/akun/handle, jadwal cron,
  dashboard pemantau, stok/kuota sebagai kewajiban, aturan bertanggal yang
  saling menimpa (mis. TikTok/IG dihapus lalu dihidupkan lagi di aturan lain).
- Script operasional sumber (235 script dirujuk, hanya 1 disertakan di zip) —
  tidak ada yang disalin. Alat kita ditulis sendiri dari metode (§11); jangan impor
  kode tak dikenal.
- Jalur affiliate/Linktree dan otomasi browser dashboard sumber — di luar
  lingkup; butuh keputusan Skipper tersendiri bila suatu saat diinginkan.

## 11. Alat lokal ([T] — ditulis sendiri, belum teruji campaign nyata)

Tanpa login/token/cookie, tanpa posting/submit; suite uji terpisah per berkas
(`SKILL.md` §8). `campaign_hunter.py` satu-satunya yang mengambil jaringan
(discovery publik §2; endpoint terverifikasi hidup 23 Des 2026 — Content Rewards
snapshot historis 23 Des: 16 halaman/806 campaign, Clipster 3 halaman/117 campaign, semua HTTP 200; papan ter-onboarding 26 Des: Content Rewards, Vyro, Clipster, Ssemble, Game of Creators, Clipeamos, ClipHub, Whop — status kini di lapisan/hunter/campaign-hunter.md §3.6).
Catatan field 23 Des 2026: `budgetProgressBps` Content Rewards ada di dalam
`metrics` (bukan level atas) dan `configuration` tidak muncul di respons summary;
Clipster `rate_per_one_thousand_views` berupa string, `allowed_platforms` enum
`SOCIAL_MEDIA_PLATFORM_*`, `guidelines` daftar objek, tanpa field budget, dan
`geo_rules` = ambang audiens per negara (info validitas, bukan larangan peserta;
negara asal campaign tidak disaring). Ranking hunter menekankan payment:
expected $/clip didiskon sampel kecil, dibonus sisa budget sehat dan
views-to-pay rendah (`payment_score`).

| Script | Fungsi | Catatan |
|---|---|---|
| `scripts/campaign/campaign_rules_check.py` | Menegakkan §5/§6 secara mesin: berkas aturan hilang/rusak/masih templat, status/deadline/budget/umur cek, durasi, `text_must`+`must_text`, `text_must_case_sensitive`, `text_banned`, `must_spoken` (dari transkrip), platform, hook %, kuota harian, ack butir `manual` dan `spec_must`. Exit 0 hanya bila lolos. | **Fail-closed**: data yang tidak diberikan = ditahan. Ack hanya sah berbentuk `{diverifikasi:true, bukti:"≥10 karakter"}` — kunci `spec_logo`/`spec_watermark`/`spec_end_card`/`spec_larangan_ai_voice` ditambahkan v0.12.2 untuk `spec_must` aktif (tercatat di templat). Tahap `produksi` hanya cek berkas+status campaign. |
| `scripts/campaign/campaign_tracker.py` | Buku catatan lokal (JSON): waktu tayang, jendela submit (bawaan 30 mnt), status, views, earnings, batas pending-clip per kelompok, jadwal cair, pengingat, ringkasan, impor JSON. | Angka bawaan [T] bisa diganti; waktu tanpa zona = WIB. Tidak mengambil data dari platform; semua dicatat manual/impor. |
| `scripts/campaign/campaign_hunter.py` | Discovery publik sebanyak-banyaknya: fetch Content Rewards (nextCursor sampai null, dedupe id) + Clipster (page sampai habis), snapshot mentah + normalisasi, validitas §3, ranking payment §4, shortlist JSON+markdown, gugur dihitung per sebab, `bahasa_terdeteksi` heuristik (CR/Clipster tidak punya field bahasa; bahasa tidak disaring) + `celah_bahasa` (payment vs kepadatan approved/creator per bahasa) + `celah_media` (platform/format/kategori, kepadatan yang sama) + mode `--tracking` harian: snapshot `campaign-hunter/<tanggal>/` dan diff vs snapshot sebelumnya (baru/hilang/berubah payment-budget/budget menipis ≥20%/celah mulai terisi/celah bahasa+media); cara kerja lengkap `lapisan/hunter/campaign-hunter.md`. Papan tambahan terverifikasi publik 23 Des 2026: Vyro 12/17, konten.com 78, TernakKlip 42 unik halaman awal; Lynk 403 Cloudflare/dashboard login [T]. | [T] belum divalidasi produksi; tanpa join/posting/submit. Uji: `test_campaign_hunter.py` (fixture lokal). |
| `scripts/campaign/campaign_rank.py` | Fungsi murni saring + ranking §3–§4 dari JSON yang kita simpan (format `cr`/`clipster`/`normal`): expected $/clip, views-to-pay vs `--views-realistis` (wajib), filter budget/bps/gambling, flag aplikasi/draft-first/sampel kecil. | **Tidak mengambil data**: endpoint di §2 tetap [T], pengambilan manual atau dengan alat yang Skipper setujui. Nama field mentah dari catatan §2 — bila platform mengubah bentuk, entri dilaporkan sebagai ditolak, bukan ditebak. |
| `scripts/campaign/posting_gate.py` | Gerbang posting tunggal per klip × platform: formulir 8 butir dicocokkan mesin ke file final (sha256/caption/ffprobe), bukti butir wajib angka/detik/kutipan, vektor+skor kanal sama dengan `kanal_lengkap`/`kanal_gagal` PASS laporan QC, hashtag wajib dari berkas aturan, ambang bitrate minimum per platform di kode, platform formulir sama dengan tujuan. | **Fail-closed**: bukti klaim, kanal beda dari QC, atau platform beda = TAHAN. Juga ditegakkan lewat `--gerbang` di campaign_rules_check pra-upload. |

**Belum dibuat (sengaja):** state antrean/stok per channel (menunggu operasi
multi-channel nyata) dan analitik retention via API akun (menunggu keputusan + akses
resmi Skipper). Posting/submit/upload terjadwal otomatis tetap tidak dibuat (§0.1).
