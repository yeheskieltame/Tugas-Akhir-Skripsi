#!/usr/bin/env python3
"""Gambar berbahasa Inggris untuk artikel Sinkron, dihitung ulang dari notebook 03 (tanpa mengubah notebook).
Jalankan dari mana saja:  .venv/bin/python skripsi/artikel/make_figures_en.py  -> skripsi/artikel/figures/fig1..fig6.png
"""
import json, os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib as mpl
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "figures"; OUT.mkdir(exist_ok=True)

# ---- jalankan sel kode notebook 03 agar variabel hasil (kurva, alokasi, sens, ...) tersedia
os.chdir(ROOT / "notebooks")
nb = json.load(open("03_backtest.ipynb"))
g = {"display": lambda *a, **k: None}
for c in nb["cells"]:
    if c["cell_type"] != "code":
        continue
    src = "\n".join(l for l in "".join(c["source"]).splitlines() if not l.lstrip().startswith("%"))
    exec(compile(src, "nb03", "exec"), g)
    plt.close("all")
POOLS, WARNA, MODAL_AWAL = g["POOLS"], g["WARNA"], g["MODAL_AWAL"]
piv, kurva, alokasi, n_ganti = g["piv"], g["kurva"], g["alokasi"], g["n_ganti"]
sens, sens_murni, riil, riil_val = g["sens"], g["sens_murni"], g["riil"], g["riil_val"]
biaya_pindah_usd, KUANTIL, FEE_USD_PINDAH = g["biaya_pindah_usd"], g["KUANTIL"], g["FEE_USD_PINDAH"]
hold_fluid_roi = g["roi_tahunan"](kurva["Hold Fluid"])
EN = {"Rotasi LSTM murni": "Pure LSTM rotation", "Rotasi LSTM + ambang": "Threshold-gated LSTM rotation",
      "Rotasi naif": "Naive rotation", "Basket rata": "Equal-weight basket"}
mpl.rcParams.update({"savefig.dpi": 200, "savefig.bbox": "tight", "savefig.pad_inches": 0.05})

def save(name):
    plt.savefig(OUT / f"{name}.png"); plt.close("all")

# ---- fig1: alur keputusan (terjemahan make_diagrams.py bagian 1)
BIRU, KUNING, HIJAU, TEPI = "#e7eefb", "#fdf1dc", "#e3f3e7", "#3b3f46"
def kotak(ax, x, y, w, h, teks, warna=BIRU, fs=9):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=warna, ec=TEPI, lw=1.0))
    ax.text(x, y, teks, ha="center", va="center", fontsize=fs, linespacing=1.35)
def panah(ax, titik, label=None, lpos=None, ls="-"):
    xs, ys = zip(*titik)
    if len(titik) > 2: ax.plot(xs[:-1], ys[:-1], color=TEPI, lw=1.0, ls=ls, solid_capstyle="round")
    ax.annotate("", xy=titik[-1], xytext=titik[-2], arrowprops=dict(arrowstyle="-|>", color=TEPI, lw=1.0, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=12))
    if label: ax.text(*lpos, label, fontsize=8.5, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=1.5))
with mpl.rc_context({"font.size": 9}):
    fig, ax = plt.subplots(figsize=(8.8, 6.6)); W, H = 5.2, 0.9
    kotak(ax, 5, 9.0, W, H, "Next-day APY forecast for the five protocols\n(LSTM ensemble mean)")
    kotak(ax, 5, 7.6, W, H, "Candidate = protocol with the\nhighest forecast APY")
    kotak(ax, 5, 6.0, 6.6, 1.1, "Rebalancing day (every $k$ days) AND\nforecast(candidate) − forecast(current) > δ ?", KUNING, fs=8.6)
    kotak(ax, 2.0, 3.9, 4.6, 1.2, "SWITCH\nwithdraw all → deposit to candidate\n(gas of two transactions)", HIJAU, fs=8.5)
    kotak(ax, 8.0, 3.9, 4.6, 1.2, "STAY\nbalance remains in current protocol\n(no cost)", BIRU, fs=8.5)
    kotak(ax, 5, 1.9, W, H, "Daily yield accrual\nbalance × (1 + effective APY / 100)$^{1/365}$")
    panah(ax, [(5, 8.55), (5, 8.05)]); panah(ax, [(5, 7.15), (5, 6.55)])
    ax.plot([5, 5], [5.45, 5.05], color=TEPI, lw=1.0)
    ax.plot([2.0, 8.0], [5.05, 5.05], color=TEPI, lw=1.0, solid_capstyle="butt")
    panah(ax, [(2.0, 5.05), (2.0, 4.5)]); ax.text(1.8, 4.78, "yes", fontsize=8.5, ha="right", va="center")
    panah(ax, [(8.0, 5.05), (8.0, 4.5)]); ax.text(8.2, 4.78, "no", fontsize=8.5, ha="left", va="center")
    ax.plot([2.0, 2.0, 8.0, 8.0], [3.3, 2.75, 2.75, 3.3], color=TEPI, lw=1.0)
    panah(ax, [(5, 2.75), (5, 2.35)])
    panah(ax, [(7.6, 1.9), (10.9, 1.9), (10.9, 9.0), (7.6, 9.0)], ls="--")
    ax.text(11.05, 5.45, "next day", fontsize=8.5, rotation=90, ha="left", va="center")
    ax.set_xlim(-0.6, 11.7); ax.set_ylim(1.3, 9.6); ax.set_aspect("equal"); ax.axis("off"); save("fig1_decision_flow")

# ---- fig2: aktual vs prediksi
fig, axes = plt.subplots(5, 1, figsize=(9.5, 6.4), sharex=True)
for ax, n in zip(axes, POOLS):
    ax.plot(piv["y_true"].index, piv["y_true"][n], color="#52514e", lw=1.1, label="actual")
    ax.plot(piv["y_pred"].index, piv["y_pred"][n], color=WARNA[n], lw=1.1, ls="--", label="LSTM forecast")
    ax.set_title(n, fontsize=9.5, loc="left"); ax.set_ylabel("APY (%)")
axes[0].legend(ncols=2); plt.tight_layout(); save("fig2_actual_vs_forecast")

# ---- fig3: biaya riil harian
fig, ax = plt.subplots(figsize=(9.5, 3.4))
seluruh = pd.concat([riil_val.index.to_series(), riil.index.to_series()]).index
for k, c, lbl in zip(KUANTIL, ["#1baf7a", "#0b0b0b", "#c0392b"], ["$Q_{0.10}$ (10th percentile)", "$\\bar{f}_t$ (daily mean)", "$Q_{0.90}$ (90th percentile)"]):
    ax.plot(biaya_pindah_usd(KUANTIL[k], seluruh), lw=1.1, color=c, label=lbl)
ax.axhline(FEE_USD_PINDAH, color="#52514e", lw=1.0, ls=":", label="fixed US$0.30")
ax.axvline(riil.index[0], color="#52514e", lw=0.8, ls="--"); ax.text(riil.index[0], ax.get_ylim()[1], "  test period", va="top", fontsize=8, color="#52514e")
ax.set_yscale("log"); ax.set_ylabel("US$ per switch (log scale)"); ax.set_title("Real cost of one switch on Base (transactions to the Aave V3 Pool)")
ax.legend(ncols=4, fontsize=8, loc="lower left"); plt.tight_layout(); save("fig3_daily_cost")

# ---- fig4: kurva ekuitas
fig, ax = plt.subplots(figsize=(9.5, 4.2))
for n in POOLS: ax.plot(kurva[f"Hold {n}"] * MODAL_AWAL, color=WARNA[n], lw=1.0, alpha=0.55, label=f"Hold {n}")
ax.plot(kurva["Basket rata"] * MODAL_AWAL, color="#52514e", lw=1.0, alpha=0.7, label=EN["Basket rata"])
ax.plot(kurva["Rotasi naif"] * MODAL_AWAL, color="#eb6834", lw=1.3, label=EN["Rotasi naif"])
ax.plot(kurva["Rotasi LSTM murni"] * MODAL_AWAL, color="#c0392b", lw=1.3, ls="--", label=EN["Rotasi LSTM murni"])
ax.plot(kurva["Rotasi LSTM + ambang"] * MODAL_AWAL, color="#0b0b0b", lw=2.0, label=EN["Rotasi LSTM + ambang"])
ax.set_title("Equity curves on the test period"); ax.set_ylabel("portfolio value (US$)")
ax.legend(ncols=3, loc="upper left", fontsize=8); plt.tight_layout(); save("fig4_equity_curves")

# ---- fig5: alokasi harian
fig, axes = plt.subplots(2, 1, figsize=(9.5, 2.6), sharex=True)
for ax, nama in zip(axes, ["Rotasi LSTM murni", "Rotasi LSTM + ambang"]):
    kode = alokasi[nama].map({n: i for i, n in enumerate(POOLS)}).to_numpy()[None, :]; idx = alokasi[nama].index
    ax.imshow(kode, aspect="auto", cmap=mpl.colors.ListedColormap(list(WARNA.values())), vmin=0, vmax=len(POOLS) - 1,
              interpolation="nearest", extent=[mdates.date2num(idx[0]), mdates.date2num(idx[-1]), 0, 1])
    ax.xaxis_date(); ax.set_yticks([]); ax.grid(False); ax.set_title(f"{EN[nama]} ({n_ganti[nama]} switches)")
axes[-1].legend(handles=[mpl.patches.Patch(color=WARNA[n], label=n) for n in POOLS], ncols=5, loc="upper left", bbox_to_anchor=(0, -0.35), fontsize=8)
plt.tight_layout(); save("fig5_daily_allocation")

# ---- fig6: sensitivitas modal pada biaya dinamis riil (sama dengan notebook 03 sel 44, versi Inggris)
MODAL_SENS, tabel = g["MODAL_SENS"], g["tabel"]
x = np.arange(len(MODAL_SENS)); w = 0.36
fig, ax = plt.subplots(figsize=(9.5, 4.2))
hold = tabel.loc["Hold Fluid", "ROI tahunan (%)"]
for j, (nama, t, c) in enumerate([("Threshold-gated LSTM rotation (2 switches)", sens, "#0b0b0b"),
                                  ("Pure LSTM rotation (34 switches)", sens_murni, "#c0392b")]):
    pos = x + (j - 0.5) * (w + 0.03)
    ax.bar(pos, t["mean"], w, color=c, label=nama, zorder=2)
    ax.errorbar(pos, t["mean"], yerr=[t["mean"] - t["Q0,90"], t["Q0,10"] - t["mean"]], fmt="none", ecolor="#52514e", elinewidth=1, capsize=3, zorder=3)
    for p_, v in zip(pos, t["mean"]):
        ax.text(p_, v - 0.18, f"{v:.2f}", ha="center", va="top", fontsize=9, color="white", fontweight="bold", zorder=4)
ax.axhline(hold, color="#4a3aa7", lw=1, ls=":", zorder=1)
ax.text(x[-1] + 0.5, hold + 0.08, f"Hold Fluid {hold:.2f}", va="bottom", ha="left", fontsize=8, color="#4a3aa7")
ax.errorbar([], [], yerr=[], fmt="none", ecolor="#52514e", elinewidth=1, capsize=3, label="range between $Q_{0.10}$ and $Q_{0.90}$ fees")
ax.set_xticks(x, [f"US${m:,}" for m in MODAL_SENS]); ax.set_xlim(-0.6, len(MODAL_SENS) + 0.35)
ax.set_ylim(0, 6.6); ax.set_ylabel("annualized ROI (%)"); ax.set_xlabel("initial capital")
ax.set_title("Role of the threshold against capital size at the real daily mean fee")
ax.legend(ncols=3, loc="upper center", bbox_to_anchor=(0.5, -0.2), fontsize=8.5); ax.grid(axis="x", visible=False)
plt.tight_layout(); save("fig6_capital_gas_sensitivity")
print("OK ->", OUT, sorted(p.name for p in OUT.glob("fig*.png")))
