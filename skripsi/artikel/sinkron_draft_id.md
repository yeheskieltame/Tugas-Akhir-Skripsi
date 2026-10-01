---
title: "Rotasi Imbal Hasil Berbasis LSTM Antar Protokol Lending USDC di Jaringan Base"
---

**Yeheskiel Yunus Tame^1)\*^, [Nama Dosen Pembimbing 1]^2)^, [Nama Dosen Pembimbing 2]^3)^**

^1,2,3)^ Informatika, Fakultas Teknologi Informasi, Universitas Kristen Duta Wacana, Yogyakarta, Indonesia

^1)^ yeheskielyunustame13@gmail.com, ^2)^ [email pembimbing 1]@ukdw.ac.id, ^3)^ [email pembimbing 2]@ukdw.ac.id

Submitted : [tanggal submit] | Accepted : xxxx | Published : xxxxx

**Abstrak:** Imbal hasil protokol *lending* pada *decentralized finance* berubah setiap hari mengikuti pemanfaatan likuiditas, sehingga protokol dengan *annual percentage yield* tertinggi terus berganti, sementara perangkat *yield farming* yang dipakai di industri memindahkan dana secara reaktif tanpa prediksi. Penelitian ini bertujuan menguji apakah prediksi imbal hasil esok hari dari *Long Short-Term Memory* (LSTM) dapat menggerakkan strategi rotasi yang mengungguli strategi diam di jaringan Base setelah biaya transaksi riil. Riwayat harian imbal hasil dan *total value locked* lima *pool lending* USDC di Base dikumpulkan dari DefiLlama; satu LSTM per protokol dilatih pada perubahan imbal hasil esok hari dengan pencarian kisi per protokol dan ensemble tiga *seed*, lalu prediksinya menggerakkan aturan rotasi sadar-biaya yang ambang dan interval *rebalancing*-nya dipilih pada periode validasi kemudian dikunci. *Backtesting* 183 hari membandingkan rotasi LSTM murni, rotasi LSTM berambang, *hold* tiap protokol, basket rata, dan rotasi naif, dengan biaya per perpindahan yang dihitung dari biaya transaksi harian nyata ke kontrak Aave V3 Pool. Akurasi prediksi mencapai 82,5% sampai 91,9% pada seluruh protokol. Pada biaya riil, rotasi LSTM murni menghasilkan 5,44% tahunan (34 perpindahan, total biaya US$0,93) dan rotasi berambang 5,33% (2 perpindahan, US$0,03), keduanya di atas *hold* terbaik (5,26%), rotasi naif (5,05%), dan basket (4,28%). Rotasi berambang ditetapkan sebagai strategi final karena keunggulan rotasi murni tipis, terbalik pada periode validasi, dan rentan terhadap kenaikan biaya, sedangkan rotasi berambang tidak pernah jatuh di bawah *hold* terbaik.

**Kata kunci:** biaya transaksi; decentralized finance; jaringan Base; LSTM; strategi rotasi; yield farming

## PENDAHULUAN

*Decentralized finance* (DeFi) menggantikan perantara keuangan dengan kontrak pintar, dan protokol *lending* adalah primitif terbesarnya menurut nilai terkunci (Schär, 2021; Werner et al., 2022). Penyedia dana yang menyetorkan *stablecoin* seperti USDC ke Aave, Compound, atau Morpho menerima *annual percentage yield* (APY) yang ditetapkan protokol secara algoritmis dari tingkat pemanfaatan *pool* likuiditasnya (Gudgeon, Werner, Perez, & Knottenbelt, 2020; Bartoletti, Chiang, & Lluch-Lafuente, 2021). Karena pemanfaatan bergerak mengikuti permintaan pinjaman, APY setiap *pool* berubah setiap hari, dan protokol yang membayar paling tinggi ikut berganti. Sepanjang 618 hari jendela bersama kelima *pool* yang diteliti, tidak ada satu protokol pun yang unggul lebih dari 41% hari, dan investor yang selalu berada di *pool* terbaik hari itu akan memperoleh 8,35%, 1,16 poin persentase di atas pilihan statis terbaik.

Selisih itulah peluang *yield farming*, tetapi perangkat yang mengejarnya di industri bersifat reaktif. Agregator imbal hasil seperti Yearn memindahkan dana ke *pool* yang imbal hasilnya tertinggi saat ini, mengikuti aturan dan bukan prakiraan (Cousaert, Xu, & Matsui, 2022). Perpindahan reaktif membayar biaya transaksi untuk setiap langkah dan tiba setelah imbal hasil sudah bergeser. Penelitian pasar kripto sebelumnya menunjukkan pembelajaran mesin mampu menangkap struktur yang dapat diprediksi, tetapi laba strategi yang dibangun di atasnya sering habis oleh biaya transaksi (Jaquart, Dann, & Weinhardt, 2021). Keuntungan rotasi berbasis prediksi karena itu bergantung pada dua hal sekaligus: kualitas prediksi dan biaya untuk bertindak atasnya.

Jaringan *Long Short-Term Memory* (LSTM) adalah arsitektur rekuren baku untuk deret waktu keuangan (Fischer & Krauss, 2018; Hewamalage, Bergmeir, & Bandara, 2021), dan sebagian besar penelitian LSTM di ranah kripto meramalkan harga token, bukan imbal hasil protokol (Zhang et al., 2021; Seabe, Moutsinga, & Pindza, 2023; Priadinata, Sudipa, Meinarni, Radhitya, & Supartha, 2025). Imbal hasil *lending* berbeda dari harga dalam dua hal yang menguntungkan. Deretnya jauh lebih persisten sehingga level satu hari ke depan lebih mudah diikuti, dan dibayarkan pada *stablecoin* sehingga rotasi antar dua *pool* USDC tidak melibatkan penukaran aset dan *slippage*, hanya gas satu penarikan dan satu penyetoran. Pada *rollup Layer-2* Ethereum seperti Base, gas itu berada pada orde sen dolar (Thibault, Sarry, & Hafid, 2022; Gangwal, Gangavalli, & Thirupathi, 2023), kondisi yang memungkinkan prakiraan bertahan dari biaya eksekusinya sendiri.

Celah penelitian yang diisi di sini adalah belum adanya evaluasi ujung-ke-ujung yang meramalkan APY *lending* lintas protokol dengan model sekuensial, mengubah prakiraan menjadi keputusan alokasi, dan mengukur laba bersihnya terhadap alternatif pasif dengan biaya transaksi dari data *on-chain*, bukan asumsi. Penelitian ini memberi tiga kontribusi. Pertama, melatih model LSTM per protokol pada perubahan imbal hasil esok hari dari lima *pool* USDC di Base dan melaporkan akurasinya terhadap baseline persistensi naif. Kedua, merancang aturan rotasi sadar-biaya dengan ambang histeresis dan interval *rebalancing* yang dipilih pada periode validasi dan dikunci sebelum pengujian. Ketiga, menguji aturan itu selama 183 hari terhadap rotasi murni, *hold* tiap protokol, basket rata, dan rotasi naif pada lima skenario biaya, termasuk biaya per perpindahan yang dihitung dari biaya harian nyata yang dibayar pengguna kontrak Aave V3 Pool di Base. Pertanyaan penelitiannya adalah apakah prediksi LSTM mencapai akurasi minimal 70% pada setiap protokol, dan apakah strategi rotasi yang dibangun di atasnya mengungguli strategi pasif terbaik setelah biaya.

## TINJAUAN PUSTAKA

Gudgeon, Werner, et al. (2020) memformalkan protokol pasar dana pinjaman dan menunjukkan secara empiris pada Compound, Aave, dan dYdX bahwa suku bunga mengikuti kurva pemanfaatan dan selisih suku bunga antar protokol dapat bertahan lama, bukti ketidakefisienan pasar yang dapat dimanfaatkan alokator aktif. Bartoletti et al. (2021) memberi model formal *lending pool*, dan Werner et al. (2022) menempatkan *lending* dalam taksonomi DeFi yang lebih luas sambil mencatat bahwa keamanan ekonomi dan dinamika imbal hasil masih kurang diteliti. Makarov dan Schoar (2022) berargumen bahwa DeFi dapat menurunkan biaya intermediasi tetapi rente masih terakumulasi di beberapa lapisan, dan Heimbach, Schertenleib, dan Wattenhofer (2023) mendokumentasikan cepatnya pasar *lending* Aave dan Compound mengubah harga di sekitar peristiwa Merge Ethereum, yang menegaskan bahwa imbal hasil *lending* mengandung pergeseran rezim yang tajam.

Fischer dan Krauss (2018) menunjukkan LSTM mengungguli pembelajar tanpa memori pada konstituen S&P 500; Lim dan Zohren (2021) serta Hewamalage et al. (2021) meninjau peramal rekuren dan berbasis atensi dan menekankan bahwa deret persisten harus dievaluasi terhadap baseline naif dengan pembagian kronologis yang ketat. Di ranah kripto, Zhang et al. (2021) menggabungkan kanal memori konvolusional dan atentif untuk meramalkan harga, Seabe et al. (2023) membandingkan LSTM, GRU, dan LSTM dua arah pada Bitcoin, Ethereum, dan Litecoin, dan Priadinata et al. (2025) melaporkan di jurnal ini bahwa GRU dan Bi-LSTM mencapai galat rendah pada harga harian sementara akurasi arah tetap sekitar 52% sampai 55%. Jaquart et al. (2021) menambahkan peringatan yang menentukan: keterprediksian Bitcoin yang signifikan secara statistik tidak berubah menjadi laba begitu biaya bursa diperhitungkan.

Dua alur menghubungkan peramalan dengan alokasi. Cousaert et al. (2022) mensistematisasi agregator imbal hasil dan menemukan bahwa seluruh strategi yang mereka telaah berbasis aturan dan reaktif, tanpa komponen prediktif yang dipelajari. Jia, You, Luo, Liu, dan Sun (2026) membangun himpunan data 8,9 juta peristiwa *on-chain* dari Aave, Morpho, dan dua protokol lain, dan menunjukkan bahwa model sekuensial dapat meramalkan waktu dan jenis peristiwa berikutnya, bukti bahwa aktivitas DeFi bukan derau murni, tetapi tanpa mengaitkan prakiraan dengan keputusan investasi. Penelitian ini berada di antara kedua alur itu: meramalkan besaran agregat, yaitu APY harian setiap *pool*, dan mengevaluasi prakiraan dari laba bersih keputusan rotasi yang dihasilkannya, pada jaringan *Layer-2* yang biayanya cukup kecil untuk diukur dan bukan diasumsikan.

## METODE

Penelitian ini mengikuti rancangan kuantitatif eksperimental dua tahap. Tahap pertama membangun dan mengevaluasi satu model prediksi per protokol; tahap kedua mengubah prediksi menjadi strategi rotasi dan mengujinya dengan *backtesting*. Seluruh keputusan pemodelan, dari *hyperparameter* hingga parameter strategi, hanya diambil dari data latih dan validasi, dan periode uji disentuh satu kali, mengikuti praktik evaluasi kronologis yang dianjurkan untuk deret waktu (Hewamalage et al., 2021).

Objek penelitian adalah lima *pool lending* USDC di Base (*chain ID* 8453): Aave V3, Morpho Blue melalui *vault* Gauntlet USDC Prime, Compound V3, Moonwell, dan Fluid. Tabel 1 memuat kelima *pool* beserta awal data dan statistik deskriptif setelah pembersihan. Riwayat harian APY total, APY dasar, APY insentif, dan *total value locked* (TVL) diunduh sekali dari API DefiLlama (DefiLlama, 2026) pada 4 Juli 2026, bersama harga harian ETH dan BTC, TVL rantai Base, dan kapitalisasi *stablecoin* Base, lalu disimpan lokal. Setiap deret diselaraskan ke kalender harian penuh; celah maksimal tujuh hari diinterpolasi linear dan celah lebih panjang dibiarkan kosong serta dikeluarkan dari pembentukan sekuens. Hanya untuk pelatihan model, lonjakan APY dipangkas pada persentil ke-99,5 setiap protokol; *backtesting* memakai APY mentah karena itulah yang benar-benar diterima penyedia dana.

Tabel 1. Pool lending USDC di Base dan statistik APY setelah pembersihan

| Protokol | Awal data | Hari | Rerata APY (%) | Simp. baku (pp) | APY maks (%) | Rerata TVL (juta US$) |
|---|---|---|---|---|---|---|
| Aave V3 | 10 Mar 2024 | 846 | 4,91 | 2,66 | 20,10 | 40,0 |
| Morpho | 18 Jun 2024 | 746 | 5,72 | 2,71 | 18,28 | 102,1 |
| Compound V3 | 27 Mar 2024 | 830 | 5,98 | 2,91 | 17,51 | 2,5 |
| Moonwell | 15 Sep 2023 | 1.013 | 7,44 | 4,24 | 28,70 | 6,8 |
| Fluid | 15 Okt 2024 | 627 | 7,13 | 2,97 | 23,26 | 16,4 |

Untuk setiap protokol dihitung sepuluh fitur masukan dari informasi yang tersedia sampai hari keputusan: APY terkini, jeda satu dan tujuh hari, rata-rata bergerak tujuh dan tiga puluh hari, volatilitas tujuh hari, momentum satu hari, logaritma basis 10 dari TVL, perubahan relatif TVL tujuh hari, dan imbal hasil ETH tujuh hari sebagai konteks pasar. Target bukan level APY melainkan perubahannya satu hari ke depan, Persamaan (1), karena level sangat persisten dan tidak stasioner sedangkan perubahannya mendekati stasioner. Saat evaluasi, prediksi perubahan ditambahkan kembali ke level terkini, Persamaan (2), sehingga seluruh metrik akurasi dihitung pada APY.

$$\Delta y_{t+1} = y_{t+1} - y_{t}\qquad\qquad (1)$$

$$\hat{y}_{t+1} = y_{t} + \widehat{\Delta y}_{t+1}\qquad\qquad (2)$$

dengan $y_t$ APY pada hari ke-$t$ dan $\widehat{\Delta y}_{t+1}$ keluaran model. Data dibagi berdasarkan tanggal kalender agar periode uji identik untuk semua protokol, prasyarat simulasi rotasi yang adil: latih sampai 31 Juli 2025, validasi 1 Agustus sampai 31 Desember 2025, dan uji 1 Januari sampai 3 Juli 2026 (183 hari). Fitur dan target distandardisasi dengan rerata dan simpangan baku data latih saja. Masukan dibentuk sebagai jendela geser sepanjang $L$ hari berturut-turut, dan jendela yang melompati celah data dibuang.

Satu LSTM dilatih per protokol karena kelima deret berbeda nyata dalam level, volatilitas, dan porsi insentif. Arsitekturnya satu lapisan LSTM (Hochreiter & Schmidhuber, 1997) dengan 16 sampai 64 unit, satu lapisan *dropout*, dan satu neuron keluaran linear. Pelatihan memakai *Huber loss*, yang kuadratik untuk galat kecil dan linear untuk galat besar sehingga lonjakan APY tidak mendominasi, pengoptimal Adam dengan laju awal 5×10^-4^, pemangkasan laju separuh ketika kerugian validasi mandek delapan *epoch*, *early stopping* dengan kesabaran 25 yang mengembalikan bobot terbaik, ukuran *batch* 32, dan maksimum 300 *epoch*. Kisi delapan konfigurasi yang memvariasikan unit (64, 32, 16), *dropout* (0,1; 0,3), *recurrent dropout* (0,0; 0,1), dan panjang jendela (30 atau 14 hari) dicari per protokol dengan kriteria *mean absolute percentage error* (MAPE) validasi terendah. Setiap konfigurasi terpilih dilatih dengan tiga *seed* (42, 43, 44) dan prediksi akhirnya adalah rata-rata ketiganya. Akurasi periode uji dilaporkan sebagai MAPE, Persamaan (3), bersama RMSE dan MAE, dengan akurasi didefinisikan sebagai 100% dikurangi MAPE dan sasaran minimal 70%, serta dibandingkan dengan peramal persistensi naif $\hat{y}_{t+1} = y_t$.

$$\text{MAPE} = \frac{100\%}{n}\sum_{t=1}^{n}\left|\frac{y_t - \hat{y}_t}{y_t}\right|\qquad\qquad (3)$$

*Backtesting* membandingkan tiga kelompok strategi eksperimen dan dua pembanding tambahan. Rotasi LSTM murni memindahkan seluruh saldo setiap hari ke protokol dengan prediksi APY esok tertinggi. *Stake and hold* mendiamkan saldo di satu protokol sepanjang periode uji dan disimulasikan untuk masing-masing dari kelima *pool*. Rotasi LSTM berambang memakai prediksi yang sama dengan dua kendali sadar-biaya: interval *rebalancing* $k$ hari dan ambang histeresis $\delta$ dalam poin persentase, sehingga perpindahan hanya terjadi pada hari *rebalancing* dan hanya bila prediksi APY kandidat melebihi prediksi protokol yang sedang dipegang lebih dari $\delta$. Rotasi murni adalah kasus khusus $k = 1$, $\delta = 0$. Dua pembanding adalah basket rata ke lima *pool* dan rotasi naif, yang menerapkan aturan $k$ dan $\delta$ yang sama pada APY aktual kemarin, bukan prediksi; bila rotasi LSTM mengalahkan rotasi naif, keunggulannya berasal dari prediksi, bukan dari gagasan rotasi itu sendiri. Gambar 1 menunjukkan alur keputusan harian strategi berambang.

![Gambar 1. Alur keputusan harian strategi rotasi LSTM berambang](../draft/figures/alur_strategi_rotasi.png)

Parameter $\delta \in \{0; 0,1; 0,25; 0,5; 0,75; 1,0; 1,25; 1,5; 2,0; 3,0\}$ dan $k \in \{1, 2, 3, 5, 7, 14\}$ dipilih berdasarkan ROI tahunan tertinggi pada periode validasi dan dikunci sebelum periode uji. Seri pada nilai maksimum dipecahkan dengan aturan yang ditetapkan di muka, yaitu sel pertama dalam urutan kisi (ambang terendah, lalu interval terendah), dengan alasan ambang yang lebih tinggi menambah pembatasan tanpa manfaat yang terbukti. Setelah dikunci, kisi ambang yang sama dijalankan ulang pada periode uji semata sebagai analisis kepekaan pasca-hoc.

Akrual imbal hasil meniru mekanisme protokol *lending*. Bunga dasar menumpuk otomatis ke token deposito sehingga penarikan selalu mengembalikan pokok beserta bunga berjalan, sedangkan insentif token harus diklaim dan dijual sehingga dikalikan efisiensi panen $\eta = 0{,}99$. APY efektif yang menumbuhkan saldo adalah Persamaan (4), saldo berbunga majemuk harian menurut Persamaan (5), dan seluruh saldo berpindah saat rotasi.

$$\text{APY}_{\text{efektif}} = \text{APY}_{\text{dasar}} + \eta \cdot \text{APY}_{\text{insentif}}\qquad\qquad (4)$$

$$S_{t} = S_{t-1}\left(1 + \frac{\text{APY}_{\text{efektif},t}}{100}\right)^{1/365}\qquad\qquad (5)$$

Biaya transaksi dimodelkan sebagai gas *blockchain*, jumlah tetap per transaksi yang tidak proporsional terhadap nilai yang dipindahkan; satu perpindahan adalah dua transaksi, penarikan dan penyetoran. Biaya utama adalah biaya yang benar-benar dibayar pada hari perpindahan. Untuk setiap hari $t$, seluruh transaksi sukses ke kontrak Aave V3 Pool di Base diambil dari tabel base.transactions di Dune Analytics, biaya tiap transaksi dihitung sebagai gas terpakai dikali harga gas ditambah biaya data *Layer-1* (Base, 2026), lalu dirangkum per hari dalam ETH. Biaya utama memakai mean (rata-rata aritmetika) harian $\bar{f}_t$ pada Persamaan (6), yang dikonversi ke dolar dengan harga ETH hari itu menjadi biaya satu perpindahan $c_t$ pada Persamaan (7). Aave V3 Pool dipakai sebagai proksi untuk kelima protokol karena merupakan kontrak *lending* dengan transaksi terbanyak di Base (median $N_t$ di atas 4.800 per hari), sehingga mean hariannya stabil. Empat skenario pembanding mengelilingi biaya utama: tanpa biaya ($c_t = 0$) sebagai batas atas; persentil ke-10 $Q_{0,10}(f_t)$ dan persentil ke-90 $Q_{0,90}(f_t)$ dari transaksi hari yang sama, yang menggantikan $\bar{f}_t$ pada Persamaan (7) dan mewakili pengguna yang membayar gas murah dan gas mahal; serta biaya tetap $c_t$ = US$0,30 per perpindahan sebagai skenario pesimis yang mewakili lonjakan gas atau jaringan yang lebih mahal. Modal awal US$10.000.

$$\bar{f}_{t} = \frac{1}{N_t}\sum_{i=1}^{N_t} f_{t,i}\qquad\qquad (6)$$

$$c_{t} = 2 \cdot \bar{f}_{t} \cdot P_{\text{ETH},t}\qquad\qquad (7)$$

dengan $f_{t,i}$ biaya transaksi ke-$i$ (ETH) pada hari $t$, $N_t$ jumlah transaksi hari itu, dan $P_{\text{ETH},t}$ harga ETH (US$) hari itu; faktor 2 mewakili satu penarikan dan satu penyetoran.

Kinerja strategi diukur dengan ROI periode uji, yaitu keuntungan selama 183 hari periode uji relatif terhadap modal awal, $(V_{\text{akhir}}/V_{\text{awal}} - 1) \times 100\%$, padanan tahunannya pada Persamaan (8), *Sharpe ratio* tahunan pada Persamaan (9) dengan suku bunga bebas risiko nol (Sharpe, 1994), *maximum drawdown*, dan jumlah perpindahan. Ketahanan diuji terhadap ukuran modal US$100 sampai US$1.000.000 pada tiga kuantil biaya riil $Q_{0,10}$, $\bar{f}_t$, dan $Q_{0,90}$, terhadap efisiensi panen 100% sampai 90%, dan terhadap kisi ambang pada periode uji.

$$\text{ROI}_{\text{tahunan}} = \left[\left(\frac{V_{\text{akhir}}}{V_{\text{awal}}}\right)^{365/H} - 1\right] \times 100\%\qquad\qquad (8)$$

$$\text{Sharpe} = \frac{\bar{r}_d}{\sigma_d}\sqrt{365}\qquad\qquad (9)$$

dengan $V$ nilai portofolio, $H = 183$, serta $\bar{r}_d$ dan $\sigma_d$ rerata dan simpangan baku imbal hasil harian. Implementasi memakai Python 3.12 dengan TensorFlow 2.21 dan scikit-learn 1.9.

## HASIL

Pembentukan sekuens menghasilkan 232 sampai 531 sampel latih per protokol, 122 sampai 153 sampel validasi, dan 183 sampel uji. Tabel 2 melaporkan konfigurasi yang dipilih berdasarkan MAPE validasi untuk setiap protokol beserta metrik periode uji. Akurasi periode uji berkisar dari 82,5% pada Moonwell, deret paling bergejolak, sampai 91,9% pada Aave V3, deret paling stabil, sehingga kelima protokol melampaui sasaran 70%. Peramal persistensi naif tetap sedikit lebih baik pada MAPE untuk setiap protokol, dengan selisih 0,5 sampai 5,7 poin persentase, hasil yang dilaporkan apa adanya dan lazim pada deret sangat persisten yang nilai hari ininya adalah penebak terbaik untuk esok pada sebagian besar hari tenang. Gambar 2 memperlihatkan prediksi mengikuti deret aktual dengan rapat dan tertinggal sekitar satu langkah saat lonjakan, perilaku yang diharapkan dari peramalan titik pada deret hampir *random walk*. Akurasi arah rata-rata 54,3%; kalibrasi ambang keputusan dan fitur lintas protokol diuji untuk menaikkannya dan tidak memberi perbaikan konsisten, sehingga tidak diadopsi.

Tabel 2. Konfigurasi terpilih per protokol dan akurasi periode uji (183 hari) terhadap peramal naif

| Protokol | Unit | Dropout | Jendela (hari) | RMSE | MAE | MAPE (%) | Akurasi (%) | MAPE naif (%) |
|-----------|-----|------|------|------|------|------|------|------|
| Aave V3 | 64 | 0,1 | 30 | 1,316 | 0,360 | 8,08 | 91,9 | 6,02 |
| Morpho | 64 | 0,3 | 30 | 0,525 | 0,442 | 10,57 | 89,4 | 4,83 |
| Compound V3 | 32 | 0,3 | 14 | 0,946 | 0,656 | 16,02 | 84,0 | 15,12 |
| Moonwell | 32 | 0,3 | 30 | 2,491 | 1,023 | 17,50 | 82,5 | 14,28 |
| Fluid | 32 | 0,3 | 30 | 1,911 | 0,683 | 9,68 | 90,3 | 9,21 |

![Gambar 2. APY aktual dan prediksi LSTM pada periode uji untuk kelima protokol](../draft/figures/hasil_aktual_vs_prediksi.png)

Tabel 3 memuat kisi validasi yang dipakai memilih parameter strategi, dengan ROI tahunan dan, dalam kurung, jumlah perpindahan selama 122 hari validasi (2 September sampai 31 Desember 2025) ketika prediksi kelima *pool* tersedia. Pada biaya riil sekitar satu sen per perpindahan seluruh kisi berada di rentang 6,89% sampai 7,48%; biaya tidak membedakan sel, ketepatan waktulah yang membedakan. Rotasi harian tanpa ambang berpindah 30 kali untuk 7,39%, dataran 7,48% dicapai delapan sel yang semuanya melakukan satu perpindahan yang sama, dan mulai 2,0 poin persentase strategi tidak pernah berpindah dan menghasilkan 7,34% milik protokol awal. Pemecah seri yang ditetapkan di muka memilih δ = 0,5 poin persentase dan k = 14 hari, yang kemudian dikunci.

Dua kolom terakhir Tabel 3 menjalankan ulang ambang yang sama pada periode uji dengan k = 1, interval rotasi murni, dan k = 14, interval yang dikunci, sebagai pemeriksaan pasca-hoc yang tidak dipakai untuk memilih parameter. Pada k = 14 periode uji memperlihatkan dataran yang sama dengan validasi: ambang 0,5 sampai 0,75 poin persentase memberi 5,33% dengan dua perpindahan, menurunkan ambang ke nol menambah perpindahan tanpa menambah hasil (5,23%), dan menaikkannya ke 1,0 sampai 2,0 menunda kembalinya ke Moonwell sehingga hasil turun ke 5,14%, di bawah *hold* Fluid. Pada k = 1 setiap ambang dari 0,1 sampai 1,0 poin persentase mengalahkan rotasi murni (5,46% sampai 5,59% terhadap 5,44%) sambil memangkas perpindahan dari 34 menjadi 6 sampai 24, sehingga pada frekuensi pengecekan yang sama rotasi murni adalah varian terlemah dari versi-versi tersaringnya sendiri. Hasil konfigurasi terkunci yang lebih rendah berasal dari interval 14 harinya, yang tidak dapat dibedakan dari pengecekan harian oleh kisi validasi yang datar, bukan dari ambangnya.

Tabel 3. ROI tahunan (%) dengan jumlah perpindahan dalam kurung, biaya mean harian $\bar{f}_t$: kisi validasi untuk pemilihan (k = 1 sampai 14 hari) dan hasil periode uji pasca-hoc pada k = 1 dan k = 14

| δ (pp) | k = 1 | k = 2 | k = 3 | k = 5 | k = 7 | k = 14 | Uji, k = 1 | Uji, k = 14 |
|---|---|---|---|---|---|---|---|---|
| 0,00 | 7,39 (30) | 7,38 (16) | 7,34 (16) | 7,30 (7) | 7,35 (8) | 7,26 (4) | 5,44 (34) | 5,23 (6) |
| 0,10 | 7,38 (24) | 7,37 (12) | 7,30 (14) | 7,30 (7) | 7,35 (8) | 6,89 (2) | 5,46 (24) | 5,31 (4) |
| 0,25 | 7,42 (15) | 7,38 (8) | 7,36 (8) | 7,30 (7) | 7,39 (4) | 7,39 (2) | 5,49 (17) | 5,31 (4) |
| 0,50 | 7,38 (12) | 7,39 (6) | 7,39 (6) | 7,27 (6) | 7,45 (4) | **7,48** (1) | 5,50 (11) | **5,33** (2) |
| 0,75 | 7,42 (8) | 7,40 (6) | 7,37 (4) | 7,30 (6) | 7,35 (4) | 7,48 (1) | 5,58 (7) | 5,33 (2) |
| 1,00 | 7,42 (4) | 7,42 (4) | 7,34 (0) | 7,36 (4) | 7,48 (1) | 7,48 (1) | 5,59 (6) | 5,14 (2) |
| 1,25 | 7,38 (4) | 7,38 (4) | 7,34 (0) | 7,39 (3) | 7,48 (1) | 7,48 (1) | 5,37 (8) | 5,14 (2) |
| 1,50 | 7,39 (3) | 7,34 (3) | 7,34 (0) | 7,39 (3) | 7,48 (1) | 7,48 (1) | 5,32 (7) | 5,14 (2) |
| 2,00 | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) | 5,18 (6) | 5,14 (2) |
| 3,00 | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) | 7,34 (0) | 5,26 (4) | 4,88 (0) |

Biaya riil satu perpindahan di Base selama periode uji diperlihatkan pada Gambar 3. Pada hari biasa satu perpindahan menelan sekitar US$0,004 pada $Q_{0,10}$, US$0,01 pada mean $\bar{f}_t$, dan US$0,015 pada $Q_{0,90}$; mediannya sepanjang periode US$0,008. Mean harian berkisar dari US$0,0038 sampai US$0,26 per perpindahan, selisih 68 kali; hari termahal adalah 5 Februari 2026, ketika lonjakan gas menaikkan mean harian $\bar{f}_t$ menjadi US$0,26 dan persentil ke-90 menjadi US$0,83, satu-satunya jenis hari ketika asumsi tetap US$0,30 tersentuh. Skenario tetap karena itu berada 20 sampai 40 kali di atas biaya riil yang lazim.

![Gambar 3. Biaya riil satu perpindahan (dua transaksi ke Aave V3 Pool) per hari pada periode uji pada tiga kuantil, dibandingkan skenario tetap US$0,30 (skala logaritmik)](../draft/figures/hasil_biaya_harian.png)

Tabel 4 melaporkan kinerja periode uji seluruh strategi pada biaya utama. Kedua strategi LSTM menempati peringkat pertama dan kedua. Rotasi LSTM murni menghasilkan 2,691% dalam 183 hari, 5,44% tahunan, dengan 34 perpindahan yang total biayanya US$0,93; rotasi berambang menghasilkan 2,640% (5,33% tahunan) dengan dua perpindahan seharga US$0,03. Keduanya melampaui strategi pasif terbaik, *hold* Fluid (2,606%, 5,26%), dan pembanding pasif yang adil secara *ex ante*, basket rata (4,28%), dengan selisih lebar. Rotasi naif dengan aturan dan biaya identik mencapai 5,05%, sehingga keunggulan 0,28 poin rotasi LSTM berambang atasnya sepenuhnya berasal dari kualitas prediksi. *Maximum drawdown* nol untuk semua strategi dan *Sharpe ratio* seragam tinggi karena imbal hasil *lending stablecoin* positif hampir setiap hari, sehingga Sharpe di sini mengukur kehalusan pertumbuhan, bukan profitabilitas.

Tabel 4. Kinerja periode uji seluruh strategi (183 hari, US$10.000, biaya mean harian $\bar{f}_t$; rotasi berambang dan naif memakai δ = 0,5 pp dan k = 14 hari, rotasi murni δ = 0 dan k = 1)

| Strategi | ROI periode uji (%) | ROI tahunan (%) | Sharpe (tahunan) | Max drawdown (%) | Jumlah pindah |
|----------------|--------|--------|-------|-------|------|
| Rotasi LSTM murni | **2,691** | **5,44** | 39,2 | 0,0 | 34 |
| Rotasi LSTM berambang | 2,640 | 5,33 | 38,3 | 0,0 | 2 |
| Hold Fluid | 2,606 | 5,26 | 38,6 | 0,0 | 0 |
| Rotasi naif | 2,500 | 5,05 | 63,8 | 0,0 | 4 |
| Hold Moonwell | 2,417 | 4,88 | 36,6 | 0,0 | 0 |
| Basket rata | 2,124 | 4,28 | 89,9 | 0,0 | 0 |
| Hold Morpho | 2,093 | 4,22 | 147,2 | 0,0 | 0 |
| Hold Compound V3 | 1,874 | 3,77 | 67,8 | 0,0 | 0 |
| Hold Aave V3 | 1,634 | 3,29 | 59,0 | 0,0 | 0 |

Gambar 4 menampilkan kurva ekuitas dan Gambar 5 alokasi harian kedua strategi LSTM. Rotasi murni berpindah 34 kali, menumpuk pada Februari ketika kelima prediksi berdekatan dan peringkatnya berganti hampir setiap hari, lalu bolak-balik antara Moonwell dan Fluid. Strategi berambang memegang Moonwell sejak Januari, pindah ke Fluid pada 27 Maret ketika prediksi menunjukkan pergeseran keunggulan, dan kembali ke Moonwell pada 22 Mei. Strategi berambang berada di *pool* dengan APY riil tertinggi pada 51,9% hari dan rotasi murni pada 54,6%, keduanya jauh di atas peluang acak 20% untuk lima pilihan.

![Gambar 4. Kurva ekuitas seluruh strategi pada periode uji, modal awal US$10.000](../draft/figures/hasil_kurva_ekuitas.png)

![Gambar 5. Alokasi harian rotasi LSTM murni dan rotasi LSTM berambang pada periode uji](../draft/figures/hasil_alokasi_harian.png)

Tabel 5 mengulang ROI tahunan pada lima skenario biaya beserta total biaya yang dibayar. Strategi yang tidak pernah berpindah tidak terpengaruh. Rotasi berambang juga hampir tidak terpengaruh, tetap di 5,32% sampai 5,34% dan di atas semua strategi pasif pada semua skenario. Rotasi murni paling peka: 5,46% tanpa biaya, 5,45% sampai 5,42% pada tiga skenario biaya riil karena 34 perpindahannya hanya menelan US$0,15 sampai US$1,93, tetapi 5,25%, di bawah *hold* Fluid, pada skenario tetap US$0,30 ketika perpindahan yang sama menelan US$10,20.

Tabel 5. ROI tahunan (%) pada lima skenario biaya per perpindahan $c_t$ di periode uji dan total biaya yang dibayar (US$); $\bar{f}_t$ = mean harian (biaya utama, Persamaan 6), $Q_{0,10}$ dan $Q_{0,90}$ = persentil ke-10 dan ke-90 biaya transaksi harian

| Strategi | Pindah | $c_t = 0$ | $Q_{0,10}$ | $\bar{f}_t$ (mean) | $Q_{0,90}$ | $c_t$ = US$0,30 | Total biaya, $\bar{f}_t$ | Total biaya, US$0,30 |
|--------------|--------|------|------|------|------|-------|-------|-------|
| Rotasi LSTM murni | 34 | **5,46** | **5,45** | **5,44** | **5,42** | 5,25 | 0,93 | 10,20 |
| Rotasi LSTM berambang | 2 | 5,34 | 5,34 | 5,33 | 5,33 | **5,32** | 0,03 | 0,60 |
| Hold Fluid | 0 | 5,26 | 5,26 | 5,26 | 5,26 | 5,26 | 0 | 0 |
| Rotasi naif | 4 | 5,05 | 5,05 | 5,05 | 5,05 | 5,03 | 0,10 | 1,20 |
| Hold Moonwell | 0 | 4,88 | 4,88 | 4,88 | 4,88 | 4,88 | 0 | 0 |
| Basket rata | 0 | 4,28 | 4,28 | 4,28 | 4,28 | 4,28 | 0 | 0 |

Tabel 6 dan Gambar 6 menunjukkan kepekaan terhadap modal pada kuantil biaya riil harian. Karena gas adalah jumlah dolar tetap per transaksi, dampak relatifnya menyusut seiring modal membesar. Rotasi berambang, dengan dua perpindahan, tetap di 5,26% sampai 5,34% pada semua sel. Rotasi murni, dengan 34 perpindahan, peka: pada modal US$100 total biayanya pada mean harian (US$0,93) hampir 1% modal sehingga ROI tahunannya turun ke 3,53% (1,47% pada $Q_{0,90}$); pada US$1.000 menghasilkan 5,26%, setara *hold* Fluid dan di bawah versi berambang (5,33%); mulai US$10.000 rotasi murni unggul (5,44%) dan mencapai 5,46% pada US$100.000 ke atas. Titik silang kedua varian dengan demikian berada di antara modal US$1.000 dan US$10.000. Pada efisiensi panen 100% sampai 90%, kedua strategi LSTM tetap di atas *hold* Fluid, dan selisih strategi berambang terhadap Fluid melebar dari 0,07 menjadi 0,10 poin karena Fluid memiliki porsi insentif terbesar (27% dari APY-nya) dan paling terdampak pemanenan yang boros.

Tabel 6. ROI tahunan (%) terhadap modal pada kuantil biaya riil harian, rotasi LSTM berambang / murni (jumlah pindah tetap 2 / 34)

| Modal | $Q_{0,10}$ | $\bar{f}_t$ (mean) | $Q_{0,90}$ |
|---|---|---|---|
| US$100 | 5,32 / 5,15 | 5,27 / 3,53 | 5,26 / 1,47 |
| US$1.000 | 5,33 / 5,43 | 5,33 / 5,26 | 5,33 / 5,06 |
| US$10.000 | 5,34 / 5,45 | 5,33 / 5,44 | 5,33 / 5,42 |
| US$100.000 | 5,34 / 5,46 | 5,34 / 5,46 | 5,34 / 5,45 |
| US$1.000.000 | 5,34 / 5,46 | 5,34 / 5,46 | 5,34 / 5,46 |

![Gambar 6. ROI tahunan rotasi LSTM berambang dan murni terhadap modal pada biaya mean harian; garis kecil menunjukkan rentang hasil antara biaya $Q_{0,10}$ dan $Q_{0,90}$](../draft/figures/hasil_sens_modal.png)

## PEMBAHASAN

Temuan utama adalah realokasi berbasis prediksi antar protokol *lending* mengalahkan seluruh strategi pasif satu protokol selama enam bulan setelah biaya transaksi yang realistis, dan kedua varian LSTM sama-sama mencapainya. Hal ini sejalan dengan bukti selisih suku bunga lintas protokol yang bertahan lama (Gudgeon, Werner, et al., 2020) dan menunjukkan bahwa imbal hasil itu dapat direalisasikan secara ekonomis pada jaringan *Layer-2*, kondisi yang tidak terpenuhi di jaringan utama Ethereum dengan gas yang berlipat-lipat lebih tinggi (Gangwal et al., 2023). Temuan ini juga membalik kesimpulan Jaquart et al. (2021) untuk konteks ini: biaya transaksi yang menghapus laba strategi Bitcoin jangka pendek di bursa, di Base pada 2026 hanya sekitar satu sen per perpindahan, sehingga 34 perpindahan dalam enam bulan menelan kurang dari satu dolar.

Sumber keunggulan dapat dipisahkan lewat pembandingnya. Terhadap rotasi naif, yang menerapkan aturan dan biaya yang sama pada imbal hasil kemarin, keunggulan 0,28 poin berasal dari prediksi: model tidak terpancing lonjakan sesaat yang cepat kembali ke rerata, berpindah dua kali dan bukan empat kali, dan menghindari perpindahan salah arah. Karena rotasi naif mencerminkan rancangan reaktif agregator imbal hasil di industri (Cousaert et al., 2022), prakiraan yang dipelajari adalah perbaikan nyata atas sekadar mengikuti imbal hasil terbaik saat ini. Terhadap strategi pasif, keunggulan berasal dari kemampuan menangkap pergeseran rezim antar protokol, yang terlihat pada perpindahan tepat waktu dari Moonwell ke Fluid pada 27 Maret dan kembali pada 22 Mei.

Peran ambang histeresis perlu dibaca dalam konteks biaya. Antara dua varian LSTM yang diuji, varian berambang menyaring 32 perpindahan yang keunggulan prediksinya lebih kecil dari galat model; pada biaya riil Base penyaringan itu mengorbankan 0,11 poin ROI tahunan, sedangkan pada biaya tetap US$0,30 ia menyelamatkan 0,07 poin dan menjaga strategi di atas *hold* Fluid, dan pada modal US$100 ia mempertahankan 5,27% ketika rotasi murni turun ke 3,53%.

Penelitian ini karena itu menetapkan rotasi LSTM berambang dengan δ = 0,5 poin persentase dan k = 14 hari sebagai strategi final, dan mempertahankan rotasi murni hanya sebagai pembanding, dengan lima alasan dari hasil penelitian. Pertama, keunggulan rotasi murni tipis dan tidak stabil: 0,051 poin persentase ROI periode uji, sekitar US$5 pada modal US$10.000 selama enam bulan, dan pada periode validasi urutannya terbalik (7,39% untuk rotasi murni terhadap 7,48%). Kedua, pada frekuensi harian yang sama setiap ambang dari 0,1 sampai 1,0 poin persentase mengalahkan rotasi murni di periode uji (Tabel 3), sehingga keunggulan rotasi murni berasal dari pengecekan harian, bukan dari mengikuti setiap prediksi. Ketiga, risiko penurunannya tidak simetris: pada lima skenario biaya dan modal US$100 sampai US$1.000.000 rotasi berambang tetap di 5,26% sampai 5,34%, sedangkan rotasi murni berkisar 1,47% sampai 5,46%. Keempat, rotasi murni sering bertindak atas selisih yang tidak dapat dibedakan model: pada 45% hari uji selisih dua prediksi tertinggi di bawah 0,5 poin persentase, masih di dalam *mean absolute error* 0,36 sampai 1,02 poin (Tabel 2), dan akurasi arah hanya 54%. Kelima, biaya bergejolak dan lebih mungkin naik daripada turun. Pada modal US$10.000 rotasi murni hanya unggul selama satu perpindahan berbiaya di bawah sekitar US$0,18, kira-kira tujuh kali rata-rata biaya yang dibayarnya di periode uji (US$0,027), dan satu hari lonjakan saja sudah melampaui batas itu. *Blockchain* yang menandatangani transaksi dengan kurva eliptik diperkirakan bermigrasi ke tanda tangan pasca-kuantum yang terstandar (Seck & Roux-Langlois, 2025); tanda tangan lattice terstandar terkecil, ML-DSA-44, berukuran 2.420 *byte* (National Institute of Standards and Technology, 2024), puluhan kali lebih besar daripada tanda tangan kurva eliptik saat ini, dan di Base biaya data L1 dikenakan menurut panjang *byte* setiap transaksi (Base, 2026). Strategi 34 perpindahan menanggung eksposur tujuh belas kali strategi 2 perpindahan terhadap pergeseran itu, sedangkan strategi berambang hampir tidak kehilangan apa pun bila biaya tetap rendah. Parameternya juga dipilih *ex ante* di validasi, sehingga hasilnya adalah hasil yang dapat diperoleh investor sejak awal; varian pengecekan harian dengan ambang memang lebih tinggi di periode uji, tetapi tidak dapat dipilih dari validasi dan ditinggalkan untuk penelitian lanjutan.

Temuan kedua adalah ketidaksejajaran antara galat prediksi dan nilai ekonomis. Baseline naif memiliki MAPE lebih rendah pada kelima protokol, tetapi rotasi yang dibangun di atasnya kalah 0,28 poin dari rotasi LSTM. Ketepatan pada hari tenang, yang mendominasi MAPE, kurang penting bagi pemilihan protokol dibandingkan kemampuan mengenali perubahan yang menyusun ulang peringkat protokol, dan LSTM lebih baik pada aspek kedua meski sedikit kalah pada aspek pertama. Ketidaksejajaran serupa muncul pada Priadinata et al. (2025), ketika MAPE harga yang rendah berdampingan dengan akurasi arah mendekati peluang acak. Implikasi metodologisnya, model peramalan yang ditujukan untuk alokasi harus selalu dievaluasi dengan *backtesting*, bukan hanya dengan metrik galat.

Beberapa keterbatasan membatasi hasil ini. Periode uji mencakup 183 hari dan satu rezim pasar, sehingga hasil setahun ke depan, termasuk perilaku saat tekanan ekstrem seperti episode yang dianalisis Heimbach et al. (2023), belum diketahui; ketidakpastian inilah alasan utama memilih konfigurasi dengan rentang hasil tersempit. Selisih strategi berambang terhadap *hold* terbaik tipis dan bergantung pada pemecah seri di dataran validasi, tiga dari delapan sel yang seri berakhir sedikit di bawah Fluid, meskipun selisih terhadap pembanding *ex ante* bertahan di seluruh dataran. Biaya riil diwakili transaksi ke satu kontrak, Aave V3 Pool; biaya *withdraw* dan *supply* keempat protokol lain dapat berbeda puluhan persen tetapi tetap pada orde sen yang sama. Terakhir, simulasi mengasumsikan tanpa *market impact*, wajar untuk modal ritel tetapi tidak untuk deposito institusional pada *pool* kecil seperti Compound V3 di Base.

## KESIMPULAN

Penelitian ini menanyakan apakah prediksi LSTM atas imbal hasil *lending* esok hari dapat diubah menjadi strategi rotasi yang mengalahkan strategi diam setelah biaya transaksi riil. Model LSTM per protokol yang dilatih pada perubahan imbal hasil esok hari dari lima *pool* USDC di Base mencapai akurasi 82,5% sampai 91,9% pada periode uji 183 hari, di atas sasaran 70% untuk setiap protokol, meskipun peramal persistensi naif mempertahankan galat yang sedikit lebih rendah. Pada biaya per perpindahan yang dihitung dari biaya harian nyata ke kontrak Aave V3 Pool, rotasi LSTM murni menghasilkan 5,44% tahunan dengan 34 perpindahan dan rotasi berambang 5,33% dengan dua perpindahan, keduanya di atas *hold* satu protokol terbaik (5,26%), rotasi naif (5,05%), dan basket rata (4,28%), dan keduanya tetap unggul pada tiga kuantil biaya riil dengan modal US$10.000; pada sensitivitas modal hanya rotasi berambang yang selalu unggul, sedangkan rotasi murni turun ke atau di bawah *hold* terbaik pada modal US$1.000 atau lebih kecil. Kontribusinya adalah rantai bukti ujung-ke-ujung dari prediksi ke alokasi ke laba bersih dengan data biaya *on-chain*, yang menunjukkan bahwa prakiraan yang dipelajari memperbaiki aturan reaktif agregator imbal hasil, bahwa metrik galat saja akan memilih model yang salah, dan bahwa ambang histeresis adalah pengaman sadar-biaya yang nilainya bergantung pada rasio gas terhadap modal. Strategi final adalah rotasi LSTM berambang dengan δ = 0,5 poin persentase dan k = 14 hari: keunggulan rotasi murni tipis, terbalik pada validasi, hilang terhadap rotasi berambang pada frekuensi yang sama, dan akan makin menyusut bila tanda tangan pasca-kuantum menaikkan biaya transaksi, sedangkan rotasi berambang tetap di atas *hold* terbaik pada setiap skenario biaya dan modal. Penelitian lanjutan sebaiknya memperpanjang jendela uji ke beberapa rezim pasar, memilih interval *rebalancing* pada periode validasi yang lebih panjang mengingat hasil pasca-hoc pengecekan harian dengan ambang yang menjanjikan, menambah fitur *utilization* dan aliran dana *on-chain*, mencakup jenis protokol lain seperti *automated market maker*, dan menerapkan aturan ini sebagai kontrak pintar di Base untuk memvalidasi asumsi biaya, pemanenan, dan *market impact* di kondisi produksi.

## UCAPAN TERIMA KASIH

Artikel ini merupakan bagian dari tugas akhir penulis pertama di Fakultas Teknologi Informasi, Universitas Kristen Duta Wacana. Penelitian ini tidak menerima pendanaan eksternal.

## DAFTAR PUSTAKA

Bartoletti, M., Chiang, J. H., & Lluch-Lafuente, A. (2021). SoK: Lending pools in decentralized finance. In *Financial Cryptography and Data Security. FC 2021 International Workshops* (pp. 553–578). Springer. https://doi.org/10.1007/978-3-662-63958-0_40

Base. (2026). *Base documentation: Fees*. Retrieved July 4, 2026, from https://docs.base.org/chain/fees

Cousaert, S., Xu, J., & Matsui, T. (2022). SoK: Yield aggregators in DeFi. *2022 IEEE International Conference on Blockchain and Cryptocurrency (ICBC)*, 1–14. https://doi.org/10.1109/ICBC54727.2022.9805523

DefiLlama. (2026). *DefiLlama API documentation: Yields & APY endpoints*. Retrieved July 4, 2026, from https://api-docs.defillama.com/

Fischer, T., & Krauss, C. (2018). Deep learning with long short-term memory networks for financial market predictions. *European Journal of Operational Research, 270*(2), 654–669. https://doi.org/10.1016/j.ejor.2017.11.054

Gangwal, A., Gangavalli, H. R., & Thirupathi, A. (2023). A survey of Layer-two blockchain protocols. *Journal of Network and Computer Applications, 209*, 103539. https://doi.org/10.1016/j.jnca.2022.103539

Gudgeon, L., Werner, S., Perez, D., & Knottenbelt, W. J. (2020). DeFi protocols for loanable funds: Interest rates, liquidity and market efficiency. *Proceedings of the 2nd ACM Conference on Advances in Financial Technologies (AFT '20)*, 92–112. https://doi.org/10.1145/3419614.3423254

Heimbach, L., Schertenleib, E., & Wattenhofer, R. (2023). DeFi lending during the Merge. *5th Conference on Advances in Financial Technologies (AFT 2023), Leibniz International Proceedings in Informatics, 282*, 9:1–9:25. https://doi.org/10.4230/LIPIcs.AFT.2023.9

Hewamalage, H., Bergmeir, C., & Bandara, K. (2021). Recurrent neural networks for time series forecasting: Current status and future directions. *International Journal of Forecasting, 37*(1), 388–427. https://doi.org/10.1016/j.ijforecast.2020.06.008

Hochreiter, S., & Schmidhuber, J. (1997). Long short-term memory. *Neural Computation, 9*(8), 1735–1780. https://doi.org/10.1162/neco.1997.9.8.1735

Jaquart, P., Dann, D., & Weinhardt, C. (2021). Short-term bitcoin market prediction via machine learning. *The Journal of Finance and Data Science, 7*, 45–66. https://doi.org/10.1016/j.jfds.2021.03.001

Jia, H., You, J., Luo, Y., Liu, J., & Sun, S. (2026). Towards event-aware forecasting in DeFi: Insights from on-chain automated market maker protocols. *arXiv preprint* arXiv:2604.20374.

Lim, B., & Zohren, S. (2021). Time-series forecasting with deep learning: A survey. *Philosophical Transactions of the Royal Society A, 379*(2194), 20200209. https://doi.org/10.1098/rsta.2020.0209

Makarov, I., & Schoar, A. (2022). Cryptocurrencies and decentralized finance (DeFi). *Brookings Papers on Economic Activity, 2022*(1), 141–215. https://doi.org/10.1353/eca.2022.0014

National Institute of Standards and Technology. (2024). *Module-lattice-based digital signature standard* (Federal Information Processing Standards Publication 204). U.S. Department of Commerce. https://doi.org/10.6028/NIST.FIPS.204

Priadinata, I. P. B., Sudipa, I. G. I., Meinarni, N. P. S., Radhitya, I. M. L., & Supartha, I. K. D. G. (2025). Comparative analysis of LSTM, GRU, and Bi-LSTM deep learning models for time series cryptocurrency price forecasting. *Sinkron: Jurnal dan Penelitian Teknik Informatika, 9*(3), 1024–1035. https://doi.org/10.33395/sinkron.v9i3.14795

Schär, F. (2021). Decentralized finance: On blockchain- and smart contract-based financial markets. *Federal Reserve Bank of St. Louis Review, 103*(2), 153–174. https://doi.org/10.20955/r.103.153-74

Seabe, P. L., Moutsinga, C. R. B., & Pindza, E. (2023). Forecasting cryptocurrency prices using LSTM, GRU, and bi-directional LSTM: A deep learning approach. *Fractal and Fractional, 7*(2), 203. https://doi.org/10.3390/fractalfract7020203

Seck, M., & Roux-Langlois, A. (2025). Towards post-quantum Bitcoin blockchain using Dilithium signature. *IACR Communications in Cryptology, 2*(3). https://doi.org/10.62056/ak5wom2hd

Sharpe, W. F. (1994). The Sharpe ratio. *The Journal of Portfolio Management, 21*(1), 49–58. https://doi.org/10.3905/jpm.1994.409501

Thibault, L. T., Sarry, T., & Hafid, A. S. (2022). Blockchain scaling using rollups: A comprehensive survey. *IEEE Access, 10*, 93039–93054. https://doi.org/10.1109/ACCESS.2022.3200051

Werner, S. M., Perez, D., Gudgeon, L., Klages-Mundt, A., Harz, D., & Knottenbelt, W. J. (2022). SoK: Decentralized finance (DeFi). *Proceedings of the 4th ACM Conference on Advances in Financial Technologies (AFT '22)*, 30–46. https://doi.org/10.1145/3558535.3559780

Zhang, Z., Dai, H.-N., Zhou, J., Mondal, S. K., García, M. M., & Wang, H. (2021). Forecasting cryptocurrency price using convolutional neural networks with weighted and attentive memory channels. *Expert Systems with Applications, 183*, 115378. https://doi.org/10.1016/j.eswa.2021.115378
