# Matriks payout papan + rumus EV bersih ([T], v0.14.0)

Data dan rumusnya ada di `scripts/campaign/papan.py`; ubah di sana, lalu perbarui tabel dengan
`python3 scripts/campaign/papan.py --markdown`. `test_papan.py` gagal bila tabel ini berbeda dari keluaran skrip.
"tidak diketahui" berarti belum ada sumbernya: jangan diisi perkiraan. Cek ulang di halaman papan pada hari dipakai.

## Rumus EV bersih per klip (satu rumus untuk Hunter dan `campaign_rank`)

```
bruto = min(views per klip ÷ 1.000 × CPM, cap)
EV    = bruto × lewat floor × approval × geo × budget × (1 − fee) × (1 − relay)
```

| Faktor | Cara hitung | Bila tidak diketahui |
|---|---|---|
| views per klip | rata-rata views klip approved campaign itu, bila approved ≥20 | median views EV kita 1.000 (`--views-median-ev`; terpisah dari ambang saring views-to-pay 2.000) |
| lewat floor | 1 ÷ (1 + views-to-pay ÷ median views EV 1.000); floor = median kita → 50% [T] | EV tidak dihitung |
| approval | approval kita sendiri (`--approval`) | 3%, tengah rentang pemula 2–4% [T] |
| geo | % views akun kita ÷ % syarat campaign, maks 1 (`--geo-akun US=45`) | 0,5 bila campaign mensyaratkan geo; 1 bila tidak ada syarat terbaca |
| budget | 1 sampai 80% terpakai, turun lurus ke 0 di 98%; dibatasi sisa hari budget ÷ 7 | 0,5 |
| fee | kolom Fee di bawah | 10%, ditulis sebagai asumsi |
| relay | 2% untuk papan IBAN/SEPA | — |

Hunter menampilkan tiap faktor dan asumsinya di "Rincian EV bersih". EV dipakai untuk **mengurutkan** campaign,
bukan janji pendapatan: approval 3% dan bentuk peluang floor belum dikalibrasi dengan data kita. Ganti `--approval`
dan `--geo-akun` dari `campaign_tracker.py` begitu datanya ada.

**Burn rate** = penurunan sisa budget antar dua snapshot ÷ selisih harinya; **sisa hari** = sisa budget ÷ burn rate.
Baru muncul sesudah ada dua snapshot. Budget yang naik (ditambah brand) tidak dihitung sebagai burn.

## Matriks per papan

| Papan | Fee | Minimum tarik | KYC / nama | Jalur cair | Relay | Jendela submit | Catatan |
|---|---|---|---|---|---|---|---|
| content-rewards | 10% | $1 | mungkin diminta saat payout pertama [T]; nama harus sama | Whop → bank/PayPal/wallet, Indonesia termasuk | tidak | ±30 menit [T] | fee: laporan lain 7%; tahan ±7 + 3 hari |
| clipster | 5% | ±$50 | tidak diketahui | transfer IDR menurut sumber [T] | tidak | ≤24 jam [R] | engagement min 0,2% [S] |
| cliperclip | 0% | Rp10rb, lalu Rp50rb | tidak diketahui | bank/e-wallet Indonesia | tidak | tidak diketahui | tahan 5 hari |
| clippo | 13% | Rp100rb | KTP + selfie [T] | bank/e-wallet Indonesia | tidak | tidak diketahui | fee tier 13%→0%, dipakai tier awal; PPh 21 belum dihitung |
| ssemble | tidak diketahui | $10 | tidak diketahui | Stripe, Indonesia didukung | tidak | tidak diketahui | wajib editor Ssemble; campaign partner mengikuti papan asal |
| trybuzzer | 20% | Rp50rb | tidak diketahui | bank/e-wallet Indonesia | tidak | tidak diketahui | ada fee tarik tambahan, besarnya tidak diketahui; submit lewat Discord |
| ayoklip | 5% | Rp10rb atau Rp50rb (sumber berbeda) | tidak diketahui | rekening/e-wallet Indonesia | tidak | tidak diketahui | bayaran per video, bukan CPM |
| viral-app | tidak diketahui | tidak diketahui | tidak diketahui | Talentir: bank/PayPal/stablecoin | tidak | tidak diketahui | UGC per video/bulanan |
| clipping-net | tidak diketahui | tidak diketahui | tidak diketahui | PayPal/USDT/USDC | tidak | tidak diketahui | — |
| wefluence | 5% | Rp50rb (Rp20rb 30 hari pertama) [T] | tidak diketahui | bank Indonesia | tidak | tidak diketahui | — |
| vues | tidak diketahui | tidak diketahui | tidak diketahui | Stripe bank/USDC | tidak | tidak diketahui | papan tidak memegang dana brand |
| game-of-creators | tidak diketahui | $5 | tidak diketahui | kripto untuk luar India | tidak | tidak diketahui | — |
| clipeamos | 0% | $50 | tidak diketahui | transfer/PayPal/USDC | tidak | tidak diketahui | — |
| clippers-flow | 7% | $20 | tidak diketahui | Morse/Binance/USDC | tidak | tidak diketahui | — |
| partipost | 5% | $5 | tidak diketahui | transfer bank, Indonesia pasar resmi [T] | tidak | tidak diketahui | per post, bukan CPM |
| cliphub | tidak diketahui | tidak diketahui | nama IBAN harus sama dengan akun | IBAN/SEPA saja → relay Payoneer | ya, ±2% [T] | tidak diketahui | — |
| vyro | tidak diketahui | tidak diketahui | tidak diketahui | lewat Whop | tidak | tidak diketahui | floor ±5.000 views/post |
| whop-bounties | tidak diketahui | tidak diketahui | tidak diketahui | Whop | tidak | tidak diketahui | bayaran tetap per klip |
| konten.com | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | ≤24 jam [D] | tayang ≥5 hari |
| ternakklip | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | — |
| lynk | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | di balik login |
| kliply-cz | tidak diketahui | 200 Kč | tidak diketahui | bank/PayPal | tidak | tidak diketahui | — |
| clipz-global | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | — |
| tikful | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | — |
| klip-flix | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | — |
| kliply-ru | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | — |
| phclipper | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | — |
| sunaami | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | — |
| indclipping | tidak diketahui | ₹500 | tidak diketahui | tidak diketahui | tidak diketahui | tidak diketahui | — |

## Batas data

- Pajak (PPh 21), kurs, dan fee tarik yang besarnya tidak diketahui belum masuk EV.
- Nama di papan, Whop, rekening, dan KTP harus sama. Angka SLA approval per papan belum ada sumbernya.
- Fee dan minimum bisa berubah; baris tanpa sumber sengaja dibiarkan "tidak diketahui".
