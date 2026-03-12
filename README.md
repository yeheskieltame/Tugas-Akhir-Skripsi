# DeFi Yield Prediction & Aggregator

**Tugas Akhir / Skripsi — Yeheskiel Yunus Tame**

Sistem prediksi yield untuk pasar DeFi lending di jaringan Base menggunakan LSTM (Long Short-Term Memory). Mencakup on-chain data indexer, model prediksi, dan strategi yield aggregator lintas protokol.

---

## Daftar Isi

- [Gambaran Umum](#gambaran-umum)
- [Struktur Proyek](#struktur-proyek)
- [Protokol yang Dicakup](#protokol-yang-dicakup)
- [Arsitektur Sistem](#arsitektur-sistem)
- [Cara Menjalankan](#cara-menjalankan)
- [Status Pengembangan](#status-pengembangan)
- [Kontribusi](#kontribusi)
- [Lisensi](#lisensi)

---

## Gambaran Umum

Proyek ini membangun pipeline end-to-end untuk memprediksi yield (APY) pada pasar DeFi lending:

1. **On-chain Indexer** — Mengindex event dari smart contract DeFi di Base network menggunakan Envio framework, menyimpan data ke PostgreSQL.
2. **Data Export** — Script untuk mengekspor data hourly per market ke CSV.
3. **Model Prediksi** — LSTM-based model untuk memprediksi APY 7 hari ke depan.
4. **Yield Aggregator** — Strategi otomatis yang merekomendasikan alokasi optimal lintas market berdasarkan prediksi model.

## Struktur Proyek

```
Tugas-Akhir/
|
|-- defi-yield-indexer/          # On-chain event indexer (Envio + TypeScript)
|   |-- src/
|   |   |-- EventHandlers.ts    # Handler untuk setiap blockchain event
|   |-- schema.graphql           # Definisi entity database
|   |-- config.yaml              # Konfigurasi contract address & events
|   |-- scripts/
|   |   |-- export-per-market.ts # Export data per market ke CSV
|   |-- exported_data/
|       |-- per_market/          # Dataset CSV per market (hourly)
|
|-- Dataset/                     # Dataset lama (V1, daily, 3 protokol)
|
|-- Draft_Model/
|   |-- Tugas_Akhir_Yield_Agregator_V1.ipynb   # Model V1 (3 protokol, daily)
|   |-- Tugas_Akhir_Yield_Agregator_V2.ipynb   # Model V2 (15 market, hourly)
|
|-- DeFi_Yield_Prediction_Research.md   # Analisis hasil & perencanaan V3
|-- README.md
```

## Protokol yang Dicakup

| Protokol | Tipe | Contract Address (Base) |
|----------|------|------------------------|
| AAVE V3 | Lending Pool | `0xa238Dd80C259a72e81d7e4664a9801593F98d1c5` |
| Compound III | Lending (cUSDCv3) | `0xb125E6687d4313864e53df431d5425969c15Eb2F` |
| Morpho Blue | Lending (12 market) | `0xBBBBBbbBBb9cC5e90e3b3Af64bdAF62C37EEFFCb` |
| Spark Vault | MetaMorpho Vault | `0x7BfA7C4f149E7415b73bdeDfe609237e29CBF34A` |

Semua market menggunakan USDC sebagai base asset di jaringan Base (Chain ID: 8453).

## Arsitektur Sistem

```
Base Network (on-chain)
    |
    v
Envio HyperSync (event indexer)
    |
    v
EventHandlers.ts (parse & compute derived fields)
    |
    v
PostgreSQL (raw event storage)
    |
    v
Hasura GraphQL (query layer)
    |
    v
Export Script (CSV per market, hourly)
    |
    v
Google Colab Notebook (LSTM model training & evaluation)
    |
    v
Yield Aggregator (rekomendasi alokasi optimal)
```

## Cara Menjalankan

### 1. Indexer

```bash
cd defi-yield-indexer

# Install dependencies
pnpm install

# Jalankan database (PostgreSQL + Hasura)
docker compose -f generated/docker-compose.yaml up -d

# Jalankan indexer
pnpm dev

# Export data ke CSV
npx tsx scripts/export-per-market.ts
```

### 2. Model (Google Colab)

1. Upload folder `defi-yield-indexer/exported_data/per_market/` ke Google Drive di path `Tugas Akhir/dataset/per_market/`
2. Buka `Draft_Model/Tugas_Akhir_Yield_Agregator_V2.ipynb` di Google Colab
3. Aktifkan GPU runtime (T4)
4. Jalankan semua cell secara berurutan

### 3. Konfigurasi

Sesuaikan path dataset di cell konfigurasi notebook:
```python
DATA_DIR = '/content/drive/MyDrive/Tugas Akhir/dataset/per_market'
```

## Status Pengembangan

| Komponen | Status | Catatan |
|----------|--------|--------|
| Indexer V1 | Selesai | 12 events, 5 contract, 4 protokol |
| Dataset V2 | Selesai | 15 market, hourly, ~130K baris total |
| Model V1 | Selesai | 3 protokol, daily, Attention BiLSTM |
| Model V2 | Selesai | 13 market, LSTM + Attention, ensemble |
| Indexer V2 | Direncanakan | Tambah events + periodic state polling |
| Model V3 | Direncanakan | Fitur utilization rate, harga, liquidation |

Detail lengkap analisis hasil dan perencanaan perbaikan ada di [DeFi_Yield_Prediction_Research.md](DeFi_Yield_Prediction_Research.md).

## Kontribusi

Proyek ini adalah bagian dari skripsi/tugas akhir. Kontribusi dari pihak luar sangat diterima dan akan dicantumkan dalam skripsi.

### Cara Berkontribusi

1. Fork repository ini
2. Buat branch baru dari `main` dengan format:
   ```
   contrib/<topik-kontribusi>
   ```
3. Lakukan perubahan pada branch tersebut
4. Buat Pull Request ke `main` dengan menyertakan:
   - **Nama lengkap** kontributor
   - **Email** kontributor
   - **Deskripsi** kontribusi yang dilakukan
5. Kontribusi yang diterima akan dimasukkan ke dalam skripsi dengan pencantuman nama kontributor

### Area yang Membutuhkan Kontribusi

- Perbaikan indexer: tambah events baru (Borrow, Repay, Liquidation) dan periodic state polling
- Perbaikan model: feature engineering, arsitektur LSTM, hyperparameter tuning
- Data pipeline: integrasi data harga (Chainlink), utilization rate computation
- Evaluasi: tambahan baseline model, metrik evaluasi, analisis statistik

### Informasi Kontak

**Yeheskiel Yunus Tame**
- Repository ini digunakan untuk keperluan akademik (skripsi/tugas akhir)
- Semua kontributor akan mendapat kredit penuh dalam dokumen skripsi

---

## Lisensi

Proyek ini untuk keperluan akademik. Hubungi pemilik repository untuk penggunaan lebih lanjut.
