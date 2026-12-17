"""Limite de duree des trades (demande d'aurele le 06/11/2026) sur la v1.10 (v1.09 + Bitcoin/Ethereum par ETF).
Memes entrees que la v1.10 (journal robuste/carnet_1an.json, derniere annee 03/11/2025 -> 02/11/2026).
Si un trade dure plus que la limite, il est ferme a l'ouverture de la bougie 15 min qui suit la limite.
Les trades plus courts que la limite ne changent pas (stop, objectif ou sortie normale avant la limite).
Or Initial Balance : la moitie fermee a +0,5 R reste prise si elle a ete touchee avant la limite.
100 EUR par trade (resultat = R x 100). Couts : spread x 1,2 (DAX, or), 0,02 $ par part (ETF crypto)."""
import os, sys, json
from datetime import timedelta
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from base import load, cost
import fs_strategies as F

PAR, NY = ZoneInfo("Europe/Paris"), ZoneInfo("America/New_York")
def to_srv(ts):
    """heure de Paris -> heure du serveur MT5 (UTC+2, UTC+3 quand New York est a l'heure d'ete)"""
    u = ts.tz_localize(PAR).tz_convert("UTC")
    off = 3 if u.tz_convert(NY).dst() else 2
    return (u + timedelta(hours=off)).tz_localize(None)

C = json.load(open(os.path.join(HERE, "carnet_1an.json")))
T = pd.DataFrame([t for t in C["trades"] if t[0] == "V110"], columns=["id", "nom", "sens", "ouv", "ferm", "eur", "jour"])
T["ouv"], T["ferm"] = pd.to_datetime(T.ouv), pd.to_datetime(T.ferm)
SYM = {"DAX 1re bougie": "DE40", "DAX supertrend 15 min": "DE40", "Or Initial Balance": "XAUUSD", "Or tendance du jour": "XAUUSD",
       "Or cassure de canal 200 bougies": "XAUUSD", "Bitcoin cassure de canal (ETF FBTC)": "FBTC", "Ethereum cassure de canal (ETF ETHE)": "ETHE"}
T["sym"] = T.nom.map(SYM)
T["t0"] = T.ouv.map(to_srv)

# barres 15 min (heure serveur)
BARS = {s: load(s) for s in ["DE40", "XAUUSD"]}
for s in ["FBTC", "ETHE"]:
    d = pd.read_csv(os.path.join(HERE, "..", "crypto", "data", f"{s}_M15.csv"))
    d["time"] = pd.to_datetime(d.time, format="%Y.%m.%d %H:%M"); BARS[s] = d.set_index("time")
COST = {"DE40": cost("DE40"), "XAUUSD": cost("XAUUSD"), "FBTC": 0.02, "ETHE": 0.02}

# entree et risque (en prix) de chaque trade
V = pd.read_pickle(os.path.join(HERE, "v103_trades.pkl"))
vmap = {(r.ligne, pd.Timestamp(r.open_time)): (r.entry, r.risk) for r in V.itertuples()}
dax15 = F.bars("DE40", "15min")
xd = BARS["XAUUSD"]; D = xd.groupby("day").agg(h=("high", "max"), l=("low", "min"), c=("close", "last"))
tr = pd.concat([D.h - D.l, (D.h - D.c.shift()).abs(), (D.l - D.c.shift()).abs()], axis=1).max(axis=1)
atr = tr.copy(); atr.iloc[:14] = np.nan; atr.iloc[14] = tr.iloc[1:15].mean()
for k in range(15, len(tr)): atr.iloc[k] = (atr.iloc[k - 1] * 13 + tr.iloc[k]) / 14
ATR1 = atr.shift()
E = pd.read_csv(os.path.join(HERE, "..", "crypto", "etf_v110_trades.csv"))
E["t"] = pd.to_datetime(E.entree_paris, format="%d/%m/%Y %H:%M")
emap = {(r.etf, r.t): (r.entree, r.sortie, r.eur, 1 if r.sens == "achat" else -1) for r in E.itertuples()}

def bar_open(sym, t):
    b = BARS[sym]; i = b.index.searchsorted(t)
    return (b.index[i], b.open.iloc[i]) if i < len(b) else (None, np.nan)

ent, rsk = [], []
for r in T.itertuples():
    e = k = np.nan
    if r.nom in ("DAX 1re bougie", "Or Initial Balance", "Or tendance du jour"):
        e, k = vmap.get((r.nom, r.t0), (np.nan, np.nan))
        if np.isnan(e):  # heure decalee d'une heure (semaines de changement d'heure)
            for dh in (-1, 1):
                if (r.nom, r.t0 + timedelta(hours=dh)) in vmap: e, k = vmap[(r.nom, r.t0 + timedelta(hours=dh))]
    elif r.nom == "DAX supertrend 15 min":
        i = dax15.index.searchsorted(r.t0)
        if i < len(dax15): e, k = dax15.open.iloc[i], 1.5 * dax15.atr.iloc[i - 1]
    elif r.nom == "Or cassure de canal 200 bougies":
        _, e = bar_open("XAUUSD", r.t0); k = 0.6 * ATR1.get(r.t0.normalize(), np.nan)
    else:
        x = emap.get(("FBTC" if r.sym == "FBTC" else "ETHE", r.ouv))
        if x and x[2] != 0:
            e = x[0]; k = x[3] * (x[1] - x[0]) * 100 / x[2]
    ent.append(e); rsk.append(k)
T["entree"], T["risque"] = ent, rsk
T["R"] = T.eur / 100
T["duree"] = (T.ferm - T.ouv).dt.total_seconds() / 60

def capped(r, cap):
    if r.duree <= cap or np.isnan(r.entree) or not r.risque > 0:
        return r.R
    b = BARS[r.sym]; tc = r.t0 + timedelta(minutes=cap)
    i0, i1 = b.index.searchsorted(r.t0), b.index.searchsorted(tc)
    if i1 >= len(b): return r.R
    px = b.open.iloc[i1]
    Rc = (r.sens * (px - r.entree) - COST[r.sym]) / r.risque
    if r.nom == "Or Initial Balance":
        seg = b.iloc[i0:i1]
        lvl = r.entree + r.sens * 0.5 * r.risque
        if len(seg) and ((seg.high.max() >= lvl) if r.sens > 0 else (seg.low.min() <= lvl)):
            Rc = 0.25 + 0.5 * Rc
    return Rc

CAPS = [30, 60, 120]
for c in CAPS:
    T[f"R_{c}"] = [capped(r, c) for r in T.itertuples()]
T["semaine"] = T.jour
T.to_csv(os.path.join(HERE, "limite_duree_trades.csv"), index=False)

if __name__ == "__main__":
    print("trades sans entree/risque retrouves :", int(T.entree.isna().sum() + (~(T.risque > 0)).sum()), "sur", len(T))
    cols = ["R"] + [f"R_{c}" for c in CAPS]
    print("\n== total a 100 EUR par trade")
    for c in cols:
        x = T[c] * 100
        print(f"{c:6s} total {x.sum():+8.0f}  gagnants {(x > 0).sum()}  perdants {(x < 0).sum()}  moy {x.mean():+.1f}")
    print("\n== par ligne")
    print((T.groupby("nom")[cols].sum() * 100).round(0))
    print("\n== touches par la limite :", {c: int((T.duree > c).sum()) for c in CAPS})
    W = (T.groupby("semaine")[cols].sum() * 100).round(0)
    print("\n== semaines gagnantes :", {c: int((W[c] > 0).sum()) for c in cols}, "sur", len(W))
    print("pire semaine :", W.min().to_dict(), "meilleure :", W.max().to_dict())
