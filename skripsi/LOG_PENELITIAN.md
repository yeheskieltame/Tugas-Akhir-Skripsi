# Log Penelitian: dari eksperimen yang gagal sampai hasil akhir

Yeheskiel Yunus Tame (71220903), Informatika UKDW.
Penerapan Model LSTM untuk Optimalisasi Strategi Yield Farming pada Decentralized Finance.

Dokumen ini mencatat urutan eksperimen secara kronologis, apa yang dicoba, apa hasilnya
(termasuk yang gagal atau ditolak), dan di mana bukti setiap langkah tersimpan
(sel notebook, tabel Bab IV, atau commit git). Tujuannya agar kemajuan penelitian dapat
ditelusuri, bukan hanya hasil akhirnya. Semua angka diambil dari keluaran notebook yang
tereksekusi; kode dan riwayat lengkap ada di repositori
github.com/yeheskieltame/Tugas-Akhir-Skripsi (branch `main`).

## Ringkasan evolusi hasil utama

Modal US$10.000, periode uji 2 Januari sampai 3 Juli 2026 (183 hari). "Ambang" = Rotasi LSTM + ambang.

| Tahap (tanggal) | Parameter ambang | Model biaya per perpindahan | Ambang: ROI tahunan (pindah) | Murni: ROI tahunan (pindah) | Hold Fluid | Rotasi naif (pindah) | Status |
|---|---|---|---|---|---|---|---|
| 1. Pipeline pertama (4 Jul 2026) | δ = 1,0 pp, k = 7 | basis poin dari nilai (bps) | dibuang, model biaya salah | belum diuji | 5,26% | belum diuji | gagal (biaya tidak realistis) |
| 2. Biaya gas tetap (4 Jul 2026) | δ = 1,0 pp, k = 7 | tetap US$0,30 | 5,29% (2) | belum diuji | 5,26% | belum diuji | berhasil, #1 vs semua hold |
| 3. Tiga strategi dosen (4 Sep 2026) | δ = 1,0 pp, k = 7 | tetap US$0,30 | 5,29% (2) | 5,25% (34) | 5,26% | belum dihitung ulang | berhasil, murni kalah dari hold |
| 4. Kisi ambang diperluas (10 Sep 2026) | δ = 0,5 pp, k = 14 (berubah) | tetap US$0,30 + dinamis gas × ETH | 5,32% (2) | 5,25% (34) | 5,26% | 5,03% (4) | berhasil, parameter dikunci ulang |
| 5. Biaya riil Dune (11 Sep 2026) | δ = 0,5 pp, k = 14 | riil rerata harian Aave V3 Pool Base | 5,33% (2) | 5,44% (34) | 5,26% | 5,05% (4) | hasil akhir; murni #1, ambang #2 |
| 6. Keputusan akhir (15 Sep 2026) | δ = 0,5 pp, k = 14 | riil rerata harian | konfigurasi baku | varian bila biaya < 0,06% modal | pembanding | pembanding | ditulis di Bab IV 4.5.5, Tabel 4.18 |

## Kronologi eksperimen

### 1. Pengumpulan data dan pemilihan protokol (4 Juli 2026, commit d462be0)

- Dicoba: trio protokol proposal kolokium (Aave V3, Moonwell, Compound V3) di Base.
- Temuan: data DefiLlama menunjukkan TVL Moonwell (sekitar US$2,4 juta) dan Compound V3 (sekitar US$0,8 juta) sudah jatuh jauh, sehingga tiga protokol saja terlalu tipis untuk strategi rotasi.
- Keputusan: cakupan diperluas menjadi lima pool USDC (Aave V3, Morpho, Compound V3, Moonwell, Fluid); 49 chart pool + data makro diarsipkan lokal, pemodelan dilarang memanggil API lagi (pernah kena batas 429).
- Bukti: `data/MANIFEST.json`, notebook 01 §audit, Bab IV Tabel 4.1.

### 2. Pipeline LSTM pertama (4 Juli 2026, commit 7fb979b sampai 8c9dfc0)

- Dicoba: satu konfigurasi LSTM yang sama untuk semua protokol.
- Hasil: seri berisik dengan TVL kecil (Compound V3, Moonwell) tidak konvergen sebaik tiga seri lain dan memerlukan kapasitas lebih kecil serta regularisasi lebih kuat (commit 758bbab).
- Perbaikan yang berhasil: target delta APY H+1 (stasioner) yang direkonstruksi ke level; loss Huber; ReduceLROnPlateau + early stopping dengan pengembalian bobot terbaik; capping p99,5 hanya untuk data latih; override hyperparameter per protokol.
- Bukti: notebook 02 §3 dan §5, Bab III 3.5 dan 3.7.

### 3. Regularisasi per protokol dan pencarian kisi (4 Juli 2026, commit 758bbab dan 78afdb5)

- Dicoba: kisi hyperparameter per protokol (unit, dropout, recurrent dropout, lookback) dipilih berdasarkan MAPE validasi, ensemble tiga seed.
- Hasil: konfigurasi terpilih Aave [64]/L30, Morpho [64]/L30, Compound [32]/L14, Moonwell [32]/L30, Fluid [32]/L30; akurasi uji (100 − MAPE) Aave 91,9%, Fluid 90,3%, Morpho 89,4%, Compound 84,0%, Moonwell 82,5%. Lima dari lima protokol melampaui sasaran 70%.
- Hasil negatif yang dilaporkan jujur: baseline naif (APY besok = hari ini) masih unggul tipis pada MAPE di semua protokol, karena deret APY sangat persisten.
- Bukti: notebook 02 §6, `models/metrics.csv`, Bab IV Tabel 4.4 dan 4.5.

### 4. Upaya menaikkan akurasi arah: tiga eksperimen gagal (4 Juli 2026, commit db6514b)

- Dicoba: (a) fitur lintas protokol (APY protokol lain sebagai masukan), (b) kalibrasi ambang keputusan arah pada kisi tau di validasi, (c) kalibrasi dengan median prediksi.
- Hasil: akurasi arah tetap sekitar 54% dan perbaikan tidak konsisten antar protokol; ketiganya tidak diadopsi.
- Interpretasi: 54% mendekati plafon prediksi arah H+1 untuk deret hampir random walk; kekuatan model ada pada magnitudo dan peringkat antar protokol, bukan arah harian.
- Bukti: notebook 02 §6 (confusion matrix arah, catatan hasil negatif) dan §8 butir 3; Bab IV 4.4 paragraf terakhir, Gambar 4.8.

### 5. Backtest pertama dan dua kesalahan model biaya (4 Juli 2026, commit 5640046, 7238454, 95eb220, 721cf81)

- Dicoba pertama: biaya perpindahan dalam basis poin dari nilai yang dipindahkan.
- Gagal: perpindahan antar protokol lending adalah withdraw + supply USDC tanpa swap, sehingga biayanya gas tetap dalam US$, bukan persentase; model bps dibuang.
- Dicoba kedua: pembanding "oracle" (memilih protokol terbaik dengan pandangan sempurna).
- Ditolak: istilah oracle rancu dengan oracle blockchain dan pembanding pandangan sempurna tidak adil; dihapus dari semua notebook, diganti lima hold + basket rata + rotasi naif.
- Berhasil: akrual imbal hasil dibuat riil (apyBase menempel otomatis ke saldo, apyReward dipanen dengan efisiensi 99%, APY mentah tanpa capping). Hasil: Rotasi LSTM (δ = 1,0 pp, k = 7, gas tetap US$0,30) 5,29% tahunan dengan 2 perpindahan, mengalahkan Hold Fluid 5,26% dan semua hold lain.
- Bukti: notebook 03 §2 dan §3, Bab III 3.8.2.

### 6. Penulisan draf lima bab dan verifikasi pustaka (6 Juli 2026, commit 177f824 sampai 12c4150)

- Dicoba: dua rujukan yang semula direncanakan ("Zhang et al. 2024 LSTM-L2", "Peng 2024") ternyata tidak dapat diverifikasi keberadaannya.
- Keputusan: kedua rujukan dibuang; semua entri pustaka yang tersisa terverifikasi (DOI atau arXiv), nol sitasi yatim.
- Bukti: `skripsi/draft/90_daftar_pustaka.md`, `skripsi/PANDUAN_PENULISAN.md`.

### 7. Eksperimen tiga strategi permintaan dosen (4 September 2026, commit f7e7734)

- Dicoba: (1) Rotasi LSTM murni (ikuti prediksi tertinggi tiap hari, tanpa ambang), (2) Hold tiap protokol, (3) Rotasi LSTM + ambang.
- Hasil pada gas tetap US$0,30: murni 5,25% dengan 34 perpindahan, kalah dari Hold Fluid 5,26% dan dari berambang 5,29% (2 perpindahan). Sensitivitas modal: pada modal US$1.000 dengan gas US$5 rotasi murni merugi (−26,92%), pada modal ≥ US$100.000 murni justru unggul karena biaya tidak berarti.
- Temuan: ambang adalah kendali sadar-biaya yang nilainya bergantung pada rasio gas terhadap modal.
- Bukti: notebook 03 §3 linimasa alokasi dan §4 sensitivitas, Bab IV 4.5.2 dan 4.5.4, Gambar 4.16.

### 8. Otomasi dokumen dan gambar (4 sampai 5 September 2026, commit a398e14, 391d02e)

- Dibuat: `skripsi/draft/build.sh` merakit docx mengikuti Template FTI UKDW; `export_figures.py` mengambil gambar resolusi ganda dari keluaran notebook; `make_diagrams.py` untuk diagram alir.
- Diverifikasi: notebook 02 deterministik (eksekusi ulang menghasilkan metrik dan prediksi identik).

### 9. Revisi bimbingan tiga poin (10 September 2026, commit 776d958)

- Catatan dosen: (1) kuasai nama dan arti tiap metrik tabel, (2) eksplorasi ambang lebih luas, (3) biaya jangan satu angka saja.
- Dikerjakan: (1) tabel definisi kolom di notebook 03 §4 dan penjelasan tiap kolom di Bab IV 4.5.2; (2) kisi validasi diperluas menjadi 10 ambang × 6 frekuensi dengan jumlah perpindahan, eksplorasi pasca-hoc di periode uji, tabel delapan sel seri; (3) tiga skenario biaya (tanpa, tetap US$0,30, dinamis gas 81,6 µETH × harga ETH harian).
- Konsekuensi yang jujur: kisi lebar memunculkan dataran 7,48% pada delapan sel, dan aturan pemecah seri yang ditetapkan di muka (ambang terendah lalu k terendah) memilih δ = 0,5 pp dan k = 14 hari, bukan 1,0/7 seperti sebelumnya. Hasil berambang 5,32%, naif 5,03% (4 perpindahan). Tiga dari delapan sel seri ternyata sedikit di bawah Hold Fluid pada periode uji, dilaporkan sebagai keterbatasan.
- Bukti: notebook 03 §3 kisi validasi dan §4, Bab IV Tabel 4.7, 4.14, 4.15.

### 10. Biaya riil dari data on-chain (11 September 2026, commit a889640 sampai 68c149b)

- Dicoba: biaya transaksi riil harian ke kontrak Aave V3 Pool di Base (Dune query 8673900, 338 hari), lima skenario: tanpa biaya, riil termurah (p10), riil rerata, riil termahal (p90), tetap US$0,30.
- Temuan yang mengubah narasi: biaya riil median sekitar US$0,008 per perpindahan, 20 sampai 40 kali lebih murah dari asumsi US$0,30. Pada biaya riil, 34 perpindahan rotasi murni hanya menelan US$0,93, sehingga rotasi murni menjadi strategi terbaik (5,44%) di atas berambang (5,33%) dan Hold Fluid (5,26%).
- Keputusan: biaya utama seluruh pipeline = riil rerata harian (termasuk kisi validasi); US$0,30 dipertahankan sebagai skenario pesimis dengan label "Biaya tetap US$0,30". Istilah tabel diseragamkan (ROI total dan ROI tahunan selalu berdampingan), rincian biaya tiap perpindahan ditabelkan.
- Bukti: `data/csv/base_aave_pool_tx_fee_daily.csv`, notebook 03 §2 dan §4, Bab IV Tabel 4.9 sampai 4.13, Bab III Persamaan 3.13.

### 11. Kelengkapan tabel dan keputusan akhir (15 September 2026)

- Dikerjakan: setiap tabel kinerja strategi kini memuat jumlah perpindahan (Tabel 4.7 kisi validasi, 4.10 dan 4.11 lima skenario biaya, 4.16 sensitivitas modal, 4.17 efisiensi insentif; tabel yang sama di notebook 03).
- Ditulis: Subbab 4.5.5 dan Tabel 4.18 "Keputusan akhir strategi rotasi dan parameter ambang": konfigurasi baku Rotasi LSTM + ambang δ = 0,5 pp, k = 14 hari, biaya riil rerata; rotasi murni sebagai varian yang hanya dipakai bila total biaya perpindahan di bawah sekitar 0,06% modal (selisih ROI total tanpa biaya 2,700% − 2,640% per 183 hari). Kesimpulan Bab V dan notebook 03 §5 butir 6 mengulang keputusan ini.

## Pelajaran metodologis yang tercatat

1. Metrik galat bukan metrik ekonomi: baseline naif menang di MAPE tetapi kalah 0,28 poin persentase saat dijadikan strategi rotasi. Evaluasi model prediksi untuk investasi harus disertai backtesting.
2. Asumsi biaya menentukan kesimpulan: pada US$0,30 ambang terlihat sebagai penambah hasil, pada biaya riil ia terbukti hanya pengaman. Karena itu biaya diambil dari data on-chain, bukan asumsi.
3. Seleksi parameter hanya di validasi, periode uji disentuh sekali; ketika aturan pemecah seri ikut menentukan hasil, hal itu dilaporkan, bukan disembunyikan.
4. Hasil negatif (tiga eksperimen akurasi arah, model biaya bps, pembanding oracle, dua rujukan fiktif) dicatat dan dijelaskan alasan penolakannya.

### 12. Penguatan keputusan akhir dan artikel jurnal (15 sampai 25 September 2026)

- Sensitivitas modal diganti dari gas tetap (US$0,10 sampai US$5) ke biaya dinamis riil (Q0,10, mean harian, Q0,90) dengan modal US$100 sampai US$1.000.000. Titik silang rotasi murni dan berambang berada di antara modal US$1.000 dan US$10.000.
- Eksplorasi ambang pasca-hoc pada frekuensi harian (k = 1) ditambahkan: setiap ambang 0,1 sampai 1,0 pp mengalahkan rotasi murni (5,46 sampai 5,59% vs 5,44%) dengan 6 sampai 24 perpindahan. Tidak dipakai untuk memilih parameter karena baris k = 1 di validasi datar.
- Koreksi: kisi strategi validasi memakai 122 hari (2 September sampai 31 Desember 2025, hari dengan prediksi kelima pool), bukan 153 hari.
- Alasan keputusan final Rotasi LSTM + ambang diperkuat: keunggulan murni 0,051 pp dan terbalik di validasi; murni kalah dari versi berambangnya sendiri pada k = 1; rentang hasil berambang 5,26 sampai 5,34% vs murni 1,47 sampai 5,46%; 45% hari uji selisih dua prediksi tertinggi < 0,5 pp (di dalam MAE); biaya bergejolak (mean harian US$0,0038 sampai US$0,26) dan berpotensi naik karena migrasi tanda tangan pasca-kuantum (ML-DSA-44 2.420 byte, NIST FIPS 204; Seck & Roux-Langlois 2025), sedangkan biaya data L1 Base dihitung per byte.
- Draf artikel Sinkron versi Inggris dan Indonesia (skripsi/artikel/), masing-masing 12 halaman, 6 tabel, 6 gambar, 23 rujukan terverifikasi.

### 13. Catatan bimbingan artikel dan audit grid search (1 Oktober 2026)

- Artikel Sinkron mengikuti pola artikel rujukan Priadinata et al. (2025): abstrak satu paragraf (konteks, tujuan, data dan metode, metrik, hasil, "however", keterbatasan, kontribusi dan saran), tinjauan pustaka digabung ke Introduction, subjudul di METHOD dan RESULT.
- Ditambah Tabel 1 sampel dataset (pool Moonwell, tiga baris awal, "...", tiga baris akhir) dan Tabel 3 rekap MAPE validasi 8 konfigurasi × 5 protokol dengan konfigurasi terpilih tebal dan bergaris bawah. Gambar 6 dihapus karena isinya sama dengan Tabel 8.
- Temuan audit: hasil grid search awal tidak pernah disimpan. Grid search dijalankan ulang (notebooks/grid_search_lstm.py). Dengan satu model per konfigurasi (seed 42) hasilnya mereproduksi persis kelima konfigurasi yang dipakai (models/grid_search.csv), jadi model tidak perlu dilatih ulang. Dengan ensemble 3 seed per konfigurasi pemenangnya berbeda untuk Aave V3, Morpho, dan Fluid (models/grid_search_ensemble3.csv); ini dicatat sebagai keterbatasan.
- Dokumentasi kriteria seleksi diluruskan: seleksi memakai satu model (seed 42), ensemble 3 seed hanya untuk model final (Bab III, artikel, notebook 02).
