"""Barriere des couts pour le scalping (06/11/2026).
Pour chaque marche : spread median 2025-2026 (colonne spread_points de l'export MT5),
amplitude mediane d'une bougie 15 min, et estimation pour 1 min et 5 min (racine du temps)."""
import os, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
MK = ["DE40","US500","USTECH100M","US30","XAUUSD","XAGUSD","EURUSD","GBPUSD","AUDUSD","USDCAD","USDCHF","EURGBP","EURCHF"]
rows = []
for s in MK:
    d = pd.read_csv(os.path.join(H, "..", "data_m15", f"{s}_M15.csv"))
    d["time"] = pd.to_datetime(d.time, format="%Y.%m.%d %H:%M")
    dec = d.close.astype(str).str.split(".").str[1].str.len().max()
    pt = 10.0 ** -dec
    d = d[d.time >= "2025-01-01"]
    sp = d.spread_points * pt
    rg = d.high - d.low
    act = rg > rg.quantile(0.5)   # heures actives
    r15 = rg[act].median(); spm = sp[act].median()
    rows.append(dict(marche=s, spread=spm, bougie15=r15, cout_pct_15=spm / r15 * 100,
                     cout_pct_5=spm / (r15 / np.sqrt(3)) * 100, cout_pct_1=spm / (r15 / np.sqrt(15)) * 100))
T = pd.DataFrame(rows).round(4)
print(T.to_string(index=False))
T.to_csv(os.path.join(H, "couts_spread.csv"), index=False)
