# INTISARI

**PENERAPAN MODEL LSTM UNTUK OPTIMALISASI STRATEGI YIELD FARMING PADA
DECENTRALIZED FINANCE**

Oleh: Yeheskiel Yunus Tame (71220903)

Imbal hasil (APY) protokol *lending* pada ekosistem *Decentralized Finance*
berfluktuasi harian mengikuti *utilization rate*, sehingga protokol yang
memberikan imbal hasil tertinggi terus berganti. Strategi pasif yang
menempatkan dana di satu protokol (*stake and hold*) melewatkan imbal hasil
yang lebih baik di protokol lain, sementara strategi pemindahan dana di
industri masih reaktif tanpa komponen prediktif. Penelitian ini membangun
model prediksi APY harian berbasis *Long Short-Term Memory* (LSTM) dan
menguji apakah rotasi berbasis prediksinya mengungguli strategi pasif
setelah biaya transaksi.

Model LSTM dilatih untuk lima *pool lending* USDC di jaringan Base (Aave V3,
Morpho, Compound V3, Moonwell, Fluid) dengan riwayat harian APY dan TVL dari
DefiLlama, target perubahan APY satu hari ke depan, *grid search* per
protokol, dan *ensemble* tiga *seed*. Prediksi menggerakkan rotasi LSTM
berambang, yang ambang histeresis *δ* dan interval *rebalancing k*-nya dipilih
pada periode validasi, serta rotasi LSTM murni yang setiap hari berpindah ke
protokol dengan prediksi tertinggi. Keduanya diuji melalui *backtesting* 183
hari dengan biaya transaksi riil harian dari *smart contract* Aave V3 Pool terhadap
*stake and hold* tiap protokol, *basket* rata, dan rotasi naif.

Akurasi prediksi mencapai 82,5% sampai 91,9%, melampaui sasaran 70% pada
seluruh protokol. Dengan biaya riil, rotasi LSTM murni menghasilkan ROI
total 2,69% dalam 183 hari (5,44% tahunan, 34 perpindahan) dan rotasi LSTM
berambang 2,64% (5,33% tahunan, 2 perpindahan), keduanya mengungguli
strategi pasif terbaik (2,61%, 5,26% tahunan), rotasi naif (5,05% tahunan), dan
*basket* rata (4,28% tahunan). Rotasi LSTM berambang dengan *δ* = 0,5 poin persentase
dan *k* = 14 hari ditetapkan sebagai strategi final karena keunggulan rotasi
murni tipis, terbalik pada validasi, dan rentan terhadap kenaikan biaya,
sedangkan rotasi berambang tidak pernah di bawah strategi pasif terbaik pada
semua skenario biaya dan modal. Prediksi LSTM memperbaiki rotasi reaktif dan
mengungguli strategi pasif walaupun MAPE *naive forecast* sedikit lebih rendah.

Kata-kata kunci: DeFi, *yield farming*, LSTM, prediksi APY, strategi rotasi,
Base

# ABSTRACT

**APPLICATION OF LSTM MODEL FOR YIELD FARMING STRATEGY OPTIMIZATION IN
DECENTRALIZED FINANCE**

By: Yeheskiel Yunus Tame (71220903)

Lending protocol yields (APY) in Decentralized Finance fluctuate daily with
liquidity utilization, so the protocol offering the highest yield keeps
changing. A passive strategy that parks funds in one protocol (stake and
hold) misses better yields elsewhere, while industry fund-moving strategies
remain reactive. This research builds a Long Short-Term Memory (LSTM) daily
APY prediction model and tests whether it can drive a rotation strategy
that beats passive strategies after transaction costs.

LSTM models were trained for five USDC lending pools on the Base network
(Aave V3, Morpho, Compound V3, Moonwell, Fluid) on daily DefiLlama APY and
TVL history, with next-day APY change as the target, per-protocol grid
search, and a three-seed ensemble. The predictions drive a threshold-gated
LSTM rotation, whose hysteresis threshold *δ* and rebalancing interval *k* were
selected on validation data, and a pure LSTM rotation that moves daily to
the highest forecast. Both were backtested over 183 days with real daily
fees from the Aave V3 Pool contract against stake and hold on each
protocol, an equal-weight basket, and naive rotation.

Prediction accuracy reached 82.5% to 91.9%, exceeding the 70% target on all
protocols. Under real costs, pure LSTM rotation returned 2.69% total ROI
over 183 days (5.44% annualized, 34 switches) and threshold-gated LSTM
rotation 2.64% (5.33% annualized, 2 switches), both outperforming the
best passive strategy (2.61%, 5.26% annualized), naive rotation (5.05% annualized),
and the equal-weight basket (4.28% annualized). Threshold-gated LSTM rotation with
*δ* = 0.5 percentage points and *k* = 14 days is adopted as the final strategy
because pure rotation’s edge is thin, reversed on validation, and exposed
to rising fees, while the gated strategy never fell below the best passive
strategy in any cost or capital scenario. These results show that LSTM
predictions improve on reactive rotation and beat passive strategies,
although the naive forecaster has slightly lower MAPE.

Keywords: DeFi, yield farming, LSTM, APY prediction, rotation strategy, Base
