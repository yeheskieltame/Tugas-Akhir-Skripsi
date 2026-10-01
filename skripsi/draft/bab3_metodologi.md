# BAB III METODOLOGI PENELITIAN

## 3.1 Perancangan Penelitian

Penelitian ini merupakan penelitian kuantitatif eksperimental yang bertujuan
membangun model prediksi imbal hasil (*Annual Percentage Yield*, APY) harian
berbasis *Long Short-Term Memory* (LSTM) serta menguji pemanfaatannya dalam
strategi realokasi aset antar protokol *lending* di jaringan Base. Keseluruhan
proses penelitian dirancang dalam dua tahap besar yang berkesinambungan, yaitu
tahap pengembangan model prediksi dan tahap pengujian strategi investasi.
Pemisahan dua tahap ini dimaksudkan agar kualitas model prediksi dapat
dievaluasi secara terpisah terlebih dahulu sebelum hasil prediksinya digunakan
sebagai dasar pengambilan keputusan realokasi.

Tahap pengembangan model mencakup pengumpulan data, prapemrosesan, rekayasa
fitur, pembagian data secara kronologis, serta pelatihan dan pemilihan model.
Tahap pengujian strategi mencakup evaluasi akurasi prediksi, pemilihan
parameter strategi pada periode validasi, simulasi *backtesting* terhadap
strategi pembanding, dan analisis hasil. Rangkaian tahapan beserta keterkaitan
antar keduanya disajikan pada Gambar 3.1.

![](figures/diagram_alir_penelitian.png)

Gambar 3.1: Diagram alir tahapan penelitian

Prinsip utama yang dipegang pada seluruh perancangan adalah pencegahan
kebocoran data (*data leakage*) dan *data snooping*. Seluruh keputusan
pemodelan, mulai dari pemilihan *hyperparameter* hingga parameter strategi
rotasi, hanya diambil berdasarkan data latih dan data validasi, sedangkan data
uji disentuh satu kali pada evaluasi akhir. Pendekatan evaluasi kronologis
semacam ini merupakan praktik baku pada evaluasi model peramalan deret waktu
agar hasil pengujian mencerminkan kondisi pemakaian yang sesungguhnya
(Bergmeir & Benítez, 2012).

## 3.2 Objek Penelitian

Objek penelitian ini adalah lima *pool lending* stablecoin USDC pada jaringan
Base, yaitu jaringan *Layer-2* Ethereum dengan pengenal rantai (*chain ID*)
8453. Kelima *pool* tersebut berasal dari protokol Aave V3, Morpho Blue
(melalui *vault* Gauntlet USDC Prime), Compound V3, Moonwell, dan Fluid,
sebagaimana dirinci pada Tabel 3.1. Pemilihan aset yang seragam berupa USDC
menjadi syarat utama karena strategi rotasi memindahkan dana antar protokol
tanpa penukaran aset, sehingga simulasi terbebas dari biaya *swap* dan
selisih harga (*slippage*).

Tabel 3.1: Pool lending USDC yang menjadi objek penelitian (TVL per 4 Juli 2026)

| Protokol | Identitas pool (DefiLlama) | Awal data | TVL (juta US$) |
|---|---|---|---|
| Aave V3 | `7e0661bf-8cf3-45e6-9424-31916d4c7b84` | 10-03-2024 | 29,3 |
| Morpho (Gauntlet USDC Prime) | `e0672197-9f3e-4414-bca5-e6b4c90aa469` | 18-06-2024 | 433,6 |
| Compound V3 | `0c8567f8-ba5b-41ad-80de-00a71895eb19` | 27-03-2024 | 0,8 |
| Moonwell | `69cf831d-624a-4f23-b5e3-c0f63ad1fa01` | 15-09-2023 | 2,4 |
| Fluid | `7372edda-f07f-4598-83e5-4edec48c4039` | 15-10-2024 | 8,5 |

Susunan objek penelitian ini merupakan penyesuaian dari usulan awal pada
proposal yang membatasi objek pada Aave V3, Moonwell, dan Compound V3. Ketika
pengumpulan data dilakukan, nilai *Total Value Locked* (TVL) Moonwell dan
Compound V3 pada pasar USDC Base telah menyusut drastis hingga masing-masing
sekitar US$2,4 juta dan US$0,8 juta, sementara likuiditas terbesar berpindah ke
*vault* Morpho Blue dan Fluid (DefiLlama, 2026). Oleh karena itu, kedua
protokol pada proposal tetap dipertahankan demi kesinambungan penelitian,
sedangkan Morpho dan Fluid ditambahkan agar himpunan objek mewakili kondisi
likuiditas ekosistem Base yang sebenarnya. Penambahan ini sekaligus memperluas
ruang gerak strategi rotasi karena semakin banyak alternatif protokol yang
dapat dipilih pada setiap hari perdagangan.

## 3.3 Pengumpulan Data

Data penelitian dikumpulkan dari API publik DefiLlama, yaitu agregator data
DeFi yang menghitung APY dan TVL lintas protokol dengan metodologi yang
seragam (DefiLlama, 2026). Penggunaan satu sumber dengan metodologi seragam
penting bagi penelitian ini karena nilai APY antar protokol akan
diperbandingkan secara langsung oleh strategi rotasi. Untuk setiap *pool* pada
Tabel 3.1, diunduh riwayat harian yang memuat empat kolom utama, yaitu `apy`
(APY total), `apyBase` (bunga dasar protokol), `apyReward` (insentif token
tambahan), dan `tvlUsd` (TVL dalam US$).

Selain data tingkat *pool*, dikumpulkan pula empat deret makro sebagai
konteks pasar, yaitu harga harian ETH dan BTC, TVL agregat jaringan Base, dan
kapitalisasi stablecoin di Base. Seluruh pengunduhan dilakukan satu kali pada
tanggal 4 Juli 2026 melalui skrip terotomasi, kemudian respons API disimpan
apa adanya dalam format JSON beserta turunannya dalam format CSV di dalam
repositori penelitian. Pengarsipan lokal semacam ini menjamin seluruh tahap
pemodelan dapat direproduksi tanpa bergantung pada ketersediaan dan batas
akses API di kemudian hari.

Proposal penelitian semula merencanakan Dune Analytics sebagai sumber data
sekunder untuk variabel *utilization rate*. Rencana tersebut tidak
direalisasikan karena riwayat historis variabel itu telah menjadi layanan
berbayar pada sumber utama, sehingga perannya digantikan oleh fitur turunan
dari APY dan TVL serta konteks pasar ETH yang dijelaskan pada Subbab 3.5.
Keputusan ini juga sejalan dengan batasan penelitian yang hanya menggunakan
fitur teknikal dari data pasar.

## 3.4 Prapemrosesan Data

Tahap prapemrosesan diawali dengan penyelarasan setiap deret ke kalender
harian penuh agar struktur data konsisten sebagai deret waktu. Baris bertanggal
ganda dihapus dengan mempertahankan pengamatan terakhir, kemudian celah data
yang pendek diisi menggunakan interpolasi linear dengan batas maksimum tujuh
hari berturut-turut. Celah yang lebih panjang sengaja dibiarkan kosong dan
dikeluarkan dari pembentukan sampel supaya model tidak belajar dari nilai
rekaan; perlakuan ini terutama relevan bagi deret Moonwell yang memiliki
hari hilang terbanyak.

Langkah berikutnya adalah peredaman pencilan pada deret APY yang akan menjadi
masukan pelatihan model. Lonjakan APY sesaat yang ekstrem, misalnya akibat
transaksi besar pada *pool* berlikuiditas kecil, dipangkas pada persentil
ke-99,5 setiap protokol (*winsorizing*) agar fungsi kerugian tidak didominasi
segelintir titik anomali. Pemangkasan ini hanya diberlakukan pada data untuk
pelatihan dan evaluasi prediksi; simulasi *backtesting* pada Subbab 3.8 tetap
menggunakan nilai APY asli tanpa pemangkasan karena imbal hasil yang diterima
investor sesungguhnya mengikuti nilai penuh tersebut.

Deret harga ETH dari sumber data memiliki sejumlah tanggal kosong akibat
pergeseran waktu pencuplikan API. Kekosongan tersebut diisi dengan metode
*forward fill*, yaitu meneruskan harga terakhir yang diketahui, sebagaimana
lazim diterapkan pada deret harga aset. Hasil akhir prapemrosesan berupa dua
matriks harian utama, yaitu matriks APY bersih dan matriks TVL untuk kelima
protokol, yang menjadi masukan tunggal bagi tahap rekayasa fitur.

## 3.5 Rekayasa Fitur dan Penentuan Target

Untuk setiap protokol dibentuk sepuluh fitur masukan yang seluruhnya dihitung
hanya dari informasi yang tersedia sampai hari keputusan, sehingga tidak ada
kebocoran informasi masa depan. Fitur tersebut mencakup nilai APY terkini
beserta jeda satu dan tujuh hari, rata-rata bergerak 7 dan 30 hari,
volatilitas 7 hari, momentum harian, logaritma TVL, perubahan TVL tujuh hari,
serta imbal hasil ETH tujuh hari sebagai konteks pasar. Rincian definisi
setiap fitur disajikan pada Tabel 3.2.

Tabel 3.2: Daftar fitur masukan model

| No. | Fitur | Definisi | Alasan penggunaan |
|---|---|---|---|
| 1 | `apy` | APY hari ke-t | level imbal hasil terkini |
| 2 | `lag1` | APY hari ke-(t−1) | ketergantungan jangka pendek |
| 3 | `lag7` | APY hari ke-(t−7) | pola mingguan |
| 4 | `ma7` | rata-rata APY 7 hari | tren jangka pendek |
| 5 | `ma30` | rata-rata APY 30 hari | tren jangka menengah |
| 6 | `vol7` | simpangan baku APY 7 hari | tingkat gejolak terkini |
| 7 | `mom1` | selisih APY harian | arah perubahan terakhir |
| 8 | `log_tvl` | log₁₀ TVL | skala likuiditas pool |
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

## 3.6 Pembagian Data, Penskalaan, dan Pembentukan Sekuens

Data dibagi secara kronologis berdasarkan tanggal yang seragam untuk seluruh
protokol, yaitu data latih hingga 31 Juli 2025, data validasi 1 Agustus sampai
31 Desember 2025, dan data uji 1 Januari sampai 3 Juli 2026 selama 183 hari.
Pembagian berdasarkan tanggal, bukan persentase per protokol, dipilih agar
periode uji identik bagi kelima protokol; kesamaan periode ini merupakan
prasyarat simulasi strategi rotasi yang adil karena keputusan alokasi pada
satu hari harus membandingkan kelima protokol pada hari yang sama. Ilustrasi
pembagian data disajikan pada Gambar 3.2.

![](figures/pembagian_data.png)

Gambar 3.2: Pembagian data secara kronologis

Seluruh fitur dan target diskalakan dengan standardisasi *z-score* pada
Persamaan (3.3), dengan rerata $\mu$ dan simpangan baku $\sigma$ dihitung
hanya dari data latih lalu diterapkan ke seluruh periode. Pembatasan ini
mencegah statistik periode validasi dan uji bocor ke dalam proses pelatihan.
Standardisasi dipilih menggantikan penskalaan min–maks pada rencana proposal
karena target delta berdistribusi memusat di sekitar nol dengan ekor panjang,
kondisi ketika standardisasi lebih tepat dan tidak sensitif terhadap nilai
ekstrem tunggal.

$$z = \frac{x - \mu_{\text{latih}}}{\sigma_{\text{latih}}}$$ (3.3)

Masukan model dibentuk sebagai sekuens jendela geser (*sliding window*)
sepanjang $L$ hari pengamatan berturut-turut untuk memprediksi delta APY satu
hari berikutnya. Setiap kandidat jendela diperiksa kontinuitas tanggalnya;
jendela yang melompati celah data dibuang agar model tidak menerima urutan
waktu yang cacat. Panjang jendela $L$ merupakan bagian dari ruang pencarian
*hyperparameter* pada Subbab 3.7 dengan nilai 30 hari sebagai baku dan 14 hari
sebagai alternatif untuk deret yang lebih bergejolak.

## 3.7 Arsitektur dan Pelatihan Model LSTM

Satu model LSTM dilatih untuk setiap protokol karena karakteristik statistik
kelima deret APY berbeda nyata, baik dari level, volatilitas, maupun porsi
insentifnya. Arsitektur dasar terdiri atas satu lapisan LSTM (Hochreiter &
Schmidhuber, 1997) dengan 16 sampai 64 unit, diikuti lapisan *dropout*
(Srivastava et al., 2014) dan satu
neuron keluaran linear yang memprediksi delta APY terstandardisasi. Kapasitas
yang relatif kecil ini disengaja karena jumlah sampel latih per protokol
berada pada kisaran ratusan, sehingga model besar berisiko tinggi mengalami
*overfitting*.

Fungsi kerugian yang digunakan adalah *Huber loss* (Huber, 1964) yang bersifat
kuadratik untuk galat kecil namun linear untuk galat besar, sehingga pelatihan
tidak didominasi lonjakan APY ekstrem sebagaimana terjadi pada *mean squared
error*. Optimasi dilakukan dengan algoritma Adam (Kingma & Ba, 2015)
berlaju awal 5×10⁻⁴, dilengkapi penjadwalan `ReduceLROnPlateau` yang
memangkas laju pembelajaran separuh apabila kerugian validasi mandek delapan
epoch, serta *early stopping* dengan kesabaran 25 epoch yang mengembalikan
bobot terbaik (Prechelt, 1998). Pelatihan dibatasi maksimum 300 epoch dengan
ukuran *batch* 32.

Pemilihan *hyperparameter* per protokol dilakukan melalui pencarian kisi
(*grid search*) atas delapan konfigurasi yang memvariasikan jumlah unit,
tingkat regularisasi, dan panjang jendela, sebagaimana dirangkum pada
Tabel 3.3. Setiap konfigurasi dilatih sebagai satu model (benih acak 42), dan
kriteria pemilihannya adalah *Mean Absolute Percentage Error* (MAPE)
terendah pada periode validasi; data uji sama sekali tidak dilibatkan dalam
pemilihan ini. Konfigurasi terpilih setiap protokol dilaporkan pada Bab IV
sebagai bagian dari hasil implementasi.

Tabel 3.3: Ruang pencarian konfigurasi model per protokol

| Konfigurasi | Unit LSTM | Dropout | Recurrent dropout | Jendela L (hari) |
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
konfigurasi terpilih dilatih tiga kali dengan benih acak berbeda (42, 43, 44)
dan prediksi akhirnya diambil sebagai rata-rata ketiganya (*ensemble
averaging*). Perataan prediksi semacam ini menstabilkan sinyal pemilihan
protokol pada tahap strategi tanpa menambah kompleksitas arsitektur.
Implementasi seluruh model menggunakan pustaka TensorFlow/Keras (Abadi et
al., 2016) dan scikit-learn (Pedregosa et al., 2011) pada bahasa Python.

## 3.8 Perancangan Pengujian

### 3.8.1 Evaluasi Akurasi Prediksi

Akurasi prediksi dievaluasi pada periode uji setelah prediksi delta
direkonstruksi ke level APY. Tiga metrik galat dihitung, yaitu MAPE pada
Persamaan (3.4) sebagai metrik utama karena bebas skala dan mudah
diinterpretasi (Hyndman & Koehler, 2006), RMSE pada Persamaan (3.5) yang
memberi penalti lebih besar pada galat ekstrem (Chai & Draxler, 2014), dan MAE
pada Persamaan (3.6) yang lebih kukuh terhadap pencilan (Willmott & Matsuura,
2005). Tingkat akurasi kemudian dinyatakan sebagai 100% dikurangi MAPE dengan
sasaran minimum 70% sesuai tujuan penelitian.

$$\text{MAPE} = \frac{100\%}{n}\sum_{t=1}^{n}\left|\frac{y_t - \hat{y}_t}{y_t}\right|$$ (3.4)

$$\text{RMSE} = \sqrt{\frac{1}{n}\sum_{t=1}^{n}\left(y_t - \hat{y}_t\right)^2}$$ (3.5)

$$\text{MAE} = \frac{1}{n}\sum_{t=1}^{n}\left|y_t - \hat{y}_t\right|$$ (3.6)

Sebagai pembanding kritis digunakan peramal naif yang mengasumsikan APY esok
sama dengan APY hari ini, $\hat{y}_{t+1} = y_{t}$. Pembanding ini penting pada
deret keuangan yang persisten karena peramal sesederhana itu sering kali sulit
dikalahkan; selisih kinerja model terhadapnya menunjukkan kontribusi nyata
pembelajaran mesin. Sebagai analisis pelengkap disusun pula *confusion matrix*
arah pergerakan APY (naik atau tidak) beserta akurasi arah per protokol.

### 3.8.2 Perancangan Strategi Rotasi dan Backtesting

Eksperimen *backtesting* membandingkan tiga kelompok strategi. Pertama,
**Rotasi LSTM murni** mengalokasikan seluruh saldo setiap hari ke protokol
dengan prediksi APY esok hari tertinggi dari ensemble model tanpa saringan
apa pun, sehingga setiap pergantian peringkat prediksi langsung memicu
perpindahan. Kedua, strategi pasif *stake and hold* mendiamkan dana pada satu
protokol sepanjang periode uji, disimulasikan untuk masing-masing dari kelima
protokol. Ketiga, **Rotasi LSTM + ambang** memakai sinyal prediksi yang sama
namun dilengkapi dua kendali sadar-biaya, yaitu frekuensi *rebalancing*
setiap $k$ hari dan ambang histeresis $\delta$: perpindahan hanya dilakukan
apabila hari tersebut adalah hari *rebalancing* dan prediksi APY protokol
kandidat melebihi prediksi protokol yang sedang dipegang lebih dari $\delta$
poin persentase. Satuan poin persentase (pp) adalah selisih mutlak dua nilai
APY, bukan persentase relatif: dari APY 5,2% ke 5,6% selisihnya 0,4 pp,
sehingga ambang $\delta = 0{,}5$ pp berarti perpindahan baru dilakukan bila
prediksi kandidat unggul lebih dari setengah poin APY tahunan. Rotasi murni merupakan kasus khusus aturan ini dengan
$k = 1$ dan $\delta = 0$, sehingga selisih kinerja keduanya mengukur secara
langsung nilai tambah kendali sadar-biaya tersebut. Alur keputusan strategi
berambang disajikan pada Gambar 3.3.

![](figures/alur_strategi_rotasi.png)

Gambar 3.3: Alur keputusan harian strategi Rotasi LSTM + ambang

Nilai $\delta$ dan $k$ tidak ditetapkan sembarang, melainkan dipilih dari kisi
$\delta \in \{0; 0,1; 0,25; 0,5; 0,75; 1,0; 1,25; 1,5; 2,0; 3,0\}$ poin
persentase dan $k \in \{1, 2, 3, 5, 7, 14\}$ hari berdasarkan ROI
tahunan tertinggi pada simulasi periode validasi, kemudian dikunci
sebelum menyentuh periode uji. Kisi sengaja mencakup ambang nol, yang setara
dengan rotasi murni, sampai ambang yang sangat tinggi, agar eksplorasi
memperlihatkan bentuk kurva kinerja terhadap ambang dan bukan satu titik
saja. Apabila beberapa sel mencapai ROI validasi maksimum yang sama, seri
dipecahkan dengan aturan yang ditetapkan di muka: sel pertama dalam urutan
kisi, yaitu ambang terendah lalu frekuensi terendah, karena ambang yang lebih
tinggi hanya menambah pembatasan tanpa manfaat yang terbukti di validasi.
Setelah parameter dikunci, kisi ambang yang sama dijalankan kembali pada
periode uji semata sebagai analisis kepekaan pasca-hoc, bukan untuk memilih
ulang parameter. Prosedur dua tahap ini konsisten dengan prinsip pencegahan
*data snooping* pada Subbab 3.1 sehingga hasil pada periode uji merupakan
estimasi kinerja yang jujur.

Simulasi akrual meniru mekanisme protokol *lending* yang sesungguhnya. Bunga
dasar (`apyBase`) menempel otomatis pada saldo karena deposito diwakili token
berbunga, sehingga penarikan selalu mencakup pokok beserta bunga berjalan;
sedangkan insentif token (`apyReward`) harus dipanen dan ditukar ke USDC
sehingga dikenai faktor efisiensi panen $\eta = 0{,}99$ yang mewakili biaya
tukar dan gas klaim. APY riil yang menumbuhkan saldo dihitung pada Persamaan
(3.7), pertumbuhan saldo harian dengan bunga majemuk pada Persamaan (3.8),
dan seluruh saldo berpindah utuh ketika terjadi realokasi.

$$\text{APY}_{\text{riil}} = \text{APY}_{\text{base}} + \eta \cdot \text{APY}_{\text{reward}}$$ (3.7)

$$S_{t} = S_{t-1}\left(1 + \frac{\text{APY}_{\text{riil},t}}{100}\right)^{1/365}$$ (3.8)

Biaya transaksi dimodelkan sesuai sifat gas *blockchain* yang dibayar per
transaksi dan tidak proporsional terhadap nilai yang dipindahkan. Satu
perpindahan terdiri atas dua transaksi (penarikan dan penyetoran). Biaya
utama simulasi adalah biaya yang benar-benar dibayar pengguna pada hari
perpindahan, bukan angka asumsi. Untuk setiap hari $t$, seluruh transaksi
sukses ke kontrak Aave V3 Pool di Base diambil dari tabel
`base.transactions` Dune Analytics, biaya tiap transaksi dihitung sebagai
gas terpakai dikali harga gas ditambah biaya data L1, lalu dirata-ratakan;
biaya satu perpindahan pada hari $t$ adalah dua kali rata-rata itu
dikonversi ke dolar dengan harga ETH hari yang sama, Persamaan (3.13).
Biaya utama ini dipakai di seluruh pipeline: pemilihan parameter pada
periode validasi, tabel utama periode uji, eksplorasi ambang, dan analisis
sensitivitas. Aave V3 Pool dipilih sebagai proksi karena merupakan kontrak
*lending* dengan transaksi terbanyak di Base, sehingga rata-rata hariannya
stabil (median di atas 4.800 transaksi per hari). Data ditarik sekali dan
disimpan sebagai berkas lokal, sama seperti data APY. Empat skenario
pembanding melengkapinya: tanpa biaya sebagai batas atas yang
memperlihatkan nilai sinyal prediksi itu sendiri; biaya riil termurah dan
termahal, yaitu persentil ke-10 dan ke-90 biaya transaksi hari itu, yang
mewakili pengguna yang sabar menunggu gas murah dan pengguna yang membayar
mahal; serta biaya tetap US$0,30 per perpindahan (dua kali asumsi US$0,15
per transaksi menurut Base, 2026 dan Thibault et al., 2022) sebagai skenario
pesimis yang mewakili hari lonjakan gas atau jaringan yang jauh lebih mahal
daripada Base. Modal awal simulasi ditetapkan US$10.000 sesuai rancangan
proposal.

$$c_{t} = 2 \cdot \bar{f}_{t} \cdot P_{\text{ETH},t}$$ (3.13)

dengan $\bar{f}_{t}$ rata-rata biaya per transaksi (dalam ETH) ke Aave V3
Pool pada hari $t$ dan $P_{\text{ETH},t}$ harga ETH dalam dolar pada hari
yang sama; skenario termurah dan termahal mengganti $\bar{f}_{t}$ dengan
persentil ke-10 dan ke-90 hari itu.

Di luar tiga kelompok strategi eksperimen tersebut, disertakan dua pembanding
tambahan, yaitu strategi basket yang membagi rata dana ke lima protokol dan
strategi rotasi naif yang berpindah mengikuti APY aktual tertinggi kemarin
dengan aturan kendali yang sama seperti Rotasi LSTM + ambang. Rotasi naif
berperan sebagai kontrol eksperimen: apabila Rotasi LSTM mengunggulinya, keunggulan tersebut bersumber dari kemampuan
prediksi model dan bukan sekadar dari gagasan rotasi itu sendiri. Evaluasi
kinerja menggunakan ROI pada Persamaan (3.9) (Fabozzi & Drake, 2010), ROI
tahunan pada Persamaan (3.10), *Sharpe Ratio* tahunan pada
Persamaan (3.11) dengan asumsi suku bunga bebas risiko nol (Sharpe, 1994),
dan *Maximum Drawdown* pada Persamaan (3.12) (Magdon-Ismail, Atiya, Pratap, &
Abu-Mostafa, 2004).

$$\text{ROI} = \frac{V_{\text{akhir}} - V_{\text{awal}}}{V_{\text{awal}}} \times 100\%$$ (3.9)

$$\text{ROI}_{\text{tahunan}} = \left[\left(\frac{V_{\text{akhir}}}{V_{\text{awal}}}\right)^{365/H} - 1\right] \times 100\%$$ (3.10)

$$\text{Sharpe} = \frac{\bar{r}_d}{\sigma_d}\sqrt{365}$$ (3.11)

$$\text{MDD} = \min_{t}\left(\frac{S_t - \max_{\tau \le t} S_\tau}{\max_{\tau \le t} S_\tau}\right) \times 100\%$$ (3.12)

dengan $V$ nilai portofolio, $H$ panjang periode uji dalam hari, $\bar{r}_d$
dan $\sigma_d$ rerata serta simpangan baku imbal hasil harian, dan $S_t$
saldo pada hari ke-$t$. Ketahanan kesimpulan turut diuji melalui analisis
sensitivitas tiga dimensi, yaitu ukuran modal (US$100 sampai US$1.000.000)
pada biaya dinamis riil persentil ke-10, mean harian, dan persentil ke-90
Persamaan (3.13), efisiensi panen
insentif (100% sampai 90%), serta frekuensi *rebalancing* harian dan mingguan.

## 3.9 Ringkasan Metode Penelitian

Keterkaitan masukan, proses, keluaran, dan alat bantu pada setiap tahapan
penelitian dirangkum pada Tabel 3.4. Seluruh tahapan diimplementasikan dalam
tiga *notebook* Jupyter yang dieksekusi berurutan sehingga setiap angka pada
Bab IV dapat ditelusuri kembali ke sumbernya.

Tabel 3.4: Ringkasan metode penelitian

| Tahap | Masukan | Proses | Keluaran | Alat |
|---|---|---|---|---|
| Pengumpulan data | API DefiLlama, Dune Analytics | unduh riwayat 49 pool + 4 deret makro + biaya transaksi harian Aave Pool Base, arsip lokal | JSON mentah + CSV + manifes | Python, DuneSQL |
| Prapemrosesan | CSV mentah | kalender harian, interpolasi ≤7 hari, capping p99,5 | matriks APY & TVL bersih | pandas |
| Rekayasa fitur | matriks bersih | 10 fitur teknikal + target delta H+1 | matriks fitur per protokol | pandas, NumPy |
| Pembagian data | matriks fitur | pembagian tanggal, standardisasi, jendela kontinu | tensor latih/validasi/uji | scikit-learn |
| Pelatihan model | tensor latih & validasi | grid search 8 konfigurasi + ensemble 3 seed | 15 model `.keras` + prediksi | TensorFlow/Keras |
| Evaluasi prediksi | prediksi uji | MAPE, RMSE, MAE, akurasi, vs naif | tabel metrik + grafik | NumPy, Matplotlib |
| Pemilihan parameter strategi | prediksi validasi | kisi 10 ambang × 6 frekuensi, ROI validasi, pemecah seri di muka | ambang δ dan frekuensi k terkunci | pandas |
| Backtesting | prediksi uji + APY riil + biaya gas riil | simulasi 9 strategi, 5 skenario biaya, eksplorasi ambang, sensitivitas | tabel ROI/Sharpe/MDD + kurva ekuitas | pandas, Matplotlib |
