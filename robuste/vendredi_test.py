"""v1.14 (demande d'aurele le 23/11/2026) : fermer plus tot le vendredi.
Cause : le 20/11 le PC s'est eteint a 20h10 (Paris), 4 positions sont restees ouvertes le week-end -> -1 084 EUR le lundi.
Test : memes trades que la v1.10/v1.13 sur la derniere annee (03/11/2025 -> 02/11/2026, robuste/limite_duree.py).
Le vendredi, a l'heure limite (heure SERVEUR), tout trade encore ouvert est ferme a l'ouverture de la bougie 15 min ;
aucune entree apres l'heure limite. 100 EUR par trade (R x 100), couts comme limite_duree.py.
Ce test mesure le COUT de la regle ; son benefice (pas de position le week-end si le PC s'eteint) ne se teste pas."""
import os, sys
from datetime import timedelta
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import limite_duree as L
T = L.T.copy()
T["t1"] = T.ferm.map(L.to_srv)

def cut(r, hhmm):
    if r.t0.weekday() != 4:
        return r.R
    lim = r.t0.normalize() + timedelta(hours=hhmm // 100, minutes=hhmm % 100)
    if r.t0 >= lim:
        return 0.0                       # pas d'entree apres l'heure limite
    if r.t1 <= lim or np.isnan(r.entree) or not r.risque > 0:
        return r.R
    b = L.BARS[r.sym]; i0, i1 = b.index.searchsorted(r.t0), b.index.searchsorted(lim)
    if i1 >= len(b): return r.R
    px = b.open.iloc[i1]
    Rc = (r.sens * (px - r.entree) - L.COST[r.sym]) / r.risque
    if r.nom == "Or Initial Balance":
        seg = b.iloc[i0:i1]; lvl = r.entree + r.sens * 0.5 * r.risque
        if len(seg) and ((seg.high.max() >= lvl) if r.sens > 0 else (seg.low.min() <= lvl)):
            Rc = 0.25 + 0.5 * Rc
    return Rc

LIMS = [1900, 2000, 2100, 2200]
for h in LIMS:
    T[f"R_{h}"] = [cut(r, h) for r in T.itertuples()]
cols = ["R"] + [f"R_{h}" for h in LIMS]
T.to_csv(os.path.join(HERE, "vendredi_trades.csv"), index=False)
if __name__ == "__main__":
    V = T[T.t0.dt.weekday == 4]
    print("trades du vendredi :", len(V), "sur", len(T))
    for c in cols:
        x = T[c] * 100; v = V[c] * 100
        touches = int(((V.t1 > V.t0.dt.normalize() + pd.to_timedelta(int(c[2:4]) if c != "R" else 99, unit="h")) ).sum()) if c != "R" else 0
        print(f"{c:7s} annee {x.sum():+8.0f} EUR | vendredis {v.sum():+7.0f} EUR, {int((v>0).sum())} gagnants, {int((v<0).sum())} perdants, {int((v==0).sum())} sans entree")
    print((V.groupby("nom")[cols].sum() * 100).round(0))
    W = (T.groupby("semaine")[cols].sum() * 100).round(0)
    print("semaines gagnantes :", {c: int((W[c] > 0).sum()) for c in cols}, "sur", len(W), "| pire semaine :", W.min().to_dict())
