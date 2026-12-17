"""03/11/2026 : test de la limite de perte du jour sur des mois non vus.
Lignes de la v1.07/v1.09 (serveur) : DAX1B, ORIB, ORTEND (v103_trades.pkl), DAXST (supertrend_trades.pkl),
ORBREAK (censix_trades.pkl, BREAKOUT200+stop0,6ATR). Regle : plus d'entree quand le resultat des trades
FERMES du jour <= -limite (en R). P = 2023 -> 02/11/2025 (jamais vu par la regle), L = derniere annee.
Comparaison au hasard : on retire au hasard le meme nombre de trades, 5000 fois."""
import numpy as np, pandas as pd
v = pd.read_pickle("v103_trades.pkl")
v = v[v.ligne != "DAX zone de bruit"][["ligne", "open_time", "close_time", "R"]]
s = pd.read_pickle("supertrend_trades.pkl").rename(columns={"t0": "open_time", "t1": "close_time"}); s["ligne"] = "DAX supertrend"
c = pd.read_pickle("censix_trades.pkl"); c = c[(c.sym == "XAUUSD") & (c.variante == "BREAKOUT200+stop0,6ATR")]
c = c.rename(columns={"t": "open_time", "tx": "close_time"}); c["ligne"] = "Or cassure de canal"
T = pd.concat([v, s[["ligne", "open_time", "close_time", "R"]], c[["ligne", "open_time", "close_time", "R"]]])
T = T[T.open_time >= "2023-01-01"].sort_values("open_time").reset_index(drop=True)
T["day"] = T.open_time.dt.normalize(); T["per"] = np.where(T.open_time < "2025-11-03", "P", "L")

def apply(T, lim):
    keep = np.ones(len(T), bool)
    for d, g in T.groupby("day"):
        idx = list(g.index)
        for i in idx:
            real = T.R[[j for j in idx if keep[j] and j != i and T.close_time[j] <= T.open_time[i]]].sum()
            if real <= -lim: keep[i] = False
    return keep

rng = np.random.default_rng(1)
print(f"{'periode':8}{'limite':>8}{'trades':>8}{'retires':>8}{'R total':>9}{'gain R':>8}{'R/retire':>9}{'p_hasard':>9}{'pire jour R':>12}")
for per in ("P", "L"):
    X = T[T.per == per].reset_index(drop=True)
    base = X.R.sum(); pj0 = X.groupby("day").R.sum().min()
    print(f"{per:8}{'aucune':>8}{len(X):8d}{0:8d}{base:9.1f}{0:8.1f}{'':>9}{'':>9}{pj0:12.1f}")
    for lim in (3, 2, 1):
        k = apply(X, lim); n = (~k).sum(); gain = -X.R[~k].sum()
        rnd = np.array([-X.R.values[rng.choice(len(X), n, replace=False)].sum() for _ in range(5000)]) if n else np.zeros(1)
        p = (rnd >= gain).mean(); pj = X[k].groupby("day").R.sum().min()
        print(f"{per:8}{str(lim)+'R':>8}{k.sum():8d}{n:8d}{X.R[k].sum():9.1f}{gain:8.1f}{(-gain/n if n else 0):9.2f}{p:9.3f}{pj:12.1f}")
