/**
 * Export indexed DeFi yield data from Hasura GraphQL to CSV files.
 * Run with: pnpm export-csv
 *
 * Outputs:
 *   - aave_rate_updates.csv      — Every Aave USDC rate change
 *   - morpho_interest_accruals.csv — Every Morpho interest accrual
 *   - compound_supply_withdraw.csv — Compound III supply/withdraw events
 *   - vault_total_assets.csv     — MetaMorpho vault total asset updates
 *   - hourly_yield_snapshots.csv — Aggregated hourly data (primary LSTM input)
 */

import * as fs from "fs";
import * as path from "path";

const HASURA_URL = process.env.HASURA_URL || "http://localhost:8080/v1/graphql";
const HASURA_SECRET = process.env.HASURA_ADMIN_SECRET || "testing";
const OUTPUT_DIR = path.join(__dirname, "..", "exported_data");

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

function arrayToCSV(data: Record<string, any>[]): string {
  if (data.length === 0) return "";
  const headers = Object.keys(data[0]);
  const rows = data.map((row) =>
    headers.map((h) => {
      const val = row[h];
      if (val === null || val === undefined) return "";
      const str = String(val);
      // Escape CSV values containing commas or quotes
      if (str.includes(",") || str.includes('"') || str.includes("\n")) {
        return `"${str.replace(/"/g, '""')}"`;
      }
      return str;
    }).join(",")
  );
  return [headers.join(","), ...rows].join("\n");
}

async function exportTable(
  name: string,
  query: string,
  entityName: string
): Promise<void> {
  console.log(`Exporting ${name}...`);

  let allData: Record<string, any>[] = [];
  let offset = 0;
  const batchSize = 10000;

  while (true) {
    const paginatedQuery = query.replace(
      "__PAGINATION__",
      `limit: ${batchSize}, offset: ${offset}`
    );
    const result = await queryHasura(paginatedQuery);

    if (result.errors) {
      console.error(`Error exporting ${name}:`, result.errors);
      break;
    }

    const batch = result.data?.[entityName] || [];
    allData = allData.concat(batch);

    if (batch.length < batchSize) break;
    offset += batchSize;
    console.log(`  Fetched ${allData.length} rows...`);
  }

  if (allData.length === 0) {
    console.log(`  No data found for ${name}`);
    return;
  }

  const csv = arrayToCSV(allData);
  const filePath = path.join(OUTPUT_DIR, `${name}.csv`);
  fs.writeFileSync(filePath, csv);
  console.log(`  Exported ${allData.length} rows to ${filePath}`);
}

async function main() {
  // Create output directory
  if (!fs.existsSync(OUTPUT_DIR)) {
    fs.mkdirSync(OUTPUT_DIR, { recursive: true });
  }

  console.log("=== Exporting DeFi Yield Data to CSV ===\n");

  // 1. Aave rate updates
  await exportTable(
    "aave_rate_updates",
    `{
      AaveReserveUpdate(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        supplyAPY
        borrowAPY
        liquidityRate
        variableBorrowRate
        liquidityIndex
        variableBorrowIndex
        transactionHash
      }
    }`,
    "AaveReserveUpdate"
  );

  // 2. Aave supply/withdraw events
  await exportTable(
    "aave_supply_withdraw",
    `{
      AaveSupplyWithdraw(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        eventType
        user
        amount
        transactionHash
      }
    }`,
    "AaveSupplyWithdraw"
  );

  // 3. Morpho interest accruals
  await exportTable(
    "morpho_interest_accruals",
    `{
      MorphoInterestAccrual(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        marketId
        prevBorrowRate
        interest
        feeShares
        borrowAPY
        transactionHash
      }
    }`,
    "MorphoInterestAccrual"
  );

  // 4. Morpho supply/withdraw
  await exportTable(
    "morpho_supply_withdraw",
    `{
      MorphoSupplyWithdraw(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        eventType
        marketId
        caller
        onBehalfOf
        assets
        shares
        transactionHash
      }
    }`,
    "MorphoSupplyWithdraw"
  );

  // 5. MetaMorpho vault deposit/withdraw
  await exportTable(
    "vault_deposit_withdraw",
    `{
      VaultDepositWithdraw(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        eventType
        vaultAddress
        sender
        owner
        assets
        shares
        transactionHash
      }
    }`,
    "VaultDepositWithdraw"
  );

  // 6. MetaMorpho vault total assets updates
  await exportTable(
    "vault_total_assets",
    `{
      VaultTotalAssetsUpdate(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        vaultAddress
        updatedTotalAssets
        transactionHash
      }
    }`,
    "VaultTotalAssetsUpdate"
  );

  // 7. Compound supply/withdraw
  await exportTable(
    "compound_supply_withdraw",
    `{
      CompoundSupplyWithdraw(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        eventType
        from
        to
        amount
        transactionHash
      }
    }`,
    "CompoundSupplyWithdraw"
  );

  // 8. Compound liquidations
  await exportTable(
    "compound_absorb",
    `{
      CompoundAbsorb(__PAGINATION__, order_by: {timestamp: asc}) {
        timestamp
        blockNumber
        absorber
        borrower
        asset
        collateralAbsorbed
        usdValue
        transactionHash
      }
    }`,
    "CompoundAbsorb"
  );

  // 9. HOURLY YIELD SNAPSHOTS — Primary dataset for LSTM
  await exportTable(
    "hourly_yield_snapshots",
    `{
      HourlyYieldSnapshot(__PAGINATION__, order_by: {hourTimestamp: asc}) {
        hourTimestamp
        protocol
        supplyAPY
        borrowAPY
        totalSupplyUSD
        totalBorrowUSD
        utilizationRate
        netFlowUSD
        supplyCount
        withdrawCount
        updateCount
        blockNumber
      }
    }`,
    "HourlyYieldSnapshot"
  );

  console.log("\n=== Export complete! ===");
  console.log(`Files saved to: ${OUTPUT_DIR}`);
}

main().catch(console.error);
