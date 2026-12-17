"""Scalping / trades tres courts sur bougies 15 min (06/11/2026).
Regles fixees AVANT les resultats (meme cadre que robuste/base.py) :
 - A = 2022 -> 2024 pour choisir, B = 01/01/2025 -> 02/11/2026 = mois non vus ;
 - entree a la cloture de la bougie signal, sortie apres H bougies (15 a 60 min) ou au stop ;
 - stop = k x ATR14 (15 min) ; si le stop est touche dans une bougie, on le prend (prudent) ;
 - 100 EUR de risque par trade ; 2 jeux de couts : spread de l'export (optimiste)
   et table du projet x1,2 (prudent, celui qui compte) ;
 - hasard : memes trades, sens tire au hasard (5 000 tirages) ;
 - heure de Paris = heure serveur - 1 h.
"""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, "..", "robuste"))
from base import load, summary, SPREAD  # noqa

def prep(sym):
    d = load(sym).copy()
    dec = d.close.astype(str).str.split(".").str[1].str.len().max()
    d["sp"] = d.spread_points * 10.0 ** -dec
    pc = d.close.shift()
    tr = pd.concat([d.high - d.low, (d.high - pc).abs(), (d.low - pc).abs()], axis=1).max(axis=1)
    d["atr"] = tr.ewm(alpha=1/14, adjust=False).mean().shift()
    d["ema"] = d.close.ewm(span=200, adjust=False).mean()
    ch = d.close.diff()
    up = ch.clip(lower=0).ewm(alpha=1/2, adjust=False).mean(); dn = (-ch.clip(upper=0)).ewm(alpha=1/2, adjust=False).mean()
    d["rsi2"] = 100 - 100 / (1 + up / dn.replace(0, np.nan))
    m = d.close.rolling(20).mean(); s = d.close.rolling(20).std()
    d["bbm"], d["bbu"], d["bbl"] = m, m + 2*s, m - 2*s
    d["paris_h"] = (d.index - pd.Timedelta(hours=1)).hour + (d.index - pd.Timedelta(hours=1)).minute/60
    d["rg"] = d.high - d.low
    d["pos"] = (d.close - d.low) / d.rg.replace(0, np.nan)
    return d

def signals(d, strat):
    sig = pd.Series(0, index=d.index)
    h = d.paris_h
    if strat == "RSI2_reversion":          # achat survendu dans tendance haussiere, vente l'inverse
        sig[(d.rsi2 < 10) & (d.close > d.ema)] = 1; sig[(d.rsi2 > 90) & (d.close < d.ema)] = -1
        sig[(h < 8) | (h >= 21)] = 0
    elif strat == "Grosse_bougie_suivi":   # bougie > 2 ATR, cloture dans le dernier quart -> on suit
        big = d.rg > 2 * d.atr
        sig[big & (d.pos > .75)] = 1; sig[big & (d.pos < .25)] = -1
        sig[(h < 8) | (h >= 21)] = 0
    elif strat == "Grosse_bougie_contre":  # meme bougie -> on joue le retour
        big = d.rg > 2 * d.atr
        sig[big & (d.pos > .75)] = -1; sig[big & (d.pos < .25)] = 1
        sig[(h < 8) | (h >= 21)] = 0
    elif strat == "Bollinger_nuit":        # scalper de nuit : retour dans les bandes, 0h-7h Paris
        sig[d.close < d.bbl] = 1; sig[d.close > d.bbu] = -1
        sig[(h >= 7)] = 0
    elif strat == "Ouverture_US_suivi":    # 1re bougie 15h30 Paris des indices US, on suit
        first = (h == 15.5)
        sig[first & (d.close > d.open)] = 1; sig[first & (d.close < d.open)] = -1
    elif strat == "Ouverture_DAX_contre":  # 1re bougie 9h, on joue le retour (pas la ligne actuelle)
        first = (h == 9.0)
        sig[first & (d.close > d.open)] = -1; sig[first & (d.close < d.open)] = 1
    return sig

def simulate(sym, strat, Hb, k, prudent=True):
    d = prep(sym); sig = signals(d, strat).values
    o, hi, lo, c, atr, sp, bbm = (d[x].values for x in ["open","high","low","close","atr","sp","bbm"])
    idx = d.index; out = []; i = 250; n = len(d)
    costp = SPREAD[sym] * 1.2
    while i < n - Hb - 1:
        s = sig[i]
        if s == 0 or not np.isfinite(atr[i]) or atr[i] <= 0: i += 1; continue
        if idx[i + Hb] - idx[i] > pd.Timedelta(minutes=15 * Hb + 30): i += 1; continue  # pas de trou
        e = c[i]; stop = k * atr[i]; ex = None
        for j in range(1, Hb + 1):
            if (s == 1 and lo[i+j] <= e - stop) or (s == -1 and hi[i+j] >= e + stop): ex = e - s*stop; break
            if strat == "Bollinger_nuit" and ((s == 1 and c[i+j] >= bbm[i+j]) or (s == -1 and c[i+j] <= bbm[i+j])): ex = c[i+j]; break
        if ex is None: ex = c[i + j]
        cst = costp if prudent else max(sp[i], 1e-12)
        g = (ex - e) * s / stop
        out.append(dict(time=idx[i] - pd.Timedelta(hours=1), day=idx[i].normalize(), side=s, sym=sym,
                        R_gross=g, cost_R=cst / stop, R=g - cst / stop, duree_min=15 * j))
        i += j + 1
    return pd.DataFrame(out)

if __name__ == "__main__":
    PLAN = {"RSI2_reversion": ["DE40","US30","US500","USTECH100M","XAUUSD","EURUSD","GBPUSD"],
            "Grosse_bougie_suivi": ["DE40","US30","US500","USTECH100M","XAUUSD","EURUSD","GBPUSD"],
            "Grosse_bougie_contre": ["DE40","US30","US500","USTECH100M","XAUUSD","EURUSD","GBPUSD"],
            "Bollinger_nuit": ["EURUSD","GBPUSD","AUDUSD","USDCAD","USDCHF","EURGBP","EURCHF","XAUUSD"],
            "Ouverture_US_suivi": ["US30","US500","USTECH100M"],
            "Ouverture_DAX_contre": ["DE40"]}
    rows = []; allT = {}
    for st, mk in PLAN.items():
        for Hb in (1, 2, 4):
            for k in (0.5, 1.0):
                for pr in (False, True):
                    T = pd.concat([simulate(m, st, Hb, k, pr) for m in mk], ignore_index=True)
                    r = summary(T, f"{st}|{Hb*15}min|stop{k}ATR|{'prudent' if pr else 'spread_export'}")
                    rows.append(r); allT[r["label"]] = T
                    print({x: r.get(x) for x in ["label","n","parjour","eurA","eurB","gagn","p_hasard"]}, flush=True)
    R = pd.DataFrame(rows); R.to_csv(os.path.join(H, "scalp_m15_grille.csv"), index=False)
    pd.to_pickle(allT, os.path.join(H, "scalp_m15_trades.pkl"))
