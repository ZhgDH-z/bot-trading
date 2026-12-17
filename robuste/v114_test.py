"""Test de la v1.14 (23/11/2026) sur la derniere annee (03/11/2025 -> 02/11/2026), 100 EUR par trade (R x 100).
Memes trades que la v1.13 (robuste/limite_duree.py), avec :
  P  vendredi : plus d'entree et tout ferme a 20h00 serveur (19h Paris) ;
  S  cassures de canal (or, crypto) : plus d'entree dans les 15 min avant la fermeture (22h30 serveur et apres).
O (stop recale sur le prix obtenu), Q (fermeture si MT5 s'arrete) et R (moins de journal) ne changent aucun trade en test :
le test suppose deja le stop a la bonne distance du prix d'entree."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import vendredi_test as VT
T = VT.T.copy()
BREAK = {"Bitcoin cassure de canal (ETF FBTC)", "Ethereum cassure de canal (ETF ETHE)", "Or cassure de canal 200 bougies"}
hm = T.t0.dt.hour * 100 + T.t0.dt.minute
T["S_bloque"] = T.nom.isin(BREAK) & (hm >= 2230)
T["R114"] = np.where(T.S_bloque, 0.0, T["R_2000"])
T["eur113"] = (T.R * 100).round(2); T["eur114"] = (T.R114 * 100).round(2)
T["jour_paris"] = T.ouv.dt.strftime("%Y-%m-%d")
out = T[["nom", "sens", "ouv", "ferm", "eur113", "eur114", "semaine", "jour_paris"]]
out.to_csv(os.path.join(HERE, "v114_trades.csv"), index=False)
def agg(g, c):
    x = T[T[c] != 0] if c == "eur114" else T
    return x.groupby(g).agg(trades=(c, "size"), gagnants=(c, lambda v: int((v > 0).sum())), perdants=(c, lambda v: int((v < 0).sum())), total=(c, "sum")).round(0)
W = pd.concat([agg("semaine", "eur113").add_suffix("_v113"), agg("semaine", "eur114").add_suffix("_v114")], axis=1).fillna(0)
J = pd.concat([agg("jour_paris", "eur113").add_suffix("_v113"), agg("jour_paris", "eur114").add_suffix("_v114")], axis=1).fillna(0)
W.to_csv(os.path.join(HERE, "v114_semaines.csv")); J.to_csv(os.path.join(HERE, "v114_jours.csv"))
if __name__ == "__main__":
    for c in ("eur113", "eur114"):
        x = T[c] if c == "eur113" else T.loc[T.R114 != 0, c] if False else T[c]
        n = int((T[c] != 0).sum()) if c == "eur114" else len(T)
        print(f"{c}: {n} trades, {int((T[c] > 0).sum())} gagnants, {int((T[c] < 0).sum())} perdants, total {T[c].sum():+.0f} EUR, "
              f"semaines gagnantes {int((W['total_v' + c[3:]] > 0).sum())}/{len(W)}, pire semaine {W['total_v' + c[3:]].min():+.0f}, meilleure {W['total_v' + c[3:]].max():+.0f}")
    print("bloques par S :", int(T.S_bloque.sum()), "->", round(T.loc[T.S_bloque, "eur113"].sum()), "EUR en v1.13")
    print("changes par P (vendredi) :", int(((T.R != T.R_2000)).sum()))
    eq = T.sort_values("ouv"); 
    for c in ("eur113", "eur114"):
        cum = eq[c].cumsum(); print(c, "pire baisse", round((cum - cum.cummax()).min()))
    print(W.tail(8).to_string())
