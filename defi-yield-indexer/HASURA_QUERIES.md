# Hasura GraphQL Queries — DeFi Yield Data Analysis

> Gunakan query ini di Hasura Console: `http://localhost:8080/console`
> Password: `testing`

---

## 1. Total Data Count (Semua Entity)

### 1.1 Count per Entity
```graphql
query TotalDataCounts {
  AaveReserveUpdate_aggregate {
    aggregate { count }
  }
  AaveSupplyWithdraw_aggregate {
    aggregate { count }
  }
  MorphoInterestAccrual_aggregate {
    aggregate { count }
  }
  MorphoSupplyWithdraw_aggregate {
    aggregate { count }
  }
  CompoundSupplyWithdraw_aggregate {
    aggregate { count }
  }
  CompoundAbsorb_aggregate {
    aggregate { count }
  }
  VaultDepositWithdraw_aggregate {
    aggregate { count }
  }
  VaultTotalAssetsUpdate_aggregate {
    aggregate { count }
  }
  HourlyYieldSnapshot_aggregate {
    aggregate { count }
  }
}
```

### 1.2 Date Range per Entity
```graphql
query DateRanges {
  aave_min: AaveReserveUpdate_aggregate {
    aggregate { min { timestamp } max { timestamp } }
  }
  morpho_min: MorphoInterestAccrual_aggregate {
    aggregate { min { timestamp } max { timestamp } }
  }
  compound_min: CompoundSupplyWithdraw_aggregate {
    aggregate { min { timestamp } max { timestamp } }
  }
  vault_min: VaultTotalAssetsUpdate_aggregate {
    aggregate { min { timestamp } max { timestamp } }
  }
  snapshot_min: HourlyYieldSnapshot_aggregate {
    aggregate { min { timestamp } max { timestamp } }
  }
}
```

---

## 2. Aave V3 — APY Analysis

### 2.1 Statistik APY (Raw liquidityRate)
> **PENTING**: `liquidityRate` sudah annualized dalam format RAY (1e27).
> APY = liquidityRate / 1e27. Jangan kalikan dengan SECONDS_PER_YEAR!

```graphql
query AaveRateStats {
  AaveReserveUpdate_aggregate {
    aggregate {
      count
      min { liquidityRate variableBorrowRate timestamp }
      max { liquidityRate variableBorrowRate timestamp }
      avg { liquidityRate variableBorrowRate }
      stddev { liquidityRate variableBorrowRate }
    }
  }
}
```

### 2.2 Sample Aave Data (10 Terbaru)
```graphql
query AaveLatest {
  AaveReserveUpdate(order_by: {timestamp: desc}, limit: 10) {
    id
    timestamp
    blockNumber
    liquidityRate
    variableBorrowRate
    liquidityIndex
    variableBorrowIndex
    transactionHash
  }
}
```

### 2.3 Sample Aave Data (10 Terlama)
```graphql
query AaveOldest {
  AaveReserveUpdate(order_by: {timestamp: asc}, limit: 10) {
    id
    timestamp
    blockNumber
    liquidityRate
    variableBorrowRate
    liquidityIndex
    variableBorrowIndex
  }
}
```

### 2.4 Aave Rate Distribution — Cek Outlier
```graphql
query AaveRateDistribution {
  very_low: AaveReserveUpdate_aggregate(
    where: {liquidityRate: {_lt: "1000000000000000000000000"}}
  ) {
    aggregate { count }
  }
  normal_1_5pct: AaveReserveUpdate_aggregate(
    where: {
      liquidityRate: {_gte: "10000000000000000000000000", _lt: "50000000000000000000000000"}
    }
  ) {
    aggregate { count }
  }
  normal_5_15pct: AaveReserveUpdate_aggregate(
    where: {
      liquidityRate: {_gte: "50000000000000000000000000", _lt: "150000000000000000000000000"}
    }
  ) {
    aggregate { count }
  }
  high_above_15pct: AaveReserveUpdate_aggregate(
    where: {liquidityRate: {_gte: "150000000000000000000000000"}}
  ) {
    aggregate { count }
  }
}
```

### 2.5 Aave LiquidityIndex Growth (Proxy untuk Realized Yield)
```graphql
query AaveLiquidityIndexGrowth {
  first: AaveReserveUpdate(order_by: {timestamp: asc}, limit: 1) {
    timestamp
    liquidityIndex
  }
  latest: AaveReserveUpdate(order_by: {timestamp: desc}, limit: 1) {
    timestamp
    liquidityIndex
  }
}
```

---

## 3. Aave — Supply & Withdraw Flow Analysis

### 3.1 Total Supply vs Withdraw Count
```graphql
query AaveFlowCounts {
  supplies: AaveSupplyWithdraw_aggregate(where: {eventType: {_eq: "Supply"}}) {
    aggregate { count }
  }
  withdraws: AaveSupplyWithdraw_aggregate(where: {eventType: {_eq: "Withdraw"}}) {
    aggregate { count }
  }
}
```

### 3.2 Total Supply vs Withdraw Volume
```graphql
query AaveFlowVolume {
  supplies: AaveSupplyWithdraw_aggregate(where: {eventType: {_eq: "Supply"}}) {
    aggregate {
      count
      sum { amount }
      avg { amount }
      min { amount }
      max { amount }
    }
  }
  withdraws: AaveSupplyWithdraw_aggregate(where: {eventType: {_eq: "Withdraw"}}) {
    aggregate {
      count
      sum { amount }
      avg { amount }
      min { amount }
      max { amount }
    }
  }
}
```

### 3.3 Aave Top 10 Suppliers (by count)
```graphql
query AaveTopSuppliers {
  AaveSupplyWithdraw(
    where: {eventType: {_eq: "Supply"}}
    distinct_on: user
    order_by: {user: asc}
    limit: 20
  ) {
    user
  }
}
```

### 3.4 Aave Unique Users Count
```graphql
query AaveUniqueUsers {
  supply_users: AaveSupplyWithdraw_aggregate(
    where: {eventType: {_eq: "Supply"}}
    distinct_on: user
  ) {
    aggregate { count }
  }
  withdraw_users: AaveSupplyWithdraw_aggregate(
    where: {eventType: {_eq: "Withdraw"}}
    distinct_on: user
  ) {
    aggregate { count }
  }
}
```

### 3.5 Aave Recent Flows (Latest 20)
```graphql
query AaveRecentFlows {
  AaveSupplyWithdraw(order_by: {timestamp: desc}, limit: 20) {
    timestamp
    blockNumber
    eventType
    user
    amount
  }
}
```

### 3.6 Aave Large Transactions (Whale Activity)
```graphql
query AaveWhaleSupplies {
  AaveSupplyWithdraw(
    where: {amount: {_gt: "1000000000000"}}
    order_by: {amount: desc}
    limit: 20
  ) {
    timestamp
    blockNumber
    eventType
    user
    amount
  }
}
```

---

## 4. Morpho Blue — Interest Rate Analysis

### 4.1 Morpho Rate Stats (Semua Market)
```graphql
query MorphoRateStats {
  MorphoInterestAccrual_aggregate {
    aggregate {
      count
      min { prevBorrowRate interest timestamp }
      max { prevBorrowRate interest timestamp }
      avg { prevBorrowRate interest }
      stddev { prevBorrowRate }
    }
  }
}
```

### 4.2 Morpho — Unique Markets
```graphql
query MorphoUniqueMarkets {
  MorphoInterestAccrual(distinct_on: marketId) {
    marketId
  }
}
```

### 4.3 Morpho — Count per Market (Top 20 by activity)
```graphql
query MorphoMarketActivity {
  MorphoInterestAccrual(
    distinct_on: marketId
    order_by: {marketId: asc}
    limit: 50
  ) {
    marketId
  }
}
```

### 4.4 Morpho — Rate Stats per Specific Market
> Ganti `MARKET_ID_HERE` dengan marketId yang relevan

```graphql
query MorphoMarketRateStats {
  MorphoInterestAccrual_aggregate(
    where: {marketId: {_eq: "MARKET_ID_HERE"}}
  ) {
    aggregate {
      count
      min { prevBorrowRate timestamp }
      max { prevBorrowRate timestamp }
      avg { prevBorrowRate }
      stddev { prevBorrowRate }
    }
  }
}
```

### 4.5 Morpho — Latest Interest Accruals
```graphql
query MorphoLatest {
  MorphoInterestAccrual(order_by: {timestamp: desc}, limit: 10) {
    timestamp
    blockNumber
    marketId
    prevBorrowRate
    borrowAPY
    interest
    feeShares
  }
}
```

### 4.6 Morpho — Markets with Highest Average Rate
```graphql
query MorphoHighestRateMarkets {
  MorphoInterestAccrual(
    distinct_on: marketId
    order_by: {marketId: asc}
  ) {
    marketId
    prevBorrowRate
    borrowAPY
  }
}
```

### 4.7 Morpho — Total Interest Earned
```graphql
query MorphoTotalInterest {
  MorphoInterestAccrual_aggregate {
    aggregate {
      sum { interest feeShares }
    }
  }
}
```

---

## 5. Morpho — Supply & Withdraw Flows

### 5.1 Morpho Flow Counts
```graphql
query MorphoFlowCounts {
  supplies: MorphoSupplyWithdraw_aggregate(where: {eventType: {_eq: "Supply"}}) {
    aggregate { count }
  }
  withdraws: MorphoSupplyWithdraw_aggregate(where: {eventType: {_eq: "Withdraw"}}) {
    aggregate { count }
  }
}
```

### 5.2 Morpho Flow Volume
```graphql
query MorphoFlowVolume {
  supplies: MorphoSupplyWithdraw_aggregate(where: {eventType: {_eq: "Supply"}}) {
    aggregate {
      count
      sum { assets shares }
      avg { assets }
      max { assets }
    }
  }
  withdraws: MorphoSupplyWithdraw_aggregate(where: {eventType: {_eq: "Withdraw"}}) {
    aggregate {
      count
      sum { assets shares }
      avg { assets }
      max { assets }
    }
  }
}
```

### 5.3 Morpho Flow per Market
```graphql
query MorphoFlowByMarket {
  MorphoSupplyWithdraw(
    distinct_on: marketId
    order_by: {marketId: asc}
  ) {
    marketId
    eventType
  }
}
```

### 5.4 Morpho Recent Flows
```graphql
query MorphoRecentFlows {
  MorphoSupplyWithdraw(order_by: {timestamp: desc}, limit: 20) {
    timestamp
    blockNumber
    eventType
    marketId
    assets
    shares
  }
}
```

---

## 6. Compound III — Supply & Withdraw Analysis

### 6.1 Compound Flow Counts
```graphql
query CompoundFlowCounts {
  supplies: CompoundSupplyWithdraw_aggregate(where: {eventType: {_eq: "Supply"}}) {
    aggregate { count }
  }
  withdraws: CompoundSupplyWithdraw_aggregate(where: {eventType: {_eq: "Withdraw"}}) {
    aggregate { count }
  }
}
```

### 6.2 Compound Flow Volume
```graphql
query CompoundFlowVolume {
  supplies: CompoundSupplyWithdraw_aggregate(where: {eventType: {_eq: "Supply"}}) {
    aggregate {
      count
      sum { amount }
      avg { amount }
      min { amount }
      max { amount }
    }
  }
  withdraws: CompoundSupplyWithdraw_aggregate(where: {eventType: {_eq: "Withdraw"}}) {
    aggregate {
      count
      sum { amount }
      avg { amount }
      min { amount }
      max { amount }
    }
  }
}
```

### 6.3 Compound Latest Flows
```graphql
query CompoundLatest {
  CompoundSupplyWithdraw(order_by: {timestamp: desc}, limit: 20) {
    timestamp
    blockNumber
    eventType
    from
    to
    amount
  }
}
```

### 6.4 Compound Whale Activity
```graphql
query CompoundWhales {
  CompoundSupplyWithdraw(
    where: {amount: {_gt: "1000000000000"}}
    order_by: {amount: desc}
    limit: 20
  ) {
    timestamp
    eventType
    from
    to
    amount
  }
}
```

### 6.5 Compound Unique Users
```graphql
query CompoundUniqueFromAddresses {
  from_addresses: CompoundSupplyWithdraw_aggregate(distinct_on: from) {
    aggregate { count }
  }
  to_addresses: CompoundSupplyWithdraw_aggregate(distinct_on: to) {
    aggregate { count }
  }
}
```

---

## 7. Compound III — Liquidation (Absorb) Analysis

### 7.1 Liquidation Stats
```graphql
query CompoundLiquidationStats {
  CompoundAbsorb_aggregate {
    aggregate {
      count
      sum { usdValue collateralAbsorbed }
      avg { usdValue }
      min { usdValue timestamp }
      max { usdValue timestamp }
    }
  }
}
```

### 7.2 Recent Liquidations
```graphql
query CompoundRecentLiquidations {
  CompoundAbsorb(order_by: {timestamp: desc}, limit: 20) {
    timestamp
    blockNumber
    absorber
    borrower
    asset
    collateralAbsorbed
    usdValue
  }
}
```

### 7.3 Liquidation by Asset
```graphql
query CompoundLiquidationByAsset {
  CompoundAbsorb(distinct_on: asset) {
    asset
  }
}
```

### 7.4 Largest Liquidations
```graphql
query CompoundLargestLiquidations {
  CompoundAbsorb(order_by: {usdValue: desc}, limit: 20) {
    timestamp
    borrower
    asset
    collateralAbsorbed
    usdValue
  }
}
```

---

## 8. MetaMorpho Vault — Performance Analysis

### 8.1 Vault Total Assets Stats
```graphql
query VaultAssetStats {
  VaultTotalAssetsUpdate_aggregate {
    aggregate {
      count
      min { updatedTotalAssets timestamp }
      max { updatedTotalAssets timestamp }
      avg { updatedTotalAssets }
    }
  }
}
```

### 8.2 Vault Assets by Vault Address
```graphql
query VaultAssetsByVault {
  spark: VaultTotalAssetsUpdate_aggregate(
    where: {vaultAddress: {_eq: "0x7BfA7C4f149E7415b73bdeDfe609237e29CBF34A"}}
  ) {
    aggregate {
      count
      min { updatedTotalAssets timestamp }
      max { updatedTotalAssets timestamp }
    }
  }
  bluechip: VaultTotalAssetsUpdate_aggregate(
    where: {vaultAddress: {_eq: "0x8A034f069D59d62a4643ad42E49b846d036468D7"}}
  ) {
    aggregate {
      count
      min { updatedTotalAssets timestamp }
      max { updatedTotalAssets timestamp }
    }
  }
}
```

### 8.3 Vault Latest Total Assets (TVL)
```graphql
query VaultCurrentTVL {
  spark_latest: VaultTotalAssetsUpdate(
    where: {vaultAddress: {_eq: "0x7BfA7C4f149E7415b73bdeDfe609237e29CBF34A"}}
    order_by: {timestamp: desc}
    limit: 1
  ) {
    timestamp
    updatedTotalAssets
    vaultAddress
  }
  bluechip_latest: VaultTotalAssetsUpdate(
    where: {vaultAddress: {_eq: "0x8A034f069D59d62a4643ad42E49b846d036468D7"}}
    order_by: {timestamp: desc}
    limit: 1
  ) {
    timestamp
    updatedTotalAssets
    vaultAddress
  }
}
```

### 8.4 Vault TVL History (Sample setiap ~100 rows)
```graphql
query VaultTVLHistory {
  VaultTotalAssetsUpdate(
    where: {vaultAddress: {_eq: "0x7BfA7C4f149E7415b73bdeDfe609237e29CBF34A"}}
    order_by: {timestamp: asc}
    limit: 50
    offset: 0
  ) {
    timestamp
    blockNumber
    updatedTotalAssets
  }
}
```

### 8.5 Vault Deposit/Withdraw Count
```graphql
query VaultDepositWithdrawCounts {
  deposits: VaultDepositWithdraw_aggregate(where: {eventType: {_eq: "Deposit"}}) {
    aggregate { count }
  }
  withdrawals: VaultDepositWithdraw_aggregate(where: {eventType: {_eq: "Withdraw"}}) {
    aggregate { count }
  }
}
```

### 8.6 Vault Deposit/Withdraw Volume
```graphql
query VaultFlowVolume {
  deposits: VaultDepositWithdraw_aggregate(where: {eventType: {_eq: "Deposit"}}) {
    aggregate {
      count
      sum { assets shares }
      avg { assets }
      max { assets }
    }
  }
  withdrawals: VaultDepositWithdraw_aggregate(where: {eventType: {_eq: "Withdraw"}}) {
    aggregate {
      count
      sum { assets shares }
      avg { assets }
      max { assets }
    }
  }
}
```

### 8.7 Vault Recent Activity
```graphql
query VaultRecentActivity {
  VaultDepositWithdraw(order_by: {timestamp: desc}, limit: 20) {
    timestamp
    blockNumber
    eventType
    vaultAddress
    sender
    owner
    assets
    shares
  }
}
```

---

## 9. HourlyYieldSnapshot — Aggregated Analysis

### 9.1 Snapshot Count per Protocol
```graphql
query SnapshotCounts {
  aave: HourlyYieldSnapshot_aggregate(where: {protocol: {_eq: "aave"}}) {
    aggregate { count }
  }
  morpho: HourlyYieldSnapshot_aggregate(where: {protocol: {_eq: "morpho"}}) {
    aggregate { count }
  }
  compound: HourlyYieldSnapshot_aggregate(where: {protocol: {_eq: "compound"}}) {
    aggregate { count }
  }
}
```

### 9.2 Aave Hourly APY Stats
```graphql
query AaveHourlyAPYStats {
  HourlyYieldSnapshot_aggregate(where: {protocol: {_eq: "aave"}}) {
    aggregate {
      count
      min { supplyAPY borrowAPY timestamp }
      max { supplyAPY borrowAPY timestamp }
      avg { supplyAPY borrowAPY }
      stddev { supplyAPY borrowAPY }
    }
  }
}
```

### 9.3 Morpho Hourly APY Stats
```graphql
query MorphoHourlyAPYStats {
  HourlyYieldSnapshot_aggregate(where: {protocol: {_eq: "morpho"}}) {
    aggregate {
      count
      min { supplyAPY borrowAPY timestamp }
      max { supplyAPY borrowAPY timestamp }
      avg { supplyAPY borrowAPY }
      stddev { supplyAPY borrowAPY }
    }
  }
}
```

### 9.4 Latest Snapshots per Protocol
```graphql
query LatestSnapshots {
  aave: HourlyYieldSnapshot(
    where: {protocol: {_eq: "aave"}}
    order_by: {timestamp: desc}
    limit: 5
  ) {
    id
    timestamp
    protocol
    supplyAPY
    borrowAPY
    tvl
    eventCount
  }
  morpho: HourlyYieldSnapshot(
    where: {protocol: {_eq: "morpho"}}
    order_by: {timestamp: desc}
    limit: 5
  ) {
    id
    timestamp
    protocol
    supplyAPY
    borrowAPY
    tvl
    eventCount
  }
  compound: HourlyYieldSnapshot(
    where: {protocol: {_eq: "compound"}}
    order_by: {timestamp: desc}
    limit: 5
  ) {
    id
    timestamp
    protocol
    supplyAPY
    borrowAPY
    tvl
    eventCount
  }
}
```

### 9.5 Oldest Snapshots (First Data)
```graphql
query FirstSnapshots {
  aave: HourlyYieldSnapshot(
    where: {protocol: {_eq: "aave"}}
    order_by: {timestamp: asc}
    limit: 5
  ) {
    id
    timestamp
    protocol
    supplyAPY
    borrowAPY
    tvl
    eventCount
  }
  morpho: HourlyYieldSnapshot(
    where: {protocol: {_eq: "morpho"}}
    order_by: {timestamp: asc}
    limit: 5
  ) {
    id
    timestamp
    protocol
    supplyAPY
    borrowAPY
    tvl
    eventCount
  }
}
```

### 9.6 High APY Snapshots (Outlier Detection)
```graphql
query HighAPYSnapshots {
  HourlyYieldSnapshot(
    where: {supplyAPY: {_gt: "0.5"}}
    order_by: {supplyAPY: desc}
    limit: 20
  ) {
    timestamp
    protocol
    supplyAPY
    borrowAPY
    tvl
    eventCount
  }
}
```

### 9.7 Zero APY Snapshots (Data Gap Detection)
```graphql
query ZeroAPYSnapshots {
  HourlyYieldSnapshot_aggregate(
    where: {supplyAPY: {_eq: "0"}}
  ) {
    aggregate { count }
  }
}
```

---

## 10. Cross-Protocol Comparison

### 10.1 All Protocols APY Summary
```graphql
query CrossProtocolAPYSummary {
  aave: HourlyYieldSnapshot_aggregate(where: {protocol: {_eq: "aave"}}) {
    aggregate {
      count
      avg { supplyAPY borrowAPY }
      min { supplyAPY }
      max { supplyAPY }
      stddev { supplyAPY }
    }
  }
  morpho: HourlyYieldSnapshot_aggregate(where: {protocol: {_eq: "morpho"}}) {
    aggregate {
      count
      avg { supplyAPY borrowAPY }
      min { supplyAPY }
      max { supplyAPY }
      stddev { supplyAPY }
    }
  }
  compound: HourlyYieldSnapshot_aggregate(where: {protocol: {_eq: "compound"}}) {
    aggregate {
      count
      avg { supplyAPY borrowAPY }
      min { supplyAPY }
      max { supplyAPY }
      stddev { supplyAPY }
    }
  }
}
```

### 10.2 Event Density Comparison
```graphql
query EventDensity {
  aave_events: AaveReserveUpdate_aggregate {
    aggregate { count }
  }
  aave_flows: AaveSupplyWithdraw_aggregate {
    aggregate { count }
  }
  morpho_events: MorphoInterestAccrual_aggregate {
    aggregate { count }
  }
  morpho_flows: MorphoSupplyWithdraw_aggregate {
    aggregate { count }
  }
  compound_flows: CompoundSupplyWithdraw_aggregate {
    aggregate { count }
  }
  compound_liquidations: CompoundAbsorb_aggregate {
    aggregate { count }
  }
  vault_assets: VaultTotalAssetsUpdate_aggregate {
    aggregate { count }
  }
  vault_flows: VaultDepositWithdraw_aggregate {
    aggregate { count }
  }
  hourly_snapshots: HourlyYieldSnapshot_aggregate {
    aggregate { count }
  }
}
```

---

## 11. Data Quality Checks

### 11.1 Check for Null/Zero Values
```graphql
query DataQualityNulls {
  aave_zero_rate: AaveReserveUpdate_aggregate(
    where: {liquidityRate: {_eq: "0"}}
  ) {
    aggregate { count }
  }
  morpho_zero_rate: MorphoInterestAccrual_aggregate(
    where: {prevBorrowRate: {_eq: "0"}}
  ) {
    aggregate { count }
  }
  snapshot_zero_apy: HourlyYieldSnapshot_aggregate(
    where: {supplyAPY: {_eq: "0"}}
  ) {
    aggregate { count }
  }
}
```

### 11.2 Check Timestamp Ordering (Gaps Detection)
```graphql
query TimestampGapCheck {
  aave_first_last: AaveReserveUpdate_aggregate {
    aggregate {
      count
      min { timestamp blockNumber }
      max { timestamp blockNumber }
    }
  }
  morpho_first_last: MorphoInterestAccrual_aggregate {
    aggregate {
      count
      min { timestamp blockNumber }
      max { timestamp blockNumber }
    }
  }
  compound_first_last: CompoundSupplyWithdraw_aggregate {
    aggregate {
      count
      min { timestamp blockNumber }
      max { timestamp blockNumber }
    }
  }
}
```

### 11.3 Block Number Continuity
```graphql
query BlockRanges {
  aave: AaveReserveUpdate_aggregate {
    aggregate {
      min { blockNumber }
      max { blockNumber }
    }
  }
  morpho: MorphoInterestAccrual_aggregate {
    aggregate {
      min { blockNumber }
      max { blockNumber }
    }
  }
  compound: CompoundSupplyWithdraw_aggregate {
    aggregate {
      min { blockNumber }
      max { blockNumber }
    }
  }
}
```

### 11.4 Variance Analysis (APY Stability)
```graphql
query APYVariance {
  aave: HourlyYieldSnapshot_aggregate(where: {protocol: {_eq: "aave"}}) {
    aggregate {
      variance { supplyAPY borrowAPY }
      stddev { supplyAPY borrowAPY }
    }
  }
  morpho: HourlyYieldSnapshot_aggregate(where: {protocol: {_eq: "morpho"}}) {
    aggregate {
      variance { supplyAPY borrowAPY }
      stddev { supplyAPY borrowAPY }
    }
  }
}
```

---

## 12. Time-Based Analysis

### 12.1 Aave Rate Samples by Time Period
> Ubah timestamp filter sesuai kebutuhan. Contoh di bawah: 1 minggu terakhir

```graphql
query AaveRatesLastWeek {
  AaveReserveUpdate(
    where: {timestamp: {_gt: 1741564800}}
    order_by: {timestamp: asc}
    limit: 100
  ) {
    timestamp
    liquidityRate
    variableBorrowRate
    liquidityIndex
  }
}
```

### 12.2 Snapshot Data with Pagination (untuk Time Series)
```graphql
query SnapshotTimeSeries {
  HourlyYieldSnapshot(
    where: {protocol: {_eq: "aave"}}
    order_by: {timestamp: asc}
    limit: 100
    offset: 0
  ) {
    timestamp
    supplyAPY
    borrowAPY
    tvl
    eventCount
  }
}
```

### 12.3 Recent Activity (Last 24h ~ timestamp > now - 86400)
```graphql
query RecentActivity {
  aave_recent: AaveReserveUpdate_aggregate(
    where: {timestamp: {_gt: 1741478400}}
  ) {
    aggregate { count }
  }
  morpho_recent: MorphoInterestAccrual_aggregate(
    where: {timestamp: {_gt: 1741478400}}
  ) {
    aggregate { count }
  }
  compound_recent: CompoundSupplyWithdraw_aggregate(
    where: {timestamp: {_gt: 1741478400}}
  ) {
    aggregate { count }
  }
}
```

---

## 13. TVL Analysis

### 13.1 Vault TVL Trend (Spark USDC Vault)
```graphql
query SparkVaultTVLTrend {
  VaultTotalAssetsUpdate(
    where: {vaultAddress: {_eq: "0x7BfA7C4f149E7415b73bdeDfe609237e29CBF34A"}}
    order_by: {timestamp: desc}
    limit: 50
  ) {
    timestamp
    blockNumber
    updatedTotalAssets
  }
}
```

### 13.2 Vault TVL Trend (Blue Chip USDC Vault)
```graphql
query BlueChipVaultTVLTrend {
  VaultTotalAssetsUpdate(
    where: {vaultAddress: {_eq: "0x8A034f069D59d62a4643ad42E49b846d036468D7"}}
    order_by: {timestamp: desc}
    limit: 50
  ) {
    timestamp
    blockNumber
    updatedTotalAssets
  }
}
```

### 13.3 HourlyYieldSnapshot TVL Stats
```graphql
query SnapshotTVLStats {
  aave_tvl: HourlyYieldSnapshot_aggregate(
    where: {protocol: {_eq: "aave"}, tvl: {_gt: "0"}}
  ) {
    aggregate {
      count
      min { tvl }
      max { tvl }
      avg { tvl }
    }
  }
  morpho_tvl: HourlyYieldSnapshot_aggregate(
    where: {protocol: {_eq: "morpho"}, tvl: {_gt: "0"}}
  ) {
    aggregate {
      count
      min { tvl }
      max { tvl }
      avg { tvl }
    }
  }
}
```

---

## 14. Net Flow Analysis (Supply - Withdraw)

### 14.1 Aave Net Flow Stats
```graphql
query AaveNetFlowComponents {
  total_supply: AaveSupplyWithdraw_aggregate(
    where: {eventType: {_eq: "Supply"}}
  ) {
    aggregate {
      sum { amount }
      count
    }
  }
  total_withdraw: AaveSupplyWithdraw_aggregate(
    where: {eventType: {_eq: "Withdraw"}}
  ) {
    aggregate {
      sum { amount }
      count
    }
  }
}
```

### 14.2 Compound Net Flow Stats
```graphql
query CompoundNetFlowComponents {
  total_supply: CompoundSupplyWithdraw_aggregate(
    where: {eventType: {_eq: "Supply"}}
  ) {
    aggregate {
      sum { amount }
      count
    }
  }
  total_withdraw: CompoundSupplyWithdraw_aggregate(
    where: {eventType: {_eq: "Withdraw"}}
  ) {
    aggregate {
      sum { amount }
      count
    }
  }
}
```

---

## Tips Penggunaan

1. **Timestamp conversion**: Semua timestamp dalam Unix seconds. Gunakan [epochconverter.com](https://www.epochconverter.com/) untuk konversi.

2. **USDC Decimals**: Amount USDC dalam raw (6 decimals). Bagi dengan 1,000,000 untuk nilai USD.
   - Contoh: `1000000000000` = 1,000,000 USDC (1 juta USD)

3. **Aave APY Calculation** (dari liquidityRate):
   - `APY = liquidityRate / 1e27`
   - Contoh: `liquidityRate = 56500000000000000000000000` → APY = 0.0565 = 5.65%

4. **Morpho APY Calculation** (dari prevBorrowRate):
   - `APY = prevBorrowRate × 31536000 / 1e18`
   - prevBorrowRate adalah per-second rate

5. **Pagination**: Untuk data besar, gunakan `limit` dan `offset`:
   ```graphql
   Entity(limit: 1000, offset: 0, order_by: {timestamp: asc})
   ```

6. **Filter by Time Range**: Gunakan `where` dengan timestamp:
   ```graphql
   where: {timestamp: {_gte: START_TIMESTAMP, _lte: END_TIMESTAMP}}
   ```

7. **Morpho Market Filtering**: Data Morpho mencakup 170+ market. Filter by `marketId` untuk USDC-only analysis.
