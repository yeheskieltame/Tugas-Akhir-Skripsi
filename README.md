# LSTM untuk Optimalisasi Strategi Yield Farming di DeFi

Program prediksi APY harian protokol *lending* USDC di jaringan **Base** dengan LSTM, dipakai untuk
memutuskan kapan modal dipindahkan antarprotokol (strategi rotasi). Hasilnya dibandingkan dengan
strategi pasif *stake and hold* setelah biaya transaksi riil.

Program skripsi *Penerapan Model LSTM untuk Optimalisasi Strategi Yield Farming pada Decentralized Finance*,
Yeheskiel Yunus Tame (71220903), Informatika, Universitas Kristen Duta Wacana, 2026.

## Unduh

Paket lengkap (kode, data, model terlatih, hasil) ada di halaman
**[Releases](https://github.com/yeheskieltame/Tugas-Akhir-Skripsi/releases/latest)**.
Bisa juga lewat `git clone https://github.com/yeheskieltame/Tugas-Akhir-Skripsi.git`.

## Hasil utama

Periode uji 183 hari (1 Januari sampai awal Juli 2026), lima pool USDC di Base.

| Protokol | MAPE | RMSE | MAE |
|---|---:|---:|---:|
| Aave V3 | 8,08% | 1,316 | 0,360 |
| Morpho (Gauntlet USDC Prime) | 10,57% | 0,525 | 0,442 |
| Compound V3 | 16,02% | 0,946 | 0,656 |
| Moonwell | 17,50% | 2,491 | 1,023 |
| Fluid | 9,68% | 1,911 | 0,683 |

| Strategi (modal US$10.000, biaya gas riil) | ROI tahunan | Perpindahan |
|---|---:|---:|
| Rotasi LSTM ber-*threshold* (δ = 0,5 pp, *rebalancing* 14 hari) | 5,33% | 2 |
| Rotasi LSTM murni (harian) | 5,44% | 34 |
| *Stake and hold* terbaik (Fluid) | 5,26% | 0 |

Rotasi ber-*threshold* dipilih sebagai strategi final karena tidak pernah berada di bawah *stake and hold*
terbaik pada semua skenario biaya dan modal. Hasil simulasi berlaku untuk modal sampai US$10.000;
pada modal yang jauh lebih besar porsi modal terhadap TVL pool menjadi terlalu besar (lihat notebook 03, bagian 5).

## Isi repositori

```
data/
  fetch_defillama.py        pengambilan data DefiLlama (sekali jalan, hasil disimpan lokal)
  raw/                      respons API apa adanya
  csv/                      data harian per pool dan data makro, siap dibaca pandas
  processed/                matriks APY dan TVL lima pool (keluaran notebook 01)
  MANIFEST.json             rentang tanggal dan jumlah baris tiap berkas
  dune_query_8673900.sql    kueri Dune untuk biaya gas harian Aave V3 Pool di Base
  raw_uji_baru/             data uji luar sampel kedua (Juli sampai Desember 2026)
notebooks/
  01_data_analysis.ipynb    pembersihan data dan analisis eksploratif
  02_lstm_model.ipynb       fitur, pelatihan LSTM per protokol, evaluasi, simpan model
  03_backtest.ipynb         simulasi rotasi vs stake and hold, biaya, likuiditas
  grid_search_lstm.py       pencarian kisi 8 konfigurasi LSTM per protokol
  revisi_latih.py           pelatihan ulang untuk analisis tambahan (10 seed, kausal, rolling-origin)
  revisi_analisis.py        baseline persistence dan AR, uji Diebold-Mariano, bootstrap, sensitivitas
  uji_baru.py               uji luar sampel kedua dengan model terkunci
models/
  lstm_<protokol>_seed<n>.keras   15 model terlatih (5 protokol x 3 seed)
  train_config.json         konfigurasi pelatihan dan hyperparameter terpilih
  metrics.csv               metrik prediksi periode uji
  predictions*.csv          prediksi periode validasi dan uji
  grid_search*.csv          hasil pencarian kisi
  revisi/                   keluaran analisis tambahan dan uji luar sampel kedua
```

## Menjalankan

Butuh Python 3.12.

```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt

# jalankan ketiga notebook berurutan (data sudah tersedia, tidak perlu mengunduh ulang)
.venv/bin/jupyter nbconvert --to notebook --execute --inplace \
  notebooks/01_data_analysis.ipynb notebooks/02_lstm_model.ipynb notebooks/03_backtest.ipynb
```

Atau buka dengan `.venv/bin/jupyter lab` dan jalankan sel demi sel.

Skrip di folder `notebooks/` dijalankan dari folder itu:

```bash
cd notebooks
../.venv/bin/python grid_search_lstm.py [--ensemble]
REVISI_THREADS=1 ../.venv/bin/python revisi_latih.py main|causal|ens|roll|simpan
../.venv/bin/python revisi_analisis.py
../.venv/bin/python uji_baru.py [unduh]
```

Mengambil ulang data dari DefiLlama (hanya bila ingin memperbarui; berkas yang sudah ada tidak diunduh ulang):

```bash
python3 data/fetch_defillama.py
```

## Data

- **DefiLlama** (gratis, tanpa API key): riwayat APY dan TVL harian 49 pool stablecoin di Base, harga ETH dan BTC,
  TVL chain Base, dan kapitalisasi stablecoin Base. Snapshot 4 Juli 2026.
- **Dune Analytics** kueri 8673900 atas tabel `base.transactions`: biaya harian transaksi sukses ke kontrak
  Aave V3 Pool di Base, diambil 11 September 2026 (`data/csv/base_aave_pool_tx_fee_daily.csv`).

Pool yang dimodelkan (endpoint `https://yields.llama.fi/chart/<pool id>`):

| Pool | Pool ID |
|---|---|
| Aave V3 USDC | `7e0661bf-8cf3-45e6-9424-31916d4c7b84` |
| Morpho Blue, Gauntlet USDC Prime | `e0672197-9f3e-4414-bca5-e6b4c90aa469` |
| Compound V3 USDC | `0c8567f8-ba5b-41ad-80de-00a71895eb19` |
| Moonwell USDC | `69cf831d-624a-4f23-b5e3-c0f63ad1fa01` |
| Fluid USDC | `7372edda-f07f-4598-83e5-4edec48c4039` |

## Catatan

Program ini untuk penelitian. Simulasi tidak memperhitungkan risiko harga, gagal bayar, *depeg*, maupun
dampak setoran sendiri terhadap APY pool, jadi hasilnya bukan saran investasi.
