# BAB V KESIMPULAN DAN SARAN

## 5.1 Kesimpulan

Berdasarkan hasil implementasi dan pengujian yang diuraikan pada Bab IV,
kesimpulan penelitian ini adalah sebagai berikut:

1. Model LSTM mampu memprediksi imbal hasil harian kelima protokol *lending*
   USDC di jaringan Base dengan tingkat akurasi 82,5% sampai 91,9% pada
   periode uji 183 hari, yaitu Aave V3 sebesar 91,9%, Fluid 90,3%, Morpho
   89,4%, Compound V3 84,0%, dan Moonwell 82,5%. Seluruh protokol melampaui
   sasaran akurasi 70% sehingga hipotesis pertama diterima. Baseline naif
   masih unggul tipis pada metrik MAPE di seluruh protokol, temuan yang
   wajar pada deret sepersisten APY dan tidak menghalangi kegunaan model
   pada tingkat strategi.
2. Kedua strategi rotasi berbasis prediksi LSTM menempati dua peringkat
   teratas dari sepuluh strategi yang diuji pada periode uji dengan biaya
   perpindahan riil: rotasi LSTM murni dengan ROI total 2,69% dalam 183
   hari (5,44% tahunan; 34 perpindahan, total biaya US$0,93) dan rotasi
   LSTM berambang dengan ROI total 2,64% (5,33% tahunan; dua perpindahan,
   US$0,03), keduanya mengungguli strategi pasif terbaik (*stake and hold*
   pada Fluid, ROI total 2,61%, 5,26% tahunan), rotasi naif (5,05%), basket rata (4,28%), serta *stake
   and hold* pada empat protokol lainnya (3,29% sampai 4,88%), dengan
   *Sharpe Ratio* 39,2 dan 38,3 yang setara strategi pasif terbaik.
   Keunggulan tersebut sudah bersih dari biaya transaksi dan bertahan pada
   tiga skenario biaya riil harian; pada analisis sensitivitas modal hanya
   rotasi berambang yang selalu unggul, sehingga hipotesis kedua diterima dan strategi aktif
   berbasis prediksi terbukti mampu mengungguli strategi diam di satu
   protokol.
3. Tiga temuan tambahan melengkapi jawaban utama. Pertama, keunggulan pada
   metrik galat tidak identik dengan keunggulan ekonomis: baseline naif
   yang lebih baik pada MAPE justru kalah 0,28 poin persentase pada
   *backtesting*, karena kualitas keputusan rotasi ditentukan oleh
   kemampuan mengenali pergeseran peringkat antar protokol. Kedua, kendali
   histeresis sadar-biaya yang parameternya dipilih pada periode validasi
   memangkas perpindahan rotasi LSTM dari 34 menjadi 2 kali, dan nilainya
   bergantung pada biaya: pada biaya yang benar-benar dibayar pengguna Aave
   di Base sepanjang 2026 (rerata sekitar US$0,015 per perpindahan)
   penyaringan itu mengorbankan 0,11 poin persentase, sedangkan pada skenario
   biaya tetap US$0,30 rotasi murni jatuh ke bawah *stake and hold*
   terbaik dan pada modal US$1.000 atau lebih kecil kalah dari versi
   berambang (5,26% terhadap 5,33%, dan 3,53% pada modal US$100), sementara
   rotasi berambang tetap unggul. Biaya perpindahan, bukan kualitas prediksi, yang
   membuat ambang diperlukan; pada jaringan semurah Base dengan modal
   US$10.000 ambang berperan sebagai pengaman terhadap kondisi biaya berat,
   dan pada frekuensi harian yang sama ambang 0,1 sampai 1,0 poin
   persentase justru mengalahkan rotasi murni. Keputusan akhir penelitian
   ini (Tabel 4.18) menetapkan Rotasi LSTM + ambang dengan δ = 0,5 poin
   persentase dan k = 14 hari sebagai konfigurasi baku, karena keunggulan
   rotasi murni hanya 0,051 poin persentase dan terbalik pada periode
   validasi, rentang hasil rotasi berambang jauh lebih sempit, dan biaya
   perpindahan berpotensi naik, antara lain akibat migrasi ke tanda tangan
   pasca-kuantum yang jauh lebih besar; rotasi murni hanya dipakai bila
   total biaya perpindahan di bawah sekitar 0,06% modal. Eksplorasi ambang memperlihatkan dataran
   kinerja pada 0,5 sampai 0,75 poin persentase; ambang yang lebih rendah
   menambah perpindahan tanpa menambah hasil, yang lebih tinggi menunda
   perpindahan sehingga tertinggal. Keunggulan atas hold terbaik tipis dan
   bergantung pada pemecah seri kisi validasi, sedangkan keunggulan atas
   pembanding ex ante (basket rata, rotasi naif) berlaku di seluruh dataran. Ketiga, karena gas *blockchain* bernilai tetap per
   transaksi, dampak biaya menyusut menuju nol pada modal besar, sehingga
   kelayakan strategi pada modal kecil ditentukan biaya sedangkan pada
   modal sangat besar ditentukan kapasitas *pool*.

## 5.2 Saran

Berdasarkan keterbatasan yang telah dikemukakan pada Subbab 4.6, beberapa
arah pengembangan disarankan untuk penelitian selanjutnya:

1. Memperpanjang periode pengujian hingga mencakup beberapa rezim pasar
   yang berbeda, termasuk periode gejolak ekstrem, agar ketahanan strategi
   teruji lebih menyeluruh dan margin keunggulan dapat diestimasi dengan
   keyakinan statistik yang lebih kuat.
2. Memperluas cakupan ke jaringan lain dan jenis protokol lain, misalnya
   *liquidity pool* pada *automated market maker*, sehingga strategi rotasi
   memiliki ruang alokasi yang lebih kaya sekaligus menguji generalisasi
   model lintas ekosistem.
3. Menambahkan fitur *on-chain* yang lebih kaya, khususnya *utilization
   rate* historis dan aliran dana antar protokol, yang pada penelitian ini
   digantikan fitur turunan APY dan TVL karena keterbatasan akses sumber
   data.
4. Menjajaki arsitektur prediksi lanjutan, misalnya model multi-tugas yang
   memprediksi nilai dan arah sekaligus, atau model lintas protokol yang
   mempelajari interaksi antar deret, untuk mendorong akurasi arah yang
   pada penelitian ini mendekati batas deret hampir *random walk*.
5. Mengimplementasikan strategi sebagai kontrak pintar yang tereksekusi
   otomatis di jaringan Base, sehingga asumsi simulasi, termasuk biaya
   gas, efisiensi panen insentif, dan ketiadaan *market impact*, dapat
   divalidasi terhadap kondisi produksi yang sesungguhnya.
