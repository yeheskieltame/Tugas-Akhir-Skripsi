#!/usr/bin/env python3
"""Gambar ulang diagram skematik skripsi (bukan hasil data) dengan matplotlib, 200 dpi.
Jalankan: python3 make_diagrams.py  -> figures/alur_strategi_rotasi.png, diagram_alir_penelitian.png, pembagian_data.png,
   skema_lending_pool.png, sel_lstm.png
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

def panah(ax, titik, label=None, lpos=None, ls="-", ms=12):
    """Garis siku melalui daftar titik; kepala panah di segmen terakhir."""
    xs, ys = zip(*titik)
    ax.plot(xs[:-1], ys[:-1], color=TEPI, lw=1.0, ls=ls, solid_capstyle="round") if len(titik) > 2 else None
    ax.annotate("", xy=titik[-1], xytext=titik[-2], arrowprops=dict(arrowstyle="-|>", color=TEPI, lw=1.0, ls=ls,
                                                                    shrinkA=0, shrinkB=0, mutation_scale=ms))
    if label: ax.text(*lpos, label, fontsize=8.5, ha="center", va="center",
                      bbox=dict(fc="white", ec="none", pad=1.5))

from matplotlib.patches import Polygon, Ellipse, Rectangle, Circle

CEK = []   # (teks, batas kiri, batas kanan, bawah, atas) area yang tersedia di dalam simbol

def cek_muat(fig, ax, nama):
    """Pastikan tiap teks berada di dalam simbolnya (koordinat data); gagal keras bila meluap."""
    fig.canvas.draw(); inv = ax.transData.inverted()
    for t, x0, x1, y0, y1, *jg in CEK:
        (a0, b0), (a1, b1) = inv.transform(t.get_window_extent())
        if jg:                                       # jajaran genjang: sisi miring pada tinggi sudut teks
            xc, yc, w, h, sl = jg
            x0 = xc - w / 2 + sl * (b1 - yc) / (h / 2) + 0.03; x1 = xc + w / 2 - sl * (yc - b0) / (h / 2) - 0.03
        assert a0 >= x0 and a1 <= x1 and b0 >= y0 and b1 <= y1, (nama, t.get_text()[:40], round(a0 - x0, 3), round(x1 - a1, 3), round(b0 - y0, 3), round(y1 - b1, 3))
    CEK.clear()

def bentuk(ax, jenis, x, y, w, h, teks, warna=BIRU, fs=8.6, k=1.0, ls=1.3):
    """Simbol flowchart baku: terminator, proses, proses-berulang (predefined), data (jajaran genjang),
    penyimpanan (silinder), keputusan (belah ketupat)."""
    kw = dict(fc=warna, ec=TEPI, lw=1.0)
    if jenis == "terminator":
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={h / 2}", **kw))
    elif jenis == "proses":
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, **kw))
    elif jenis == "predefined":
        ax.add_patch(Rectangle((x - w / 2, y - h / 2), w, h, **kw))
        for dx in (0.16 * k, w - 0.16 * k): ax.plot([x - w / 2 + dx] * 2, [y - h / 2, y + h / 2], color=TEPI, lw=1.0)
    elif jenis == "data":
        s_ = 0.28 * k
        ax.add_patch(Polygon([(x - w / 2 + s_, y + h / 2), (x + w / 2 + s_, y + h / 2), (x + w / 2 - s_, y - h / 2),
                              (x - w / 2 - s_, y - h / 2)], closed=True, **kw))
    elif jenis == "penyimpanan":
        e = 0.22 * k
        ax.add_patch(Rectangle((x - w / 2, y - h / 2 + e / 2), w, h - e, fc=warna, ec="none"))
        ax.plot([x - w / 2] * 2, [y - h / 2 + e / 2, y + h / 2 - e / 2], color=TEPI, lw=1.0)
        ax.plot([x + w / 2] * 2, [y - h / 2 + e / 2, y + h / 2 - e / 2], color=TEPI, lw=1.0)
        ax.add_patch(Ellipse((x, y - h / 2 + e / 2), w, e, **kw))
        ax.add_patch(Rectangle((x - w / 2 + 0.01, y - h / 2 + e / 2), w - 0.02, 0.02, fc=warna, ec="none"))
        ax.add_patch(Ellipse((x, y + h / 2 - e / 2), w, e, **kw))
        y += e / 8
    elif jenis == "keputusan":
        ax.add_patch(Polygon([(x, y + h / 2), (x + w / 2, y), (x, y - h / 2), (x - w / 2, y)], closed=True, **kw))
    t = ax.text(x, y, teks, ha="center", va="center", fontsize=fs, linespacing=ls)
    m = {"predefined": 0.16 * k + 0.03, "keputusan": 0}.get(jenis, 0.03)   # tepi dalam yang aman
    if jenis == "keputusan": CEK.append((t, x - w / 2, x + w / 2, y - h / 2, y + h / 2))    # belah ketupat: cek kasar di bawah
    elif jenis == "data" and teks: CEK.append((t, 0, 0, y - h / 2 + 0.02, y + h / 2 - 0.02, x, y, w, h, 0.28 * k))
    elif teks: CEK.append((t, x - w / 2 + m, x + w / 2 - m, y - h / 2 + 0.02, y + h / 2 - 0.02))
    return t

def skala_inci(fig, ax, xlim, ylim):
    """Ukuran gambar = rentang sumbu, sehingga 1 satuan data = 1 inci cetak; batas dipasang sebelum cek muat."""
    fig.set_size_inches(xlim[1] - xlim[0], ylim[1] - ylim[0])
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); fig.canvas.draw()
    sk = ax.get_window_extent().width / fig.dpi / (xlim[1] - xlim[0]); assert abs(sk - 1) < 0.01, sk

def selesai(ax, nama, xlim, ylim, dpi=None, pad=None):
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off")
    plt.savefig(OUT / f"{nama}.png", **({"dpi": dpi} if dpi else {}), **({"pad_inches": pad} if pad is not None else {})); plt.close()

# ---------- 1. alur strategi rotasi (satuan sumbu = inci cetak; huruf 9 pt) ----------
F1, K = 9, 0.45
lh = lambda n: 0.155 * n + 0.18                    # tinggi kotak untuk n baris teks
fig = plt.figure(figsize=(5.3, 4.95)); ax = fig.add_axes([0, 0, 1, 1])
CX, WB = 2.35, 3.05                                # sumbu tengah, lebar kotak utama
XL, XR, WC = CX - 1.25, CX + 1.25, 2.0             # kotak cabang ya / tidak
bentuk(ax, "proses", CX, 4.75, WB, lh(2), "Prediksi APY H+1 kelima protokol\n(rata-rata $\\mathit{ensemble}$ LSTM)", fs=F1, k=K, ls=1.25)
bentuk(ax, "proses", CX, 4.05, WB, lh(2), "Kandidat = protokol dengan\nprediksi APY tertinggi", fs=F1, k=K, ls=1.25)
DW, DH, DY = 4.3, 1.2, 3.0
t = bentuk(ax, "keputusan", CX, DY, DW, DH, "Hari $\\mathit{rebalancing}$ (tiap $k$ hari) DAN\nselisih prediksi kandidat −\nprotokol saat ini > $\\delta$ ?", KUNING, fs=F1, k=K, ls=1.25)
CEK.pop()                                          # belah ketupat dicek terpisah: tiap baris harus di dalam sisi miring
bentuk(ax, "proses", XL, 1.62, WC, lh(4), "PINDAH\ntarik seluruh saldo →\nsetor ke kandidat\n($\\mathit{gas}$ 2 transaksi)", HIJAU, fs=F1, k=K, ls=1.25)
bentuk(ax, "proses", XR, 1.62, WC, lh(4), "BERTAHAN\nsaldo tetap di\nprotokol saat ini\n(tanpa biaya)", BIRU, fs=F1, k=K, ls=1.25)
bentuk(ax, "proses", CX, 0.55, WB, lh(2), "Akrual imbal hasil harian\nsaldo × (1 + APY efektif / 100)$^{1/365}$", fs=F1, k=K, ls=1.25)
panah(ax, [(CX, 4.75 - lh(2) / 2), (CX, 4.05 + lh(2) / 2)], ms=9)
panah(ax, [(CX, 4.05 - lh(2) / 2), (CX, DY + DH / 2)], ms=9)
YB = 2.28                                          # percabangan dari sudut bawah belah ketupat
ax.plot([CX, CX], [DY - DH / 2, YB], color=TEPI, lw=1.0)
ax.plot([XL, XR], [YB, YB], color=TEPI, lw=1.0, solid_capstyle="butt")
panah(ax, [(XL, YB), (XL, 1.62 + lh(4) / 2)], ms=9); ax.text(XL - 0.07, 2.15, "ya", fontsize=F1, ha="right", va="center")
panah(ax, [(XR, YB), (XR, 1.62 + lh(4) / 2)], ms=9); ax.text(XR + 0.07, 2.15, "tidak", fontsize=F1, ha="left", va="center")
YM = 1.05                                          # penggabungan ke akrual
ax.plot([XL, XL, XR, XR], [1.62 - lh(4) / 2, YM, YM, 1.62 - lh(4) / 2], color=TEPI, lw=1.0)
panah(ax, [(CX, YM), (CX, 0.55 + lh(2) / 2)], ms=9)
panah(ax, [(CX + WB / 2, 0.55), (4.95, 0.55), (4.95, 4.75), (CX + WB / 2, 4.75)], ls="--", ms=9)
ax.text(5.03, 2.65, "hari berikutnya", fontsize=F1, rotation=90, ha="left", va="center")
skala_inci(fig, ax, (-0.04, 5.2), (0.24, 5.07)); cek_muat(fig, ax, "alur_strategi_rotasi")
inv = ax.transData.inverted()   # belah ketupat: sudut kotak teks harus di dalam |dx|/(w/2)+|dy|/(h/2) <= 1
(a0, b0), (a1, b1) = inv.transform(t.get_window_extent())
for xx, yy in [(a0, b0 + 0.155), (a1, b0 + 0.155), (a0, b1 - 0.155), (a1, b1 - 0.155)]:   # baris atas/bawah (bukan tepi bbox)
    assert abs(xx - CX) / (DW / 2) + abs(yy - DY) / (DH / 2) <= 1, ("keputusan meluap", xx, yy)
selesai(ax, "alur_strategi_rotasi", (-0.04, 5.2), (0.24, 5.07), dpi=300, pad=0.04)

# ---------- 2. diagram alir penelitian (flowchart, simbol baku; satuan = inci cetak; huruf 8,8 pt) ----------
F2, K = 8.8, 0.45
LH, PAD, GAP = 0.152, 0.17, 0.2                    # tinggi baris, ruang tepi, jarak antarsimbol (inci)
W2, X1, X2, WT = 2.25, 1.27, 4.15, 1.3             # lebar simbol, sumbu kolom kiri/kanan, lebar terminator
fig = plt.figure(figsize=(5.55, 7.35)); ax = fig.add_axes([0, 0, 1, 1])
kiri = [("terminator", "Mulai"),
        ("data", "Data harian 5 $\\mathit{pool}$ USDC Base:\nAPY, TVL (DefiLlama API),\nbiaya transaksi\n(Dune Analytics)"),
        ("penyimpanan", "Arsip lokal JSON/CSV\n(diunduh sekali)"),
        ("proses", "Prapemrosesan: kalender harian,\ninterpolasi ≤ 7 hari,\n$\\mathit{winsorizing}$ p99,5"),
        ("proses", "$\\mathit{Feature\\ engineering}$\n(10 fitur) dan target delta\nAPY hari berikutnya"),
        ("proses", "Pembagian data kronologis\n(latih / validasi / uji)\ndan standardisasi"),
        ("predefined", "$\\mathit{Grid\\ search}$ 8 konfigurasi\ndan pelatihan LSTM per\nprotokol ($\\mathit{ensemble}$ tiga $\\mathit{seed}$)")]
kanan = [("proses", "Evaluasi prediksi periode uji:\nMAPE, RMSE, MAE, akurasi\nterhadap $\\mathit{naive\\ forecast}$"),
         ("proses", "Pemilihan ambang $\\delta$ dan\ninterval $k$ pada simulasi\nvalidasi (122 hari),\nlalu dikunci"),
         ("proses", "$\\mathit{Backtesting}$ 9 strategi pada\nperiode uji 183 hari dengan\nakrual dan biaya riil"),
         ("proses", "Analisis sensitivitas:\nskenario biaya, modal,\nefisiensi $\\mathit{harvest}$"),
         ("data", "Hasil: akurasi, ROI,\n$\\mathit{Sharpe\\ ratio}$,\n$\\mathit{maximum\\ drawdown}$,\njumlah perpindahan"),
         ("terminator", "Selesai")]
def tinggi(j, t):
    if j == "terminator": return 0.3
    return LH * (t.count("\n") + 1) + PAD + (0.12 if j == "penyimpanan" else 0) + (0.04 if j == "data" else 0)
def kolom(items, x, y0):
    pos, y = [], y0
    for j, t in items:
        h = tinggi(j, t)
        bentuk(ax, j, x, y - h / 2, WT if j == "terminator" else W2 + (0.1 if j == "data" else 0), h, t, BIRU if x == X1 else KUNING, fs=F2, k=K, ls=1.25)
        pos.append((y, y - h)); y -= h + GAP
    for (t1, b1), (t2, b2) in zip(pos, pos[1:]): panah(ax, [(x, b1), (x, t2)], ms=9)
    return pos
YT = 7.0
p1, p2 = kolom(kiri, X1, YT), kolom(kanan, X2, YT)
ax.text(X1, YT + 0.12, "Tahap 1\nPengembangan model prediksi", fontsize=9, fontweight="bold", ha="center", va="bottom", linespacing=1.2)
ax.text(X2, YT + 0.12, "Tahap 2\nPengujian strategi", fontsize=9, fontweight="bold", ha="center", va="bottom", linespacing=1.2)
RK = 0.13
def konektor(x, y):
    ax.add_patch(Circle((x, y), RK, fc="white", ec=TEPI, lw=1.0)); ax.text(x, y, "A", ha="center", va="center", fontsize=8.8, fontweight="bold")
yk = p1[-1][1] - GAP - RK; panah(ax, [(X1, p1[-1][1]), (X1, yk + RK)], ms=9); konektor(X1, yk)     # ke Tahap 2
ya = (p2[0][0] + p2[0][1]) / 2; xa = X2 - W2 / 2 - 0.3                                            # masuk ke kotak pertama kolom kanan
konektor(xa, ya); panah(ax, [(xa + RK, ya), (X2 - W2 / 2, ya)], ms=9)
# legenda simbol (di bawah kolom kanan)
ly = p2[-1][1] - 0.3
ax.text(X2 - W2 / 2, ly, "Keterangan simbol:", fontsize=8.5, fontweight="bold", va="center")
for j, t in [("terminator", "mulai / selesai"), ("data", "data masukan / keluaran"), ("penyimpanan", "penyimpanan data"),
             ("proses", "proses"), ("predefined", "proses berulang per protokol"), ("konektor", "penghubung antarkolom")]:
    ly -= 0.27; xs = X2 - W2 / 2 + 0.22
    if j == "konektor": konektor(xs, ly)
    else: bentuk(ax, j, xs, ly, 0.4, 0.18, "", "#f4f4f2", k=K)
    ax.text(xs + 0.35, ly, t, fontsize=8.5, va="center")
BX, BY = (-0.06, 5.47), (min(ly - 0.2, yk - RK - 0.1), YT + 0.55)
skala_inci(fig, ax, BX, BY); cek_muat(fig, ax, "diagram_alir_penelitian")
selesai(ax, "diagram_alir_penelitian", BX, BY, dpi=300, pad=0.04)

# ---------- 3. pembagian data ----------
# Batas mengikuti CONFIG notebook 02: val_start 2025-08-01, test_start 2026-01-01. Target = APY H+1, sehingga
# 184 hari data uji (1 Jan-3 Jul 2026) menghasilkan 183 hari prediksi (2 Jan-3 Jul 2026); simulasi strategi
# validasi memakai 122 hari (2 Sep 2025-1 Jan 2026) ketika prediksi kelima pool dan biaya riil tersedia.
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
tgl = lambda t: f"{t.day} {BULAN[t.month - 1]} {t.year}"
fig, ax = plt.subplots(figsize=(6.3, 2.6))
seg = [("Data latih", "2023-09-15", "2025-07-31", "#cfe0fb", "686 hari", "15 Sep 2023 – 31 Jul 2025", 0.36),
       ("Data\nvalidasi", "2025-08-01", "2025-12-31", "#c9ecd3", "153 hari",
        "1 Agu 2025 – 31 Des 2025\n(simulasi strategi 122 hari)", 0.17),
       ("Data uji", "2026-01-01", "2026-07-03", "#fbe0c0", "183 hari", "mulai 1 Jan 2026;\nprediksi 2 Jan – 3 Jul 2026", 0.36)]
for nama, a, b, w, hari, teks, y in seg:
    a, b = pd.Timestamp(a), pd.Timestamp(b); m = a + (b - a) / 2
    ax.axvspan(a, b, 0.40, 0.80, fc=w, ec=TEPI, lw=1.0)
    ax.text(m, 0.60, f"{nama}\n{hari}", ha="center", va="center", fontsize=9, linespacing=1.2,
            fontweight="bold", transform=ax.get_xaxis_transform())
    ax.text(m, y, teks, ha="center", va="top", fontsize=9, linespacing=1.25, transform=ax.get_xaxis_transform())
ax.text(pd.Timestamp("2023-09-15"), 0.99, "awal data berbeda per protokol (terlama: Moonwell, 15 Sep 2023);\n"
        "validasi & uji identik untuk kelima protokol", fontsize=8.5, va="top", color="#52514e",
        transform=ax.get_xaxis_transform())
ax.set_xlim(pd.Timestamp("2023-08-01"), pd.Timestamp("2026-08-15")); ax.set_ylim(0, 1)
ax.set_yticks([]); ax.grid(False); [s.set_visible(False) for k, s in ax.spines.items() if k != "bottom"]
ax.xaxis.set_major_locator(mpl.dates.MonthLocator(bymonth=[1, 7]))
ax.xaxis.set_major_formatter(mpl.ticker.FuncFormatter(
    lambda v, _: f"{BULAN[mpl.dates.num2date(v).month - 1]} {mpl.dates.num2date(v).year}"))
ax.tick_params(axis="x", labelsize=9)
plt.savefig(OUT / "pembagian_data.png"); plt.close()

# ---------- 3b. skema lending pool (Gambar 2.1); satuan sumbu = inci pada ukuran asli ----------
fig = plt.figure(figsize=(6.5, 2.6)); ax = fig.add_axes([0, 0, 1, 1])
YC = 1.6                                             # garis tengah horizontal ketiga kotak
kot = {"lender": (0.65, 1.3, 1.15, HIJAU, "Penyedia\ndana\n($\\mathit{lender}$)"),
       "pool":   (3.25, 1.6, 1.5, BIRU, "$\\mathit{Lending\\ pool}$\n($\\mathit{smart\\ contract}$)\n\nlikuiditas\nUSDC"),
       "borrow": (5.85, 1.3, 1.15, KUNING, "Peminjam\n($\\mathit{borrower}$)")}
for cx, w, h, warna, teks in kot.values():
    ax.add_patch(FancyBboxPatch((cx - w / 2, YC - h / 2), w, h, boxstyle="round,pad=0,rounding_size=0.14",
                                fc=warna, ec=TEPI, lw=1.0))
    ax.text(cx, YC, teks, ha="center", va="center", fontsize=10.5, linespacing=1.35)
tepi = lambda k, sisi: kot[k][0] + sisi * kot[k][1] / 2   # tepi kiri (-1) / kanan (+1) kotak
DY = 0.2                                             # jarak panah dari garis tengah
for ki, ka, atas, bawah in [("lender", "pool", "setoran\nUSDC", "pokok +\nbunga"),
                            ("pool", "borrow", "pinjaman\n(beragunan)", "bunga\npinjaman")]:
    x0, x1 = tepi(ki, +1), tepi(ka, -1); xm = (x0 + x1) / 2
    panah(ax, [(x0, YC + DY), (x1, YC + DY)])          # aliran ke kanan, dari tepi ke tepi kotak
    panah(ax, [(x1, YC - DY), (x0, YC - DY)])          # aliran balik ke kiri
    ax.text(xm, YC + DY + 0.07, atas, ha="center", va="bottom", fontsize=10, linespacing=1.2)
    ax.text(xm, YC - DY - 0.07, bawah, ha="center", va="top", fontsize=10, linespacing=1.2)
ax.text(3.25, 0.3, "$\\mathit{utilization\\ rate}$ = dana dipinjam / total dana\n"
        "→ menentukan suku bunga pinjaman dan simpanan", ha="center", va="center", fontsize=10, linespacing=1.4, color="#3b3f46")
selesai(ax, "skema_lending_pool", (0, 6.5), (0, 2.6))

# ---------- 4. sel LSTM (notasi Bab II: f, i, g, o; c = status sel, h = status tersembunyi) ----------
# Satuan sumbu = inci pada ukuran cetak (gambar dipasang 85% x 14 cm = 4,7 in), jadi ukuran huruf di sini
# kurang lebih sama dengan ukuran huruf di naskah (~9,5-10,5 pt).
fig = plt.figure(figsize=(4.93, 3.1)); ax = fig.add_axes([0, 0, 1, 1])
ax.add_patch(FancyBboxPatch((0.5, 0.47), 4.02, 2.27, boxstyle="round,pad=0,rounding_size=0.1", fc="#f7f7f5", ec=TEPI, lw=0.9))
YC, YG, YX, R = 2.5, 0.95, 0.3, 0.12           # jalur status sel, baris gerbang, jalur masukan, jari-jari operator
GW, GH = 0.92, 0.72                             # ukuran kotak gerbang
def op(x, y, t):
    ax.add_patch(Circle((x, y), R, fc="white", ec=TEPI, lw=0.9, zorder=3)); ax.text(x, y, t, ha="center", va="center", fontsize=12, zorder=4)
def garis(titik):
    xs, ys = zip(*titik); ax.plot(xs, ys, color=TEPI, lw=0.9, solid_capstyle="butt")
def panah_(titik):
    if len(titik) > 2: garis(titik[:-1])
    ax.annotate("", xy=titik[-1], xytext=titik[-2], arrowprops=dict(arrowstyle="-|>", color=TEPI, lw=0.9,
                                                                    shrinkA=0, shrinkB=0, mutation_scale=9))
gx = {"f": 1.04, "i": 2.02, "g": 3.0, "o": 3.98}
for k, (nm, fn, w) in {"f": ("$\\mathit{forget}$\n$\\mathit{gate}$", "$f_t = \\sigma(\\cdot)$", "#fdf1dc"), "i": ("$\\mathit{input}$\n$\\mathit{gate}$", "$i_t = \\sigma(\\cdot)$", "#e3f3e7"),
                       "g": ("$\\mathit{cell\\ input}$", "$g_t = \\tanh(\\cdot)$", "#e7eefb"), "o": ("$\\mathit{output}$\n$\\mathit{gate}$", "$o_t = \\sigma(\\cdot)$", "#fdf1dc")}.items():
    ax.add_patch(FancyBboxPatch((gx[k] - GW / 2, YG - GH / 2), GW, GH, boxstyle="round,pad=0,rounding_size=0.06", fc=w, ec=TEPI, lw=0.9))
    ax.text(gx[k], YG + 0.13, nm, ha="center", va="center", fontsize=10.3, linespacing=1.15)
    ax.text(gx[k], YG - 0.22, fn, ha="center", va="center", fontsize=10.6)
    panah_([(gx[k], YX), (gx[k], YG - GH / 2)])
# jalur masukan [h_{t-1}, x_t] di bawah sel; label di bawah garis pada titik masuk
garis([(0.0, YX), (gx["o"], YX)]); ax.text(0.02, YX - 0.07, "$[h_{t-1},\\, x_t]$", fontsize=11, ha="left", va="top")
# jalur status sel c_{t-1} -> x -> + -> c_t
XF, XP, XT, XE = gx["f"], (gx["i"] + gx["g"]) / 2, gx["o"], 4.88
panah_([(0.0, YC), (XF - R, YC)]); ax.text(0.02, YC + 0.06, "$c_{t-1}$", fontsize=11, ha="left", va="bottom")
panah_([(XF + R, YC), (XP - R, YC)]); panah_([(XP + R, YC), (XE, YC)]); ax.text(XE, YC + 0.06, "$c_t$", fontsize=11, ha="right", va="bottom")
op(XF, YC, "×"); op(XP, YC, "+")
panah_([(XF, YG + GH / 2), (XF, YC - R)])                                  # f_t ⊙ c_{t-1}
XI, YI = XP, 1.75; op(XI, YI, "×")                                         # i_t ⊙ g_t
panah_([(gx["i"], YG + GH / 2), (gx["i"], YI), (XI - R, YI)])
panah_([(gx["g"], YG + GH / 2), (gx["g"], YI), (XI + R, YI)])
panah_([(XI, YI + R), (XP, YC - R)])
# h_t = o_t ⊙ tanh(c_t): kolom keluaran tepat di atas gerbang keluaran
ax.plot([XT], [YC], "o", color=TEPI, ms=3, zorder=5)
YO, YH = 1.62, 2.08; op(XT, YO, "×")
ax.add_patch(FancyBboxPatch((XT - 0.25, YH - 0.12), 0.5, 0.24, boxstyle="round,pad=0,rounding_size=0.05", fc="white", ec=TEPI, lw=0.9, zorder=3))
ax.text(XT, YH, "tanh", ha="center", va="center", fontsize=10.3, zorder=4)
panah_([(XT, YC), (XT, YH + 0.12)]); panah_([(XT, YH - 0.12), (XT, YO + R)])
panah_([(XT, YG + GH / 2), (XT, YO - R)])
panah_([(XT + R, YO), (XE, YO)]); ax.text(XE, YO + 0.06, "$h_t$", fontsize=11, ha="right", va="bottom")
ax.text(2.44, -0.14, "× : perkalian per elemen (⊙)    + : penjumlahan    σ : sigmoid", fontsize=10.3, ha="center", va="center", color="#52514e")
selesai(ax, "sel_lstm", (-0.03, 4.9), (-0.3, 2.8), dpi=420, pad=0.02)
print("ok diagram x5")
