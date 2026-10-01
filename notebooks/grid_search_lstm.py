"""Pencarian kisi (grid search) 8 konfigurasi LSTM per protokol, dipilih dari MAPE VALIDASI.

Mereproduksi dan menyimpan seleksi hyperparameter yang dipakai sebagai override di notebook 02:
memakai fungsi data, fitur, dan model yang sama persis (sel kode notebook 02 dieksekusi apa adanya).
Kriteria seleksi = MAPE validasi SATU model per konfigurasi (seed 42); konfigurasi terpilih kemudian dilatih
ulang sebagai ensemble 3 seed di notebook 02. Mode ini mereproduksi persis kelima override notebook 02
-> models/grid_search.csv. Opsi --ensemble menilai tiap konfigurasi dengan ensemble 3 seed sebagai
pemeriksaan kepekaan -> models/grid_search_ensemble3.csv (pemenangnya berbeda untuk Aave V3, Morpho, Fluid).
Periode uji tidak disentuh sama sekali.

Jalankan dari folder notebooks:  ../.venv/bin/python grid_search_lstm.py [--ensemble]
"""
import json
import sys
import time

import numpy as np
import pandas as pd

nb = json.load(open("02_lstm_model.ipynb"))
g = {}
for c in nb["cells"]:
    if c["cell_type"] != "code":
        continue
    src = "".join(c["source"])
    if "def bangun_model" in src:  # cukup sampai definisi model; pelatihan final tidak dijalankan
        exec(compile(src.split("bangun_model(data[")[0], "nb02", "exec"), g)
        break
    exec(compile("\n".join(l for l in src.splitlines() if not l.lstrip().startswith("%")), "nb02", "exec"), g)

keras, CONFIG, POOLS, fitur, bangun_model = g["keras"], g["CONFIG"], g["POOLS"], g["fitur"], g["bangun_model"]
ENSEMBLE = "--ensemble" in sys.argv
GRID = [  # (unit, dropout, recurrent dropout, jendela) sesuai Tabel 3.3 skripsi
    (64, 0.1, 0.0, 30), (64, 0.3, 0.1, 30), (32, 0.1, 0.0, 30), (32, 0.3, 0.1, 30),
    (16, 0.3, 0.1, 30), (64, 0.1, 0.0, 14), (32, 0.3, 0.1, 14), (16, 0.3, 0.1, 14),
]

baris = []
for n in POOLS:
    for no, (u, do, rdo, L) in enumerate(GRID, 1):
        t0 = time.time()
        g["CONFIG"]["override"][n] = {"lstm_units": [u], "dropout": do, "recurrent_dropout": rdo, "lookback": L}
        d = g["siapkan"](n)
        cfg = {**CONFIG, **CONFIG["override"][n]}
        preds, epochs, vloss = [], [], []
        for seed in (CONFIG["seeds"] if ENSEMBLE else [42]):
            keras.utils.set_random_seed(seed)
            m = bangun_model(d["X_tr"].shape[-1], cfg)
            h = m.fit(d["X_tr"], d["y_tr"], validation_data=(d["X_va"], d["y_va"]),
                      epochs=CONFIG["epochs"], batch_size=CONFIG["batch_size"], verbose=0,
                      callbacks=[keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5,
                                     patience=CONFIG["lr_patience"], min_lr=1e-5),
                                 keras.callbacks.EarlyStopping(monitor="val_loss",
                                     patience=CONFIG["patience"], restore_best_weights=True)])
            preds.append(m.predict(d["X_va"], verbose=0))
            epochs.append(len(h.history["loss"])); vloss.append(min(h.history["val_loss"]))
        dasar = fitur[n]["apy"].loc[d["tgl_va"]].to_numpy()
        yp = dasar + d["sy"].inverse_transform(np.mean(preds, axis=0))[:, 0]
        yt = dasar + d["sy"].inverse_transform(d["y_va"].reshape(-1, 1))[:, 0]
        mape = float(np.mean(np.abs((yt - yp) / yt)) * 100)
        baris.append({"protokol": n, "konfigurasi": no, "unit": u, "dropout": do, "recurrent_dropout": rdo,
                      "jendela": L, "epoch_berhenti_seed42": epochs[0], "val_loss_terbaik_seed42": round(vloss[0], 4),
                      "val_MAPE_%": round(mape, 3)})
        print(f"{n:12} cfg{no} u={u:2} do={do} rdo={rdo} L={L:2}  val MAPE {mape:7.3f}%  ({time.time()-t0:.0f}s)", flush=True)

hasil = pd.DataFrame(baris)
hasil["terpilih"] = hasil.groupby("protokol")["val_MAPE_%"].transform("min") == hasil["val_MAPE_%"]
hasil.to_csv("../models/grid_search_ensemble3.csv" if ENSEMBLE else "../models/grid_search.csv", index=False)
print(hasil[hasil["terpilih"]].to_string(index=False))
