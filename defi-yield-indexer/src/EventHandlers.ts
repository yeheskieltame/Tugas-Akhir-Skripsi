import {
  AaveV3Pool,
  MorphoBlue,
  MetaMorphoVault,
  CompoundIII,
} from "../generated";
import BigNumber from "bignumber.js";

// ============================================================
// CONSTANTS
// ============================================================

// USDC address on Base (native Circle USDC)
const USDC_ADDRESS = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913".toLowerCase();

// Seconds per year for APY calculations (used by Morpho per-second rates)
const SECONDS_PER_YEAR = 365 * 24 * 3600; // 31536000

// RAY = 1e27 (Aave's precision format)
const RAY_BN = new BigNumber("1e27");

// WAD = 1e18 (Morpho/Compound precision format)
const WAD_BN = new BigNumber("1e18");

const ZERO = new BigNumber(0);

// ============================================================
// HELPER FUNCTIONS
// ============================================================

/**
 * Convert Aave RAY rate to APY decimal.
 * Aave V3 liquidityRate & variableBorrowRate are ALREADY annualized in RAY format.
 * APY = rate / 1e27  (e.g., 5.6e25 / 1e27 = 0.056 = 5.6%)
 */
function aaveRayToAPY(rayRate: bigint) {
  return new BigNumber(rayRate.toString()).div(RAY_BN);
}

/**
 * Convert Morpho WAD rate (per second) to APY.
 * Morpho prevBorrowRate is per-second in WAD (1e18).
 * APY ≈ rate * SECONDS_PER_YEAR / WAD
 */
function morphoWadRateToAPY(wadRate: bigint) {
  return new BigNumber(wadRate.toString())
    .times(SECONDS_PER_YEAR)
    .div(WAD_BN);
}

/**
 * Round unix timestamp to the nearest hour.
 */
function roundToHour(timestamp: number): number {
  return Math.floor(timestamp / 3600) * 3600;
}

// ============================================================
// AAVE V3 EVENT HANDLERS
// ============================================================

/**
 * ReserveDataUpdated - Main event for tracking Aave yield rates.
 * Contains the current liquidity rate (= supply APY) and borrow rate.
 */
AaveV3Pool.ReserveDataUpdated.handler(async ({ event, context }) => {
  // Only index USDC reserve updates
  if (event.params.reserve.toLowerCase() !== USDC_ADDRESS) return;

  const supplyAPY = aaveRayToAPY(event.params.liquidityRate);
  const borrowAPY = aaveRayToAPY(event.params.variableBorrowRate);

  const id = `aave-rate-${event.transaction.hash}-${event.logIndex}`;

  context.AaveReserveUpdate.set({
    id,
    reserve: event.params.reserve,
    liquidityRate: event.params.liquidityRate,
    stableBorrowRate: event.params.stableBorrowRate,
    variableBorrowRate: event.params.variableBorrowRate,
    liquidityIndex: event.params.liquidityIndex,
    variableBorrowIndex: event.params.variableBorrowIndex,
    supplyAPY,
    borrowAPY,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });

  // Update hourly snapshot
  const hourTs = roundToHour(event.block.timestamp);
  const snapshotId = `aave_v3-${hourTs}`;
  const existing = await context.HourlyYieldSnapshot.get(snapshotId);

  if (existing) {
    context.HourlyYieldSnapshot.set({
      ...existing,
      supplyAPY,
      borrowAPY,
      updateCount: existing.updateCount + 1,
      blockNumber: event.block.number,
    });
  } else {
    context.HourlyYieldSnapshot.set({
      id: snapshotId,
      protocol: "aave_v3",
      hourTimestamp: hourTs,
      supplyAPY,
      borrowAPY,
      totalSupplyUSD: ZERO,
      totalBorrowUSD: ZERO,
      utilizationRate: ZERO,
      netFlowUSD: ZERO,
      supplyCount: 0,
      withdrawCount: 0,
      updateCount: 1,
      blockNumber: event.block.number,
    });
  }
});

/**
 * Supply - Tracks liquidity inflows to Aave USDC reserve.
 */
AaveV3Pool.Supply.handler(async ({ event, context }) => {
  if (event.params.reserve.toLowerCase() !== USDC_ADDRESS) return;

  context.AaveSupplyWithdraw.set({
    id: `aave-supply-${event.transaction.hash}-${event.logIndex}`,
    eventType: "supply",
    reserve: event.params.reserve,
    user: event.params.onBehalfOf,
    amount: event.params.amount,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });

  // Update hourly snapshot
  const hourTs = roundToHour(event.block.timestamp);
  const snapshotId = `aave_v3-${hourTs}`;
  const existing = await context.HourlyYieldSnapshot.get(snapshotId);

  if (existing) {
    context.HourlyYieldSnapshot.set({
      ...existing,
      supplyCount: existing.supplyCount + 1,
      blockNumber: event.block.number,
    });
  } else {
    context.HourlyYieldSnapshot.set({
      id: snapshotId,
      protocol: "aave_v3",
      hourTimestamp: hourTs,
      supplyAPY: ZERO,
      borrowAPY: ZERO,
      totalSupplyUSD: ZERO,
      totalBorrowUSD: ZERO,
      utilizationRate: ZERO,
      netFlowUSD: ZERO,
      supplyCount: 1,
      withdrawCount: 0,
      updateCount: 0,
      blockNumber: event.block.number,
    });
  }
});

/**
 * Withdraw - Tracks liquidity outflows from Aave USDC reserve.
 */
AaveV3Pool.Withdraw.handler(async ({ event, context }) => {
  if (event.params.reserve.toLowerCase() !== USDC_ADDRESS) return;

  context.AaveSupplyWithdraw.set({
    id: `aave-withdraw-${event.transaction.hash}-${event.logIndex}`,
    eventType: "withdraw",
    reserve: event.params.reserve,
    user: event.params.user,
    amount: event.params.amount,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });

  const hourTs = roundToHour(event.block.timestamp);
  const snapshotId = `aave_v3-${hourTs}`;
  const existing = await context.HourlyYieldSnapshot.get(snapshotId);

  if (existing) {
    context.HourlyYieldSnapshot.set({
      ...existing,
      withdrawCount: existing.withdrawCount + 1,
      blockNumber: event.block.number,
    });
  } else {
    context.HourlyYieldSnapshot.set({
      id: snapshotId,
      protocol: "aave_v3",
      hourTimestamp: hourTs,
      supplyAPY: ZERO,
      borrowAPY: ZERO,
      totalSupplyUSD: ZERO,
      totalBorrowUSD: ZERO,
      utilizationRate: ZERO,
      netFlowUSD: ZERO,
      supplyCount: 0,
      withdrawCount: 1,
      updateCount: 0,
      blockNumber: event.block.number,
    });
  }
});

// ============================================================
// MORPHO BLUE EVENT HANDLERS
// ============================================================

/**
 * AccrueInterest - Main event for Morpho rate tracking.
 */
MorphoBlue.AccrueInterest.handler(async ({ event, context }) => {
  const borrowAPY = morphoWadRateToAPY(event.params.prevBorrowRate);

  context.MorphoInterestAccrual.set({
    id: `morpho-rate-${event.transaction.hash}-${event.logIndex}`,
    marketId: event.params.id,
    prevBorrowRate: event.params.prevBorrowRate,
    interest: event.params.interest,
    feeShares: event.params.feeShares,
    borrowAPY,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });

  // Update hourly snapshot
  const hourTs = roundToHour(event.block.timestamp);
  const snapshotId = `morpho_blue-${hourTs}`;
  const existing = await context.HourlyYieldSnapshot.get(snapshotId);

  if (existing) {
    context.HourlyYieldSnapshot.set({
      ...existing,
      borrowAPY,
      updateCount: existing.updateCount + 1,
      blockNumber: event.block.number,
    });
  } else {
    context.HourlyYieldSnapshot.set({
      id: snapshotId,
      protocol: "morpho_blue",
      hourTimestamp: hourTs,
      supplyAPY: ZERO,
      borrowAPY,
      totalSupplyUSD: ZERO,
      totalBorrowUSD: ZERO,
      utilizationRate: ZERO,
      netFlowUSD: ZERO,
      supplyCount: 0,
      withdrawCount: 0,
      updateCount: 1,
      blockNumber: event.block.number,
    });
  }
});

/**
 * Supply - Tracks deposits to Morpho Blue markets.
 */
MorphoBlue.Supply.handler(async ({ event, context }) => {
  context.MorphoSupplyWithdraw.set({
    id: `morpho-supply-${event.transaction.hash}-${event.logIndex}`,
    eventType: "supply",
    marketId: event.params.id,
    caller: event.params.caller,
    onBehalfOf: event.params.onBehalfOf,
    assets: event.params.assets,
    shares: event.params.shares,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });

  const hourTs = roundToHour(event.block.timestamp);
  const snapshotId = `morpho_blue-${hourTs}`;
  const existing = await context.HourlyYieldSnapshot.get(snapshotId);

  if (existing) {
    context.HourlyYieldSnapshot.set({
      ...existing,
      supplyCount: existing.supplyCount + 1,
      blockNumber: event.block.number,
    });
  } else {
    context.HourlyYieldSnapshot.set({
      id: snapshotId,
      protocol: "morpho_blue",
      hourTimestamp: hourTs,
      supplyAPY: ZERO,
      borrowAPY: ZERO,
      totalSupplyUSD: ZERO,
      totalBorrowUSD: ZERO,
      utilizationRate: ZERO,
      netFlowUSD: ZERO,
      supplyCount: 1,
      withdrawCount: 0,
      updateCount: 0,
      blockNumber: event.block.number,
    });
  }
});

/**
 * Withdraw - Tracks withdrawals from Morpho Blue markets.
 */
MorphoBlue.Withdraw.handler(async ({ event, context }) => {
  context.MorphoSupplyWithdraw.set({
    id: `morpho-withdraw-${event.transaction.hash}-${event.logIndex}`,
    eventType: "withdraw",
    marketId: event.params.id,
    caller: event.params.caller,
    onBehalfOf: event.params.onBehalfOf,
    assets: event.params.assets,
    shares: event.params.shares,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });

  const hourTs = roundToHour(event.block.timestamp);
  const snapshotId = `morpho_blue-${hourTs}`;
  const existing = await context.HourlyYieldSnapshot.get(snapshotId);

  if (existing) {
    context.HourlyYieldSnapshot.set({
      ...existing,
      withdrawCount: existing.withdrawCount + 1,
      blockNumber: event.block.number,
    });
  } else {
    context.HourlyYieldSnapshot.set({
      id: snapshotId,
      protocol: "morpho_blue",
      hourTimestamp: hourTs,
      supplyAPY: ZERO,
      borrowAPY: ZERO,
      totalSupplyUSD: ZERO,
      totalBorrowUSD: ZERO,
      utilizationRate: ZERO,
      netFlowUSD: ZERO,
      supplyCount: 0,
      withdrawCount: 1,
      updateCount: 0,
      blockNumber: event.block.number,
    });
  }
});

// ============================================================
// METAMORPHO VAULT EVENT HANDLERS
// ============================================================

/**
 * Deposit - Tracks deposits to MetaMorpho vaults (ERC4626).
 */
MetaMorphoVault.Deposit.handler(async ({ event, context }) => {
  context.VaultDepositWithdraw.set({
    id: `vault-deposit-${event.transaction.hash}-${event.logIndex}`,
    eventType: "deposit",
    vaultAddress: event.srcAddress,
    sender: event.params.sender,
    owner: event.params.owner,
    assets: event.params.assets,
    shares: event.params.shares,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });
});

/**
 * Withdraw - Tracks withdrawals from MetaMorpho vaults.
 */
MetaMorphoVault.Withdraw.handler(async ({ event, context }) => {
  context.VaultDepositWithdraw.set({
    id: `vault-withdraw-${event.transaction.hash}-${event.logIndex}`,
    eventType: "withdraw",
    vaultAddress: event.srcAddress,
    sender: event.params.sender,
    owner: event.params.owner,
    assets: event.params.assets,
    shares: event.params.shares,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });
});

/**
 * UpdateLastTotalAssets - Tracks total asset changes in MetaMorpho vaults.
 * Critical for computing vault APY over time.
 */
MetaMorphoVault.UpdateLastTotalAssets.handler(async ({ event, context }) => {
  context.VaultTotalAssetsUpdate.set({
    id: `vault-assets-${event.transaction.hash}-${event.logIndex}`,
    vaultAddress: event.srcAddress,
    updatedTotalAssets: event.params.updatedTotalAssets,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });
});

// ============================================================
// COMPOUND III EVENT HANDLERS
// ============================================================

/**
 * Supply - Tracks deposits to Compound III USDC market.
 */
CompoundIII.Supply.handler(async ({ event, context }) => {
  context.CompoundSupplyWithdraw.set({
    id: `compound-supply-${event.transaction.hash}-${event.logIndex}`,
    eventType: "supply",
    from: event.params.from,
    to: event.params.dst,
    amount: event.params.amount,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });

  const hourTs = roundToHour(event.block.timestamp);
  const snapshotId = `compound_iii-${hourTs}`;
  const existing = await context.HourlyYieldSnapshot.get(snapshotId);

  if (existing) {
    context.HourlyYieldSnapshot.set({
      ...existing,
      supplyCount: existing.supplyCount + 1,
      blockNumber: event.block.number,
    });
  } else {
    context.HourlyYieldSnapshot.set({
      id: snapshotId,
      protocol: "compound_iii",
      hourTimestamp: hourTs,
      supplyAPY: ZERO,
      borrowAPY: ZERO,
      totalSupplyUSD: ZERO,
      totalBorrowUSD: ZERO,
      utilizationRate: ZERO,
      netFlowUSD: ZERO,
      supplyCount: 1,
      withdrawCount: 0,
      updateCount: 0,
      blockNumber: event.block.number,
    });
  }
});

/**
 * Withdraw - Tracks withdrawals from Compound III.
 */
CompoundIII.Withdraw.handler(async ({ event, context }) => {
  context.CompoundSupplyWithdraw.set({
    id: `compound-withdraw-${event.transaction.hash}-${event.logIndex}`,
    eventType: "withdraw",
    from: event.params.src,
    to: event.params.to,
    amount: event.params.amount,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });

  const hourTs = roundToHour(event.block.timestamp);
  const snapshotId = `compound_iii-${hourTs}`;
  const existing = await context.HourlyYieldSnapshot.get(snapshotId);

  if (existing) {
    context.HourlyYieldSnapshot.set({
      ...existing,
      withdrawCount: existing.withdrawCount + 1,
      blockNumber: event.block.number,
    });
  } else {
    context.HourlyYieldSnapshot.set({
      id: snapshotId,
      protocol: "compound_iii",
      hourTimestamp: hourTs,
      supplyAPY: ZERO,
      borrowAPY: ZERO,
      totalSupplyUSD: ZERO,
      totalBorrowUSD: ZERO,
      utilizationRate: ZERO,
      netFlowUSD: ZERO,
      supplyCount: 0,
      withdrawCount: 1,
      updateCount: 0,
      blockNumber: event.block.number,
    });
  }
});

/**
 * AbsorbCollateral - Tracks liquidation events (risk signal for model).
 */
CompoundIII.AbsorbCollateral.handler(async ({ event, context }) => {
  context.CompoundAbsorb.set({
    id: `compound-absorb-${event.transaction.hash}-${event.logIndex}`,
    absorber: event.params.absorber,
    borrower: event.params.borrower,
    asset: event.params.asset,
    collateralAbsorbed: event.params.collateralAbsorbed,
    usdValue: event.params.usdValue,
    blockNumber: event.block.number,
    timestamp: event.block.timestamp,
    transactionHash: event.transaction.hash,
  });
});
