# Dashboard portabel Campaign Hunter ([T])

Naik: [README root](../README.md) · Perubahan: [changelog](changelog.md) · Berkas: [server.py](server.py), uji [test_dashboard.py](test_dashboard.py)

Dashboard lokal untuk Campaign Hunter yang hidup di mesin siapa pun yang
men-clone repo ini. **Repo tidak membawa data siapa pun**: folder data
`campaign-hunter/` dan `campaign-search-*/` masuk `.gitignore`, jadi
snapshot tracking pemilik repo tidak ikut ter-clone. Dashboard membaca
snapshot milik mesinmu sendiri; bila belum ada, ia menampilkan keadaan
kosong dan tombol untuk menjalankan Hunter pertama kali di mesinmu.

Status **[T] belum divalidasi produksi**, sama dengan lapisan campaign
(`lapisan/hunter/campaign-hunter.md`). Tanpa kredensial/login — Hunter hanya
discovery publik, tidak join/posting/submit.

## Menjalankan

Butuh Python 3.10+ saja, pustaka standar, tanpa `pip install`:

```bash
git clone <repo-ini> && cd clipper-ultimate
python3 dashboard/server.py
# buka http://127.0.0.1:8765
```

Opsi:

```bash
python3 dashboard/server.py --port 9000                 # port lain
python3 dashboard/server.py --data-dir /path/data-saya  # folder snapshot lain
python3 dashboard/server.py --ledger /path/ledger.json  # ledger earnings lain
                                                        # (bawaan: <data-dir>/ledger.json)
python3 dashboard/server.py --akun /path/akun.json      # file akun lain
                                                        # (bawaan: <data-dir>/akun.json)
python3 dashboard/server.py --host 0.0.0.0              # hati-hati: terlihat di jaringan lokal
```

Bawaan hanya mendengarkan `127.0.0.1` (mesin sendiri). Jangan paparkan
ke internet: endpoint `POST /api/hunter/run` menjalankan Hunter di
mesin itu.

## Data pertama dan tracking harian

Klik **Jalankan Hunter** di dashboard, atau dari terminal:

```bash
python3 scripts/campaign/campaign_hunter.py --tracking --base-dir campaign-hunter \
  --platform tiktok
```

Snapshot tersimpan lokal di `campaign-hunter/<YYYY-MM-DD>/`
(`snapshot-mentah.json`, `hasil-normalisasi.json`, `earnings.json`,
`akun.json`, `ringkasan.md`) — mencakup campaign, earnings, dan akun
hari itu — dan
tidak pernah ter-commit. Jalankan sekali sehari — cron/systemd timer/
Task Scheduler di mesinmu, atau tombol dashboard — supaya diff harian
(campaign baru/hilang, budget menipis, celah mulai terisi) dan tren
antar-snapshot terisi. Jaga parameternya sama antarhari agar diff
sebanding (`lapisan/hunter/campaign-hunter.md` §4).

## Isi dashboard

- Ringkasan total/lolos/gugur dan diff vs snapshot sebelumnya.
- Shortlist payment teratas: papan, CPM, min payout, views-to-pay,
  expected $/clip, sisa budget, approved, bahasa, niche, format, label
  (termasuk "butuh keputusan Skipper" — di mesinmu: keputusanmu).
  Filter per papan/niche/bahasa/media, pencarian teks, urut lewat
  pilihan atau klik judul kolom.
- Ringkasan celah bahasa/media/niche (tiga teratas tiap dimensi) dan
  ranking per niche: urutan niche menurut skor potensi, kepadatan
  approved/creator per campaign, campaign teratas tiap niche; klik
  nama niche menyaring shortlist ke niche itu.
- Papan: status tiap papan run ini, terambil/total/lolos,
  keterbatasan data per papan (budget/approved tidak tampil, potongan
  belum dikurangkan, model per-video), dan bukti papan yang
  inventarisnya tidak terbaca publik.
- Celah bahasa dan celah media (platform/format/kategori/durasi).
- Diff hari terakhir: baru, hilang, budget menipis, celah mulai
  terisi, berubah payment/budget.
- Tren total/lolos, earnings, dan jumlah akun antar-snapshot; gugur per sebab.
- Pemilih snapshot untuk melihat tanggal lama.
- **Earnings** dari ledger lokal `campaign_tracker.py` (bawaan
  `campaign-hunter/ledger.json`, diganti dengan `--ledger`): total
  earnings, sudah cair (paid) vs menunggu cair (approved) + jadwal
  cairnya, per papan, per campaign, per media (diturunkan dari domain
  URL klip — ledger tidak menyimpan field media), submission per
  status (pending/tracking/review_required/approved/rejected/paid),
  tren earnings per tanggal approve, dan tren earnings antar-snapshot
  harian (dari `earnings.json` tiap snapshot, bukan hanya ledger
  berjalan). Ledger tidak ikut repo
  (`.gitignore`: `campaign-hunter/`, `ledger.json`, `*-ledger.json`);
  belum ada ledger = bagian Earnings tampil nol dengan cara mencatat:

  ```bash
  python3 scripts/campaign/campaign_tracker.py --ledger campaign-hunter/ledger.json add \
    --campaign <nama> --platform content-rewards --channel <channel> \
    --url <url-klip> --posted-at 2026-12-23T20:00
  python3 scripts/campaign/campaign_tracker.py --ledger campaign-hunter/ledger.json submit --id 1
  python3 scripts/campaign/campaign_tracker.py --ledger campaign-hunter/ledger.json status --id 1 --set approved
  python3 scripts/campaign/campaign_tracker.py --ledger campaign-hunter/ledger.json views --id 1 --views 5000
  python3 scripts/campaign/campaign_tracker.py --ledger campaign-hunter/ledger.json earn --id 1 --usd 12.50
  ```

  Earnings dicatat manual (bukan data platform otomatis) dan tetap $0
  sampai views minimum terlewati + disetujui campaign [T]
  (`lapisan/campaign/campaign-rewards.md` §9).
- **Akun** dari file lokal `campaign-hunter/akun.json` (diganti dengan
  `--akun`; tidak ikut repo): daftar akun clipper per media — TikTok,
  YouTube, Instagram, Facebook Page, X — berisi nama akun, niche,
  bahasa, followers/subs, status, tanggal dibuat, catatan; aturan
  ringkas per media (batas akun, satu bahasa multi-niche seklaster per akun, Facebook Page
  per niche) dan rekomendasi struktur akun dari
  `lapisan/campaign/aturan-akun-clipper.md`; tren jumlah akun antar-snapshot.
  Belum ada file akun = bagian Akun tampil kosong dengan cara
  mencatatnya; tidak ada akun sungguhan yang dibuatkan:

  ```bash
  cat > campaign-hunter/akun.json <<'JSON'
  {"akun":[{"nama":"@akunku","media":"tiktok","niche":"film","bahasa":"spanyol",
  "followers":0,"status":"aktif","dibuat":"2026-12-23","catatan":""}]}
  JSON
  ```

  Media: `tiktok`/`youtube`/`instagram`/`facebook`/`x` (facebook =
  Page). Jangan catat kata sandi/token di file ini. Snapshot harian
  menyimpan ringkasan akun hari itu (`akun.json` di folder snapshot)
  dan diff-nya: jumlah per media, akun baru/hilang, followers berubah.

## API lokal (JSON)

| Endpoint | Isi |
|---|---|
| `GET /api/status` | daftar snapshot, yang terakhir, status Hunter |
| `GET /api/data?tanggal=YYYY-MM-DD` | data dashboard satu snapshot (tanpa tanggal = terakhir) |
| `GET /api/tren` | total/lolos/gugur + earnings + jumlah akun per snapshot |
| `GET /api/earnings` | ringkasan earnings ledger lokal + tren antar-snapshot (kosong = nol + cara mencatat) |
| `GET /api/akun` | akun clipper lokal per media + aturan ringkas + tren antar-snapshot (kosong = cara mencatat) |
| `POST /api/hunter/run` | jalankan `campaign_hunter.py --tracking` di mesin ini |
| `GET /api/hunter/status` | status proses Hunter + ekor outputnya |
