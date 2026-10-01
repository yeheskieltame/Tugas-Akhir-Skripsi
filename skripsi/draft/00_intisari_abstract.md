# INTISARI

**PENERAPAN MODEL LSTM UNTUK OPTIMALISASI STRATEGI YIELD FARMING PADA
DECENTRALIZED FINANCE**

Oleh: Yeheskiel Yunus Tame (71220903)

Imbal hasil (APY) protokol *lending* pada ekosistem *Decentralized Finance*
berfluktuasi setiap hari mengikuti dinamika pemanfaatan likuiditas, sehingga
protokol yang memberikan imbal hasil tertinggi terus berganti. Strategi
pasif yang menempatkan dana di satu protokol (*stake and hold*) melewatkan
imbal hasil yang lebih baik di protokol lain, sementara strategi pemindahan
dana di industri masih reaktif tanpa komponen prediktif. Penelitian ini
bertujuan membangun model prediksi APY harian berbasis *Long Short-Term
Memory* (LSTM) dan menguji apakah prediksinya dapat menjadi strategi rotasi
yang mengungguli strategi pasif setelah biaya transaksi.

Model LSTM dilatih untuk lima *pool lending* USDC di jaringan Base (Aave V3,
Morpho, Compound V3, Moonwell, Fluid) dengan riwayat harian APY dan TVL dari
DefiLlama, target perubahan APY satu hari ke depan, pencarian kisi per
protokol, dan ensemble tiga model. Prediksi menggerakkan strategi rotasi
dengan kendali histeresis sadar-biaya yang parameternya dipilih pada periode
validasi, lalu diuji melalui *backtesting* 183 hari dengan biaya transaksi
riil harian terhadap rotasi LSTM murni, *stake and hold* tiap protokol,
rotasi LSTM berambang, basket rata, dan rotasi naif.

Akurasi prediksi mencapai 82,5% sampai 91,9%, melampaui sasaran 70% pada
seluruh protokol. Dengan biaya riil, rotasi murni menghasilkan ROI total
2,69% dalam 183 hari (5,44% tahunan, 34 perpindahan) dan rotasi berambang
2,64% (5,33% tahunan, dua perpindahan), keduanya mengungguli strategi pasif
terbaik (2,61%, 5,26% tahunan), rotasi naif (5,05%), dan basket rata
(4,28%). Rotasi berambang ditetapkan sebagai strategi final karena
keunggulan rotasi murni tipis, terbalik pada periode validasi, dan rentan
terhadap kenaikan biaya, sedangkan rotasi berambang tetap di atas strategi
pasif terbaik pada setiap skenario biaya dan modal. Penelitian ini
membuktikan bahwa strategi aktif berbasis prediksi LSTM mampu mengungguli
strategi pasif.

Kata-kata kunci: DeFi, yield farming, LSTM, prediksi APY, strategi rotasi,
Base

# ABSTRACT

**APPLICATION OF LSTM MODEL FOR YIELD FARMING STRATEGY OPTIMIZATION IN
DECENTRALIZED FINANCE**

By: Yeheskiel Yunus Tame (71220903)

Lending protocol yields (APY) in Decentralized Finance fluctuate daily with
liquidity utilization, so the protocol offering the highest yield keeps
changing. A passive strategy that parks funds in one protocol (stake and
hold) misses better yields elsewhere, while fund-moving strategies in the
industry remain reactive without a predictive component. This research
builds a daily APY prediction model based on Long Short-Term Memory (LSTM)
and tests whether its predictions can drive an asset rotation strategy that
outperforms passive strategies after transaction costs.

LSTM models were trained for five USDC lending pools on the Base network
(Aave V3, Morpho, Compound V3, Moonwell, Fluid) using daily APY and TVL
history from DefiLlama, with next-day APY change as the target,
per-protocol grid search, and a three-model ensemble. The predictions drive
a rotation strategy with a cost-aware hysteresis control whose parameters
were selected on the validation period, then evaluated in a 183-day
backtest with real daily transaction costs against pure LSTM rotation,
stake-and-hold on each protocol, threshold-gated LSTM rotation, an
equal-weight basket, and naive rotation.

Prediction accuracy reached 82.5% to 91.9%, exceeding the 70% target on all
protocols. Under real costs, pure rotation returned a total ROI of 2.69%
over 183 days (5.44% annualized, 34 switches) and threshold-gated rotation
2.64% (5.33% annualized, two switches), both outperforming the best passive
strategy (2.61%, 5.26% annualized), naive rotation (5.05%), and the
equal-weight basket (4.28%). Threshold-gated rotation is adopted as the
final strategy because the edge of pure rotation is thin, reversed on the
validation period, and exposed to rising fees, while the gated strategy
stayed above the best passive strategy in every cost and capital scenario.
This research demonstrates that an active strategy based on LSTM
predictions can outperform passive strategies.

Keywords: DeFi, yield farming, LSTM, APY prediction, rotation strategy, Base
