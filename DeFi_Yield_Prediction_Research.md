# DeFi Yield Prediction System

### Riset Arsitektur LSTM — Base Chain × USDC

**Aave V3 · Morpho Blue · Compound III | Maret 2026**

---

## Daftar Isi

1. [Mengapa USDC di Base Chain?](#1-mengapa-usdc-di-base-chain)
2. [Pemilihan 3 Protokol DeFi di Base Chain](#2-pemilihan-3-protokol-defi-di-base-chain)
3. [Contract Addresses Lengkap — Base Chain](#3-contract-addresses-lengkap--base-chain)
4. [Data yang Dibutuhkan untuk LSTM](#4-data-yang-dibutuhkan-untuk-lstm)
5. [Strategi Pengumpulan Data](#5-strategi-pengumpulan-data)
6. [Arsitektur Model LSTM](#6-arsitektur-model-lstm)
7. [Ringkasan Kontrak yang Perlu Diindex](#7-ringkasan-kontrak-yang-perlu-diindex)
8. [Pertimbangan Risiko untuk Lender](#8-pertimbangan-risiko-untuk-lender)

---

## 1. Mengapa USDC di Base Chain?

### 1.1 Alasan Memilih USDC

USDC adalah stablecoin paling strategis untuk proyek ini karena beberapa faktor utama:

| Kriteria                  | USDC                   | USDT          | DAI / USDS       |
| ------------------------- | ---------------------- | ------------- | ---------------- |
| Issuer                    | Circle (regulated)     | Tether Ltd    | MakerDAO / Sky   |
| Native di Base            | **Ya (Circle native)** | Bridged only  | Bridged / minted |
| Liquidity di Base         | **Terbesar (~$2.1B+)** | Sedang        | Kecil            |
| Didukung semua 3 protokol | **Ya penuh**           | Partial       | Partial          |
| Coinbase integration      | **Native + default**   | Tidak         | Tidak            |
| Sumber data APY           | **Sangat lengkap**     | Cukup         | Cukup            |
| Risiko depeg              | **Sangat rendah**      | Rendah-medium | Rendah           |

**Kesimpulan:** USDC adalah satu-satunya stablecoin yang tersedia secara native di Base, didukung penuh oleh ketiga protokol target, dan memiliki likuiditas terbesar. Coinbase — induk Base — secara resmi mengintegrasikan USDC sebagai aset utama di platformnya, termasuk produk lending berbasis Morpho.

### 1.2 Contract Address USDC di Base

| Token                | Contract Address (Base Chain)                | Keterangan                           |
| -------------------- | -------------------------------------------- | ------------------------------------ |
| **USDC (native)**    | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` | Circle native USDC — **gunakan ini** |
| USDbC (bridged lama) | `0xd9aAEc86B65D86f6A7B5B1b0c42FFA531710b6CA` | Versi lama, sedang deprecated        |

---

## 2. Pemilihan 3 Protokol DeFi di Base Chain

Ketiga protokol berikut dipilih berdasarkan TVL terbesar, ketersediaan data onchain yang kaya, model yield yang berbeda (cocok untuk perbandingan LSTM), dan track record keamanan yang kuat.

| Protokol         | Model Yield                   | TVL Base (est.)         | APY USDC Range | Kematangan              |
| ---------------- | ----------------------------- | ----------------------- | -------------- | ----------------------- |
| **Aave V3**      | Pool lending (monolitik)      | $800M+                  | 2–6% APY       | 3+ tahun, sangat teruji |
| **Morpho Blue**  | P2P + Vault curator           | $1.4B+ (Base USDC saja) | 3–12% APY      | 2+ tahun, audit penuh   |
| **Compound III** | Single-asset market (cUSDCv3) | $200M+                  | 2–5% APY       | 3+ tahun, multi-audit   |

Ketiga protokol ini menggunakan model interest rate yang berbeda sehingga memberikan variasi yield yang ideal untuk melatih model LSTM, karena responnya terhadap perubahan utilization rate dan likuiditas pasar tidaklah identik.

---

## 3. Contract Addresses Lengkap — Base Chain

### 3.1 Aave V3 — Base

Aave V3 menggunakan arsitektur Pool tunggal. Untuk indexing yield USDC sebagai lender (supplier), fokus pada Pool Proxy dan token aUSDC.

| Contract               | Address                                      | Fungsi                                                 |
| ---------------------- | -------------------------------------------- | ------------------------------------------------------ |
| **Pool Proxy (utama)** | `0xa238dd80c259a72e81d7e4664a9801593f98d1c5` | Entry point supply/withdraw, emit `ReserveDataUpdated` |
| PoolAddressesProvider  | `0xe20fCBdBfFC4Dd138cE8b2E6FBb6CB49777ad64D` | Registry alamat kontrak Aave di Base                   |
| **aUSDC (aToken)**     | `0x4e65fe4dba92790696d040ac24aa414708f5c0ab` | Token receipt lender; balance = principal + interest   |
| USDC (underlying)      | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` | Native USDC                                            |
| PoolDataProvider       | `0x2d8A3C5677189723C4cB8873CfC9C8976dfe38b5` | View data rate, supply, borrow per reserve             |
| AaveOracle             | `0x2Cc0Fc26eD4563A5ce5e8bdcfe1A2878676Ae156` | Price feed Chainlink untuk aset di pool                |

#### Events penting untuk diindex dari Aave V3

| Event                | Contract    | Data yang Didapat                                                  |
| -------------------- | ----------- | ------------------------------------------------------------------ |
| `ReserveDataUpdated` | Pool Proxy  | `liquidityRate`, `variableBorrowRate`, `liquidityIndex` (per blok) |
| `Supply`             | Pool Proxy  | `amount`, `onBehalfOf` — untuk tracking arus likuiditas masuk      |
| `Withdraw`           | Pool Proxy  | `amount` — untuk tracking arus likuiditas keluar                   |
| `Transfer` (aUSDC)   | aUSDC token | Mint/burn aToken = supply/withdraw terjadi                         |

#### Cara membaca current APY dari Aave V3

`liquidityRate` dari event `ReserveDataUpdated` adalah dalam format RAY (27 desimal). Konversi ke APY:

```
liquidityRate_RAY / 1e27 = liquidityRate_per_second
APY = (1 + liquidityRate_per_second) ^ (365 * 24 * 3600) - 1
```

---

### 3.2 Morpho Blue — Base

Morpho memiliki arsitektur modular: **MorphoBlue** (core market) + **MetaMorpho Vaults** (managed vaults). Untuk lender USDC, vault-based approach lebih mudah diindeks karena sudah di-aggregate oleh curator.

| Contract                         | Address                                      | Fungsi                                          |
| -------------------------------- | -------------------------------------------- | ----------------------------------------------- |
| **MorphoBlue (core)**            | `0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb` | Core lending protocol; emit semua market events |
| AdaptiveCurveIRM                 | `0x46415998764C29aB2a25CbeA6254146D50D22687` | Interest rate model utama di Base               |
| **Spark USDC Vault**             | `0x7BfA7C4f149E7415b73bdeDfe609237e29CBF34A` | Curated vault USDC oleh SparkDAO                |
| **Blue Chip USDC Vault (Prime)** | `0x8A034f069D59d62a4643ad42E49b846d036468D7` | Curated vault USDC — Blue Chip collateral only  |
| Coinbase/CB USDC Vault           | query via `app.morpho.org/base`              | Vault resmi Coinbase USDC di Base               |
| MetaMorpho Factory V1.1          | `0x1897A8997241C1cD4bD0698647e4EB7213535c24` | Factory untuk semua MetaMorpho vaults           |

#### Events penting untuk diindex dari Morpho

| Event                   | Contract         | Data yang Didapat                                                       |
| ----------------------- | ---------------- | ----------------------------------------------------------------------- |
| `AccrueInterest`        | MorphoBlue core  | `marketId`, `prevBorrowRate`, `interest`, `feeShares` — rate per market |
| `Supply` (market)       | MorphoBlue core  | `marketId`, `assets`, `shares` — deposit ke isolated market             |
| `Deposit` (vault)       | MetaMorpho Vault | `sender`, `assets`, `shares` — deposit ke curated vault                 |
| `UpdateLastTotalAssets` | MetaMorpho Vault | `updatedTotalAssets` — total aset dalam vault setelah yield             |
| `SetFee`                | MetaMorpho Vault | `fee` — perubahan fee structure vault                                   |

#### Cara membaca APY dari Morpho

Dari event `AccrueInterest`, `borrowRate` dalam format per detik. Untuk vault APY, gunakan `totalAssets` sebelum dan sesudah periode waktu tertentu:

```
borrowRate_per_second dari AccrueInterest (WAD = 1e18)
APY_borrow = (1 + borrowRate / 1e18) ^ (365*24*3600) - 1
APY_supply ≈ APY_borrow × utilization_rate × (1 - fee)
```

---

### 3.3 Compound III (Comet) — Base

Compound III menggunakan model single-asset market. Untuk Base, ada dua deployment USDC: **cUSDCv3** (USDC native) dan **cUSDbCv3** (bridged USDC lama). Gunakan **cUSDCv3**.

| Contract                  | Address                                      | Fungsi                                    |
| ------------------------- | -------------------------------------------- | ----------------------------------------- |
| **cUSDCv3 Proxy (utama)** | `0xb125E6687d4313864e53df431d5425969c15Eb2F` | Main Comet USDC market — interact via ini |
| Configurator Proxy        | `0x45939657d1CA34A8FA39A924B71D28Fe8431e581` | Config parameters Comet                   |
| CometRewards              | `0x123964802e6ABabBE1Bc9547D72Ef1B69B00A6b1` | Klaim COMP rewards untuk supplier         |
| cUSDbCv3 (lama)           | `0x9c4ec768c28520B50860ea7a15bd7213a9fF58bf` | Bridged USDC market — sedang deprecated   |
| USDC (base asset)         | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` | Underlying asset dari cUSDCv3             |

#### Events penting untuk diindex dari Compound III

| Event            | Contract      | Data yang Didapat                                           |
| ---------------- | ------------- | ----------------------------------------------------------- |
| `Supply`         | cUSDCv3 Proxy | `from`, `dst`, `amount` — supplier menambah likuiditas      |
| `Withdraw`       | cUSDCv3 Proxy | `src`, `to`, `amount` — supplier menarik likuiditas         |
| `AccrueInterest` | cUSDCv3 Proxy | `baseSupplyIndex`, `baseBorrowIndex` — rate index kumulatif |
| `Transfer`       | cUSDCv3 Proxy | Mint/burn cUSDC shares                                      |

#### Cara membaca APY dari Compound III

Compound III mengekspos `supplyRate` dan `borrowRate` langsung dalam format per detik (`secondsPerYear = 31536000`):

```
supplyRate = comet.getSupplyRate(utilization)  // per second, scale 1e18
APY = (1 + supplyRate / 1e18) ^ 31536000 - 1
```

Atau gunakan fungsi view: `comet.getUtilization()` dan `comet.getSupplyRate(utilization)`.

---

## 4. Data yang Dibutuhkan untuk LSTM

Model LSTM akan memprediksi yield 24–72 jam ke depan berdasarkan historical time-series. Berikut adalah feature engineering yang direkomendasikan.

### 4.1 Primary Features (Per Protokol)

| Feature                | Source              | Update Freq    | Keterangan                                 |
| ---------------------- | ------------------- | -------------- | ------------------------------------------ |
| `supply_apy`           | Event / view call   | Per blok (~2s) | APY current untuk lender USDC              |
| `borrow_apy`           | Event / view call   | Per blok       | Dipengaruhi demand borrower                |
| `utilization_rate`     | Derived / view call | Per blok       | `borrows / totalSupply` — driver utama APY |
| `total_supply_usdc`    | View call / event   | Per blok       | Total likuiditas yang tersedia             |
| `total_borrow_usdc`    | View call / event   | Per blok       | Total pinjaman aktif                       |
| `net_supply_change_1h` | Derived dari events | Per jam        | Net inflow/outflow dalam 1 jam terakhir    |

### 4.2 Secondary / Contextual Features

| Feature                       | Source                  | Keterangan                                           |
| ----------------------------- | ----------------------- | ---------------------------------------------------- |
| `eth_price_usd`               | Chainlink / Pyth oracle | Korelasi dengan borrower demand dan collateral value |
| `btc_price_usd`               | Chainlink / Pyth oracle | Market sentiment proxy                               |
| `usdc_circulating_supply`     | Circle API / onchain    | Makro supply stablecoin                              |
| `base_gas_price_gwei`         | RPC `eth_gasPrice`      | Biaya transaksi mempengaruhi rebalancing frequency   |
| `cross_protocol_apy_spread`   | Derived                 | Selisih APY antar 3 protokol — sinyal arbitrage      |
| `day_of_week` / `hour_of_day` | Timestamp derived       | Seasonal patterns (weekend lower demand, dll)        |
| `protocol_tvl_change_pct`     | DefiLlama API           | Perubahan TVL protocol keseluruhan                   |

### 4.3 Label / Target Variable

| Target                | Deskripsi                                          | Horizon                   |
| --------------------- | -------------------------------------------------- | ------------------------- |
| `supply_apy_t+24h`    | APY di waktu T+24 jam                              | Prediksi jangka pendek    |
| `supply_apy_t+48h`    | APY di waktu T+48 jam                              | Prediksi jangka menengah  |
| `best_protocol_t+24h` | Protokol mana yang yield tertinggi 24 jam ke depan | Klasifikasi untuk routing |
| `apy_spread_t+24h`    | Selisih APY tertinggi vs terendah dalam 24 jam     | Urgensi rebalancing       |

---

## 5. Strategi Pengumpulan Data

### 5.1 Metode Indexing yang Direkomendasikan

Tiga pendekatan bisa dikombinasikan:

- **Option A — The Graph Protocol:** gunakan subgraph yang sudah ada untuk Aave dan Compound III. Endpoint resmi tersedia di https://thegraph.com/explorer/. Paling mudah untuk historical data.
- **Option B — Direct RPC polling:** call view functions (`getReserveData`, `getUtilization`, dll) setiap N blok menggunakan `ethers.js` atau `viem`. Paling real-time dan tidak bergantung third party.
- **Option C — Event indexing via Ponder atau custom Node.js:** listen event `ReserveDataUpdated`, `AccrueInterest` secara stream. Ideal untuk pipeline real-time.

> **Rekomendasi:** Kombinasi Option A (historical backfill, gratis sampai 1 juta query/bulan) + Option B (real-time sampling setiap 10–30 detik untuk live inference).

### 5.2 API Tambahan yang Berguna

| API / Source         | URL                                                        | Data                                           |
| -------------------- | ---------------------------------------------------------- | ---------------------------------------------- |
| DefiLlama Yields API | `https://yields.llama.fi/pools`                            | APY semua protokol realtime, update setiap jam |
| Aave GraphQL         | `https://api.thegraph.com/subgraphs/name/aave/protocol-v3` | Historical reserve data, events                |
| Morpho GraphQL       | `https://blue-api.morpho.org/graphql`                      | Vault APY, market data, historical             |
| Compound III API     | `https://api.compound.finance/api/v2`                      | Historical market data                         |
| Base RPC (public)    | `https://mainnet.base.org`                                 | Direct onchain read, no auth                   |
| Basescan API         | `https://api.basescan.org/api`                             | Historical events, token transfers             |
| Chainlink Feeds Base | `https://data.chain.link/base`                             | ETH/USD, USDC/USD price feeds                  |

---

## 6. Arsitektur Model LSTM

### 6.1 Data Pipeline

Alur data dari onchain ke prediksi:

1. **Ingest:** Polling RPC setiap 30 detik untuk ketiga protokol, event streaming untuk perubahan besar
2. **Normalisasi:** Semua APY dalam format desimal (0.05 = 5%), timestamp UTC, resampling ke interval 15 menit
3. **Feature Engineering:** Hitung utilization rate, spread antar protokol, rolling average 1h/4h/24h
4. **Window Slicing:** Sequence length 96 steps (= 24 jam jika 15min interval) → prediksi 1–48 jam ke depan
5. **Normalization:** MinMaxScaler per feature, fit pada training set saja

### 6.2 Model Architecture (Recommended)

| Layer         | Config                                          | Notes                                        |
| ------------- | ----------------------------------------------- | -------------------------------------------- |
| Input         | Shape: `(96, N_features)`                       | 96 timesteps × jumlah fitur                  |
| LSTM Layer 1  | `units=128, return_sequences=True, dropout=0.2` | Tangkap pola jangka panjang                  |
| LSTM Layer 2  | `units=64, return_sequences=False, dropout=0.2` | Kompresi representasi                        |
| Dense Layer 1 | `units=32, activation=relu`                     | Non-linear mapping                           |
| Output Layer  | `units=3 (1 per protokol), linear`              | Prediksi APY per protokol                    |
| Loss          | Huber loss `(delta=0.01)`                       | Robust terhadap APY outlier saat event besar |
| Optimizer     | Adam, `lr=1e-3` dengan `ReduceLROnPlateau`      |                                              |

```python
import tensorflow as tf

model = tf.keras.Sequential([
    tf.keras.layers.LSTM(128, return_sequences=True, dropout=0.2,
                         input_shape=(96, N_FEATURES)),
    tf.keras.layers.LSTM(64, return_sequences=False, dropout=0.2),
    tf.keras.layers.Dense(32, activation='relu'),
    tf.keras.layers.Dense(3)  # output: [aave_apy, morpho_apy, compound_apy]
])

model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=1e-3),
    loss=tf.keras.losses.Huber(delta=0.01)
)
```

### 6.3 Sistem Keputusan Routing

Setelah LSTM memprediksi APY untuk ketiga protokol, sistem routing menentukan apakah perlu pindah vault:

- Jika `predicted_best_apy > current_apy + threshold` (misal 0.5%): rekomendasikan pindah
- Threshold harus mempertimbangkan gas cost perpindahan (~$0.05–0.2 di Base)
- **Confidence interval:** hanya rekomendasikan pindah jika prediksi LSTM confident (low uncertainty)
- **Cooldown period:** minimal 24 jam antara dua perpindahan untuk menghindari over-trading

```python
def should_rebalance(current_protocol, predictions, current_apy,
                     gas_cost_usd=0.15, threshold_pct=0.005, position_usd=10000):
    best_protocol = max(predictions, key=predictions.get)
    best_apy = predictions[best_protocol]

    # Hitung APY gain dalam dollar per tahun
    apy_gain_annual = (best_apy - current_apy) * position_usd

    # Bandingkan vs gas cost (annualized assuming 1 rebalance)
    if apy_gain_annual > gas_cost_usd and (best_apy - current_apy) > threshold_pct:
        return True, best_protocol
    return False, current_protocol
```

---

## 7. Ringkasan Kontrak yang Perlu Diindex

| Protokol     | Contract Utama   | Address (Base)                               | Event Kunci                        |
| ------------ | ---------------- | -------------------------------------------- | ---------------------------------- |
| Aave V3      | Pool Proxy       | `0xa238dd80c259a72e81d7e4664a9801593f98d1c5` | `ReserveDataUpdated`               |
| Aave V3      | aUSDC Token      | `0x4e65fe4dba92790696d040ac24aa414708f5c0ab` | `Transfer` (mint/burn)             |
| Aave V3      | PoolDataProvider | `0x2d8A3C5677189723C4cB8873CfC9C8976dfe38b5` | View: `getReserveData()`           |
| Morpho Blue  | MorphoBlue Core  | `0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb` | `AccrueInterest`, `Supply`         |
| Morpho Blue  | Spark USDC Vault | `0x7BfA7C4f149E7415b73bdeDfe609237e29CBF34A` | `Deposit`, `UpdateLastTotalAssets` |
| Morpho Blue  | Blue Chip Vault  | `0x8A034f069D59d62a4643ad42E49b846d036468D7` | `Deposit`, `UpdateLastTotalAssets` |
| Compound III | cUSDCv3 Proxy    | `0xb125E6687d4313864e53df431d5425969c15Eb2F` | `AccrueInterest`, `Supply`         |
| All          | USDC (native)    | `0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913` | `Transfer` (monitor arus besar)    |

---

## 8. Pertimbangan Risiko untuk Lender

Sebagai liquidity provider / lender, pertimbangkan risiko berikut:

- **Smart Contract Risk —** Aave memiliki track record paling panjang (4+ tahun), Morpho dan Compound III juga sudah multi-audit tapi lebih muda.
- **Liquidity Risk —** Saat utilization mendekati 100%, withdraw bisa terbatas (terutama di Aave). Compound III punya slope agresif untuk menjaga likuiditas.
- **Oracle Risk —** Kedua Aave dan Morpho bergantung pada Chainlink. Jika oracle manipulasi, lender bisa terpengaruh.
- **APY Volatility —** USDC lending APY bisa berubah dari 2% ke 8% dalam hitungan jam saat ada event pasar besar (likuidasi massal, demand burst). LSTM harus dievaluasi ulang pada kondisi ekstrim.
- **Transaction Cost —** Meski Base murah, rebalancing terlalu sering bisa memakan yield. Perhitungkan net APY setelah gas.

---

> _Dokumen riset ini disiapkan untuk keperluan pengembangan sistem prediksi yield DeFi berbasis LSTM. Semua alamat kontrak harus diverifikasi ulang di [basescan.org](https://basescan.org) sebelum digunakan dalam produksi._
