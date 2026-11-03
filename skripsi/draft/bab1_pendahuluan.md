# BAB I PENDAHULUAN

## 1.1 Latar Belakang Masalah

*Decentralized Finance* (DeFi) menggantikan peran perantara keuangan
konvensional dengan *smart contract* yang berjalan di atas *blockchain*, dan
protokol *lending* merupakan *primitive* terbesarnya menurut *Total Value Locked* (TVL)
(Auer, Haslhofer, Kitzler, Saggese, & Victor, 2024; Werner et al., 2022).
Penyedia dana yang menyetorkan *stablecoin* seperti USDC ke Aave, Compound,
atau Morpho menerima imbal hasil yang dinyatakan sebagai *Annual Percentage
Yield* (APY) dan ditetapkan protokol secara algoritmis dari *utilization rate* pada *liquidity pool*-nya (Gudgeon, Werner, Perez, & Knottenbelt,
2020; Saengchote, 2023). Karena *utilization rate* bergerak mengikuti
permintaan pinjaman, APY setiap *pool* berubah dari hari ke hari. Pada
kondisi pasar ekstrem, perubahan tersebut dapat sangat besar: suku bunga
pinjaman di Aave dan Compound melonjak hingga dua orde besaran di sekitar
peristiwa Merge Ethereum (Heimbach, Schertenleib, & Wattenhofer, 2023).
Makarov dan Schoar (2022) juga mencatat bahwa, seperti pada sistem keuangan
tradisional, rente dapat terakumulasi di beberapa *layer* DeFi akibat
hambatan persaingan yang bersifat endogen.

Fluktuasi yang tidak seragam antarprotokol menimbulkan konsekuensi penting
bagi investor karena protokol yang memberikan imbal hasil tertinggi terus
berganti. Analisis data pada penelitian ini menunjukkan bahwa pada 618
hari dengan data lengkap kelima protokol dalam rentang pengamatan bersama
(15 Oktober 2024 sampai 3 Juli 2026), tidak
ada satu pun dari lima *pool lending* USDC yang diteliti di jaringan Base
yang menjadi *pool* terbaik pada lebih dari 41% hari. Apabila dana selalu
ditempatkan pada *pool* terbaik setiap hari, rerata APY yang diperoleh
mencapai 8,35%, atau 1,16 poin persentase di atas protokol statis terbaik,
sehingga strategi pasif yang menempatkan dana di satu protokol (*stake and
hold*) melewatkan selisih tersebut. Pemindahan aset antarprotokol mengikuti
strategi investasi yang dioptimalkan inilah yang disebut *yield farming*
(Auer et al., 2024). Namun, *yield aggregator* seperti Yearn
menjalankannya secara reaktif: dana disetorkan ke protokol yang suku
bunganya tertinggi saat itu dan dipindahkan ketika suku bunga berubah,
mengikuti aturan dan bukan prakiraan (Cousaert, Xu, & Matsui, 2022).

Kemampuan mengantisipasi imbal hasil sebelum berubah membutuhkan model
prediksi deret waktu yang andal. *Long Short-Term Memory* (LSTM) merupakan
arsitektur *recurrent neural network* (RNN) yang *memory cell*-nya dilengkapi *multiplicative gate unit* sehingga mampu menjembatani *time lag* yang panjang
pada data sekuensial (Hochreiter & Schmidhuber, 1997). LSTM dan variannya
kemudian menjadi jenis RNN yang dominan (Chen, Hussain,
Cauteruccio, & Zhang, 2024) dan diterapkan, antara lain, pada peramalan
deret waktu keuangan (Mienye, Swart, & Obaido, 2024). Penelitian LSTM di
ranah kripto meramalkan harga token, misalnya Bitcoin, Ethereum, Litecoin,
dan Binance Coin (Kim, Shin, Choi, & Lim, 2022; Priadinata, Sudipa,
Meinarni, Radhitya, & Supartha, 2025; Seabe, Moutsinga, & Pindza, 2023),
bukan imbal hasil protokol. Meskipun demikian,
penelitian pasar kripto memperingatkan bahwa kemampuan memprediksi belum
tentu menghasilkan laba: strategi perdagangan Bitcoin berbasis *machine learning* yang menghasilkan imbal hasil hingga 39% per bulan sebelum biaya
transaksi justru merugi setelah biaya transaksi diperhitungkan karena
periode kepemilikannya sangat pendek (Jaquart, Dann, & Weinhardt, 2021).
Peringatan tersebut menuntut dua hal sekaligus, yaitu strategi yang hemat
perpindahan dan lingkungan eksekusi berbiaya rendah.

Imbal hasil *lending stablecoin* memiliki dua sifat yang menguntungkan
untuk menjawab tuntutan tersebut. Pertama, deretnya jauh lebih persisten
daripada harga token sehingga level satu hari ke depan lebih mudah diikuti.
Kedua, rotasi antara dua *pool* USDC tidak melibatkan *swap* aset maupun
*slippage*, melainkan hanya biaya *gas* untuk satu penarikan dan satu
penyetoran. Biaya *gas* tersebut dapat ditekan di jaringan *Layer-2*:
*rollup* mengeksekusi transaksi di luar *mainnet* Ethereum dan
menerbitkannya dalam *batch* terkompresi sehingga biayanya lebih rendah
(Gangwal, Gangavalli, & Thirupathi, 2023), diperkirakan sekitar sepuluh
kali lipat pada Optimism dan Arbitrum (Thibault, Sarry, & Hafid, 2022).
Data penelitian ini menunjukkan bahwa di jaringan Base, *Layer-2*
Ethereum, satu perpindahan dana pada hari biasa hanya berbiaya sekitar
US\$0,01.

Berdasarkan latar tersebut, penelitian ini membangun model LSTM untuk
memprediksi APY harian lima protokol *lending* USDC di jaringan Base,
kemudian menerjemahkan prediksi tersebut menjadi strategi rotasi aset
sadar-biaya. Efektivitas strategi diuji secara kuantitatif melalui
*backtesting* terhadap strategi pasif *stake and hold*, *basket* rata, dan
rotasi naif menggunakan metrik *Return on Investment* (ROI) dan *Sharpe
ratio* setelah memperhitungkan biaya transaksi riil yang dihitung dari data
*on-chain*. Dengan demikian, pertanyaan pokoknya bukan hanya "seberapa
akurat prediksinya", melainkan "apakah prediksi tersebut menghasilkan
keuntungan bersih yang lebih tinggi".

## 1.2 Perumusan Masalah

Berdasarkan latar belakang tersebut, masalah yang dijawab penelitian ini
dirumuskan sebagai berikut:

1. Berapa tingkat akurasi model LSTM dalam memprediksi imbal hasil (APY)
   harian pada lima protokol *lending* USDC di jaringan Base, diukur dengan
   metrik RMSE, MAE, dan MAPE?
2. Apakah strategi rotasi aset berbasis prediksi LSTM menghasilkan
   keuntungan yang lebih tinggi dibandingkan strategi pasif *stake and
   hold*, diukur dengan ROI dan *Sharpe ratio* setelah memperhitungkan
   biaya transaksi?

## 1.3 Batasan Masalah

Agar penelitian terarah, ditetapkan batasan-batasan berikut:

1. Objek penelitian dibatasi pada lima *pool lending stablecoin* USDC di
   jaringan Base (Aave V3, Morpho Blue melalui *vault* Gauntlet USDC Prime,
   Compound V3, Moonwell, dan Fluid) yang dipilih berdasarkan ketersediaan
   riwayat data dan keterwakilan likuiditas ekosistem.
2. Data historis bersumber dari API DefiLlama (DefiLlama, 2026) yang
   diarsipkan pada tanggal 4 Juli 2026, dengan panjang deret setelah
   pembersihan 627 hari (Fluid) sampai 1.013 hari (Moonwell). Data dibagi
   berdasarkan tanggal: data latih sampai 31 Juli 2025, data validasi
   1 Agustus sampai 31 Desember 2025, dan data uji mulai 1 Januari 2026,
   sehingga prediksi periode uji bertanggal 2 Januari sampai 3 Juli 2026
   (183 hari).
3. Model prediksi hanya menggunakan fitur teknikal dari data pasar (APY,
   TVL, dan konteks harga ETH) tanpa faktor eksternal seperti sentimen
   berita atau perubahan regulasi.
4. Horizon prediksi adalah satu hari ke depan (H+1) sesuai frekuensi
   pengambilan keputusan strategi.
5. Pengujian strategi dilakukan melalui simulasi *backtesting* atas data
   historis tanpa eksekusi nyata di *blockchain*. Biaya satu perpindahan
   (satu penarikan dan satu penyetoran) dihitung dari *mean* harian biaya
   transaksi sukses ke *smart contract* Aave V3 Pool di Base pada tabel
   `base.transactions` di Dune Analytics (Dune Analytics, 2026), yang menjadi
   proksi biaya kelima protokol, dengan empat skenario pembanding: tanpa
   biaya, persentil ke-10 ($Q_{0,10}$) dan ke-90 ($Q_{0,90}$) biaya harian, dan biaya tetap US\$0,30 per perpindahan. Simulasi
   tidak memperhitungkan dampak dana terhadap APY *pool* (*market impact*).

## 1.4 Hipotesis

Penelitian ini menguji dua hipotesis. Pertama, model LSTM mampu memprediksi
APY harian protokol *lending* dengan tingkat akurasi (100% dikurangi MAPE)
sekurang-kurangnya 70% pada seluruh protokol yang diteliti. Kedua, strategi
rotasi berbasis prediksi LSTM menghasilkan ROI yang lebih tinggi daripada
strategi pasif *stake and hold* pada protokol mana pun setelah biaya
transaksi diperhitungkan.

## 1.5 Tujuan Penelitian

Sejalan dengan perumusan masalah, tujuan penelitian ini adalah:

1. Mengukur kinerja model LSTM dalam memprediksi APY harian lima protokol
   *lending* USDC di jaringan Base menggunakan metrik RMSE, MAE, dan MAPE,
   dengan pembanding *naive forecast*.
2. Mengevaluasi efektivitas strategi rotasi aset berbasis prediksi LSTM
   terhadap strategi pasif *stake and hold*, *basket* rata, dan rotasi naif
   menggunakan ROI periode uji dan tahunan, *Sharpe ratio*, *maximum
   drawdown*, dan jumlah perpindahan setelah biaya transaksi, beserta
   analisis sensitivitas terhadap lima skenario biaya, modal US\$100 sampai
   US\$1.000.000, dan efisiensi *harvest* insentif.

## 1.6 Manfaat Penelitian

Hasil penelitian ini diharapkan memberi manfaat bagi tiga pihak. Bagi
investor DeFi, penelitian menyediakan bukti kuantitatif mengenai potensi dan
batasan strategi realokasi otomatis berbasis prediksi, termasuk peran
ukuran modal terhadap kelayakan biayanya. Bagi pengembang protokol dan
*yield aggregator*, temuan mengenai nilai tambah komponen prediktif atas
strategi reaktif dapat menjadi masukan perancangan produk. Bagi akademisi,
penelitian ini menambah bukti empiris penerapan LSTM pada domain imbal hasil
DeFi yang masih jarang diteliti, sekaligus mencontohkan evaluasi *end-to-end* yang menghubungkan metrik prediksi dengan kinerja ekonomis
strategi.

## 1.7 Metodologi Penelitian

Penelitian dilaksanakan dalam dua tahap. Tahap pertama membangun model
prediksi: data riwayat harian dikumpulkan dari API DefiLlama dan diarsipkan,
dibersihkan dan direkayasa menjadi sepuluh fitur teknikal, lalu digunakan
untuk melatih satu model LSTM per protokol dengan target perubahan APY satu
hari ke depan. Konfigurasi model dipilih melalui *grid search* delapan
konfigurasi per protokol berdasarkan MAPE validasi terendah, dan prediksi
akhir diambil dari rata-rata *ensemble* tiga *seed*. Tahap kedua menguji
nilai ekonomis prediksi melalui *backtesting* periode uji 183 hari yang
membandingkan rotasi LSTM berambang dengan rotasi LSTM murni, *stake and
hold* pada tiap protokol, *basket* rata, dan rotasi naif. Ambang histeresis $\delta$
dan interval *rebalancing* $k$ rotasi LSTM berambang dipilih melalui simulasi
122 hari pada periode validasi, lalu dikunci sebelum periode uji. Simulasi
memakai mekanisme akrual yang meniru protokol *lending* dan biaya per
perpindahan yang dihitung dari biaya harian riil transaksi ke *smart contract* Aave V3 Pool di Base pada lima skenario biaya. Rincian lengkap setiap tahapan
diuraikan pada Bab III.

## 1.8 Sistematika Penulisan

Laporan tugas akhir ini disusun dalam lima bab. Bab I Pendahuluan memuat
latar belakang masalah, perumusan masalah, batasan masalah, hipotesis,
tujuan, manfaat, ringkasan metodologi, dan sistematika penulisan. Bab II
Tinjauan Pustaka dan Dasar Teori meninjau enam penelitian terdahulu yang
relevan beserta posisi penelitian ini, dan menguraikan landasan teori
mengenai *blockchain*, DeFi, protokol *lending*, jaringan Base, arsitektur
LSTM, peramalan deret waktu keuangan, serta *Sharpe ratio*. Bab III Metodologi Penelitian
menjelaskan perancangan penelitian, data, *feature engineering*, arsitektur dan
pelatihan model, serta perancangan pengujian prediksi dan *backtesting*
strategi. Bab IV Implementasi dan Pembahasan menyajikan lingkungan
implementasi, hasil setiap tahapan, jawaban atas kedua rumusan masalah, dan
pembahasan temuan beserta keterbatasannya. Bab V Kesimpulan dan Saran
merangkum jawaban penelitian dan mengusulkan arah pengembangan selanjutnya.
