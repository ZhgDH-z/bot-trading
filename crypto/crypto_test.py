"""Bitcoin et Ethereum en day trading (03/11/2026). Historique M15 de MetaQuotes-Demo (script ExportCrypto).
Regles fixees AVANT de regarder les resultats :
 - conception A = debut -> 31/12/2024, validation B = 01/01/2025 -> fin : il faut gagner sur les DEUX ;
 - crypto ouverte 7 j/7 : on teste les jours de semaine seuls ET avec le week-end ;
 - tout est ferme le jour meme (heure serveur), avant le changement de jour ;
 - couts : spread reel de chaque bougie (au moins la mediane 20 jours) x 1,2, puis x 2 pour le test de stress ;
 - 100 EUR de risque par trade (1 R = distance du stop) ;
 - une famille n'est gardee que si la majorite des reglages voisins gagne sur A ET sur B, si le reglage retenu
   gagne aussi avec couts x 2, a l'achat et a la vente, et s'il bat le hasard (p < 0,05, sens tire au hasard).
"""
import os, sys, itertools, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
A_END = pd.Timestamp("2025-01-01")

def specs(sym):
    f = os.path.join(DATA, f"{sym}_specs.csv")
    return dict(pd.read_csv(f).values) if os.path.exists(f) else {}

START = {"IBIT": pd.Timestamp("2024-01-11"), "ETH": pd.Timestamp("2024-07-23")}   # avant : autre titre / donnees vides
FLOOR = 0.01   # 1 cent : ecart minimal realiste sur un ETF
_c = {}
def load(sym, weekend=True):
    k = (sym, weekend)
    if k in _c: return _c[k]
    d = pd.read_csv(os.path.join(DATA, f"{sym}_M15.csv"))
    d["time"] = pd.to_datetime(d["time"], format="%Y.%m.%d %H:%M"); d = d.set_index("time")
    pt = float(specs(sym).get("point", 10 ** -max(len(str(x).split(".")[1]) if "." in str(x) else 0 for x in d.close.head(200))))
    sp = d.spread_points.astype(float) * pt
    d = d[d.index >= START.get(sym, d.index[0])]; sp = sp[sp.index >= START.get(sym, sp.index[0])]
    # cout = spread observe (au moins la mediane 20 jours et au moins 1 cent) x 1,2
    d["cost"] = np.maximum(np.maximum(sp, sp.rolling(26 * 20, min_periods=26).median().bfill()), FLOOR) * 1.2
    pc = d.close.shift()
    tr = pd.concat([d.high - d.low, (d.high - pc).abs(), (d.low - pc).abs()], axis=1).max(axis=1)
    d["atr15"] = tr.ewm(alpha=1 / 14, adjust=False).mean()
    d["hm"] = d.index.hour * 100 + d.index.minute; d["day"] = d.index.normalize()
    g = d.groupby("day").agg(h=("high", "max"), l=("low", "min"), c=("close", "last"))
    p = g.c.shift(); trd = pd.concat([g.h - g.l, (g.h - p).abs(), (g.l - p).abs()], axis=1).max(axis=1)
    d["atrD"] = d.day.map(trd.ewm(alpha=1 / 14, adjust=False).mean().shift())   # connu la veille
    if not weekend: d = d[d.index.dayofweek < 5]
    _c[k] = d
    return d

def rec(out, d, i0, i1, side, e, x, rk, cm=1.0):
    c = d.cost.values[i0] * cm
    out.append(dict(day=d.day.values[i0], t=d.index[i0], tx=d.index[i1], side=side, entree=e, sortie=x,
                    R_gross=side * (x - e) / rk, cost_R=c / rk, R=(side * (x - e) - c) / rk))

# ---------- 1. cassure de canal N bougies (ORBREAK de l'or) ----------
def canal(d, N=200, k=0.6, s0=0, s1=2330, cm=1.0):
    up = d.high.rolling(N).max().shift().values; dn = d.low.rolling(N).min().shift().values
    mid = d.close.rolling(N).mean().shift().values
    o, h, l, c, hm, day, aD = d.open.values, d.high.values, d.low.values, d.close.values, d.hm.values, d.day.values, d.atrD.values
    out = []; pos = 0
    for i in range(N + 1, len(d) - 1):
        if pos:
            if (l[i] <= sl) if pos > 0 else (h[i] >= sl):
                rec(out, d, i0, i, pos, e, min(o[i], sl) if pos > 0 else max(o[i], sl), rk, cm); pos = 0; continue
            if (pos > 0 and c[i] <= mid[i]) or (pos < 0 and c[i] >= mid[i]) or hm[i] >= s1 or day[i + 1] != day[i]:
                rec(out, d, i0, i, pos, e, c[i], rk, cm); pos = 0; continue
        if not pos and s0 <= hm[i] < s1 and day[i + 1] == day[i] and aD[i] > 0:
            sg = 1 if c[i] > up[i] else (-1 if c[i] < dn[i] else 0)
            if sg: pos = sg; i0 = i + 1; e = o[i + 1]; rk = k * aD[i]; sl = e - pos * rk
    return pd.DataFrame(out)

# ---------- 2. supertrend 15 min (DAXST du DAX) ----------
def st_sig(d, m):
    hl = ((d.high + d.low) / 2).values; a = d.atr15.values; up = hl - m * a; dn = hl + m * a; cv = d.close.values
    fu, fd, tr = up.copy(), dn.copy(), np.ones(len(d))
    for i in range(1, len(d)):
        fu[i] = max(up[i], fu[i - 1]) if cv[i - 1] > fu[i - 1] else up[i]
        fd[i] = min(dn[i], fd[i - 1]) if cv[i - 1] < fd[i - 1] else dn[i]
        tr[i] = 1 if cv[i] > fd[i - 1] else (-1 if cv[i] < fu[i - 1] else tr[i - 1])
    s = np.zeros(len(d)); s[1:] = np.where(tr[1:] != tr[:-1], tr[1:], 0); return s

_st = {}
def supertrend(d, m=4.0, k=1.5, s0=0, s1=2330, cm=1.0):
    key = (id(d), m)
    if key not in _st: _st[key] = st_sig(d, m)
    s = _st[key]
    o, h, l, c, hm, day, a = d.open.values, d.high.values, d.low.values, d.close.values, d.hm.values, d.day.values, d.atr15.values
    out = []; pos = 0
    for i in range(len(d) - 1):
        if pos:
            if (l[i] <= sl) if pos > 0 else (h[i] >= sl): rec(out, d, i0, i, pos, e, min(o[i], sl) if pos > 0 else max(o[i], sl), rk, cm); pos = 0
            elif hm[i] >= s1 or day[i + 1] != day[i] or s[i] == -pos: rec(out, d, i0, i, pos, e, c[i], rk, cm); pos = 0
        if not pos and s[i] != 0 and s0 <= hm[i] < s1 and day[i + 1] == day[i] and hm[i + 1] < s1 and a[i] > 0:
            pos = int(s[i]); i0 = i + 1; e = o[i + 1]; rk = k * a[i]; sl = e - pos * rk
    return pd.DataFrame(out)

# ---------- 3. cassure du range d'ouverture (ORB) ----------
def orb(d, r0=1630, nb=4, s1=2330, tgt=None, cm=1.0, minr=0.05, maxr=1.0):
    out = []
    for day, g in d.groupby("day", sort=True):
        hmv = g.hm.values; r = g[(hmv >= r0) & (hmv < r0 + (nb // 4) * 100 + (nb % 4) * 15)]
        if len(r) < nb: continue
        a = g.atrD.iloc[0]
        hi, lo = r.high.max(), r.low.min()
        if not (a > 0 and minr * a <= hi - lo <= maxr * a): continue
        idx = np.where(hmv > r.hm.values[-1])[0]; pos = 0
        for j in idx:
            i = d.index.get_loc(g.index[j]); o, h, l, c, x = g.open.values[j], g.high.values[j], g.low.values[j], g.close.values[j], hmv[j]
            if not pos:
                if x >= s1: break
                hb, hs = h >= hi, l <= lo
                if hb and hs: hb = abs(hi - o) <= abs(o - lo); hs = not hb
                if not (hb or hs): continue
                pos = 1 if hb else -1; e = max(o, hi) if hb else min(o, lo); sl = lo if pos > 0 else hi; rk = abs(e - sl); i0 = i
                tp = e + pos * tgt * rk if tgt else None
            if (l <= sl) if pos > 0 else (h >= sl): rec(out, d, i0, i, pos, e, min(o, sl) if pos > 0 else max(o, sl), rk, cm); break
            if tp is not None and ((h >= tp) if pos > 0 else (l <= tp)): rec(out, d, i0, i, pos, e, tp, rk, cm); break
            if x >= s1 or j == len(g) - 1: rec(out, d, i0, i, pos, e, c, rk, cm); break
    return pd.DataFrame(out)

# ---------- 4. elan de la journee (momentum intraday, Wen et al. 2022) ----------
def elan(d, t_in=1630, s1=2330, k=0.5, cm=1.0, seuil=0.0):
    out = []
    for day, g in d.groupby("day", sort=True):
        hmv = g.hm.values; a = g.atrD.iloc[0]
        j = np.where(hmv == t_in)[0]
        if not len(j) or not a > 0: continue
        j = j[0]; ret = g.open.values[j] - g.open.values[0]
        if abs(ret) <= seuil * a or ret == 0: continue
        pos = 1 if ret > 0 else -1; e = g.open.values[j]; rk = k * a; sl = e - pos * rk; i0 = d.index.get_loc(g.index[j])
        for jj in range(j, len(g)):
            o, h, l, c, x = g.open.values[jj], g.high.values[jj], g.low.values[jj], g.close.values[jj], hmv[jj]
            i = d.index.get_loc(g.index[jj])
            if (l <= sl) if pos > 0 else (h >= sl): rec(out, d, i0, i, pos, e, min(o, sl) if pos > 0 else max(o, sl), rk, cm); break
            if x >= s1 or jj == len(g) - 1: rec(out, d, i0, i, pos, e, c, rk, cm); break
    return pd.DataFrame(out)

# ---------- 5. retour a la moyenne (Bollinger) ----------
def bollinger(d, n=20, z=2.0, k=1.5, s0=0, s1=2330, cm=1.0):
    m = d.close.rolling(n).mean().values; sd = d.close.rolling(n).std(ddof=0).values
    o, h, l, c, hm, day, a = d.open.values, d.high.values, d.low.values, d.close.values, d.hm.values, d.day.values, d.atr15.values
    out = []; pos = 0
    for i in range(n, len(d) - 1):
        if pos:
            if (l[i] <= sl) if pos > 0 else (h[i] >= sl): rec(out, d, i0, i, pos, e, min(o[i], sl) if pos > 0 else max(o[i], sl), rk, cm); pos = 0; continue
            if (pos > 0 and c[i] >= m[i]) or (pos < 0 and c[i] <= m[i]) or hm[i] >= s1 or day[i + 1] != day[i]:
                rec(out, d, i0, i, pos, e, c[i], rk, cm); pos = 0; continue
        if not pos and s0 <= hm[i] < s1 and day[i + 1] == day[i] and a[i] > 0:
            sg = 1 if c[i] < m[i] - z * sd[i] else (-1 if c[i] > m[i] + z * sd[i] else 0)
            if sg: pos = sg; i0 = i + 1; e = o[i + 1]; rk = k * a[i]; sl = e - pos * rk
    return pd.DataFrame(out)

def stats(T):
    if T is None or len(T) == 0: return dict(n=0)
    T = T.copy(); T["day"] = pd.to_datetime(T.day)
    A, B = T[T.day < A_END], T[T.day >= A_END]
    rng = np.random.default_rng(1); g = T.R_gross.values; c = T.cost_R.values
    sims = np.array([(g * rng.choice([-1, 1], len(g)) - c).sum() for _ in range(2000)])
    return dict(n=len(T), nA=len(A), eurA=round(A.R.sum() * 100), nB=len(B), eurB=round(B.R.sum() * 100),
                achat=round(T[T.side > 0].R.sum() * 100), vente=round(T[T.side < 0].R.sum() * 100),
                gagn=round((T.R > 0).mean() * 100), p=round(float((sims >= T.R.sum()).mean()), 3),
                coutx2=round((T.R - T.cost_R).sum() * 100))

GRID = {
    "CANAL": (canal, dict(N=[100, 200, 300], k=[0.4, 0.6, 0.8])),
    "SUPERTREND": (supertrend, dict(m=[3.0, 3.5, 4.0], k=[1.25, 1.5, 1.75])),
    "ORB_US": (orb, dict(r0=[1630], nb=[2, 4, 8], tgt=[None, 1.0, 2.0])),
    "ORB_LONDRES": (orb, dict(r0=[1000], nb=[2, 4, 8], tgt=[None, 1.0, 2.0])),
    "ORB_MINUIT": (orb, dict(r0=[0], nb=[4, 8, 16], tgt=[None, 1.0, 2.0])),
    "ELAN_US": (elan, dict(t_in=[1530, 1630, 1730], k=[0.3, 0.5, 0.8])),
    "BOLLINGER": (bollinger, dict(n=[20, 40], z=[2.0, 2.5, 3.0], k=[1.0, 1.5])),
}

if __name__ == "__main__":
    syms = sys.argv[1:] or ["BTCUSD", "ETHUSD"]
    rows = []
    for sym, we in itertools.product(syms, [True, False]):
        d = load(sym, we)
        for fam, (fn, grid) in GRID.items():
            for vals in itertools.product(*grid.values()):
                kw = dict(zip(grid.keys(), vals))
                s = stats(fn(d, **kw)); s.update(sym=sym, weekend=we, famille=fam, reglage=str(kw)); rows.append(s)
                print(sym, we, fam, kw, {k: s.get(k) for k in ("n", "eurA", "eurB", "p")}, flush=True)
    R = pd.DataFrame(rows); R.to_pickle(os.path.join(HERE, "crypto_grille.pkl"))
    g = R.groupby(["sym", "weekend", "famille"]).agg(reglages=("n", "size"), A_pos=("eurA", lambda x: (x > 0).sum()),
                                                     B_pos=("eurB", lambda x: (x > 0).sum()), A_moy=("eurA", "mean"), B_moy=("eurB", "mean"))
    pd.set_option("display.width", 220); print(g.round(0).to_string())
