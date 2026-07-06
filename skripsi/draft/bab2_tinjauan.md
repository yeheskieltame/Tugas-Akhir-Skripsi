# BAB II TINJAUAN PUSTAKA DAN DASAR TEORI

## 2.1 Tinjauan Pustaka

Bagian ini meninjau lima penelitian terdahulu yang paling relevan dengan
topik penelitian, mencakup dinamika suku bunga protokol *lending*,
pemanfaatan LSTM pada peramalan pasar keuangan, prediksi pasar kripto,
agregator imbal hasil, serta peramalan aktivitas DeFi. Setiap tinjauan
diakhiri dengan penegasan perbedaan terhadap penelitian ini, dan keseluruhan
posisinya dirangkum pada Subbab 2.1.6.

### 2.1.1 Dinamika Suku Bunga pada Protokol Lending

Gudgeon, Werner, Perez, dan Knottenbelt (2020) meneliti mekanisme penetapan
suku bunga pada protokol pasar dana pinjaman (*protocols for loanable
funds*) yang menjadi fondasi ekosistem *lending* DeFi, dengan studi empiris
pada Compound, Aave, dan dYdX. Penelitian tersebut menunjukkan bahwa suku
bunga ditetapkan secara algoritmis sebagai fungsi dari tingkat pemanfaatan
likuiditas (*utilization rate*), sehingga imbal hasil penyedia dana berubah
dinamis mengikuti pasang surut permintaan pinjaman. Temuan penting lainnya
adalah pasar dana pinjaman antar protokol belum sepenuhnya efisien, terlihat
dari selisih suku bunga antar protokol yang dapat bertahan cukup lama tanpa
segera tertutup arbitrase.

Temuan ketidakefisienan tersebut menjadi salah satu landasan kelayakan
penelitian ini: selisih imbal hasil antar protokol yang bertahan lama berarti
terdapat ruang keuntungan bagi strategi yang mampu berpindah ke protokol
yang tepat. Perbedaannya, Gudgeon, Werner, et al. (2020) berhenti pada
analisis deskriptif dan pengujian efisiensi pasar, sedangkan penelitian ini
melangkah ke pemodelan prediktif atas imbal hasil tersebut dan mengubah
prediksinya menjadi keputusan realokasi yang diuji secara ekonomis.

### 2.1.2 LSTM untuk Peramalan Pasar Keuangan

Fischer dan Krauss (2018) menerapkan jaringan LSTM untuk memprediksi
pergerakan saham anggota indeks S&P 500 dan membandingkannya dengan metode
tanpa memori seperti *random forest* dan regresi logistik. Hasilnya
menunjukkan LSTM mengungguli seluruh pembanding pada sebagian besar periode
karena kemampuannya menangkap ketergantungan temporal pada data keuangan
yang berderau. Penelitian tersebut menjadi salah satu bukti empiris awal
berskala besar bahwa arsitektur memori jangka panjang memberi nilai tambah
nyata pada domain keuangan.

Relevansi penelitian tersebut terletak pada validasi pilihan arsitektur LSTM
untuk deret keuangan, namun objek dan tugasnya berbeda dari penelitian ini.
Fischer dan Krauss (2018) memprediksi arah harga saham sebagai klasifikasi
biner pada pasar tradisional, sedangkan penelitian ini memprediksi nilai
imbal hasil protokol DeFi sebagai regresi dan menilai manfaatnya bukan dari
akurasi semata, melainkan dari kinerja strategi realokasi setelah biaya
transaksi.

### 2.1.3 Prediksi Pasar Kripto Jangka Pendek

Jaquart, Dann, dan Weinhardt (2021) menguji beragam model pembelajaran mesin,
termasuk LSTM, untuk memprediksi pergerakan harga Bitcoin pada horizon satu
menit hingga satu jam. Mereka menemukan bahwa pasar kripto dapat diprediksi
sedikit di atas peluang acak, dengan model berbasis memori berkinerja
terbaik, tetapi keuntungan strategi perdagangan yang dibangun di atasnya
habis tergerus biaya transaksi. Temuan tersebut menegaskan bahwa
keterprediksian statistis tidak otomatis berarti keuntungan ekonomis.

Penelitian ini mengambil pelajaran langsung dari temuan tersebut dengan
menjadikan biaya transaksi sebagai komponen inti perancangan strategi, bukan
sekadar catatan kaki evaluasi. Terdapat dua perbedaan mendasar: objek
prediksi penelitian ini adalah imbal hasil *lending* yang jauh lebih
persisten daripada harga aset, dan lingkungan eksekusinya adalah jaringan
*Layer-2* berbiaya sangat rendah yang justru dipilih agar kesimpulan Jaquart
et al. (2021) mengenai biaya tidak berulang.

### 2.1.4 Agregator Imbal Hasil di DeFi

Cousaert, Xu, dan Matsui (2022) menyusun sistematisasi pengetahuan atas
agregator imbal hasil (*yield aggregator*) seperti Yearn, Harvest, Idle, dan
Pickle, yang secara otomatis memindahkan dana pengguna antar protokol untuk
memaksimalkan imbal hasil. Studi tersebut memformalkan kerangka kerja umum
strategi *yield farming* dan menunjukkan bahwa strategi para agregator
bersifat reaktif berbasis aturan: dana dipindahkan berdasarkan imbal hasil
yang sedang teramati, bukan berdasarkan perkiraan imbal hasil yang akan
datang. Tidak ada komponen prediktif berbasis pembelajaran mesin dalam
strategi-strategi yang mereka telaah.

Celah itulah yang diisi penelitian ini: menggantikan logika reaktif "ikuti
imbal hasil kemarin" dengan logika antisipatif berbasis prediksi LSTM,
kemudian menguji apakah penggantian tersebut menghasilkan perbedaan kinerja
yang berarti. Strategi rotasi naif yang dijadikan pembanding pada penelitian
ini pada dasarnya adalah penyederhanaan strategi reaktif agregator, sehingga
perbandingan LSTM terhadapnya sekaligus menguji nilai tambah komponen
prediktif atas praktik industri yang berjalan.

### 2.1.5 Peramalan Aktivitas On-Chain pada Protokol DeFi

Jia, You, Luo, Liu, dan Sun (2026) membangun himpunan data 8,9 juta catatan
peristiwa *on-chain* dari empat protokol DeFi, termasuk Aave dan Morpho,
untuk meramalkan waktu dan jenis transaksi berikutnya menggunakan model
sekuensial dengan fungsi kerugian berbobot ketidakpastian. Penelitian
tersebut memperlihatkan bahwa aktivitas protokol DeFi mengandung pola
temporal yang dapat dipelajari model sekuensial modern dengan perbaikan
kesalahan prediksi yang substansial. Hal ini memperkuat premis bahwa data
deret waktu DeFi bukan derau murni.

Perbedaan dengan penelitian ini terletak pada tingkat dan tujuan
peramalannya. Jia et al. (2026) meramal peristiwa mikro (transaksi
individual) tanpa menghubungkannya dengan keputusan investasi, sedangkan
penelitian ini meramal besaran agregat (APY harian) yang langsung menjadi
dasar keputusan alokasi dana, lengkap dengan evaluasi keuntungan bersih
setelah biaya.

### 2.1.6 Posisi Penelitian

Ringkasan kelima tinjauan beserta posisi penelitian ini disajikan pada
Tabel 2.1. Benang merahnya, dinamika imbal hasil DeFi terbukti mengandung
struktur yang dapat dipelajari dan pasarnya belum sepenuhnya efisien, LSTM
terbukti efektif pada deret keuangan, namun strategi pemindahan dana yang
berjalan di industri masih reaktif tanpa komponen prediktif, dan penelitian
prediksi kripto sebelumnya memperingatkan bahwa biaya transaksi dapat
menghapus keuntungan. Penelitian ini menempati irisan yang belum tergarap:
prediksi APY lintas protokol *lending* dengan LSTM yang diterjemahkan menjadi
strategi rotasi sadar-biaya di jaringan *Layer-2*, dievaluasi ujung-ke-ujung
terhadap strategi pasif.

Tabel 2.1: Perbandingan penelitian terdahulu dengan penelitian ini

| Penelitian | Objek | Metode | Keluaran | Perbedaan utama |
|---|---|---|---|---|
| Gudgeon, Werner, et al. (2020) | suku bunga Compound, Aave, dYdX | analisis empiris | bukti ketidakefisienan pasar | tanpa prediksi & strategi |
| Fischer & Krauss (2018) | saham S&P 500 | LSTM klasifikasi arah | LSTM ungguli metode tanpa memori | pasar tradisional, klasifikasi |
| Jaquart et al. (2021) | harga Bitcoin | beragam ML jangka pendek | prediksi > acak, profit habis oleh biaya | harga (bukan APY), biaya CEX |
| Cousaert et al. (2022) | agregator yield (Yearn dkk.) | sistematisasi pengetahuan | strategi industri reaktif berbasis aturan | tanpa komponen prediktif |
| Jia et al. (2026) | peristiwa on-chain 4 protokol | model sekuensial | prediksi waktu/jenis transaksi | tingkat mikro, tanpa strategi investasi |
| **Penelitian ini** | **APY 5 pool lending USDC di Base** | **LSTM regresi + rotasi sadar-biaya** | **akurasi prediksi + ROI/Sharpe vs pasif** | **prediksi → keputusan → laba bersih** |

## 2.2 Landasan Teori

### 2.2.1 Blockchain dan Kontrak Pintar

*Blockchain* adalah buku besar digital terdistribusi yang mencatat transaksi
dalam blok-blok terangkai kriptografis secara kronologis, sehingga catatan
yang telah divalidasi jaringan tidak dapat diubah tanpa konsensus (Nakamoto,
2008). Ketiadaan otoritas pusat digantikan oleh mekanisme konsensus antar
simpul jaringan yang saling tidak percaya, dan properti inilah yang
memungkinkan sistem keuangan berjalan tanpa perantara konvensional. Di atas
lapisan pencatatan tersebut, *smart contract* atau kontrak pintar berperan
sebagai program yang tersimpan dan tereksekusi otomatis di blockchain ketika
kondisi yang diprogramkan terpenuhi (Zheng et al., 2020).

Dalam konteks penelitian ini, kontrak pintar adalah mesin yang menjalankan
seluruh mekanisme protokol *lending*: menerima simpanan, menyalurkan
pinjaman, menghitung bunga per detik, dan melayani penarikan tanpa campur
tangan manusia. Sifat *permissionless* kontrak pintar juga yang memungkinkan
strategi realokasi otomatis diimplementasikan, karena perpindahan dana antar
protokol hanya memerlukan dua transaksi yang dapat dikirim oleh program.

### 2.2.2 Decentralized Finance dan Yield Farming

*Decentralized Finance* (DeFi) adalah ekosistem layanan keuangan yang
dibangun di atas blockchain publik dan kontrak pintar untuk mereplikasi
fungsi pasar keuangan tradisional secara terbuka dan tanpa perantara (Schär,
2021). Salah satu aktivitas investasi utamanya adalah *yield farming*, yaitu
strategi menyediakan likuiditas ke protokol DeFi — melalui *lending*,
penyediaan likuiditas, maupun *staking* — untuk memperoleh imbal hasil
berupa bunga, biaya transaksi, atau token imbalan, dengan tujuan
memaksimalkan imbal hasil tersesuaikan risiko (Harvey, Ramachandran, &
Santoro, 2021). Imbal hasil lazim dinyatakan sebagai *Annual Percentage
Yield* (APY), yaitu tingkat pengembalian tahunan yang telah memperhitungkan
bunga majemuk sebagaimana Persamaan (2.1).

$$\text{APY} = \left(1 + \frac{r}{n}\right)^{n} - 1$$ (2.1)

dengan $r$ tingkat bunga nominal tahunan dan $n$ frekuensi penggandaan per
tahun. Karena APY telah berbentuk tahunan majemuk, pertumbuhan saldo harian
dapat dihitung dengan menarik akar ke-365 dari faktor tahunannya,
sebagaimana digunakan pada Persamaan (3.8).

### 2.2.3 Protokol Lending: APY, TVL, dan Utilization Rate

Protokol *lending* mempertemukan penyedia dana dan peminjam melalui satu
kolam likuiditas bersama (*lending pool*) yang dikelola kontrak pintar,
sebagaimana diilustrasikan pada Gambar 2.1. Penyedia dana menyetorkan aset
dan menerima token berbunga yang mewakili klaim atas pokok beserta bunganya,
sementara peminjam mengambil pinjaman dengan menyerahkan agunan berlebih
(Bartoletti, Chiang, & Lluch-Lafuente, 2021). Ukuran skala protokol lazim
dinyatakan dengan *Total Value Locked* (TVL), yaitu nilai agregat seluruh
aset yang terkunci di dalam protokol.

![](figures/skema_lending_pool.png)

Gambar 2.1: Skema mekanisme lending pool

Variabel kunci penentu imbal hasil adalah *utilization rate* pada Persamaan
(2.2), yaitu rasio dana yang sedang dipinjam terhadap total dana di dalam
kolam. Suku bunga ditetapkan algoritmis sebagai fungsi menaik dari
*utilization*: semakin besar porsi dana yang terpakai, semakin tinggi bunga
yang dibebankan ke peminjam dan semakin tinggi pula APY yang diterima
penyedia dana (Gudgeon, Werner, et al., 2020). Karena permintaan pinjaman
berubah-ubah mengikuti dinamika pasar, APY protokol *lending* berfluktuasi
setiap saat — inilah sumber variasi yang dipelajari model prediksi pada
penelitian ini.

$$U_t = \frac{B_t}{C_t + B_t}$$ (2.2)

dengan $B_t$ total dana yang dipinjam dan $C_t$ dana yang tersedia di kolam
pada waktu $t$.

### 2.2.4 Jaringan Layer-2 Base

Base adalah jaringan *Layer-2* Ethereum yang dibangun dengan teknologi
*optimistic rollup*, yaitu pendekatan penskalaan yang mengeksekusi transaksi
di luar rantai utama lalu mengunggah datanya secara terkompresi ke Ethereum,
dengan asumsi transaksi valid kecuali terbukti sebaliknya melalui mekanisme
*fraud proof* (Thibault, Sarry, & Hafid, 2022). Pendekatan ini memangkas
biaya transaksi hingga dua orde besaran dibandingkan jaringan utama
Ethereum, dengan biaya per transaksi di Base berada pada kisaran beberapa
sen dolar AS (Base, 2026). Waktu blok Base yang singkat, sekitar dua detik,
juga membuat konfirmasi transaksi praktis seketika untuk keperluan
realokasi dana.

Karakteristik biaya tersebut merupakan prasyarat ekonomis strategi yang
diusulkan penelitian ini. Pada jaringan utama Ethereum, biaya satu kali
perpindahan dana dapat mencapai puluhan dolar sehingga menghapus keuntungan
rotasi antar protokol; di Base, biaya yang sama hanya sepersepuluh ribu dari
selisih imbal hasil yang diperebutkan, sehingga kelayakan strategi
ditentukan oleh kualitas prediksi dan bukan oleh beban biayanya.

### 2.2.5 Long Short-Term Memory

*Long Short-Term Memory* (LSTM) adalah varian *Recurrent Neural Network*
(RNN) yang dirancang untuk mempelajari ketergantungan jangka panjang pada
data sekuensial tanpa mengalami masalah *vanishing gradient* yang menghambat
RNN standar (Hochreiter & Schmidhuber, 1997). Kemampuan tersebut diperoleh
dari sel memori dengan tiga gerbang pengatur aliran informasi, sebagaimana
diilustrasikan pada Gambar 2.2: gerbang lupa (*forget gate*) menentukan
bagian memori lama yang dibuang, gerbang masukan (*input gate*) menentukan
informasi baru yang disimpan, dan gerbang keluaran (*output gate*)
menentukan bagian memori yang diteruskan sebagai keluaran.

![](figures/sel_lstm.png)

Gambar 2.2: Struktur sel LSTM dengan tiga gerbang pengatur

Secara formal, dengan $x_t$ vektor masukan, $h_{t-1}$ keluaran langkah
sebelumnya, $c_t$ status sel, $W$ matriks bobot, $b$ vektor bias, $\sigma$
fungsi sigmoid, dan $\odot$ perkalian per elemen, operasi satu sel LSTM
dirumuskan pada Persamaan (2.3) sampai (2.8) (Hochreiter & Schmidhuber,
1997).

$$f_t = \sigma\left(W_f \cdot [h_{t-1}, x_t] + b_f\right)$$ (2.3)

$$i_t = \sigma\left(W_i \cdot [h_{t-1}, x_t] + b_i\right)$$ (2.4)

$$\tilde{c}_t = \tanh\left(W_c \cdot [h_{t-1}, x_t] + b_c\right)$$ (2.5)

$$c_t = f_t \odot c_{t-1} + i_t \odot \tilde{c}_t$$ (2.6)

$$o_t = \sigma\left(W_o \cdot [h_{t-1}, x_t] + b_o\right)$$ (2.7)

$$h_t = o_t \odot \tanh(c_t)$$ (2.8)

Dua teknik pendamping digunakan agar model berkapasitas terbatas ini
belajar dengan stabil pada data yang relatif sedikit. *Dropout* menonaktifkan
sebagian neuron secara acak selama pelatihan untuk mencegah ko-adaptasi dan
*overfitting* (Srivastava, Hinton, Krizhevsky, Sutskever, & Salakhutdinov,
2014), sedangkan perataan prediksi beberapa model identik yang dilatih
dengan inisialisasi berbeda (*ensemble averaging*) meredam keragaman hasil
antar pelatihan.

### 2.2.6 Peramalan Deret Waktu Keuangan dan Baseline Naif

Deret waktu keuangan umumnya sangat persisten: nilai hari ini adalah
informasi terkuat mengenai nilai esok, sehingga deret berperilaku mendekati
*random walk* yang perubahannya sulit diprediksi. Konsekuensi praktisnya,
peramal naif yang sekadar mengulang nilai terakhir, $\hat{y}_{t+1} = y_t$,
menjadi pembanding yang sangat sulit dikalahkan pada metrik galat, dan
setiap klaim keunggulan model harus selalu diukur relatif terhadapnya
(Hyndman & Koehler, 2006). Evaluasi yang tidak menyertakan baseline naif
berisiko menyimpulkan kemampuan prediksi yang sebenarnya hanyalah
persistensi data.

Pada aplikasi investasi, kualitas peramal tidak berhenti pada metrik galat.
Sebuah model dapat kalah tipis pada rerata galat namun unggul dalam
mengenali perubahan besar yang menggeser peringkat antar aset, dan justru
pengenalan perubahan itulah yang menentukan kualitas keputusan alokasi
(Fischer & Krauss, 2018; Jaquart et al., 2021). Oleh karena itu penelitian
ini mengevaluasi model pada dua tingkat sekaligus, yaitu akurasi prediksi
terhadap baseline naif dan kinerja ekonomis strategi yang dibangun di
atasnya terhadap strategi pasif.
