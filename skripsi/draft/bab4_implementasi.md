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
benih acak (*random seed*) dikunci pada nilai tetap untuk setiap anggota
ensemble sehingga hasil pelatihan dapat direproduksi. Ketiga, seluruh artefak
keluaran, meliputi lima belas berkas model, tabel metrik, dan berkas prediksi,
disimpan bersama kode di dalam repositori penelitian.

## 4.2 Implementasi Pengumpulan dan Analisis Data

Pengumpulan data pada tanggal 4 Juli 2026 menghasilkan riwayat harian 49
*pool* stablecoin di Base beserta empat deret makro, yang kemudian disaring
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

Sesuai rancangan Subbab 3.4, celah hingga tujuh hari diisi interpolasi linear
sedangkan celah panjang pada Moonwell dibiarkan kosong dan dikeluarkan dari
pembentukan sampel. Lonjakan APY ekstrem kemudian dipangkas pada persentil
ke-99,5 setiap protokol untuk keperluan pelatihan. Gambar 4.1 memperlihatkan
efek pemangkasan pada Fluid sebagai protokol dengan lonjakan paling ekstrem:
lonjakan sesaat hingga sekitar 39% dipangkas ke kisaran 23%, sementara
keseluruhan pola deret tetap terjaga.

![](figures/hasil_efek_capping.png)

Gambar 4.1: Efek pemangkasan pencilan APY pada protokol Fluid

Statistik deskriptif APY setelah pembersihan disajikan pada Tabel 4.2, dan
dinamika hariannya divisualisasikan pada Gambar 4.2. Moonwell tercatat
memiliki rerata APY tertinggi sebesar 7,44% sekaligus simpangan baku terbesar
4,24 poin persentase, sedangkan Aave V3 menjadi yang paling rendah dan paling
stabil dengan rerata 4,91%. Perbedaan karakter antar protokol ini, baik pada
level maupun gejolaknya, menjadi dasar keputusan untuk melatih satu model per
protokol sebagaimana dirancang pada Subbab 3.7.

Tabel 4.2: Statistik deskriptif APY per protokol setelah pembersihan (%)

| Protokol | n | Rerata | Simp. baku | Min | Median | Maks | TVL rerata (juta US$) |
|---|---|---|---|---|---|---|---|
| Aave V3 | 846 | 4,91 | 2,66 | 2,01 | 4,22 | 20,10 | 40,0 |
| Morpho | 746 | 5,72 | 2,71 | 0,00 | 5,51 | 18,28 | 102,1 |
| Compound V3 | 830 | 5,98 | 2,91 | 2,78 | 4,87 | 17,51 | 2,5 |
| Moonwell | 1.013 | 7,44 | 4,24 | 1,64 | 6,08 | 28,70 | 6,8 |
| Fluid | 627 | 7,13 | 2,97 | 3,30 | 6,22 | 23,26 | 16,4 |

![](figures/hasil_apy_harian.png)

Gambar 4.2: Pergerakan APY harian kelima protokol

Korelasi pergerakan APY antar protokol pada Gambar 4.3 berada pada rentang
0,44 hingga 0,75, dengan pasangan terkuat Aave V3–Fluid (0,75) dan terlemah
Aave V3–Morpho (0,44). Korelasi yang positif namun jauh dari sempurna ini
menunjukkan bahwa kelima protokol memang digerakkan oleh kondisi pasar yang
sama, tetapi masing-masing menyimpan dinamika spesifik. Kondisi demikian
menguntungkan strategi rotasi karena protokol berimbal hasil tertinggi
berpotensi terus berganti dari waktu ke waktu.

![](figures/hasil_korelasi_apy.png)

Gambar 4.3: Korelasi APY antar protokol

Potensi tersebut dikonfirmasi oleh analisis pemenang harian pada Gambar 4.4
untuk jendela pengamatan bersama 15 Oktober 2024 sampai 3 Juli 2026 (618
hari). Tidak ada protokol yang selalu unggul: Fluid menjadi yang tertinggi
pada 41% hari, disusul Moonwell 31%, Morpho 19%, Compound V3 7%, dan Aave V3
1%. Apabila dana dapat selalu ditempatkan pada protokol terbaik setiap hari,
rerata APY yang diperoleh mencapai 8,35%, atau 1,16 poin persentase di atas
protokol statis terbaik. Selisih inilah ruang gerak yang diperebutkan oleh
strategi rotasi berbasis prediksi.

![](figures/hasil_pemenang_harian.png)

Gambar 4.4: Protokol dengan APY tertinggi per hari beserta pangsa hari menang

## 4.3 Hasil Pelatihan Model

Pembentukan sekuens dengan pemeriksaan kontinuitas menghasilkan jumlah sampel
per protokol sebagaimana Tabel 4.3. Periode validasi dan uji berisi jumlah
sampel yang hampir seragam antar protokol karena dibatasi tanggal yang sama,
sedangkan jumlah sampel latih bervariasi mengikuti panjang riwayat
masing-masing *pool*. Fluid memiliki sampel latih paling sedikit (232) karena
merupakan *pool* termuda, sementara sampel validasi Moonwell berkurang menjadi
122 akibat celah data panjang yang dikeluarkan dari pembentukan sekuens.

Tabel 4.3: Jumlah sampel sekuens per protokol

| Protokol | Latih | Validasi | Uji |
|---|---|---|---|
| Aave V3 | 451 | 153 | 183 |
| Morpho | 351 | 153 | 183 |
| Compound V3 | 450 | 153 | 184 |
| Moonwell | 531 | 122 | 183 |
| Fluid | 232 | 153 | 183 |

Pencarian kisi delapan konfigurasi pada Tabel 3.3 menghasilkan konfigurasi
terpilih per protokol sebagaimana Tabel 4.4, dengan kriteria MAPE validasi
terendah. Pola yang muncul konsisten dengan karakter data: deret yang lebih
berisik dan bergejolak (Compound V3, Moonwell, Fluid) memilih kapasitas lebih
kecil dengan regularisasi lebih kuat, bahkan Compound V3 memilih jendela
pendek 14 hari yang sesuai dengan sifat lonjakannya yang cepat kembali ke
rerata. Setiap konfigurasi terpilih kemudian dilatih tiga kali dengan benih
berbeda dan prediksinya dirata-ratakan.

Tabel 4.4: Konfigurasi terpilih hasil pencarian kisi dan ringkasan pelatihan

| Protokol | Unit | Dropout | Rec. dropout | Jendela | Epoch berhenti | Loss validasi terbaik |
|---|---|---|---|---|---|---|
| Aave V3 | 64 | 0,1 | 0,0 | 30 | 26 | 0,0047 |
| Morpho | 64 | 0,3 | 0,1 | 30 | 40 | 0,0085 |
| Compound V3 | 32 | 0,3 | 0,1 | 14 | 96 | 0,2703 |
| Moonwell | 32 | 0,3 | 0,1 | 30 | 95 | 0,1521 |
| Fluid | 32 | 0,3 | 0,1 | 30 | 39 | 0,0295 |

Kurva loss pelatihan dan validasi kelima model pada Gambar 4.5 menunjukkan
konvergensi yang sehat: loss latih menurun secara konsisten dan loss validasi
stabil pada level rendah tanpa tren menanjak, dengan titik hitam menandai
epoch bobot terbaik yang dipakai model final. Loss latih yang berada di atas
loss validasi pada sebagian panel merupakan perilaku yang wajar di sini
karena dua sebab, yaitu *dropout* hanya aktif pada saat pelatihan dan periode
latih memuat rezim pasar 2023–2024 yang jauh lebih bergejolak daripada
periode validasi yang relatif tenang.

![](figures/hasil_kurva_loss.png)

Gambar 4.5: Kurva loss pelatihan dan validasi tiap protokol

## 4.4 Hasil Pengujian Model Prediksi

Kinerja prediksi pada periode uji 2 Januari sampai 3 Juli 2026 disajikan pada
Tabel 4.5, didampingi baseline naif yang mengasumsikan APY esok sama dengan
hari ini. Tingkat akurasi model, dihitung sebagai 100% dikurangi MAPE, berada
pada rentang 82,5% sampai 91,9% sehingga kelima protokol melampaui sasaran
penelitian sebesar 70%. Akurasi tertinggi dicapai pada Aave V3 (91,9%) yang
deretnya paling stabil, sedangkan terendah pada Moonwell (82,5%) yang paling
bergejolak, menunjukkan tingkat kesulitan prediksi mengikuti tingkat gejolak
deret masing-masing.

Tabel 4.5: Metrik prediksi periode uji: LSTM vs baseline naif

| Protokol | RMSE | MAE | MAPE (%) | Akurasi (%) | MAPE naif (%) | Akurasi naif (%) |
|---|---|---|---|---|---|---|
| Aave V3 | 1,316 | 0,360 | 8,083 | 91,9 | 6,015 | 94,0 |
| Morpho | 0,525 | 0,442 | 10,566 | 89,4 | 4,833 | 95,2 |
| Compound V3 | 0,946 | 0,656 | 16,024 | 84,0 | 15,124 | 84,9 |
| Moonwell | 2,491 | 1,023 | 17,502 | 82,5 | 14,282 | 85,7 |
| Fluid | 1,911 | 0,683 | 9,677 | 90,3 | 9,211 | 90,8 |

Hasil tersebut sekaligus menjawab rumusan masalah pertama: model LSTM mampu
memprediksi imbal hasil harian dengan akurasi 82,5–91,9% pada kelima protokol.
Baseline naif tetap unggul tipis pada seluruh protokol dengan selisih MAPE
0,5 sampai 5,7 poin persentase, temuan yang dilaporkan apa adanya dan lazim
pada deret keuangan yang sangat persisten: nilai hari ini memang merupakan
penebak terbaik untuk esok pada sebagian besar hari tenang. Meskipun demikian,
sebagaimana ditunjukkan Subbab 4.5, keunggulan MAPE baseline naif tidak serta
merta berarti keputusan investasinya lebih baik, karena kualitas keputusan
rotasi ditentukan oleh kemampuan menangkap perubahan besar antar protokol,
bukan oleh ketepatan pada hari-hari tenang.

Perbandingan visual prediksi terhadap nilai aktual pada Gambar 4.6
memperlihatkan prediksi yang mengikuti pola deret dengan mulus namun tampak
tertinggal sekitar satu langkah pada saat lonjakan. Perilaku ini merupakan
konsekuensi alami peramalan titik pada deret hampir *random walk*: ramalan
optimal selalu berada dekat nilai terakhir, dan nilai tambah model terletak
pada koreksi kecil terarah yang diberikannya, bukan pada kemampuan menebak
lonjakan yang secara fundamental tidak terprediksi. Diagram pencar pada
Gambar 4.7 menunjukkan titik-titik yang mengumpul di sekitar garis diagonal
tanpa bias sistematis yang mencolok pada kelima protokol.

![](figures/hasil_aktual_vs_prediksi.png)

Gambar 4.6: APY aktual vs prediksi LSTM pada periode uji

![](figures/hasil_scatter_prediksi.png)

Gambar 4.7: Diagram pencar prediksi terhadap nilai aktual

Sebagai analisis pelengkap, *confusion matrix* arah pergerakan APY pada
Gambar 4.8 menghasilkan akurasi arah keseluruhan 54,3%, dengan rincian per
protokol Compound V3 60,9%, Moonwell 60,7%, Fluid 52,5%, Aave V3 49,2%, dan
Morpho 48,1%. Angka yang hanya sedikit di atas 50% ini mendekati batas wajar
prediksi arah harian pada deret hampir *random walk*, dan menariknya justru
dua protokol dengan MAPE terburuk (Compound V3 dan Moonwell) memiliki akurasi
arah terbaik karena lonjakan APY keduanya bersifat kembali-ke-rerata sehingga
arah pembalikannya lebih mudah diantisipasi. Beberapa upaya perbaikan akurasi
arah telah diuji, meliputi kalibrasi ambang keputusan pada data validasi dan
penambahan fitur lintas protokol, namun tidak memberikan perbaikan yang
konsisten antar protokol sehingga tidak diadopsi dan dilaporkan sebagai hasil
negatif.

![](figures/hasil_cm_arah.png)

Gambar 4.8: Confusion matrix arah pergerakan APY (seluruh protokol)

## 4.5 Hasil Pengujian Strategi Investasi

### 4.5.1 Komposisi Imbal Hasil dan Parameter Strategi

Sebelum simulasi, komposisi imbal hasil kelima *pool* pada periode uji
diperiksa untuk menerapkan mekanisme akrual riil pada Persamaan (3.7).
Sebagaimana Tabel 4.6, porsi insentif token terhadap APY total sangat
bervariasi, dari nol pada Aave V3 hingga 27,0% pada Fluid, sehingga pemodelan
efisiensi panen insentif menjadi relevan terutama bagi Fluid dan Moonwell.

Tabel 4.6: Porsi komponen insentif (apyReward) terhadap APY total pada periode uji

| Protokol | Porsi insentif (%) |
|---|---|
| Aave V3 | 0,0 |
| Morpho | 0,4 |
| Compound V3 | 4,9 |
| Moonwell | 17,9 |
| Fluid | 27,0 |

Parameter strategi dipilih dari kisi simulasi pada periode validasi dengan
biaya riil rerata harian, sebagaimana Tabel 4.7. Kisi sengaja dibuat lebar,
ambang δ dari 0 (rotasi murni, tanpa saringan) sampai 3,0 poin persentase
dan frekuensi k dari 1 sampai 14 hari, agar yang terlihat bukan satu titik
terbaik melainkan bentuk permukaannya. Pada biaya riil yang hanya sekitar
satu sen per perpindahan, seluruh kisi berada dalam rentang sempit 6,89
sampai 7,48%; biaya tidak lagi menjadi penentu, yang menentukan adalah
ketepatan waktu perpindahan. Rotasi harian tanpa ambang berpindah 30 kali
dalam 153 hari validasi dan menghasilkan 7,39%, sel terendah adalah ambang
0,1 dengan k 14 hari (6,89%) yang dua perpindahannya jatuh pada waktu yang
salah, dan dataran maksimum 7,48% dicapai delapan sel sekaligus (δ 0,5
sampai 1,5 pada k 14 hari, dan δ 1,0 sampai 1,5 pada k 7 hari). Kedelapan
sel itu menghasilkan satu perpindahan validasi yang persis sama, sehingga
periode validasi tidak dapat membedakannya. Di atas 1,5 poin persentase
strategi tidak pernah berpindah dan ROI-nya menjadi 7,34%, yaitu ROI diam di
protokol awal. Seri dipecahkan dengan aturan yang ditetapkan di muka:
memilih sel pertama dalam urutan kisi, ambang terendah lalu frekuensi
terendah, dengan alasan ambang yang lebih tinggi hanya menambah pembatasan
tanpa manfaat yang terbukti di validasi. Aturan itu memilih **δ = 0,5 poin
persentase dan k = 14 hari**, yang kemudian dikunci. Gambar 4.9
memvisualkan kisi tersebut beserta jumlah perpindahan di setiap selnya, dan
konsekuensi pemecah seri diperiksa lebih lanjut pada Subbab 4.5.3.

Tabel 4.7: ROI tahunan periode validasi (%) pada kisi ambang × frekuensi rebalancing, biaya riil rerata harian

| Ambang δ (pp) | k = 1 | k = 2 | k = 3 | k = 5 | k = 7 | k = 14 |
|---|---|---|---|---|---|---|
| 0,00 | 7,39 | 7,38 | 7,34 | 7,30 | 7,35 | 7,26 |
| 0,10 | 7,38 | 7,37 | 7,30 | 7,30 | 7,35 | 6,89 |
| 0,25 | 7,42 | 7,38 | 7,36 | 7,30 | 7,39 | 7,39 |
| 0,50 | 7,38 | 7,39 | 7,39 | 7,27 | 7,45 | **7,48** |
| 0,75 | 7,42 | 7,40 | 7,37 | 7,30 | 7,35 | 7,48 |
| 1,00 | 7,42 | 7,42 | 7,34 | 7,36 | 7,48 | 7,48 |
| 1,25 | 7,38 | 7,38 | 7,34 | 7,39 | 7,48 | 7,48 |
| 1,50 | 7,39 | 7,34 | 7,34 | 7,39 | 7,48 | 7,48 |
| 2,00 | 7,34 | 7,34 | 7,34 | 7,34 | 7,34 | 7,34 |
| 3,00 | 7,34 | 7,34 | 7,34 | 7,34 | 7,34 | 7,34 |

![](figures/hasil_kisi_validasi.png)

Gambar 4.9: ROI tahunan periode validasi dan jumlah perpindahan terhadap ambang untuk tiap frekuensi rebalancing

### 4.5.2 Kinerja Strategi pada Periode Uji

Hasil simulasi 183 hari periode uji dengan modal awal US$10.000 dan biaya
riil rerata harian pada setiap perpindahan disajikan pada Tabel 4.8;
Rotasi LSTM + ambang dan Rotasi naif memakai parameter terkunci dari
validasi, ambang 0,5 poin persentase dan pengecekan tiap 14 hari, sedangkan
Rotasi LSTM murni memakai ambang nol dan pengecekan harian. Setiap
kolom mempunyai arti yang berbeda dan perlu dibaca dengan tepat. ROI total
adalah keuntungan kumulatif sepanjang 183 hari relatif terhadap modal awal,
Persamaan (3.9); ROI tahunan adalah ROI total yang disetahunkan secara
majemuk, Persamaan (3.10), sehingga dapat disandingkan langsung dengan APY;
Sharpe adalah rerata imbal hasil harian dibagi simpangan bakunya dikali akar
365, Persamaan (3.11); MDD adalah penurunan terdalam dari puncak ekuitas ke
lembah berikutnya, Persamaan (3.12); dan jumlah pindah adalah berapa kali
seluruh saldo dipindahkan, yang masing-masing dikenai biaya hari itu. Kedua
strategi rotasi LSTM menempati dua peringkat teratas dan mengungguli
seluruh strategi pasif, termasuk yang terbaik di antaranya, *stake and
hold* pada Fluid (ROI total 2,606%, ROI tahunan 5,26%). Rotasi LSTM murni
mencapai ROI total 2,691% dalam 183 hari, setara 5,44% tahunan, dengan 34
perpindahan yang seluruhnya hanya menelan US$0,93; Rotasi LSTM + ambang
mencapai 2,640% (5,33% tahunan) dengan dua perpindahan yang menelan US$0,03.
Karena semua strategi diuji pada 183 hari yang sama, urutan peringkat pada
ROI total dan ROI tahunan selalu identik; keduanya dilaporkan agar hasil yang
benar-benar terjadi (ROI total) dan penyetaraannya dengan APY (ROI tahunan)
sama-sama terbaca. Rotasi murni lebih
tinggi karena mengikuti setiap pergantian peringkat prediksi dan, pada
biaya sekecil ini, kesalahan perpindahan yang cepat dikoreksi hampir tidak
berbiaya; ambang mengorbankan sebagian imbal hasil itu demi perpindahan
yang jauh lebih sedikit.

Tabel 4.8: Kinerja seluruh strategi pada periode uji (183 hari; biaya riil rerata harian; Rotasi LSTM + ambang dan Rotasi naif memakai ambang 0,5 pp dan k = 14 hari, Rotasi LSTM murni ambang 0 dan k = 1 hari)

| Strategi | ROI total (%) | ROI tahunan (%) | Sharpe (tahunan) | MDD (%) | Jumlah pindah |
|---|---|---|---|---|---|
| Rotasi LSTM murni | **2,691** | **5,44** | 39,2 | 0,0 | 34 |
| Rotasi LSTM + ambang | 2,640 | 5,33 | 38,3 | 0,0 | 2 |
| Hold Fluid | 2,606 | 5,26 | 38,6 | 0,0 | 0 |
| Rotasi naif | 2,500 | 5,05 | 63,8 | 0,0 | 4 |
| Hold Moonwell | 2,417 | 4,88 | 36,6 | 0,0 | 0 |
| Basket rata | 2,124 | 4,28 | 89,9 | 0,0 | 0 |
| Hold Morpho | 2,093 | 4,22 | 147,2 | 0,0 | 0 |
| Hold Compound V3 | 1,874 | 3,77 | 67,8 | 0,0 | 0 |
| Hold Aave V3 | 1,634 | 3,29 | 59,0 | 0,0 | 0 |

Empat perbandingan pada tabel tersebut menjawab rumusan masalah kedua secara
berlapis. Pertama, terhadap strategi pasif terbaik (Hold Fluid), rotasi
murni unggul 0,18 dan rotasi berambang 0,07 poin persentase tahunan,
dan perlu dicatat bahwa memilih Fluid sebagai tempat diam memerlukan
pengetahuan setelah kejadian, sedangkan pembanding pasif yang adil secara
*ex ante*, yaitu basket rata, tertinggal jauh pada 4,28%. Kedua, terhadap
rotasi naif (5,05%) yang memakai aturan dan biaya identik dengan rotasi
berambang, keunggulan 0,28 poin persentase murni bersumber dari kualitas
prediksi model, bukan dari gagasan rotasinya. Ketiga, seluruh nilai
*Maximum Drawdown* praktis nol dan Sharpe Ratio seluruh strategi sangat
tinggi karena imbal hasil *lending* stablecoin hampir selalu positif setiap
hari; Sharpe tertinggi justru dimiliki strategi berdiversifikasi (basket)
dan Morpho yang deret imbal hasilnya paling stabil, sehingga metrik ini
lebih tepat dibaca sebagai indikator kehalusan pertumbuhan daripada pembeda
profitabilitas. Keempat, terhadap rotasi murni yang memakai prediksi
identik, ambang histeresis memangkas jumlah perpindahan dari 34 menjadi 2
dengan mengorbankan 0,11 poin persentase pada biaya riil; nilai tukar itu
berbalik menguntungkan ambang hanya ketika biaya per perpindahan jauh lebih
tinggi, sebagaimana ditunjukkan skenario biaya berikut.

Biaya utama di atas berasal dari data transaksi nyata: untuk setiap hari,
seluruh transaksi sukses ke kontrak Aave V3 Pool di Base dikumpulkan dari
tabel `base.transactions` Dune Analytics, biaya tiap transaksi dihitung
sebagai gas terpakai dikali harga gas ditambah biaya data L1, lalu
dirata-ratakan; satu perpindahan dikenai dua kali rata-rata itu dan
dikonversi ke dolar dengan harga ETH hari itu. Untuk melihat seberapa peka
hasil terhadap tingkat biaya, empat skenario pembanding disusun di sekitar
biaya utama: tanpa biaya sebagai batas atas; biaya riil termurah dan
termahal, yaitu persentil ke-10 dan ke-90 biaya transaksi hari itu, yang
mewakili pengguna yang sabar menunggu gas murah dan pengguna yang membayar
mahal; serta biaya tetap US$0,30 per perpindahan sebagai skenario pesimis. Nilai
minimum dan maksimum absolut tidak dipakai sebagai skenario karena maksimum
harian didominasi transaksi berjenis lain, seperti likuidasi dan *flash
loan*, yang gasnya puluhan kali lipat transaksi *supply* atau *withdraw*
biasa. Tabel 4.9 meringkas data tersebut pada periode uji: biaya riil satu
perpindahan di Base pada 2026 hanya sekitar US$0,004 sampai US$0,027 pada
hari biasa, sehingga biaya tetap US$0,30 berada 20 sampai 40 kali di atas
kenyataan dan hanya tersentuh pada hari lonjakan gas. Gambar 4.10
memperlihatkan deret harian ketiga kuantil itu bersama garis biaya tetap.

Tabel 4.9: Biaya riil satu perpindahan (dua transaksi ke Aave V3 Pool di Base) pada periode uji, US$

| Ukuran | Rerata harian | Hari termurah | Hari termahal |
|---|---|---|---|
| Termurah absolut (minimum harian) | 0,0008 | | |
| Termurah (persentil ke-10) | 0,0040 | 0,0016 | 0,0114 |
| Median | 0,0078 | | |
| Rerata | 0,0152 | 0,0038 | 0,2579 |
| Termahal (persentil ke-90) | 0,0271 | 0,0063 | 0,8261 |
| Termahal absolut (maksimum harian) | 1,7063 | | |
| Biaya tetap (skenario pesimis) | 0,30 | | |

![](figures/hasil_biaya_harian.png)

Gambar 4.10: Biaya riil satu perpindahan per hari pada tiga kuantil, dibandingkan biaya tetap US$0,30 (sumbu logaritmik)

Tabel 4.10 menyajikan ROI total dan Tabel 4.11 ROI tahunan seluruh
strategi pada kelima skenario, dan Tabel 4.12 total biaya perpindahan yang
dibayar strategi rotasi. Strategi yang
tidak berpindah tidak terpengaruh skenario mana pun. Rotasi LSTM + ambang
hampir tidak terpengaruh pula: dua perpindahannya menelan US$0,01 sampai
US$0,03 pada biaya riil dan US$0,60 pada biaya tetap, sehingga ROI-nya tetap
5,32 sampai 5,34% dan selalu di atas seluruh strategi pasif. Rotasi murni
adalah yang paling peka: 5,46% tanpa biaya, 5,45 sampai 5,42% pada tiga
skenario biaya riil karena 34 perpindahannya hanya menelan US$0,15 sampai
US$1,93, tetapi jatuh ke 5,25%, di bawah Hold Fluid, pada biaya tetap
US$0,30 ketika perpindahan yang sama menelan US$10,20. Dua hal ditarik dari
sini. Pertama, sinyal prediksi LSTM sendiri bernilai: pada biaya nyata,
mengikutinya setiap hari mengalahkan semua strategi lain, bahkan pada
skenario termahal. Kedua, pada biaya gas Base tahun 2026 dan modal
US$10.000, ambang histeresis tidak menambah hasil; manfaatnya baru muncul
ketika rasio biaya terhadap modal besar, yaitu kondisi yang diwakili skenario
biaya tetap US$0,30 dan yang dibahas lebih lanjut pada analisis sensitivitas Subbab
4.5.4.

Tabel 4.10: ROI total (%) seluruh strategi selama 183 hari periode uji pada lima skenario biaya perpindahan; biaya utama adalah riil rerata

| Strategi | Tanpa biaya | Riil termurah | **Riil rerata** | Riil termahal | Biaya tetap US\$0,30 |
|---|---|---|---|---|---|
| Rotasi LSTM murni | **2,700** | **2,699** | **2,691** | **2,680** | 2,597 |
| Rotasi LSTM + ambang | 2,640 | 2,640 | 2,640 | 2,640 | **2,634** |
| Hold Fluid | 2,606 | 2,606 | 2,606 | 2,606 | 2,606 |
| Rotasi naif | 2,501 | 2,501 | 2,500 | 2,499 | 2,489 |
| Hold Moonwell | 2,417 | 2,417 | 2,417 | 2,417 | 2,417 |
| Basket rata | 2,124 | 2,124 | 2,124 | 2,124 | 2,124 |
| Hold Morpho | 2,093 | 2,093 | 2,093 | 2,093 | 2,093 |
| Hold Compound V3 | 1,874 | 1,874 | 1,874 | 1,874 | 1,874 |
| Hold Aave V3 | 1,634 | 1,634 | 1,634 | 1,634 | 1,634 |

Tabel 4.11: ROI tahunan (%) seluruh strategi pada lima skenario biaya perpindahan; biaya utama adalah riil rerata

| Strategi | Tanpa biaya | Riil termurah | **Riil rerata** | Riil termahal | Biaya tetap US\$0,30 |
|---|---|---|---|---|---|
| Rotasi LSTM murni | **5,46** | **5,45** | **5,44** | **5,42** | 5,25 |
| Rotasi LSTM + ambang | 5,34 | 5,34 | 5,33 | 5,33 | **5,32** |
| Hold Fluid | 5,26 | 5,26 | 5,26 | 5,26 | 5,26 |
| Rotasi naif | 5,05 | 5,05 | 5,05 | 5,05 | 5,03 |
| Hold Moonwell | 4,88 | 4,88 | 4,88 | 4,88 | 4,88 |
| Basket rata | 4,28 | 4,28 | 4,28 | 4,28 | 4,28 |
| Hold Morpho | 4,22 | 4,22 | 4,22 | 4,22 | 4,22 |
| Hold Compound V3 | 3,77 | 3,77 | 3,77 | 3,77 | 3,77 |
| Hold Aave V3 | 3,29 | 3,29 | 3,29 | 3,29 | 3,29 |

Tabel 4.12: Total biaya perpindahan yang dibayar strategi rotasi pada periode uji (US\$); strategi *hold* dan basket tidak berpindah

| Strategi | Jumlah pindah | Riil termurah | **Riil rerata** | Riil termahal | Biaya tetap US\$0,30 |
|---|---|---|---|---|---|
| Rotasi LSTM murni | 34 | 0,15 | 0,93 | 1,93 | 10,20 |
| Rotasi LSTM + ambang | 2 | 0,01 | 0,03 | 0,03 | 0,60 |
| Rotasi naif | 4 | 0,02 | 0,10 | 0,25 | 1,20 |

Agar jelas berapa yang sebenarnya dibayar pada hari-hari perpindahan itu
terjadi, Tabel 4.13 merinci ke-34 perpindahan rotasi murni satu per satu:
tanggal, protokol asal dan tujuan, harga ETH hari itu (kurs yang mengubah
biaya gas dalam ETH menjadi dolar; yang dipindahkan selalu seluruh saldo
USDC), serta biaya riil satu perpindahan pada tiga kuantil. Tiga puluh empat perpindahan itu menumpuk pada
Februari, ketika prediksi kelima protokol berdekatan dan peringkatnya
berganti hampir setiap hari, lalu menjarang menjadi bolak-balik Moonwell dan
Fluid. Pada hari biasa satu perpindahan menelan sekitar US$0,004 pada kuantil
termurah, US$0,01 pada rerata, dan US$0,015 pada kuantil termahal. Hari
termahal adalah 5 Februari 2026, ketika lonjakan gas Base menaikkan rerata
biaya menjadi US$0,26 dan persentil ke-90 menjadi US$0,83, dan hanya pada
hari seperti itulah asumsi tetap US$0,30 tersentuh. Dua perpindahan strategi
berambang jatuh pada hari tenang (27 Maret dan 22 Mei) dengan biaya rerata
US$0,013 dan US$0,020. Angka US$0,30 dengan demikian bukan perkiraan biaya,
melainkan skenario pesimis yang mewakili hari lonjakan gas atau jaringan yang
jauh lebih mahal daripada Base.

Tabel 4.13: Rincian biaya riil setiap perpindahan strategi Rotasi LSTM murni pada periode uji (US\$ per perpindahan, dua transaksi)

| Tanggal | Dari | Ke | Harga ETH (US\$) | Termurah | Rerata | Termahal |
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
| **Total 34 perpindahan** | | | | **0,15** | **0,93** | **1,93** |

Kurva ekuitas pada Gambar 4.11 memperlihatkan lintasan Rotasi LSTM + ambang
yang menempel pada protokol terbaik di setiap fase dan berakhir tertinggi.
Pola alokasi kedua strategi LSTM pada Gambar 4.12 kontras: rotasi murni
berganti-ganti protokol hampir setiap pekan mengikuti fluktuasi prediksi,
sedangkan versi berambang sederhana namun efektif: memegang Moonwell sejak
awal Januari, berpindah ke Fluid pada akhir Maret ketika prediksi
menunjukkan pergeseran keunggulan, lalu kembali ke Moonwell pada akhir Mei,
dengan total hanya dua perpindahan. *Confusion matrix* pemilihan protokol
pada Gambar 4.13 mencatat strategi berambang berada pada protokol ber-APY
riil tertinggi pada 51,9% hari dan rotasi murni pada 54,6% hari, keduanya
jauh di atas peluang acak 20% untuk lima pilihan; rotasi murni lebih sering
tepat sasaran namun membayar mahal untuk mengejarnya. Ringkasan perbandingan
ROI seluruh strategi divisualkan pada Gambar 4.14.

![](figures/hasil_kurva_ekuitas.png)

Gambar 4.11: Kurva ekuitas seluruh strategi pada periode uji

![](figures/hasil_alokasi_harian.png)

Gambar 4.12: Alokasi harian strategi Rotasi LSTM murni dan Rotasi LSTM + ambang

![](figures/hasil_cm_pemilihan.png)

Gambar 4.13: Confusion matrix pemilihan protokol harian

![](figures/hasil_roi_bar.png)

Gambar 4.14: Perbandingan ROI tahunan antar strategi

### 4.5.3 Eksplorasi Ambang pada Periode Uji

Parameter strategi telah dikunci dari validasi, sehingga kisi pada bagian
ini bukan pemilihan parameter melainkan analisis pasca-hoc: seberapa peka
hasil uji terhadap ambang bila ambang diturunkan bertahap sampai nol atau
dinaikkan sampai 3 poin persentase pada frekuensi terpilih k = 14 hari,
untuk kelima skenario biaya. Tabel 4.14 dan Gambar 4.15 memperlihatkan
bentuk yang sama dengan kisi validasi. Pada biaya utama, menurunkan ambang
ke 0,1 atau 0,25 menambah perpindahan dari dua menjadi empat tanpa menambah
imbal hasil (ROI total 2,628%, tahunan 5,31%), dan menurunkannya sampai nol
menambah menjadi enam perpindahan dengan 2,588% (5,23% tahunan), karena perpindahan tambahan itu mengejar selisih
prediksi yang tidak bertahan. Rentang 0,5 sampai 0,75 poin persentase adalah
puncaknya (ROI total 2,640%, tahunan 5,33%). Menaikkan ambang ke 1,0 sampai 2,0 masih menghasilkan dua
perpindahan, tetapi perpindahan kembali ke Moonwell tertunda hingga ambang
terlampaui sehingga ROI turun ke 5,14%, di bawah Hold Fluid; dan pada 3,0
poin persentase strategi tidak pernah berpindah dan berakhir pada ROI
Moonwell, 4,88%. Karena pada frekuensi 14 hari perpindahan paling banyak
hanya enam, keempat skenario biaya riil dan tanpa biaya praktis berimpit;
hanya biaya tetap US$0,30 yang terlihat memotong 0,04 poin persentase pada ambang
nol. Perbedaan antar skenario biaya baru menjadi besar pada rotasi harian
tanpa ambang, seperti terlihat pada Tabel 4.10 dan 4.11.

Tabel 4.14: Eksplorasi ambang pada periode uji (k = 14 hari): ROI total dan ROI tahunan pada biaya utama, serta ROI tahunan pada empat skenario biaya lain (%)

| Ambang δ (pp) | Pindah | ROI total, riil rerata | ROI tahunan, riil rerata | Tahunan, tanpa biaya | Tahunan, riil termurah | Tahunan, riil termahal | Tahunan, tetap US\$0,30 |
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

![](figures/hasil_ambang_uji.png)

Gambar 4.15: ROI periode uji terhadap ambang pada lima skenario biaya, dibandingkan diam di Fluid

Karena delapan sel kisi validasi seri pada nilai maksimum, aturan pemecah
seri ikut menentukan hasil, dan hal itu harus dilaporkan apa adanya. Tabel
4.15 mengevaluasi kedelapan sel yang seri pada periode uji dengan biaya
utama. Lima dari delapan sel mengungguli Hold Fluid (dua sel k = 14 dengan
δ = 0,5 dan 0,75 pada 5,33%, tiga sel k = 7 pada 5,30%), sedangkan tiga sel
k = 14 dengan δ ≥ 1,0 berakhir pada 5,14%, tertinggal 0,13 poin persentase
dari Hold Fluid karena perpindahan kembalinya tertunda. Semua sel tetap
berpindah tepat dua kali dan semuanya mengungguli basket rata, rotasi naif,
dan empat strategi *stake and hold* lainnya. Kesimpulan yang jujur dari
tabel ini: keunggulan terhadap hold terbaik bersifat tipis dan bergantung
pada pemecah seri, sedangkan keunggulan terhadap pembanding *ex ante*
(basket rata, rotasi naif) berlaku pada seluruh dataran ambang.

Tabel 4.15: Kinerja pada periode uji dari delapan sel kisi validasi yang seri (ROI tahunan validasi 7,48%, biaya riil rerata)

| Ambang δ (pp) | k (hari) | ROI total (%) | ROI tahunan (%) | Pindah | Selisih ROI tahunan vs Hold Fluid (pp) |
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
Pertama, skenario biaya tetap dari US$0,10 sampai US$5 per perpindahan,
jauh di atas biaya riil Base 2026, terhadap ukuran modal. Karena gas
*blockchain* dibayar per transaksi, dampak relatif biaya terhadap ROI
bergantung pada ukuran modal, sebagaimana Tabel 4.16: pada
modal US$100.000 ke atas ROI praktis tidak berubah bahkan ketika gas
melonjak ke US$5 per perpindahan, sedangkan pada modal kecil US$1.000 gas
mahal mulai menggerus hasil secara berarti. Temuan ini menegaskan bahwa
strategi paling relevan bagi modal ritel menengah ke atas, dengan catatan
pada modal sangat besar pembatas yang bekerja bergeser dari biaya ke
kapasitas *pool* karena deposit raksasa akan menurunkan APY melalui
mekanisme *utilization*. Perbandingan dengan rotasi murni pada tabel yang
sama memperjelas peran ambang: pada modal US$1.000 dengan gas US$5, rotasi
murni yang berpindah 34 kali runtuh ke ROI negatif (−26,92%) sedangkan versi
berambang tetap positif (3,27%); sebaliknya pada modal US$100.000 ke atas
biaya menjadi tidak berarti dan rotasi murni justru unggul (5,44% hingga
5,46%) karena imbal hasil kotornya lebih tinggi. Ambang histeresis dengan
demikian bukan penyempurna universal, melainkan kendali sadar-biaya yang
nilainya ditentukan rasio gas terhadap modal; pola ini divisualkan pada
Gambar 4.16.

Tabel 4.16: Sensitivitas ROI tahunan (%) terhadap modal dan biaya tetap per perpindahan, Rotasi LSTM + ambang / Rotasi LSTM murni

| Modal | Gas US$0,10 | US$0,30 | US$1,00 | US$5,00 |
|---|---|---|---|---|
| US$1.000 | 5,29 / 4,75 | 5,21 / 3,35 | 4,92 / −1,49 | 3,27 / −26,92 |
| US$10.000 | 5,33 / 5,39 | 5,32 / 5,25 | 5,29 / 4,75 | 5,13 / 1,95 |
| US$100.000 | 5,33 / 5,45 | 5,33 / 5,44 | 5,33 / 5,39 | 5,31 / 5,10 |
| US$1.000.000 | 5,34 / 5,46 | 5,34 / 5,46 | 5,33 / 5,45 | 5,33 / 5,42 |

![](figures/hasil_sens_modal.png)

Gambar 4.16: Peran ambang terhadap ukuran modal, ROI rotasi LSTM murni dan berambang pada gas US$0,30 dan US$5,00

Kedua, terhadap efisiensi panen insentif token, kedua strategi rotasi LSTM
tetap di atas Hold Fluid pada seluruh skenario efisiensi 100% hingga 90%
sebagaimana Tabel 4.17. Selisih terhadap Hold Fluid justru melebar ketika
efisiensi menurun, untuk rotasi berambang dari 0,07 poin persentase pada
efisiensi 99% menjadi 0,10 poin pada efisiensi 90%, karena Fluid adalah
protokol dengan porsi insentif terbesar sehingga paling terdampak pemanenan
yang boros. Ketiga, pengaruh frekuensi
dan ambang telah tercakup pada kisi Tabel 4.7 dan eksplorasi Tabel 4.14,
dan pengaruh tingkat biaya pada lima skenario Tabel 4.10 dan 4.11.

Tabel 4.17: Sensitivitas ROI tahunan (%) terhadap efisiensi panen insentif

| Strategi | 100% | 99% | 95% | 90% |
|---|---|---|---|---|
| Rotasi LSTM murni | 5,45 | 5,44 | 5,39 | 5,34 |
| Rotasi LSTM + ambang | 5,35 | 5,33 | 5,29 | 5,24 |
| Hold Fluid | 5,28 | 5,26 | 5,21 | 5,14 |
| Rotasi naif | 5,06 | 5,05 | 5,01 | 4,97 |

## 4.6 Pembahasan

Temuan utama penelitian ini adalah bahwa strategi realokasi aktif berbasis
prediksi LSTM mampu mengungguli seluruh strategi pasif satu-protokol pada
periode uji enam bulan setelah memperhitungkan biaya transaksi yang
realistis. Hasil ini sejalan dengan argumen Harvey et al. (2021) bahwa realokasi dinamis berpotensi menghasilkan imbal hasil berlebih
dibandingkan strategi diam, sekaligus membuktikan bahwa potensi tersebut
dapat direalisasikan secara ekonomis pada jaringan *Layer-2* berbiaya rendah,
kondisi yang tidak terpenuhi pada jaringan utama Ethereum yang biayanya
jauh lebih tinggi. Gejolak APY yang menjadi bahan bakar strategi ini juga
teramati jelas pada data, dengan lonjakan hingga 28,7% pada Moonwell,
konsisten dengan karakter volatilitas imbal hasil DeFi yang dilaporkan
Gudgeon, Perez, et al. (2020).

Sumber keunggulan strategi dapat diurai dari pembanding-pembandingnya.
Terhadap rotasi naif, keunggulan berasal dari kualitas prediksi: dengan
aturan dan biaya yang sama, rotasi berambang unggul 0,28 poin persentase
karena model tidak terpancing lonjakan sesaat yang cepat kembali ke rerata,
sehingga hanya berpindah dua kali dibandingkan empat kali pada rotasi naif
dan menghindari perpindahan yang salah arah. Antara dua varian LSTM, ambang
histeresis menyaring selisih prediksi harian yang lebih kecil dari galat
model sehingga 32 perpindahan tidak pernah dieksekusi; pada biaya riil Base
yang hanya sekitar satu sen per perpindahan, penyaringan itu justru
mengorbankan 0,11 poin persentase, sedangkan pada biaya tetap US$0,30 ia
menyelamatkan 0,07 poin. Terhadap strategi pasif,
keunggulan berasal dari kemampuan menangkap pergeseran rezim antar protokol,
yang teramati dari perpindahan Moonwell ke Fluid pada akhir Maret dan kembali
ke Moonwell pada akhir Mei, keduanya pada waktu yang tepat. Kendali histeresis sadar-biaya perlu dibaca dalam konteks biayanya. Pada
periode validasi dengan biaya riil, kisi Tabel 4.7 memperlihatkan seluruh
sel berada dalam rentang sempit dan yang membedakan adalah ketepatan waktu
perpindahan, bukan biaya; pada periode uji, eksplorasi Tabel 4.14
menunjukkan pola yang sama. Lima skenario biaya pada Tabel 4.10 dan 4.11 menegaskan
asal usul ambang sekaligus batasnya: rotasi murni adalah strategi terbaik
tanpa biaya dan pada ketiga skenario biaya riil, dan baru kalah dari rotasi
berambang pada biaya tetap US$0,30. Yang membuat ambang diperlukan adalah
biaya perpindahan, bukan kelemahan prediksi, dan pada jaringan semurah Base
dengan modal US$10.000 biaya itu terlalu kecil untuk mengubah keputusan.
Ambang dengan demikian adalah asuransi terhadap kondisi biaya yang lebih
berat, seperti modal kecil, jaringan yang lebih mahal, atau lonjakan gas,
bukan komponen yang menambah hasil pada kondisi normal Base. Namun analisis
sensitivitas menunjukkan batas berlakunya: manfaat ambang bergantung pada
rasio gas terhadap modal, sehingga pada modal sangat besar rotasi tanpa
ambang dapat lebih menguntungkan karena imbal hasil kotornya lebih tinggi
sementara biayanya tidak lagi berarti.

Temuan menarik lainnya adalah ketidaksejajaran antara metrik akurasi prediksi
dan kinerja strategi. Baseline naif unggul tipis pada MAPE di kelima protokol,
tetapi rotasi yang dibangun di atasnya kalah 0,28 poin persentase dari rotasi
berbasis LSTM. Hal ini menunjukkan bahwa untuk aplikasi seleksi protokol,
ketepatan pada hari-hari tenang (yang mendominasi MAPE) kurang penting
dibandingkan ketepatan mengenali perubahan yang menggeser peringkat antar
protokol; model LSTM lebih baik pada aspek kedua meskipun sedikit kalah pada
aspek pertama. Implikasi metodologisnya, evaluasi model prediksi untuk
strategi investasi sebaiknya selalu disertai *backtesting*, tidak berhenti
pada metrik galat semata.

Beberapa keterbatasan perlu dikemukakan agar hasil ini dibaca secara
proporsional. Pertama, periode uji sepanjang 183 hari hanya mencakup satu
konfigurasi rezim pasar; kinerja pada rezim yang berbeda, misalnya saat
gejolak ekstrem seperti yang dijelaskan Gudgeon, Perez, et al. (2020), belum teruji.
Kedua, keunggulan rotasi berambang terhadap strategi pasif terbaik relatif
tipis, dan Tabel 4.15 menunjukkan bahwa tiga dari delapan sel kisi validasi
yang seri justru sedikit tertinggal dari Hold Fluid pada periode uji,
sehingga keunggulan itu sensitif terhadap periode evaluasi dan aturan
pemecah seri, meskipun konsistensinya pada seluruh
skenario sensitivitas memperkuat keyakinan atas arah kesimpulan. Ketiga,
akurasi arah harian yang mendekati 50% menandakan model belum mampu, dan
kemungkinan memang tidak mungkin, memprediksi arah gerak harian secara
konsisten pada deret sepersisten ini; kekuatannya terletak pada magnitudo dan
peringkat antar protokol. Keempat, biaya riil diwakili oleh transaksi ke satu kontrak, Aave V3
Pool, sebagai proksi untuk keempat protokol lain; biaya *withdraw* dan
*supply* pada Morpho, Compound, Moonwell, dan Fluid dapat berbeda beberapa
puluh persen, tetapi tetap pada orde sen dolar yang sama. Kelima, simulasi
mengasumsikan dana tidak mengubah APY *pool* (tanpa *market impact*), asumsi yang wajar untuk modal
ritel namun tidak untuk dana institusional pada *pool* berlikuiditas kecil
seperti Compound V3 di Base.
