# Penerapan Model LSTM untuk Optimalisasi Strategi Yield Farming pada Decentralized Finance

Skripsi. Yeheskiel Yunus Tame (71220903), Informatika UKDW.

Prediksi APY harian protokol lending stablecoin di **Base Network** dengan LSTM,
lalu strategi rotasi aset antar protokol dibandingkan terhadap strategi pasif
(stake-and-hold), dievaluasi dengan RMSE/MAPE (prediksi) dan ROI/Sharpe (strategi).

## Struktur

```
data/
  fetch_defillama.py   # koleksi data (idempotent; modeling TIDAK fetch ulang)
  raw/                 # respons API apa adanya (arsip)
  csv/                 # turunan rapi untuk pandas
  MANIFEST.json        # inventaris rentang tanggal per file
notebooks/
  01_data_analysis.ipynb       # cleaning + EDA + kesimpulan
  02_lstm_model.ipynb          # feature engineering + training + simpan model
  03_backtest.ipynb            # rotasi vs stake-and-hold (ROI, Sharpe)
models/                # model terlatih + prediksi (output notebook 02)
skripsi/               # proposal kolokium, template, draf bab, LOG_PENELITIAN.md (kronologi eksperimen)
```

## Menjalankan

```bash
uv venv --python 3.12 && uv pip install -r requirements.txt
.venv/bin/jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb
```

Sumber data: DefiLlama API (gratis): 49 pool stablecoin Base + makro (ETH/BTC,
TVL chain Base, mcap stablecoin), snapshot 2026-07-04.

Data biaya gas riil untuk skenario biaya dinamis di notebook 03: `data/csv/base_aave_pool_tx_fee_daily.csv`,
biaya harian (min, p10, mean, median, p90, max) transaksi sukses ke kontrak Aave V3 Pool di Base,
dari Dune Analytics query 8673900 atas tabel `base.transactions`, ditarik sekali pada 2026-09-11 dan dibaca lokal.
