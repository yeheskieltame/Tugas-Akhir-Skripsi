# BAB V KESIMPULAN DAN SARAN

## 5.1 Kesimpulan

Berdasarkan hasil implementasi dan pengujian yang diuraikan pada Bab IV,
kesimpulan penelitian ini adalah sebagai berikut:

1. Model LSTM mampu memprediksi imbal hasil harian kelima protokol *lending*
   USDC di jaringan Base dengan tingkat akurasi 82,5% sampai 91,9% pada
   periode uji 183 hari, yaitu Aave V3 sebesar 91,9%, Fluid 90,3%, Morpho
   89,4%, Compound V3 84,0%, dan Moonwell 82,5%. Seluruh protokol melampaui
   sasaran akurasi 70% sehingga hipotesis pertama diterima. RMSE prediksi
   berkisar 0,525 poin persentase pada Morpho sampai 2,491 poin persentase
   pada Moonwell, dengan urutan yang mengikuti gejolak deret dan lonjakan
   APY tiap protokol. *Naive baseline* masih unggul pada metrik MAPE di
   seluruh protokol, tipis pada empat protokol dan lebar pada Morpho yang
   prediksinya bias ke bawah, temuan yang wajar pada deret sepersisten APY
   dan tidak menghalangi kegunaan model pada tingkat strategi.
2. Kedua strategi rotasi berbasis prediksi LSTM menempati dua peringkat
   teratas dari sembilan strategi yang diuji pada periode uji dengan biaya
   *mean* harian $\bar{f}_t$: rotasi LSTM murni dengan ROI total 2,691% dalam
   183 hari (5,44% tahunan; 34 perpindahan, total biaya US\$0,93) dan rotasi
   LSTM berambang dengan ROI total 2,640% (5,33% tahunan; dua perpindahan,
   US\$0,03). Keduanya mengungguli strategi pasif terbaik (*stake and hold*
   pada Fluid, ROI total 2,606%, 5,26% tahunan), rotasi naif (5,05%),
   *basket* rata (4,28%), serta *stake and hold* pada empat protokol lainnya
   (3,29% sampai 4,88%), dengan *Sharpe ratio* 39,2 dan 38,3 yang setara
   strategi pasif terbaik. Keunggulan tersebut sudah bersih dari biaya
   transaksi dan bertahan pada tiga tingkat biaya riil harian ($Q_{0,10}$,
   $\bar{f}_t$, dan $Q_{0,90}$) dengan modal US\$10.000. Pada analisis
   sensitivitas modal, rotasi berambang tidak pernah berada di bawah *hold*
   terbaik (5,26% sampai 5,34%; seri dengan Hold Fluid pada modal US\$100
   dengan biaya $Q_{0,90}$), sehingga hipotesis kedua diterima dan strategi
   aktif berbasis prediksi terbukti mampu mengungguli strategi diam di satu
   protokol.
3. Keunggulan pada metrik galat tidak identik dengan keunggulan ekonomis.
   *Naive baseline* yang lebih baik pada MAPE justru kalah 0,28 poin
   persentase pada *backtesting*, karena kualitas keputusan rotasi
   ditentukan oleh kemampuan mengenali pergeseran peringkat antarprotokol,
   bukan oleh ketepatan pada hari-hari tenang.
4. Kendali histeresis sadar-biaya yang parameternya dipilih pada periode
   validasi memangkas perpindahan rotasi LSTM dari 34 menjadi 2 kali, dan
   nilainya bergantung pada biaya dan modal. Pada biaya riil pengguna Aave
   di Base selama periode uji, dengan rerata $\bar{f}_t$ US\$0,015 per
   perpindahan, penyaringan itu mengorbankan 0,11 poin persentase. Pada
   biaya tetap US\$0,30 rotasi murni jatuh ke bawah *hold* terbaik (5,25%), dan pada modal kecil rotasi murni tertinggal dari versi
   berambang, yaitu pada ketiga tingkat biaya untuk modal US\$100 serta pada
   biaya *mean* harian dan $Q_{0,90}$ untuk modal US\$1.000. Rotasi berambang
   tidak pernah berada di bawah *hold* terbaik pada seluruh skenario biaya
   dan modal. Ambang juga diperlukan karena selisih
   prediksi sering lebih kecil dari galat model: pada 45% hari uji selisih
   dua prediksi tertinggi di bawah 0,5 poin persentase.
5. Strategi final penelitian ini (Tabel 4.19) adalah rotasi LSTM berambang
   dengan $\delta$ = 0,5 poin persentase dan interval *rebalancing* $k$ = 14 hari.
   Rotasi LSTM murni hanya dipertahankan sebagai pembanding, karena keunggulannya
   hanya 0,051 poin persentase dan terbalik pada periode validasi, rentang
   hasilnya jauh lebih lebar, dan biayanya berpotensi naik bila *post-quantum signature* yang berukuran besar diadopsi. Eksplorasi
   ambang memperlihatkan *plateau* kinerja pada 0,5 sampai 0,75 poin
   persentase. Keunggulan atas *hold* terbaik tipis dan bergantung pada
   aturan *tie-breaker* pada *grid* validasi, sedangkan keunggulan atas pembanding *ex
   ante* (*basket* rata, rotasi naif) berlaku di seluruh *plateau*.
6. Karena *gas blockchain* bernilai tetap per transaksi, dampak biaya
   menyusut menuju nol pada modal besar, sehingga kelayakan strategi pada
   modal kecil ditentukan oleh biaya, sedangkan pada modal sangat besar
   ditentukan oleh kapasitas *pool*.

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
   rate* historis dan aliran dana antarprotokol, yang pada penelitian ini
   digantikan fitur turunan APY dan TVL karena keterbatasan akses sumber
   data.
4. Menjajaki arsitektur prediksi lanjutan, misalnya model *multi-task learning* yang
   memprediksi nilai dan arah sekaligus, atau model lintas protokol yang
   mempelajari interaksi antarderet, untuk mendorong akurasi arah yang
   pada penelitian ini mendekati batas deret hampir *random walk*.
5. Memperpanjang periode validasi untuk memilih interval *rebalancing* dan
   ambang, sehingga varian pengecekan harian dengan ambang, yang pada
   periode uji lebih tinggi daripada konfigurasi terkunci tetapi tidak
   dapat dipilih dari validasi, dapat ditetapkan secara *ex ante*.
6. Mengimplementasikan strategi sebagai *smart contract* yang tereksekusi
   otomatis di jaringan Base, sehingga asumsi simulasi, termasuk biaya
   *gas*, efisiensi *harvest* insentif, dan ketiadaan *market impact*, dapat
   divalidasi terhadap kondisi produksi yang sesungguhnya.
