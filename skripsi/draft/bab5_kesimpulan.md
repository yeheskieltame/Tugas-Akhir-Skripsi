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
2. Strategi rotasi berbasis prediksi LSTM dengan ambang histeresis
   menghasilkan ROI tersetahunkan 5,32% pada periode uji, tertinggi di
   antara sepuluh strategi yang diuji, mengungguli strategi pasif terbaik (*stake and hold* pada Fluid,
   5,26%), rotasi naif (5,03%), basket rata (4,28%), serta *stake and hold*
   pada empat protokol lainnya (3,29% sampai 4,88%), dengan *Sharpe Ratio*
   38,2 yang setara strategi pasif terbaik dan hanya dua kali perpindahan.
   Keunggulan tersebut sudah bersih dari biaya transaksi, bertahan di atas seluruh
   strategi pasif pada lima skenario biaya (tanpa biaya, tetap US$0,30, dan
   tiga skenario biaya riil harian) serta pada seluruh skenario analisis
   sensitivitas, sehingga hipotesis kedua
   diterima dan strategi aktif berbasis prediksi terbukti mampu mengungguli
   strategi diam di satu protokol.
3. Tiga temuan tambahan melengkapi jawaban utama. Pertama, keunggulan pada
   metrik galat tidak identik dengan keunggulan ekonomis: baseline naif
   yang lebih baik pada MAPE justru kalah 0,29 poin persentase pada
   *backtesting*, karena kualitas keputusan rotasi ditentukan oleh
   kemampuan mengenali pergeseran peringkat antar protokol. Kedua, kendali
   histeresis sadar-biaya yang parameternya dipilih pada periode validasi
   memangkas perpindahan rotasi LSTM dari 34 menjadi 2 kali; tanpa ambang,
   rotasi murni berakhir di bawah *stake and hold* terbaik pada modal
   US$10.000 dan merugi pada modal kecil bergas mahal, meskipun pada modal
   US$100.000 ke atas ia justru unggul karena biaya menjadi tidak berarti;
   tanpa biaya rotasi murni bahkan menjadi strategi terbaik (5,46%), dan
   pada biaya yang benar-benar dibayar pengguna Aave di Base sepanjang 2026
   (median sekitar US$0,008 per perpindahan) rotasi murni tetap yang
   terbaik (5,42 sampai 5,45%), sehingga biaya perpindahan, bukan kualitas
   prediksi, yang membuat ambang diperlukan, dan pada jaringan semurah Base
   dengan modal US$10.000 ambang lebih berperan sebagai pengaman terhadap
   kondisi biaya berat daripada penambah hasil. Eksplorasi ambang memperlihatkan dataran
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
