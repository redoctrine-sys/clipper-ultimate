# Lapisan campaign berbayar (campaign rewards) — [T] belum divalidasi produksi kita

> Ditambah v0.12.0 (20 Des 2026) atas perintah Skipper: lapisan bisnis/operasi
> disadur dari skill `clipping-rewards` v1.1.0 (zip yang Skipper kirim 13 Des 2026,
> audit di hari yang sama) dan **ditulis ulang** dalam tata kelola clipper-ultimate.
> Yang diambil hanya metodenya; memori operasional pemilik asli (nama channel/akun,
> cron, dashboard, aturan bertanggal) TIDAK disalin. Status seluruh lapisan ini
> **[T]**: belum ada satu pun campaign berbayar yang dijalankan lewat jalur ini di
> produksi kita — angka platform di bawah adalah catatan sumber per Nov–Des 2026,
> **wajib diverifikasi ulang di halaman platform pada hari dipakai**.

Clipper-ultimate adalah lapisan **produksi + QC** (K1–K9, gate, G-HUMAN).
Dokumen ini lapisan **bisnisnya**: campaign mana yang layak dikerjakan, berapa
perkiraan bayarannya, aturan campaign sebagai gerbang keras, dan apa yang terjadi
sesudah klip tayang (submit + catat earnings). Produksi klipnya sendiri tetap
pipeline S0–S13 dan resep K1–K8 yang sudah ada — dokumen ini tidak menggantinya.

## 0. Batas tata kelola kita (menang atas semua aturan sumber)

Aturan sumber yang bertabrakan dengan daftar ini **tidak berlaku**, walau tertulis
di skill asal:

1. **Tidak ada posting/submit otonom.** Posting dan submit hanya sesudah
   persetujuan eksplisit Skipper per batch/campaign (G-HUMAN lock #11 tetap
   berlaku untuk tiap klip). "No approval gate" milik sumber ditolak.
2. **Tidak menyimpan API key/kredensial dari chat**, tidak menulisnya ke `.env`
   atau file mana pun. Kredensial hanya lewat Secure Vault / login yang Skipper
   lakukan sendiri (lock #12, #13).
3. **Tidak membuat akun/channel diam-diam**, tidak menghubungkan akun ke platform
   tanpa perintah Skipper, tidak login/OAuth/CAPTCHA atas nama Skipper.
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
| **Whop Content Rewards** (contentrewards.com) | Papan utama, volume terbesar | ±690 campaign aktif sekali pindai; median ±$1,25/1k views; fee clipper ±10%; payout dari ±$1 sesudah masa earn + hold |
| **Clipster** (clipster.com) | Papan kedua | ±144 campaign aktif, sebagian menerima YouTube; median ±$1/1k; fee ±5% saat withdraw; minimum payout ±$50; ada transfer bank IDR (menurut sumber — verifikasi) |
| **Vyro** | Pantau saja | Minimum ±5.000 views/post di semua campaign — akun kecil hampir tidak pernah cair; payout lewat Whop |
| **Whop Bounties** | Bayaran tetap per klip diterima | Listing sangat berisik (±97% noise menurut sumber): saring status open, slot tersisa, negara yang diizinkan |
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
  `approvedSubmissionCount`. Detail: `GET /api/campaign/campaigns/<id>` (model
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
7. Baru sesudah lolos 1–6: urutkan dengan §4.

## 4. Ranking: expected $/clip + views-to-pay gate (wajib)

Dua angka ini yang menentukan campaign layak atau tidak — bukan CPM sendirian.
Pelajaran sumber: klip awal mereka rata-rata puluhan views dan ambang bayar
per klip tidak pernah tercapai; yang mengubah hasil adalah memilih campaign
berdasarkan dua angka ini.

- **Expected $/clip** = (rata-rata views klip yang **disetujui** ÷ 1.000) × CPM.
  Rata-rata views disetujui = `metrics.totalViews / approvedSubmissionCount`
  (yang benar-benar didapat clipper lain, bukan janji brand). Sampel kecil
  (approved < ±20) ditandai tidak andal.
- **Views-to-pay** = `min_payout ÷ CPM × 1.000` — views minimum supaya satu klip
  mulai dibayar. **Gate:** views-to-pay harus ≤ views realistis kita per klip
  (pakai persentil atas riwayat channel tujuan, mis. p75; channel baru tanpa
  riwayat = pakai angka konservatif dan nyatakan asumsinya). Campaign ambang
  ±1.000 views yang realistis cair; ambang ±10.000 views untuk akun kecil =
  kerja gratis, tolak walau CPM-nya tinggi.
- Sinyal pendukung: budget terpakai < ±80%, approved per creator tinggi (brand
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

## 6. Pre-upload check fail-closed

Sebelum klip campaign dinyatakan siap posting, cek terakhir bersifat
**fail-closed**: satu butir gagal/tidak diketahui = klip **ditahan**, bukan
diteruskan dengan catatan. Yang dicek, di atas G-AUTO + G-HUMAN + brief_audit
yang sudah ada:

- campaign masih aktif, budget belum habis, deadline belum lewat;
- platform tujuan diterima campaign dan akun tujuan memang yang direncanakan;
- durasi, teks wajib/terlarang, spec (logo/watermark/end card) sesuai
  `campaign-rules.json`; semua butir `manual` sudah di-ack terverifikasi;
- kuota submit hari itu (per akun, per campaign) belum terlampaui;
- file yang akan diunggah = file final yang disetujui G-HUMAN (nama + sha256).

Hasil cek dicatat per klip (lolos/ditahan + alasan). Klip ditahan tidak
diposting "sambil menunggu" — perbaiki atau batalkan, lalu cek ulang dari awal.

## 7. Multi-channel per klaster niche + pola kuota/stok

Model sumber: satu channel per klaster penonton (mis. podcast/bisnis, gaming,
health/lifestyle, streamer/viral), berhenti di **±4 channel**. Alasannya:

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

Pola kuota/stok sumber (angka = contoh pola, bukan kewajiban kita): stok siap
tayang dijaga beberapa hari ke depan per channel (sumber: 12–18 video, maks 15
klip berbayar + 2–3 original), upload harian tetap (sumber: 6/hari = 5 klip +
1 original), channel baru diramp pelan (2–3/hari lalu naik), waktu posting
diacak wajar. Original dicampur supaya channel tidak murni klip orang dan views
original ikut mengangkat akun. Angka final = keputusan Skipper per operasi.

## 8. Retention-first untuk klip campaign

Bayaran mengikuti views, views mengikuti ditonton sampai habis. Untuk klip
campaign, di atas doktrin hook kita (lock #34–#37, `naskah-hook.md`):

- Hook/judul membuka pertanyaan yang hanya dijawab di akhir; payoff tidak
  dibocorkan di judul. Payoff diletakkan di 3–5 detik terakhir, klip berhenti
  tepat di punchline — tanpa ekor basa-basi/outro.
- Nol dead air: buang filler, jeda > ±0,3 dtk, dan segmen yang tidak menaikkan
  taruhan. Durasi mengikuti brief campaign (§5) — pola sumber 30–60 dtk.
- Akhir yang mengalir balik ke awal (loop) bila materi memungkinkan.
- QA sebelum antre: tonton sebagai penonton dingin — "ada detik yang membuat
  saya swipe?" Ada = potong.

## 9. Sesudah tayang: submit + catat earnings

1. Posting hanya sesudah persetujuan Skipper (§0.1); verifikasi tayang publik
   (bukan "Only me"/private) dan catat URL + waktu tayang.
2. **Submit link ke campaign** sesudah tayang, dalam jendela yang brief tetapkan
   (konten.com ≤24 jam [D]; platform lain ikuti brief-nya — sumber mencatat
   sebagian platform meminta submit cepat sesudah posting). Views sebelum submit
   bisa tidak dihitung; jangan menunda tanpa alasan.
3. Catat per klip di log produksi: campaign, platform, channel, URL, waktu
   submit, status (pending/approved/rejected + alasan), views, earnings.
   Status awal "pending" bukan "disetujui" — jangan klaim sebelum ada bukti.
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
  tidak ada yang disalin; bila nanti butuh alat discovery/ranking, tulis sendiri
  di `scripts/` dengan uji, jangan impor kode tak dikenal.
- Jalur affiliate/Linktree dan otomasi browser dashboard sumber — di luar
  lingkup; butuh keputusan Skipper tersendiri bila suatu saat diinginkan.
