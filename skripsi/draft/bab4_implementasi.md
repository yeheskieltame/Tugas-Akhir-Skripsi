# BAB IV IMPLEMENTASI DAN PEMBAHASAN

## 4.1 Lingkungan Implementasi

Seluruh tahapan penelitian diimplementasikan dalam bahasa Python 3.12.13 pada
komputer berarsitektur Apple Silicon dengan sistem operasi macOS. Pustaka
utama yang digunakan adalah TensorFlow 2.21 dengan antarmuka Keras 3.15 untuk
pembangunan dan pelatihan model, scikit-learn 1.9 untuk standardisasi data,
pandas 3.0 dan NumPy 2.5 untuk manipulasi data, serta Matplotlib 3.11 untuk
visualisasi. Implementasi disusun dalam tiga *notebook* Jupyter yang
dieksekusi berurutan sesuai tahapan pada Gambar 3.1, yaitu analisis dan
pembersihan data, pemodelan LSTM, serta *backtesting* strategi.

Reproduksibilitas hasil dijaga melalui tiga mekanisme. Pertama, seluruh data
mentah diarsipkan secara lokal dalam repositori sehingga setiap eksekusi ulang
membaca masukan yang identik tanpa bergantung pada API eksternal. Kedua,
*random seed* dikunci pada nilai tetap untuk setiap anggota
*ensemble* sehingga hasil pelatihan dapat direproduksi. Ketiga, seluruh artefak
keluaran, meliputi lima belas berkas model, tabel metrik, dan berkas prediksi,
disimpan bersama kode di dalam repositori penelitian.

## 4.2 Implementasi Pengumpulan dan Analisis Data

Pengumpulan data pada tanggal 4 Juli 2026 menghasilkan riwayat harian 49
*pool stablecoin* di Base beserta empat deret makro, yang kemudian disaring
menjadi lima *pool* objek penelitian sesuai Tabel 3.1. Pemeriksaan kualitas
terhadap kelima deret tersebut dirangkum pada Tabel 4.1. Tidak ditemukan
tanggal ganda maupun nilai APY kosong pada kelima deret, sedangkan hari
hilang terkonsentrasi pada Moonwell sebanyak 52 hari dari 1.023 hari
kalender.

Tabel 4.1: Hasil audit kualitas data per protokol

| Protokol | Hari kalender | Hari tersedia | Hari hilang | Duplikat | APY kosong |
|---|---|---|---|---|---|
| Aave V3 | 846 | 846 | 0 | 0 | 0 |
| Morpho | 746 | 743 | 3 | 0 | 0 |
| Compound V3 | 830 | 828 | 2 | 0 | 0 |
| Moonwell | 1.023 | 971 | 52 | 0 | 0 |
| Fluid | 627 | 627 | 0 | 0 | 0 |

Sesuai rancangan Subbab 3.4, celah diisi interpolasi linear paling banyak
tujuh hari berturut-turut. Dari 52 hari hilang pada Moonwell, 42 hari terisi:
seluruh celah pendeknya dan tujuh hari pertama dari dua celah panjang (8 dan
16 hari). Sepuluh hari sisanya tetap kosong dan dikeluarkan dari pembentukan
sampel, sehingga Tabel 4.2 mencatat 1.013 hari untuk Moonwell. Lonjakan APY ekstrem kemudian dipangkas pada persentil
ke-99,5 setiap protokol untuk keperluan pelatihan. Gambar 4.1 memperlihatkan
efek *winsorizing* pada Fluid sebagai protokol dengan lonjakan paling ekstrem:
lonjakan sesaat hingga sekitar 39% dipangkas ke kisaran 23%, sementara
keseluruhan pola deret tetap terjaga.

![](figures/hasil_efek_capping.png)

Gambar 4.1: Efek *winsorizing outlier* APY pada protokol Fluid

Statistik deskriptif APY setelah pembersihan disajikan pada Tabel 4.2, dan
dinamika hariannya divisualisasikan pada Gambar 4.2. Moonwell tercatat
memiliki rerata APY tertinggi sebesar 7,44% sekaligus simpangan baku terbesar
4,24 poin persentase, sedangkan Aave V3 menjadi yang paling rendah dan paling
stabil dengan rerata 4,91%. Perbedaan karakter antarprotokol ini, baik pada
level maupun gejolaknya, menjadi dasar keputusan untuk melatih satu model per
protokol sebagaimana dirancang pada Subbab 3.7.

Tabel 4.2: Statistik deskriptif APY (%) dan TVL per protokol setelah pembersihan

| Protokol | $n$ | Rerata | Simp. baku | Min | Median | Maks | TVL rerata (juta US\$) |
|---|---|---|---|---|---|---|---|
| Aave V3 | 846 | 4,91 | 2,66 | 2,01 | 4,22 | 20,10 | 40,0 |
| Morpho | 746 | 5,72 | 2,71 | 0,00 | 5,51 | 18,28 | 102,1 |
| Compound V3 | 830 | 5,98 | 2,91 | 2,78 | 4,87 | 17,51 | 2,5 |
| Moonwell | 1.013 | 7,44 | 4,24 | 1,64 | 6,08 | 28,70 | 6,8 |
| Fluid | 627 | 7,13 | 2,97 | 3,30 | 6,22 | 23,26 | 16,4 |

![](figures/hasil_apy_harian.png)

Gambar 4.2: Pergerakan APY harian kelima protokol

Korelasi pergerakan APY antarprotokol pada Gambar 4.3 berada pada rentang
0,44 hingga 0,75, dengan pasangan terkuat Aave V3–Fluid (0,75) dan terlemah
Aave V3–Morpho (0,44). Korelasi yang positif namun jauh dari sempurna ini
menunjukkan bahwa kelima protokol memang digerakkan oleh kondisi pasar yang
sama, tetapi masing-masing menyimpan dinamika spesifik. Kondisi demikian
menguntungkan strategi rotasi karena protokol berimbal hasil tertinggi
berpotensi terus berganti dari waktu ke waktu.

![](figures/hasil_korelasi_apy.png){width=60%}

Gambar 4.3: Korelasi APY antarprotokol

Potensi tersebut dikonfirmasi oleh analisis pemenang harian pada Gambar 4.4
pada 618 hari dengan data lengkap kelima protokol dalam rentang pengamatan bersama 15 Oktober 2024 sampai 3 Juli 2026. Tidak ada protokol yang selalu unggul: Fluid menjadi yang tertinggi
pada 41% hari, disusul Moonwell 31%, Morpho 19%, Compound V3 7%, dan Aave V3
1%. Apabila dana dapat selalu ditempatkan pada protokol terbaik setiap hari,
rerata APY yang diperoleh mencapai 8,35%, atau 1,16 poin persentase di atas
protokol statis terbaik. Selisih inilah ruang gerak yang diperebutkan oleh
strategi rotasi berbasis prediksi.

![](figures/hasil_pemenang_harian.png){width=90%}

Gambar 4.4: Protokol dengan APY tertinggi per hari beserta pangsa hari menang

## 4.3 Hasil Pelatihan Model

Pembentukan sekuens dengan pemeriksaan kontinuitas menghasilkan jumlah sampel
per protokol sebagaimana ditunjukkan Tabel 4.3. Periode validasi dan uji berisi jumlah
sampel yang hampir seragam antarprotokol karena dibatasi tanggal yang sama,
sedangkan jumlah sampel latih bervariasi mengikuti panjang riwayat
masing-masing *pool*. Fluid memiliki sampel latih paling sedikit (232) karena
merupakan *pool* termuda, sementara sampel validasi Moonwell berkurang menjadi
122 akibat celah data panjang yang dikeluarkan dari pembentukan sekuens.
Sampel uji Compound V3 berjumlah 184 karena datanya tersedia sampai 4 Juli
2026, sedangkan evaluasi strategi memakai 183 tanggal prediksi yang tersedia
untuk kelima protokol, yaitu 2 Januari sampai 3 Juli 2026.

Tabel 4.3: Jumlah sampel sekuens per protokol

| Protokol | Latih | Validasi | Uji |
|---|---|---|---|
| Aave V3 | 451 | 153 | 183 |
| Morpho | 351 | 153 | 183 |
| Compound V3 | 450 | 153 | 184 |
| Moonwell | 531 | 122 | 183 |
| Fluid | 232 | 153 | 183 |

*Grid search* delapan konfigurasi pada Tabel 3.3 dilakukan per protokol
dengan melatih satu model untuk setiap konfigurasi (*seed* 42) dan memilih
MAPE validasi terendah. Tabel 4.4 merekap MAPE validasi kedelapan
konfigurasi tersebut, dan Tabel 4.5 meringkas konfigurasi terpilih beserta
pelatihannya. Pola yang muncul konsisten dengan karakter data: deret yang
lebih *noisy* dan bergejolak (Compound V3, Moonwell, Fluid) memilih 32 unit
dengan regularisasi lebih kuat, bahkan Compound V3 memilih *window* pendek 14
hari yang sesuai dengan sifat lonjakannya yang cepat kembali ke rerata,
sedangkan konfigurasi 16 unit tidak pernah terpilih. Setiap konfigurasi
terpilih kemudian dilatih ulang sebagai *ensemble* tiga *seed* (42, 43, dan 44)
dan prediksi akhirnya adalah rata-rata ketiganya.

Tabel 4.4: MAPE validasi (%) setiap konfigurasi *grid search* per protokol (satu model per konfigurasi, *seed* 42); DO = *dropout*, RDO = *recurrent dropout*, *L* = panjang *window* (hari); konfigurasi terpilih dicetak tebal

| No. | Unit | DO | RDO | $L$ | Aave V3 | Morpho | Compound V3 | Moonwell | Fluid |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 64 | 0,1 | 0,0 | 30 | **3,749** | 4,654 | 19,771 | 18,615 | 7,643 |
| 2 | 64 | 0,3 | 0,1 | 30 | 4,125 | **3,899** | 18,925 | 16,995 | 7,350 |
| 3 | 32 | 0,1 | 0,0 | 30 | 4,839 | 6,001 | 19,662 | 16,680 | 4,942 |
| 4 | 32 | 0,3 | 0,1 | 30 | 4,635 | 5,721 | 18,081 | **16,355** | **4,854** |
| 5 | 16 | 0,3 | 0,1 | 30 | 8,081 | 15,849 | 19,457 | 16,936 | 6,967 |
| 6 | 64 | 0,1 | 0,0 | 14 | 3,925 | 5,346 | 18,504 | 20,385 | 7,020 |
| 7 | 32 | 0,3 | 0,1 | 14 | 4,937 | 5,858 | **17,644** | 18,770 | 4,986 |
| 8 | 16 | 0,3 | 0,1 | 14 | 5,834 | 14,530 | 18,467 | 19,197 | 6,009 |

Tabel 4.5: Konfigurasi terpilih hasil *grid search* dan ringkasan pelatihan

| Protokol | Unit | *Dropout* | *Recurrent dropout* | *Window* | *Epoch* berhenti | *Loss* validasi terbaik |
|---|---|---|---|---|---|---|
| Aave V3 | 64 | 0,1 | 0,0 | 30 | 26 | 0,0047 |
| Morpho | 64 | 0,3 | 0,1 | 30 | 40 | 0,0085 |
| Compound V3 | 32 | 0,3 | 0,1 | 14 | 96 | 0,2703 |
| Moonwell | 32 | 0,3 | 0,1 | 30 | 95 | 0,1521 |
| Fluid | 32 | 0,3 | 0,1 | 30 | 39 | 0,0295 |

Kurva *loss* pelatihan dan validasi kelima model pada Gambar 4.5 menunjukkan
*loss* latih yang menurun secara konsisten dan *loss* validasi yang stabil tanpa
tren menanjak, dengan titik hitam (bobot terpakai) menandai *epoch* bobot terbaik yang dipakai model final. Pengecualiannya adalah Aave V3: *loss* validasinya sudah rendah dan
datar sejak *epoch* pertama, sehingga bobot terbaik berasal dari *epoch*
pertama dan pelatihan berhenti pada *epoch* ke-26 setelah 25 *epoch* tanpa
perbaikan. Model Aave V3 dengan demikian nyaris tidak belajar dari pola
validasi, sejalan dengan deretnya yang paling stabil sepanjang data (Tabel
4.2) sehingga prediksinya
dekat dengan nilai terakhir. *Loss* latih yang berada di atas
*loss* validasi pada sebagian panel merupakan perilaku yang wajar di sini
karena dua sebab, yaitu *dropout* hanya aktif pada saat pelatihan dan periode
latih memuat rezim pasar 2023–2024 yang jauh lebih bergejolak daripada
periode validasi yang relatif tenang.

![](figures/hasil_kurva_loss.png)

Gambar 4.5: Kurva *loss* pelatihan dan validasi tiap protokol

## 4.4 Hasil Pengujian Model Prediksi

Kinerja prediksi pada periode uji, yang dimulai 1 Januari 2026 sehingga
prediksinya bertanggal 2 Januari sampai 3 Juli 2026 (183 hari), disajikan pada
Tabel 4.6, didampingi *naive baseline* yang mengasumsikan APY esok sama dengan
hari ini. Tingkat akurasi model, dihitung sebagai 100% dikurangi MAPE, berada
pada rentang 82,5% sampai 91,9% sehingga kelima protokol melampaui sasaran
penelitian sebesar 70%. Akurasi tertinggi dicapai pada Aave V3 (91,9%) yang
deretnya paling stabil sepanjang data (Tabel 4.2), sedangkan terendah pada
Moonwell (82,5%) yang paling bergejolak, baik sepanjang data maupun pada
periode uji. Hubungan itu tidak berlaku mutlak: Morpho memiliki deret paling
tenang pada periode uji tetapi akurasinya hanya peringkat ketiga karena bias
prediksi yang dibahas di bawah.

Tabel 4.6: Metrik prediksi periode uji: LSTM dan *naive baseline*

| Protokol | RMSE | MAE | MAPE (%) | Akurasi (%) | MAPE *naive* (%) | Akurasi *naive* (%) |
|---|---|---|---|---|---|---|
| Aave V3 | 1,316 | 0,360 | 8,083 | 91,9 | 6,015 | 94,0 |
| Morpho | 0,525 | 0,442 | 10,566 | 89,4 | 4,833 | 95,2 |
| Compound V3 | 0,946 | 0,656 | 16,024 | 84,0 | 15,124 | 84,9 |
| Moonwell | 2,491 | 1,023 | 17,502 | 82,5 | 14,282 | 85,7 |
| Fluid | 1,911 | 0,683 | 9,677 | 90,3 | 9,211 | 90,8 |

Hasil tersebut sekaligus menjawab rumusan masalah pertama: model LSTM mampu
memprediksi imbal hasil harian dengan akurasi 82,5–91,9% pada kelima protokol.
*Naive baseline* tetap unggul pada seluruh protokol, tipis pada empat protokol
dengan selisih MAPE 0,5 sampai 3,2 poin persentase dan lebar pada Morpho
(5,7 poin persentase), temuan yang dilaporkan apa adanya dan lazim
pada deret keuangan yang sangat persisten: nilai hari ini memang merupakan
penebak terbaik untuk esok pada sebagian besar hari tenang. Meskipun demikian,
sebagaimana ditunjukkan Subbab 4.5, keunggulan MAPE *naive baseline* tidak serta-merta
berarti keputusan investasinya lebih baik, karena kualitas keputusan
rotasi ditentukan oleh kemampuan menangkap perubahan besar antarprotokol,
bukan oleh ketepatan pada hari-hari tenang.

Perbandingan visual prediksi terhadap nilai aktual pada Gambar 4.6
memperlihatkan prediksi yang mengikuti pola deret dengan mulus namun tampak mengalami *lag* sekitar satu hari pada saat lonjakan. Perilaku ini merupakan
konsekuensi alami *point forecast* pada deret hampir *random walk*: ramalan
optimal selalu berada dekat nilai terakhir, dan nilai tambah model terletak
pada koreksi kecil terarah yang diberikannya, bukan pada kemampuan menebak
lonjakan yang secara fundamental tidak terprediksi. *Scatter plot* pada
Gambar 4.7 menunjukkan titik-titik yang mengumpul di sekitar garis diagonal.
Gambar 4.6 sekaligus memperlihatkan satu bias sistematis yang jelas: prediksi Morpho berada di bawah nilai
aktual pada 92% hari uji dengan rerata selisih −0,37 poin persentase, yang
menjelaskan MAPE Morpho yang jauh di atas *naive baseline*. Pada protokol lain
biasnya kecil, yaitu rerata selisih +0,11 poin persentase pada Aave V3, +0,09
pada Compound V3, +0,22 pada Moonwell, dan −0,02 pada Fluid.

![](figures/hasil_aktual_vs_prediksi.png){width=80%}

Gambar 4.6: APY aktual dan prediksi LSTM pada periode uji

![](figures/hasil_scatter_prediksi.png){width=48%}

Gambar 4.7: *Scatter plot* prediksi terhadap nilai aktual

Sebagai analisis pelengkap, *confusion matrix* arah pergerakan APY pada
Gambar 4.8 menghasilkan akurasi arah keseluruhan 54,3%, dengan rincian per
protokol Compound V3 60,9%, Moonwell 60,7%, Fluid 52,5%, Aave V3 49,2%, dan
Morpho 48,1%. Angka yang hanya sedikit di atas 50% ini mendekati batas wajar
prediksi arah harian pada deret hampir *random walk*, dan menariknya justru
dua protokol dengan MAPE terburuk (Compound V3 dan Moonwell) memiliki akurasi
arah terbaik karena lonjakan APY keduanya bersifat kembali ke rerata sehingga
arah pembalikannya lebih mudah diantisipasi. Beberapa upaya perbaikan akurasi
arah telah diuji, meliputi kalibrasi ambang keputusan pada data validasi dan
penambahan fitur lintas protokol, namun tidak memberikan perbaikan yang
konsisten antarprotokol sehingga tidak diadopsi dan dilaporkan sebagai hasil
negatif.

![](figures/hasil_cm_arah.png)

Gambar 4.8: *Confusion matrix* arah pergerakan APY (seluruh protokol)

## 4.5 Hasil Pengujian Strategi Investasi

### 4.5.1 Komposisi Imbal Hasil dan Parameter Strategi

Sebelum simulasi, komposisi imbal hasil kelima *pool* pada periode uji
diperiksa untuk menerapkan mekanisme akrual riil pada Persamaan (3.7).
Sebagaimana ditunjukkan Tabel 4.7, porsi insentif token terhadap APY total sangat
bervariasi, dari nol pada Aave V3 hingga 27,0% pada Fluid, sehingga pemodelan
efisiensi *harvest* insentif menjadi relevan terutama bagi Fluid dan Moonwell.

Tabel 4.7: Porsi insentif (`apyReward`) terhadap APY total periode uji

| Protokol | Porsi insentif (%) |
|---|---|
| Aave V3 | 0,0 |
| Morpho | 0,4 |
| Compound V3 | 4,9 |
| Moonwell | 17,9 |
| Fluid | 27,0 |

Parameter strategi dipilih dari *grid* simulasi pada periode validasi dengan
biaya *mean* harian $\bar{f}_t$, sebagaimana ditunjukkan Tabel 4.8. *Grid* sengaja dibuat lebar,
ambang $\delta$ dari 0 (rotasi murni, tanpa saringan) sampai 3,0 poin persentase
dan interval *rebalancing* $k$ dari 1 sampai 14 hari, agar yang terlihat bukan satu titik
terbaik melainkan bentuk permukaannya. Pada biaya riil yang hanya sekitar
satu sen per perpindahan, seluruh *grid* berada dalam rentang sempit 6,89
sampai 7,48%; biaya tidak lagi menjadi penentu, yang menentukan adalah
ketepatan waktu perpindahan. Rotasi harian tanpa ambang berpindah 30 kali
dalam 122 hari validasi yang prediksi kelima protokolnya tersedia (tanggal
target 2 September 2025 sampai 1 Januari 2026) dan menghasilkan 7,39%; sel terendah adalah ambang
0,1 dengan $k$ = 14 hari (6,89%) yang dua perpindahannya jatuh pada waktu yang
salah; *plateau* maksimum 7,48% dicapai delapan sel sekaligus ($\delta$ 0,5
sampai 1,5 pada $k$ = 14 hari, dan $\delta$ 1,0 sampai 1,5 pada $k$ = 7 hari). Kedelapan
sel itu menghasilkan satu perpindahan validasi yang persis sama, sehingga
periode validasi tidak dapat membedakannya. Di atas 1,5 poin persentase
strategi tidak pernah berpindah dan ROI-nya menjadi 7,34%, yaitu ROI diam di
protokol awal. Seri dipecahkan dengan aturan yang ditetapkan di muka:
memilih sel pertama dalam urutan *grid*, yaitu ambang terendah lalu interval
terpendek ($k$ terkecil), dengan alasan ambang yang lebih tinggi hanya menambah pembatasan
tanpa manfaat yang terbukti di validasi. Aturan itu memilih $\delta$ = 0,5 poin
persentase dan $k$ = 14 hari, yang kemudian dikunci. Gambar 4.9
memvisualkan *grid* tersebut beserta jumlah perpindahan di setiap selnya, dan
konsekuensi *tie-breaker* diperiksa lebih lanjut pada Subbab 4.5.3.

Tabel 4.8: ROI tahunan periode validasi (%) dan jumlah perpindahan (dalam kurung, 122 hari) pada *grid* ambang × interval *rebalancing*, biaya *mean* harian; sel terpilih dicetak tebal

| Ambang $\delta$ (pp) | $k$ = 1 | $k$ = 2 | $k$ = 3 | $k$ = 5 | $k$ = 7 | $k$ = 14 |
|---|---|---|---|---|---|---|
| 0,00 | 7,39 (30) | 7,38 (16) | 7,34 (16) | 7,30 (7) | 7,35 (8) | 7,26 (4) |
| 0,10 | 7,38 (24) | 7,37 (12) | 7,30 (14) | 7,30 (7) | 7,35 (8) | 6,89 (2) |
| 0,25 | 7,42 (15) | 7,38 (8) | 7,36 (8) | 7,30 (7) | 7,39 (4) | 7,39 (2) |
| 0,50 | 7,38 (12) | 7,39 (6) | 7,39 (6) | 7,27 (6) | 7,45 (4) | **7,48 (1)** |
| 0,75 | 7,42 (8) | 7,40 (6) | 7,37 (4) | 7,30 (6) | 7,35 (4) | 7,48 (1) |
| 1,00 | 7,42 (4) | 7,42 (4) | 7,34 (0) | 7,36 (4) | 7,48 (1) | 7,48 (1) |
| 1,25 | 7,38 (4) | 7,38 (4) | 7,34 (0) | 7,39 (3) | 7,48 (1) | 7,48 (1) |
| 1,50 | 7,39 (3) | 7,34 (3) | 7,34 (0) | 7,39 (3) | 7,48 (1) | 7,48 (1) |
| 2,00 | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) |
| 3,00 | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) |

![](figures/hasil_kisi_validasi.png)

Gambar 4.9: ROI tahunan periode validasi dan jumlah perpindahan terhadap ambang untuk tiap interval *rebalancing*

### 4.5.2 Kinerja Strategi pada Periode Uji

Hasil simulasi 183 hari periode uji dengan modal awal US\$10.000 dan biaya
*mean* harian $\bar{f}_t$ pada setiap perpindahan disajikan pada Tabel 4.9;
rotasi LSTM berambang dan rotasi naif memakai parameter terkunci dari
validasi, yaitu ambang 0,5 poin persentase dan interval *rebalancing* 14
hari, sedangkan rotasi LSTM murni memakai ambang nol dan interval satu hari.
Setiap kolom mempunyai arti yang berbeda dan perlu dibaca dengan tepat. ROI
periode uji (ROI total) adalah keuntungan kumulatif sepanjang 183 hari
relatif terhadap modal awal, Persamaan (3.11); ROI tahunan adalah ROI
periode uji yang disetahunkan secara majemuk, Persamaan (3.12), sehingga
dapat disandingkan langsung dengan APY; *Sharpe ratio* adalah rerata imbal
hasil harian dibagi simpangan bakunya dikali akar 365, Persamaan (3.13);
*maximum drawdown* adalah penurunan terdalam dari puncak ekuitas ke lembah
berikutnya, Persamaan (3.14); dan jumlah pindah adalah berapa kali
seluruh saldo dipindahkan, yang masing-masing dikenai biaya hari itu. Kedua
strategi rotasi LSTM menempati dua peringkat teratas dan mengungguli
seluruh strategi pasif, termasuk yang terbaik di antaranya, *stake and
hold* pada Fluid (ROI total 2,606%, ROI tahunan 5,26%). Rotasi LSTM murni
mencapai ROI total 2,691% dalam 183 hari, setara 5,44% tahunan, dengan 34
perpindahan yang seluruhnya hanya menelan US\$0,93; rotasi LSTM berambang
mencapai 2,640% (5,33% tahunan) dengan dua perpindahan yang menelan US\$0,03.
Karena semua strategi diuji pada 183 hari yang sama, urutan peringkat pada
ROI total dan ROI tahunan selalu identik; keduanya dilaporkan agar hasil yang
benar-benar terjadi (ROI total) dan penyetaraannya dengan APY (ROI tahunan)
sama-sama terbaca. Rotasi murni lebih
tinggi karena memeriksa peringkat prediksi setiap hari, sedangkan
konfigurasi terkunci hanya memeriksanya tiap 14 hari; pada interval harian
yang sama, versi berambang 0,1 sampai 1,0 poin persentase justru lebih
tinggi lagi daripada rotasi murni (Subbab 4.5.3). Pada biaya sekecil ini,
kesalahan perpindahan yang cepat dikoreksi juga hampir tidak berbiaya.

Tabel 4.9: Kinerja seluruh strategi pada periode uji (183 hari; biaya *mean* harian; rotasi LSTM berambang dan rotasi naif memakai ambang 0,5 pp dan *k* = 14 hari, rotasi LSTM murni ambang 0 dan *k* = 1 hari)

| Strategi | ROI total (%) | ROI tahunan (%) | *Sharpe ratio* (tahunan) | *Maximum drawdown* (%) | Pindah |
|---|---|---|---|---|---|
| Rotasi LSTM murni | **2,691** | **5,44** | 39,2 | 0,0 | 34 |
| Rotasi LSTM berambang | 2,640 | 5,33 | 38,3 | 0,0 | 2 |
| Hold Fluid | 2,606 | 5,26 | 38,6 | 0,0 | 0 |
| Rotasi naif | 2,500 | 5,05 | 63,8 | 0,0 | 4 |
| Hold Moonwell | 2,417 | 4,88 | 36,6 | 0,0 | 0 |
| Basket rata | 2,124 | 4,28 | 89,9 | 0,0 | 0 |
| Hold Morpho | 2,093 | 4,22 | 147,2 | 0,0 | 0 |
| Hold Compound V3 | 1,874 | 3,77 | 67,8 | 0,0 | 0 |
| Hold Aave V3 | 1,634 | 3,29 | 59,0 | 0,0 | 0 |

Empat perbandingan pada tabel tersebut menjawab rumusan masalah kedua secara
berlapis. Pertama, terhadap strategi pasif terbaik (Hold Fluid), rotasi
murni unggul 0,18 dan rotasi berambang 0,07 poin persentase tahunan.
Perlu dicatat bahwa memilih Fluid sebagai tempat diam memerlukan
pengetahuan setelah kejadian, sedangkan pembanding pasif yang adil secara
*ex ante*, yaitu *basket* rata, tertinggal jauh pada 4,28%. Kedua, terhadap
rotasi naif (5,05%) yang memakai aturan dan biaya identik dengan rotasi
berambang, keunggulan 0,28 poin persentase murni bersumber dari kualitas
prediksi model, bukan dari gagasan rotasinya. Ketiga, seluruh nilai
*maximum drawdown* praktis nol dan *Sharpe ratio* seluruh strategi sangat
tinggi karena imbal hasil *lending stablecoin* hampir selalu positif setiap
hari; Sharpe tertinggi justru dimiliki strategi berdiversifikasi (*basket*)
dan Morpho yang deret imbal hasilnya paling stabil pada periode uji
(simpangan baku 0,56 poin persentase), sehingga metrik ini
lebih tepat dibaca sebagai indikator kehalusan pertumbuhan daripada pembeda
profitabilitas. Keempat, terhadap rotasi murni yang memakai prediksi
identik, ambang histeresis memangkas jumlah perpindahan dari 34 menjadi 2
dengan mengorbankan 0,11 poin persentase pada biaya riil; *trade-off* itu
berbalik menguntungkan ambang ketika biaya per perpindahan jauh lebih tinggi
atau modal kecil, sebagaimana ditunjukkan skenario biaya berikut dan
analisis sensitivitas pada Subbab 4.5.4.

Biaya utama di atas dihitung dari transaksi nyata ke *smart contract* Aave V3 Pool di
Base sesuai rancangan Subbab 3.8.2 (Persamaan (3.9) dan (3.10)), dengan empat
skenario pembanding yang sama: tanpa biaya, $Q_{0,10}$, $Q_{0,90}$, dan biaya
tetap US\$0,30 per perpindahan. Nilai minimum dan maksimum absolut
tidak dipakai sebagai skenario karena tidak mewakili transaksi pada umumnya:
rerata maksimum harian (US\$1,71) lebih dari seratus kali rerata biaya *mean*
harian (US\$0,0152). Tabel 4.10 meringkas data tersebut pada periode uji. Pada
hari tipikal, yaitu median antarhari, biaya satu perpindahan sekitar
US\$0,004 pada $Q_{0,10}$, US\$0,01 pada *mean* harian, dan US\$0,015 pada
$Q_{0,90}$. Untuk *mean* harian dan $Q_{0,90}$ angka ini lebih rendah daripada
rerata periode uji pada Tabel 4.10 (US\$0,0152 dan US\$0,0271) karena rerata
terangkat oleh hari lonjakan *gas*, sedangkan untuk $Q_{0,10}$ keduanya sama. *Mean* harian sendiri berkisar
US\$0,0038 sampai US\$0,26, selisih 68 kali. Biaya tetap US\$0,30 dengan
demikian sekitar 20 kali rerata biaya *mean* harian periode uji dan
hanya tersentuh pada hari lonjakan *gas*. Gambar 4.10 memperlihatkan deret
harian ketiga tingkat biaya itu bersama garis biaya tetap.

Tabel 4.10: Biaya riil satu perpindahan (dua transaksi ke Aave V3 Pool di Base) pada periode uji, US\$

| Ukuran harian | Rerata periode uji | Hari termurah | Hari termahal |
|---|---|---|---|
| Minimum harian | 0,0008 | – | – |
| $Q_{0,10}$ (persentil ke-10) | 0,0040 | 0,0016 | 0,0114 |
| Median transaksi harian | 0,0078 | – | – |
| *Mean* harian $\bar{f}_t$ (biaya utama) | 0,0152 | 0,0038 | 0,2579 |
| $Q_{0,90}$ (persentil ke-90) | 0,0271 | 0,0063 | 0,8261 |
| Maksimum harian | 1,7063 | – | – |
| Biaya tetap (skenario pesimis) | 0,30 | 0,30 | 0,30 |

![](figures/hasil_biaya_harian.png)

Gambar 4.10: Biaya riil satu perpindahan per hari pada tiga tingkat biaya, dibandingkan biaya tetap US\$0,30 (sumbu logaritmik)

Tabel 4.11 menyajikan ROI total, Tabel 4.12 ROI tahunan seluruh
strategi pada kelima skenario, dan Tabel 4.13 total biaya perpindahan yang
dibayar strategi rotasi. Strategi yang
tidak berpindah tidak terpengaruh skenario mana pun. Rotasi LSTM berambang
hampir tidak terpengaruh pula: dua perpindahannya menelan US\$0,01 sampai
US\$0,03 pada biaya riil dan US\$0,60 pada biaya tetap, sehingga ROI-nya tetap
5,32 sampai 5,34% dan selalu di atas seluruh strategi pasif. Rotasi murni
adalah yang paling peka: 5,46% tanpa biaya, 5,42 sampai 5,45% pada tiga
skenario biaya riil karena 34 perpindahannya hanya menelan US\$0,15 sampai
US\$1,93, tetapi jatuh ke 5,25%, di bawah Hold Fluid, pada biaya tetap
US\$0,30 ketika perpindahan yang sama menelan US\$10,20. Dua hal ditarik dari
sini. Pertama, sinyal prediksi LSTM sendiri bernilai: pada biaya nyata,
mengikutinya setiap hari mengalahkan semua strategi pada Tabel 4.12 pada
ketiga tingkat biaya riil, termasuk $Q_{0,90}$. Kedua, pada biaya *gas* Base di
periode uji dan modal US\$10.000, konfigurasi terkunci ($k$ = 14) tidak
melampaui rotasi murni; selisih itu berasal dari interval 14 hari, bukan
dari ambang, karena pada interval harian setiap ambang 0,1 sampai 1,0 poin
persentase mengalahkan rotasi murni (Subbab 4.5.3). Manfaat ambang terhadap
biaya baru terlihat ketika rasio biaya terhadap modal besar, yaitu kondisi
yang diwakili skenario biaya tetap US\$0,30 dan yang dibahas lebih lanjut
pada analisis sensitivitas Subbab 4.5.4.

Tabel 4.11: ROI total (%) seluruh strategi selama 183 hari periode uji pada lima skenario biaya perpindahan; biaya utama adalah *mean* harian

| Strategi | Pindah | Tanpa biaya | $Q_{0,10}$ | **$\bar{f}_t$ (*mean*)** | $Q_{0,90}$ | Tetap US\$0,30 |
|---|---|---|---|---|---|---|
| Rotasi LSTM murni | 34 | **2,700** | **2,699** | **2,691** | **2,680** | 2,597 |
| Rotasi LSTM berambang | 2 | 2,640 | 2,640 | 2,640 | 2,640 | **2,634** |
| Hold Fluid | 0 | 2,606 | 2,606 | 2,606 | 2,606 | 2,606 |
| Rotasi naif | 4 | 2,501 | 2,501 | 2,500 | 2,499 | 2,489 |
| Hold Moonwell | 0 | 2,417 | 2,417 | 2,417 | 2,417 | 2,417 |
| Basket rata | 0 | 2,124 | 2,124 | 2,124 | 2,124 | 2,124 |
| Hold Morpho | 0 | 2,093 | 2,093 | 2,093 | 2,093 | 2,093 |
| Hold Compound V3 | 0 | 1,874 | 1,874 | 1,874 | 1,874 | 1,874 |
| Hold Aave V3 | 0 | 1,634 | 1,634 | 1,634 | 1,634 | 1,634 |

Tabel 4.12: ROI tahunan (%) seluruh strategi pada lima skenario biaya perpindahan; biaya utama adalah *mean* harian

| Strategi | Pindah | Tanpa biaya | $Q_{0,10}$ | **$\bar{f}_t$ (*mean*)** | $Q_{0,90}$ | Tetap US\$0,30 |
|---|---|---|---|---|---|---|
| Rotasi LSTM murni | 34 | **5,46** | **5,45** | **5,44** | **5,42** | 5,25 |
| Rotasi LSTM berambang | 2 | 5,34 | 5,34 | 5,33 | 5,33 | **5,32** |
| Hold Fluid | 0 | 5,26 | 5,26 | 5,26 | 5,26 | 5,26 |
| Rotasi naif | 4 | 5,05 | 5,05 | 5,05 | 5,05 | 5,03 |
| Hold Moonwell | 0 | 4,88 | 4,88 | 4,88 | 4,88 | 4,88 |
| Basket rata | 0 | 4,28 | 4,28 | 4,28 | 4,28 | 4,28 |
| Hold Morpho | 0 | 4,22 | 4,22 | 4,22 | 4,22 | 4,22 |
| Hold Compound V3 | 0 | 3,77 | 3,77 | 3,77 | 3,77 | 3,77 |
| Hold Aave V3 | 0 | 3,29 | 3,29 | 3,29 | 3,29 | 3,29 |

Tabel 4.13: Total biaya perpindahan yang dibayar strategi rotasi pada periode uji (US\$); strategi *hold* dan *basket* tidak berpindah

| Strategi | Pindah | $Q_{0,10}$ | **$\bar{f}_t$ (*mean*)** | $Q_{0,90}$ | Tetap US\$0,30 |
|---|---|---|---|---|---|
| Rotasi LSTM murni | 34 | 0,15 | 0,93 | 1,93 | 10,20 |
| Rotasi LSTM berambang | 2 | 0,01 | 0,03 | 0,03 | 0,60 |
| Rotasi naif | 4 | 0,02 | 0,10 | 0,25 | 1,20 |

Agar jelas berapa yang sebenarnya dibayar pada hari-hari perpindahan itu
terjadi, Tabel 4.14 merinci seluruh 34 perpindahan rotasi murni satu per satu:
tanggal, protokol asal dan tujuan, harga ETH hari itu (kurs yang mengubah
biaya *gas* dalam ETH menjadi dolar; yang dipindahkan selalu seluruh saldo
USDC), serta biaya riil satu perpindahan pada tiga tingkat biaya. Perpindahan itu menumpuk pada
akhir Januari dan Februari (14 dari 34), ketika prediksi kelima protokol berdekatan dan peringkatnya
berganti hampir setiap hari, lalu menjarang menjadi bolak-balik Moonwell dan
Fluid. Hari
termahal adalah 5 Februari 2026, ketika lonjakan *gas* Base menaikkan biaya *mean* harian menjadi US\$0,26 dan persentil ke-90 menjadi US\$0,83, dan hanya pada
hari seperti itulah asumsi tetap US\$0,30 tersentuh. Pada 6 Februari 2026 *mean* harian (US\$0,0890) bahkan
melebihi persentil ke-90 (US\$0,0594) karena segelintir transaksi berbiaya
ekstrem menarik rerata ke atas tanpa menggeser persentil. Dua perpindahan strategi
berambang jatuh pada hari tenang (27 Maret dan 22 Mei) dengan biaya *mean*
harian US\$0,013 dan US\$0,020. Angka US\$0,30 dengan demikian bukan perkiraan biaya,
melainkan skenario pesimis yang mewakili hari lonjakan *gas* atau jaringan yang
jauh lebih mahal daripada Base.

Tabel 4.14: Rincian biaya riil setiap perpindahan strategi rotasi LSTM murni pada periode uji (US\$ per perpindahan, dua transaksi)

| Tanggal | Dari | Ke | Harga ETH (US\$) | $Q_{0,10}$ | *Mean* harian | $Q_{0,90}$ |
|---|---|---|---|---|---|---|
| 2026-01-31 | Moonwell | Aave V3 | 2.703 | 0,0114 | 0,1446 | 0,3185 |
| 2026-02-01 | Aave V3 | Fluid | 2.445 | 0,0096 | 0,0414 | 0,0760 |
| 2026-02-04 | Fluid | Aave V3 | 2.344 | 0,0051 | 0,0482 | 0,1046 |
| 2026-02-05 | Aave V3 | Fluid | 2.143 | 0,0114 | 0,2579 | 0,8261 |
| 2026-02-06 | Fluid | Aave V3 | 2.143 | 0,0039 | 0,0890 | 0,0594 |
| 2026-02-11 | Aave V3 | Fluid | 2.020 | 0,0033 | 0,0114 | 0,0228 |
| 2026-02-12 | Fluid | Aave V3 | 1.946 | 0,0024 | 0,0082 | 0,0149 |
| 2026-02-14 | Aave V3 | Fluid | 2.048 | 0,0027 | 0,0087 | 0,0147 |
| 2026-02-15 | Fluid | Aave V3 | 2.086 | 0,0023 | 0,0079 | 0,0148 |
| 2026-02-16 | Aave V3 | Fluid | 1.997 | 0,0025 | 0,0101 | 0,0148 |
| 2026-02-18 | Fluid | Moonwell | 1.992 | 0,0026 | 0,0109 | 0,0207 |
| 2026-02-20 | Moonwell | Fluid | 1.948 | 0,0042 | 0,0112 | 0,0185 |
| 2026-02-27 | Fluid | Moonwell | 1.931 | 0,0053 | 0,0120 | 0,0202 |
| 2026-02-28 | Moonwell | Fluid | 1.931 | 0,0050 | 0,0150 | 0,0254 |
| 2026-03-01 | Fluid | Moonwell | 1.965 | 0,0045 | 0,0104 | 0,0174 |
| 2026-03-04 | Moonwell | Morpho | 2.027 | 0,0046 | 0,0119 | 0,0198 |
| 2026-03-05 | Morpho | Moonwell | 2.127 | 0,0043 | 0,0090 | 0,0148 |
| 2026-03-11 | Moonwell | Fluid | 2.036 | 0,0040 | 0,0085 | 0,0132 |
| 2026-03-12 | Fluid | Moonwell | 2.051 | 0,0042 | 0,0115 | 0,0146 |
| 2026-03-23 | Moonwell | Fluid | 2.053 | 0,0040 | 0,0132 | 0,0184 |
| 2026-04-11 | Fluid | Moonwell | 2.245 | 0,0042 | 0,0083 | 0,0128 |
| 2026-04-12 | Moonwell | Fluid | 2.286 | 0,0042 | 0,0084 | 0,0129 |
| 2026-05-09 | Fluid | Moonwell | 2.307 | 0,0046 | 0,0080 | 0,0128 |
| 2026-05-12 | Moonwell | Fluid | 2.369 | 0,0043 | 0,0106 | 0,0140 |
| 2026-05-15 | Fluid | Moonwell | 2.281 | 0,0044 | 0,0122 | 0,0154 |
| 2026-06-09 | Moonwell | Fluid | 1.690 | 0,0033 | 0,0085 | 0,0134 |
| 2026-06-15 | Fluid | Morpho | 1.725 | 0,0035 | 0,0090 | 0,0134 |
| 2026-06-16 | Morpho | Moonwell | 1.795 | 0,0036 | 0,0104 | 0,0119 |
| 2026-06-18 | Moonwell | Fluid | 1.748 | 0,0034 | 0,0078 | 0,0132 |
| 2026-06-21 | Fluid | Moonwell | 1.739 | 0,0035 | 0,0066 | 0,0107 |
| 2026-06-24 | Moonwell | Fluid | 1.666 | 0,0035 | 0,0259 | 0,0475 |
| 2026-06-25 | Fluid | Moonwell | 1.620 | 0,0035 | 0,0566 | 0,0710 |
| 2026-07-01 | Moonwell | Fluid | 1.570 | 0,0031 | 0,0090 | 0,0144 |
| 2026-07-03 | Fluid | Moonwell | 1.698 | 0,0035 | 0,0083 | 0,0128 |
| **Total (34)** | | | | **0,15** | **0,93** | **1,93** |

*Equity curve* pada Gambar 4.11 memperlihatkan lintasan kedua strategi
rotasi LSTM yang berakhir di atas seluruh strategi pasif, dengan rotasi
murni tertinggi dan rotasi berambang kedua. Pola alokasi kedua strategi
LSTM pada Gambar 4.12 kontras: rotasi murni berpindah 34 kali, menumpuk pada
akhir Januari dan Februari ketika peringkat prediksi berganti hampir setiap hari, lalu
bolak-balik antara Moonwell dan Fluid, sedangkan versi berambang sederhana
namun efektif: memegang Moonwell sejak
awal Januari, berpindah ke Fluid pada 27 Maret ketika prediksi
menunjukkan pergeseran keunggulan, lalu kembali ke Moonwell pada 22 Mei,
dengan total hanya dua perpindahan. *Confusion matrix* pemilihan protokol
pada Gambar 4.13 mencatat strategi berambang berada pada protokol ber-APY
riil tertinggi pada 51,9% hari dan rotasi murni pada 54,6% hari, keduanya
jauh di atas peluang acak 20% untuk lima pilihan; rotasi murni lebih sering
tepat sasaran, tetapi memerlukan 34 perpindahan untuk itu. Ringkasan perbandingan
ROI seluruh strategi divisualkan pada Gambar 4.14.

![](figures/hasil_kurva_ekuitas.png)

Gambar 4.11: *Equity curve* seluruh strategi pada periode uji

![](figures/hasil_alokasi_harian.png)

Gambar 4.12: Alokasi harian strategi rotasi LSTM murni dan rotasi LSTM berambang

![](figures/hasil_cm_pemilihan.png){width=60%}

Gambar 4.13: *Confusion matrix* pemilihan protokol harian rotasi LSTM berambang

![](figures/hasil_roi_bar.png){width=80%}

Gambar 4.14: Perbandingan ROI tahunan antarstrategi

### 4.5.3 Eksplorasi Ambang pada Periode Uji

Parameter strategi telah dikunci dari validasi, sehingga *grid* pada bagian
ini bukan pemilihan parameter melainkan analisis *post hoc*: seberapa peka
hasil uji terhadap ambang bila ambang diturunkan bertahap sampai nol atau
dinaikkan sampai 3 poin persentase pada interval terpilih $k$ = 14 hari,
untuk kelima skenario biaya. Tabel 4.15 dan Gambar 4.15 memperlihatkan
bentuk yang sama dengan *grid* validasi. Pada biaya utama, menurunkan ambang
ke 0,1 atau 0,25 menambah perpindahan dari dua menjadi empat tanpa menambah
imbal hasil (ROI total 2,628%, tahunan 5,31%), dan menurunkannya sampai nol
menambah menjadi enam perpindahan dengan 2,588% (5,23% tahunan), karena perpindahan tambahan itu mengejar selisih
prediksi yang tidak bertahan. Rentang 0,5 sampai 0,75 poin persentase adalah
puncaknya (ROI total 2,640%, tahunan 5,33%). Menaikkan ambang ke 1,0 sampai 2,0 masih menghasilkan dua
perpindahan, tetapi perpindahan kembali ke Moonwell tertunda hingga ambang
terlampaui sehingga ROI turun ke 5,14%, di bawah Hold Fluid; dan pada 3,0
poin persentase strategi tidak pernah berpindah dan berakhir pada ROI
Moonwell, 4,88%. Karena pada interval 14 hari perpindahan paling banyak
hanya enam, keempat skenario biaya riil dan tanpa biaya praktis berimpit;
hanya biaya tetap US\$0,30 yang terlihat memotong 0,04 poin persentase pada ambang
nol. Perbedaan antarskenario biaya baru menjadi besar pada rotasi harian
tanpa ambang, seperti terlihat pada Tabel 4.11 dan 4.12.

Tabel 4.15: Eksplorasi ambang pada periode uji (*k* = 14 hari): ROI total dan ROI tahunan pada biaya utama, serta ROI tahunan pada empat skenario biaya lain di empat kolom terakhir (%)

| Ambang $\delta$ (pp) | Pindah | ROI total (*mean* harian) | ROI tahunan (*mean* harian) | Tanpa biaya | $Q_{0,10}$ | $Q_{0,90}$ | Tetap US\$0,30 |
|---|---|---|---|---|---|---|---|
| 0,00 | 6 | 2,588 | 5,23 | 5,23 | 5,23 | 5,23 | 5,19 |
| 0,10 | 4 | 2,628 | 5,31 | 5,31 | 5,31 | 5,31 | 5,29 |
| 0,25 | 4 | 2,628 | 5,31 | 5,31 | 5,31 | 5,31 | 5,29 |
| 0,50 | 2 | **2,640** | **5,33** | 5,34 | 5,34 | 5,33 | 5,32 |
| 0,75 | 2 | **2,640** | **5,33** | 5,34 | 5,34 | 5,33 | 5,32 |
| 1,00 | 2 | 2,543 | 5,14 | 5,14 | 5,14 | 5,13 | 5,13 |
| 1,25 | 2 | 2,543 | 5,14 | 5,14 | 5,14 | 5,13 | 5,13 |
| 1,50 | 2 | 2,543 | 5,14 | 5,14 | 5,14 | 5,13 | 5,13 |
| 2,00 | 2 | 2,543 | 5,14 | 5,14 | 5,14 | 5,13 | 5,13 |
| 3,00 | 0 | 2,417 | 4,88 | 4,88 | 4,88 | 4,88 | 4,88 |

![](figures/hasil_ambang_uji.png){width=85%}

Gambar 4.15: ROI periode uji terhadap ambang pada lima skenario biaya, dibandingkan Hold Fluid

Eksplorasi yang sama pada interval harian ($k$ = 1), yaitu interval rotasi
murni, memberi gambaran yang lebih tajam tentang peran ambang. Pada biaya
utama, setiap ambang dari 0,1 sampai 1,0 poin persentase mengalahkan rotasi
murni: ROI tahunan 5,46%, 5,49%, 5,50%, 5,58%, dan 5,59% untuk ambang 0,1;
0,25; 0,5; 0,75; dan 1,0, terhadap 5,44% tanpa ambang, sambil memangkas
perpindahan dari 34 menjadi 24, 17, 11, 7, dan 6 kali. Ambang di atas itu
kembali menurunkan hasil (5,37% pada 1,25 dan 5,18% pada 2,0). Pada
interval pengecekan yang sama, rotasi murni dengan demikian adalah varian
terlemah dari versi-versi tersaringnya sendiri; keunggulannya atas
konfigurasi terkunci berasal dari pengecekan harian, bukan dari mengikuti
setiap prediksi. Konfigurasi harian berambang itu tidak dapat dipilih karena
kolom $k$ = 1 pada *grid* validasi Tabel 4.8 datar (7,38 sampai 7,42%), sehingga
hasil ini dicatat sebagai analisis *post hoc* dan arah penelitian lanjutan,
bukan dasar penggantian parameter.

Karena delapan sel *grid* validasi seri pada nilai maksimum, aturan *tie-breaker* ikut menentukan hasil, dan hal itu harus dilaporkan apa adanya. Tabel
4.16 mengevaluasi kedelapan sel yang seri pada periode uji dengan biaya
utama. Lima dari delapan sel mengungguli Hold Fluid (dua sel $k$ = 14 dengan
$\delta$ = 0,5 dan 0,75 pada 5,33%, tiga sel $k$ = 7 pada 5,30%), sedangkan tiga sel
$k$ = 14 dengan $\delta$ ≥ 1,0 berakhir pada 5,14%, tertinggal 0,13 poin persentase
dari Hold Fluid karena perpindahan kembalinya tertunda. Semua sel tetap
berpindah tepat dua kali dan semuanya mengungguli *basket* rata, rotasi naif,
dan empat strategi *stake and hold* lainnya. Kesimpulan yang jujur dari
tabel ini: keunggulan terhadap *hold* terbaik bersifat tipis dan bergantung
pada *tie-breaker*, sedangkan keunggulan terhadap pembanding *ex ante*
(*basket* rata, rotasi naif) berlaku pada seluruh *plateau* ambang.

Tabel 4.16: Kinerja pada periode uji dari delapan sel *grid* validasi yang seri (ROI tahunan validasi 7,48%, biaya *mean* harian; selisih dihitung dari nilai sebelum pembulatan)

| Ambang $\delta$ (pp) | $k$ (hari) | ROI total (%) | ROI tahunan (%) | Pindah | Selisih ROI tahunan terhadap Hold Fluid (pp) |
|---|---|---|---|---|---|
| 0,50 | 14 | **2,640** | **5,33** | 2 | +0,07 |
| 0,75 | 14 | **2,640** | **5,33** | 2 | +0,07 |
| 1,00 | 7 | 2,623 | 5,30 | 2 | +0,04 |
| 1,00 | 14 | 2,543 | 5,14 | 2 | −0,13 |
| 1,25 | 7 | 2,623 | 5,30 | 2 | +0,04 |
| 1,25 | 14 | 2,543 | 5,14 | 2 | −0,13 |
| 1,50 | 7 | 2,623 | 5,30 | 2 | +0,04 |
| 1,50 | 14 | 2,543 | 5,14 | 2 | −0,13 |

### 4.5.4 Analisis Sensitivitas

Ketahanan kesimpulan diuji terhadap tiga sumber ketidakpastian asumsi.
Pertama, ukuran modal dari US\$100 sampai US\$1.000.000 dengan biaya
perpindahan dinamis riil, yaitu biaya hari perpindahan pada tiga tingkat biaya:
persentil ke-10 $Q_{0,10}$, *mean* harian $\bar{f}_t$ sebagai biaya utama,
dan persentil ke-90 $Q_{0,90}$. Karena *gas blockchain* dibayar dalam
dolar tetap per transaksi, dampak relatif biaya terhadap ROI bergantung
pada ukuran modal, sebagaimana ditunjukkan Tabel 4.17. Rotasi berambang yang hanya
berpindah dua kali praktis tidak terpengaruh: ROI tahunannya 5,26% sampai
5,34% pada seluruh kombinasi modal dan tingkat biaya. Rotasi murni yang
berpindah 34 kali jauh lebih peka. Pada modal US\$100 total biayanya
US\$0,93 pada *mean* harian, hampir 1% modal, sehingga ROI tahunannya turun ke
3,53% dan bahkan 1,47% pada $Q_{0,90}$; pada modal US\$1.000 dengan biaya
*mean* harian ROI-nya 5,26%, setara Hold Fluid dan di bawah versi berambang
(5,33%), turun ke 5,06% pada $Q_{0,90}$, tetapi masih 5,43% pada
$Q_{0,10}$; baru mulai modal US\$10.000 rotasi murni unggul pada ketiga
tingkat biaya (5,42% sampai 5,45%) dan pada US\$100.000 ke atas mencapai 5,45% sampai 5,46%
karena biaya menjadi tidak berarti. Pada biaya *mean* harian, titik silang
kedua varian dengan demikian berada di antara modal US\$1.000 dan US\$10.000,
konsisten dengan syarat 0,06% modal pada Subbab 4.5.5. Rotasi berambang
tidak pernah berada di bawah Hold Fluid; nilai terendahnya, 5,26% pada
modal US\$100 dengan biaya $Q_{0,90}$, seri dengan Hold Fluid. Ambang histeresis
bukan penyempurna universal, melainkan kendali sadar-biaya yang nilainya
ditentukan rasio biaya terhadap modal, dengan catatan pada modal sangat
besar pembatas yang bekerja bergeser dari biaya ke kapasitas *pool* karena
deposit raksasa akan menurunkan APY melalui mekanisme *utilization rate*. Pola
ini divisualkan pada Gambar 4.16: batang menunjukkan ROI tahunan pada biaya *mean*
harian, sedangkan garis kecil menunjukkan rentang hasil antara biaya persentil
ke-10 dan ke-90.

Tabel 4.17: Sensitivitas ROI tahunan (%) terhadap modal pada biaya dinamis riil, rotasi LSTM berambang dan rotasi LSTM murni; jumlah perpindahan tetap 2 (berambang) dan 34 (murni) pada seluruh modal

| Modal | Strategi | $Q_{0,10}$ | $\bar{f}_t$ (*mean*) | $Q_{0,90}$ |
|---|---|---|---|---|
| US\$100 | Berambang | 5,32 | 5,27 | 5,26 |
| US\$100 | Murni | 5,15 | 3,53 | 1,47 |
| US\$1.000 | Berambang | 5,33 | 5,33 | 5,33 |
| US\$1.000 | Murni | 5,43 | 5,26 | 5,06 |
| US\$10.000 | Berambang | 5,34 | 5,33 | 5,33 |
| US\$10.000 | Murni | 5,45 | 5,44 | 5,42 |
| US\$100.000 | Berambang | 5,34 | 5,34 | 5,34 |
| US\$100.000 | Murni | 5,46 | 5,46 | 5,45 |
| US\$1.000.000 | Berambang | 5,34 | 5,34 | 5,34 |
| US\$1.000.000 | Murni | 5,46 | 5,46 | 5,46 |

![](figures/hasil_sens_modal.png){width=85%}

Gambar 4.16: ROI tahunan rotasi LSTM berambang dan murni terhadap modal

Kedua, terhadap efisiensi *harvest* insentif token, kedua strategi rotasi LSTM
tetap di atas Hold Fluid pada seluruh skenario efisiensi 100% hingga 90%
sebagaimana ditunjukkan Tabel 4.18. Selisih terhadap Hold Fluid justru melebar ketika
efisiensi menurun, untuk rotasi berambang dari 0,07 poin persentase pada
efisiensi 99% menjadi 0,10 poin pada efisiensi 90%, karena Fluid adalah
protokol dengan porsi insentif terbesar sehingga paling terdampak efisiensi *harvest* yang rendah. Ketiga, pengaruh interval *rebalancing*
dan ambang telah tercakup pada *grid* Tabel 4.8 dan eksplorasi Tabel 4.15,
dan pengaruh tingkat biaya pada lima skenario Tabel 4.11 dan 4.12.

Tabel 4.18: Sensitivitas ROI tahunan (%) terhadap efisiensi *harvest* insentif

| Strategi | Pindah | 100% | 99% | 95% | 90% |
|---|---|---|---|---|---|
| Rotasi LSTM murni | 34 | 5,45 | 5,44 | 5,39 | 5,34 |
| Rotasi LSTM berambang | 2 | 5,35 | 5,33 | 5,29 | 5,24 |
| Hold Fluid | 0 | 5,28 | 5,26 | 5,21 | 5,14 |
| Rotasi naif | 4 | 5,06 | 5,05 | 5,01 | 4,97 |

### 4.5.5 Keputusan Akhir Strategi dan Parameter Ambang

Seluruh hasil Subbab 4.5.1 sampai 4.5.4 dirangkum menjadi satu keputusan
strategi final, disajikan pada Tabel 4.19. Strategi final yang ditetapkan
adalah rotasi LSTM berambang dengan $\delta$ = 0,5 poin persentase dan interval
*rebalancing* $k$ = 14 hari pada biaya *mean* harian $\bar{f}_t$, sedangkan
rotasi LSTM murni dipertahankan hanya sebagai pembanding. Keputusan ini
didasarkan pada tiga alasan utama. Pertama, parameter itu dipilih *ex ante* dari
*grid* validasi Tabel 4.8 tanpa menyentuh periode uji, sehingga hasil ujinya,
ROI total 2,640% (5,33% tahunan) dengan dua perpindahan seharga US\$0,03,
adalah hasil yang tidak dipoles. Kedua, konfigurasi ini tetap di atas
strategi pasif terbaik pada kelima skenario biaya Tabel 4.12 (5,32 sampai
5,34%) dan tidak pernah berada di bawahnya pada seluruh kombinasi modal dan
biaya dinamis Tabel 4.17 (5,26% sampai 5,34%; seri dengan Hold Fluid pada
modal US\$100 dengan biaya $Q_{0,90}$). Sebaliknya, rotasi murni jatuh ke
bawah Hold Fluid pada biaya tetap US\$0,30 (5,25%), pada modal US\$100 di
ketiga tingkat biaya, dan pada modal US\$1.000 dengan biaya $Q_{0,90}$
(5,06%), seri dengannya pada US\$1.000 dengan biaya *mean* harian (5,26%), dan
pada modal US\$1.000 hanya unggul dengan biaya $Q_{0,10}$ (5,43%). Ketiga, dua
perpindahan dalam
183 hari berarti beban operasional dan risiko eksekusi yang jauh lebih
kecil daripada 34 perpindahan.

Keunggulan rotasi LSTM murni atas strategi final pun bersyarat. Selisih ROI total keduanya
tanpa biaya hanya 0,060 poin persentase dalam 183 hari (2,700% terhadap
2,640%, Tabel 4.11), sehingga rotasi murni baru unggul selama total biaya
34 perpindahannya lebih kecil dari sekitar 0,06% modal. Pada modal US\$10.000
syarat itu setara dengan biaya di bawah kira-kira US\$0,18 per perpindahan,
yang terpenuhi oleh biaya riil Base di periode uji (total US\$0,93 untuk 34
perpindahan) tetapi tidak oleh biaya tetap US\$0,30. Pada biaya *mean* harian,
syarat itu berarti modal minimal sekitar US\$1.550, sesuai Tabel 4.17:
rotasi berambang unggul pada modal US\$1.000 dan rotasi murni unggul mulai
modal US\$10.000.

Keputusan ini diperkuat oleh empat hasil lain yang semuanya menunjuk ke arah
yang sama. Pertama, keunggulan rotasi murni tipis dan tidak stabil: hanya
0,051 poin persentase ROI total, sekitar US\$5 pada modal US\$10.000 selama
enam bulan, dan pada periode validasi urutannya justru terbalik (7,39%
untuk rotasi murni terhadap 7,48% untuk konfigurasi terpilih, Tabel 4.8).
Kedua, pada interval harian yang sama setiap ambang 0,1 sampai 1,0 poin
persentase mengalahkan rotasi murni di periode uji (Subbab 4.5.3). Ketiga,
risiko penurunannya tidak simetris: pada lima skenario biaya dan modal
US\$100 sampai US\$1.000.000 rotasi berambang selalu berada di 5,26% sampai
5,34%, sedangkan rotasi murni berkisar 1,47% sampai 5,46%. Keempat, rotasi
murni sering bertindak atas selisih yang tidak dapat dibedakan model: pada
45% hari uji (82 dari 183 hari) selisih dua prediksi tertinggi di bawah
0,5 poin persentase,
masih di dalam *mean absolute error* 0,36 sampai 1,02 poin (Tabel 4.6),
dan akurasi arah hanya 54,3%.

Ketidakpastian biaya ke depan menjadi pertimbangan terakhir. Periode uji
hanya mencakup 183 hari sehingga hasil setahun ke depan belum diketahui,
dan biaya harian sendiri sudah bergejolak: *mean* harian satu perpindahan
berkisar US\$0,0038 sampai US\$0,26, dan satu hari lonjakan pada 5 Februari
2026 sudah melampaui batas impas US\$0,18 per perpindahan, kira-kira tujuh
kali rata-rata biaya yang dibayar rotasi murni (US\$0,027). Tekanan kenaikan
biaya juga dapat datang dari keamanan kriptografi. ECDSA, skema *signature* Bitcoin dan banyak mata uang kripto lain, tidak aman terhadap komputer
kuantum, dan penggantiannya dengan ML-DSA berbasis *lattice*, yang *key* dan *signature*-nya besar, sudah dianalisis (Seck & Roux-Langlois, 2025);
varian terkecilnya, ML-DSA-44, dengan *signature* 2.420 *byte* (National
Institute of Standards and Technology, 2024), dan Base menghitung biaya L1
dari *byte* setiap transaksi yang diserialisasi (Base, 2026). Strategi
dengan 34 perpindahan menanggung eksposur tujuh belas kali strategi dengan
2 perpindahan terhadap pergeseran itu, sedangkan strategi
berambang hampir tidak kehilangan apa pun bila biaya tetap rendah.

Tabel 4.19: Keputusan akhir strategi rotasi dan parameter ambang

| Butir | Keputusan |
|---|---|
| Strategi final | Rotasi LSTM berambang |
| Ambang $\delta$ | 0,5 poin persentase selisih prediksi APY kandidat terhadap protokol yang dipegang |
| Interval *rebalancing* $k$ | 14 hari |
| Dasar pemilihan | *Grid* validasi 10 ambang × 6 interval (Tabel 4.8), ROI validasi 7,48% dengan satu perpindahan; seri dipecah dengan ambang terendah lalu interval terpendek ($k$ terkecil) |
| Biaya utama | *Mean* harian $\bar{f}_t$ biaya transaksi ke Aave V3 Pool di Base (Tabel 4.10) |
| Hasil periode uji (183 hari) | ROI total 2,640%, ROI tahunan 5,33%, *Sharpe ratio* 38,3, 2 perpindahan (27 Maret dan 22 Mei), total biaya US\$0,03 (Tabel 4.13) |
| Pembanding | Rotasi LSTM murni ($\delta$ = 0, $k$ = 1 hari): ROI tahunan 5,44% dengan 34 perpindahan; bukan strategi final |
| Alasan utama | Keunggulan murni hanya 0,051 pp dan terbalik di validasi; pada $k$ = 1 setiap ambang 0,1 sampai 1,0 pp mengalahkan rotasi murni; rentang hasil berambang 5,26 sampai 5,34% terhadap 1,47 sampai 5,46% untuk murni; biaya bergejolak dan berpotensi naik (*post-quantum signature* berukuran besar) |
| Pembanding yang dikalahkan | Hold Fluid 5,26%, rotasi naif 5,05% (4 perpindahan), *basket* rata 4,28%, *hold* empat protokol lain 3,29 sampai 4,88% |

## 4.6 Pembahasan

Temuan utama penelitian ini adalah bahwa realokasi berbasis prediksi LSTM
antarprotokol *lending* mampu mengungguli seluruh strategi pasif
satu protokol pada periode uji enam bulan setelah memperhitungkan biaya
transaksi yang realistis, dan kedua varian LSTM sama-sama mencapainya. Hal
ini sejalan dengan temuan bahwa pasar *lending* DeFi relatif tidak efisien
(Gudgeon et al., 2020) dan menunjukkan bahwa imbal hasil itu dapat
direalisasikan secara ekonomis pada *rollup Layer-2*, yang biayanya
diperkirakan sekitar sepuluh kali lebih rendah daripada *mainnet* Ethereum (Thibault et al., 2022). Temuan ini juga membalik kesimpulan
Jaquart et al. (2021): biaya yang menghapus laba strategi Bitcoin di bursa,
di Base hanya sekitar satu sen per perpindahan. Gejolak APY yang menjadi
bahan bakar strategi ini juga teramati jelas pada data, dengan lonjakan
hingga 28,70% pada Moonwell (Tabel 4.2).

Sumber keunggulan strategi dapat diurai dari pembanding-pembandingnya.
Terhadap rotasi naif, yang mencerminkan rancangan reaktif *yield aggregator* (Cousaert et al., 2022), keunggulan 0,28 poin persentase berasal dari
kualitas prediksi: dengan aturan dan biaya yang sama, model tidak terpancing
lonjakan sesaat yang cepat kembali ke rerata, sehingga hanya berpindah dua
kali dibandingkan empat kali pada rotasi naif dan menghindari perpindahan
yang salah arah. Terhadap strategi pasif, keunggulan berasal dari
kemampuan menangkap pergeseran rezim antarprotokol, yang teramati dari
perpindahan tepat waktu dari Moonwell ke Fluid pada 27 Maret dan kembali ke
Moonwell pada 22 Mei.

Peran ambang histeresis perlu dibaca dalam konteks biaya dan galat model.
Di antara dua varian LSTM yang diuji, varian berambang menyaring 32
perpindahan yang keunggulan prediksinya lebih kecil dari galat model; pada
biaya riil Base yang hanya sekitar satu sen per perpindahan penyaringan itu
mengorbankan 0,11 poin persentase ROI tahunan, sedangkan pada biaya tetap
US\$0,30 ia menyelamatkan 0,07 poin dan menjaga strategi di atas Hold Fluid,
dan pada modal US\$100 ia mempertahankan 5,27% ketika rotasi murni turun ke
3,53%. Pada periode validasi, *grid* Tabel 4.8 memperlihatkan seluruh sel
berada dalam rentang sempit sehingga yang membedakan adalah ketepatan waktu
perpindahan, bukan biaya, dan eksplorasi Tabel 4.15 pada periode uji
menunjukkan pola yang sama. Ambang diperlukan karena dua hal: biaya
perpindahan, dan selisih prediksi yang sering lebih kecil dari galat model,
karena pada 45% hari uji selisih dua prediksi tertinggi berada di bawah 0,5
poin persentase, masih di dalam MAE 0,36 sampai 1,02 poin (Tabel 4.6). Hal
itu terlihat pada interval harian, ketika setiap ambang 0,1 sampai 1,0 poin
persentase mengalahkan rotasi murni pada biaya yang sama (Subbab 4.5.3).
Ambang dengan demikian juga merupakan pengaman terhadap kondisi biaya yang
lebih berat, seperti modal kecil, jaringan yang lebih mahal, atau lonjakan
*gas*, walaupun pada modal sangat besar rotasi tanpa ambang dapat lebih
menguntungkan karena biayanya tidak lagi berarti (Tabel 4.17).

Temuan menarik lainnya adalah ketidaksejajaran antara metrik akurasi prediksi
dan kinerja strategi. *Naive baseline* unggul pada MAPE di kelima protokol,
tetapi rotasi yang dibangun di atasnya kalah 0,28 poin persentase dari rotasi
berbasis LSTM. Hal ini menunjukkan bahwa untuk aplikasi seleksi protokol,
ketepatan pada hari-hari tenang (yang mendominasi MAPE) kurang penting
dibandingkan ketepatan mengenali perubahan yang menggeser peringkat
antarprotokol; model LSTM lebih baik pada aspek kedua meskipun sedikit kalah pada
aspek pertama. Kesenjangan serupa muncul pada Priadinata et al. (2025): MAPE
harga harian sekitar 1%, tetapi akurasi klasifikasi pergerakan harga lima
kelas paling tinggi 55%. Implikasi metodologisnya, evaluasi model prediksi
untuk strategi investasi sebaiknya selalu disertai *backtesting*, tidak
berhenti pada metrik galat semata.

Beberapa keterbatasan perlu dikemukakan agar hasil ini dibaca secara
proporsional. Pertama, periode uji sepanjang 183 hari hanya mencakup satu
rezim pasar, sehingga hasil setahun ke depan, termasuk perilaku saat tekanan
ekstrem seperti episode yang dianalisis Heimbach et al. (2023), belum
diketahui. Kedua, keunggulan rotasi berambang terhadap strategi pasif
terbaik relatif tipis, dan Tabel 4.16 menunjukkan bahwa tiga dari delapan
sel *grid* validasi yang seri justru sedikit tertinggal dari Hold Fluid pada
periode uji, sehingga keunggulan itu sensitif terhadap periode evaluasi dan
aturan *tie-breaker*, meskipun keunggulan terhadap pembanding *ex ante*
bertahan di seluruh *plateau*. Ketiga, pilihan konfigurasi peka terhadap
inisialisasi: bila setiap konfigurasi dinilai dengan *ensemble* tiga *seed*
alih-alih satu model, konfigurasi terpilih untuk Aave V3, Morpho, dan Fluid
akan berbeda. Keempat, akurasi arah harian yang mendekati 50% menandakan
model belum mampu memprediksi arah gerak harian secara konsisten pada deret
sepersisten ini; kekuatannya terletak pada magnitudo dan peringkat
antarprotokol. Kelima, biaya riil diwakili oleh transaksi ke satu *smart contract*, Aave V3 Pool, sebagai proksi untuk keempat protokol lain, dan biaya *withdraw*
serta *supply* pada Morpho, Compound V3, Moonwell, dan Fluid tidak diukur
langsung. Keenam, simulasi mengasumsikan dana tidak mengubah APY *pool*
(tanpa *market impact*), asumsi yang wajar untuk modal ritel namun tidak
untuk dana institusional pada *pool* berlikuiditas kecil seperti Compound V3
di Base.
