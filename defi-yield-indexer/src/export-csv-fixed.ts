/**
 * Export indexed DeFi yield data to CSV with CORRECTED APY calculations.
 *
 * Streams data in batches to avoid memory issues with millions of rows.
 *
 * Fixes applied during export:
 * 1. Aave APY: liquidityRate / 1e27 (already annualized, NOT per-second)
 * 2. Morpho APY: prevBorrowRate * 31536000 / 1e18 (per-second → annualized) ✓ already correct
 * 3. Filters only relevant data for LSTM training
 *
 * Run with: npx tsx src/export-csv-fixed.ts
 */

import * as fs from "fs";
import * as path from "path";

const HASURA_URL = process.env.HASURA_URL || "http://localhost:8080/v1/graphql";
const HASURA_SECRET = process.env.HASURA_ADMIN_SECRET || "testing";
const OUTPUT_DIR = path.join(__dirname, "..", "exported_data");

const RAY = 1e27;
const WAD = 1e18;
const SECONDS_PER_YEAR = 31536000;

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

function escapeCSV(val: any): string {
  if (val === null || val === undefined) return "";
  const str = String(val);
  if (str.includes(",") || str.includes('"') || str.includes("\n")) {
    return `"${str.replace(/"/g, '""')}"`;
  }
  return str;
}

function rowToLine(row: Record<string, any>, headers: string[]): string {
  return headers.map((h) => escapeCSV(row[h])).join(",");
}

/**
 * Streaming export: fetches batches from Hasura and writes directly to CSV file.
 * Each batch is transformed and written, then discarded — no accumulation in memory.
 * Returns { totalRows, firstRow, lastRow } for summary stats.
 */
async function streamExport(
  name: string,
  queryTemplate: string,
  entityName: string,
  transform: (row: Record<string, any>) => Record<string, any>,
  batchSize = 10000
): Promise<{ total: number; stats: Record<string, any>[] }> {
  const filePath = path.join(OUTPUT_DIR, `${name}.csv`);
  let stream: fs.WriteStream | null = null;
  let headers: string[] | null = null;
  let total = 0;
  let offset = 0;
  const stats: Record<string, any>[] = []; // keep only first + last row for summary

  while (true) {
    const query = queryTemplate.replace(
      "__PAGINATION__",
      `limit: ${batchSize}, offset: ${offset}`
    );
    const result = await queryHasura(query);

    if (result.errors) {
      console.error(`  Error:`, result.errors[0]?.message);
      break;
    }

    const batch = result.data?.[entityName] || [];
    if (batch.length === 0) break;

    // Transform batch
    const transformed = batch.map(transform);

    // Write header on first batch
    if (!stream) {
      headers = Object.keys(transformed[0]);
      stream = fs.createWriteStream(filePath);
      stream.write(headers.join(",") + "\n");
      stats.push(transformed[0]); // first row
    }

    // Write rows in sub-chunks to avoid large string joins
    const SUB_CHUNK = 5000;
    for (let i = 0; i < transformed.length; i += SUB_CHUNK) {
      const slice = transformed.slice(i, i + SUB_CHUNK);
      const lines = slice.map((row) => rowToLine(row, headers!));
      stream!.write(lines.join("\n") + "\n");
    }

    total += batch.length;
    stats[1] = transformed[transformed.length - 1]; // last row (updated each batch)

    if (batch.length < batchSize) break;
    offset += batchSize;
    process.stdout.write(`\r  Fetched ${total.toLocaleString()} rows...`);
  }

  if (stream) {
    await new Promise<void>((resolve) => stream!.end(resolve));
    console.log(`\r  ✓ ${name}.csv — ${total.toLocaleString()} rows`);
  } else {
    console.log(`  No data for ${name}`);
  }

  return { total, stats };
}

// ============================================================
// MAIN EXPORT
// ============================================================
async function main() {
  if (!fs.existsSync(OUTPUT_DIR)) {
    fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  }

  console.log("=== Exporting DeFi Yield Data (Corrected APY) ===\n");

  // -------------------------------------------------------
  // 1. AAVE — Rate updates with CORRECTED APY
  // -------------------------------------------------------
  console.log("[1/6] Aave rate updates...");
  const aave = await streamExport(
    "aave_rates_corrected",
    `{
      AaveReserveUpdate(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        liquidityRate
        variableBorrowRate
        liquidityIndex
        variableBorrowIndex
        transactionHash
      }
    }`,
    "AaveReserveUpdate",
    (r) => ({
      timestamp: r.timestamp,
      datetime: new Date(r.timestamp * 1000).toISOString(),
      blockNumber: r.blockNumber,
      supplyAPY: parseFloat(r.liquidityRate) / RAY,
      borrowAPY: parseFloat(r.variableBorrowRate) / RAY,
      liquidityRate: r.liquidityRate,
      variableBorrowRate: r.variableBorrowRate,
      liquidityIndex: r.liquidityIndex,
      variableBorrowIndex: r.variableBorrowIndex,
    })
  );

  // -------------------------------------------------------
  // 2. AAVE — Supply/Withdraw flows
  // -------------------------------------------------------
  console.log("[2/6] Aave supply/withdraw...");
  await streamExport(
    "aave_supply_withdraw",
    `{
      AaveSupplyWithdraw(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        eventType
        user
        amount
      }
    }`,
    "AaveSupplyWithdraw",
    (r) => ({
      timestamp: r.timestamp,
      datetime: new Date(r.timestamp * 1000).toISOString(),
      blockNumber: r.blockNumber,
      eventType: r.eventType,
      user: r.user,
      amountUSDC: parseFloat(r.amount) / 1e6,
    })
  );

  // -------------------------------------------------------
  // 3. MORPHO — Interest accruals (APY recalculated)
  // -------------------------------------------------------
  console.log("[3/6] Morpho interest accruals...");
  const morpho = await streamExport(
    "morpho_rates",
    `{
      MorphoInterestAccrual(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        marketId
        prevBorrowRate
        interest
        feeShares
        borrowAPY
      }
    }`,
    "MorphoInterestAccrual",
    (r) => ({
      timestamp: r.timestamp,
      datetime: new Date(r.timestamp * 1000).toISOString(),
      blockNumber: r.blockNumber,
      marketId: r.marketId,
      borrowAPY: (parseFloat(r.prevBorrowRate) * SECONDS_PER_YEAR) / WAD,
      prevBorrowRate: r.prevBorrowRate,
      interest: r.interest,
      feeShares: r.feeShares,
    })
  );

  // -------------------------------------------------------
  // 4. MORPHO — Supply/Withdraw flows
  // -------------------------------------------------------
  console.log("[4/6] Morpho supply/withdraw...");
  await streamExport(
    "morpho_supply_withdraw",
    `{
      MorphoSupplyWithdraw(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        eventType
        marketId
        assets
        shares
      }
    }`,
    "MorphoSupplyWithdraw",
    (r) => ({
      timestamp: r.timestamp,
      datetime: new Date(r.timestamp * 1000).toISOString(),
      blockNumber: r.blockNumber,
      eventType: r.eventType,
      marketId: r.marketId,
      assets: r.assets,
      shares: r.shares,
    })
  );

  // -------------------------------------------------------
  // 5. COMPOUND III — Supply/Withdraw flows
  // -------------------------------------------------------
  console.log("[5/6] Compound III supply/withdraw...");
  await streamExport(
    "compound_supply_withdraw",
    `{
      CompoundSupplyWithdraw(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        eventType
        from
        to
        amount
      }
    }`,
    "CompoundSupplyWithdraw",
    (r) => ({
      timestamp: r.timestamp,
      datetime: new Date(r.timestamp * 1000).toISOString(),
      blockNumber: r.blockNumber,
      eventType: r.eventType,
      from: r.from,
      to: r.to,
      amountUSDC: parseFloat(r.amount) / 1e6,
    })
  );

  // -------------------------------------------------------
  // 6. VAULT — Total assets updates (for vault APY calculation)
  // -------------------------------------------------------
  console.log("[6/6] MetaMorpho vault total assets...");
  await streamExport(
    "vault_total_assets",
    `{
      VaultTotalAssetsUpdate(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        vaultAddress
        updatedTotalAssets
      }
    }`,
    "VaultTotalAssetsUpdate",
    (r) => ({
      timestamp: r.timestamp,
      datetime: new Date(r.timestamp * 1000).toISOString(),
      blockNumber: r.blockNumber,
      vaultAddress: r.vaultAddress,
      totalAssetsUSDC: parseFloat(r.updatedTotalAssets) / 1e6,
    })
  );

  // -------------------------------------------------------
  // SUMMARY STATS (from first/last rows only — no memory cost)
  // -------------------------------------------------------
  console.log("\n=== Data Quality Summary ===");

  if (aave.stats.length >= 2) {
    const first = aave.stats[0];
    const last = aave.stats[1];
    console.log(
      `Aave: ${aave.total.toLocaleString()} rate updates`
    );
    console.log(`  First APY: ${(first.supplyAPY * 100).toFixed(4)}% at ${first.datetime}`);
    console.log(`  Last APY:  ${(last.supplyAPY * 100).toFixed(4)}% at ${last.datetime}`);
  }

  if (morpho.stats.length >= 2) {
    const first = morpho.stats[0];
    const last = morpho.stats[1];
    console.log(
      `Morpho: ${morpho.total.toLocaleString()} interest accruals`
    );
    console.log(`  First Borrow APY: ${(first.borrowAPY * 100).toFixed(4)}% at ${first.datetime}`);
    console.log(`  Last Borrow APY:  ${(last.borrowAPY * 100).toFixed(4)}% at ${last.datetime}`);
  }

  console.log(`\nFiles saved to: ${OUTPUT_DIR}`);
  console.log(
    "\nNote: Morpho data includes ALL markets (170+). Filter by marketId for USDC-only analysis."
  );
}

main().catch(console.error);
