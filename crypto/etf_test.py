"""ETF Bitcoin et Ethereum de MetaQuotes-Demo (03/11/2026), cotes 16h30-23h00 serveur (15h30-22h00 Paris), lundi-vendredi.
Tradables : IBIT, FBTC, GBTC, BITB, BITO (Bitcoin), ETHE, FETH, ETHW (Ethereum). ETHA est desactive (mode_trading 0).
Regles fixees avant : conception A = avant 2025 (BITO 2022-2024 + IBIT 2024 + ETHE 2e semestre 2024),
validation B = 2025-2026. Garder une famille seulement si la majorite des reglages voisins gagne sur A ET B pour IBIT
et ETHE, si le reglage gagne avec couts x2, et si p < 0,05 contre le hasard. Tout ferme a 22h45 serveur."""
import os, sys, itertools, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from crypto_test import load, canal, supertrend, orb, elan, bollinger, stats, rec, A_END

def gao(d, nb=2, t_in=2230, s1=2245, k=0.5, cm=1.0):
    """Gao, Han, Li, Zhou 2018 : le sens de la 1re demi-heure (nb bougies) predit la derniere demi-heure."""
    out = []
    for day, g in d.groupby("day", sort=True):
        hmv = g.hm.values; a = g.atrD.iloc[0]
        if len(g) < 20 or not a > 0 or hmv[0] != 1630: continue
        r = g.close.values[nb - 1] - g.open.values[0]
        j = np.where(hmv == t_in)[0]
        if not len(j) or r == 0: continue
        j = j[0]; pos = 1 if r > 0 else -1; e = g.open.values[j]; rk = k * a; sl = e - pos * rk
        i0 = d.index.get_loc(g.index[j])
        for jj in range(j, len(g)):
            o, h, l, c, x = g.open.values[jj], g.high.values[jj], g.low.values[jj], g.close.values[jj], hmv[jj]
            i = d.index.get_loc(g.index[jj])
            if (l <= sl) if pos > 0 else (h >= sl): rec(out, d, i0, i, pos, e, min(o, sl) if pos > 0 else max(o, sl), rk, cm); break
            if x >= s1 or jj == len(g) - 1: rec(out, d, i0, i, pos, e, c, rk, cm); break
    return pd.DataFrame(out)

GRID = {
    "ORB_US":     (orb,        dict(r0=[1630], nb=[2, 4, 8], tgt=[None, 1.0, 2.0], s1=[2245])),
    "CANAL":      (canal,      dict(N=[50, 100, 200], k=[0.4, 0.6, 0.8], s0=[1645], s1=[2245])),
    "SUPERTREND": (supertrend, dict(m=[3.0, 3.5, 4.0], k=[1.25, 1.5, 1.75], s0=[1700], s1=[2245])),
    "ELAN":       (elan,       dict(t_in=[1730, 1830, 1930], k=[0.3, 0.5, 0.8], s1=[2245])),
    "GAO":        (gao,        dict(nb=[2], t_in=[2130, 2200, 2230], k=[0.3, 0.5, 0.8])),
    "BOLLINGER":  (bollinger,  dict(n=[20, 40], z=[2.0, 2.5, 3.0], k=[1.0, 1.5], s0=[1700], s1=[2245])),
}
SYMS = ["BITO", "IBIT", "FBTC", "GBTC", "BITB", "ETHE", "FETH", "ETHW"]

if __name__ == "__main__":
    rows = []
    for sym in SYMS:
        d = load(sym, False)
        for fam, (fn, grid) in GRID.items():
            for vals in itertools.product(*grid.values()):
                kw = dict(zip(grid.keys(), vals)); T = fn(d, **kw)
                s = stats(T); s.update(sym=sym, famille=fam, reglage=str(kw)); rows.append(s)
        print(sym, "ok", flush=True)
    R = pd.DataFrame(rows); R.to_pickle(os.path.join(HERE, "etf_grille.pkl"))
    g = R.groupby(["famille", "sym"]).agg(reg=("n", "size"), n_moy=("n", "mean"), A_pos=("eurA", lambda x: (x > 0).sum()),
                                          B_pos=("eurB", lambda x: (x > 0).sum()), A_moy=("eurA", "mean"), B_moy=("eurB", "mean"))
    pd.set_option("display.width", 220); print(g.round(0).to_string())
