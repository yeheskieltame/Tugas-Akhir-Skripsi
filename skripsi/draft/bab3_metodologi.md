# BAB III METODOLOGI PENELITIAN

## 3.1 Perancangan Penelitian

Penelitian ini merupakan penelitian kuantitatif eksperimental yang bertujuan
membangun model prediksi imbal hasil (*Annual Percentage Yield*, APY) harian
berbasis *Long Short-Term Memory* (LSTM) serta menguji pemanfaatannya dalam
strategi realokasi aset antarprotokol *lending* di jaringan Base. Keseluruhan
proses penelitian dirancang dalam dua tahap besar yang berkesinambungan, yaitu
tahap pengembangan model prediksi dan tahap pengujian strategi investasi.
Pemisahan dua tahap ini dimaksudkan agar kualitas model prediksi dapat
dievaluasi secara terpisah terlebih dahulu sebelum hasil prediksinya digunakan
sebagai dasar pengambilan keputusan realokasi.

Tahap pengembangan model mencakup pengumpulan data, prapemrosesan, *feature engineering*, pembagian data secara kronologis, serta pelatihan dan pemilihan model.
Tahap pengujian strategi mencakup evaluasi akurasi prediksi, pemilihan
parameter strategi pada periode validasi, simulasi *backtesting* terhadap
strategi pembanding, dan analisis hasil. Rangkaian tahapan beserta keterkaitan
antarkeduanya disajikan pada Gambar 3.1. Simulasi validasi pada gambar
tersebut mencakup 122 hari, yaitu hari-hari periode validasi ketika prediksi
kelima *pool* sudah tersedia (Subbab 3.8.2).

Prinsip utama yang dipegang pada seluruh perancangan adalah pencegahan
*data leakage* dan *data snooping*. Seluruh keputusan
pemodelan, mulai dari pemilihan *hyperparameter* hingga parameter strategi
rotasi, hanya diambil berdasarkan data latih dan data validasi, sedangkan data
uji disentuh satu kali pada evaluasi akhir. Pendekatan ini sesuai dengan
praktik evaluasi kronologis pada peramalan deret waktu (Hewamalage et al., 2023). Dengan cara tersebut, hasil pada periode uji mencerminkan
kondisi ketika model dipakai untuk meramalkan hari-hari yang belum pernah
dilihatnya.

![](figures/diagram_alir_penelitian.png)

Gambar 3.1: Diagram alir tahapan penelitian

## 3.2 Objek Penelitian

Objek penelitian ini adalah lima *pool lending stablecoin* USDC pada jaringan
Base, yaitu jaringan *Layer-2* Ethereum dengan *chain ID*
8453. Kelima *pool* tersebut berasal dari protokol Aave V3, Morpho Blue
(melalui *vault* Gauntlet USDC Prime), Compound V3, Moonwell, dan Fluid,
sebagaimana dirinci pada Tabel 3.1. Pemilihan aset yang seragam berupa USDC
menjadi syarat utama karena strategi rotasi memindahkan dana antarprotokol
tanpa *swap* aset, sehingga simulasi terbebas dari biaya *swap* dan
*slippage*.

Tabel 3.1: *Pool lending* USDC yang menjadi objek penelitian (TVL pada catatan terakhir, 3 Juli 2026; Compound V3: 4 Juli 2026)

| Protokol | Identitas *pool* (DefiLlama) | Awal data | TVL (juta US\$) |
|---|---|---|---|
| Aave V3 | `7e0661bf-8cf3-45e6-9424-31916d4c7b84` | 10-03-2024 | 29,3 |
| Morpho (Gauntlet USDC Prime) | `e0672197-9f3e-4414-bca5-e6b4c90aa469` | 18-06-2024 | 433,6 |
| Compound V3 | `0c8567f8-ba5b-41ad-80de-00a71895eb19` | 27-03-2024 | 0,8 |
| Moonwell | `69cf831d-624a-4f23-b5e3-c0f63ad1fa01` | 15-09-2023 | 2,4 |
| Fluid | `7372edda-f07f-4598-83e5-4edec48c4039` | 15-10-2024 | 8,5 |

Susunan objek penelitian ini merupakan penyesuaian dari usulan awal pada
proposal yang membatasi objek pada Aave V3, Moonwell, dan Compound V3. Ketika
pengumpulan data dilakukan, nilai *Total Value Locked* (TVL) Moonwell dan
Compound V3 pada pasar USDC Base telah menyusut drastis dari puncaknya sekitar
US\$22,5 juta dan US\$10,8 juta menjadi masing-masing sekitar US\$2,4 juta dan
US\$0,8 juta, sebagaimana terlihat pada data DefiLlama yang diunduh. Pada saat
yang sama, likuiditas terbesar terpusat di *vault* Morpho Blue (US\$433,6 juta),
dan Fluid (US\$8,5 juta) juga telah melampaui kedua protokol tersebut, seperti
tercantum pada Tabel 3.1. Oleh karena itu, kedua protokol pada proposal tetap
dipertahankan demi kesinambungan penelitian, sedangkan Morpho dan Fluid ditambahkan agar himpunan objek mewakili kondisi
likuiditas ekosistem Base yang sebenarnya. Penambahan ini sekaligus memperluas
ruang gerak strategi rotasi karena semakin banyak alternatif protokol yang
dapat dipilih pada setiap hari perdagangan.

## 3.3 Pengumpulan Data

Data imbal hasil dikumpulkan dari API DefiLlama melalui *endpoint* riwayat
*yield* per *pool*, `/chart/{pool}`, yang pada saat pengunduhan masih
tersedia tanpa biaya (DefiLlama, 2026). Penggunaan satu penyedia membuat nilai
APY kelima *pool* diperoleh dalam format dan cara pencatatan yang sama, hal
yang penting karena strategi rotasi membandingkan nilai APY antarprotokol
secara langsung. Untuk setiap *pool* pada Tabel 3.1, riwayat harian yang
diunduh memuat tanggal dan empat kolom nilai, yaitu `apy` (APY total),
`apyBase` (bunga dasar yang dibayar peminjam), `apyReward` (insentif token
tambahan), dan `tvlUsd` (TVL dalam US\$).

Selain data tingkat *pool*, dikumpulkan pula empat deret makro sebagai
konteks pasar, yaitu harga harian ETH dan BTC, TVL agregat jaringan Base, dan
kapitalisasi *stablecoin* di Base. Seluruh data DefiLlama diunduh satu kali
pada tanggal 4 Juli 2026 melalui skrip terotomasi, kemudian respons API
disimpan apa adanya dalam format JSON beserta turunannya dalam format CSV di
dalam repositori penelitian. Data biaya transaksi harian dari Dune Analytics
(Subbab 3.8.2) ditarik terpisah pada 11 September 2026 untuk rentang
1 Agustus 2025 sampai 4 Juli 2026 dan diarsipkan dengan cara yang sama.
Pengarsipan lokal semacam ini menjamin seluruh tahap pemodelan dapat
direproduksi tanpa bergantung pada ketersediaan dan batas akses API di
kemudian hari.

Proposal penelitian membatasi data pada 12 bulan terakhir dan merencanakan
Dune Analytics sebagai sumber data sekunder, antara lain untuk variabel
*utilization rate*. Pada realisasinya, seluruh riwayat yang tersedia
dipakai, yaitu 627 sampai 1.013 hari per *pool* setelah pembersihan
(rinciannya pada Bab IV), agar periode uji 183 hari dapat dipisahkan tanpa memperpendek
data latih secara berlebihan. Variabel *utilization rate* tidak digunakan
karena riwayat *lending* dan *borrowing* per *pool* pada DefiLlama termasuk paket API
berbayar (DefiLlama, 2026), sehingga perannya digantikan oleh fitur turunan dari APY dan TVL serta
konteks pasar ETH yang dijelaskan pada Subbab 3.5. Riwayat tersebut tersedia melalui *endpoint*
`/yields/v1/chartLendBorrow/{pool}`. Dune Analytics tetap
dipakai dalam penelitian ini, tetapi untuk data biaya transaksi, bukan untuk
fitur model.

## 3.4 Prapemrosesan Data

Tahap prapemrosesan diawali dengan penyelarasan setiap deret ke kalender
harian penuh agar struktur data konsisten sebagai deret waktu. Baris bertanggal
ganda dihapus dengan mempertahankan pengamatan terakhir, kemudian celah data
diisi menggunakan interpolasi linear dengan batas maksimum tujuh hari
berturut-turut. Celah hingga tujuh hari terisi penuh, sedangkan pada celah
yang lebih panjang hanya tujuh hari pertama yang terisi dan sisanya dibiarkan
kosong lalu dikeluarkan dari pembentukan sampel supaya model tidak belajar
dari rentang nilai rekaan yang panjang; perlakuan ini terutama relevan bagi
deret Moonwell yang memiliki hari hilang terbanyak.

Langkah berikutnya adalah peredaman *outlier* pada deret APY yang akan menjadi
masukan pelatihan model. Lonjakan APY sesaat yang ekstrem, misalnya akibat
transaksi besar pada *pool* berlikuiditas kecil, dipangkas pada persentil
ke-99,5 setiap protokol (*winsorizing*) agar *loss function* tidak didominasi
segelintir titik anomali. *Winsorizing* ini hanya diberlakukan pada data untuk
pelatihan dan evaluasi prediksi; simulasi *backtesting* pada Subbab 3.8 tetap
menggunakan nilai APY asli tanpa *winsorizing* karena imbal hasil yang diterima
investor sesungguhnya mengikuti nilai penuh tersebut.

Deret harga ETH dari sumber data memiliki sejumlah tanggal kosong akibat
pergeseran waktu pencuplikan API. Kekosongan tersebut diisi dengan metode
*forward fill*, yaitu meneruskan harga terakhir yang diketahui, sebagaimana
lazim diterapkan pada deret harga aset. Hasil akhir prapemrosesan berupa dua
matriks harian utama, yaitu matriks APY bersih dan matriks TVL untuk kelima
protokol, yang menjadi masukan tunggal bagi tahap *feature engineering*.

## 3.5 Feature Engineering dan Penentuan Target

Untuk setiap protokol dibentuk sepuluh fitur masukan yang seluruhnya dihitung
hanya dari informasi yang tersedia sampai hari keputusan, sehingga tidak ada
*leakage* informasi masa depan. Fitur tersebut mencakup nilai APY terkini
beserta *lag* satu dan tujuh hari, *moving average* 7 dan 30 hari,
volatilitas 7 hari, momentum harian, logaritma TVL, perubahan TVL tujuh hari,
serta imbal hasil ETH tujuh hari sebagai konteks pasar. Rincian definisi
setiap fitur disajikan pada Tabel 3.2.

Tabel 3.2: Daftar fitur masukan model

| No. | Fitur | Definisi | Alasan penggunaan |
|---|---|---|---|
| 1 | `apy` | APY hari ke-$t$ | level imbal hasil terkini |
| 2 | `lag1` | APY hari ke-$(t-1)$ | ketergantungan jangka pendek |
| 3 | `lag7` | APY hari ke-$(t-7)$ | pola mingguan |
| 4 | `ma7` | rata-rata APY 7 hari | tren jangka pendek |
| 5 | `ma30` | rata-rata APY 30 hari | tren jangka menengah |
| 6 | `vol7` | simpangan baku APY 7 hari | tingkat gejolak terkini |
| 7 | `mom1` | selisih APY harian | arah perubahan terakhir |
| 8 | `log_tvl` | $\log_{10}$ TVL | skala likuiditas *pool* |
| 9 | `tvl_chg7` | perubahan relatif TVL 7 hari | arus dana masuk/keluar |
| 10 | `eth_ret7` | imbal hasil ETH 7 hari | konteks kondisi pasar kripto |

Target prediksi tidak ditetapkan langsung pada level APY, melainkan pada
perubahan APY satu hari ke depan (delta), sebagaimana dirumuskan pada
Persamaan (3.1). Deret level APY bersifat sangat persisten dan tidak
stasioner sehingga sulit dipelajari secara stabil, sedangkan deret perubahannya
mendekati stasioner dan memusatkan pembelajaran model pada dinamika yang
justru ingin diantisipasi strategi rotasi. Pada saat evaluasi, prediksi delta
dikembalikan ke level APY melalui rekonstruksi pada Persamaan (3.2) sehingga
seluruh metrik akurasi tetap dihitung pada nilai APY sesuai tujuan penelitian.

$$\Delta y_{t+1} = y_{t+1} - y_{t}$$ (3.1)

$$\hat{y}_{t+1} = y_{t} + \widehat{\Delta y}_{t+1}$$ (3.2)

dengan $y_{t}$ menyatakan APY pada hari ke-$t$, $\Delta y_{t+1}$ perubahan APY
satu hari ke depan, dan $\widehat{\Delta y}_{t+1}$ hasil prediksi model atas
perubahan tersebut.

## 3.6 Pembagian Data, Scaling, dan Pembentukan Sekuens

Data dibagi secara kronologis berdasarkan tanggal yang seragam untuk seluruh
protokol, yaitu data latih hingga 31 Juli 2025, data validasi 1 Agustus sampai
31 Desember 2025, dan data uji mulai 1 Januari 2026. Karena target setiap
sampel adalah hari berikutnya, prediksi periode uji bertanggal 2 Januari
sampai 3 Juli 2026, yaitu 183 hari yang tersedia untuk kelima protokol.
Proposal semula merencanakan pembagian 70%, 15%, dan 15% secara kronologis;
pembagian berdasarkan tanggal, bukan persentase per protokol, dipilih karena
panjang deret kelima protokol berbeda sehingga persentase yang sama akan
menghasilkan periode uji yang berbeda. Kesamaan periode uji merupakan
prasyarat simulasi strategi rotasi yang adil karena keputusan alokasi pada
satu hari harus membandingkan kelima protokol pada hari yang sama. Ilustrasi
pembagian data disajikan pada Gambar 3.2.

![](figures/pembagian_data.png)

Gambar 3.2: Pembagian data secara kronologis

Seluruh fitur dan target diskalakan dengan standardisasi *z-score* pada
Persamaan (3.3), dengan rerata $\mu$ dan simpangan baku $\sigma$ dihitung
hanya dari data latih lalu diterapkan ke seluruh periode. Pembatasan ini
mencegah statistik periode validasi dan uji bocor ke dalam proses pelatihan.
Standardisasi dipilih menggantikan *min–max scaling* (`MinMaxScaler`) pada
rencana proposal karena *min–max scaling* ditentukan sepenuhnya oleh dua nilai
ekstrem data latih, sehingga satu lonjakan dapat memampatkan sebagian besar
nilai ke rentang yang sempit. Standardisasi memakai rerata dan simpangan baku
seluruh data latih sehingga lebih sesuai bagi target delta yang memusat di
sekitar nol dengan ekor panjang.

$$z = \frac{x - \mu_{\text{latih}}}{\sigma_{\text{latih}}}$$ (3.3)

Masukan model dibentuk sebagai sekuens *sliding window*
sepanjang $L$ hari pengamatan berturut-turut untuk memprediksi delta APY satu
hari berikutnya. Setiap kandidat *window* diperiksa kontinuitas tanggalnya;
*window* yang melompati celah data dibuang agar model tidak menerima urutan
waktu yang cacat. Panjang *window* $L$ merupakan bagian dari *hyperparameter search space* pada Subbab 3.7 dengan nilai bawaan 30 hari dan alternatif 14 hari yang diuji pada setiap protokol, karena *window* yang lebih pendek dapat lebih cepat menanggapi lonjakan yang segera kembali ke rerata.

## 3.7 Arsitektur dan Pelatihan Model LSTM

Satu model LSTM dilatih untuk setiap protokol karena karakteristik statistik
kelima deret APY berbeda nyata, baik dari level, volatilitas, maupun porsi
insentifnya. Arsitektur dasar terdiri atas satu *layer* LSTM (Hochreiter &
Schmidhuber, 1997) dengan 16 sampai 64 unit, diikuti *dropout layer*
(Mienye et al., 2024) dan satu *output neuron* linear yang memprediksi delta APY terstandardisasi. Proposal
semula merancang tiga *layer* LSTM bertingkat 128, 64, dan 32 unit dengan
*loss function mean squared error* (MSE). Kapasitas diperkecil menjadi satu *layer* karena jumlah sampel latih per protokol hanya 232 sampai 531, sehingga
model besar berisiko tinggi mengalami *overfitting*.

*Loss function* yang digunakan adalah *Huber loss*, yang menggabungkan sifat
MAE dan RMSE (Hewamalage et al., 2023). Fungsi ini bersifat
kuadratik untuk galat kecil namun linear untuk galat besar, sehingga pelatihan
tidak didominasi lonjakan APY ekstrem sebagaimana terjadi pada MSE yang
direncanakan dalam proposal. Optimasi memakai algoritma Adam dengan *learning rate* awal 5×10⁻⁴, dilengkapi *scheduler* `ReduceLROnPlateau`
yang memangkas *learning rate* separuh apabila *loss* validasi mandek
delapan *epoch*, serta *early stopping* dengan *patience* 25 *epoch* yang
mengembalikan bobot terbaik. Pelatihan dibatasi maksimum 300 *epoch* dengan
ukuran *batch* 32. Kombinasi *optimizer* Adam, *dropout layer*, dan *early
stopping* juga dipakai Jaquart et al. (2021) pada *neural network* untuk
prediksi pasar Bitcoin jangka pendek.

Pemilihan *hyperparameter* per protokol dilakukan melalui *grid search* atas delapan konfigurasi yang memvariasikan jumlah unit,
tingkat regularisasi, dan panjang *window*, sebagaimana dirangkum pada
Tabel 3.3. Setiap konfigurasi dilatih sebagai satu model (*seed* 42), dan
kriteria pemilihannya adalah *Mean Absolute Percentage Error* (MAPE)
terendah pada periode validasi; data uji sama sekali tidak dilibatkan dalam
pemilihan ini. Konfigurasi terpilih setiap protokol dilaporkan pada Bab IV
sebagai bagian dari hasil implementasi.

Tabel 3.3: *Search space* konfigurasi model per protokol

| Konfigurasi | Unit LSTM | *Dropout* | *Recurrent dropout* | *Window* $L$ (hari) |
|---|---|---|---|---|
| 1 | 64 | 0,1 | 0,0 | 30 |
| 2 | 64 | 0,3 | 0,1 | 30 |
| 3 | 32 | 0,1 | 0,0 | 30 |
| 4 | 32 | 0,3 | 0,1 | 30 |
| 5 | 16 | 0,3 | 0,1 | 30 |
| 6 | 64 | 0,1 | 0,0 | 14 |
| 7 | 32 | 0,3 | 0,1 | 14 |
| 8 | 16 | 0,3 | 0,1 | 14 |

Untuk meredam keragaman hasil akibat inisialisasi bobot acak, setiap
konfigurasi terpilih dilatih tiga kali dengan *seed* berbeda (42, 43, 44)
dan prediksi akhirnya diambil sebagai rata-rata ketiganya (*ensemble* tiga
*seed*). Perataan prediksi semacam ini menstabilkan sinyal pemilihan
protokol pada tahap strategi tanpa menambah kompleksitas arsitektur.
Implementasi seluruh model menggunakan pustaka TensorFlow, Keras, dan
scikit-learn pada bahasa Python.

## 3.8 Perancangan Pengujian

### 3.8.1 Evaluasi Akurasi Prediksi

Akurasi prediksi dievaluasi pada periode uji setelah prediksi delta
direkonstruksi ke level APY. Tiga metrik galat dihitung, yaitu MAPE pada
Persamaan (3.4) sebagai metrik utama karena termasuk ukuran berbasis galat
persentase, yaitu galat diskalakan dengan nilai aktual deret (Hewamalage et
al., 2023), sehingga dapat dibandingkan antarprotokol yang level APY-nya
berbeda. RMSE pada Persamaan (3.5) memberi bobot lebih besar pada galat yang
besar karena galat dikuadratkan sebelum dirata-ratakan, sedangkan MAE pada
Persamaan (3.6) adalah rata-rata besaran galat absolut dalam satuan poin
persentase APY.
Tingkat akurasi kemudian dinyatakan sebagai 100% dikurangi MAPE dengan
sasaran minimum 70% sesuai tujuan penelitian.

$$\text{MAPE} = \frac{100\%}{n}\sum_{t=1}^{n}\left|\frac{y_t - \hat{y}_t}{y_t}\right|$$ (3.4)

$$\text{RMSE} = \sqrt{\frac{1}{n}\sum_{t=1}^{n}\left(y_t - \hat{y}_t\right)^2}$$ (3.5)

$$\text{MAE} = \frac{1}{n}\sum_{t=1}^{n}\left|y_t - \hat{y}_t\right|$$ (3.6)

dengan $n$ jumlah hari periode uji, $y_t$ APY aktual, dan $\hat{y}_t$ APY prediksi
pada hari ke-$t$.

Sebagai pembanding kritis digunakan *naive forecast* yang mengasumsikan APY esok
sama dengan APY hari ini, $\hat{y}_{t+1} = y_{t}$. *Naive forecast* merupakan
pembanding yang sederhana tetapi kompetitif, yang tanpanya kualitas model yang
lebih kompleks tidak dapat dinilai secara bermakna, dan secara teoretis
merupakan peramalan terbaik untuk deret *random walk* (Hewamalage et al.,
2023). Selisih kinerja model terhadapnya karena itu menunjukkan kontribusi
nyata *machine learning* pada deret APY yang sangat persisten. Sebagai
analisis pelengkap disusun pula *confusion matrix* arah pergerakan APY (naik
atau tidak) beserta akurasi arah per protokol.

### 3.8.2 Perancangan Strategi Rotasi dan Backtesting

Eksperimen *backtesting* membandingkan tiga kelompok strategi. Pertama,
**rotasi LSTM murni** mengalokasikan seluruh saldo setiap hari ke protokol
dengan prediksi APY esok hari tertinggi dari *ensemble* tiga *seed* tanpa
saringan apa pun, sehingga setiap pergantian peringkat prediksi langsung
memicu perpindahan. Kedua, strategi pasif *stake and hold* mendiamkan dana
pada satu protokol sepanjang periode uji, disimulasikan untuk masing-masing
dari kelima protokol. Ketiga, **rotasi LSTM berambang** memakai sinyal
prediksi yang sama namun dilengkapi dua kendali sadar-biaya, yaitu interval
*rebalancing* $k$ hari dan ambang histeresis $\delta$: perpindahan hanya
dilakukan apabila hari tersebut adalah hari *rebalancing* dan prediksi APY
protokol kandidat melebihi prediksi protokol yang sedang dipegang lebih dari
$\delta$ poin persentase. Satuan poin persentase (pp) adalah selisih mutlak
dua nilai APY, bukan persentase relatif: dari APY 5,2% ke 5,6% selisihnya
0,4 pp, sehingga ambang $\delta$ = 0,5 pp berarti perpindahan baru dilakukan
bila prediksi kandidat unggul lebih dari setengah poin APY tahunan.

Rotasi murni merupakan kasus khusus aturan berambang dengan $k$ = 1 dan
$\delta$ = 0, sehingga selisih kinerja keduanya mengukur secara langsung nilai
tambah kendali sadar-biaya tersebut. Rotasi LSTM berambang dengan parameter
yang dikunci dari periode validasi dirancang sebagai strategi final, sedangkan
rotasi LSTM murni berperan sebagai pembanding; parameter terpilih, yaitu
$\delta$ = 0,5 pp dan $k$ = 14 hari, beserta proses pemilihannya dilaporkan
pada Bab IV. Proposal semula memakai ambang tetap 2% dengan evaluasi
setiap hari; pada realisasinya kedua parameter dipilih dari *grid* pada data
validasi agar tidak bergantung pada angka yang ditetapkan sembarang, dan
ambang 2,0 pp tetap tercakup dalam *grid* tersebut. Alur keputusan strategi
berambang disajikan pada Gambar 3.3.

Nilai $\delta$ (dalam poin persentase) dan $k$ (dalam hari) dipilih dari *grid*

$$\delta \in \{0; 0,1; 0,25; 0,5; 0,75; 1,0; 1,25; 1,5; 2,0; 3,0\}, \quad k \in \{1; 2; 3; 5; 7; 14\}$$

berdasarkan ROI tahunan tertinggi pada simulasi periode validasi, kemudian dikunci sebelum menyentuh
periode uji. Simulasi validasi memakai 122 hari ketika prediksi kelima *pool*
tersedia, yaitu tanggal target 2 September 2025 sampai 1 Januari 2026. *Grid*
sengaja mencakup ambang nol, yang bersama $k$ = 1 setara dengan rotasi murni,
sampai ambang yang sangat tinggi, agar eksplorasi memperlihatkan bentuk kurva
kinerja terhadap ambang dan bukan satu titik saja. Apabila beberapa sel
mencapai ROI validasi maksimum yang sama, seri dipecahkan dengan aturan yang
ditetapkan di muka: sel pertama dalam urutan *grid*, yaitu ambang terendah lalu
interval *rebalancing* terpendek ($k$ terkecil), karena ambang yang lebih
tinggi hanya menambah pembatasan tanpa manfaat yang terbukti di validasi.
Setelah parameter dikunci, *grid* ambang yang sama dijalankan kembali pada
periode uji semata sebagai analisis kepekaan *post hoc*, bukan untuk memilih
ulang parameter. Prosedur dua tahap ini konsisten dengan prinsip pencegahan
*data snooping* pada Subbab 3.1 sehingga hasil pada periode uji merupakan
estimasi kinerja yang jujur.

![](figures/alur_strategi_rotasi.png)

Gambar 3.3: Alur keputusan harian strategi rotasi LSTM berambang

Simulasi akrual meniru mekanisme protokol *lending* yang sesungguhnya. Bunga
dasar (`apyBase`) menempel otomatis pada saldo karena deposito diwakili *interest-bearing token*, sehingga penarikan selalu mencakup pokok beserta bunga berjalan;
sedangkan insentif token (`apyReward`) harus diklaim (*harvest*) dan ditukar ke USDC
sehingga dikenai faktor efisiensi *harvest* $\eta = 0{,}99$ yang mewakili biaya
tukar dan *gas* klaim. APY efektif yang menumbuhkan saldo dihitung pada
Persamaan (3.7), pertumbuhan saldo harian dengan bunga majemuk pada
Persamaan (3.8), dan seluruh saldo berpindah utuh ketika terjadi realokasi.

$$\text{APY}_{\text{efektif}} = \text{APY}_{\text{dasar}} + \eta \cdot \text{APY}_{\text{insentif}}$$ (3.7)

$$S_{t} = S_{t-1}\left(1 + \frac{\text{APY}_{\text{efektif},t}}{100}\right)^{1/365}$$ (3.8)

Biaya transaksi dimodelkan sesuai sifat *gas blockchain* yang dibayar per
transaksi dan tidak proporsional terhadap nilai yang dipindahkan. Satu
perpindahan terdiri atas dua transaksi, yaitu penarikan dan penyetoran. Biaya
utama simulasi adalah biaya yang benar-benar dibayar pengguna pada hari
perpindahan, bukan angka asumsi. Untuk setiap hari $t$, seluruh transaksi
sukses ke *smart contract* Aave V3 Pool di Base diambil dari tabel `base.transactions`
di Dune Analytics (Dune Analytics, 2026), penyedia data yang juga dipakai
untuk mendokumentasikan estimasi biaya transaksi Ethereum (Ante & Saggu,
2024). Biaya tiap transaksi dihitung sebagai *gas* terpakai dikali harga *gas*
ditambah biaya data *Layer-1* (Base, 2026), lalu dirangkum per hari dalam ETH.
Biaya utama memakai *mean* (rata-rata aritmetika) harian $\bar{f}_t$ pada
Persamaan (3.9), yang dikonversi ke dolar dengan harga ETH hari yang sama
menjadi biaya satu perpindahan $c_t$ pada Persamaan (3.10).

$$\bar{f}_{t} = \frac{1}{N_t}\sum_{i=1}^{N_t} f_{t,i}$$ (3.9)

$$c_{t} = 2 \cdot \bar{f}_{t} \cdot P_{\text{ETH},t}$$ (3.10)

dengan $f_{t,i}$ biaya transaksi ke-$i$ (dalam ETH) ke Aave V3 Pool pada hari
$t$, $N_t$ jumlah transaksi hari itu, dan $P_{\text{ETH},t}$ harga ETH dalam
dolar pada hari yang sama; faktor 2 mewakili satu penarikan dan satu
penyetoran.

Biaya utama ini dipakai di seluruh alur penelitian, yaitu pemilihan parameter
pada periode validasi, tabel utama periode uji, eksplorasi ambang, dan analisis
sensitivitas. Aave V3 Pool dipilih sebagai proksi untuk kelima protokol karena
merupakan *smart contract lending* dengan transaksi terbanyak di Base, sehingga *mean*
hariannya stabil (median $N_t$ di atas 4.800 transaksi per hari). Empat
skenario pembanding melengkapinya: tanpa biaya ($c_t = 0$) sebagai batas atas
yang memperlihatkan nilai sinyal prediksi itu sendiri; persentil ke-10
$Q_{0,10}(f_{t,\cdot})$ dan persentil ke-90 $Q_{0,90}(f_{t,\cdot})$ biaya transaksi hari yang
sama, yang menggantikan $\bar{f}_t$ pada Persamaan (3.10) dan mewakili
pengguna yang membayar *gas* murah dan *gas* mahal; serta biaya tetap US\$0,30 per
perpindahan sebagai skenario pesimis yang mewakili hari lonjakan *gas* atau
jaringan yang lebih mahal daripada Base. Proposal semula mengasumsikan biaya
*gas* tetap US\$0,01 sampai US\$0,05 per transaksi; asumsi tersebut digantikan oleh
biaya riil harian dari data *on-chain* agar biaya yang dibebankan pada setiap
perpindahan mengikuti kondisi jaringan pada hari itu. Modal awal simulasi
ditetapkan US\$10.000 sesuai rancangan proposal.

Di luar tiga kelompok strategi eksperimen tersebut, disertakan dua pembanding
tambahan, yaitu *basket* rata yang membagi dana sama besar ke lima protokol
(dihitung sebagai rata-rata imbal hasil harian kelimanya tanpa biaya
perpindahan) dan rotasi naif yang menerapkan aturan $k$ dan $\delta$ yang sama
seperti rotasi LSTM berambang pada APY aktual kemarin, bukan pada prediksi.
Rotasi naif berperan sebagai kontrol eksperimen: apabila rotasi LSTM
mengunggulinya, keunggulan tersebut bersumber dari kemampuan prediksi model
dan bukan sekadar dari gagasan rotasi itu sendiri. Susunan pembanding ini
menggantikan pembanding tunggal pada proposal, yaitu alokasi sama besar ke
tiga protokol yang didiamkan sepanjang periode uji, agar pembandingnya lebih
ketat dan memuat kontrol eksperimen.

Kinerja strategi diukur dengan ROI periode uji pada Persamaan (3.11), ROI tahunan pada Persamaan (3.12), *Sharpe ratio* tahunan pada
Persamaan (3.13) (Sharpe, 1994) dengan suku bunga bebas risiko diasumsikan
nol, *maximum drawdown* (MDD) pada Persamaan (3.14), dan jumlah perpindahan, yaitu berapa kali saldo
dipindahkan antarprotokol selama periode uji.

$$\text{ROI} = \frac{V_{\text{akhir}} - V_{\text{awal}}}{V_{\text{awal}}} \times 100\%$$ (3.11)

$$\text{ROI}_{\text{tahunan}} = \left[\left(\frac{V_{\text{akhir}}}{V_{\text{awal}}}\right)^{365/H} - 1\right] \times 100\%$$ (3.12)

$$\text{Sharpe} = \frac{\bar{r}_d}{\sigma_d}\sqrt{365}$$ (3.13)

$$\text{MDD} = \min_{t}\left(\frac{S_t - \max_{\tau \le t}\, S_\tau}{\max_{\tau \le t}\, S_\tau}\right) \times 100\%$$ (3.14)

dengan $V$ nilai portofolio, $H$ panjang periode uji dalam hari ($H = 183$),
$\bar{r}_d$ dan $\sigma_d$ rerata serta simpangan baku imbal hasil harian, dan
$S_t$ saldo pada hari ke-$t$. Ketahanan kesimpulan turut diuji melalui analisis
sensitivitas tiga dimensi, yaitu ukuran modal (US\$100 sampai US\$1.000.000)
pada tiga tingkat biaya riil $Q_{0,10}$, *mean* harian $\bar{f}_t$, dan
$Q_{0,90}$; efisiensi *harvest* insentif (100%, 99%, 95%, dan 90%); serta *grid*
ambang yang sama pada periode uji sebagai analisis kepekaan *post hoc*.

## 3.9 Ringkasan Metode Penelitian

Keterkaitan masukan, proses, keluaran, dan alat bantu pada setiap tahapan
penelitian dirangkum pada Tabel 3.4. Seluruh tahapan diimplementasikan dalam
tiga *notebook* Jupyter yang dieksekusi berurutan sehingga setiap angka pada
Bab IV dapat ditelusuri kembali ke sumbernya.

Tabel 3.4: Ringkasan metode penelitian

| Tahap | Masukan | Proses | Keluaran | Alat |
|---|---|---|---|---|
| Pengumpulan data | API DefiLlama, Dune Analytics | unduh riwayat 49 *pool* + 4 deret makro + biaya transaksi harian Aave V3 Pool di Base, arsip lokal | JSON mentah + CSV + manifes | Python, DuneSQL |
| Prapemrosesan | CSV mentah | kalender harian, interpolasi ≤7 hari, *winsorizing* persentil ke-99,5 (khusus pemodelan) | matriks APY & TVL bersih | pandas |
| *Feature engineering* | matriks bersih | 10 fitur teknikal + target delta H+1 | matriks fitur per protokol | pandas, NumPy |
| Pembagian data | matriks fitur | pembagian tanggal, standardisasi, *window* kontinu | tensor latih/validasi/uji | scikit-learn |
| Pelatihan model | tensor latih & validasi | *grid search* 8 konfigurasi + *ensemble* tiga *seed* | 15 model `.keras` + prediksi | TensorFlow, Keras |
| Evaluasi prediksi | prediksi uji | MAPE, RMSE, MAE, akurasi, perbandingan dengan *naive baseline* | tabel metrik + grafik | NumPy, Matplotlib |
| Pemilihan parameter strategi | prediksi validasi | *grid* 10 ambang × 6 interval *rebalancing*, ROI validasi 122 hari, *tie-breaker* di muka | ambang $\delta$ dan interval $k$ terkunci | pandas |
| *Backtesting* | prediksi uji + APY efektif + biaya *gas* riil | simulasi 9 strategi, 5 skenario biaya, eksplorasi ambang, sensitivitas | tabel ROI/*Sharpe ratio*/MDD/jumlah perpindahan + *equity curve* | pandas, Matplotlib |
