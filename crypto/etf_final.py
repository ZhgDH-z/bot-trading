"""Reglage retenu pour la v1.10 : cassure de canal 50 bougies 15 min, stop 0,6 x ATR 14 jours, sortie au retour sur la moyenne
50, tout ferme a 22h45 serveur. FBTC (Bitcoin) + ETHE (Ethereum). 100 EUR de risque par trade."""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from crypto_test import load, canal, A_END
KW = dict(N=50, k=0.6, s0=1645, s1=2230)   # sortie a la cloture de la bougie 22h30 = 22h45 serveur, comme le robot
def paris(t):  # heure serveur = New York + 7 h
    return (pd.DatetimeIndex(t) - pd.Timedelta(hours=7)).tz_localize("America/New_York").tz_convert("Europe/Paris").tz_localize(None)
out = {}
for cm in (1.0, 2.0):
    T = []
    for sym in ("FBTC", "ETHE"):
        t = canal(load(sym, False), cm=cm, **KW); t["etf"] = sym; T.append(t)
    out[cm] = pd.concat(T).sort_values("t").reset_index(drop=True)
T = out[1.0]; T["eur"] = (T.R * 100).round(0); T["day"] = pd.to_datetime(T.day)
T["entree_paris"] = paris(T.t); T["sortie_paris"] = paris(T.tx)
T["sens"] = T.side.map({1: "achat", -1: "vente"})
T.assign(entree_paris=T.entree_paris.dt.strftime("%d/%m/%Y %H:%M"), sortie_paris=T.sortie_paris.dt.strftime("%d/%m/%Y %H:%M"))[
    ["entree_paris", "sortie_paris", "etf", "sens", "entree", "sortie", "eur"]].to_csv(os.path.join(HERE, "etf_v110_trades.csv"), index=False)
rng = np.random.default_rng(1); g = T.R_gross.values; c = T.cost_R.values
p = float((np.array([(g * rng.choice([-1, 1], len(g)) - c).sum() for _ in range(5000)]) >= T.R.sum()).mean())
def bloc(X, nom):
    d = X.groupby("day").eur.sum(); w = X.groupby(X.day.dt.to_period("W-SUN")).eur
    eq = X.eur.cumsum()
    return (f"{nom} : {len(X)} trades, {int((X.eur > 0).sum())} gagnants, {int((X.eur <= 0).sum())} perdants, total {X.eur.sum():+.0f} EUR, "
            f"moyenne {X.eur.mean():+.1f} EUR/trade | {d.size} jours avec trade, {d.mean():+.1f} EUR par jour de trade, "
            f"meilleur jour {d.max():+.0f}, pire jour {d.min():+.0f} | semaines : {w.ngroups}, gagnantes {(w.sum() > 0).sum()}, "
            f"moyenne {w.sum().mean():+.0f}, meilleure {w.sum().max():+.0f}, pire {w.sum().min():+.0f} | pire baisse {(eq - eq.cummax()).min():.0f}")
print(bloc(T, "TOUT"))
print(bloc(T[T.day < A_END], "AVANT 2025 (conception)"))
print(bloc(T[T.day >= A_END], "2025-2026 (validation)"))
L = T[T.day >= pd.Timestamp("2025-11-03")]; print(bloc(L, "DERNIERE ANNEE"))
for e in ("FBTC", "ETHE"):
    print(bloc(T[T.etf == e], e), "| achat", T[(T.etf == e) & (T.side > 0)].eur.sum(), "vente", T[(T.etf == e) & (T.side < 0)].eur.sum())
print("couts x2 :", round(out[2.0].R.sum() * 100), "EUR | p hasard :", round(p, 4))
print("trades par jour ouvre :", round(len(T) / pd.bdate_range(T.day.min(), T.day.max()).size, 2))
print("duree mediane (min) :", (T.tx - T.t).dt.total_seconds().median() / 60 + 15)
W = T.groupby(T.day.dt.to_period("W-SUN")).agg(trades=("eur", "size"), gagnants=("eur", lambda x: (x > 0).sum()), perdants=("eur", lambda x: (x <= 0).sum()), eur=("eur", "sum"))
W.to_csv(os.path.join(HERE, "etf_v110_semaines.csv"))
print(W.tail(10).to_string())
print(T[["entree_paris", "sortie_paris", "etf", "sens", "eur"]].tail(15).to_string())
# par annee
print(T.groupby(T.day.dt.year).eur.agg(["size", "sum"]).to_string())
