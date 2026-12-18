"""Analisis tambahan untuk revisi artikel Sinkron (tanggapan reviewer, Desember 2026).

Tanpa pelatihan jaringan: membaca prediksi notebook 02 (models/predictions*.csv) dan data lokal, lalu
menghitung baseline setara (persistence, AR), uji Diebold-Mariano, evaluasi peringkat, regret,
selang kepercayaan block bootstrap, sensitivitas biaya/insentif, dan rekap data per split.
Aturan rotasi, akrual, dan biaya sama persis dengan notebook 03.

Jalankan dari folder notebooks:  ../.venv/bin/python revisi_analisis.py   -> ../models/revisi/*.csv
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

DATA, MODELS = Path("../data"), Path("../models")
OUT = MODELS / "revisi"
OUT.mkdir(exist_ok=True)
POOL_FILE = {
    "Aave V3": "aave-v3__USDC__7e0661bf", "Morpho": "morpho-blue__GTUSDCP__e0672197",
    "Compound V3": "compound-v3__USDC__0c8567f8", "Moonwell": "moonwell-lending__USDC__69cf831d",
    "Fluid": "fluid-lending__USDC__7372edda",
}
POOLS = list(POOL_FILE)
VAL, TEST = "2025-08-01", "2026-01-01"
LOOKBACK = {"Aave V3": 30, "Morpho": 30, "Compound V3": 14, "Moonwell": 30, "Fluid": 30}
MODAL, ETA = 10_000, 0.99
AMBANG_KISI = [0.0, 0.1, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 3.0]
REB_KISI = [1, 2, 3, 5, 7, 14]
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)

# ---------- data (sama dengan notebook 02 dan 03) ----------
apy = pd.read_csv(DATA / "processed/apy_wide.csv", parse_dates=["date"], index_col="date")
tvl = pd.read_csv(DATA / "processed/tvl_wide.csv", parse_dates=["date"], index_col="date")
eth = pd.read_csv(DATA / "csv/eth_price.csv", parse_dates=["date"], index_col="date")["price_usd"].asfreq("D").ffill()
pool_df = {n: pd.read_csv(DATA / "csv" / f"{f}.csv", parse_dates=["date"], index_col="date") for n, f in POOL_FILE.items()}
gas = pd.read_csv(DATA / "csv/base_aave_pool_tx_fee_daily.csv", parse_dates=["date"], index_col="date")


def baca_prediksi(path, kolom=("y_true", "y_pred", "y_naive")):
    p = pd.read_csv(path, parse_dates=["tanggal"])
    return {k: p.pivot(index="tanggal", columns="protokol", values=k).dropna()[POOLS] for k in kolom}


piv, piv_val = baca_prediksi(MODELS / "predictions.csv"), baca_prediksi(MODELS / "predictions_val.csv")


def apy_riil(tanggal, eta=ETA):
    return pd.DataFrame({n: (d["apyBase"].fillna(0) + eta * d["apyReward"].fillna(0)).reindex(tanggal).ffill()
                         for n, d in pool_df.items()})


def biaya(tanggal, kolom="fee_mean_eth"):
    return (2 * gas[kolom] * eth.reindex(gas.index)).reindex(tanggal).ffill().bfill()


riil, riil_val = apy_riil(piv["y_true"].index), apy_riil(piv_val["y_true"].index)
FEE, FEE_VAL = biaya(riil.index), biaya(riil_val.index)


def pilihan_rotasi(matriks, setiap, ambang):
    pilih, skr = [], None
    for i, (_, baris) in enumerate(matriks.iterrows()):
        if skr is None:
            skr = baris.idxmax()
        elif i % setiap == 0:
            kandidat = baris.idxmax()
            if baris[kandidat] - baris[skr] > ambang:
                skr = kandidat
        pilih.append(skr)
    return pd.Series(pilih, index=matriks.index)


def simulasi(nilai, pilihan, fee, modal=MODAL):
    saldo, kurva, sebelum, ganti = 1.0, [], None, 0
    for t in nilai.index:
        p = pilihan.loc[t]
        if sebelum is not None and p != sebelum:
            saldo -= (fee.loc[t] if isinstance(fee, pd.Series) else fee) / modal
            ganti += 1
        saldo *= (1 + nilai.loc[t, p] / 100) ** (1 / 365)
        kurva.append(saldo); sebelum = p
    return pd.Series(kurva, index=nilai.index), ganti


def tahunan(kurva):
    return (kurva.iloc[-1] ** (365 / len(kurva)) - 1) * 100


def harian(kurva):  # return log harian termasuk hari pertama
    return np.log(kurva / kurva.shift(1).fillna(1.0))


# ---------- 1. rekap data per pool dan per split ----------
def rekap_data():
    baris = {}
    for n, d in pool_df.items():
        d = d[~d.index.duplicated(keep="last")]
        kal = pd.date_range(d.index.min(), d.index.max(), freq="D")
        a = d["apy"].asfreq("D"); isi = a.interpolate("linear", limit=7)
        interp = isi.notna() & a.isna()
        f = buat_fitur(n); L = LOOKBACK[n]
        ok = [i for i in range(L - 1, len(f)) if f.index[i] - f.index[i - L + 1] == pd.Timedelta(days=L - 1)]
        tg = f.index[ok]
        bag = {"latih": tg[tg < VAL], "validasi": tg[(tg >= VAL) & (tg < TEST)], "uji": tg[tg >= TEST]}
        baris[n] = {"pool_id": pools_id[n], "catatan mentah": len(d), "awal": d.index.min().date(), "akhir": d.index.max().date(),
                    "hari kalender": len(kal), "hari interpolasi": int(interp.sum()), "hari kosong": int(isi.isna().sum()),
                    "interp latih/val/uji": f"{int(interp[:'2025-07-31'].sum())}/{int(interp[VAL:'2025-12-31'].sum())}/{int(interp[TEST:].sum())}",
                    **{f"n {k}": len(v) for k, v in bag.items()},
                    **{f"target {k}": f"{(v[0] + pd.Timedelta(days=1)).date()}..{(v[-1] + pd.Timedelta(days=1)).date()}" for k, v in bag.items()},
                    "winsor cap": round(d["apy"].asfreq("D").interpolate("linear", limit=7).quantile(0.995), 2),
                    "nilai terpotong latih/val/uji": "/".join(str(int((isi[s] > isi.quantile(0.995)).sum())) for s in
                                                             (slice(None, "2025-07-31"), slice(VAL, "2025-12-31"), slice(TEST, None)))}
    return pd.DataFrame(baris).T


def buat_fitur(n):
    df = pd.DataFrame({"apy": apy[n], "tvl": tvl[n]})
    df["lag1"] = df["apy"].shift(1); df["lag7"] = df["apy"].shift(7)
    df["ma7"] = df["apy"].rolling(7).mean(); df["ma30"] = df["apy"].rolling(30).mean()
    df["vol7"] = df["apy"].rolling(7).std(); df["mom1"] = df["apy"].diff()
    df["log_tvl"] = np.log10(df["tvl"].clip(lower=1)); df["tvl_chg7"] = df["tvl"].pct_change(7, fill_method=None)
    df["eth_ret7"] = eth.reindex(df.index).pct_change(7, fill_method=None)
    df["target"] = df["apy"].shift(-1) - df["apy"]
    return df.drop(columns="tvl").dropna()


pools_id = {}
for r in json.load(open(DATA / "raw/pools_base.json")):
    for n, f in POOL_FILE.items():
        if r["pool"].startswith(f.split("__")[-1]):
            pools_id[n] = r["pool"]


# ---------- 2. baseline AR(p) pada perubahan APY ----------
def ar_prediksi(n):
    """AR(p) dengan konstanta pada delta APY, OLS pada data latih; p dipilih dari MAPE validasi."""
    y = apy[n]; d = y.diff()
    hasil = {}
    for p in [1, 2, 3, 5, 7, 14]:
        X = pd.concat({f"l{i}": d.shift(i) for i in range(p)}, axis=1)   # delta s.d. hari keputusan t
        tgt = d.shift(-1)                                                # delta t+1
        z = pd.concat([X, tgt.rename("tgt")], axis=1).dropna()
        tr = z[z.index < pd.Timestamp(VAL) - pd.Timedelta(days=1)]        # target latih tidak melewati batas
        A = np.c_[np.ones(len(tr)), tr.drop(columns="tgt").to_numpy()]
        beta = np.linalg.lstsq(A, tr["tgt"].to_numpy(), rcond=None)[0]
        pred = y + (np.c_[np.ones(len(X)), X.to_numpy()] @ beta)          # level t+1 diprediksi pada hari t
        pred.index = pred.index + pd.Timedelta(days=1)
        hasil[p] = pred
    tv = piv_val["y_true"][n]
    mape = {p: float((np.abs(tv - s.reindex(tv.index)) / tv).mean() * 100) for p, s in hasil.items()}
    p_best = min(mape, key=mape.get)
    return hasil[p_best], p_best, mape


ar, ar_p = {}, {}
for n in POOLS:
    ar[n], ar_p[n], _ = ar_prediksi(n)
piv["y_ar"] = pd.DataFrame({n: ar[n].reindex(piv["y_true"].index) for n in POOLS})
piv_val["y_ar"] = pd.DataFrame({n: ar[n].reindex(piv_val["y_true"].index) for n in POOLS})
piv_val["y_naive"] = pd.read_csv(MODELS / "predictions_val.csv", parse_dates=["tanggal"]).pivot(
    index="tanggal", columns="protokol", values="y_naive").dropna()[POOLS]


# ---------- 3. metrik prediksi + uji Diebold-Mariano ----------
def dm(e1, e2, daya=1):
    """Uji Diebold-Mariano dua sisi, varians HAC Newey-West (kernel Bartlett), koreksi Harvey-Leybourne-Newbold.
    d > 0 berarti peramal 1 lebih buruk. Lag = floor(n^(1/3))."""
    d = np.abs(e1) ** daya - np.abs(e2) ** daya
    n = len(d); lag = int(np.floor(n ** (1 / 3))); dc = d - d.mean()
    var = dc @ dc / n + 2 * sum((1 - k / (lag + 1)) * (dc[k:] @ dc[:-k]) / n for k in range(1, lag + 1))
    t = d.mean() / np.sqrt(var / n) * np.sqrt((n + 1 - 2 * 1 + 0) / n)   # HLN untuk horizon 1
    return float(t), float(2 * stats.t.sf(abs(t), n - 1))


def metrik_prediksi():
    baris = {}
    for n in POOLS:
        y, base = piv["y_true"][n].to_numpy(), piv["y_naive"][n].to_numpy()
        r = {}
        for nama, k in [("LSTM", "y_pred"), ("Persistence", "y_naive"), ("AR", "y_ar")]:
            e = y - piv[k][n].to_numpy()
            r[f"{nama} RMSE"] = np.sqrt(np.mean(e ** 2)); r[f"{nama} MAE"] = np.mean(np.abs(e)); r[f"{nama} MAPE"] = np.mean(np.abs(e / y)) * 100
            if nama != "Persistence":
                gerak = y != base
                r[f"{nama} DirAcc"] = np.mean(np.sign(piv[k][n].to_numpy() - base)[gerak] == np.sign(y - base)[gerak]) * 100
        r["relMAE LSTM/pers"] = r["LSTM MAE"] / r["Persistence MAE"]; r["relRMSE LSTM/pers"] = r["LSTM RMSE"] / r["Persistence RMSE"]
        r["DM abs t"], r["DM abs p"] = dm(y - piv["y_pred"][n].to_numpy(), y - base, 1)
        r["DM sq t"], r["DM sq p"] = dm(y - piv["y_pred"][n].to_numpy(), y - base, 2)
        r["DM abs p (AR vs pers)"] = dm(y - piv["y_ar"][n].to_numpy(), y - base, 1)[1]
        r["AR p"] = ar_p[n]
        baris[n] = r
    return pd.DataFrame(baris).T


# ---------- 4. kisi validasi presisi penuh dan pemilihan (aturan yang sama untuk tiap peramal) ----------
def kisi(pred, nilai, fee):
    return pd.DataFrame({(a, r): (lambda k, g: {"roi": tahunan(k), "pindah": g})(*simulasi(nilai, pilihan_rotasi(pred, r, a), fee))
                         for a in AMBANG_KISI for r in REB_KISI}).T


def pilih_param(k):  # aturan naskah: ROI validasi (dibulatkan 2 desimal) tertinggi, seri -> sel pertama urutan kisi
    b = k["roi"].round(2)
    return b.idxmax(), [i for i in b.index if b[i] == b.max()]


# ---------- 5. strategi pada periode uji ----------
def strategi_uji():
    kur, pil, ket = {}, {}, {}
    for nama, kol in [("LSTM", "y_pred"), ("Persistence", "y_naive"), ("AR", "y_ar")]:
        kv = kisi(piv_val[kol], riil_val, FEE_VAL)
        (a, r), seri = pilih_param(kv)
        ket[nama] = {"terpilih validasi": (a, r), "ROI val": round(kv.loc[(a, r), "roi"], 3), "jumlah sel seri": len(seri),
                     "maks presisi penuh": kv["roi"].astype(float).idxmax(), "rentang ROI sel seri": (round(kv.loc[seri, "roi"].min(), 4), round(kv.loc[seri, "roi"].max(), 4))}
        for label, (aa, rr) in {"harian": (0.0, 1), "terkunci 0.5/14": (0.5, 14), "ditala sendiri": (a, r)}.items():
            p = pilihan_rotasi(piv[kol], rr, aa)
            pil[f"{nama} {label}"] = p; kur[f"{nama} {label}"] = simulasi(riil, p, FEE)
    for n in POOLS:
        pil[f"Hold {n}"] = pd.Series(n, index=riil.index); kur[f"Hold {n}"] = simulasi(riil, pil[f"Hold {n}"], 0)
    faktor = (1 + riil / 100) ** (1 / 365)
    kur["Basket rata"] = (faktor.mean(axis=1).cumprod(), 0)
    sempurna = riil.idxmax(axis=1); pil["Rotasi sempurna (tanpa biaya)"] = sempurna
    kur["Rotasi sempurna (tanpa biaya)"] = simulasi(riil, sempurna, 0)
    return kur, pil, pd.DataFrame(ket).T


def tabel_strategi(kur, pil):
    terbaik = riil.idxmax(axis=1); bkt = harian(kur["Basket rata"][0]); sempurna = tahunan(kur["Rotasi sempurna (tanpa biaya)"][0])
    baris = {}
    for s, (k, g) in kur.items():
        d = harian(k) - bkt
        baris[s] = {"ROI periode (%)": (k.iloc[-1] - 1) * 100, "ROI tahunan (%)": tahunan(k), "pindah": g,
                    "selisih vs basket (pp)": tahunan(k) - tahunan(kur["Basket rata"][0]),
                    "Sharpe diferensial vs basket": d.mean() / d.std() * np.sqrt(365) if d.std() > 0 else np.nan,
                    "regret vs sempurna (pp)": sempurna - tahunan(k),
                    "hari di pool terbaik (%)": (pil[s] == terbaik).mean() * 100 if s in pil else np.nan}
    return pd.DataFrame(baris).T.sort_values("ROI tahunan (%)", ascending=False)


# ---------- 6. block bootstrap berpasangan untuk selisih ROI tahunan ----------
def bootstrap(k1, k2, blok=14, B=10000, seed=0):
    """Moving block bootstrap (Kunsch, 1989) pada pasangan return log harian; selisih ROI tahunan (pp), SK 95%."""
    r1, r2 = harian(k1).to_numpy(), harian(k2).to_numpy(); n = len(r1)
    rng = np.random.default_rng(seed); nb = int(np.ceil(n / blok))
    awal = rng.integers(0, n - blok + 1, size=(B, nb))          # blok utuh, tidak melingkar
    idx = (awal[:, :, None] + np.arange(blok)[None, None, :]).reshape(B, -1)[:, :n]
    th = lambda r: (np.exp(r[idx].sum(axis=1) * 365 / n) - 1) * 100
    d = th(r1) - th(r2)
    return {"selisih (pp)": tahunan(k1) - tahunan(k2), "SK95 bawah": np.percentile(d, 2.5), "SK95 atas": np.percentile(d, 97.5),
            "P(selisih<=0)": float((d <= 0).mean())}


# ---------- 7. evaluasi peringkat ----------
def peringkat():
    terbaik = riil.idxmax(axis=1)
    out = {"frekuensi pool terbaik (%)": (terbaik.value_counts(normalize=True).reindex(POOLS).fillna(0) * 100).round(1).to_dict(),
           "pool terbaik sama dengan kemarin (%)": float((terbaik == terbaik.shift()).iloc[1:].mean() * 100),
           "selalu pool tersering (%)": float(terbaik.value_counts(normalize=True).max() * 100)}
    for nama, kol in [("LSTM", "y_pred"), ("Persistence", "y_naive"), ("AR", "y_ar")]:
        rho = [stats.spearmanr(piv[kol].loc[t], riil.loc[t])[0] for t in riil.index]
        out[f"{nama}: top-1 tepat (%)"] = float((piv[kol].idxmax(axis=1) == terbaik).mean() * 100)
        out[f"{nama}: Spearman rerata"] = float(np.nanmean(rho))
    return out


if __name__ == "__main__":
    print("=== 1. data per pool ==="); rd = rekap_data(); print(rd.T.to_string()); rd.to_csv(OUT / "rekap_data.csv")
    jam = {n: pd.Series([pd.Timestamp(r["timestamp"]).hour for r in json.load(open(DATA / "raw/charts" / f"{f}.json"))]).value_counts().head(3).to_dict()
           for n, f in POOL_FILE.items()}
    print("jam UTC snapshot (3 tersering):", jam)

    print("\n=== 3. metrik prediksi (uji) ==="); mp = metrik_prediksi(); print(mp.round(3).T.to_string()); mp.to_csv(OUT / "metrik_prediksi.csv")
    arah = (np.sign(piv["y_pred"] - piv["y_naive"]) == np.sign(piv["y_true"] - piv["y_naive"]))
    print("DirAcc LSTM gabungan (%):", round(float(arah.to_numpy().mean() * 100), 1))

    print("\n=== 4-5. strategi ==="); kur, pil, ket = strategi_uji(); print(ket.to_string())
    ts = tabel_strategi(kur, pil); print(ts.round(3).to_string()); ts.to_csv(OUT / "strategi_uji.csv")
    kv = kisi(piv_val["y_pred"], riil_val, FEE_VAL)
    print("kisi validasi LSTM presisi penuh, 12 teratas:"); print(kv.sort_values("roi", ascending=False).head(12).to_string())

    print("\n=== 6. bootstrap selisih ROI tahunan (pp), blok 14 hari ===")
    pasangan = [("LSTM terkunci 0.5/14", "Hold Fluid"), ("LSTM terkunci 0.5/14", "Persistence terkunci 0.5/14"),
                ("LSTM terkunci 0.5/14", "Persistence ditala sendiri"), ("LSTM terkunci 0.5/14", "AR terkunci 0.5/14"),
                ("LSTM terkunci 0.5/14", "Basket rata"), ("LSTM harian", "Hold Fluid"), ("LSTM harian", "Persistence harian"),
                ("LSTM harian", "AR harian"), ("LSTM harian", "LSTM terkunci 0.5/14")]
    bs = pd.DataFrame({f"{a} - {b}": bootstrap(kur[a][0], kur[b][0]) for a, b in pasangan}).T
    for blok in (7, 30):
        bs[f"SK95 blok {blok}"] = ["%.2f..%.2f" % tuple(bootstrap(kur[a][0], kur[b][0], blok)[k] for k in ("SK95 bawah", "SK95 atas")) for a, b in pasangan]
    print(bs.round(3).to_string()); bs.to_csv(OUT / "bootstrap.csv")

    print("\n=== 7. peringkat ==="); pr = peringkat(); [print(f"  {k}: {v}") for k, v in pr.items()]
    json.dump(pr, open(OUT / "peringkat.json", "w"), indent=1)

    print("\n=== 8. sensitivitas biaya (pengali biaya mean harian per perpindahan) ===")
    fluid = tahunan(kur["Hold Fluid"][0]); sb = {}
    for s in ["LSTM terkunci 0.5/14", "LSTM harian", "Persistence terkunci 0.5/14", "Persistence harian"]:
        sb[s] = {f"x{m}": tahunan(simulasi(riil, pil[s], FEE * m)[0]) for m in (1, 1.5, 3, 10, 30, 100)}
        kotor = simulasi(riil, pil[s], 0)[0]; g = kur[s][1]
        sb[s]["pindah"] = g
        sb[s]["biaya impas vs Hold Fluid (US$/pindah)"] = (kotor.iloc[-1] - kur["Hold Fluid"][0].iloc[-1]) * MODAL / g
    sb = pd.DataFrame(sb).T; print(sb.round(3).to_string(), "\nHold Fluid:", round(fluid, 3)); sb.to_csv(OUT / "sens_biaya.csv")
    print("biaya mean per perpindahan (uji): rerata", round(FEE.mean(), 4), "median", round(FEE.median(), 4))

    print("\n=== 9. sensitivitas efisiensi panen insentif ===")
    se = {}
    for eta in (1.0, 0.99, 0.95, 0.90, 0.50, 0.0):
        r_e = apy_riil(riil.index, eta)
        se[f"eta {eta:.2f}"] = {**{s: tahunan(simulasi(r_e, pil[s], FEE)[0]) for s in ["LSTM terkunci 0.5/14", "LSTM harian", "Persistence terkunci 0.5/14"]},
                                **{f"Hold {n}": tahunan(simulasi(r_e, pil[f"Hold {n}"], 0)[0]) for n in POOLS}}
    se = pd.DataFrame(se); print(se.round(2).to_string()); se.to_csv(OUT / "sens_eta.csv")
    print("porsi insentif dalam APY (uji, %):", {n: round(float(d["apyReward"].fillna(0).reindex(riil.index).mean() / d["apy"].reindex(riil.index).mean() * 100), 1) for n, d in pool_df.items()})

    print("\n=== 10. porsi modal terhadap TVL pool yang dipegang (strategi final) ===")
    tvl_uji = pd.DataFrame({n: d["tvlUsd"].reindex(riil.index).ffill() for n, d in pool_df.items()})
    pg = pd.Series([tvl_uji.loc[t, p] for t, p in pil["LSTM terkunci 0.5/14"].items()], index=riil.index)
    print({m: round(float((m / pg * 100).max()), 2) for m in (100, 1_000, 10_000, 100_000, 1_000_000)}, "| TVL min pool dipegang:", round(pg.min()))
    print("perubahan TVL uji (%):", ((tvl_uji.iloc[-1] / tvl_uji.iloc[0] - 1) * 100).round(1).to_dict())

    print("\n=== 11. kestabilan pemilihan (delta, k) pada sub-jendela ===")
    for nama, pr_, nl, fe in [("validasi", piv_val["y_pred"], riil_val, FEE_VAL), ("uji", piv["y_pred"], riil, FEE)]:
        n = len(nl); potong = [("penuh", slice(0, n)), ("paruh 1", slice(0, n // 2)), ("paruh 2", slice(n // 2, n))]
        for lab, sl in potong:
            k = kisi(pr_.iloc[sl], nl.iloc[sl], fe.iloc[sl]); (a, r), seri = pilih_param(k)
            urut = k["roi"].rank(ascending=False, method="min")
            print(f"  {nama:8} {lab:8} hari {len(nl.iloc[sl]):3} terpilih (delta={a}, k={r}) ROI {k.loc[(a, r), 'roi']:.2f} | sel seri {len(seri):2} | "
                  f"sel 0.5/14: ROI {k.loc[(0.5, 14), 'roi']:.2f}, peringkat {int(urut[(0.5, 14)])}/60 | rentang kisi {k['roi'].min():.2f}..{k['roi'].max():.2f}")


# ---------- 12. berkas prediksi per seed (revisi_latih.py): variasi antar-seed, praproses kausal, seleksi ensemble ----------
def evaluasi_berkas(path, label):
    p = pd.read_csv(path, parse_dates=["tanggal"])
    seeds = [c for c in p.columns if c.startswith("pred_")]
    p["ens"] = p[seeds[:3]].mean(axis=1)
    te, va = p[p["bagian"] == "te"], p[p["bagian"] == "va"]
    lebar = lambda d, k: d.pivot(index="tanggal", columns="protokol", values=k).dropna()[POOLS]
    yt = lebar(te, "y_true"); idx, idx_v = yt.index, lebar(va, "y_true").index
    r_te, r_va, f_te, f_va = apy_riil(idx), apy_riil(idx_v), biaya(idx), biaya(idx_v)
    mape = lambda k: ((lebar(te, k) - yt).abs() / yt).mean() * 100
    per_seed = pd.DataFrame({s: mape(s) for s in seeds})
    print(f"\n--- {label}: {len(idx)} hari uji, {len(idx_v)} hari validasi, seed {len(seeds)} ---")
    print(pd.DataFrame({"MAPE ensemble": mape("ens"), "MAPE persistence": mape("y_naive"), "MAPE per-seed rerata": per_seed.mean(axis=1),
                        "sd": per_seed.std(axis=1), "min": per_seed.min(axis=1), "maks": per_seed.max(axis=1)}).round(2).to_string())
    baris = {}
    for k in ["ens"] + seeds:
        (a, r), seri = pilih_param(kisi(lebar(va, k), r_va, f_va))
        baris[k] = {"terkunci 0.5/14": tahunan(simulasi(r_te, pilihan_rotasi(lebar(te, k), 14, 0.5), f_te)[0]),
                    "pindah": simulasi(r_te, pilihan_rotasi(lebar(te, k), 14, 0.5), f_te)[1],
                    "harian": tahunan(simulasi(r_te, pilihan_rotasi(lebar(te, k), 1, 0.0), f_te)[0]),
                    "sel ditala": (a, r), "ditala": tahunan(simulasi(r_te, pilihan_rotasi(lebar(te, k), r, a), f_te)[0])}
    b = pd.DataFrame(baris).T
    print(b.to_string())
    print("pembanding pada hari yang sama: Hold Fluid", round(tahunan(simulasi(r_te, pd.Series("Fluid", index=idx), 0)[0]), 3),
          "| persistence 0.5/14", round(tahunan(simulasi(r_te, pilihan_rotasi(lebar(te, "y_naive"), 14, 0.5), f_te)[0]), 3),
          "| persistence harian", round(tahunan(simulasi(r_te, pilihan_rotasi(lebar(te, "y_naive"), 1, 0.0), f_te)[0]), 3))
    return b


# ---------- 13. rolling-origin: tiga lipatan uji berurutan, praproses kausal ----------
def deret_kausal(n, batas):
    d = pool_df[n][~pool_df[n].index.duplicated(keep="last")].asfreq("D")
    y = d["apy"].ffill(limit=7)
    return y.clip(upper=y[y.index < batas].quantile(0.995))


def ar_lipatan(n, v, tgl_va, tgl_te, yt_va):
    """AR(p) pada delta APY: OLS pada data sebelum awal validasi lipatan, p dari MAPE validasi lipatan."""
    y = deret_kausal(n, v); d = y.diff(); terbaik = None
    for p in [1, 2, 3, 5, 7, 14]:
        X = pd.concat({f"l{i}": d.shift(i) for i in range(p)}, axis=1)
        z = pd.concat([X, d.shift(-1).rename("tgt")], axis=1).dropna()
        tr = z[z.index < pd.Timestamp(v) - pd.Timedelta(days=1)]
        beta = np.linalg.lstsq(np.c_[np.ones(len(tr)), tr.drop(columns="tgt").to_numpy()], tr["tgt"].to_numpy(), rcond=None)[0]
        pred = y + (np.c_[np.ones(len(X)), X.to_numpy()] @ beta); pred.index = pred.index + pd.Timedelta(days=1)
        m = float((np.abs(yt_va - pred.reindex(tgl_va)) / yt_va).mean())
        if terbaik is None or m < terbaik[0]:
            terbaik = (m, pred)
    return terbaik[1].reindex(tgl_va), terbaik[1].reindex(tgl_te)


def rolling():
    p = pd.read_csv(OUT / "pred_roll.csv", parse_dates=["tanggal"])
    p["y_pred"] = p[[c for c in p.columns if c.startswith("pred_")]].mean(axis=1)
    awal_val = {"R1": "2025-07-01", "R2": "2025-10-01", "R3": "2026-01-01"}
    baris, mape_pool = {}, {}
    for lip, g in p.groupby("lipatan"):
        lebar = lambda b, k: g[g["bagian"] == b].pivot(index="tanggal", columns="protokol", values=k).dropna()[POOLS]
        te, va = {k: lebar("te", k) for k in ("y_true", "y_pred", "y_naive")}, {k: lebar("va", k) for k in ("y_true", "y_pred", "y_naive")}
        arv, art = zip(*[ar_lipatan(n, awal_val[lip], va["y_true"].index, te["y_true"].index, va["y_true"][n]) for n in POOLS])
        va["y_ar"], te["y_ar"] = pd.concat(arv, axis=1, keys=POOLS), pd.concat(art, axis=1, keys=POOLS)
        idx, idv = te["y_true"].index, va["y_true"].index
        r_te, r_va, f_te, f_va = apy_riil(idx), apy_riil(idv), biaya(idx), biaya(idv)
        mp = {nama: ((te[k] - te["y_true"]).abs() / te["y_true"]).mean() * 100 for nama, k in [("LSTM", "y_pred"), ("Persistence", "y_naive"), ("AR", "y_ar")]}
        mape_pool[lip] = pd.DataFrame(mp)
        r = {"uji": f"{idx[0].date()}..{idx[-1].date()}", "hari uji": len(idx), "hari validasi": len(idv)}
        for nama, k in [("LSTM", "y_pred"), ("Persistence", "y_naive"), ("AR", "y_ar")]:
            (a, kk), seri = pilih_param(kisi(va[k], r_va, f_va))
            kur, g_ = simulasi(r_te, pilihan_rotasi(te[k], kk, a), f_te)
            r[f"{nama} MAPE rerata"] = float(mp[nama].mean()); r[f"{nama} pool MAPE < persistence"] = int((mp[nama] < mp["Persistence"]).sum())
            r[f"{nama} sel"] = f"{a}/{kk}"; r[f"{nama} ditala"] = tahunan(kur); r[f"{nama} ditala pindah"] = g_
            r[f"{nama} 0.5/14"] = tahunan(simulasi(r_te, pilihan_rotasi(te[k], 14, 0.5), f_te)[0])
            r[f"{nama} harian"] = tahunan(simulasi(r_te, pilihan_rotasi(te[k], 1, 0.0), f_te)[0])
        hold = {n: tahunan(simulasi(r_te, pd.Series(n, index=idx), 0)[0]) for n in POOLS}
        r["hold terbaik"] = max(hold, key=hold.get); r["ROI hold terbaik"] = max(hold.values()); r["ROI Hold Fluid"] = hold["Fluid"]
        r["basket"] = tahunan(((1 + r_te / 100) ** (1 / 365)).mean(axis=1).cumprod())
        r["sempurna"] = tahunan(simulasi(r_te, r_te.idxmax(axis=1), 0)[0])
        baris[lip] = r
    t = pd.DataFrame(baris)
    print("\n=== 13. rolling-origin ==="); print(t.to_string()); t.to_csv(OUT / "rolling.csv")
    print(pd.concat(mape_pool, axis=1).round(2).to_string())


if __name__ == "__main__":
    for berkas, label in [("pred_simpan.csv", "model naskah, per seed (42-44)"), ("pred_causal.csv", "praproses kausal"),
                          ("pred_ens.csv", "konfigurasi seleksi ensemble"), ("pred_main.csv", "konfigurasi naskah, 10 seed")]:
        if (OUT / berkas).exists():
            evaluasi_berkas(OUT / berkas, label)
    if (OUT / "pred_roll.csv").exists():
        rolling()


# ---------- 14. tabel sensitivitas gabungan, keputusan pada hari rebalancing, gambar kisi validasi ----------
def tambahan():
    kur, pil, _ = strategi_uji()
    S = {"Gated LSTM": "LSTM terkunci 0.5/14", "Pure LSTM": "LSTM harian", "Daily persistence": "Persistence harian",
         "Naive rotation": "Persistence terkunci 0.5/14", "Hold Fluid": "Hold Fluid"}
    fee_of = lambda s, m=1.0: 0 if s.startswith("Hold") else FEE * m
    baris = {}
    for m in (1, 1.5, 3, 10, 30, 100):
        baris[f"biaya x{m}"] = {k: tahunan(simulasi(riil, pil[s], fee_of(s, m))[0]) for k, s in S.items()}
    for modal in (100, 1_000, 10_000):
        baris[f"modal {modal}"] = {k: tahunan(simulasi(riil, pil[s], fee_of(s), modal)[0]) for k, s in S.items()}
    for eta in (1.0, 0.95, 0.90, 0.50, 0.0):
        r_e = apy_riil(riil.index, eta)
        baris[f"eta {eta:.2f}"] = {k: tahunan(simulasi(r_e, pil[s], fee_of(s))[0]) for k, s in S.items()}
    t = pd.DataFrame(baris).T
    print("\n=== 14. sensitivitas gabungan (ROI tahunan %) ==="); print(t.round(2).to_string()); t.to_csv(OUT / "sens_gabungan.csv")
    print("panen mingguan (klaim + jual = 2 transaksi) selama uji: US$", round(float(FEE.mean() / 2 * 2 * len(riil) / 7), 2))

    print("\nkeputusan pada 13 hari rebalancing (k = 14): pool yang dipegang setelah keputusan")
    cek = riil.index[::14][1:]
    d = pd.DataFrame({"LSTM": pil["LSTM terkunci 0.5/14"].loc[cek], "Persistence": pil["Persistence terkunci 0.5/14"].loc[cek],
                      "terbaik 14 hari berikutnya": [riil.loc[t:t + pd.Timedelta(days=13)].mean().idxmax() for t in cek]})
    print(d.to_string()); print("hari rebalancing dengan pilihan berbeda:", int((d["LSTM"] != d["Persistence"]).sum()), "dari", len(d))
    beda = pil["LSTM terkunci 0.5/14"] != pil["Persistence terkunci 0.5/14"]
    print("hari dengan pool berbeda:", int(beda.sum()), "| rentang:", [(str(g.index[0].date()), str(g.index[-1].date())) for _, g in beda[beda].groupby((~beda).cumsum())])

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    kv = kisi(piv_val["y_pred"], riil_val, FEE_VAL)
    roi = kv["roi"].astype(float).unstack(); n = kv["pindah"].astype(int).unstack()
    for lang, nama in [("en", "fig6_validation_grid.png"), ("id", "fig6_kisi_validasi.png")]:
        des = (lambda v: f"{v:.2f}") if lang == "en" else (lambda v: f"{v:.2f}".replace(".", ","))
        fig, ax = plt.subplots(figsize=(6.3, 3.6))
        im = ax.imshow(roi.to_numpy(), cmap="Greens", aspect="auto", vmin=6.85, vmax=7.6)
        for i in range(roi.shape[0]):
            for j in range(roi.shape[1]):
                ax.text(j, i, f"{des(roi.iat[i, j])} ({n.iat[i, j]})", ha="center", va="center", fontsize=8,
                        color="white" if roi.iat[i, j] > 7.44 else "#0b0b0b", fontweight="bold" if (roi.index[i], roi.columns[j]) == (0.5, 14) else "normal")
        ax.add_patch(plt.Rectangle((list(roi.columns).index(14) - 0.5, list(roi.index).index(0.5) - 0.5), 1, 1, fill=False, ec="#c0392b", lw=1.8))
        ax.set_xticks(range(roi.shape[1]), [str(c) for c in roi.columns]); ax.set_yticks(range(roi.shape[0]), [des(v) for v in roi.index])
        ax.set_xlabel("rebalancing interval $k$ (days)" if lang == "en" else "interval $\\mathit{rebalancing}$ $k$ (hari)")
        ax.set_ylabel("threshold $\\delta$ (pp)" if lang == "en" else "$\\mathit{threshold}$ $\\delta$ (pp)")
        ax.tick_params(labelsize=8.5); ax.grid(False)
        fig.colorbar(im, ax=ax, shrink=0.85).ax.tick_params(labelsize=8)
        folder = MODELS / "revisi" / "figures"; folder.mkdir(exist_ok=True)
        plt.tight_layout(); fig.savefig(folder / nama, dpi=200); plt.close(fig)
    print("gambar kisi validasi tersimpan")


if __name__ == "__main__":
    tambahan()
