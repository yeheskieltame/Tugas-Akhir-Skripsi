---
title: "Analisis Rotasi Imbal Hasil Lending USDC Antar Protokol Berbasis LSTM di Blockchain Base"
---

**Yeheskiel Yunus Tame^1)\*^, Yuan Lukito^2)^, Nugroho Agus Haryono^3)^**

^1,2,3)^ Informatika, Fakultas Teknologi Informasi, Universitas Kristen Duta Wacana, Yogyakarta, Indonesia

^1)^ yeheskiel.yunus\@ti.ukdw.ac.id, ^2)^ yuanlukito\@ti.ukdw.ac.id, ^3)^ nugroho\@staff.ukdw.ac.id

**Submitted** : xxxxx | **Accepted** : xxxx | **Published** : xxxxx

**Abstrak:** Protokol *lending* pada *decentralized finance* membayar imbal hasil yang berubah setiap hari mengikuti *utilization rate*, sehingga *pool* dengan *annual percentage yield* tertinggi terus berganti, sementara perangkat *yield farming* di industri memindahkan dana secara reaktif. Penelitian ini mengevaluasi apakah peramalan imbal hasil esok hari dengan *Long Short-Term Memory* dapat menggerakkan strategi rotasi yang mengungguli strategi diam setelah biaya transaksi riil di jaringan *blockchain Layer-2*. Riwayat harian imbal hasil dan *total value locked* lima *pool lending stablecoin* dikumpulkan dari *data aggregator* publik, satu model per *pool* dipilih melalui *grid search*, dan hasil peramalannya menggerakkan rotasi harian murni serta rotasi berambang yang parameternya dipilih pada data validasi. Evaluasi memakai metrik galat regresi untuk peramalan dan *backtesting* 183 hari yang mengukur imbal hasil, *Sharpe ratio*, dan jumlah perpindahan dengan biaya per perpindahan dari biaya *on-chain* nyata. Hasil menunjukkan akurasi prediksi 82,5% sampai 91,9%, dan kedua strategi berbasis peramalan mengalahkan semua strategi pasif: rotasi murni menghasilkan 5,44% tahunan dengan 34 perpindahan dan rotasi berambang 5,33% dengan dua perpindahan, dibandingkan 5,26% untuk *hold* terbaik dan 5,05% untuk rotasi naif. Namun, keunggulan rotasi murni tipis dan terbalik pada validasi, sehingga konfigurasi berambang ditetapkan sebagai strategi final. Penelitian ini terbatas pada periode uji 183 hari dan satu *smart contract* proksi biaya. Kontribusinya adalah mengaitkan peramalan imbal hasil dengan laba bersih berbiaya *on-chain*, dan penelitian lanjutan disarankan memakai periode uji lebih panjang serta fitur *utilization on-chain*.

**Kata kunci:** Backtesting; Blockchain; Peramalan; Stablecoin; Yield

## PENDAHULUAN

*Decentralized finance* (DeFi) menggantikan perantara keuangan dengan *smart contract*, dan protokol *lending* adalah *primitive* terbesarnya menurut *Total Value Locked* (TVL) [@auer2024; @werner2022]. Penyedia dana yang menyetorkan *stablecoin* seperti USDC ke Aave, Compound, atau Morpho menerima *annual percentage yield* (APY) yang ditetapkan protokol secara algoritmis dari *utilization rate* pada *liquidity pool*-nya [@gudgeon2020; @saengchote2023]. Karena *utilization rate* bergerak mengikuti permintaan pinjaman, APY setiap *pool* berubah setiap hari, dan protokol yang membayar paling tinggi ikut berganti. Sepanjang 618 hari jendela bersama kelima *pool* yang diteliti, tidak ada satu protokol pun yang unggul lebih dari 41% hari, dan investor yang selalu berada di *pool* terbaik hari itu akan memperoleh 8,35%, 1,16 poin persentase di atas pilihan statis terbaik.

Selisih itulah peluang *yield farming*, tetapi perangkat yang mengejarnya di industri bersifat reaktif. *Yield aggregator* seperti Yearn memindahkan dana ke *pool* yang imbal hasilnya tertinggi saat ini, mengikuti aturan dan bukan prakiraan [@cousaert2022]. Penelitian pasar kripto sebelumnya menunjukkan *machine learning* mampu menangkap struktur yang dapat diprediksi, tetapi laba strategi yang dibangun di atasnya sering habis oleh biaya transaksi [@jaquart2021]. Keuntungan rotasi berbasis prediksi karena itu bergantung pada dua hal sekaligus: kualitas prediksi dan biaya untuk bertindak atasnya.

Penelitian yang menerapkan jaringan *Long Short-Term Memory* (LSTM) pada mata uang kripto meramalkan harga token, misalnya Bitcoin, Ethereum, Litecoin, dan Binance Coin [@kim2022; @seabe2023; @priadinata2025], bukan imbal hasil protokol. Imbal hasil *lending* berbeda dari harga dalam dua hal yang menguntungkan. Deretnya jauh lebih persisten sehingga level satu hari ke depan lebih mudah diikuti, dan dibayarkan pada *stablecoin* sehingga rotasi antar dua *pool* USDC tidak melibatkan *swap* aset dan *slippage*, hanya *gas* satu penarikan dan satu penyetoran. Di jaringan *Layer-2* Base, satu perpindahan pada hari biasa berbiaya sekitar satu sen dolar (Gambar 3), kondisi yang memungkinkan prakiraan bertahan dari biaya eksekusinya sendiri.

Beberapa penelitian berkaitan dengan masalah ini. Gudgeon et al. [-@gudgeon2020] menunjukkan pada Compound, Aave, dan dYdX bahwa suku bunga *lending* mengikuti aturan berbasis *utilization rate*, bahwa suku bunga pinjamannya saling memengaruhi, dan bahwa pasarnya relatif tidak efisien; Heimbach, Schertenleib, dan Wattenhofer [-@heimbach2023] mendapati suku bunga pinjaman di Aave dan Compound melonjak hingga dua orde besaran di sekitar peristiwa Merge Ethereum; dan Makarov dan Schoar [-@makarov2022] mencatat bahwa rente masih terakumulasi di beberapa *layer* DeFi. Dari sisi peramalan, Priadinata et al. [-@priadinata2025] melaporkan di jurnal ini MAPE harga harian terbaik 1,08% sampai 1,18% untuk GRU dan Bi-LSTM pada tiga mata uang kripto, tetapi akurasi terbaiknya dalam mengklasifikasikan pergerakan harga harian ke dalam lima kelas hanya 50% sampai 55%. Jia, You, Luo, Liu, dan Sun [-@jia2026] membangun *dataset* peristiwa *on-chain* yang mencakup Uniswap V3, Aave, Morpho, dan Pendle, dan menunjukkan bahwa model *temporal point process* dapat meramalkan waktu peristiwa pada Pendle dan Uniswap V3. Tidak satu pun penelitian tersebut mengubah prediksi imbal hasil menjadi keputusan alokasi dan mengukur laba bersihnya.

Celah yang diisi di sini adalah belum adanya evaluasi *end-to-end* yang meramalkan APY *lending* lintas protokol, mengubah prakiraan menjadi keputusan alokasi, dan mengukur laba bersihnya terhadap alternatif pasif dengan biaya transaksi dari data *on-chain*. Kontribusi penelitian ini adalah model LSTM per protokol untuk lima *pool* USDC di Base, aturan rotasi sadar-biaya yang ambang dan interval *rebalancing*-nya dipilih pada data validasi, dan *backtesting* 183 hari terhadap strategi pasif dan naif pada lima skenario biaya yang dibangun dari biaya harian nyata *smart contract* Aave V3 Pool. Pertanyaan penelitiannya: apakah prediksi LSTM mencapai akurasi minimal 70% di setiap protokol, dan apakah rotasi di atasnya mengungguli strategi pasif terbaik setelah biaya.

## TINJAUAN PUSTAKA

Gudgeon et al. [-@gudgeon2020] mengelompokkan model suku bunga protokol *lending* DeFi menjadi model linear, non-linear, dan *kinked*, dengan suku bunga pinjaman sebagai fungsi *utilization rate*. Saengchote [-@saengchote2023] menuliskan suku bunga pinjaman Compound sebagai fungsi linear *kinked* dari *utilization rate*, yaitu pinjaman beredar dibagi simpanan beredar ditambah cadangan, dan suku bunga simpanannya sebagai suku bunga pinjaman dikali *utilization rate* dan dikali satu dikurangi *reserve factor*. Karena *utilization rate* naik ketika dana yang dipinjam bertambah, imbal hasil penyedia dana berubah mengikuti permintaan pinjaman, dan variasi harian inilah yang coba diantisipasi model peramalan dalam penelitian ini.

Jaringan LSTM memperluas *recurrent neural network* dengan *memory cell* yang *multiplicative gate unit*-nya belajar membuka dan menutup akses ke *constant error flow*, sehingga jaringan dapat menjembatani *time lag* yang panjang [@hochreiter1997]. LSTM dan variannya kemudian menjadi jenis RNN yang dominan [@chen2024] dan diterapkan, antara lain, pada peramalan deret waktu keuangan [@mienye2024]. Hewamalage, Ackermann, dan Bergmeir [-@hewamalage2023] mencatat bahwa *naive forecast* adalah pembanding yang sederhana tetapi kompetitif, yang tanpanya kualitas model yang lebih kompleks tidak dapat dinilai secara bermakna, serta merupakan peramalan terbaik secara teoretis untuk *random walk*; mereka juga menguraikan evaluasi dengan *fixed origin* dan bergulir (*rolling origin*).

*Rollup Layer-2* mengeksekusi transaksi di luar *mainnet* Ethereum dan menerbitkannya dalam *batch* terkompresi sehingga biayanya lebih rendah [@gangwal2023], diperkirakan sepuluh kali lipat pada Optimism dan Arbitrum [@thibault2022]. Di Base, setiap transaksi terdiri atas dua biaya, yaitu *L2 execution fee* dan *L1 security fee*, dan biaya L1 adalah estimasi biaya untuk menerbitkan transaksi di *Layer-1* [@base2026]. Kedua biaya itu tidak bergantung pada jumlah dana yang dipindahkan, sehingga biaya yang sama lebih berat bagi modal kecil. Kinerja yang disesuaikan risiko diukur dengan *Sharpe ratio*, yang dalam bentuk historisnya didefinisikan Sharpe [-@sharpe1994] sebagai rata-rata selisih imbal hasil per satuan variabilitas historis selisih imbal hasil tersebut.

## METODE

Penelitian ini terdiri atas dua tahap: satu model prediksi dibangun per protokol, lalu prediksinya menggerakkan strategi rotasi yang diuji dengan *backtesting*. Semua keputusan pemodelan hanya memakai data latih dan validasi, dan periode uji disentuh sekali, sesuai praktik evaluasi kronologis deret waktu [@hewamalage2023].

**Deskripsi Data**

Objek penelitian adalah lima *pool lending* USDC di Base (*chain ID* 8453): Aave V3, Morpho Blue melalui *vault* Gauntlet USDC Prime, Compound V3, Moonwell, dan Fluid. Riwayat harian diunduh sekali dari API DefiLlama [-@defillama2026] pada 4 Juli 2026 dan disimpan lokal, bersama harga harian ETH dan BTC, TVL jaringan Base, dan kapitalisasi *stablecoin* Base. Setiap berkas *pool* memiliki lima kolom: tanggal, APY total (apy), bunga dasar dari peminjam (apyBase), insentif token (apyReward), dan *total value locked* dalam dolar AS (tvlUsd). *Pool* Moonwell adalah deret terpanjang, dengan 971 catatan harian dari 15 September 2023 sampai 3 Juli 2026. Catatan pertamanya menunjukkan APY total 6,60%, terdiri atas bunga dasar 1,87% dan insentif token 4,73%, dengan TVL US\$0,94 juta, dan catatan terakhirnya 4,37%, terdiri atas bunga dasar 3,99% dan insentif 0,38%, dengan TVL US\$2,37 juta. Keempat *pool* lain memiliki struktur yang sama.

**Pembersihan Data**

Setiap deret diselaraskan ke kalender harian penuh; celah diinterpolasi linear paling banyak tujuh hari berturut-turut, sehingga celah yang lebih panjang hanya terisi pada tujuh hari pertamanya dan sisanya dibiarkan kosong serta dikeluarkan dari pembentukan sekuens (10 hari pada Moonwell). Khusus pelatihan, lonjakan APY dipangkas pada persentil ke-99,5 setiap protokol; *backtesting* memakai APY mentah karena itulah yang diterima penyedia dana. Setelah pembersihan, deret dimulai pada 15 September 2023 untuk Moonwell (1.013 hari), 10 Maret 2024 untuk Aave V3 (846 hari), 27 Maret 2024 untuk Compound V3 (830 hari), 18 Juni 2024 untuk Morpho (746 hari), dan 15 Oktober 2024 untuk Fluid (627 hari). Rerata APY tertinggi ada pada Moonwell (7,44%, simpangan baku 4,24 poin persentase, maksimum 28,70%) dan Fluid (7,13%, 2,97 poin, 23,26%), disusul Compound V3 (5,98%, 2,91 poin, 17,51%), Morpho (5,72%, 2,71 poin, 18,28%), dan Aave V3 (4,91%, 2,66 poin, 20,10%). Likuiditasnya lebih beragam: rerata TVL US\$2,5 juta pada Compound V3, US\$6,8 juta pada Moonwell, US\$16,4 juta pada Fluid, US\$40,0 juta pada Aave V3, dan US\$102,1 juta pada Morpho.

**Rekayasa Fitur dan Target**

Untuk setiap protokol dihitung sepuluh fitur masukan dari informasi yang tersedia sampai hari keputusan: APY terkini, *lag* satu dan tujuh hari, *moving average* tujuh dan tiga puluh hari, volatilitas tujuh hari, momentum satu hari, logaritma basis 10 dari TVL, perubahan relatif TVL tujuh hari, dan imbal hasil ETH tujuh hari sebagai konteks pasar. Target bukan level APY melainkan perubahannya satu hari ke depan, Persamaan (1), karena level sangat persisten dan tidak stasioner sedangkan perubahannya mendekati stasioner. Saat evaluasi, prediksi perubahan dijumlahkan dengan level terkini, Persamaan (2), sehingga semua metrik akurasi dihitung pada APY.

$$\Delta y_{t+1} = y_{t+1} - y_{t}\qquad\qquad (1)$$

$$\hat{y}_{t+1} = y_{t} + \widehat{\Delta y}_{t+1}\qquad\qquad (2)$$

dengan $y_t$ APY pada hari ke-$t$ dan $\widehat{\Delta y}_{t+1}$ keluaran model.

**Pembagian Data dan Normalisasi**

Data dibagi berdasarkan tanggal kalender agar periode uji identik untuk semua protokol, prasyarat simulasi rotasi yang adil: latih sampai 31 Juli 2025, validasi 1 Agustus sampai 31 Desember 2025, dan uji 1 Januari sampai 3 Juli 2026, dengan prediksi hari berikutnya mencakup 183 hari dari 2 Januari sampai 3 Juli. Fitur dan target distandardisasi dengan rerata dan simpangan baku data latih saja. Masukan dibentuk sebagai *sliding window* sepanjang $L$ hari berturut-turut, dan *window* yang melompati celah data dibuang.

**Model LSTM dan Pencarian Hyperparameter**

Satu LSTM dilatih per protokol karena kelima deret berbeda nyata dalam level, volatilitas, dan porsi insentif. Arsitekturnya satu *layer* LSTM [@hochreiter1997] dengan 16 sampai 64 unit, satu *dropout layer*, dan satu *output neuron* linear. Pelatihan memakai *Huber loss*, yang kuadratik untuk galat kecil dan linear untuk galat besar sehingga lonjakan APY tidak mendominasi, *optimizer* Adam dengan *learning rate* awal 5×10^-4^, pemangkasan laju separuh ketika *loss* validasi mandek delapan *epoch*, *early stopping* dengan kesabaran 25 yang mengembalikan bobot terbaik, ukuran *batch* 32, dan maksimum 300 *epoch*. *Grid* delapan konfigurasi yang memvariasikan unit (64, 32, 16), *dropout* (0,1; 0,3), *recurrent dropout* (0,0; 0,1), dan panjang *window* (30 atau 14 hari) dicari per protokol dengan melatih satu model per konfigurasi (*seed* 42) dan memilih *mean absolute percentage error* (MAPE) validasi terendah. Konfigurasi terpilih kemudian dilatih ulang dengan tiga *seed* (42, 43, 44) dan prediksi akhirnya adalah rata-rata ketiganya.

**Evaluasi Prediksi**

Akurasi periode uji dilaporkan sebagai MAPE, Persamaan (3), bersama RMSE dan MAE, dengan akurasi didefinisikan sebagai 100% dikurangi MAPE dan sasaran minimal 70%, serta dibandingkan dengan peramal persistensi naif $\hat{y}_{t+1} = y_t$.

$$\text{MAPE} = \frac{100\%}{n}\sum_{t=1}^{n}\left|\frac{y_t - \hat{y}_t}{y_t}\right|\qquad\qquad (3)$$

**Strategi Rotasi**

*Backtesting* membandingkan tiga kelompok strategi eksperimen dan dua pembanding tambahan. Rotasi LSTM murni memindahkan seluruh saldo setiap hari ke protokol dengan prediksi APY esok tertinggi. *Stake and hold* mendiamkan saldo di satu protokol sepanjang periode uji dan disimulasikan untuk masing-masing dari kelima *pool*. Rotasi LSTM berambang memakai prediksi yang sama dengan dua kendali sadar-biaya: interval *rebalancing* $k$ hari dan ambang histeresis $\delta$ dalam poin persentase, sehingga perpindahan hanya terjadi pada hari *rebalancing* dan hanya bila prediksi APY kandidat melebihi prediksi protokol yang sedang dipegang lebih dari $\delta$. Rotasi murni adalah kasus khusus $k = 1$, $\delta = 0$. Dua pembanding adalah basket rata ke lima *pool* dan rotasi naif, yang menerapkan aturan $k$ dan $\delta$ yang sama pada APY aktual kemarin, bukan prediksi; bila rotasi LSTM mengalahkan rotasi naif, keunggulannya berasal dari prediksi, bukan dari gagasan rotasi itu sendiri. Gambar 1 menunjukkan alur keputusan harian strategi berambang.

![Gambar 1. Alur keputusan harian strategi rotasi LSTM berambang](../draft/figures/alur_strategi_rotasi.png)

**Pemilihan Parameter Strategi**

Parameter $\delta \in \{0; 0,1; 0,25; 0,5; 0,75; 1,0; 1,25; 1,5; 2,0; 3,0\}$ dan $k \in \{1, 2, 3, 5, 7, 14\}$ dipilih berdasarkan ROI tahunan tertinggi pada periode validasi dan dikunci sebelum periode uji. Seri pada nilai maksimum dipecahkan dengan aturan yang ditetapkan di muka, yaitu sel pertama dalam urutan *grid* (ambang terendah, lalu interval terendah), dengan alasan ambang yang lebih tinggi menambah pembatasan tanpa manfaat yang terbukti. Setelah dikunci, *grid* ambang yang sama dijalankan ulang pada periode uji semata sebagai analisis kepekaan pasca-hoc.

**Akrual Imbal Hasil**

Akrual imbal hasil meniru mekanisme protokol *lending*. Bunga dasar menumpuk otomatis ke *deposit token* sehingga penarikan selalu mengembalikan pokok beserta bunga berjalan, sedangkan insentif token harus diklaim dan dijual sehingga dikalikan efisiensi *harvest* $\eta = 0{,}99$. APY efektif yang menumbuhkan saldo adalah Persamaan (4), saldo berbunga majemuk harian menurut Persamaan (5), dan seluruh saldo berpindah saat rotasi.

$$\text{APY}_{\text{efektif}} = \text{APY}_{\text{dasar}} + \eta \cdot \text{APY}_{\text{insentif}}\qquad\qquad (4)$$

$$S_{t} = S_{t-1}\left(1 + \frac{\text{APY}_{\text{efektif},t}}{100}\right)^{1/365}\qquad\qquad (5)$$

**Biaya Transaksi**

Biaya transaksi dimodelkan sebagai *gas blockchain*, jumlah tetap per transaksi yang tidak proporsional terhadap nilai yang dipindahkan; satu perpindahan adalah dua transaksi, penarikan dan penyetoran. Biaya utama adalah biaya yang benar-benar dibayar pada hari perpindahan. Untuk setiap hari $t$, seluruh transaksi sukses ke *smart contract* Aave V3 Pool di Base diambil dari tabel base.transactions di Dune Analytics [-@dune2026], penyedia data yang juga dipakai untuk mendokumentasikan estimasi biaya transaksi Ethereum [@ante2024]; biaya tiap transaksi dihitung sebagai *gas* terpakai dikali harga *gas* ditambah biaya data *Layer-1* [@base2026], lalu dirangkum per hari dalam ETH. Biaya utama memakai mean (rata-rata aritmetika) harian $\bar{f}_t$ pada Persamaan (6), yang dikonversi ke dolar dengan harga ETH hari itu menjadi biaya satu perpindahan $c_t$ pada Persamaan (7). Aave V3 Pool dipakai sebagai proksi untuk kelima protokol karena merupakan *smart contract lending* dengan transaksi terbanyak di Base (median $N_t$ di atas 4.800 per hari), sehingga mean hariannya stabil. Empat skenario pembanding mengelilingi biaya utama: tanpa biaya ($c_t = 0$) sebagai batas atas; persentil ke-10 $Q_{0,10}(f_t)$ dan persentil ke-90 $Q_{0,90}(f_t)$ dari transaksi hari yang sama, yang menggantikan $\bar{f}_t$ pada Persamaan (7) dan mewakili pengguna yang membayar *gas* murah dan *gas* mahal; serta biaya tetap $c_t$ = US\$0,30 per perpindahan sebagai skenario pesimis yang mewakili lonjakan *gas* atau jaringan yang lebih mahal. Modal awal US\$10.000.

$$\bar{f}_{t} = \frac{1}{N_t}\sum_{i=1}^{N_t} f_{t,i}\qquad\qquad (6)$$

$$c_{t} = 2 \cdot \bar{f}_{t} \cdot P_{\text{ETH},t}\qquad\qquad (7)$$

dengan $f_{t,i}$ biaya transaksi ke-$i$ (ETH) pada hari $t$, $N_t$ jumlah transaksi hari itu, dan $P_{\text{ETH},t}$ harga ETH (US\$) hari itu; faktor 2 mewakili satu penarikan dan satu penyetoran.

**Metrik Kinerja**

Kinerja strategi diukur dengan ROI periode uji, yaitu keuntungan selama 183 hari periode uji relatif terhadap modal awal, $(V_{\text{akhir}}/V_{\text{awal}} - 1) \times 100\%$, padanan tahunannya pada Persamaan (8), *Sharpe ratio* tahunan pada Persamaan (9) dengan suku bunga bebas risiko nol [@sharpe1994], *maximum drawdown*, dan jumlah perpindahan. Ketahanan diuji terhadap ukuran modal US\$100 sampai US\$1.000.000 pada tiga tingkat biaya riil $Q_{0,10}$, $\bar{f}_t$, dan $Q_{0,90}$, terhadap efisiensi *harvest* 100% sampai 90%, dan terhadap *grid* ambang pada periode uji.

$$\text{ROI}_{\text{tahunan}} = \left[\left(\frac{V_{\text{akhir}}}{V_{\text{awal}}}\right)^{365/H} - 1\right] \times 100\%\qquad\qquad (8)$$

$$\text{Sharpe} = \frac{\bar{r}_d}{\sigma_d}\sqrt{365}\qquad\qquad (9)$$

dengan $V$ nilai portofolio, $H = 183$, serta $\bar{r}_d$ dan $\sigma_d$ rerata dan simpangan baku imbal hasil harian. Implementasi memakai Python 3.12 dengan TensorFlow 2.21 dan scikit-learn 1.9.

## HASIL

**Pencarian Hyperparameter LSTM**

Pembentukan sekuens menghasilkan 232 sampai 531 sampel latih per protokol, 122 sampai 153 sampel validasi, dan 183 sampel uji. Tabel 1 merekap MAPE validasi kedelapan konfigurasi untuk setiap protokol, dengan konfigurasi terpilih tiap protokol dicetak tebal dan bergaris bawah. Deret lebih *noisy* ber-TVL kecil (Compound V3, Moonwell, Fluid) memilih 32 unit dengan regularisasi lebih kuat, Compound V3 memilih *window* pendek 14 hari sesuai lonjakannya yang cepat kembali ke rerata, dan jaringan 16 unit tidak pernah terpilih.

Tabel 1. MAPE validasi (%) setiap konfigurasi *grid search* per protokol (satu model per konfigurasi, *seed* 42); konfigurasi terpilih dicetak tebal dan bergaris bawah

| Konfig. | Unit | Dropout | Rec. dropout | Jendela (hari) | Aave V3 | Morpho | Compound V3 | Moonwell | Fluid |
|------|----|-----|-----|-----|-----|-----|-------|------|-----|
| 1 | 64 | 0,1 | 0,0 | 30 | **[3,749]{.underline}** | 4,654 | 19,771 | 18,615 | 7,643 |
| 2 | 64 | 0,3 | 0,1 | 30 | 4,125 | **[3,899]{.underline}** | 18,925 | 16,995 | 7,350 |
| 3 | 32 | 0,1 | 0,0 | 30 | 4,839 | 6,001 | 19,662 | 16,680 | 4,942 |
| 4 | 32 | 0,3 | 0,1 | 30 | 4,635 | 5,721 | 18,081 | **[16,355]{.underline}** | **[4,854]{.underline}** |
| 5 | 16 | 0,3 | 0,1 | 30 | 8,081 | 15,849 | 19,457 | 16,936 | 6,967 |
| 6 | 64 | 0,1 | 0,0 | 14 | 3,925 | 5,346 | 18,504 | 20,385 | 7,020 |
| 7 | 32 | 0,3 | 0,1 | 14 | 4,937 | 5,858 | **[17,644]{.underline}** | 18,770 | 4,986 |
| 8 | 16 | 0,3 | 0,1 | 14 | 5,834 | 14,530 | 18,467 | 19,197 | 6,009 |

**Kinerja Prediksi**

Tabel 2 melaporkan metrik periode uji konfigurasi terpilih, masing-masing dilatih sebagai ensemble tiga *seed*. Akurasi periode uji berkisar dari 82,5% pada Moonwell, deret paling bergejolak, sampai 91,9% pada Aave V3, deret paling stabil, sehingga kelima protokol melampaui sasaran 70%. Peramal persistensi naif tetap sedikit lebih baik pada MAPE untuk setiap protokol, dengan selisih 0,5 sampai 5,7 poin persentase, sesuai harapan pada deret yang sangat persisten. Gambar 2 memperlihatkan prediksi mengikuti deret aktual dengan rapat dan mengalami *lag* sekitar satu hari saat lonjakan, perilaku yang diharapkan dari *point forecast* pada deret hampir *random walk*. Akurasi arah rata-rata 54,3%; kalibrasi ambang dan fitur lintas protokol tidak memperbaikinya secara konsisten.

Tabel 2. Akurasi periode uji (183 hari) konfigurasi terpilih terhadap *naive forecast*

| Protokol | Konfigurasi | RMSE | MAE | MAPE (%) | Akurasi (%) | MAPE *naive* (%) | Akurasi *naive* (%) |
|-------|-----|----|----|----|-----|-----|-----|
| Aave V3 | 1 | 1,316 | 0,360 | 8,08 | **91,9** | 6,02 | 94,0 |
| Morpho | 2 | 0,525 | 0,442 | 10,57 | 89,4 | 4,83 | 95,2 |
| Compound V3 | 7 | 0,946 | 0,656 | 16,02 | 84,0 | 15,12 | 84,9 |
| Moonwell | 4 | 2,491 | 1,023 | 17,50 | 82,5 | 14,28 | 85,7 |
| Fluid | 4 | 1,911 | 0,683 | 9,68 | 90,3 | 9,21 | 90,8 |

![Gambar 2. APY aktual dan prediksi LSTM pada periode uji untuk kelima protokol](../draft/figures/hasil_aktual_vs_prediksi.png)

**Pemilihan Parameter Strategi dan Eksplorasi Ambang**

Tabel 3 memuat *grid* validasi untuk memilih parameter strategi selama 122 hari validasi (2 September 2025 sampai 1 Januari 2026) ketika prediksi kelima *pool* tersedia. Dengan biaya riil sekitar satu sen per perpindahan, seluruh *grid* berada di 6,89% sampai 7,48%: biaya tidak membedakan sel, ketepatan waktulah yang membedakan. Rotasi harian tanpa ambang berpindah 30 kali untuk 7,39%, *plateau* 7,48% dicapai delapan sel dengan satu perpindahan yang sama, dan mulai 2,0 poin persentase strategi tak pernah berpindah sehingga menghasilkan 7,34% milik protokol awal. *Tie-breaker* yang ditetapkan *ex ante* memilih δ = 0,5 poin persentase dan k = 14 hari, lalu dikunci.

Dua kolom terakhir Tabel 3 menguji ambang yang sama pada periode uji dengan k = 1 (rotasi murni) dan k = 14 (interval terkunci) sebagai pemeriksaan pasca-hoc, bukan pemilihan parameter. Pada k = 14 periode uji menunjukkan *plateau* yang sama seperti validasi: ambang 0,5 sampai 0,75 poin persentase memberi 5,33% dengan dua perpindahan, ambang nol menambah perpindahan tanpa menambah hasil (5,23%), dan ambang 1,0 sampai 2,0 menunda kembalinya ke Moonwell sehingga hasil turun ke 5,14%, di bawah *hold* Fluid. Pada k = 1 setiap ambang 0,1 sampai 1,0 poin persentase mengalahkan rotasi murni (5,46% sampai 5,59% terhadap 5,44%) sambil memangkas perpindahan dari 34 menjadi 6 sampai 24, sehingga pada frekuensi yang sama rotasi murni adalah varian terlemah dari versi tersaringnya. Hasil konfigurasi terkunci yang lebih rendah berasal dari interval 14 hari, yang tak terbedakan dari pengecekan harian pada *grid* validasi yang datar, bukan dari ambangnya.

Tabel 3. ROI tahunan (%) dan jumlah perpindahan, biaya mean harian $\bar{f}_t$: *grid* validasi untuk pemilihan (k = 1 sampai 14 hari) dan hasil periode uji pasca-hoc pada k = 1 dan k = 14

| δ (pp) | k = 1 | k = 2 | k = 3 | k = 5 | k = 7 | k = 14 | Uji, k = 1 | Uji, k = 14 |
|---|---|---|---|---|---|---|---|---|
| **ROI tahunan (%)** | | | | | | | | |
| 0,00 | 7,39 | 7,38 | 7,34 | 7,30 | 7,35 | 7,26 | 5,44 | 5,23 |
| 0,10 | 7,38 | 7,37 | 7,30 | 7,30 | 7,35 | 6,89 | 5,46 | 5,31 |
| 0,25 | 7,42 | 7,38 | 7,36 | 7,30 | 7,39 | 7,39 | 5,49 | 5,31 |
| 0,50 | 7,38 | 7,39 | 7,39 | 7,27 | 7,45 | **7,48** | 5,50 | **5,33** |
| 0,75 | 7,42 | 7,40 | 7,37 | 7,30 | 7,35 | 7,48 | 5,58 | 5,33 |
| 1,00 | 7,42 | 7,42 | 7,34 | 7,36 | 7,48 | 7,48 | 5,59 | 5,14 |
| 1,25 | 7,38 | 7,38 | 7,34 | 7,39 | 7,48 | 7,48 | 5,37 | 5,14 |
| 1,50 | 7,39 | 7,34 | 7,34 | 7,39 | 7,48 | 7,48 | 5,32 | 5,14 |
| 2,00 | 7,34 | 7,34 | 7,34 | 7,34 | 7,34 | 7,34 | 5,18 | 5,14 |
| 3,00 | 7,34 | 7,34 | 7,34 | 7,34 | 7,34 | 7,34 | 5,26 | 4,88 |
| **Jumlah perpindahan** | | | | | | | | |
| 0,00 | 30 | 16 | 16 | 7 | 8 | 4 | 34 | 6 |
| 0,10 | 24 | 12 | 14 | 7 | 8 | 2 | 24 | 4 |
| 0,25 | 15 | 8 | 8 | 7 | 4 | 2 | 17 | 4 |
| 0,50 | 12 | 6 | 6 | 6 | 4 | 1 | 11 | 2 |
| 0,75 | 8 | 6 | 4 | 6 | 4 | 1 | 7 | 2 |
| 1,00 | 4 | 4 | 0 | 4 | 1 | 1 | 6 | 2 |
| 1,25 | 4 | 4 | 0 | 3 | 1 | 1 | 8 | 2 |
| 1,50 | 3 | 3 | 0 | 3 | 1 | 1 | 7 | 2 |
| 2,00 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 2 |
| 3,00 | 0 | 0 | 0 | 0 | 0 | 0 | 4 | 0 |

**Biaya Transaksi di Base**

Gambar 3 memperlihatkan biaya riil satu perpindahan di Base selama periode uji. Pada hari biasa biayanya sekitar US\$0,004 pada $Q_{0,10}$, US\$0,01 pada mean $\bar{f}_t$, dan US\$0,015 pada $Q_{0,90}$, dengan median US\$0,008. Mean harian berkisar US\$0,0038 sampai US\$0,26, selisih 68 kali; puncaknya 5 Februari 2026, ketika lonjakan *gas* menaikkan persentil ke-90 menjadi US\$0,83, satu-satunya jenis hari ketika asumsi tetap US\$0,30 tersentuh.

![Gambar 3. Biaya riil satu perpindahan (dua transaksi ke Aave V3 Pool) per hari pada periode uji pada tiga tingkat biaya, dibandingkan skenario tetap US\$0,30 (skala logaritmik)](../draft/figures/hasil_biaya_harian.png)

**Kinerja Strategi**

Tabel 4 melaporkan kinerja periode uji seluruh strategi pada biaya utama. Kedua strategi LSTM menempati peringkat pertama dan kedua. Rotasi LSTM murni menghasilkan 2,691% dalam 183 hari, 5,44% tahunan, dengan 34 perpindahan yang total biayanya US\$0,93; rotasi berambang menghasilkan 2,640% (5,33% tahunan) dengan dua perpindahan seharga US\$0,03. Keduanya melampaui strategi pasif terbaik, *hold* Fluid (2,606%, 5,26%), dan pembanding pasif yang adil secara *ex ante*, basket rata (4,28%), dengan selisih lebar. Rotasi naif dengan aturan dan biaya identik mencapai 5,05%, sehingga keunggulan 0,28 poin rotasi LSTM berambang atasnya sepenuhnya berasal dari kualitas prediksi. *Maximum drawdown* nol dan *Sharpe ratio* seragam tinggi karena imbal hasil *lending stablecoin* positif hampir setiap hari.

Tabel 4. Kinerja periode uji seluruh strategi (183 hari, US\$10.000, biaya mean harian $\bar{f}_t$; rotasi berambang dan naif memakai δ = 0,5 pp dan k = 14 hari, rotasi murni δ = 0 dan k = 1)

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

Gambar 4 menampilkan *equity curve* dan Gambar 5 alokasi harian kedua strategi LSTM. Rotasi murni berpindah 34 kali, menumpuk pada Februari ketika kelima prediksi berdekatan dan peringkatnya berganti hampir setiap hari, lalu bolak-balik antara Moonwell dan Fluid. Strategi berambang memegang Moonwell sejak Januari, pindah ke Fluid pada 27 Maret ketika prediksi menunjukkan pergeseran keunggulan, dan kembali ke Moonwell pada 22 Mei. Strategi berambang berada di *pool* dengan APY riil tertinggi pada 51,9% hari dan rotasi murni pada 54,6%, keduanya jauh di atas peluang acak 20% untuk lima pilihan.

![Gambar 4. *Equity curve* seluruh strategi pada periode uji, modal awal US\$10.000](../draft/figures/hasil_kurva_ekuitas.png)

![Gambar 5. Alokasi harian rotasi LSTM murni dan rotasi LSTM berambang pada periode uji](../draft/figures/hasil_alokasi_harian.png)

**Skenario Biaya**

Tabel 5 mengulang ROI tahunan pada lima skenario biaya beserta total biaya yang dibayar. Strategi yang tidak pernah berpindah tidak terpengaruh. Rotasi berambang juga hampir tidak terpengaruh, tetap di 5,32% sampai 5,34% dan di atas semua strategi pasif pada semua skenario. Rotasi murni paling peka: 5,46% tanpa biaya, 5,45% sampai 5,42% pada tiga skenario biaya riil karena 34 perpindahannya hanya menelan US\$0,15 sampai US\$1,93, tetapi 5,25%, di bawah *hold* Fluid, pada skenario tetap US\$0,30 ketika perpindahan yang sama menelan US\$10,20.

Tabel 5. ROI tahunan (%) pada lima skenario biaya per perpindahan $c_t$ di periode uji dan total biaya yang dibayar (US\$); $\bar{f}_t$ = mean harian (biaya utama, Persamaan 6), $Q_{0,10}$ dan $Q_{0,90}$ = persentil ke-10 dan ke-90 biaya transaksi harian

| Strategi | Pindah | $c_t = 0$ | $Q_{0,10}$ | $\bar{f}_t$ (mean) | $Q_{0,90}$ | $c_t$ = US\$0,30 | Total biaya, $\bar{f}_t$ | Total biaya, US\$0,30 |
|--------------|--------|------|------|------|------|-------|-------|-------|
| Rotasi LSTM murni | 34 | **5,46** | **5,45** | **5,44** | **5,42** | 5,25 | 0,93 | 10,20 |
| Rotasi LSTM berambang | 2 | 5,34 | 5,34 | 5,33 | 5,33 | **5,32** | 0,03 | 0,60 |
| Hold Fluid | 0 | 5,26 | 5,26 | 5,26 | 5,26 | 5,26 | 0 | 0 |
| Rotasi naif | 4 | 5,05 | 5,05 | 5,05 | 5,05 | 5,03 | 0,10 | 1,20 |
| Hold Moonwell | 0 | 4,88 | 4,88 | 4,88 | 4,88 | 4,88 | 0 | 0 |
| Basket rata | 0 | 4,28 | 4,28 | 4,28 | 4,28 | 4,28 | 0 | 0 |

**Sensitivitas Modal**

Tabel 6 menunjukkan kepekaan terhadap modal pada tingkat biaya riil harian. Karena *gas* adalah jumlah dolar tetap per transaksi, dampak relatifnya menyusut seiring modal membesar. Rotasi berambang, dengan dua perpindahan, tetap di 5,26% sampai 5,34% pada semua sel. Rotasi murni, dengan 34 perpindahan, peka: pada modal US\$100 total biayanya pada mean harian (US\$0,93) hampir 1% modal sehingga ROI tahunannya turun ke 3,53% (1,47% pada $Q_{0,90}$); pada US\$1.000 menghasilkan 5,26%, setara *hold* Fluid dan di bawah versi berambang (5,33%); mulai US\$10.000 rotasi murni unggul (5,44%) dan mencapai 5,46% pada US\$100.000 ke atas. Titik silang kedua varian dengan demikian berada di antara modal US\$1.000 dan US\$10.000. Pada efisiensi *harvest* 100% sampai 90%, kedua strategi LSTM tetap di atas *hold* Fluid, dan selisih strategi berambang terhadap Fluid melebar dari 0,07 menjadi 0,10 poin karena Fluid memiliki porsi insentif terbesar (27% dari APY-nya) dan paling terdampak efisiensi *harvest* yang rendah.

Tabel 6. ROI tahunan (%) terhadap modal pada tingkat biaya riil harian untuk rotasi LSTM berambang (2 perpindahan) dan rotasi LSTM murni (34 perpindahan)

| Modal | Berambang, $Q_{0,10}$ | Berambang, $\bar{f}_t$ | Berambang, $Q_{0,90}$ | Murni, $Q_{0,10}$ | Murni, $\bar{f}_t$ | Murni, $Q_{0,90}$ |
|---|---|---|---|---|---|---|
| US\$100 | 5,32 | 5,27 | 5,26 | 5,15 | 3,53 | 1,47 |
| US\$1.000 | 5,33 | 5,33 | 5,33 | 5,43 | 5,26 | 5,06 |
| US\$10.000 | 5,34 | 5,33 | 5,33 | 5,45 | 5,44 | 5,42 |
| US\$100.000 | 5,34 | 5,34 | 5,34 | 5,46 | 5,46 | 5,45 |
| US\$1.000.000 | 5,34 | 5,34 | 5,34 | 5,46 | 5,46 | 5,46 |


## PEMBAHASAN

Temuan utama adalah realokasi berbasis prediksi antar protokol *lending* mengalahkan seluruh strategi pasif satu protokol selama enam bulan setelah biaya transaksi yang realistis, dan kedua varian LSTM sama-sama mencapainya. Hal ini sejalan dengan temuan bahwa pasar *lending* DeFi relatif tidak efisien [@gudgeon2020] dan menunjukkan bahwa imbal hasil itu dapat direalisasikan secara ekonomis pada *rollup Layer-2*, yang biayanya diperkirakan sekitar sepuluh kali lebih rendah daripada *mainnet* Ethereum [@thibault2022]. Temuan ini juga membalik kesimpulan Jaquart et al. [-@jaquart2021]: biaya yang menghapus laba strategi Bitcoin di bursa, di Base hanya sekitar satu sen per perpindahan.

Terhadap rotasi naif, yang mencerminkan rancangan reaktif *yield aggregator* [@cousaert2022], keunggulan 0,28 poin berasal dari prediksi: model tidak terpancing lonjakan sesaat, berpindah dua kali dan bukan empat kali, dan menghindari perpindahan salah arah. Terhadap strategi pasif, keunggulan berasal dari tertangkapnya pergeseran rezim antar protokol, terlihat pada perpindahan tepat waktu dari Moonwell ke Fluid pada 27 Maret dan kembali pada 22 Mei.

Peran ambang histeresis perlu dibaca dalam konteks biaya. Antara dua varian LSTM yang diuji, varian berambang menyaring 32 perpindahan yang keunggulan prediksinya lebih kecil dari galat model; pada biaya riil Base penyaringan itu mengorbankan 0,11 poin ROI tahunan, sedangkan pada biaya tetap US\$0,30 ia menyelamatkan 0,07 poin dan menjaga strategi di atas *hold* Fluid, dan pada modal US\$100 ia mempertahankan 5,27% ketika rotasi murni turun ke 3,53%.

Penelitian ini karena itu menetapkan rotasi LSTM berambang dengan δ = 0,5 poin persentase dan k = 14 hari sebagai strategi final, dan mempertahankan rotasi murni hanya sebagai pembanding, dengan lima alasan dari hasil penelitian. Pertama, keunggulan rotasi murni tipis dan tidak stabil: 0,051 poin persentase ROI periode uji, sekitar US\$5 pada modal US\$10.000 selama enam bulan, dan pada periode validasi urutannya terbalik (7,39% untuk rotasi murni terhadap 7,48%). Kedua, pada frekuensi harian yang sama setiap ambang dari 0,1 sampai 1,0 poin persentase mengalahkan rotasi murni di periode uji (Tabel 3), sehingga keunggulan rotasi murni berasal dari pengecekan harian, bukan dari mengikuti setiap prediksi. Ketiga, risiko penurunannya tidak simetris: pada lima skenario biaya dan modal US\$100 sampai US\$1.000.000 rotasi berambang tetap di 5,26% sampai 5,34%, sedangkan rotasi murni berkisar 1,47% sampai 5,46%. Keempat, rotasi murni sering bertindak atas selisih yang tidak dapat dibedakan model: pada 45% hari uji selisih dua prediksi tertinggi di bawah 0,5 poin persentase, masih di dalam *mean absolute error* 0,36 sampai 1,02 poin (Tabel 2), dan akurasi arah hanya 54%. Kelima, biaya bergejolak dan lebih mungkin naik daripada turun. Pada modal US\$10.000 rotasi murni hanya unggul selama satu perpindahan berbiaya di bawah sekitar US\$0,18, kira-kira tujuh kali rata-rata biaya yang dibayarnya di periode uji (US\$0,027), dan satu hari lonjakan saja sudah melampaui batas itu. ECDSA, skema *signature* Bitcoin dan banyak mata uang kripto lain, tidak aman terhadap komputer kuantum, dan penggantiannya dengan ML-DSA berbasis *lattice*, yang *key* dan *signature*-nya besar, sudah dianalisis [@seck2025]; varian terkecilnya, ML-DSA-44, dengan *signature* 2.420 *byte* [@nist2024], dan Base menghitung biaya L1 dari *byte* setiap transaksi yang diserialisasi [@base2026]. Strategi 34 perpindahan menanggung eksposur tujuh belas kali strategi 2 perpindahan terhadap pergeseran itu, sedangkan strategi berambang hampir tidak kehilangan apa pun bila biaya tetap rendah. Parameternya juga dipilih *ex ante* di validasi, sehingga hasilnya adalah hasil yang dapat diperoleh investor sejak awal; varian pengecekan harian dengan ambang memang lebih tinggi di periode uji, tetapi tidak dapat dipilih dari validasi dan ditinggalkan untuk penelitian lanjutan.

Temuan kedua adalah ketidaksejajaran antara galat prediksi dan nilai ekonomis: baseline naif memiliki MAPE lebih rendah pada kelima protokol, tetapi rotasi yang dibangun di atasnya kalah 0,28 poin dari rotasi LSTM, karena ketepatan pada hari tenang, yang mendominasi MAPE, kurang penting bagi pemilihan protokol dibandingkan kemampuan mengenali perubahan yang menyusun ulang peringkat protokol. Kesenjangan serupa muncul pada Priadinata et al. [-@priadinata2025]: MAPE harga harian sekitar 1%, tetapi akurasi klasifikasi pergerakan harga lima kelas paling tinggi 55%, sehingga model peramalan untuk alokasi perlu dievaluasi dengan *backtesting*, bukan hanya dengan metrik galat.

Beberapa keterbatasan membatasi hasil ini. Periode uji mencakup 183 hari dan satu rezim pasar, sehingga hasil setahun ke depan, termasuk perilaku saat tekanan ekstrem seperti episode yang dianalisis Heimbach et al. [-@heimbach2023], belum diketahui; ketidakpastian inilah alasan utama memilih konfigurasi dengan rentang hasil tersempit. Selisih strategi berambang terhadap *hold* terbaik tipis dan bergantung pada *tie-breaker* di *plateau* validasi, tiga dari delapan sel yang seri berakhir sedikit di bawah Fluid, meskipun selisih terhadap pembanding *ex ante* bertahan di seluruh *plateau*. Pilihan konfigurasi juga peka terhadap inisialisasi: bila setiap konfigurasi dinilai dengan ensemble tiga *seed* alih-alih satu model, konfigurasi terpilih untuk Aave V3, Morpho, dan Fluid akan berbeda. Terakhir, biaya riil diwakili satu *smart contract*, Aave V3 Pool, dan simulasi mengasumsikan tanpa *market impact*, wajar untuk modal ritel tetapi tidak untuk deposito besar pada *pool* kecil.

## KESIMPULAN

Model LSTM per protokol yang dilatih pada perubahan imbal hasil esok hari dari lima *pool* USDC di Base mencapai akurasi 82,5% sampai 91,9% pada periode uji 183 hari, di atas sasaran 70% untuk setiap protokol, meskipun peramal persistensi naif mempertahankan galat yang sedikit lebih rendah. Pada biaya per perpindahan yang dihitung dari biaya harian nyata ke *smart contract* Aave V3 Pool, rotasi LSTM murni menghasilkan 5,44% tahunan dengan 34 perpindahan dan rotasi berambang 5,33% dengan dua perpindahan, keduanya di atas *hold* satu protokol terbaik (5,26%), rotasi naif (5,05%), dan basket rata (4,28%), dan keduanya tetap unggul pada tiga tingkat biaya riil dengan modal US\$10.000; pada sensitivitas modal rotasi berambang tidak pernah berada di bawah *hold* terbaik (5,26% sampai 5,34%), sedangkan rotasi murni berada di bawahnya pada modal US\$100 dan seri atau di bawahnya pada modal US\$1.000 dengan biaya mean dan $Q_{0,90}$. Kontribusinya adalah rantai bukti dari prediksi ke alokasi ke laba bersih dengan biaya *on-chain*, yang menunjukkan bahwa prakiraan yang dipelajari memperbaiki aturan reaktif dan bahwa metrik galat saja akan memilih model yang salah. Strategi final adalah rotasi LSTM berambang dengan δ = 0,5 poin persentase dan k = 14 hari: keunggulan rotasi murni tipis, terbalik pada validasi, hilang terhadap rotasi berambang pada frekuensi yang sama, dan akan makin menyusut bila *post-quantum signature* menaikkan biaya transaksi, sedangkan rotasi berambang tidak pernah berada di bawah *hold* terbaik pada skenario biaya dan modal mana pun. Penelitian lanjutan disarankan memperpanjang jendela uji, memilih interval *rebalancing* pada validasi yang lebih panjang, menambah fitur *utilization on-chain*, dan menerapkan aturan ini sebagai *smart contract* di Base.

## UCAPAN TERIMA KASIH

Artikel ini merupakan bagian dari tugas akhir penulis pertama di Fakultas Teknologi Informasi, Universitas Kristen Duta Wacana. Penelitian ini tidak menerima pendanaan eksternal.

## DAFTAR PUSTAKA

::: {#refs}
:::
