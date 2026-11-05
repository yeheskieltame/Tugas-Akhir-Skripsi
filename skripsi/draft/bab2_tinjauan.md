# BAB II TINJAUAN PUSTAKA DAN DASAR TEORI

## 2.1 Tinjauan Pustaka

Bagian ini meninjau enam penelitian terdahulu yang paling relevan dengan
topik penelitian, mencakup model dan efisiensi suku bunga protokol
*lending*, perilaku suku bunga *lending* saat tekanan pasar, pemanfaatan LSTM
pada peramalan harga mata uang kripto, prediksi pasar kripto jangka pendek,
*yield aggregator*, serta peramalan aktivitas *on-chain* pada protokol
DeFi. Keenam penelitian tersebut dipilih karena masing-masing menyentuh satu
komponen penelitian ini, yaitu objek imbal hasil, model prediksi, biaya
transaksi, atau penerapan strategi. Setiap tinjauan diakhiri dengan penegasan
perbedaan terhadap penelitian ini, dan keseluruhan posisinya dirangkum pada
Subbab 2.1.7.

### 2.1.1 Model dan Efisiensi Suku Bunga Protokol Lending

Gudgeon et al. [-@gudgeon2020] meneliti *protocols for loanable funds* secara empiris pada Compound, Aave, dan dYdX untuk pasar
DAI, ETH, dan USDC. Mereka mengelompokkan model suku bunga yang dipakai
protokol menjadi model linear, non-linear, dan *kinked*, dengan suku bunga
pinjaman sebagai fungsi *utilization rate*, dan
mendapati bahwa suku bunga yang terealisasi cenderung berkumpul di sekitar
titik *kink* model *kinked*. Pada Compound, kondisi tanpa arbitrase
*Uncovered Interest Parity* umumnya tidak terpenuhi, sehingga pasar yang
terkait dengan protokol tersebut relatif tidak efisien dan pelaku pasar belum
tentu bereaksi optimal terhadap insentif suku bunga. Mereka juga menemukan
bahwa suku bunga pinjaman antarprotokol saling memengaruhi, dengan Compound
tampak memengaruhi suku bunga pinjaman pada protokol lain yang lebih kecil.

Pasar yang relatif tidak efisien membuka kemungkinan bahwa protokol dengan
imbal hasil tertinggi tidak selalu sama, sehingga dana yang berpindah ke
protokol yang tepat dapat memperoleh imbal hasil lebih tinggi. Data penelitian
ini menunjukkan hal tersebut: selama 618 hari dengan data lengkap kelima protokol,
tidak ada protokol yang menjadi tertinggi lebih dari 41% hari (Subbab 4.2).
Perbedaannya, Gudgeon et al. [-@gudgeon2020] berhenti pada taksonomi model suku bunga,
analisis likuiditas, dan pengujian efisiensi pasar, sedangkan penelitian ini
melangkah ke pemodelan prediktif atas imbal hasil dan mengubah prediksinya
menjadi keputusan realokasi yang diuji secara ekonomis.

### 2.1.2 Suku Bunga Lending saat Tekanan Pasar

Heimbach et al. [-@heimbach2023] meneliti dampak peristiwa
Merge Ethereum beserta intervensi *governance* yang membatasi kemampuan
pengguna untuk meminjam pada dua protokol *lending* terbesar di Ethereum, yaitu
Aave dan Compound. Hasilnya, suku bunga pinjaman sangat bergejolak dan
melonjak hingga dua orde besaran, dan pada waktu tertentu dana yang dipinjam
mencapai 100% dana yang tersedia. Meskipun demikian, tidak terjadi lonjakan
likuidasi massal ataupun pinjaman yang tidak tertagih. Mereka juga menjadi
yang pertama mengukur *hard-fork arbitrage*, yaitu keuntungan dari memegang
utang dalam token asli *blockchain* ketika terjadi *hard fork*.

Temuan tersebut memperlihatkan bahwa suku bunga *lending* dapat berubah
sangat besar dalam waktu singkat ketika hampir seluruh dana di *pool*
dipinjam, sehingga pola masa lalu tidak selalu berlaku pada masa depan.
Perbedaannya, Heimbach et al. [-@heimbach2023] menganalisis satu peristiwa ekstrem
secara deskriptif pada *mainnet* Ethereum, sedangkan penelitian ini
meramalkan APY harian lima *pool* USDC di Base dan menilai keputusan alokasi
yang dibangun di atas ramalan tersebut. Periode uji penelitian ini tidak
memuat peristiwa sebesar itu, sehingga perilaku strategi pada tekanan ekstrem
menjadi keterbatasan yang dibahas pada Bab IV.

### 2.1.3 LSTM untuk Peramalan Harga Mata Uang Kripto

Priadinata et al. [-@priadinata2025] membandingkan
tiga arsitektur *deep learning*, yaitu LSTM, GRU, dan Bi-LSTM, untuk
meramalkan harga Bitcoin, Ethereum, dan Binance Coin dari data historis
univariat. Evaluasi dilakukan dengan metrik regresi RMSE dan MAPE serta
dengan klasifikasi pergerakan harga ke dalam lima kelas, dari sangat
*bearish* sampai sangat *bullish*, menggunakan *confusion matrix*. GRU
berkinerja terbaik untuk Bitcoin dengan MAPE 1,18%, sedangkan Bi-LSTM
berkinerja terbaik untuk Ethereum dan Binance Coin dengan MAPE 1,16% dan
1,08%. Namun, akurasi terbaik klasifikasi pergerakan harga lima kelas hanya
50% sampai 55%, dan penulisnya menilai akurasi klasifikasi secara keseluruhan
masih rendah.

Kesenjangan antara MAPE yang kecil dan akurasi pergerakan yang rendah
menunjukkan bahwa galat prediksi yang kecil belum tentu berarti model mampu
menangkap perubahan. Perbedaannya, objek Priadinata et al. [-@priadinata2025] adalah harga
token dan evaluasinya berhenti pada metrik galat dan klasifikasi, sedangkan
penelitian ini meramalkan APY protokol *lending* sebagai regresi. Manfaat
model pada penelitian ini juga dinilai dari kinerja strategi realokasi
setelah biaya transaksi, bukan dari akurasi semata.

### 2.1.4 Prediksi Pasar Kripto Jangka Pendek

Jaquart et al. [-@jaquart2021] menguji enam model *machine learning*, termasuk LSTM
dan GRU, untuk memprediksi pergerakan pasar Bitcoin pada horizon satu sampai
enam puluh menit dengan fitur teknikal, berbasis *blockchain*, sentimen, dan
aset. Semua model melampaui *random classifier*, dengan *recurrent neural network* dan *gradient boosting classifier* paling sesuai untuk tugas
tersebut, dan keterprediksian meningkat pada horizon yang lebih panjang.
Namun, strategi perdagangan *long-short* berbasis kuantil yang menghasilkan
hingga 39% per bulan sebelum biaya transaksi justru merugi setelah biaya
transaksi diperhitungkan karena periode kepemilikannya sangat pendek. Temuan
tersebut menegaskan bahwa keterprediksian statistis tidak otomatis berarti
keuntungan ekonomis.

Penelitian ini mengambil pelajaran langsung dari temuan tersebut dengan
menjadikan biaya transaksi sebagai komponen inti perancangan strategi, bukan
sekadar catatan kaki evaluasi. Terdapat dua perbedaan mendasar: objek
prediksi penelitian ini adalah imbal hasil *lending* yang jauh lebih
persisten daripada harga aset, dan lingkungan eksekusinya adalah jaringan
*Layer-2* Base. Jaquart et al. [-@jaquart2021] mengasumsikan biaya bolak-balik 30
basis poin per transaksi, sedangkan di Base satu perpindahan dana pada hari
biasa berbiaya sekitar satu sen dolar AS (Subbab 4.5.2).

### 2.1.5 Yield Aggregator di DeFi

Cousaert et al. [-@cousaert2022] menyusun *systematization of knowledge* (SoK) atas *yield aggregator* dan mempelajari
kerangka kerja umum strategi *yield farming* beserta analisis empirisnya.
Mereka membandingkan empat *yield aggregator* utama, yaitu Idle, Pickle, Harvest, dan
Yearn, serta menyistematisasi strategi dan model pendapatannya. *Pool* Earn
milik Yearn menyetorkan aset ke dYdX, Aave, atau Compound bergantung pada
tempat suku bunga tertinggi aset tersebut ditemukan, lalu memindahkan dana
secara otomatis ketika suku bunga antarprotokol berubah. Strategi
*Best-Yield* milik Idle serupa: strategi ini mencari suku bunga terbaik di
beberapa protokol *lending*, dan *rebalancing* aset dilakukan menurut
suku bunga penyedia yang didukung.

Dari deskripsi tersebut, strategi pemindahan dana para *yield aggregator* mengikuti
aturan atas suku bunga yang sedang berlaku, bukan prakiraan suku bunga yang
akan datang. Celah itulah yang diisi penelitian ini: menggantikan logika
reaktif "ikuti imbal hasil kemarin" dengan logika antisipatif berbasis
prediksi LSTM, kemudian menguji apakah penggantian tersebut menghasilkan
perbedaan kinerja yang berarti. Strategi rotasi naif yang dijadikan
pembanding pada penelitian ini pada dasarnya adalah penyederhanaan strategi reaktif *yield aggregator*, sehingga perbandingan LSTM terhadapnya sekaligus menguji
nilai tambah komponen prediktif atas praktik industri yang berjalan.

### 2.1.6 Peramalan Aktivitas On-Chain pada Protokol DeFi

Jia, You, Luo, Liu, dan Sun [-@jia2026] membangun *dataset* 8,9 juta catatan
peristiwa *on-chain* dari empat protokol, yaitu Uniswap V3, Aave, Morpho, dan
Pendle, lengkap dengan anotasi jenis transaksi, *timestamp*, dan *block height*.
Mereka mengusulkan *loss function Uncertainty Weighted Mean Squared Error*
(UWM) yang menambahkan suku regresi interval blok ke *objective function*
*temporal point process* (TPP). Eksperimen pada delapan arsitektur TPP dengan
*dataset* Pendle dan Uniswap V3 menunjukkan bahwa *loss function* tersebut
menurunkan galat prediksi waktu peristiwa rata-rata 56,41% dengan tetap
mempertahankan akurasi prediksi jenis peristiwa. Hal ini menunjukkan bahwa
peristiwa *on-chain* pada protokol DeFi mengandung pola temporal yang dapat
dipelajari model.

Perbedaan dengan penelitian ini terletak pada tingkat dan tujuan
peramalannya. Jia et al. [-@jia2026] meramalkan peristiwa mikro, yaitu waktu dan
jenis peristiwa individual, tanpa menghubungkannya dengan keputusan
investasi, dan Aave serta Morpho hanya menjadi bagian *dataset* tanpa
diramalkan. Penelitian ini meramalkan besaran agregat berupa APY harian yang
langsung menjadi dasar keputusan alokasi dana, lengkap dengan evaluasi
keuntungan bersih setelah biaya.

### 2.1.7 Posisi Penelitian

Ringkasan keenam tinjauan beserta posisi penelitian ini disajikan pada
Tabel 2.1. Benang merahnya, pasar *lending* DeFi relatif tidak efisien dan
suku bunganya dapat bergejolak besar, model LSTM dan variannya menghasilkan
galat harga yang kecil pada mata uang kripto tetapi lemah dalam menangkap
arah pergerakan, strategi pemindahan dana di industri masih berbasis aturan
atas suku bunga yang berlaku, dan penelitian prediksi kripto sebelumnya
memperingatkan bahwa biaya transaksi dapat menghapus keuntungan. Penelitian
ini menempati irisan yang belum tergarap: prediksi APY lintas protokol
*lending* dengan LSTM yang diterjemahkan menjadi strategi rotasi sadar-biaya
di jaringan *Layer-2*, dievaluasi *end-to-end* terhadap strategi pasif.

Tabel 2.1: Perbandingan penelitian terdahulu dengan penelitian ini

| Penelitian | Objek | Metode | Keluaran | Perbedaan utama |
|---|---|---|---|---|
| Gudgeon et al. [-@gudgeon2020] | suku bunga Compound, Aave, dYdX | analisis empiris | taksonomi model suku bunga; pasar relatif tidak efisien | tanpa prediksi & strategi |
| Heimbach et al. [-@heimbach2023] | suku bunga Aave & Compound saat Merge | analisis empiris peristiwa | suku bunga pinjaman melonjak hingga dua orde besaran | satu peristiwa ekstrem, deskriptif |
| Priadinata et al. [-@priadinata2025] | harga BTC, ETH, BNB | LSTM, GRU, Bi-LSTM | MAPE 1,08–1,18%; akurasi lima kelas 50–55% | harga (bukan APY), tanpa keputusan alokasi |
| Jaquart et al. [-@jaquart2021] | pergerakan Bitcoin 1–60 menit | enam model ML | melampaui *random classifier*; laba negatif setelah biaya | harga (bukan APY), biaya 30 bps |
| Cousaert et al. [-@cousaert2022] | *yield aggregator* Idle, Pickle, Harvest, Yearn | *systematization of knowledge* | strategi berbasis aturan atas suku bunga berlaku | tanpa prakiraan |
| Jia et al. [-@jia2026] | peristiwa *on-chain* 4 protokol | TPP + *loss function* UWM | galat waktu turun 56,41% (Pendle, Uniswap V3) | tingkat mikro, tanpa strategi investasi |
| **Penelitian ini** | **APY 5 *pool lending* USDC di Base** | **LSTM regresi + rotasi sadar-biaya** | **akurasi prediksi + ROI/*Sharpe ratio* terhadap pasif** | **prediksi → keputusan → laba bersih** |

## 2.2 Landasan Teori

### 2.2.1 Blockchain dan Smart Contract

DeFi dibangun di atas *distributed ledger technology* (DLT) sehingga tidak memerlukan bank atau perantara
terpusat lainnya [@auer2024]. Pada *settlement layer*,
DLT menjalankan protokol konsensus untuk menyepakati status sistem terkini
dan mereplikasi status tersebut ke seluruh *node* komputer yang tersebar
[@auer2024]. DLT seperti Ethereum juga menyediakan lingkungan
eksekusi bagi *smart contract*, yaitu program yang menjadi
komponen inti DeFi [@auer2024].

Pada DeFi, sebuah protokol menyediakan satu atau lebih layanan keuangan, dan
setiap layanan diimplementasikan sebagai fungsi program pada satu atau lebih
*smart contract* [@auer2024]. Pada protokol *lending*, bunga umumnya
diakru per detik dan dibayarkan per blok [@gudgeon2020].

Dalam konteks penelitian ini, *smart contract* adalah mesin yang menjalankan
seluruh mekanisme protokol *lending*: menerima simpanan, menyalurkan
pinjaman, mengakru bunga, dan melayani penarikan tanpa campur tangan manusia.
Sifat *permissionless smart contract* juga yang memungkinkan strategi
realokasi otomatis diimplementasikan. Perpindahan dana antarprotokol hanya
memerlukan dua transaksi, yaitu satu penarikan dan satu penyetoran, yang
dapat dikirim oleh program.

### 2.2.2 Decentralized Finance dan Yield Farming

*Decentralized Finance* (DeFi) adalah paradigma keuangan baru yang
memanfaatkan *distributed ledger technology* untuk menawarkan layanan
seperti *lending*, investasi, dan pertukaran aset kripto tanpa bergantung pada
perantara terpusat tradisional [@auer2024]. Alih-alih bertransaksi
dengan pihak lawan, pengguna DeFi berinteraksi dengan program yang menghimpun
sumber daya pengguna lain [@auer2024]. *Yield aggregator* berupaya
memaksimalkan nilai portofolio aset kripto dengan membandingkan imbal hasil
berbagai layanan keuangan di banyak protokol DeFi, dan konsep memindahkan
aset antarprotokol mengikuti strategi investasi yang dioptimalkan disebut
*yield farming* [@auer2024].

Imbal hasil protokol *lending* lazim dinyatakan sebagai *Annual Percentage
Yield* (APY), yaitu tingkat pengembalian tahunan yang telah memperhitungkan
bunga majemuk. APY berbeda dari tingkat bunga nominal karena bunga yang telah
diperoleh ikut berbunga pada periode berikutnya. Hubungan APY dengan tingkat bunga nominal tahunan dan
frekuensi penggandaannya didefinisikan pada Persamaan (2.1).

$$\text{APY} = \left(1 + \frac{r}{n}\right)^{n} - 1$$ (2.1)

dengan $r$ tingkat bunga nominal tahunan dan $n$ frekuensi penggandaan per
tahun. Karena APY telah berbentuk tahunan majemuk, pertumbuhan saldo harian
dapat dihitung dengan menarik akar ke-365 dari faktor tahunannya,
sebagaimana digunakan pada Persamaan (3.8).

### 2.2.3 Protokol Lending: TVL, Utilization Rate, dan Model Suku Bunga

Protokol *lending* mempertemukan penyedia dana dan peminjam melalui satu *lending pool* bersama yang dikelola *smart contract*,
sebagaimana diilustrasikan pada Gambar 2.1. Pada Compound, penyedia dana
menyetorkan token ke *smart contract* cToken dan menerima cToken sebagai tanda terima
simpanan; nilai tukar cToken naik mengikuti bunga simpanan yang terakru
sehingga bunga diterima saat penarikan [@saengchote2023]. Peminjam harus
lebih dulu menyetorkan token sebagai agunan dan menjaga *overcollateralization* agar posisinya tidak dilikuidasi [@saengchote2023]. Ukuran skala protokol lazim dinyatakan dengan *Total Value Locked*
(TVL), yang umumnya didefinisikan sebagai nilai total aset kripto yang
dikunci pengguna di suatu protokol [@auer2024].

![](figures/skema_lending_pool.png)

Gambar 2.1: Skema mekanisme *lending pool*

Variabel kunci penentu imbal hasil adalah *utilization rate*. Gudgeon et al. [-@gudgeon2020] mendefinisikan *utilization rate* sebagai rasio total pinjaman
terhadap simpanan bruto suatu pasar. Bila simpanan bruto diuraikan menjadi
dana yang sedang dipinjam ditambah dana yang masih tersedia di *pool*, *utilization rate* dituliskan sebagaimana Persamaan (2.2).

$$U_t = \frac{B_t}{C_t + B_t}$$ (2.2)

dengan $B_t$ dana yang dipinjam dan $C_t$ dana tersedia pada waktu $t$.

Gudgeon et al. [-@gudgeon2020] mengelompokkan model suku bunga protokol *lending*
menjadi model linear, non-linear, dan *kinked*, dengan suku bunga pinjaman
sebagai fungsi *utilization rate*. Saengchote [-@saengchote2023] menuliskan model suku
bunga Compound sebagai fungsi linear *kinked* pada Persamaan (2.3) dan suku
bunga simpanannya pada Persamaan (2.4). Ketika $U$ melewati ambang $U^*$ yang
mewakili *utilization rate* optimal atau sasaran, kemiringan suku bunga
pinjaman berubah dari $b$ ke $c$ yang lebih tinggi, sehingga peminjam
terdorong menahan pinjaman baru dan penyedia dana terdorong menambah modal
[@saengchote2023].

$$i_b = \begin{cases} a + bU, & U \le U^* \\ a + bU^* + c\,(U - U^*), & U > U^* \end{cases}$$ (2.3)

$$i_s = i_b\,(1 - \lambda)\,U$$ (2.4)

dengan $i_b$ suku bunga pinjaman, $i_s$ suku bunga simpanan, $U$ *utilization rate*, $a$ suku bunga dasar, $b$ dan $c$ kemiringan sebelum dan sesudah
titik *kink*, serta $\lambda$ *reserve factor*, yaitu porsi pendapatan bunga
yang disisihkan protokol sebagai cadangan.

Persamaan (2.4) menunjukkan bahwa suku bunga simpanan, yaitu imbal hasil yang
diterima penyedia dana, naik bersama suku bunga pinjaman dan *utilization rate*. Suku bunga disesuaikan setiap blok seiring berubahnya penawaran
dan permintaan token di *pool* [@saengchote2023]. Karena permintaan pinjaman
berubah-ubah mengikuti dinamika pasar, APY protokol *lending* berfluktuasi
setiap hari, dan inilah sumber variasi yang dipelajari model prediksi pada
penelitian ini.

### 2.2.4 Jaringan Layer-2 Base

Protokol *Layer-2* dirancang untuk memperbaiki laju, waktu, dan biaya
pemrosesan transaksi dengan meminimalkan pemakaian *main chain* yang
lambat dan mahal [@gangwal2023]. Salah satu
pendekatannya adalah *rollup*, yang mengeksekusi transaksi di luar *main chain* dalam *batch* dan memakai teknik kompresi data untuk mengurangi jejak
transaksi di *main chain* [@gangwal2023]. Pada *optimistic rollup*, *aggregator* mengeksekusi transaksi *off-chain* lalu menerbitkan data
transaksi terkompresi beserta *state root* baru ke *main chain*
tanpa *validity proof*, sedangkan *verifier* memantau data tersebut dan dapat
memulai fase *dispute* bila tidak sepakat [@thibault2022]. Penurunan
biaya transaksinya dibandingkan Ethereum diperkirakan sekitar sepuluh kali
lipat pada Optimism dan Arbitrum [@thibault2022].

Base adalah jaringan *Layer-2* yang menerbitkan transaksinya ke Ethereum
sebagai *Layer-1* (L1) [@base2026]. Setiap transaksi di Base terdiri atas dua
biaya, yaitu *L2 execution fee* untuk menjalankan transaksi di L2 dan *L1 security fee* sebagai estimasi biaya untuk menerbitkan transaksi di L1, dan
biaya L1 umumnya lebih tinggi daripada biaya L2 [@base2026]. Total biaya
satu transaksi dirumuskan oleh Base [-@base2026] sebagaimana Persamaan (2.5).

$$\text{totalFee} = \text{gasUsed} \cdot (\text{baseFee} + \text{priorityFee}) + \text{l1Fee} + \text{operatorFee}$$ (2.5)

dengan gasUsed jumlah *gas* yang terpakai, baseFee biaya dasar per unit *gas* di
L2, priorityFee biaya prioritas per unit *gas*, l1Fee biaya untuk menerbitkan
transaksi di L1, dan operatorFee komponen biaya operator.

Kedua komponen biaya utama tersebut tidak bergantung pada jumlah dana yang
dipindahkan, sehingga biaya yang sama lebih berat bagi modal kecil. Pada data
penelitian ini, satu perpindahan dana (satu penarikan dan satu penyetoran)
pada hari tipikal berbiaya sekitar US\$0,01 bila dihitung dari *mean* harian
biaya transaksi, yang didefinisikan pada Subbab 3.8.2 (hasilnya pada Subbab
4.5.2). Dengan biaya serendah itu, kelayakan strategi rotasi lebih
ditentukan oleh kualitas prediksi daripada oleh beban biaya, meskipun biaya
tetap diperhitungkan sebagai komponen inti *backtesting*.

### 2.2.5 Long Short-Term Memory

*Long Short-Term Memory* (LSTM) adalah varian *Recurrent Neural Network*
(RNN) yang diperkenalkan Hochreiter dan Schmidhuber [-@hochreiter1997] untuk mengatasi
lamanya pembelajaran informasi dalam interval waktu panjang melalui
*recurrent backpropagation*, yang terutama disebabkan oleh aliran balik galat
yang meluruh. LSTM menjembatani *time lag* yang panjang dengan menegakkan
*constant error flow* di dalam unit khusus, dan *multiplicative gate unit*
belajar membuka serta menutup akses ke *constant error flow* tersebut
[@hochreiter1997]. LSTM dan variannya kemudian menjadi jenis
RNN yang dominan [@chen2024] dan diterapkan,
antara lain, pada peramalan deret waktu keuangan [@mienye2024].

Formulasi LSTM yang lazim dipakai memiliki tiga *gate*, yaitu *input gate*, *forget gate*, dan *output gate*, yang mengatur *cell state* $c_t$ dan *hidden state* $h_t$
[@mienye2024], sebagaimana diilustrasikan pada Gambar 2.2. *Input gate* mengatur seberapa banyak masukan baru $x_t$ yang dituliskan ke *cell state*, *forget gate* menentukan seberapa banyak *cell state* sebelumnya $c_{t-1}$
yang dipertahankan, dan *output gate* menentukan seberapa banyak *cell state*
yang dipakai untuk menghitung *hidden state* [@mienye2024].
*Cell input* $g_t$ adalah nilai kandidat yang ditambahkan ke *cell state* setelah
dimodulasi oleh *input gate*.

![](figures/sel_lstm.png){width=85%}

Gambar 2.2: Struktur *cell* LSTM dengan tiga *gate* pengatur

Secara formal, operasi satu *cell* LSTM dirumuskan pada Persamaan (2.6) sampai
(2.11) [@mienye2024].

$$i_t = \sigma(W_{xi} x_t + W_{hi} h_{t-1} + b_i)$$ (2.6)

$$f_t = \sigma(W_{xf} x_t + W_{hf} h_{t-1} + b_f)$$ (2.7)

$$o_t = \sigma(W_{xo} x_t + W_{ho} h_{t-1} + b_o)$$ (2.8)

$$g_t = \tanh(W_{xg} x_t + W_{hg} h_{t-1} + b_g)$$ (2.9)

$$c_t = f_t \odot c_{t-1} + i_t \odot g_t$$ (2.10)

$$h_t = o_t \odot \tanh(c_t)$$ (2.11)

dengan $x_t$ vektor masukan, $h_{t-1}$ *hidden state* langkah sebelumnya,
$W$ matriks bobot, $b$ vektor bias, $\sigma$ fungsi sigmoid, $\tanh$ fungsi
tangen hiperbolik, dan $\odot$ perkalian per elemen.

Dua teknik pendamping digunakan agar model berkapasitas terbatas ini
belajar dengan stabil pada data yang relatif sedikit. *Dropout* lazim dipakai
untuk memperbaiki pelatihan dan generalisasi RNN; teknik ini membantu
mencegah *overfitting* dengan menyetel sebagian unit menjadi nol secara acak
selama pelatihan sehingga jaringan terdorong mempelajari fitur yang lebih
kukuh [@mienye2024]. Selain itu, penelitian ini merata-ratakan
prediksi beberapa model identik yang dilatih dengan inisialisasi berbeda (*ensemble averaging*) untuk
meredam keragaman hasil antarpelatihan.

### 2.2.6 Peramalan Deret Waktu dan Naive Baseline

Banyak deret waktu dalam aplikasi praktis, misalnya data pasar saham,
berperilaku sangat terintegrasi sehingga mendekati *random walk* [@hewamalage2023]. *Random walk* didefinisikan pada Persamaan
(2.12), dengan $\epsilon_t$ *white noise*, dan *naive forecast* yang mengulang
observasi terakhir didefinisikan pada Persamaan (2.13). Untuk *random walk*,
*naive forecast* adalah peramalan terbaik secara teoretis, dan metode yang lebih
kompleks tidak memiliki daya prediksi sejati melebihinya [@hewamalage2023].

$$y_{t+1} = y_t + \epsilon_t$$ (2.12)

$$\hat{y}_{t+1} = y_t$$ (2.13)

Pada deret semacam itu, *naive forecast* adalah pembanding yang sederhana
tetapi kompetitif, dan tanpa membandingkan dengan *naive forecast*, kualitas
model yang lebih kompleks tidak dapat dinilai secara bermakna [@hewamalage2023]. Model yang lebih kompleks pun biasanya mengikuti deret dengan cara
yang sama seperti *naive forecast*, dan perbaikannya sering hanya beberapa
persen [@hewamalage2023]. Hewamalage et al. [-@hewamalage2023] juga menguraikan
dua skema evaluasi yang lazim, yaitu evaluasi dengan *fixed origin* dan *rolling origin*; pada skema *rolling origin*,
*forecast origin* digeser sehingga terbentuk beberapa periode uji.
Penelitian ini membagi data secara kronologis menjadi data latih, validasi,
dan uji (Subbab 3.6), dan seluruh metrik galat model selalu dibandingkan
dengan *naive forecast*.

Pada aplikasi investasi, kualitas peramal tidak berhenti pada metrik galat.
Priadinata et al. [-@priadinata2025] memperoleh MAPE harga harian sekitar 1%, tetapi
akurasi terbaik klasifikasi pergerakan harga lima kelas hanya 50% sampai
55%. Kesenjangan tersebut menunjukkan bahwa galat yang kecil belum tentu
berarti model mampu mengenali perubahan, padahal pengenalan perubahan yang
menggeser peringkat antarprotokol itulah yang menentukan kualitas keputusan
alokasi. Oleh karena itu, penelitian ini mengevaluasi model pada dua tingkat
sekaligus, yaitu akurasi prediksi terhadap *naive forecast* dan kinerja
ekonomis strategi yang dibangun di atasnya terhadap strategi pasif.

### 2.2.7 Sharpe Ratio

Kinerja strategi investasi perlu dinilai tidak hanya dari besarnya imbal
hasil, tetapi juga dari risiko yang menyertainya. Sharpe [-@sharpe1994] mendefinisikan
*Sharpe ratio* historis (*ex post*) sebagai rata-rata selisih imbal hasil per
satuan variabilitas historis selisih imbal hasil tersebut. Selisih imbal hasil
pada periode $t$ adalah imbal hasil dana dikurangi imbal hasil portofolio
atau sekuritas pembanding, sebagaimana Persamaan (2.14), dan *Sharpe ratio*
historis dirumuskan pada Persamaan (2.15) [@sharpe1994].

$$D_t = R_{F,t} - R_{B,t}$$ (2.14)

$$S_h = \frac{\bar{D}}{\sigma_D}$$ (2.15)

dengan $R_{F,t}$ imbal hasil dana pada periode $t$, $R_{B,t}$ imbal hasil
pembanding pada periode $t$, $\bar{D}$ rata-rata $D_t$ selama periode historis
$t = 1$ sampai $T$, dan $\sigma_D$ simpangan baku $D_t$ selama periode yang
sama. Bila pembandingnya adalah aset bebas risiko dengan imbal hasil nol,
selisih imbal hasil sama dengan imbal hasil strategi itu sendiri. Bentuk
tahunan dengan asumsi suku bunga bebas risiko nol yang dipakai penelitian ini
disajikan pada Persamaan (3.13).
