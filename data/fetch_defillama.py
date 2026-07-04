"""Koleksi data mentah DefiLlama (gratis, tanpa API key) untuk skripsi V5.

Sekali jalan, semua diamankan lokal — modeling TIDAK perlu fetch ulang:
  raw/pools_base.json          snapshot semua pool di Base (metadata + TVL saat fetch)
  raw/charts/*.json            riwayat APY/TVL harian per pool (apa adanya dari API)
  raw/macro/*.json             harga ETH & BTC harian, TVL chain Base, mcap stablecoin Base
  csv/*.csv                    turunan rapi untuk pandas
  MANIFEST.json                inventaris: rentang tanggal + jumlah baris per file

Idempotent: file raw yang sudah ada TIDAK di-fetch ulang (hemat rate limit).
CSV selalu diregenerasi dari raw (murah, offline). Paksa refresh: hapus file raw-nya.

Jalankan: python3 data/fetch_defillama.py
"""
import csv
import datetime as dt
import json
import pathlib
import time
import urllib.error
import urllib.request

HERE = pathlib.Path(__file__).parent
RAW, CHARTS, MACRO, CSV = HERE / "raw", HERE / "raw/charts", HERE / "raw/macro", HERE / "csv"
for d in (RAW, CHARTS, MACRO, CSV):
    d.mkdir(parents=True, exist_ok=True)

MIN_TVL = 1_000_000        # pool stablecoin Base yang riwayatnya diunduh
DELAY = 1.0                # jeda antar request (yields.llama.fi 429 kalau terlalu cepat)
PRICE_START = 1685577600   # 2023-06-01, sebelum Base mainnet launch


def get(url):
    for wait in (0, 30, 60, 120, 240):
        time.sleep(wait or DELAY)
        try:
            with urllib.request.urlopen(url, timeout=60) as f:
                return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            print(f"  429, tunggu {wait or 30}s...")
    raise RuntimeError(f"tetap 429 setelah backoff: {url}")


def fetch_to(path, fn):
    """Fetch sekali; kalau file sudah ada, pakai yang lokal."""
    if path.exists():
        return json.load(open(path))
    data = fn()
    json.dump(data, open(path, "w"))
    print(f"  fetched -> {path.relative_to(HERE)}")
    return data


def ts2date(ts):
    return dt.datetime.fromtimestamp(int(ts), dt.timezone.utc).strftime("%Y-%m-%d")


# ---- 1. Snapshot pools di Base -------------------------------------------
print("1. snapshot pools Base")
pools = fetch_to(RAW / "pools_base.json", lambda: [
    p for p in get("https://yields.llama.fi/pools")["data"] if p["chain"] == "Base"
])

# ---- 2. Riwayat harian per pool (stablecoin single-asset >= MIN_TVL) ------
MUST_HAVE = {
    "0c8567f8-ba5b-41ad-80de-00a71895eb19",  # compound-v3 USDC: disebut di proposal, 827 hari, TVL kini <$1M
}
targets = sorted(
    (p for p in pools if "-" not in p["symbol"] and (p["pool"] in MUST_HAVE or (
        p.get("stablecoin") and p["tvlUsd"] >= MIN_TVL))),
    key=lambda p: -p["tvlUsd"],
)
print(f"2. riwayat {len(targets)} pool stablecoin (TVL >= ${MIN_TVL/1e6:.0f}M)")
for p in targets:
    name = f"{p['project']}__{p['symbol']}__{p['pool'][:8]}"
    fetch_to(CHARTS / f"{name}.json",
             lambda pid=p["pool"]: get(f"https://yields.llama.fi/chart/{pid}")["data"])

# ---- 3. Makro: harga ETH/BTC, TVL chain Base, stablecoin mcap Base --------
print("3. data makro")


def price_history(coin):
    """coins.llama.fi max 500 titik/request -> paginasi."""
    out, start = [], PRICE_START
    while True:
        c = get(f"https://coins.llama.fi/chart/coingecko:{coin}?start={start}&span=500&period=1d")
        pts = c["coins"][f"coingecko:{coin}"]["prices"]
        out += pts
        if len(pts) < 500:
            return out
        start = pts[-1]["timestamp"] + 86400


eth = fetch_to(MACRO / "eth_price.json", lambda: price_history("ethereum"))
btc = fetch_to(MACRO / "btc_price.json", lambda: price_history("bitcoin"))
chain_tvl = fetch_to(MACRO / "base_chain_tvl.json",
                     lambda: get("https://api.llama.fi/v2/historicalChainTvl/Base"))
stables = fetch_to(MACRO / "base_stablecoins.json",
                   lambda: get("https://stablecoins.llama.fi/stablecoincharts/Base"))

# ---- 4. CSV turunan (selalu diregenerasi dari raw) ------------------------
print("4. derive CSV")
manifest = {"fetched_at": dt.datetime.now(dt.timezone.utc).isoformat(), "min_tvl_usd": MIN_TVL,
            "source": "DefiLlama free API (yields/coins/api/stablecoins .llama.fi)", "files": {}}


def write_csv(path, header, rows):
    rows = sorted({r[0]: r for r in sorted(rows)}.values())  # 1 baris per tanggal (timestamp API kadang dobel)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    if rows:
        manifest["files"][str(path.relative_to(HERE))] = {
            "rows": len(rows), "start": rows[0][0], "end": rows[-1][0]}


for f in sorted(CHARTS.glob("*.json")):
    data = json.load(open(f))
    write_csv(CSV / f"{f.stem}.csv", ["date", "apy", "apyBase", "apyReward", "tvlUsd"],
              [(r["timestamp"][:10], r["apy"], r["apyBase"], r["apyReward"], r["tvlUsd"]) for r in data])

write_csv(CSV / "eth_price.csv", ["date", "price_usd"],
          [(ts2date(p["timestamp"]), p["price"]) for p in eth])
write_csv(CSV / "btc_price.csv", ["date", "price_usd"],
          [(ts2date(p["timestamp"]), p["price"]) for p in btc])
write_csv(CSV / "base_chain_tvl.csv", ["date", "tvl_usd"],
          [(ts2date(r["date"]), r["tvl"]) for r in chain_tvl])
write_csv(CSV / "base_stablecoins.csv", ["date", "mcap_usd"],
          [(ts2date(r["date"]), r["totalCirculating"].get("peggedUSD")) for r in stables])

json.dump(manifest, open(HERE / "MANIFEST.json", "w"), indent=1)
print(f"selesai: {len(manifest['files'])} CSV, manifest -> data/MANIFEST.json")
