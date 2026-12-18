"""Pelatihan ulang untuk revisi artikel Sinkron (tanggapan reviewer, Desember 2026).

Pipeline (fitur, target delta, skala, jendela, arsitektur, callback) sama dengan notebook 02;
yang divariasikan hanya hal yang diminta reviewer. Semua data dibaca lokal.

  main    konfigurasi terpilih, 10 seed (42-51): variasi antar-seed; seed 42-44 = ensemble naskah
  causal  praproses kausal: celah diisi nilai terakhir (bukan interpolasi linear), batas winsorizing
          dari data latih saja, sampel yang targetnya melewati batas split dibuang; 3 seed
  ens     konfigurasi pemenang seleksi ensemble 3 seed (models/grid_search_ensemble3.csv); 3 seed
  simpan  prediksi per seed dari 15 model naskah yang tersimpan (tanpa pelatihan)
  roll    rolling-origin, jendela latih membesar, 3 lipatan uji berurutan, praproses kausal; 3 seed

Jalankan dari folder notebooks:  ../.venv/bin/python revisi_latih.py main|causal|ens|roll|simpan
Hasil: ../models/revisi/pred_<job>.csv (satu baris per tanggal target, protokol, lipatan)
"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd  # pandas sebelum tensorflow (macOS arm64)

os.environ["TF_CPP_MIN_LOG_LEVEL"] = "2"
import tensorflow as tf
if os.environ.get("REVISI_THREADS"):  # batasi thread CPU, mis. REVISI_THREADS=1 agar mesin tidak terbebani
    tf.config.threading.set_intra_op_parallelism_threads(int(os.environ["REVISI_THREADS"]))
    tf.config.threading.set_inter_op_parallelism_threads(int(os.environ["REVISI_THREADS"]))
from tensorflow import keras
from sklearn.preprocessing import StandardScaler

DATA, MODELS = Path("../data"), Path("../models")
OUT = MODELS / "revisi"
OUT.mkdir(exist_ok=True)
POOL_FILE = {
    "Aave V3": "aave-v3__USDC__7e0661bf", "Morpho": "morpho-blue__GTUSDCP__e0672197",
    "Compound V3": "compound-v3__USDC__0c8567f8", "Moonwell": "moonwell-lending__USDC__69cf831d",
    "Fluid": "fluid-lending__USDC__7372edda",
}
POOLS = list(POOL_FILE)
DASAR = dict(lookback=30, lstm_units=64, dropout=0.1, recurrent_dropout=0.0)
BESAR = dict(lstm_units=32, dropout=0.3, recurrent_dropout=0.1)
TERPILIH = {  # override notebook 02 (seleksi satu model, seed 42)
    "Aave V3": DASAR, "Morpho": {**DASAR, "dropout": 0.3, "recurrent_dropout": 0.1},
    "Compound V3": {**DASAR, **BESAR, "lookback": 14}, "Moonwell": {**DASAR, **BESAR}, "Fluid": {**DASAR, **BESAR},
}
LR, LR_PATIENCE, BATCH, EPOCHS, PATIENCE = 5e-4, 8, 32, 300, 25
GAP_MAKS, P_CAP = 7, 0.995

eth = (pd.read_csv(DATA / "csv/eth_price.csv", parse_dates=["date"], index_col="date")["price_usd"]
       .asfreq("D").ffill())


def deret(n, mode, batas_latih):
    """APY (sudah di-winsorize) dan TVL harian satu pool.
    main: persis keluaran notebook 01. causal: isi-maju <= 7 hari, batas winsorizing dari data < batas_latih."""
    if mode == "main":
        a = pd.read_csv(DATA / "processed/apy_wide.csv", parse_dates=["date"], index_col="date")[n]
        t = pd.read_csv(DATA / "processed/tvl_wide.csv", parse_dates=["date"], index_col="date")[n]
        return a, t
    d = pd.read_csv(DATA / "csv" / f"{POOL_FILE[n]}.csv", parse_dates=["date"], index_col="date")
    d = d[~d.index.duplicated(keep="last")].asfreq("D")
    d[["apy", "tvlUsd"]] = d[["apy", "tvlUsd"]].ffill(limit=GAP_MAKS)
    cap = d.loc[d.index < batas_latih, "apy"].quantile(P_CAP)
    return d["apy"].clip(upper=cap), d["tvlUsd"]


def buat_fitur(apy, tvl):
    df = pd.DataFrame({"apy": apy, "tvl": tvl})
    df["lag1"] = df["apy"].shift(1)
    df["lag7"] = df["apy"].shift(7)
    df["ma7"] = df["apy"].rolling(7).mean()
    df["ma30"] = df["apy"].rolling(30).mean()
    df["vol7"] = df["apy"].rolling(7).std()
    df["mom1"] = df["apy"].diff()
    df["log_tvl"] = np.log10(df["tvl"].clip(lower=1))
    df["tvl_chg7"] = df["tvl"].pct_change(7, fill_method=None)
    df["eth_ret7"] = eth.reindex(df.index).pct_change(7, fill_method=None)
    df["target"] = df["apy"].shift(-1) - df["apy"]
    return df.drop(columns="tvl").dropna()


def siapkan(n, cfg, mode, val_start, test_start, test_stop, purge):
    """Jendela masukan per bagian, kerangka keluaran (y_true, y_naive), dan skala target."""
    apy, tvl = deret(n, mode, val_start)
    df = buat_fitur(apy, tvl)
    hari = pd.Timedelta(days=1)
    vs, ts = pd.Timestamp(val_start), pd.Timestamp(test_start)
    stop = pd.Timestamp(test_stop) if test_stop else df.index[-1] + hari

    def bagian(t):  # berdasarkan hari keputusan; purge: target tidak boleh melewati batas bagian
        if t < vs:
            return None if purge and t + hari >= vs else "tr"
        if t < ts:
            return None if purge and t + hari >= ts else "va"
        return "te" if t < stop else None

    latih = df[[bagian(t) == "tr" for t in df.index]]
    sx = StandardScaler().fit(latih.drop(columns="target"))
    sy = StandardScaler().fit(latih[["target"]])
    X = sx.transform(df.drop(columns="target"))
    y = sy.transform(df[["target"]])[:, 0]
    L = cfg["lookback"]
    span = pd.Timedelta(days=L - 1)
    Xs, ys, tg = {k: [] for k in "tr va te".split()}, {k: [] for k in "tr va te".split()}, {"va": [], "te": []}
    for i in range(L - 1, len(df)):
        b = bagian(df.index[i])
        if b is None or df.index[i] - df.index[i - L + 1] != span:
            continue  # jendela melompati celah data -> buang
        Xs[b].append(X[i - L + 1:i + 1]); ys[b].append(y[i])
        if b != "tr":
            tg[b].append(df.index[i])
    Xs = {k: np.array(v) for k, v in Xs.items()}
    ys = {k: np.array(v) for k, v in ys.items()}
    keluar = {b: pd.DataFrame({"tanggal": pd.DatetimeIndex(tg[b]) + hari, "protokol": n, "bagian": b,
                               "y_true": df["apy"].loc[tg[b]].to_numpy() + sy.inverse_transform(ys[b].reshape(-1, 1))[:, 0],
                               "y_naive": df["apy"].loc[tg[b]].to_numpy()}) for b in ("va", "te")}
    return Xs, ys, keluar, sy


def latih_prediksi(n, cfg, mode, val_start, test_start, test_stop, seeds, purge):
    """Latih satu protokol; kembalikan prediksi validasi dan uji per seed (level APY)."""
    Xs, ys, keluar, sy = siapkan(n, cfg, mode, val_start, test_start, test_stop, purge)
    L, X = cfg["lookback"], Xs["tr"][0]
    for seed in seeds:
        keras.utils.set_random_seed(seed)
        m = keras.Sequential([keras.layers.Input((L, X.shape[1])),
                              keras.layers.LSTM(cfg["lstm_units"], recurrent_dropout=cfg["recurrent_dropout"]),
                              keras.layers.Dropout(cfg["dropout"]), keras.layers.Dense(1)])
        m.compile(keras.optimizers.Adam(LR), loss=keras.losses.Huber())
        h = m.fit(Xs["tr"], ys["tr"], validation_data=(Xs["va"], ys["va"]), epochs=EPOCHS, batch_size=BATCH, verbose=0,
                  callbacks=[keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=LR_PATIENCE, min_lr=1e-5),
                             keras.callbacks.EarlyStopping(monitor="val_loss", patience=PATIENCE, restore_best_weights=True)])
        for b in ("va", "te"):
            keluar[b][f"pred_{seed}"] = keluar[b]["y_naive"] + sy.inverse_transform(m.predict(Xs[b], verbose=0))[:, 0]
        print(f"  {n:12} seed {seed} epoch {len(h.history['loss']):3} n_tr {len(ys['tr'])} n_va {len(ys['va'])} n_te {len(ys['te'])}", flush=True)
    hasil = pd.concat(keluar.values(), ignore_index=True)
    hasil["n_latih"] = len(ys["tr"])
    return hasil


def konfigurasi_ensemble():
    g = pd.read_csv(MODELS / "grid_search_ensemble3.csv")
    g = g[g["terpilih"]].set_index("protokol")
    return {n: dict(lookback=int(g.loc[n, "jendela"]), lstm_units=int(g.loc[n, "unit"]),
                    dropout=float(g.loc[n, "dropout"]), recurrent_dropout=float(g.loc[n, "recurrent_dropout"])) for n in POOLS}


LIPATAN = [  # (nama, awal validasi, awal uji, akhir uji eksklusif); batas berdasarkan hari keputusan
    ("R1", "2025-07-01", "2025-10-01", "2026-01-01"),
    ("R2", "2025-10-01", "2026-01-01", "2026-04-01"),
    ("R3", "2026-01-01", "2026-04-01", None),
]

if __name__ == "__main__":
    job = sys.argv[1]
    VAL, TEST = "2025-08-01", "2026-01-01"
    if job == "main":
        bagian = [latih_prediksi(n, TERPILIH[n], "main", VAL, TEST, None, range(42, 52), False) for n in POOLS]
    elif job == "causal":
        bagian = [latih_prediksi(n, TERPILIH[n], "causal", VAL, TEST, None, [42, 43, 44], True) for n in POOLS]
    elif job == "ens":
        cfg = konfigurasi_ensemble()
        print(cfg)
        bagian = [latih_prediksi(n, cfg[n], "main", VAL, TEST, None, [42, 43, 44], False) for n in POOLS]
    elif job == "simpan":  # model naskah yang sudah tersimpan (models/*.keras): prediksi per seed, tanpa pelatihan
        bagian = []
        for n in POOLS:
            Xs, ys, keluar, sy = siapkan(n, TERPILIH[n], "main", VAL, TEST, None, False)
            for seed in (42, 43, 44):
                m = keras.models.load_model(MODELS / f"lstm_{n.lower().replace(' ', '_')}_seed{seed}.keras")
                for b in ("va", "te"):
                    keluar[b][f"pred_{seed}"] = keluar[b]["y_naive"] + sy.inverse_transform(m.predict(Xs[b], verbose=0))[:, 0]
            bagian.append(pd.concat(keluar.values(), ignore_index=True))
    elif job == "roll":
        bagian = []
        for nama, v, t, s in LIPATAN:
            print(nama, v, t, s, flush=True)
            bagian += [latih_prediksi(n, TERPILIH[n], "causal", v, t, s, [42, 43, 44], True).assign(lipatan=nama) for n in POOLS]
    pd.concat(bagian, ignore_index=True).to_csv(OUT / f"pred_{job}.csv", index=False)
    print("selesai", job)
