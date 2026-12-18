"""Uji di luar sampel kedua: model dan aturan terkunci pada data setelah 3 Juli 2026.

Protokol: skripsi/artikel/PROTOKOL_UJI_BARU.md (ditulis sebelum data diunduh). Tanpa pelatihan, hanya inferensi.
  ../.venv/bin/python uji_baru.py unduh    -> data/raw_uji_baru/*.json (sekali; berkas yang ada tidak diunduh ulang)
  ../.venv/bin/python uji_baru.py          -> models/revisi/uji_baru.txt dan *.csv
"""
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("../data/raw_uji_baru")
AKHIR_LAMA = pd.Timestamp("2026-07-03")
FEE = 0.015   # US$ per perpindahan, mean periode uji pertama (protokol)
POOL_ID = {"Aave V3": "7e0661bf-8cf3-45e6-9424-31916d4c7b84", "Morpho": "e0672197-9f3e-4414-bca5-e6b4c90aa469",
           "Compound V3": "0c8567f8-ba5b-41ad-80de-00a71895eb19", "Moonwell": "69cf831d-624a-4f23-b5e3-c0f63ad1fa01",
           "Fluid": "7372edda-f07f-4598-83e5-4edec48c4039"}


def unduh():
    RAW.mkdir(exist_ok=True)
    sumber = {n: f"https://yields.llama.fi/chart/{i}" for n, i in POOL_ID.items()}
    sumber["eth"] = "https://coins.llama.fi/chart/coingecko:ethereum?start=1782000000&span=400&period=1d"   # dari 21 Juni 2026
    for n, url in sumber.items():
        p = RAW / f"{n.lower().replace(' ', '_')}.json"
        if p.exists():
            continue
        raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-script"}), timeout=60).read()
        json.loads(raw); p.write_bytes(raw); print("unduh", p.name, len(raw)); time.sleep(2)
    json.dump({"diunduh_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(RAW / "MANIFEST.json", "w"))


if len(sys.argv) > 1 and sys.argv[1] == "unduh":
    unduh(); sys.exit()

os.environ["REVISI_THREADS"] = "1"
import revisi_analisis as a   # data lama, aturan rotasi, uji statistik
import revisi_latih as rl     # fitur dan jendela yang sama dengan notebook 02
from sklearn.preprocessing import StandardScaler
from tensorflow import keras

POOLS = a.POOLS
baru = {}
for n in POOLS:
    x = json.load(open(RAW / f"{n.lower().replace(' ', '_')}.json"))["data"]
    d = pd.DataFrame(x); d["date"] = pd.to_datetime(d["timestamp"].str[:10])
    baru[n] = d.drop_duplicates("date", keep="last").set_index("date")[["apy", "apyBase", "apyReward", "tvlUsd"]]
e = json.load(open(RAW / "eth.json"))["coins"]["coingecko:ethereum"]["prices"]
eth_baru = pd.Series({pd.Timestamp(p["timestamp"], unit="s").normalize(): p["price"] for p in e})
eth = pd.concat([a.eth[a.eth.index <= AKHIR_LAMA], eth_baru[eth_baru.index > AKHIR_LAMA]]).asfreq("D").ffill()
rl.eth = eth

terakhir = {n: baru[n].index.max() for n in POOLS}
print("catatan terakhir per pool:", {n: str(t.date()) for n, t in terakhir.items()})
# data lama (keluaran notebook 01) sampai 3 Juli 2026 + catatan baru, celah diisi nilai terakhir <= 7 hari, batas winsorizing terkunci
CAP = {n: a.apy[n].max() for n in POOLS}
apy_x, tvl_x, mentah = {}, {}, {}
for n in POOLS:
    b = baru[n][baru[n].index > AKHIR_LAMA]
    def sambung(lama_, baru_):   # bagian lama (keluaran notebook 01) tidak diubah; isi-maju hanya pada bagian baru
        s_ = pd.concat([lama_[:AKHIR_LAMA], baru_]).asfreq("D")
        return s_.where(s_.index <= AKHIR_LAMA, s_.ffill(limit=7))
    apy_x[n], tvl_x[n] = sambung(a.apy[n], b["apy"].clip(upper=CAP[n])), sambung(a.tvl[n], b["tvlUsd"])
    mentah[n] = baru[n].asfreq("D")
print("batas winsorizing terkunci:", {n: round(v, 2) for n, v in CAP.items()}, "| nilai baru terpotong:",
      {n: int((baru[n]["apy"][baru[n].index > AKHIR_LAMA] > CAP[n]).sum()) for n in POOLS})


def prediksi_lstm(n):
    cfg = rl.TERPILIH[n]; L = cfg["lookback"]
    df = rl.buat_fitur(apy_x[n], tvl_x[n])
    latih = df[df.index < "2025-08-01"]
    sx, sy = StandardScaler().fit(latih.drop(columns="target")), StandardScaler().fit(latih[["target"]])
    X = sx.transform(df.drop(columns="target"))
    idx = [i for i in range(L - 1, len(df)) if df.index[i] >= pd.Timestamp("2026-01-01") and df.index[i] - df.index[i - L + 1] == pd.Timedelta(days=L - 1)]
    Xs = np.array([X[i - L + 1:i + 1] for i in idx])
    p = np.mean([keras.models.load_model(rl.MODELS / f"lstm_{n.lower().replace(' ', '_')}_seed{s}.keras").predict(Xs, verbose=0) for s in (42, 43, 44)], axis=0)
    tg = df.index[idx]
    return pd.DataFrame({"y_true": df["apy"].loc[tg].to_numpy() + df["target"].loc[tg].to_numpy(), "y_naive": df["apy"].loc[tg].to_numpy(),
                         "y_pred": df["apy"].loc[tg].to_numpy() + sy.inverse_transform(p)[:, 0]}, index=tg + pd.Timedelta(days=1))


pred = {n: prediksi_lstm(n) for n in POOLS}
lama = pd.read_csv(rl.MODELS / "predictions.csv", parse_dates=["tanggal"])
per_pool = {n: float(np.nanmax(np.abs(pred[n]["y_pred"].reindex(g["tanggal"]).to_numpy() - g["y_pred"].to_numpy()))) for n, g in lama.groupby("protokol")}
print("selisih per pool:", {n: f"{v:.1e}" for n, v in per_pool.items()}, "| prediksi lama yang tidak tereproduksi:", {n: int(pred[n]["y_pred"].reindex(g["tanggal"]).isna().sum()) for n, g in lama.groupby("protokol")})
selisih = max(per_pool.values())
print(f"pemeriksaan pipeline pada periode uji pertama: selisih maksimum terhadap predictions.csv = {selisih:.2e}")
assert selisih < 1e-4, "pipeline tidak mereproduksi periode uji pertama: uji dihentikan"

a.apy = pd.DataFrame(apy_x)   # AR: koefisien dan p tetap dari data latih dan validasi lama
for n in POOLS:
    pred[n]["y_ar"] = a.ar_prediksi(n)[0].reindex(pred[n].index)


def apy_riil(tanggal, pools, eta=0.99):
    return pd.DataFrame({n: (mentah[n]["apyBase"].fillna(0) + eta * mentah[n]["apyReward"].fillna(0)).ffill(limit=7).reindex(tanggal) for n in pools})


def evaluasi(label, pools, awal, akhir):
    piv = {k: pd.DataFrame({n: pred[n][k] for n in pools}).loc[awal:akhir].dropna() for k in ("y_true", "y_pred", "y_naive", "y_ar")}
    idx = piv["y_true"].index; riil = apy_riil(idx, pools)
    assert riil.notna().all().all() and len(idx) == (idx[-1] - idx[0]).days + 1, "jendela tidak utuh"
    print(f"\n================ {label}: {idx[0].date()} s.d. {idx[-1].date()}, {len(idx)} hari, pool {pools} ================")
    baris = {}
    for n in pools:
        y, base = piv["y_true"][n].to_numpy(), piv["y_naive"][n].to_numpy(); r = {}
        for nama, k in (("LSTM", "y_pred"), ("Persistence", "y_naive"), ("AR", "y_ar")):
            e_ = y - piv[k][n].to_numpy()
            r[f"{nama} RMSE"], r[f"{nama} MAE"], r[f"{nama} MAPE"] = np.sqrt(np.mean(e_ ** 2)), np.mean(np.abs(e_)), np.mean(np.abs(e_ / y)) * 100
            if nama != "Persistence":
                g = y != base; r[f"{nama} DA"] = np.mean(np.sign(piv[k][n].to_numpy() - base)[g] == np.sign(y - base)[g]) * 100
        r["p DM mutlak"], r["p DM kuadrat"] = a.dm(y - piv["y_pred"][n].to_numpy(), y - base, 1)[1], a.dm(y - piv["y_pred"][n].to_numpy(), y - base, 2)[1]
        baris[n] = r
    m = pd.DataFrame(baris); print(m.round(3).to_string()); m.to_csv(a.OUT / f"uji_baru_metrik_{label}.csv")
    terbaik = riil.idxmax(axis=1)
    print("frekuensi pool terbaik (%):", (terbaik.value_counts(normalize=True) * 100).round(1).to_dict(), "| sama dengan kemarin (%):", round(float((terbaik == terbaik.shift()).iloc[1:].mean() * 100), 1))
    print("top-1 tepat (%):", {nama: round(float((piv[k].idxmax(axis=1) == terbaik).mean() * 100), 1) for nama, k in (("LSTM", "y_pred"), ("Persistence", "y_naive"), ("AR", "y_ar"))})
    kur, pil = {}, {}
    aturan = {"LSTM berambang (0.5/14)": ("y_pred", 14, 0.5), "LSTM murni": ("y_pred", 1, 0.0), "Persistence harian": ("y_naive", 1, 0.0),
              "Rotasi naif (0.5/14)": ("y_naive", 14, 0.5), "Persistence penalaan sendiri (2.0/3)": ("y_naive", 3, 2.0),
              "AR harian": ("y_ar", 1, 0.0), "AR terkunci (0.5/14)": ("y_ar", 14, 0.5), "AR penalaan sendiri (0.25/14)": ("y_ar", 14, 0.25)}
    for s, (k, kk, d) in aturan.items():
        pil[s] = a.pilihan_rotasi(piv[k], kk, d); kur[s] = a.simulasi(riil, pil[s], FEE)
    for n in pools:
        kur[f"Hold {n}"] = a.simulasi(riil, pd.Series(n, index=idx), 0)
    kur["Basket rata"] = (((1 + riil / 100) ** (1 / 365)).mean(axis=1).cumprod(), 0)
    kur["Rotasi sempurna"] = a.simulasi(riil, terbaik, 0)
    bk, sp = a.tahunan(kur["Basket rata"][0]), a.tahunan(kur["Rotasi sempurna"][0])
    t = pd.DataFrame({s: {"ROI periode (%)": (k.iloc[-1] - 1) * 100, "ROI tahunan (%)": a.tahunan(k), "pindah": g, "selisih vs basket": a.tahunan(k) - bk,
                          "regret": sp - a.tahunan(k), "biaya x10": a.tahunan(a.simulasi(riil, pil[s], FEE * 10)[0]) if s in pil else np.nan,
                          "biaya x100": a.tahunan(a.simulasi(riil, pil[s], FEE * 100)[0]) if s in pil else np.nan} for s, (k, g) in kur.items()}).T
    t = t.sort_values("ROI tahunan (%)", ascending=False); print(t.round(3).to_string()); t.to_csv(a.OUT / f"uji_baru_strategi_{label}.csv")
    print("alokasi LSTM berambang:", [(str(d.date()), p) for d, p in pil["LSTM berambang (0.5/14)"][pil["LSTM berambang (0.5/14)"] != pil["LSTM berambang (0.5/14)"].shift()].items()])
    hold = {n: a.tahunan(kur[f"Hold {n}"][0]) for n in pools}; hb = max(hold, key=hold.get)
    pasangan = [("LSTM berambang (0.5/14)", "Rotasi naif (0.5/14)"), ("LSTM berambang (0.5/14)", "Basket rata"), ("LSTM berambang (0.5/14)", f"Hold {hb}"),
                ("LSTM berambang (0.5/14)", "Persistence penalaan sendiri (2.0/3)"), ("LSTM murni", "Persistence harian"), ("LSTM murni", f"Hold {hb}")]
    if "Fluid" in pools and hb != "Fluid":
        pasangan.append(("LSTM berambang (0.5/14)", "Hold Fluid"))
    b = pd.DataFrame({f"{x} - {y}": a.bootstrap(kur[x][0], kur[y][0]) for x, y in pasangan}).T
    print(f"hold terbaik periode ini: {hb}"); print(b.round(3).to_string()); b.to_csv(a.OUT / f"uji_baru_bootstrap_{label}.csv")


awal = pd.Timestamp("2026-07-04")
akhir_semua = min(terakhir.values())
evaluasi("utama_5_pool", POOLS, awal, akhir_semua)
lengkap = [n for n in POOLS if terakhir[n] >= max(terakhir.values()) - pd.Timedelta(days=1)]
if len(lengkap) < len(POOLS):
    evaluasi("sekunder_pool_tersisa", lengkap, awal, min(terakhir[n] for n in lengkap) - pd.Timedelta(days=1))
