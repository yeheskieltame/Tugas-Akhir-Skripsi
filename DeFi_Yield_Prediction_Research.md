# DeFi Yield Prediction & Aggregator — Analisis Hasil V2, Perencanaan Perbaikan Model & Indexer

> **Tanggal:** 12 Maret 2026
> **Status:** Draft V2 selesai dijalankan, hasil dianalisis, perencanaan V3 dimulai

---

## Daftar Isi

1. [Ringkasan Eksekutif](#1-ringkasan-eksekutif)
2. [Analisis Hasil Model V2](#2-analisis-hasil-model-v2)
3. [Diagnosis Masalah Utama](#3-diagnosis-masalah-utama)
4. [Faktor Penentu Yield DeFi — Riset Literatur](#4-faktor-penentu-yield-defi--riset-literatur)
5. [Analisis Kekurangan Indexer Saat Ini](#5-analisis-kekurangan-indexer-saat-ini)
6. [Perencanaan Perbaikan Indexer](#6-perencanaan-perbaikan-indexer)
7. [Perencanaan Perbaikan Model V3](#7-perencanaan-perbaikan-model-v3)
8. [Roadmap Implementasi](#8-roadmap-implementasi)

---

## 1. Ringkasan Eksekutif

### Hasil V2 — Fakta Kunci

| Metrik | Nilai | Interpretasi |
|--------|-------|-------------|
| Market dianalisis | 13 dari 15 | 2 excluded (Compound & Spark: tidak punya APY) |
| Rata-rata R² | **-69.24** | Model lebih buruk dari prediksi mean |
| Rata-rata MAPE | **116.05%** | Error prediksi sangat besar |
| Rata-rata Direction Accuracy | **49.1%** | Setara coin flip (50%) |
| Akurasi pemilihan market (backtest) | **5.9%** (1/17) | Hampir selalu salah pilih |
| Model vs Equal Weight (backtest) | +0.04% | Nyaris tidak ada keunggulan |

### Kesimpulan Utama

**Model V2 belum berfungsi dengan baik.** Penyebab utama bukan pada arsitektur LSTM, melainkan pada **kualitas dan kelengkapan data** yang sangat terbatas. Dari seluruh fitur yang digunakan, tidak satupun yang merepresentasikan **utilization rate** — faktor nomor satu penentu yield di lending protocol.

---

## 2. Analisis Hasil Model V2

### 2.1 Performa Per Market

| Market | RMSE | MAE | MAPE% | R² | Dir Acc% | Catatan |
|--------|------|-----|-------|----|---------|--------|
| **usdc_aave** | **0.0072** | **0.0058** | **12.71** | **0.091** | 45.2 | **Terbaik** — satu-satunya R² positif |
| market_0xa066_morpho | 0.0150 | 0.0136 | 20.05 | -3.82 | 48.9 | |
| market_0xdba3_morpho | 0.0250 | 0.0169 | 20.43 | -0.68 | 45.8 | |
| market_0x13c4_morpho | 0.0200 | 0.0182 | 25.20 | -5.62 | 50.0 | |
| market_0x1478_morpho | 0.0320 | 0.0250 | 31.08 | -0.68 | 55.0 | |
| market_0x9103_morpho | 0.0231 | 0.0230 | 31.60 | -80.43 | 55.4 | R² sangat negatif |
| market_0xf7e4_morpho | 0.0149 | 0.0116 | 33.50 | -1.31 | 41.1 | |
| market_0x67eb_morpho | 0.0198 | 0.0168 | 36.14 | -2.56 | 48.6 | |
| market_0x1c21_morpho | 0.0307 | 0.0270 | 39.07 | -10.53 | 54.1 | |
| market_0x8793_morpho | 0.0370 | 0.0309 | 45.21 | -17.84 | 47.8 | |
| market_0x7fc4_morpho | 0.0116 | 0.0101 | 93.94 | -0.35 | 58.9 | MAPE tinggi, RMSE rendah |
| market_0xa60e_morpho | 0.0243 | 0.0168 | 149.98 | 0.39 | 39.1 | R² positif tapi Dir Acc buruk |
| **market_0xdb0b_morpho** | **0.8311** | **0.5506** | **969.75** | **-776.79** | 48.4 | **Outlier ekstrem** |

### 2.2 Perbandingan Arsitektur

| Market | Vanilla LSTM (RMSE) | Attention LSTM (RMSE) | Pemenang |
|--------|--------------------|-----------------------|----------|
| usdc_aave | 0.0365 | **0.0072** | Attention |
| market_0xdba3_morpho | 0.0946 | **0.0250** | Attention |
| market_0x8793_morpho | **0.0191** | 0.0370 | Vanilla |

Attention LSTM menang 2/3. Namun perlu dicatat bahwa kedua model sama-sama menghasilkan R² negatif, menunjukkan masalah bukan di arsitektur.

### 2.3 Walk-Forward Cross-Validation

| Market | Fold 1 RMSE | Fold 2 RMSE | Rata-rata RMSE |
|--------|-------------|-------------|----------------|
| usdc_aave | 0.0414 | 0.0130 | 0.0272 |
| market_0xdba3_morpho | 0.1430 | 0.2827 | 0.2129 |
| market_0x8793_morpho | 0.0610 | 0.0369 | 0.0489 |

CV menunjukkan variabilitas tinggi antar fold — model tidak stabil.

### 2.4 Backtesting

| Strategi | Final Capital | Return% | Annualized% | Sharpe |
|----------|--------------|---------|-------------|--------|
| Model Strategy | 100,302 | +0.30 | 6.49 | 69.5 |
| Oracle | 100,430 | +0.43 | 9.24 | 267.4 |
| Hold Best | 100,423 | +0.42 | 9.08 | 313.2 |
| Equal Weight | 100,265 | +0.26 | 5.68 | 390.6 |

- Period backtest sangat pendek (17 hari) — hasil tidak reliabel
- Model **kalah** dari Hold Best dan Oracle
- Model hanya sedikit mengalahkan Equal Weight (+0.04%)
- Akurasi pemilihan market: **1/17 (5.9%)** — hampir selalu salah

### 2.5 Masalah pada Forecast

- **Prediksi negatif** muncul: market_0x1c21_morpho H+1 = -1.52% (APY tidak bisa negatif)
- market_0xdb0b_morpho forecast 34.78% di H+7 — tidak masuk akal mengingat market hampir dormant
- Ketidakstabilan antar horizon (H+1 vs H+7 bisa berbeda sangat jauh)

---

## 3. Diagnosis Masalah Utama

### 3.1 Masalah Data (Paling Kritis)

#### A. Tidak Ada Utilization Rate
Ini adalah masalah **paling fundamental**. Yield di lending protocol ditentukan secara algoritmik oleh utilization rate melalui interest rate curve. Tanpa data ini, model mencoba memprediksi output dari fungsi tanpa mengetahui input utamanya.

```
Supply APY = f(Utilization Rate, Interest Rate Curve Parameters)
```

Data yang ada saat ini hanya menangkap **efek** (APY berubah), bukan **penyebab** (utilization berubah).

#### B. Tidak Ada TVL (Total Value Locked) dan Total Borrowed
- Aave: hanya ada rate updates, tidak ada total supply/borrow
- Morpho: hanya ada borrow rate, tidak ada total supply/borrow
- Compound: tidak ada rate data sama sekali
- Tanpa TVL dan total borrowed, utilization rate tidak bisa dihitung

#### C. Tidak Ada Data Harga (BTC/ETH)
V1 menggunakan harga BTC/ETH dari Yahoo Finance. V2 tidak memasukkan data harga sama sekali. Padahal pergerakan harga crypto adalah pemicu utama perubahan borrowing behavior.

#### D. Data Compound Tidak Bisa Dipakai
Compound hanya mencatat Supply/Withdraw events tanpa rate data — sehingga excluded dari model.

#### E. Morpho Hanya Borrow APY
Morpho Blue hanya mencatat `borrow_apy` melalui `AccrueInterest` event. Supply APY tidak tersedia langsung. Untuk yield aggregator, yang relevan untuk depositor adalah supply APY.

### 3.2 Masalah Model

#### A. R² Negatif di 12/13 Market
R² negatif berarti model **lebih buruk dari prediksi mean** (garis horizontal). Ini menunjukkan model menangkap noise, bukan signal.

#### B. Direction Accuracy ~50% = Coin Flip
Model tidak bisa menentukan apakah yield akan naik atau turun — kemampuan paling basic yang dibutuhkan.

#### C. Outlier Tidak Ditangani
market_0xdb0b_morpho memiliki APY range 0.06% - 800% dengan standar deviasi 102%. Market ini mendistorsi rata-rata metrik dan merusak cross-market features.

#### D. Fitur Tautologis
`target_apy` dimasukkan sebagai fitur sekaligus target. `apy_ma_7d` dan `apy_ma_14d` secara inheren berkorelasi tinggi dengan target (>0.79). Model bisa jadi hanya "meng-copy" nilai APY terakhir.

#### E. Output Tidak Di-clip
Prediksi bisa negatif (APY < 0%) — secara domain knowledge tidak mungkin terjadi.

### 3.3 Masalah Eksperimen

- Backtest hanya **17 hari** — terlalu pendek untuk kesimpulan valid
- Tidak ada baseline comparison dengan naive predictor (carry-forward APY)
- Tidak ada perbandingan dengan model non-LSTM (XGBoost, dll)

---

## 4. Faktor Penentu Yield DeFi — Riset Literatur

### 4.1 Faktor #1: Utilization Rate (Paling Dominan)

Yield di lending protocol ditentukan secara **deterministik** oleh utilization rate melalui interest rate curve.

```
Utilization Rate (U) = Total Borrowed / Total Supplied

# AAVE V3: Piecewise Linear "Kink" Model
Jika U <= U_optimal (80-90%):
    Borrow Rate = R_base + (R_slope1 × U)
Jika U > U_optimal:
    Borrow Rate = R_base + (R_slope1 × U_optimal) + (R_slope2 × (U - U_optimal))

Supply Rate = Borrow Rate × U × (1 - Reserve Factor)
```

**Contoh konkret (AAVE USDC di Base):**
- U_optimal = 90%, R_slope1 = 6%, R_slope2 = 60%
- Utilization 70% → Supply APY ~4%
- Utilization 91% → Supply APY **~10%** (melonjak karena melewati kink)
- Utilization 95% → Supply APY **~20%+** (slope sangat curam)

**Morpho Blue: AdaptiveCurveIRM**
- Tidak menggunakan kink model statis
- Rate terus beradaptasi berdasarkan target utilization 90%
- Jika utilization > 90%: seluruh kurva bergeser ke atas (rates naik)
- Jika utilization < 90%: seluruh kurva bergeser ke bawah (rates turun)
- IRM bersifat immutable per market — tidak bisa diubah setelah market dibuat

> **Sumber:** [RareSkills: AAVE V3 Interest Rate Model](https://rareskills.io/post/aave-interest-rate-model), [Morpho Docs: Interest Rate Model](https://docs.morpho.org/learn/concepts/irm/)

### 4.2 Faktor #2: Harga BTC/ETH dan Volatilitas

Mekanisme pengaruh harga crypto terhadap lending yield:

```
Harga Naik (Bull Market)
    → User deposit ETH/BTC sebagai collateral
    → Borrow stablecoin (USDC) untuk leverage long
    → Utilization naik → Supply APY naik

Harga Turun Tajam
    → LTV ratio melewati liquidation threshold
    → Cascading liquidations
    → Borrower dipaksa repay → Utilization drop mendadak
    → Supply APY crash ke hampir 0%

Volatilitas Tinggi (tanpa arah jelas)
    → Demand hedging meningkat → Borrowing naik
    → Risk premium meningkat → Rates naik
```

> **Sumber:** Bank of Canada Working Paper (2025): Liquidation Mechanisms and Price Impacts in DeFi, OECD Report: DeFi Liquidations — Volatility and Liquidity

### 4.3 Faktor #3: TVL vs Total Borrowed

```
TVL naik lebih cepat dari borrowing → Utilization turun → Yield turun
Borrowing naik lebih cepat dari TVL → Utilization naik → Yield naik
```

- Rata-rata utilization across lending protocols: ~29% (2023) → ~36% (2025)
- Range sehat: 65-80% untuk stablecoin
- Di atas U_optimal: yield melonjak exponensial

### 4.4 Faktor #4: Cross-Protocol Competition

- Rates di satu protocol mempengaruhi capital flows ke protocol lain
- Jika Aave rates naik di atas Morpho → capital berpindah ke Aave
- Yield farming aggregator otomatis memindahkan dana, menyeimbangkan rates

### 4.5 Faktor #5: Governance dan Parameter Changes

- Reserve factor, kink point, slope parameters bisa diubah oleh governance
- Perubahan ini menyebabkan discontinuity pada time series
- Jarang terjadi (bulanan), tapi dampaknya signifikan

### 4.6 Referensi Riset: LSTM vs Ensemble Methods untuk DeFi

**Paper: "Benchmarking Classical and Quantum Models for DeFi Yield Prediction" (arXiv:2508.02685, 2025)**

Dataset: 28 Curve Finance pools, ~1,460 observasi per pool.

| Model | Test MAE | Direction Accuracy |
|-------|----------|-------------------|
| **Random Forest** | **1.77** | 71.36% |
| **XGBoost** | 1.80 | **71.57%** |
| LSTM (2 layer, 64 hidden) | 2.57 | 51.22% |
| Transformer | 2.31 | 49.79% |

**Temuan kunci:** Classical ensemble (XGBoost, Random Forest) **secara signifikan mengalahkan** LSTM dan Transformer pada data tabular DeFi. Namun, LSTM tetap bisa digunakan sebagai **komponen** dalam sistem hybrid.

**Implikasi untuk Tugas Akhir:**
- LSTM sebagai requirement Tugas Akhir tetap valid, tapi perlu diposisikan sebagai salah satu eksperimen
- Bandingkan dengan XGBoost/LightGBM sebagai baseline
- Feature engineering yang baik lebih penting dari arsitektur model

> **Sumber lain:** [Cross-Chain Event-Driven Data Infrastructure for Aave Protocol Analytics](https://arxiv.org/html/2512.11363v1), Comprehensive review of 187 studies (2020-2024) on DL for financial forecasting

---

## 5. Analisis Kekurangan Indexer Saat Ini

### 5.1 Arsitektur Indexer

```
Blockchain (Base) → Envio HyperSync → EventHandlers.ts → PostgreSQL → Hasura GraphQL → Export CSV
```

- **Framework:** Envio (TypeScript)
- **Database:** PostgreSQL v17.5 (port 5433)
- **Query Layer:** Hasura GraphQL Engine v2.43.0 (port 8080)
- **Network:** Base Chain (ID 8453), start block 2,357,134

### 5.2 Smart Contract yang Di-Index Saat Ini

| Protokol | Address | Events Ditangkap |
|----------|---------|-----------------|
| AAVE V3 Pool | `0xa238Dd80C259a72e81d7e4664a9801593F98d1c5` | ReserveDataUpdated, Supply, Withdraw |
| Morpho Blue | `0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb` | AccrueInterest, Supply, Withdraw |
| Spark Vault (MetaMorpho) | `0x7BfA7C4f149E7415b73bdeDfe609237e29CBF34A` | Deposit, Withdraw, UpdateLastTotalAssets |
| Blue Chip Vault (MetaMorpho) | `0x8A034f069D59d62a4643ad42E49b846d036468D7` | Deposit, Withdraw, UpdateLastTotalAssets |
| Compound III (cUSDCv3) | `0xb125E6687d4313864e53df431d5425969c15Eb2F` | Supply, Withdraw, AbsorbCollateral |

### 5.3 Matriks Ketersediaan Data

| Data | Aave | Morpho | Compound | Spark Vault |
|------|------|--------|----------|-------------|
| Supply APY | Ya (liquidityRate) | Tidak | Tidak | Tidak |
| Borrow APY | Ya (variableBorrowRate) | Ya (prevBorrowRate) | Tidak | Tidak |
| Supply/Withdraw Volume | Ya | Ya | Ya | Ya |
| Liquidation Events | Tidak | Tidak | Ya | N/A |
| TVL Snapshot | Tidak | Tidak | Tidak | Ya (totalAssets) |
| Total Borrowed | Tidak | Tidak | Tidak | N/A |
| Utilization Rate | Tidak | Tidak | Tidak | N/A |
| Borrow/Repay Events | Tidak | Tidak | Tidak | N/A |

### 5.4 Gap Analysis — Data yang HILANG

#### KRITIKAL (Langsung mempengaruhi kemampuan prediksi)

| Gap | Dampak | Prioritas |
|-----|--------|-----------|
| **Tidak ada utilization rate** | Tidak bisa memodelkan fungsi yield | P0 |
| **Tidak ada total supply/borrow** | Tidak bisa menghitung utilization | P0 |
| **Compound tidak punya rate data** | Protocol ke-2 terbesar excluded | P0 |
| **Morpho tidak punya supply APY** | Target prediksi salah (borrow ≠ supply) | P0 |
| **Tidak ada data harga BTC/ETH** | Kehilangan faktor penting | P1 |

#### PENTING (Meningkatkan kualitas prediksi)

| Gap | Dampak | Prioritas |
|-----|--------|-----------|
| Tidak ada Borrow event (Aave & Morpho) | Tidak bisa hitung volume borrowing | P1 |
| Tidak ada Repay event (Aave & Morpho) | Tidak bisa hitung repayment | P1 |
| Tidak ada Liquidation event (Aave & Morpho) | Kehilangan signal volatilitas | P1 |
| Hanya 1 Compound market (USDC) | Ada juga cWETHv3 dan cUSDbCv3 | P2 |
| Tidak ada collateral data | Tidak bisa model risk | P2 |

#### NICE TO HAVE

| Gap | Dampak | Prioritas |
|-----|--------|-----------|
| Flash loan events | Indicator market stress | P3 |
| Governance parameter changes | Explain discontinuities | P3 |
| Gas price data | L1 interaction behavior | P3 |

### 5.5 Masalah pada Export Script

- `utilizationRate` field ada di schema `HourlyYieldSnapshot` tapi **selalu bernilai 0** (tidak pernah di-compute)
- `totalSupplyUSD` dan `totalBorrowUSD` di schema tapi juga **selalu 0**
- Export per-market menghitung volume dari events tapi bukan state (TVL)
- `liquidity_index` di Aave disimpan sebagai string (menyebabkan error aggregasi di model)

---

## 6. Perencanaan Perbaikan Indexer

### 6.1 Strategi: Event Indexing + Periodic State Polling

Event indexing saja **tidak cukup** untuk mendapatkan TVL dan utilization rate, karena:
- TVL adalah **state** (snapshot), bukan event
- Events hanya mencatat **delta** (perubahan), bukan **total**

**Solusi: Dual approach**
1. **Event indexing** untuk rate changes, flows, dan liquidations (real-time)
2. **Periodic state polling** via contract view functions setiap 1 jam untuk TVL, total supply, total borrow, utilization

### 6.2 Smart Contracts & Events yang Perlu Di-Index

#### A. AAVE V3 — Events yang Perlu Ditambahkan

**Contract: Pool (`0xa238Dd80C259a72e81d7e4664a9801593F98d1c5`)**

| Event | Status | Fungsi |
|-------|--------|--------|
| `ReserveDataUpdated` | Sudah ada | Rate snapshots |
| `Supply` | Sudah ada | Supply flow |
| `Withdraw` | Sudah ada | Withdraw flow |
| **`Borrow`** | **Perlu tambah** | Borrow flow — kunci untuk volume borrowing |
| **`Repay`** | **Perlu tambah** | Repay flow — kunci untuk mendeteksi deleveraging |
| **`LiquidationCall`** | **Perlu tambah** | Liquidation events — signal volatilitas tinggi |
| `FlashLoan` | Opsional | Market stress indicator |

**Signature events baru:**
```solidity
event Borrow(
    address indexed reserve,
    address user,
    address indexed onBehalfOf,
    uint256 amount,
    uint8 interestRateMode,    // 1=stable, 2=variable
    uint256 borrowRate,
    uint16 indexed referralCode
);

event Repay(
    address indexed reserve,
    address indexed user,
    address indexed repayer,
    uint256 amount,
    bool useATokens
);

event LiquidationCall(
    address indexed collateralAsset,
    address indexed debtAsset,
    address indexed user,
    uint256 debtToCover,
    uint256 liquidatedCollateralAmount,
    address liquidator,
    bool receiveAToken
);
```

**View functions untuk periodic polling (KRITIS):**
```solidity
// Dari Pool contract — panggil getReserveData(address asset) untuk USDC
struct ReserveData {
    uint256 totalAToken;         // Total supplied
    uint256 totalStableDebt;     // Total stable borrow
    uint256 totalVariableDebt;   // Total variable borrow
    uint256 liquidityRate;       // Current supply APY
    uint256 variableBorrowRate;  // Current borrow APY
    uint256 liquidityIndex;
    // ... more fields
}
```

#### B. Compound III — Events yang Perlu Ditambahkan

**Contract: cUSDCv3 (`0xb125E6687d4313864e53df431d5425969c15Eb2F`)**

| Event | Status | Fungsi |
|-------|--------|--------|
| `Supply` | Sudah ada | Supply flow |
| `Withdraw` | Sudah ada | Withdraw flow |
| `AbsorbCollateral` | Sudah ada | Liquidation |
| **`SupplyCollateral`** | **Perlu tambah** | Collateral supply |
| **`WithdrawCollateral`** | **Perlu tambah** | Collateral withdraw |
| **`AbsorbDebt`** | **Perlu tambah** | Debt absorption detail |

**View functions yang KRITIS — satu-satunya cara mendapatkan rate data Compound:**
```solidity
function getUtilization() public view returns (uint);
function getSupplyRate(uint utilization) public view returns (uint64);
function getBorrowRate(uint utilization) public view returns (uint64);
function totalSupply() external view returns (uint256);
function totalBorrow() external view returns (uint256);
function baseTrackingSupplySpeed() external view returns (uint);   // COMP rewards
function baseTrackingBorrowSpeed() external view returns (uint);   // COMP rewards
```

> **Penting:** Compound III **tidak punya event untuk rate changes**. Periodic polling adalah satu-satunya cara.

#### C. Morpho Blue — Events yang Perlu Ditambahkan

**Contract: Morpho (`0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb`)**

| Event | Status | Fungsi |
|-------|--------|--------|
| `AccrueInterest` | Sudah ada | Rate updates |
| `Supply` | Sudah ada | Supply flow |
| `Withdraw` | Sudah ada | Withdraw flow |
| **`Borrow`** | **Perlu tambah** | Borrow flow |
| **`Repay`** | **Perlu tambah** | Repay flow |
| **`SupplyCollateral`** | **Perlu tambah** | Collateral supply |
| **`WithdrawCollateral`** | **Perlu tambah** | Collateral withdraw |
| **`Liquidate`** | **Perlu tambah** | Liquidation events + bad debt |
| **`CreateMarket`** | **Perlu tambah** | New market creation |

**Signature events baru:**
```solidity
event Borrow(bytes32 indexed id, address caller, address indexed onBehalf,
             address indexed receiver, uint256 assets, uint256 shares);

event Repay(bytes32 indexed id, address indexed caller,
            address indexed onBehalf, uint256 assets, uint256 shares);

event Liquidate(bytes32 indexed id, address indexed caller,
                address indexed borrower, uint256 repaidAssets,
                uint256 repaidShares, uint256 seizedAssets,
                uint256 badDebtAssets, uint256 badDebtShares);
```

**View functions untuk periodic polling:**
```solidity
// Morpho Blue — per market state
function market(bytes32 id) external view returns (
    uint128 totalSupplyAssets,
    uint128 totalSupplyShares,
    uint128 totalBorrowAssets,
    uint128 totalBorrowShares,
    uint128 lastUpdate,
    uint128 fee
);
// Utilization = totalBorrowAssets / totalSupplyAssets
```

#### D. Chainlink Price Feeds — Tambahan Baru

| Asset | Price Feed Address (Base) |
|-------|--------------------------|
| ETH/USD | `0x71041dddad3595F9CEd3DcCFBe3D1F4b0a16Bb70` |
| BTC/USD | `0x64c911996D3c6aC71f9b455B1E8E7266BcbD848F` |

**Event:**
```solidity
event AnswerUpdated(int256 indexed current, uint256 indexed roundId, uint256 updatedAt);
```

### 6.3 Schema Database Baru yang Diusulkan

```graphql
# === ENTITIES BARU ===

# State snapshot per jam (dari periodic polling)
type HourlyStateSnapshot @entity {
  id: ID!
  protocol: String! @index
  marketId: String @index
  hourTimestamp: BigInt! @index
  totalSupplyUSD: BigDecimal!
  totalBorrowUSD: BigDecimal!
  utilizationRate: BigDecimal!
  supplyAPY: BigDecimal!
  borrowAPY: BigDecimal!
  rewardSupplyAPY: BigDecimal    # Compound COMP rewards
  rewardBorrowAPY: BigDecimal
  blockNumber: BigInt!
}

# Borrow/Repay events
type BorrowRepayEvent @entity {
  id: ID!
  protocol: String! @index
  marketId: String @index
  eventType: String!             # "borrow" | "repay"
  user: String!
  amount: BigDecimal!
  timestamp: BigInt! @index
  blockNumber: BigInt!
  transactionHash: String!
}

# Liquidation events (semua protocol)
type LiquidationEvent @entity {
  id: ID!
  protocol: String! @index
  marketId: String @index
  liquidator: String!
  borrower: String!
  debtRepaid: BigDecimal!
  collateralSeized: BigDecimal!
  badDebt: BigDecimal
  timestamp: BigInt! @index
  blockNumber: BigInt!
  transactionHash: String!
}

# Price feeds
type PriceUpdate @entity {
  id: ID!
  asset: String! @index
  priceUSD: BigDecimal!
  timestamp: BigInt! @index
  blockNumber: BigInt!
}
```

### 6.4 Implementasi Periodic State Polling

Envio tidak mendukung periodic polling secara native. **Rekomendasi: Cron job terpisah.**

```typescript
// poll-state.ts — jalankan setiap jam via cron atau setInterval
async function pollAllProtocols() {
    const provider = new ethers.JsonRpcProvider(BASE_RPC_URL);

    // 1. Poll AAVE
    const aavePool = new ethers.Contract(AAVE_POOL, AAVE_ABI, provider);
    const reserveData = await aavePool.getReserveData(USDC_ADDRESS);
    // totalSupply, totalBorrow, liquidityRate, variableBorrowRate

    // 2. Poll Compound III
    const comet = new ethers.Contract(COMPOUND_COMET, COMET_ABI, provider);
    const util = await comet.getUtilization();
    const supplyRate = await comet.getSupplyRate(util);
    const borrowRate = await comet.getBorrowRate(util);
    const totalSupply = await comet.totalSupply();
    const totalBorrow = await comet.totalBorrow();

    // 3. Poll Morpho Blue (per market)
    const morpho = new ethers.Contract(MORPHO_BLUE, MORPHO_ABI, provider);
    for (const marketId of MORPHO_MARKET_IDS) {
        const marketState = await morpho.market(marketId);
        // totalSupplyAssets, totalBorrowAssets → utilization
    }

    // 4. Poll Chainlink prices
    const ethFeed = new ethers.Contract(ETH_USD_FEED, CHAINLINK_ABI, provider);
    const latestRound = await ethFeed.latestRoundData();
    // price, timestamp

    // Insert ke PostgreSQL via Hasura mutation atau direct SQL
}
```

### 6.5 Ringkasan Perubahan Indexer

| Komponen | Sekarang | Target |
|----------|----------|--------|
| Events ditangkap | 12 events | **24+ events** |
| Protokol dengan rate data | 2 (Aave, Morpho partial) | **3 (+ Compound via polling)** |
| TVL tracking | Hanya Spark Vault | **Semua protocol** |
| Utilization rate | Tidak ada | **Semua protocol, per jam** |
| Liquidation data | Hanya Compound | **Semua protocol** |
| Borrow/Repay events | Tidak ada | **Aave + Morpho** |
| Data harga | Tidak ada | **ETH/USD + BTC/USD** |
| Supply APY coverage | Hanya Aave | **Aave + Compound** (Morpho dihitung) |

---

## 7. Perencanaan Perbaikan Model V3

### 7.1 Perbaikan Data (Prioritas Tertinggi)

| Langkah | Dampak yang Diharapkan |
|---------|----------------------|
| Tambahkan utilization rate sebagai fitur | **Paling besar** — ini input utama yield function |
| Tambahkan TVL dan total borrowed | Memungkinkan model memahami kapasitas pasar |
| Tambahkan data harga BTC/ETH + volatilitas | Menangkap faktor makro yang drive borrowing demand |
| Tambahkan volume borrow dan repay | Indikator leading untuk perubahan utilization |
| Tambahkan liquidation events | Signal volatilitas tinggi dan rate resets |

### 7.2 Perbaikan Feature Engineering

**Fitur baru yang harus ditambahkan:**

```python
# === FITUR UTILIZATION (PALING PENTING) ===
'utilization_rate'              # U = total_borrowed / total_supply
'utilization_ma_7d'             # Moving average utilization
'utilization_change'            # Delta utilization harian
'distance_to_kink'              # U - U_optimal (seberapa dekat ke kink)
'above_kink'                    # Binary: apakah di atas kink
'utilization_acceleration'      # d²U/dt² — percepatan perubahan

# === FITUR HARGA & VOLATILITAS ===
'price_eth'                     # Harga ETH
'price_btc'                     # Harga BTC
'price_change_eth_1d'           # Return 1 hari
'price_change_eth_7d'           # Return 7 hari
'volatility_eth_7d'             # Rolling std 7 hari
'volatility_eth_30d'            # Rolling std 30 hari
'max_drawdown_eth_7d'           # Max drawdown 7 hari terakhir

# === FITUR VOLUME BORROWING ===
'borrow_volume_usdc'            # Volume borrow harian
'repay_volume_usdc'             # Volume repay harian
'net_borrow_flow'               # borrow - repay
'borrow_supply_ratio'           # borrow_volume / supply_volume

# === FITUR LIQUIDATION ===
'liquidation_count'             # Jumlah liquidation per hari
'liquidation_volume_usdc'       # Total value liquidated
'liquidation_spike'             # Binary: liquidation > 2x rata-rata

# === FITUR CROSS-MARKET (DIPERBAIKI) ===
'mean_utilization_all'          # Rata-rata utilization semua market
'utilization_rank'              # Rank utilization market ini
'rate_spread_vs_aave'           # Spread APY vs Aave (benchmark)
```

### 7.3 Perbaikan Arsitektur Model

#### A. Hapus Target dari Fitur Input
`target_apy` **tidak boleh** menjadi fitur. Gunakan hanya derived features (MA, std, change).

#### B. Clip Output ke Range Valid
```python
outputs = Dense(horizon, activation='sigmoid', name='output')(x)
outputs = Lambda(lambda x: x * 0.50)(outputs)  # clip ke 0-50%
```

#### C. Tambahkan Naive Baseline
```python
# Baseline: carry forward APY terakhir
naive_pred = np.repeat(last_known_apy, HORIZON)
# Semua model HARUS mengalahkan ini
```

#### D. Eksperimen Arsitektur Tambahan

```
Model A: Vanilla LSTM (baseline)
Model B: Stacked BiLSTM + Temporal Attention (current)
Model C: LSTM + XGBoost Hybrid
    - LSTM menghasilkan embedding dari sequence
    - XGBoost melakukan prediksi final dari embedding + fitur tabular
Model D: Multi-Input LSTM
    - Input 1: time series fitur per market (LSTM)
    - Input 2: cross-market features (Dense)
    - Input 3: harga crypto (LSTM terpisah)
    - Concatenate → Dense → Output
```

### 7.4 Perbaikan Evaluasi

| Perbaikan | Detail |
|-----------|--------|
| Tambah naive baseline | "APY besok = APY hari ini" — model harus mengalahkan ini |
| Perpanjang backtest | Minimal 90 hari, idealnya 6+ bulan |
| Tambah XGBoost comparison | Sesuai temuan riset terbaru |
| Filter outlier markets | Exclude/cap market_0xdb0b_morpho (APY 0-800%) |
| Evaluasi per horizon | Report metrik terpisah untuk H+1, H+3, H+7 |
| Statistical significance | Gunakan paired t-test untuk bandingkan model |

### 7.5 Perbaikan Preprocessing

```python
# 1. Capping APY outlier
df['target_apy'] = df['target_apy'].clip(upper=0.50)  # Cap di 50%

# 2. Exclude dormant markets (mean tx_count < 1/hari)

# 3. Gunakan log-transform untuk volume features (skewed distribution)
df['log_volume'] = np.log1p(df['total_volume'])

# 4. Pertimbangkan resample ke 6-jam (sesuai riset benchmark) alih-alih daily
RESAMPLE_FREQ = '6H'  # 4 observasi per hari, lebih banyak data training
```

---

## 8. Roadmap Implementasi

### Phase 1: Perbaikan Indexer (1-2 minggu)

```
Minggu 1:
├── Tambah events baru ke config.yaml
│   ├── Aave: Borrow, Repay, LiquidationCall
│   ├── Morpho: Borrow, Repay, Liquidate, SupplyCollateral, WithdrawCollateral
│   └── Compound: SupplyCollateral, WithdrawCollateral, AbsorbDebt
├── Update EventHandlers.ts untuk handle events baru
├── Update schema.graphql dengan entities baru
└── Re-index dari block awal

Minggu 2:
├── Implementasi periodic state polling (cron job)
│   ├── Poll TVL, utilization, rates setiap jam
│   ├── Aave: getReserveData()
│   ├── Compound: getUtilization(), getSupplyRate(), getBorrowRate()
│   └── Morpho: market() per market ID
├── Tambahkan Chainlink price feed indexing (ETH/USD, BTC/USD)
├── Update export script untuk include data baru
└── Validasi: semua kolom yang dibutuhkan model terisi
```

### Phase 2: Perbaikan Data & Feature Engineering (3-5 hari)

```
├── Export dataset baru dari indexer yang diperbaiki
├── Tambahkan utilization rate features
├── Tambahkan harga BTC/ETH + volatilitas features
├── Tambahkan borrow/repay volume features
├── Tambahkan liquidation features
├── Hapus target_apy dari fitur input
├── Implementasi outlier capping
└── Validasi: korelasi utilization vs APY harus tinggi (>0.7)
```

### Phase 3: Model V3 (1 minggu)

```
├── Implementasi naive baseline (carry-forward)
├── Implementasi XGBoost baseline
├── Perbaiki LSTM:
│   ├── Hapus target dari fitur
│   ├── Clip output ke range valid
│   ├── Multi-input architecture
│   └── Tune hyperparameters
├── Implementasi LSTM + XGBoost hybrid
├── Evaluasi komprehensif:
│   ├── Semua model vs naive baseline
│   ├── Per-horizon metrics
│   └── Extended backtest (90+ hari)
└── Finalisasi model terbaik
```

### Phase 4: Finalisasi Tugas Akhir (3-5 hari)

```
├── Notebook final dengan struktur akademik lengkap
├── Analisis hasil dan pembahasan
├── Limitasi dan future work
└── Dokumentasi
```

---

### Target Metrik V3

| Metrik | V2 (Saat Ini) | Target V3 | Catatan |
|--------|--------------|-----------|--------|
| R² (best market) | 0.09 | > 0.60 | Dengan utilization rate sebagai fitur |
| R² (rata-rata) | -69.24 | > 0.30 | Setelah exclude outlier markets |
| MAPE (best market) | 12.71% | < 10% | Aave sudah dekat |
| MAPE (rata-rata) | 116.05% | < 25% | Setelah perbaikan data |
| Direction Accuracy | 49.1% | > 65% | Riset benchmark: 71% dengan XGBoost |
| Backtest outperformance | +0.04% | > +1.0% | Vs Equal Weight |
| Market selection accuracy | 5.9% | > 40% | Dari 1/17 ke ~7/17 |

---

> **Catatan Akhir:** Perbaikan terbesar akan datang dari **data yang lebih lengkap** (terutama utilization rate), bukan dari arsitektur model yang lebih kompleks. Prinsip "garbage in, garbage out" berlaku sepenuhnya di sini. Prioritaskan perbaikan indexer sebelum eksperimen model lanjutan.
