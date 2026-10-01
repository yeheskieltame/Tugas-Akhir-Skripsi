#!/usr/bin/env python3
"""Gambar ulang diagram skematik skripsi (bukan hasil data) dengan matplotlib, 200 dpi.
Jalankan: python3 make_diagrams.py  -> figures/alur_strategi_rotasi.png, diagram_alir_penelitian.png, pembagian_data.png
"""
from pathlib import Path
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import pandas as pd

OUT = Path(__file__).parent / "figures"
mpl.rcParams.update({"font.size": 9, "savefig.dpi": 200, "savefig.bbox": "tight", "savefig.pad_inches": 0.1})
BIRU, KUNING, HIJAU, TEPI = "#e7eefb", "#fdf1dc", "#e3f3e7", "#3b3f46"

def kotak(ax, x, y, w, h, teks, warna=BIRU, fs=9, bold=False):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=warna, ec=TEPI, lw=1.0))
    ax.text(x, y, teks, ha="center", va="center", fontsize=fs, fontweight="bold" if bold else "normal", linespacing=1.35)

def panah(ax, titik, label=None, lpos=None, ls="-"):
    """Garis siku melalui daftar titik; kepala panah di segmen terakhir."""
    xs, ys = zip(*titik)
    ax.plot(xs[:-1], ys[:-1], color=TEPI, lw=1.0, ls=ls, solid_capstyle="round") if len(titik) > 2 else None
    ax.annotate("", xy=titik[-1], xytext=titik[-2], arrowprops=dict(arrowstyle="-|>", color=TEPI, lw=1.0, ls=ls,
                                                                    shrinkA=0, shrinkB=0, mutation_scale=12))
    if label: ax.text(*lpos, label, fontsize=8.5, ha="center", va="center",
                      bbox=dict(fc="white", ec="none", pad=1.5))

def selesai(ax, nama, xlim, ylim):
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off")
    plt.savefig(OUT / f"{nama}.png"); plt.close()

# ---------- 1. alur strategi rotasi ----------
fig, ax = plt.subplots(figsize=(8.8, 6.6))
W, H = 5.2, 0.9
kotak(ax, 5, 9.0, W, H, "Prediksi APY H+1 kelima protokol\n(rata-rata ensemble LSTM)")
kotak(ax, 5, 7.6, W, H, "Kandidat = protokol dengan\nprediksi APY tertinggi")
kotak(ax, 5, 6.0, 6.6, 1.1, "Hari rebalancing (tiap $k$ hari) DAN\nselisih prediksi kandidat − protokol saat ini > δ ?", KUNING, fs=8.6)
kotak(ax, 2.0, 3.9, 4.6, 1.2, "PINDAH\nwithdraw seluruh saldo →\ndeposit ke kandidat (gas 2 transaksi)", HIJAU, fs=8.5)
kotak(ax, 8.0, 3.9, 4.6, 1.2, "BERTAHAN\nsaldo tetap di protokol saat ini\n(tanpa biaya)", BIRU, fs=8.5)
kotak(ax, 5, 1.9, W, H, "Akrual imbal hasil harian\nsaldo × (1 + APY riil / 100)$^{1/365}$")
panah(ax, [(5, 8.55), (5, 8.05)])
panah(ax, [(5, 7.15), (5, 6.55)])
# percabangan dari tepi bawah kotak keputusan
ax.plot([5, 5], [5.45, 5.05], color=TEPI, lw=1.0)
ax.plot([2.0, 8.0], [5.05, 5.05], color=TEPI, lw=1.0, solid_capstyle="butt")
panah(ax, [(2.0, 5.05), (2.0, 4.5)]); ax.text(1.8, 4.78, "ya", fontsize=8.5, ha="right", va="center")
panah(ax, [(8.0, 5.05), (8.0, 4.5)]); ax.text(8.2, 4.78, "tidak", fontsize=8.5, ha="left", va="center")
# penggabungan ke akrual
ax.plot([2.0, 2.0, 8.0, 8.0], [3.3, 2.75, 2.75, 3.3], color=TEPI, lw=1.0)
panah(ax, [(5, 2.75), (5, 2.35)])
panah(ax, [(7.6, 1.9), (10.9, 1.9), (10.9, 9.0), (7.6, 9.0)], ls="--")
ax.text(11.05, 5.45, "hari berikutnya", fontsize=8.5, rotation=90, ha="left", va="center")
selesai(ax, "alur_strategi_rotasi", (-0.6, 11.7), (1.3, 9.6))

# ---------- 2. diagram alir penelitian ----------
fig, ax = plt.subplots(figsize=(10, 4.9))
t1 = ["Pengumpulan data\n(DefiLlama API →\narsip lokal)", "Prapemrosesan\n(kalender harian,\ninterpolasi, capping)",
      "Rekayasa fitur\n(lag, MA, volatilitas,\nTVL, makro ETH)", "Pembagian data\nkronologis\n(latih / validasi / uji)",
      "Pelatihan LSTM\n(grid search +\nensemble 3 seed)"]
t2 = ["Evaluasi prediksi\n(MAPE, RMSE, MAE\nvs baseline naif)", "Pemilihan parameter\nstrategi di validasi\n(ambang δ, frekuensi k)",
      "Backtesting rotasi\nvs stake-and-hold\n(akrual & biaya riil)", "Analisis hasil\n(ROI, Sharpe, MDD,\nsensitivitas)"]
bw, bh, gap = 2.0, 1.25, 0.45
def baris(teks, y, warna):
    xs = [1.1 + i * (bw + gap) for i in range(len(teks))]
    for x, t in zip(xs, teks): kotak(ax, x, y, bw, bh, t, warna, fs=8.3)
    for a, b in zip(xs, xs[1:]): panah(ax, [(a + bw / 2, y), (b - bw / 2, y)])
    return xs
ax.text(0.1, 4.05, "Tahap 1 — Pengembangan model prediksi", fontsize=9.5, fontweight="bold", va="bottom")
xs1 = baris(t1, 3.2, BIRU)
ax.text(0.1, 1.35, "Tahap 2 — Pengujian strategi", fontsize=9.5, fontweight="bold", va="bottom")
xs2 = baris(t2, 0.5, KUNING)
xl = xs2[0] - bw / 2 - 0.35
panah(ax, [(xs1[-1], 3.2 - bh / 2), (xs1[-1], 2.1), (xl, 2.1), (xl, 0.5), (xs2[0] - bw / 2, 0.5)])
selesai(ax, "diagram_alir_penelitian", (-0.5, 12.4), (-0.3, 4.5))

# ---------- 3. pembagian data ----------
fig, ax = plt.subplots(figsize=(9.5, 2.6))
seg = [("Data latih", "2023-09-15", "2025-07-31", "#cfe0fb"), ("Data validasi", "2025-08-01", "2025-12-31", "#c9ecd3"),
       ("Data uji", "2026-01-01", "2026-07-03", "#fbe0c0")]
for nama, a, b, w in seg:
    a, b = pd.Timestamp(a), pd.Timestamp(b)
    ax.axvspan(a, b, 0.42, 0.82, fc=w, ec=TEPI, lw=1.0)
    ax.text(a + (b - a) / 2, 0.62, f"{nama}\n{(b - a).days + 1} hari", ha="center", va="center", fontsize=9,
            fontweight="bold", transform=ax.get_xaxis_transform())
    ax.text(a + (b - a) / 2, 0.30 if nama != "Data validasi" else 0.16, f"{a:%d %b %Y} – {b:%d %b %Y}",
            ha="center", va="center", fontsize=8, transform=ax.get_xaxis_transform())
ax.text(pd.Timestamp("2023-09-15"), 0.95, "awal data berbeda per protokol (terlama: Moonwell, 15 Sep 2023);\n"
        "validasi & uji identik untuk kelima protokol", fontsize=7.5, va="top", color="#52514e",
        transform=ax.get_xaxis_transform())
ax.set_xlim(pd.Timestamp("2023-08-01"), pd.Timestamp("2026-08-15")); ax.set_ylim(0, 1)
ax.set_yticks([]); ax.grid(False); [s.set_visible(False) for k, s in ax.spines.items() if k != "bottom"]
ax.xaxis.set_major_locator(mpl.dates.MonthLocator(bymonth=[1, 7])); ax.xaxis.set_major_formatter(mpl.dates.DateFormatter("%b %Y"))
plt.savefig(OUT / "pembagian_data.png"); plt.close()
print("ok diagram x3")
