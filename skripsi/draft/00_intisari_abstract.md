# INTISARI

**PENERAPAN MODEL LSTM UNTUK OPTIMALISASI STRATEGI YIELD FARMING PADA
DECENTRALIZED FINANCE**

Oleh: Yeheskiel Yunus Tame (71220903)

Imbal hasil (APY) protokol *lending* pada ekosistem *Decentralized Finance*
berfluktuasi setiap hari mengikuti dinamika pemanfaatan likuiditas, sehingga
protokol yang memberikan imbal hasil tertinggi terus berganti. Strategi
pasif yang menempatkan dana di satu protokol (*stake and hold*) hampir
selalu melewatkan imbal hasil yang lebih baik di protokol lain, sementara
strategi pemindahan dana yang berjalan di industri masih bersifat reaktif
tanpa komponen prediktif. Penelitian ini bertujuan membangun model prediksi
APY harian berbasis *Long Short-Term Memory* (LSTM) dan menguji apakah
prediksi tersebut dapat diterjemahkan menjadi strategi rotasi aset yang
mengungguli strategi pasif setelah biaya transaksi.

Model LSTM dilatih untuk lima *pool lending* USDC di jaringan Base (Aave V3,
Morpho, Compound V3, Moonwell, Fluid) menggunakan riwayat harian APY dan TVL
dari DefiLlama, dengan target perubahan APY satu hari ke depan, pencarian
kisi konfigurasi per protokol, dan ensemble tiga model. Prediksi menjadi
dasar strategi rotasi dengan kendali histeresis sadar-biaya yang
parameternya dipilih pada periode validasi, kemudian diuji melalui
*backtesting* 183 hari dengan mekanisme akrual dan biaya gas yang meniru
kondisi nyata terhadap tiga kelompok strategi: rotasi LSTM murni tanpa
saringan, *stake and hold* pada tiap protokol, dan rotasi LSTM berambang
histeresis, ditambah basket rata dan rotasi naif sebagai pembanding.

Hasil pengujian menunjukkan akurasi prediksi 82,5% sampai 91,9%, melampaui
sasaran 70% pada seluruh protokol. Dengan biaya perpindahan riil harian di Base,
kedua strategi rotasi LSTM menempati peringkat teratas: rotasi murni
dengan ROI total 2,69% dalam 183 hari (5,44% tahunan, 34 perpindahan) dan
rotasi berambang 2,64% (5,33% tahunan, dua perpindahan), mengungguli
strategi pasif terbaik (2,61%, 5,26% tahunan), rotasi naif (5,05%), dan basket
rata (4,28%), serta bertahan unggul pada tiga skenario biaya riil dan
analisis sensitivitas; ambang histeresis terbukti berperan sebagai pengaman
saat biaya tinggi, bukan penambah hasil pada jaringan semurah Base. Penelitian ini membuktikan bahwa
strategi aktif berbasis prediksi LSTM mampu mengungguli strategi pasif.

Kata-kata kunci: DeFi, yield farming, LSTM, prediksi APY, strategi rotasi,
Base

# ABSTRACT

**APPLICATION OF LSTM MODEL FOR YIELD FARMING STRATEGY OPTIMIZATION IN
DECENTRALIZED FINANCE**

By: Yeheskiel Yunus Tame (71220903)

Lending protocol yields (APY) in Decentralized Finance fluctuate daily
following liquidity utilization dynamics, so the protocol offering the
highest yield changes over time. A passive strategy that parks funds in a
single protocol (stake and hold) almost always misses better yields
elsewhere, while fund-moving strategies deployed in the industry remain
reactive without any predictive component. This research aims to build a
daily APY prediction model based on Long Short-Term Memory (LSTM) and to
test whether its predictions can be translated into an asset rotation
strategy that outperforms passive strategies after transaction costs.

LSTM models were trained for five USDC lending pools on the Base network
(Aave V3, Morpho, Compound V3, Moonwell, Fluid) using daily APY and TVL
history from DefiLlama, with next-day APY change as the target, per-protocol
grid search, and a three-model ensemble. The predictions drive a rotation
strategy with a cost-aware hysteresis control whose parameters were selected
on the validation period, then evaluated through a 183-day backtest with
accrual mechanics and gas costs mimicking real conditions across three
strategy groups: unfiltered pure LSTM rotation, stake-and-hold on each
protocol, and threshold-gated LSTM rotation, plus an equal-weight basket
and naive rotation as benchmarks.

The results show prediction accuracy of 82.5% to 91.9%, exceeding the 70%
target on all protocols. Under actual daily switching costs on Base, the two LSTM
rotation strategies ranked first and second: pure rotation with a total
ROI of 2.69% over 183 days (5.44% annualized, 34 switches) and
threshold-gated rotation at 2.64% (5.33% annualized, two switches), both
outperforming the best passive strategy (2.61%, 5.26% annualized), naive
rotation (5.05%), and an equal-weight basket (4.28%), and remaining ahead
under three real-fee scenarios and the sensitivity analyses; the hysteresis
threshold acts as protection when fees are high rather than a source of
extra return on a network as cheap as Base. This research demonstrates that an active
strategy based on LSTM predictions can outperform passive strategies on a
low-cost network.

Keywords: DeFi, yield farming, LSTM, APY prediction, rotation strategy, Base
