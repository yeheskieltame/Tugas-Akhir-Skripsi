---
title: "LSTM-Guided Yield Rotation Across USDC Lending Protocols on Base Network"
---

**Yeheskiel Yunus Tame^1)\*^, [Nama Dosen Pembimbing 1]^2)^, [Nama Dosen Pembimbing 2]^3)^**

^1,2,3)^ Informatics, Faculty of Information Technology, Universitas Kristen Duta Wacana, Yogyakarta, Indonesia

^1)^ yeheskielyunustame13@gmail.com, ^2)^ [email pembimbing 1]@ukdw.ac.id, ^3)^ [email pembimbing 2]@ukdw.ac.id

Submitted : [tanggal submit] | Accepted : xxxx | Published : xxxxx

**Abstract:** Lending protocol yields in decentralized finance change daily with liquidity utilization, so the protocol paying the highest annual percentage yield keeps changing, yet yield farming tools used in practice move funds reactively without any forecast. This study aims to test whether a Long Short-Term Memory (LSTM) forecast of next-day yield can drive a rotation strategy that beats passive holding on the Base network after real transaction cost. Daily yield and total value locked histories of five USDC lending pools on Base were collected from DefiLlama; one LSTM per protocol was trained on the next-day yield change with per-protocol grid search and a three-seed ensemble, and its predictions fed a cost-aware rotation rule whose threshold and rebalancing interval were chosen on a validation period and locked. A 183-day backtest compared pure LSTM rotation, threshold-gated LSTM rotation, holding each protocol, an equal-weight basket, and naive rotation, using per-switch costs computed from actual daily transaction fees to the Aave V3 Pool contract. Prediction accuracy reached 82.5% to 91.9% on all protocols. Under real cost, pure LSTM rotation earned 5.44% annualized (34 switches, total fee US$0.93) and threshold-gated rotation 5.33% (2 switches, US$0.03), both above the best hold (5.26%), naive rotation (5.05%), and the basket (4.28%). The threshold-gated configuration is adopted as the final strategy because the edge of pure rotation is thin, reversed on validation, and exposed to rising fees, while the gated strategy never fell below the best hold.

**Keywords:** Base network; decentralized finance; LSTM; rotation strategy; transaction cost; yield farming

## INTRODUCTION

Decentralized finance (DeFi) replaces financial intermediaries with smart contracts, and lending protocols are its largest primitive by locked value (Schär, 2021; Werner et al., 2022). A depositor who supplies a stablecoin such as USDC to Aave, Compound, or Morpho earns an annual percentage yield (APY) that the protocol sets algorithmically from the utilization of its liquidity pool (Gudgeon, Werner, Perez, & Knottenbelt, 2020; Bartoletti, Chiang, & Lluch-Lafuente, 2021). Because utilization moves with borrowing demand, the APY of every pool changes daily, and the protocol paying the most changes with it. Over the 618 days in which the five pools studied here overlap, no single protocol led on more than 41% of days, and an investor who could always sit in the day's best pool would have earned 8.35%, 1.16 percentage points above the best static choice.

That gap is the opportunity of yield farming, but the tools that pursue it in practice are reactive. Yield aggregators such as Yearn move funds toward the pool whose yield is highest right now, following rules rather than forecasts (Cousaert, Xu, & Matsui, 2022). Reactive switching pays a transaction fee for every move and arrives after the yield has already shifted. Previous work on cryptocurrency markets has shown that machine learning can extract predictable structure, but also that trading profits built on such forecasts are frequently consumed by transaction costs (Jaquart, Dann, & Weinhardt, 2021). Whether a forecast-driven rotation can be profitable therefore depends on two things at once: the quality of the forecast and the cost of acting on it.

Long Short-Term Memory (LSTM) networks are the standard recurrent architecture for financial time series (Fischer & Krauss, 2018; Hewamalage, Bergmeir, & Bandara, 2021), and most crypto-related LSTM studies forecast token prices rather than protocol yields (Zhang et al., 2021; Seabe, Moutsinga, & Pindza, 2023; Priadinata, Sudipa, Meinarni, Radhitya, & Supartha, 2025). Lending yields differ from prices in two useful ways. They are far more persistent, so day-ahead levels are easier to track, and they are paid on a stablecoin, so a rotation between two USDC pools involves no asset swap and no slippage, only the gas of a withdrawal and a deposit. On an Ethereum Layer-2 rollup such as Base, that gas is on the order of cents (Thibault, Sarry, & Hafid, 2022; Gangwal, Gangavalli, & Thirupathi, 2023), which is exactly the setting in which a forecast might survive its own execution cost.

The research gap addressed here is the absence of an end-to-end evaluation that forecasts lending APY across protocols with a sequence model, turns the forecast into an allocation decision, and measures net return against passive alternatives using transaction costs taken from on-chain data rather than assumed. This study makes three contributions. First, it trains per-protocol LSTM models on the next-day yield change of five USDC pools on Base and reports their accuracy against a naive persistence baseline. Second, it designs a cost-aware rotation rule with a hysteresis threshold and a rebalancing interval selected on a validation period and locked before testing. Third, it backtests the rule over 183 days against pure rotation, holding each protocol, an equal-weight basket, and naive rotation under five cost scenarios, including per-switch costs computed from the actual daily fees paid by users of the Aave V3 Pool contract on Base. The research questions are whether the LSTM forecasts reach at least 70% accuracy on every protocol, and whether the rotation strategies built on them outperform the best passive strategy after cost.

## LITERATURE REVIEW

The economics of DeFi lending has been systematized in several studies. Gudgeon, Werner, et al. (2020) formalized protocols for loanable funds and showed empirically on Compound, Aave, and dYdX that interest rates follow utilization curves and that rate differences between protocols can persist for long periods, evidence of market inefficiency that an active allocator could exploit. Bartoletti et al. (2021) gave a formal model of lending pools, and Werner et al. (2022) placed lending within the broader DeFi taxonomy while noting that economic security and return dynamics remain under-studied. Makarov and Schoar (2022) argued that DeFi can lower intermediation cost but that rents still accrue at several layers, and Heimbach, Schertenleib, and Wattenhofer (2023) documented how quickly lending markets on Aave and Compound re-priced around the Ethereum Merge, confirming that lending yields carry sharp regime shifts.

Deep learning for financial forecasting has matured from single-asset price prediction to broad surveys. Fischer and Krauss (2018) showed LSTM outperforming memory-free learners on S&P 500 constituents; Lim and Zohren (2021) and Hewamalage et al. (2021) reviewed recurrent and attention-based forecasters and stressed that persistent series must be evaluated against naive baselines with strictly chronological splits. In the cryptocurrency domain, Zhang et al. (2021) combined convolutional and attentive memory channels to forecast prices, Seabe et al. (2023) compared LSTM, GRU, and bidirectional LSTM on Bitcoin, Ethereum, and Litecoin, and Priadinata et al. (2025) reported in this journal that GRU and Bi-LSTM reach low error on daily prices while directional accuracy stays near 52% to 55%. Jaquart et al. (2021) added the decisive caveat that statistically significant predictability of Bitcoin did not translate into profit once exchange fees were charged.

Two strands connect forecasting to allocation. Cousaert et al. (2022) systematized yield aggregators and found that every strategy they reviewed is rule-based and reactive, with no learned predictive component. Jia, You, Luo, Liu, and Sun (2026) built an 8.9-million-event dataset from Aave, Morpho, and two other protocols and showed that sequence models can forecast the timing and type of the next on-chain event, evidence that DeFi activity is not pure noise, but without linking forecasts to investment decisions. The present study sits between these strands: it forecasts an aggregate quantity, the daily APY of each pool, and evaluates the forecast by the net return of the rotation decisions it produces, on a Layer-2 network where the cost that defeated earlier crypto strategies is small enough to be measured rather than assumed.

## METHOD

The study follows a two-stage quantitative experimental design. The first stage builds and evaluates one forecasting model per protocol; the second stage converts the forecasts into a rotation strategy and backtests it. Every modeling choice, from hyperparameters to strategy parameters, was made on training and validation data only, and the test period was touched once, following the chronological evaluation practice recommended for time series (Hewamalage et al., 2021).

The objects of study are five USDC lending pools on Base (chain ID 8453): Aave V3, Morpho Blue through the Gauntlet USDC Prime vault, Compound V3, Moonwell, and Fluid. Table 1 lists the pools with their data start dates and descriptive statistics after cleaning. Daily histories of total APY, base APY, reward APY, and total value locked (TVL) were downloaded once from the DefiLlama yields API (DefiLlama, 2026) on 4 July 2026, together with daily ETH and BTC prices, Base chain TVL, and Base stablecoin capitalization, and stored locally. Each series was aligned to a full daily calendar; gaps of at most seven days were linearly interpolated and longer gaps were left empty and excluded from sequence construction. For model training only, APY spikes were winsorized at the 99.5th percentile of each protocol; the backtest uses raw APY because that is what a depositor actually receives.

Table 1. USDC lending pools on Base and APY statistics after cleaning

| Protocol | Data start | Days | Mean APY (%) | Std. dev. (pp) | Max APY (%) | Mean TVL (US$ million) |
|---|---|---|---|---|---|---|
| Aave V3 | 10 Mar 2024 | 846 | 4.91 | 2.66 | 20.10 | 40.0 |
| Morpho | 18 Jun 2024 | 746 | 5.72 | 2.71 | 18.28 | 102.1 |
| Compound V3 | 27 Mar 2024 | 830 | 5.98 | 2.91 | 17.51 | 2.5 |
| Moonwell | 15 Sep 2023 | 1,013 | 7.44 | 4.24 | 28.70 | 6.8 |
| Fluid | 15 Oct 2024 | 627 | 7.13 | 2.97 | 23.26 | 16.4 |

For each protocol ten input features were computed from information available up to the decision day: the current APY, its one-day and seven-day lags, seven-day and thirty-day moving averages, seven-day volatility, one-day momentum, the base-10 logarithm of TVL, the seven-day relative change of TVL, and the seven-day ETH return as market context. The target is not the APY level but its next-day change, defined in (1), because the level is highly persistent and non-stationary while the change is close to stationary. At evaluation the predicted change is added back to the current level, (2), so that all accuracy metrics are computed on APY.

$$\Delta y_{t+1} = y_{t+1} - y_{t}\qquad\qquad (1)$$

$$\hat{y}_{t+1} = y_{t} + \widehat{\Delta y}_{t+1}\qquad\qquad (2)$$

where $y_t$ is the APY on day $t$ and $\widehat{\Delta y}_{t+1}$ is the model output. Data were split by calendar date so that the test period is identical for all protocols, a prerequisite for a fair rotation simulation: training up to 31 July 2025, validation from 1 August to 31 December 2025, and testing from 1 January to 3 July 2026 (183 days). Features and target were standardized with the mean and standard deviation of the training split only. Inputs were formed as sliding windows of $L$ consecutive days, and any window that crossed a data gap was discarded.

One LSTM was trained per protocol because the five series differ markedly in level, volatility, and incentive share. The architecture is a single LSTM layer (Hochreiter & Schmidhuber, 1997) of 16 to 64 units, a dropout layer, and one linear output neuron. Training used the Huber loss, which is quadratic for small errors and linear for large ones so that APY spikes do not dominate, the Adam optimizer with an initial learning rate of 5×10^-4^, a learning-rate halving when validation loss stalled for eight epochs, early stopping with patience 25 that restores the best weights, a batch size of 32, and at most 300 epochs. A grid of eight configurations varying units (64, 32, 16), dropout (0.1, 0.3), recurrent dropout (0.0, 0.1), and window length (30 or 14 days) was searched per protocol using the lowest validation mean absolute percentage error (MAPE). Each selected configuration was trained with three random seeds (42, 43, 44) and the final forecast is the average of the three. Accuracy on the test period is reported as MAPE, (3), together with RMSE and MAE, with accuracy defined as 100% minus MAPE and a target of at least 70%, and compared with the naive persistence forecast $\hat{y}_{t+1} = y_t$.

$$\text{MAPE} = \frac{100\%}{n}\sum_{t=1}^{n}\left|\frac{y_t - \hat{y}_t}{y_t}\right|\qquad\qquad (3)$$

The backtest compares three experimental strategy groups and two additional benchmarks. Pure LSTM rotation moves the whole balance every day to the protocol with the highest predicted next-day APY. Stake-and-hold keeps the balance in one protocol for the entire test period and is simulated for each of the five pools. Threshold-gated LSTM rotation uses the same forecasts with two cost-aware controls: a rebalancing interval of $k$ days and a hysteresis threshold $\delta$ in percentage points, so that a switch happens only on a rebalancing day and only when the candidate's predicted APY exceeds that of the protocol currently held by more than $\delta$. Pure rotation is the special case $k = 1$, $\delta = 0$. The two benchmarks are an equal-weight basket across the five pools and naive rotation, which applies the same $k$ and $\delta$ rule to yesterday's actual APY instead of the forecast; if LSTM rotation beats naive rotation, the advantage comes from the forecast rather than from the idea of rotating. Figure 1 shows the daily decision flow of the gated strategy.

![Figure 1. Daily decision flow of the threshold-gated LSTM rotation strategy](figures/fig1_decision_flow.png)

The parameters $\delta \in \{0, 0.1, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0\}$ and $k \in \{1, 2, 3, 5, 7, 14\}$ were chosen by the highest annualized return on the validation period and locked before the test period. Ties at the maximum were broken by a rule fixed in advance, the first cell in grid order (lowest threshold, then lowest interval), on the grounds that a higher threshold adds restriction without proven benefit. After locking, the same threshold grid was re-run on the test period only as a post-hoc sensitivity analysis.

Yield accrual imitates the mechanics of lending protocols. Base interest compounds automatically into the deposit token, so a withdrawal always returns principal plus accrued interest, while token incentives must be claimed and sold and are therefore multiplied by a harvest efficiency $\eta = 0.99$. The effective APY that grows the balance is (4), the balance compounds daily by (5), and the entire balance moves on a switch.

$$\text{APY}_{\text{eff}} = \text{APY}_{\text{base}} + \eta \cdot \text{APY}_{\text{reward}}\qquad\qquad (4)$$

$$S_{t} = S_{t-1}\left(1 + \frac{\text{APY}_{\text{eff},t}}{100}\right)^{1/365}\qquad\qquad (5)$$

Transaction cost is modeled as blockchain gas, a fixed amount per transaction that does not scale with the value moved; a switch is two transactions, a withdrawal and a deposit. The primary cost is the fee actually paid on the day of the switch. For every day $t$, all successful transactions to the Aave V3 Pool contract on Base were retrieved from the base.transactions table on Dune Analytics, the fee of each transaction was computed as gas used times gas price plus the Layer-1 data fee (Base, 2026), and the fees were summarized per day in ETH. The primary cost uses the daily arithmetic mean $\bar{f}_t$ in (6), converted to dollars with that day's ETH price to give the cost of one switch $c_t$ in (7). Aave V3 Pool was used as the proxy for all five protocols because it is the lending contract with the most transactions on Base (median $N_t$ above 4,800 per day), which keeps the daily mean stable. Four comparison scenarios surround the primary one: no cost ($c_t = 0$) as an upper bound; the 10th percentile $Q_{0.10}(f_t)$ and 90th percentile $Q_{0.90}(f_t)$ of the same day's transactions, substituted for $\bar{f}_t$ in (7) to represent users who pay cheap and expensive gas; and a fixed $c_t$ = US$0.30 per switch as a pessimistic scenario representing gas spikes or a more expensive network. The initial capital is US$10,000.

$$\bar{f}_{t} = \frac{1}{N_t}\sum_{i=1}^{N_t} f_{t,i}\qquad\qquad (6)$$

$$c_{t} = 2 \cdot \bar{f}_{t} \cdot P_{\text{ETH},t}\qquad\qquad (7)$$

where $f_{t,i}$ is the fee (ETH) of the $i$-th transaction on day $t$, $N_t$ the number of transactions that day, and $P_{\text{ETH},t}$ the ETH price (US$) that day; the factor 2 stands for one withdrawal and one deposit.

Strategy performance is measured by the test-period ROI, the gain over the 183-day test period relative to the initial capital, $(V_{\text{end}}/V_{\text{start}} - 1) \times 100\%$, its annualized equivalent in (8), the annualized Sharpe ratio in (9) with a zero risk-free rate (Sharpe, 1994), maximum drawdown, and the number of switches. Robustness is checked against capital size from US$100 to US$1,000,000 under the three real-fee quantiles $Q_{0.10}$, $\bar{f}_t$, and $Q_{0.90}$, against harvest efficiency from 100% to 90%, and against the threshold grid on the test period.

$$\text{ROI}_{\text{annual}} = \left[\left(\frac{V_{\text{end}}}{V_{\text{start}}}\right)^{365/H} - 1\right] \times 100\%\qquad\qquad (8)$$

$$\text{Sharpe} = \frac{\bar{r}_d}{\sigma_d}\sqrt{365}\qquad\qquad (9)$$

where $V$ is portfolio value, $H = 183$, and $\bar{r}_d$ and $\sigma_d$ are the mean and standard deviation of daily returns. The implementation uses Python 3.12 with TensorFlow 2.21 and scikit-learn 1.9.

## RESULT

Sequence construction produced 232 to 531 training samples per protocol, 122 to 153 validation samples, and 183 test samples. Table 2 reports the configuration selected by validation MAPE for each protocol and the test-period metrics. Accuracy on the test period ranged from 82.5% on Moonwell, the most volatile series, to 91.9% on Aave V3, the most stable, so all five protocols exceeded the 70% target. The naive persistence forecast remained slightly better on MAPE for every protocol, by 0.5 to 5.7 percentage points, a result reported as found and typical of highly persistent series in which today's value is the best guess for tomorrow on most quiet days. Figure 2 shows the forecasts tracking the actual series closely and lagging by about one step at spikes, the expected behavior of a point forecast on a near random walk. Directional accuracy averaged 54.3%; calibrated decision thresholds and cross-protocol features were tested to raise it and did not improve it consistently, so they were not adopted.

Table 2. Selected configuration per protocol and test-period accuracy (183 days) against the naive forecast

| Protocol | Units | Dropout | Window (days) | RMSE | MAE | MAPE (%) | Accuracy (%) | Naive MAPE (%) |
|-----------|-----|------|------|------|------|------|------|------|
| Aave V3 | 64 | 0.1 | 30 | 1.316 | 0.360 | 8.08 | 91.9 | 6.02 |
| Morpho | 64 | 0.3 | 30 | 0.525 | 0.442 | 10.57 | 89.4 | 4.83 |
| Compound V3 | 32 | 0.3 | 14 | 0.946 | 0.656 | 16.02 | 84.0 | 15.12 |
| Moonwell | 32 | 0.3 | 30 | 2.491 | 1.023 | 17.50 | 82.5 | 14.28 |
| Fluid | 32 | 0.3 | 30 | 1.911 | 0.683 | 9.68 | 90.3 | 9.21 |

![Figure 2. Actual APY and LSTM forecast on the test period for the five protocols](figures/fig2_actual_vs_forecast.png)

Table 3 gives the validation grid used to select the strategy parameters, with the annualized return and, in parentheses, the number of switches over the 122 validation days (2 September to 31 December 2025) on which forecasts for all five pools were available. With real fees of about one cent per switch the whole grid lies within 6.89% to 7.48%; cost does not separate the cells, timing does. Daily rotation without a threshold switched 30 times for 7.39%, a plateau of 7.48% was reached by eight cells that all made the same single switch, and from 2.0 percentage points the strategy never switched and returned the 7.34% of the starting protocol. The pre-specified tie-break selected δ = 0.5 percentage points and k = 14 days, which were then locked.

The last two columns of Table 3 re-run the same thresholds on the test period at k = 1, the interval of pure rotation, and at k = 14, the locked interval, as a post-hoc check that was not used for selection. At k = 14 the test shows the same plateau as validation: 0.5 to 0.75 percentage points gave 5.33% with two switches, lowering the threshold to zero added switches without adding return (5.23%), and raising it to 1.0 to 2.0 delayed the return to Moonwell and dropped the result to 5.14%, below holding Fluid. At k = 1 every threshold from 0.1 to 1.0 percentage points beat pure rotation (5.46% to 5.59% against 5.44%) while cutting the switches from 34 to between 6 and 24, so at the same checking frequency pure rotation was the weakest of its own filtered variants. The lower result of the locked configuration comes from its 14-day interval, which the flat validation grid could not distinguish from daily checking, not from the threshold itself.

Table 3. Annualized ROI (%) with number of switches in parentheses, daily mean fee $\bar{f}_t$: validation grid used for selection (k = 1 to 14 days) and post-hoc test-period results at k = 1 and k = 14

| δ (pp) | k = 1 | k = 2 | k = 3 | k = 5 | k = 7 | k = 14 | Test, k = 1 | Test, k = 14 |
|---|---|---|---|---|---|---|---|---|
| 0.00 | 7.39 (30) | 7.38 (16) | 7.34 (16) | 7.30 (7) | 7.35 (8) | 7.26 (4) | 5.44 (34) | 5.23 (6) |
| 0.10 | 7.38 (24) | 7.37 (12) | 7.30 (14) | 7.30 (7) | 7.35 (8) | 6.89 (2) | 5.46 (24) | 5.31 (4) |
| 0.25 | 7.42 (15) | 7.38 (8) | 7.36 (8) | 7.30 (7) | 7.39 (4) | 7.39 (2) | 5.49 (17) | 5.31 (4) |
| 0.50 | 7.38 (12) | 7.39 (6) | 7.39 (6) | 7.27 (6) | 7.45 (4) | **7.48** (1) | 5.50 (11) | **5.33** (2) |
| 0.75 | 7.42 (8) | 7.40 (6) | 7.37 (4) | 7.30 (6) | 7.35 (4) | 7.48 (1) | 5.58 (7) | 5.33 (2) |
| 1.00 | 7.42 (4) | 7.42 (4) | 7.34 (0) | 7.36 (4) | 7.48 (1) | 7.48 (1) | 5.59 (6) | 5.14 (2) |
| 1.25 | 7.38 (4) | 7.38 (4) | 7.34 (0) | 7.39 (3) | 7.48 (1) | 7.48 (1) | 5.37 (8) | 5.14 (2) |
| 1.50 | 7.39 (3) | 7.34 (3) | 7.34 (0) | 7.39 (3) | 7.48 (1) | 7.48 (1) | 5.32 (7) | 5.14 (2) |
| 2.00 | 7.34 (0) | 7.34 (0) | 7.34 (0) | 7.34 (0) | 7.34 (0) | 7.34 (0) | 5.18 (6) | 5.14 (2) |
| 3.00 | 7.34 (0) | 7.34 (0) | 7.34 (0) | 7.34 (0) | 7.34 (0) | 7.34 (0) | 5.26 (4) | 4.88 (0) |

The real cost of a switch on Base during the test period is shown in Figure 3. On an ordinary day one switch cost about US$0.004 at $Q_{0.10}$, US$0.01 at the mean $\bar{f}_t$, and US$0.015 at $Q_{0.90}$; the median over the period was US$0.008. The daily mean ranged from US$0.0038 to US$0.26 per switch, a factor of 68; the most expensive day was 5 February 2026, when a gas spike raised the daily mean to US$0.26 and the 90th percentile to US$0.83, the only kind of day on which the fixed US$0.30 assumption was reached. The fixed scenario therefore sits 20 to 40 times above the typical real fee.

![Figure 3. Real cost of one switch (two transactions to the Aave V3 Pool) per day on the test period at three quantiles, compared with the fixed US$0.30 scenario (log scale)](figures/fig3_daily_cost.png)

Table 4 reports the test-period performance of all strategies under the primary cost. The two LSTM strategies ranked first and second. Pure LSTM rotation returned 2.691% over 183 days, 5.44% annualized, with 34 switches that cost US$0.93 in total; threshold-gated rotation returned 2.640% (5.33% annualized) with two switches costing US$0.03. Both exceeded the best passive strategy, holding Fluid (2.606%, 5.26%), and the ex-ante fair passive benchmark, the equal-weight basket (4.28%), by a wide margin. Naive rotation with the identical rule and cost reached 5.05%, so the 0.28-point advantage of gated LSTM rotation over it is attributable to forecast quality alone. Maximum drawdown was zero for every strategy and Sharpe ratios were uniformly high because stablecoin lending returns are positive almost every day, so the Sharpe ratio here measures smoothness of growth rather than profitability.

Table 4. Test-period performance of all strategies (183 days, US$10,000, daily mean fee $\bar{f}_t$; gated and naive rotation use δ = 0.5 pp and k = 14 days, pure rotation δ = 0 and k = 1)

| Strategy | Test-period ROI (%) | Annualized ROI (%) | Sharpe (annual) | Max drawdown (%) | Switches |
|----------------|--------|--------|-------|-------|------|
| Pure LSTM rotation | **2.691** | **5.44** | 39.2 | 0.0 | 34 |
| Gated LSTM rotation | 2.640 | 5.33 | 38.3 | 0.0 | 2 |
| Hold Fluid | 2.606 | 5.26 | 38.6 | 0.0 | 0 |
| Naive rotation | 2.500 | 5.05 | 63.8 | 0.0 | 4 |
| Hold Moonwell | 2.417 | 4.88 | 36.6 | 0.0 | 0 |
| Equal-weight basket | 2.124 | 4.28 | 89.9 | 0.0 | 0 |
| Hold Morpho | 2.093 | 4.22 | 147.2 | 0.0 | 0 |
| Hold Compound V3 | 1.874 | 3.77 | 67.8 | 0.0 | 0 |
| Hold Aave V3 | 1.634 | 3.29 | 59.0 | 0.0 | 0 |

Figure 4 shows the equity curves and Figure 5 the daily allocation of the two LSTM strategies. Pure rotation switched 34 times, clustered in February when the five forecasts were close and their ranking flipped nearly every day, then alternated between Moonwell and Fluid. The gated strategy held Moonwell from January, moved to Fluid on 27 March when the forecasts showed the lead shifting, and returned to Moonwell on 22 May. The gated strategy sat in the pool with the highest realized APY on 51.9% of days and pure rotation on 54.6%, both far above the 20% chance level for five choices.

![Figure 4. Equity curves of all strategies on the test period, initial capital US$10,000](figures/fig4_equity_curves.png)

![Figure 5. Daily allocation of pure LSTM rotation and threshold-gated LSTM rotation on the test period](figures/fig5_daily_allocation.png)

Table 5 repeats the annualized returns under the five cost scenarios together with the total fee paid. Strategies that never switch are unaffected. Gated rotation is almost unaffected as well, staying between 5.32% and 5.34% and above every passive strategy in all scenarios. Pure rotation is the most sensitive: 5.46% without cost, 5.45% to 5.42% under the three real-fee scenarios because its 34 switches cost only US$0.15 to US$1.93, but 5.25%, below holding Fluid, under the fixed US$0.30 scenario in which the same switches cost US$10.20.

Table 5. Annualized ROI (%) under five per-switch cost scenarios $c_t$ on the test period and total fee paid (US$); $\bar{f}_t$ = daily mean (primary cost, Equation 6), $Q_{0.10}$ and $Q_{0.90}$ = 10th and 90th percentiles of daily transaction fees

| Strategy | Switches | $c_t = 0$ | $Q_{0.10}$ | $\bar{f}_t$ (mean) | $Q_{0.90}$ | $c_t$ = US$0.30 | Total fee, $\bar{f}_t$ | Total fee, US$0.30 |
|--------------|--------|------|------|------|------|-------|-------|-------|
| Pure LSTM rotation | 34 | **5.46** | **5.45** | **5.44** | **5.42** | 5.25 | 0.93 | 10.20 |
| Gated LSTM rotation | 2 | 5.34 | 5.34 | 5.33 | 5.33 | **5.32** | 0.03 | 0.60 |
| Hold Fluid | 0 | 5.26 | 5.26 | 5.26 | 5.26 | 5.26 | 0 | 0 |
| Naive rotation | 4 | 5.05 | 5.05 | 5.05 | 5.05 | 5.03 | 0.10 | 1.20 |
| Hold Moonwell | 0 | 4.88 | 4.88 | 4.88 | 4.88 | 4.88 | 0 | 0 |
| Equal-weight basket | 0 | 4.28 | 4.28 | 4.28 | 4.28 | 4.28 | 0 | 0 |

Table 6 and Figure 6 show the sensitivity to capital under the real daily fee quantiles. Because gas is a fixed dollar amount per transaction, its relative impact shrinks as capital grows. Gated rotation, with two switches, stays between 5.26% and 5.34% in every cell. Pure rotation, with 34 switches, is sensitive: with US$100 its total fee at the daily mean (US$0.93) is almost 1% of capital and its annualized return falls to 3.53% (1.47% at $Q_{0.90}$); with US$1,000 it earns 5.26%, level with holding Fluid and below the gated version (5.33%); from US$10,000 it is ahead (5.44%), reaching 5.46% at US$100,000 and above. The crossover therefore lies between US$1,000 and US$10,000 of capital. Under harvest efficiency from 100% down to 90%, both LSTM strategies stayed above holding Fluid, and the margin of the gated strategy over Fluid widened from 0.07 to 0.10 points because Fluid carries the largest incentive share (27% of its APY) and is the most exposed to wasteful harvesting.

Table 6. Annualized ROI (%) against capital under real daily fee quantiles, gated / pure LSTM rotation (switches fixed at 2 / 34)

| Capital | $Q_{0.10}$ | $\bar{f}_t$ (mean) | $Q_{0.90}$ |
|---|---|---|---|
| US$100 | 5.32 / 5.15 | 5.27 / 3.53 | 5.26 / 1.47 |
| US$1,000 | 5.33 / 5.43 | 5.33 / 5.26 | 5.33 / 5.06 |
| US$10,000 | 5.34 / 5.45 | 5.33 / 5.44 | 5.33 / 5.42 |
| US$100,000 | 5.34 / 5.46 | 5.34 / 5.46 | 5.34 / 5.45 |
| US$1,000,000 | 5.34 / 5.46 | 5.34 / 5.46 | 5.34 / 5.46 |

![Figure 6. Annualized ROI of gated and pure LSTM rotation against capital at the daily mean fee; whiskers show the range between the $Q_{0.10}$ and $Q_{0.90}$ fees](figures/fig6_capital_gas_sensitivity.png)

## DISCUSSIONS

The central finding is that a forecast-driven reallocation across lending protocols beat every single-protocol passive strategy over six months after realistic transaction cost, and that both LSTM variants did so. This agrees with the evidence of persistent cross-protocol rate differences (Gudgeon, Werner, et al., 2020) and shows that the return can be realized economically on a Layer-2 network, a condition not met on Ethereum mainnet where gas is orders of magnitude higher (Gangwal et al., 2023). It also reverses the conclusion of Jaquart et al. (2021) for this setting: the transaction cost that erased the profit of short-term Bitcoin strategies on exchanges is, on Base in 2026, about one cent per switch, so 34 switches in six months cost under one dollar.

The sources of the advantage can be separated by the benchmarks. Against naive rotation, which applies the same rule and cost to yesterday's yield, the 0.28-point gain comes from the forecast: the model was not lured by short spikes that revert, switched twice instead of four times, and avoided wrong-way moves. Since naive rotation mirrors the reactive design of production yield aggregators (Cousaert et al., 2022), a learned forecast is a genuine improvement over following the current best yield. Against the passive strategies, the gain comes from catching regime shifts between protocols, visible in the well-timed moves from Moonwell to Fluid on 27 March and back on 22 May.

The role of the hysteresis threshold needs to be read in the context of cost. Between the two LSTM variants as tested, the gated one filtered out 32 switches whose predicted advantage was smaller than the model's error; at real Base fees that filtering cost 0.11 points of annual return, while at a fixed US$0.30 it saved 0.07 points and kept the strategy above holding Fluid, and at US$100 capital it kept 5.27% where pure rotation fell to 3.53%.

This study therefore adopts threshold-gated LSTM rotation with δ = 0.5 percentage points and k = 14 days as the final strategy, and keeps pure rotation only as a reference, for five reasons drawn from the results. First, the edge of pure rotation is thin and unstable: 0.051 percentage points of test-period return, about US$5 on US$10,000 over six months, and on the validation period the order was reversed (7.39% for pure rotation against 7.48%). Second, at the same daily frequency every threshold from 0.1 to 1.0 percentage points beat pure rotation on the test period (Table 3), so the advantage of pure rotation comes from checking daily, not from acting on every forecast. Third, the downside is asymmetric: across the five cost scenarios and capital from US$100 to US$1,000,000 the gated strategy stayed between 5.26% and 5.34%, while pure rotation ranged from 1.47% to 5.46%. Fourth, pure rotation often acts on differences the model cannot resolve: on 45% of test days the gap between the two highest forecasts was below 0.5 percentage points, inside the mean absolute error of 0.36 to 1.02 points (Table 2), and directional accuracy is only 54%. Fifth, fees are volatile and more likely to rise than fall. At US$10,000 pure rotation stays ahead only while a switch costs less than about US$0.18, roughly seven times its average cost of US$0.027 in the test, and a single spike day already exceeded that level. Blockchains that sign with elliptic curves are expected to migrate to standardized post-quantum signatures (Seck & Roux-Langlois, 2025); the smallest standardized lattice signature, ML-DSA-44, is 2,420 bytes (National Institute of Standards and Technology, 2024), tens of times larger than today's elliptic-curve signature, and on Base the L1 data fee is charged on the byte length of each transaction (Base, 2026). A 34-switch strategy carries seventeen times the exposure of a 2-switch one to that shift, whereas the gated strategy loses almost nothing if fees stay low. Its parameters were also chosen ex ante on validation, so its result is the one an investor could have obtained in advance; the daily-checking variants with a threshold scored higher still on the test, but they could not be selected on validation and are left for future work.

A second finding is the mismatch between forecast error and economic value. The naive baseline had lower MAPE on all five protocols yet the rotation built on it lost by 0.28 points to the LSTM rotation. Accuracy on quiet days, which dominate MAPE, matters less for protocol selection than the ability to recognize changes that reorder the protocols, and the LSTM was better on the second even though slightly worse on the first. The same disconnect appears in Priadinata et al. (2025), where low price MAPE coexisted with near-chance directional accuracy. The methodological implication is that a forecasting model intended for allocation should always be evaluated by backtesting and not by error metrics alone.

Several limitations bound these results. The test period covers 183 days and a single market regime, so returns over the coming year, including behavior during extreme stress such as the episodes analyzed by Heimbach et al. (2023), are unknown; this uncertainty is the main reason for preferring the configuration with the narrower range of outcomes. The margin of the gated strategy over the best hold is thin and depends on the tie-break used on the validation plateau, three of the eight tied cells having finished slightly below Fluid, although the margin over the ex-ante benchmarks held across the whole plateau. Real cost is proxied by transactions to one contract, the Aave V3 Pool; the withdraw and supply costs of the other four protocols may differ by tens of percent but stay in the same range of cents. Finally, the simulation assumes no market impact, which is reasonable for retail capital but not for institutional deposits into small pools such as Compound V3 on Base.

## CONCLUSION

This study asked whether an LSTM forecast of next-day lending yield can be turned into a rotation strategy that beats passive holding after real transaction cost. Per-protocol LSTM models trained on the next-day yield change of five USDC pools on Base reached 82.5% to 91.9% accuracy on a 183-day test period, above the 70% target on every protocol, although a naive persistence forecast retained a slightly lower error. Under per-switch costs computed from actual daily fees to the Aave V3 Pool contract, pure LSTM rotation earned 5.44% annualized with 34 switches and threshold-gated rotation 5.33% with two switches, both above the best single-protocol hold (5.26%), naive rotation (5.05%), and an equal-weight basket (4.28%), and both remained ahead under the three real-fee quantiles at US$10,000; in the capital sensitivity only the gated strategy stayed ahead throughout, while pure rotation fell to or below the best hold with US$1,000 or less. The contribution is an end-to-end evidence chain from forecast to allocation to net return with on-chain cost data, showing that a learned forecast improves on the reactive rules used by yield aggregators, that error metrics alone would have chosen the wrong model, and that the hysteresis threshold is a cost-aware safeguard whose value depends on the ratio of gas to capital. The final strategy is threshold-gated LSTM rotation with δ = 0.5 percentage points and k = 14 days: the edge of pure rotation is thin, was reversed on validation, disappears against thresholded rotation at the same frequency, and would shrink further if post-quantum signatures raise transaction fees, while the gated strategy stayed above the best hold in every cost and capital scenario. Future work should extend the test window across several market regimes, select the rebalancing interval on a longer validation period given the promising post-hoc results of daily checking with a threshold, add on-chain utilization and flow features, include other protocol types such as automated market makers, and deploy the rule as a smart contract on Base to validate the cost, harvesting, and market-impact assumptions in production.

## ACKNOWLEDGMENT

This article is part of the undergraduate thesis of the first author at the Faculty of Information Technology, Universitas Kristen Duta Wacana. The research received no external funding.

## REFERENCES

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
