# BAB I PENDAHULUAN

## 1.1 Latar Belakang Masalah

*Decentralized Finance* (DeFi) telah tumbuh menjadi ekosistem layanan
keuangan terbuka yang berjalan di atas blockchain dan kontrak pintar,
menggantikan peran perantara konvensional dengan kode yang tereksekusi
otomatis (Schär, 2021). Di dalam ekosistem ini, *yield farming* menjadi
strategi investasi yang dominan: pemilik dana menyediakan likuiditas ke
protokol, terutama protokol *lending*, untuk memperoleh imbal hasil yang
dinyatakan sebagai *Annual Percentage Yield* (APY) (Harvey, Ramachandran, &
Santoro, 2021). Berbeda dengan bunga simpanan perbankan yang relatif tetap,
APY protokol *lending* ditetapkan secara algoritmis oleh tingkat pemanfaatan
likuiditas yang terus berubah, sehingga imbal hasil setiap protokol
berfluktuasi dari hari ke hari (Gudgeon, Werner, Perez, & Knottenbelt,
2020). Pada kondisi pasar ekstrem, fluktuasi tersebut bahkan dapat mencapai
ratusan persen dalam waktu singkat (Gudgeon, Perez, Harz, Livshits, &
Gervais, 2020).

Fluktuasi yang tidak seragam antar protokol menimbulkan konsekuensi penting
bagi investor: protokol yang memberikan imbal hasil tertinggi terus
berganti, sehingga strategi pasif yang menempatkan dana di satu protokol
(*stake and hold*) hampir pasti melewatkan imbal hasil yang lebih baik di
tempat lain. Analisis data pada penelitian ini menunjukkan tidak ada satu
pun dari lima protokol *lending* USDC terbesar di jaringan Base yang menjadi
yang terbaik lebih dari 41% hari selama periode pengamatan. Realokasi dana
secara dinamis berpotensi menangkap selisih tersebut (Harvey et al., 2021),
namun praktik yang berjalan di industri agregator imbal hasil masih bersifat
reaktif berbasis aturan, yaitu berpindah mengikuti imbal hasil yang sudah
teramati, tanpa komponen prediktif (Cousaert, Xu, & Matsui, 2022).

Kemampuan mengantisipasi imbal hasil sebelum berubah membutuhkan model
prediksi deret waktu yang andal. *Long Short-Term Memory* (LSTM) merupakan
arsitektur jaringan saraf berulang yang dirancang untuk menangkap
ketergantungan jangka panjang pada data sekuensial (Hochreiter &
Schmidhuber, 1997) dan telah terbukti mengungguli metode tanpa memori pada
peramalan pasar keuangan (Fischer & Krauss, 2018). Namun demikian,
penelitian prediksi pasar kripto juga memperingatkan bahwa keterprediksian
statistis tidak serta merta menghasilkan keuntungan, karena biaya transaksi
dapat menghapus seluruh keunggulan prediksi (Jaquart, Dann, & Weinhardt,
2021). Peringatan tersebut menuntut dua hal sekaligus: strategi yang hemat
perpindahan dan lingkungan eksekusi berbiaya rendah.

Jaringan Base, *Layer-2* Ethereum berbasis *optimistic rollup*, menjawab
tuntutan kedua dengan biaya transaksi hanya beberapa sen dolar AS — dua orde
besaran lebih murah daripada jaringan utama Ethereum (Thibault, Sarry, &
Hafid, 2022; Base, 2026). Berdasarkan latar tersebut, penelitian ini
membangun model LSTM untuk memprediksi APY harian lima protokol *lending*
USDC di jaringan Base, kemudian menerjemahkan prediksi tersebut menjadi
strategi rotasi aset sadar-biaya. Efektivitas strategi diuji secara
kuantitatif melalui *backtesting* terhadap strategi pasif menggunakan metrik
*Return on Investment* (ROI) dan *Sharpe Ratio* setelah memperhitungkan
biaya transaksi, sehingga pertanyaan pokoknya bukan hanya "seberapa akurat
prediksinya", melainkan "apakah prediksi tersebut menghasilkan keuntungan
bersih yang lebih tinggi".

## 1.2 Perumusan Masalah

Berdasarkan latar belakang tersebut, masalah yang dijawab penelitian ini
dirumuskan sebagai berikut:

1. Berapa tingkat akurasi model LSTM dalam memprediksi imbal hasil (APY)
   harian pada lima protokol *lending* USDC di jaringan Base, diukur dengan
   metrik RMSE dan MAPE?
2. Apakah strategi rotasi aset berbasis prediksi LSTM menghasilkan
   keuntungan yang lebih tinggi dibandingkan strategi pasif *stake and
   hold*, diukur dengan ROI dan *Sharpe Ratio* setelah memperhitungkan
   biaya transaksi?

## 1.3 Batasan Masalah

Agar penelitian terarah, ditetapkan batasan-batasan berikut:

1. Objek penelitian dibatasi pada lima *pool lending* stablecoin USDC di
   jaringan Base (Aave V3, Morpho melalui *vault* Gauntlet USDC Prime,
   Compound V3, Moonwell, dan Fluid) yang dipilih berdasarkan ketersediaan
   riwayat data dan keterwakilan likuiditas ekosistem.
2. Data historis bersumber dari API DefiLlama yang diarsipkan pada tanggal
   4 Juli 2026, mencakup riwayat harian 627 sampai 1.023 hari per protokol,
   dengan periode uji 1 Januari sampai 3 Juli 2026.
3. Model prediksi hanya menggunakan fitur teknikal dari data pasar (APY,
   TVL, dan konteks harga ETH) tanpa faktor eksternal seperti sentimen
   berita atau perubahan regulasi.
4. Horizon prediksi adalah satu hari ke depan (H+1) sesuai frekuensi
   pengambilan keputusan strategi.
5. Pengujian strategi dilakukan melalui simulasi *backtesting* atas data
   historis dengan model biaya gas tetap per transaksi, tanpa eksekusi
   nyata di blockchain dan tanpa memperhitungkan dampak dana terhadap APY
   *pool* (*market impact*).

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
   dengan pembanding peramal naif.
2. Mengevaluasi efektivitas strategi rotasi aset berbasis prediksi LSTM
   terhadap strategi pasif *stake and hold*, basket rata, dan rotasi naif,
   menggunakan ROI, *Sharpe Ratio*, dan *Maximum Drawdown* setelah biaya
   transaksi, beserta analisis sensitivitas atas asumsi biayanya.

## 1.6 Manfaat Penelitian

Hasil penelitian ini diharapkan memberi manfaat bagi tiga pihak. Bagi
investor DeFi, penelitian menyediakan bukti kuantitatif mengenai potensi dan
batasan strategi realokasi otomatis berbasis prediksi, termasuk peran
ukuran modal terhadap kelayakan biayanya. Bagi pengembang protokol dan
agregator imbal hasil, temuan mengenai nilai tambah komponen prediktif atas
strategi reaktif dapat menjadi masukan perancangan produk. Bagi akademisi,
penelitian ini menambah bukti empiris penerapan LSTM pada domain imbal hasil
DeFi yang masih jarang diteliti, sekaligus mencontohkan evaluasi
ujung-ke-ujung yang menghubungkan metrik prediksi dengan kinerja ekonomis
strategi.

## 1.7 Metodologi Penelitian

Penelitian dilaksanakan dalam dua tahap. Tahap pertama membangun model
prediksi: data riwayat harian dikumpulkan dari API DefiLlama dan diarsipkan,
dibersihkan dan direkayasa menjadi sepuluh fitur teknikal, lalu digunakan
untuk melatih satu model LSTM per protokol dengan target perubahan APY satu
hari ke depan; konfigurasi model dipilih melalui pencarian kisi pada data
validasi dan prediksi akhir diambil dari rata-rata ensemble tiga model.
Tahap kedua menguji nilai ekonomis prediksi: parameter strategi rotasi
dipilih pada periode validasi, kemudian strategi disimulasikan pada periode
uji 183 hari dalam tiga kelompok strategi, yaitu rotasi LSTM murni tanpa
saringan, *stake and hold* pada tiap protokol, dan rotasi LSTM berambang
histeresis, ditambah basket rata dan rotasi naif sebagai pembanding, dengan
mekanisme akrual dan biaya yang meniru kondisi nyata. Rincian lengkap setiap tahapan diuraikan
pada Bab III.

## 1.8 Sistematika Penulisan

Laporan tugas akhir ini disusun dalam lima bab. Bab I Pendahuluan memuat
latar belakang masalah, perumusan masalah, batasan masalah, hipotesis,
tujuan, manfaat, ringkasan metodologi, dan sistematika penulisan. Bab II
Tinjauan Pustaka dan Dasar Teori meninjau lima penelitian terdahulu yang
relevan beserta posisi penelitian ini, dan menguraikan landasan teori
mengenai blockchain, DeFi, protokol *lending*, jaringan Base, arsitektur
LSTM, serta peramalan deret waktu keuangan. Bab III Metodologi Penelitian
menjelaskan perancangan penelitian, data, rekayasa fitur, arsitektur dan
pelatihan model, serta perancangan pengujian prediksi dan *backtesting*
strategi. Bab IV Implementasi dan Pembahasan menyajikan lingkungan
implementasi, hasil setiap tahapan, jawaban atas kedua rumusan masalah, dan
pembahasan temuan beserta keterbatasannya. Bab V Kesimpulan dan Saran
merangkum jawaban penelitian dan mengusulkan arah pengembangan selanjutnya.
