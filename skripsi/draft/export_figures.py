#!/usr/bin/env python3
"""Ekspor gambar hasil dari output notebook (sudah dieksekusi) ke figures/hasil_*.png.

Sel dikenali dari kata kunci markdown tepat sebelum sel bergambar, bukan nomor sel,
agar tahan terhadap penambahan sel. Jalankan: python3 export_figures.py [dir_notebook]
"""
import base64, json, sys
from pathlib import Path

HERE = Path(__file__).parent
NB = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "../../notebooks"
OUT = HERE / "figures"
PETA = {  # notebook -> {awalan markdown: nama berkas}
    "01_data_analysis.ipynb": {
        "Redam lonjakan APY": "hasil_efek_capping", "Visualisasikan dinamika APY harian": "hasil_apy_harian",
        "Ukur korelasi": "hasil_korelasi_apy", "Analisis inti premis": "hasil_pemenang_harian"},
    "02_lstm_model.ipynb": {
        "Kurva loss latih": "hasil_kurva_loss", "Visualisasikan APY aktual vs prediksi": "hasil_aktual_vs_prediksi",
        "Periksa bias sistematis": "hasil_scatter_prediksi", "Analisis tambahan: confusion matrix arah": "hasil_cm_arah"},
    "03_backtest.ipynb": {
        "Visualisasikan biaya satu perpindahan": "hasil_biaya_harian", "Visualisasikan kisi validasi": "hasil_kisi_validasi", "Gambar eksplorasi ambang": "hasil_ambang_uji",
        "Kurva ekuitas seluruh strategi": "hasil_kurva_ekuitas", "Linimasa alokasi": "hasil_alokasi_harian",
        "Confusion matrix pemilihan protokol": "hasil_cm_pemilihan", "Perbandingan ROI disetahunkan": "hasil_roi_bar",
        "Visualisasikan peran ambang": "hasil_sens_modal"},
}
for nb, peta in PETA.items():
    p = NB / nb
    if not p.exists(): print("lewati (tidak ada):", p); continue
    cells = json.load(open(p))["cells"]; prev = ""; sisa = dict(peta)
    for c in cells:
        if c["cell_type"] == "markdown": prev = "".join(c["source"]).strip(); continue
        png = next((o["data"]["image/png"] for o in c.get("outputs", []) if "image/png" in o.get("data", {})), None)
        if not png: continue
        for kunci, nama in list(sisa.items()):
            if prev.startswith(kunci):
                (OUT / f"{nama}.png").write_bytes(base64.b64decode(png)); print("ok", nama); del sisa[kunci]
    for kunci in sisa: print("TIDAK KETEMU:", nb, kunci)
