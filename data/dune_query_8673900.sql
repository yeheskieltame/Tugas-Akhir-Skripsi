-- Dune query 8673900: "Base Aave V3 Pool daily tx fee 2025-08 to 2026-07"
-- https://dune.com/queries/8673900  (hasil: data/csv/base_aave_pool_tx_fee_daily.csv, ditarik sekali pada 2026-09-11)
-- Biaya harian (min, p10, mean, median, p90, max; ETH) transaksi sukses ke kontrak Aave V3 Pool di Base.
WITH tx AS (
  SELECT
    block_date,
    CAST(gas_used AS double) * CAST(gas_price AS double) + CAST(l1_fee AS double) AS fee_wei,
    gas_used,
    CAST(gas_price AS double) AS gas_price,
    CAST(l1_fee AS double) AS l1_fee
  FROM base.transactions
  WHERE block_date >= DATE '2025-08-01' AND block_date <= DATE '2026-07-04'
    AND "to" = 0xA238Dd80C259a72e81d7e4664a9801593F98d1c5
    AND success = true
    AND gas_used > 21000
)
SELECT
  block_date,
  COUNT(*) AS n_tx,
  MIN(fee_wei) / 1e18 AS fee_min_eth,
  APPROX_PERCENTILE(fee_wei, 0.10) / 1e18 AS fee_p10_eth,
  AVG(fee_wei) / 1e18 AS fee_mean_eth,
  APPROX_PERCENTILE(fee_wei, 0.50) / 1e18 AS fee_median_eth,
  APPROX_PERCENTILE(fee_wei, 0.90) / 1e18 AS fee_p90_eth,
  MAX(fee_wei) / 1e18 AS fee_max_eth,
  AVG(gas_used) AS gas_used_mean,
  AVG(gas_price) / 1e9 AS gas_price_mean_gwei,
  AVG(l1_fee) / 1e18 AS l1_fee_mean_eth
FROM tx
GROUP BY 1
ORDER BY 1
