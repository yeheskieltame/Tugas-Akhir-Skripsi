/**
 * Export per-market/vault CSV files for LSTM training.
 * Each vault/market gets its own file with hourly aggregated data.
 *
 * Output format: {identifier}_{protocol}.csv
 * Streaming approach: fetch batches → aggregate by hour → write to disk.
 *
 * Run with: npx tsx src/export-per-market.ts
 */

import * as fs from "fs";
import * as path from "path";

const HASURA_URL = process.env.HASURA_URL || "http://localhost:8080/v1/graphql";
const HASURA_SECRET = process.env.HASURA_ADMIN_SECRET || "testing";
const OUTPUT_DIR = path.join(__dirname, "..", "exported_data", "per_market");

const RAY = 1e27;
const WAD = 1e18;
const SECONDS_PER_YEAR = 31536000;
const HOUR = 3600;

interface GraphQLResponse {
  data?: Record<string, any[]>;
  errors?: any[];
}

async function queryHasura(query: string): Promise<GraphQLResponse> {
  const response = await fetch(HASURA_URL, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "x-hasura-admin-secret": HASURA_SECRET,
    },
    body: JSON.stringify({ query }),
  });
  return response.json() as Promise<GraphQLResponse>;
}

function floorHour(ts: number): number {
  return Math.floor(ts / HOUR) * HOUR;
}

function escapeCSV(val: any): string {
  if (val === null || val === undefined) return "";
  const str = String(val);
  if (str.includes(",") || str.includes('"') || str.includes("\n")) {
    return `"${str.replace(/"/g, '""')}"`;
  }
  return str;
}

// ============================================================
// HOURLY BUCKET
// ============================================================
interface HourlyBucket {
  timestamp: number;
  // Rate fields (last value per hour)
  supplyAPY: number | null;
  borrowAPY: number | null;
  liquidityIndex: string | null;
  variableBorrowIndex: string | null;
  // Flow fields (accumulated)
  supplyVolume: number;
  withdrawVolume: number;
  supplyCount: number;
  withdrawCount: number;
  rateUpdateCount: number;
  // Extra
  totalAssets: number | null; // for vault
  interest: number;
}

function newBucket(ts: number): HourlyBucket {
  return {
    timestamp: ts,
    supplyAPY: null,
    borrowAPY: null,
    liquidityIndex: null,
    variableBorrowIndex: null,
    supplyVolume: 0,
    withdrawVolume: 0,
    supplyCount: 0,
    withdrawCount: 0,
    rateUpdateCount: 0,
    totalAssets: null,
    interest: 0,
  };
}

// ============================================================
// STREAMING FETCH
// ============================================================
async function streamBatches(
  queryTemplate: string,
  entityName: string,
  onBatch: (rows: any[]) => void,
  batchSize = 10000
): Promise<number> {
  let offset = 0;
  let total = 0;

  while (true) {
    const query = queryTemplate.replace(
      "__PAGINATION__",
      `limit: ${batchSize}, offset: ${offset}`
    );
    const result = await queryHasura(query);

    if (result.errors) {
      console.error(`    Error: ${result.errors[0]?.message}`);
      break;
    }

    const batch = result.data?.[entityName] || [];
    if (batch.length === 0) break;

    onBatch(batch);
    total += batch.length;

    if (batch.length < batchSize) break;
    offset += batchSize;
    process.stdout.write(`\r    Fetched ${total.toLocaleString()} rows...`);
  }

  return total;
}

// ============================================================
// WRITE BUCKETS TO CSV
// ============================================================
function writeBucketsToCSV(
  fileName: string,
  buckets: Map<number, HourlyBucket>,
  columns: { key: string; header: string; format: (b: HourlyBucket) => any }[]
) {
  const sorted = Array.from(buckets.values()).sort(
    (a, b) => a.timestamp - b.timestamp
  );

  if (sorted.length === 0) {
    console.log(`    No data for ${fileName}`);
    return;
  }

  const filePath = path.join(OUTPUT_DIR, fileName);
  const stream = fs.createWriteStream(filePath);

  // Header
  stream.write(
    ["timestamp", "datetime", ...columns.map((c) => c.header)].join(",") + "\n"
  );

  // Rows
  const CHUNK = 5000;
  for (let i = 0; i < sorted.length; i += CHUNK) {
    const lines = sorted.slice(i, i + CHUNK).map((bucket) => {
      const vals = [
        bucket.timestamp,
        new Date(bucket.timestamp * 1000).toISOString(),
        ...columns.map((c) => escapeCSV(c.format(bucket))),
      ];
      return vals.join(",");
    });
    stream.write(lines.join("\n") + "\n");
  }

  stream.end();

  const first = sorted[0];
  const last = sorted[sorted.length - 1];
  const days = Math.round(
    (last.timestamp - first.timestamp) / 86400
  );
  console.log(
    `\r    ✓ ${fileName} — ${sorted.length.toLocaleString()} hours (${days} days)`
  );
}

// ============================================================
// 1. AAVE USDC
// ============================================================
async function exportAave() {
  console.log("\n[AAVE] usdc_aave.csv");
  const buckets = new Map<number, HourlyBucket>();

  // Phase 1: Rate updates
  console.log("  Phase 1: Rate updates...");
  const rateCount = await streamBatches(
    `{
      AaveReserveUpdate(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        liquidityRate
        variableBorrowRate
        liquidityIndex
        variableBorrowIndex
      }
    }`,
    "AaveReserveUpdate",
    (rows) => {
      for (const r of rows) {
        const hour = floorHour(r.timestamp);
        if (!buckets.has(hour)) buckets.set(hour, newBucket(hour));
        const b = buckets.get(hour)!;
        // Keep LAST value per hour (most recent snapshot)
        b.supplyAPY = parseFloat(r.liquidityRate) / RAY;
        b.borrowAPY = parseFloat(r.variableBorrowRate) / RAY;
        b.liquidityIndex = r.liquidityIndex;
        b.variableBorrowIndex = r.variableBorrowIndex;
        b.rateUpdateCount++;
      }
    }
  );
  console.log(`\r    Rate events: ${rateCount.toLocaleString()}`);

  // Phase 2: Supply/Withdraw flows
  console.log("  Phase 2: Supply/Withdraw flows...");
  const flowCount = await streamBatches(
    `{
      AaveSupplyWithdraw(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        eventType
        amount
      }
    }`,
    "AaveSupplyWithdraw",
    (rows) => {
      for (const r of rows) {
        const hour = floorHour(r.timestamp);
        if (!buckets.has(hour)) buckets.set(hour, newBucket(hour));
        const b = buckets.get(hour)!;
        const amountUSDC = parseFloat(r.amount) / 1e6;
        if (r.eventType === "supply" || r.eventType === "Supply") {
          b.supplyVolume += amountUSDC;
          b.supplyCount++;
        } else {
          b.withdrawVolume += amountUSDC;
          b.withdrawCount++;
        }
      }
    }
  );
  console.log(`\r    Flow events: ${flowCount.toLocaleString()}`);

  // Write CSV
  writeBucketsToCSV("usdc_aave.csv", buckets, [
    { key: "supplyAPY", header: "supply_apy", format: (b) => b.supplyAPY ?? "" },
    { key: "borrowAPY", header: "borrow_apy", format: (b) => b.borrowAPY ?? "" },
    {
      key: "supplyVolume",
      header: "supply_volume_usdc",
      format: (b) => b.supplyVolume.toFixed(2),
    },
    {
      key: "withdrawVolume",
      header: "withdraw_volume_usdc",
      format: (b) => b.withdrawVolume.toFixed(2),
    },
    {
      key: "netFlow",
      header: "net_flow_usdc",
      format: (b) => (b.supplyVolume - b.withdrawVolume).toFixed(2),
    },
    { key: "supplyCount", header: "supply_count", format: (b) => b.supplyCount },
    {
      key: "withdrawCount",
      header: "withdraw_count",
      format: (b) => b.withdrawCount,
    },
    {
      key: "rateUpdateCount",
      header: "rate_update_count",
      format: (b) => b.rateUpdateCount,
    },
    {
      key: "liquidityIndex",
      header: "liquidity_index",
      format: (b) => b.liquidityIndex ?? "",
    },
  ]);
}

// ============================================================
// 2. MORPHO USDC MARKETS
// ============================================================
const MORPHO_USDC_MARKETS: { id: string; label: string }[] = [
  { id: "0x9103c3b4e834476c9a62ea009ba2c884ee42e94e6e314a26f04d312434191836", label: "0x9103" },
  { id: "0x8793cf302b8ffd655ab97bd1c695dbd967807e8367a65cb2f4edaf1380ba1bda", label: "0x8793" },
  { id: "0x1c21c59df9db44bf6f645d854ee710a8ca17b479451447e9f56758aee10a2fad", label: "0x1c21" },
  { id: "0x13c42741a359ac4a8aa8287d2be109dcf28344484f91185f9a79bd5a805a55ae", label: "0x13c4" },
  { id: "0xdb0bc9f10a174f29a345c5f30a719933f71ccea7a2a75a632a281929bba1b535", label: "0xdb0b" },
  { id: "0xdba352d93a64b17c71104cbddc6aef85cd432322a1446b5b65163cbbc615cd0c", label: "0xdba3" },
  { id: "0xa066f3893b780833699043f824e5bb88b8df039886f524f62b9a1ac83cb7f1f0", label: "0xa066" },
  { id: "0xa60e9b888f343351dece4df8251abe5858fc5db96e8624d614a6500c3a3085ea", label: "0xa60e" },
  { id: "0x1478d70d1fde3fd5b8eb5766e82b03aa56a1df72a54fc8cd33aad666b0bd5008", label: "0x1478" },
  { id: "0xf7e40290f8ca1d5848b3c129502599aa0f0602eb5f5235218797a34242719561", label: "0xf7e4" },
  { id: "0x67ebd84b2fb39e3bc5a13d97e4c07abe1ea617e40654826e9abce252e95f049e", label: "0x67eb" },
  { id: "0x7fc498ddcb7707d6f85f6dc81f61edb6dc8d7f1b47a83b55808904790564929a", label: "0x7fc4" },
];

async function exportMorphoMarket(market: { id: string; label: string }) {
  const fileName = `market_${market.label}_morpho.csv`;
  console.log(`\n[MORPHO] ${fileName}`);
  const buckets = new Map<number, HourlyBucket>();

  // Phase 1: Interest accruals (rate data)
  console.log("  Phase 1: Interest accruals...");
  const rateCount = await streamBatches(
    `{
      MorphoInterestAccrual(__PAGINATION__, where: {marketId: {_eq: "${market.id}"}}, order_by: {timestamp: asc}) {
        timestamp
        prevBorrowRate
        interest
      }
    }`,
    "MorphoInterestAccrual",
    (rows) => {
      for (const r of rows) {
        const hour = floorHour(r.timestamp);
        if (!buckets.has(hour)) buckets.set(hour, newBucket(hour));
        const b = buckets.get(hour)!;
        b.borrowAPY =
          (parseFloat(r.prevBorrowRate) * SECONDS_PER_YEAR) / WAD;
        b.interest += parseFloat(r.interest);
        b.rateUpdateCount++;
      }
    }
  );
  console.log(`\r    Rate events: ${rateCount.toLocaleString()}`);

  // Phase 2: Supply/Withdraw flows
  console.log("  Phase 2: Supply/Withdraw flows...");
  const flowCount = await streamBatches(
    `{
      MorphoSupplyWithdraw(__PAGINATION__, where: {marketId: {_eq: "${market.id}"}}, order_by: {timestamp: asc}) {
        timestamp
        eventType
        assets
      }
    }`,
    "MorphoSupplyWithdraw",
    (rows) => {
      for (const r of rows) {
        const hour = floorHour(r.timestamp);
        if (!buckets.has(hour)) buckets.set(hour, newBucket(hour));
        const b = buckets.get(hour)!;
        const amountUSDC = parseFloat(r.assets) / 1e6;
        if (r.eventType === "supply" || r.eventType === "Supply") {
          b.supplyVolume += amountUSDC;
          b.supplyCount++;
        } else {
          b.withdrawVolume += amountUSDC;
          b.withdrawCount++;
        }
      }
    }
  );
  console.log(`\r    Flow events: ${flowCount.toLocaleString()}`);

  writeBucketsToCSV(fileName, buckets, [
    { key: "borrowAPY", header: "borrow_apy", format: (b) => b.borrowAPY ?? "" },
    {
      key: "supplyVolume",
      header: "supply_volume_usdc",
      format: (b) => b.supplyVolume.toFixed(2),
    },
    {
      key: "withdrawVolume",
      header: "withdraw_volume_usdc",
      format: (b) => b.withdrawVolume.toFixed(2),
    },
    {
      key: "netFlow",
      header: "net_flow_usdc",
      format: (b) => (b.supplyVolume - b.withdrawVolume).toFixed(2),
    },
    { key: "supplyCount", header: "supply_count", format: (b) => b.supplyCount },
    {
      key: "withdrawCount",
      header: "withdraw_count",
      format: (b) => b.withdrawCount,
    },
    {
      key: "rateUpdateCount",
      header: "interest_accrual_count",
      format: (b) => b.rateUpdateCount,
    },
    {
      key: "interest",
      header: "total_interest",
      format: (b) => b.interest.toFixed(0),
    },
  ]);
}

// ============================================================
// 3. MORPHO VAULT (Spark USDC)
// ============================================================
async function exportMorphoVault() {
  const vaultAddress = "0x7BfA7C4f149E7415b73bdeDfe609237e29CBF34A";
  const fileName = "spark_vault_morpho.csv";
  console.log(`\n[MORPHO VAULT] ${fileName}`);
  const buckets = new Map<number, HourlyBucket>();

  // Phase 1: Total assets updates (TVL)
  console.log("  Phase 1: Total assets updates...");
  const tvlCount = await streamBatches(
    `{
      VaultTotalAssetsUpdate(__PAGINATION__, where: {vaultAddress: {_eq: "${vaultAddress}"}}, order_by: {timestamp: asc}) {
        timestamp
        updatedTotalAssets
      }
    }`,
    "VaultTotalAssetsUpdate",
    (rows) => {
      for (const r of rows) {
        const hour = floorHour(r.timestamp);
        if (!buckets.has(hour)) buckets.set(hour, newBucket(hour));
        const b = buckets.get(hour)!;
        b.totalAssets = parseFloat(r.updatedTotalAssets) / 1e6;
        b.rateUpdateCount++;
      }
    }
  );
  console.log(`\r    TVL events: ${tvlCount.toLocaleString()}`);

  // Phase 2: Deposit/Withdraw flows
  console.log("  Phase 2: Deposit/Withdraw flows...");
  const flowCount = await streamBatches(
    `{
      VaultDepositWithdraw(__PAGINATION__, where: {vaultAddress: {_eq: "${vaultAddress}"}}, order_by: {timestamp: asc}) {
        timestamp
        eventType
        assets
      }
    }`,
    "VaultDepositWithdraw",
    (rows) => {
      for (const r of rows) {
        const hour = floorHour(r.timestamp);
        if (!buckets.has(hour)) buckets.set(hour, newBucket(hour));
        const b = buckets.get(hour)!;
        const amountUSDC = parseFloat(r.assets) / 1e6;
        const et = r.eventType.toLowerCase();
        if (et === "deposit") {
          b.supplyVolume += amountUSDC;
          b.supplyCount++;
        } else {
          b.withdrawVolume += amountUSDC;
          b.withdrawCount++;
        }
      }
    }
  );
  console.log(`\r    Flow events: ${flowCount.toLocaleString()}`);

  // Compute vault APY from TVL changes
  const sorted = Array.from(buckets.values()).sort(
    (a, b) => a.timestamp - b.timestamp
  );

  // Fill forward totalAssets and compute hourly yield
  let prevAssets: number | null = null;
  for (const b of sorted) {
    if (b.totalAssets !== null) {
      prevAssets = b.totalAssets;
    } else if (prevAssets !== null) {
      b.totalAssets = prevAssets;
    }
  }

  writeBucketsToCSV(fileName, buckets, [
    {
      key: "totalAssets",
      header: "total_assets_usdc",
      format: (b) => (b.totalAssets !== null ? b.totalAssets.toFixed(2) : ""),
    },
    {
      key: "depositVolume",
      header: "deposit_volume_usdc",
      format: (b) => b.supplyVolume.toFixed(2),
    },
    {
      key: "withdrawVolume",
      header: "withdraw_volume_usdc",
      format: (b) => b.withdrawVolume.toFixed(2),
    },
    {
      key: "netFlow",
      header: "net_flow_usdc",
      format: (b) => (b.supplyVolume - b.withdrawVolume).toFixed(2),
    },
    {
      key: "depositCount",
      header: "deposit_count",
      format: (b) => b.supplyCount,
    },
    {
      key: "withdrawCount",
      header: "withdraw_count",
      format: (b) => b.withdrawCount,
    },
    {
      key: "tvlUpdateCount",
      header: "tvl_update_count",
      format: (b) => b.rateUpdateCount,
    },
  ]);
}

// ============================================================
// 4. COMPOUND cUSDCv3
// ============================================================
async function exportCompound() {
  const fileName = "usdc_compound.csv";
  console.log(`\n[COMPOUND] ${fileName}`);
  console.log(
    "  Note: Compound III does not emit rate events. Only flow data available."
  );
  const buckets = new Map<number, HourlyBucket>();

  // Supply/Withdraw flows only
  console.log("  Phase 1: Supply/Withdraw flows...");
  const flowCount = await streamBatches(
    `{
      CompoundSupplyWithdraw(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        eventType
        amount
      }
    }`,
    "CompoundSupplyWithdraw",
    (rows) => {
      for (const r of rows) {
        const hour = floorHour(r.timestamp);
        if (!buckets.has(hour)) buckets.set(hour, newBucket(hour));
        const b = buckets.get(hour)!;
        const amountUSDC = parseFloat(r.amount) / 1e6;
        if (r.eventType === "supply" || r.eventType === "Supply") {
          b.supplyVolume += amountUSDC;
          b.supplyCount++;
        } else {
          b.withdrawVolume += amountUSDC;
          b.withdrawCount++;
        }
      }
    }
  );
  console.log(`\r    Flow events: ${flowCount.toLocaleString()}`);

  // Liquidation data
  console.log("  Phase 2: Liquidation events...");
  let liquidationCount = 0;
  let liquidationValue = 0;
  const liqBuckets = new Map<number, { count: number; value: number }>();
  const liqCount = await streamBatches(
    `{
      CompoundAbsorb(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        usdValue
      }
    }`,
    "CompoundAbsorb",
    (rows) => {
      for (const r of rows) {
        const hour = floorHour(r.timestamp);
        if (!liqBuckets.has(hour))
          liqBuckets.set(hour, { count: 0, value: 0 });
        const lb = liqBuckets.get(hour)!;
        lb.count++;
        lb.value += parseFloat(r.usdValue) / 1e6; // assuming 6 dec
      }
    }
  );
  console.log(`\r    Liquidation events: ${liqCount.toLocaleString()}`);

  // Merge liquidation data
  for (const [hour, liq] of liqBuckets) {
    if (!buckets.has(hour)) buckets.set(hour, newBucket(hour));
  }

  writeBucketsToCSV(fileName, buckets, [
    {
      key: "supplyVolume",
      header: "supply_volume_usdc",
      format: (b) => b.supplyVolume.toFixed(2),
    },
    {
      key: "withdrawVolume",
      header: "withdraw_volume_usdc",
      format: (b) => b.withdrawVolume.toFixed(2),
    },
    {
      key: "netFlow",
      header: "net_flow_usdc",
      format: (b) => (b.supplyVolume - b.withdrawVolume).toFixed(2),
    },
    { key: "supplyCount", header: "supply_count", format: (b) => b.supplyCount },
    {
      key: "withdrawCount",
      header: "withdraw_count",
      format: (b) => b.withdrawCount,
    },
    {
      key: "liquidationCount",
      header: "liquidation_count",
      format: (b) => {
        const lb = liqBuckets.get(b.timestamp);
        return lb ? lb.count : 0;
      },
    },
    {
      key: "liquidationValue",
      header: "liquidation_value_usd",
      format: (b) => {
        const lb = liqBuckets.get(b.timestamp);
        return lb ? lb.value.toFixed(2) : "0.00";
      },
    },
  ]);
}

// ============================================================
// MAIN
// ============================================================
async function main() {
  if (!fs.existsSync(OUTPUT_DIR)) {
    fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  }

  console.log("=== Per-Market/Vault CSV Export ===");
  console.log(`Output: ${OUTPUT_DIR}\n`);

  // 1. Aave USDC
  await exportAave();

  // 2. Morpho USDC markets (top 12)
  for (const market of MORPHO_USDC_MARKETS) {
    await exportMorphoMarket(market);
  }

  // 3. Morpho Vault (Spark USDC)
  await exportMorphoVault();

  // 4. Compound cUSDCv3
  await exportCompound();

  // Summary
  console.log("\n=== Export Complete ===");
  const files = fs.readdirSync(OUTPUT_DIR).filter((f) => f.endsWith(".csv"));
  console.log(`Total files: ${files.length}`);
  for (const f of files) {
    const stats = fs.statSync(path.join(OUTPUT_DIR, f));
    const sizeMB = (stats.size / 1024 / 1024).toFixed(1);
    console.log(`  ${f} (${sizeMB} MB)`);
  }
}

main().catch(console.error);
