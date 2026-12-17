"""Ajoute la v1.10 (v1.09 + Bitcoin/Ethereum) au journal mensuel (robuste/carnet_1an.json + journal_mensuel.html)."""
import json, os, sys, re, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from crypto_test import load, canal
RB = sys.argv[1]   # dossier robuste
J = os.path.join(RB, "carnet_1an.json"); H = os.path.join(RB, "journal_mensuel.html")
D = json.load(open(J))
json.dump(D, open(os.path.join(RB, "carnet_1an_avant_v110.json"), "w"), ensure_ascii=False)
def paris(t): return (pd.DatetimeIndex(t) - pd.Timedelta(hours=7)).tz_localize("America/New_York").tz_convert("Europe/Paris").tz_localize(None)
NOM = {"FBTC": "Bitcoin cassure de canal (ETF FBTC)", "ETHE": "Ethereum cassure de canal (ETF ETHE)"}
new = []
for sym in ("FBTC", "ETHE"):
    T = canal(load(sym, False), N=50, k=0.6, s0=1645, s1=2230)
    e, x = paris(T.t), paris(T.tx + pd.Timedelta(minutes=15))
    for i in range(len(T)):
        d = e[i].strftime("%Y-%m-%d")
        if not ("2025-11-03" <= d <= "2026-11-02"): continue
        wk = (e[i].normalize() - pd.Timedelta(days=e[i].weekday())).strftime("%Y-%m-%d")
        new.append(["V110", NOM[sym], int(T.side.iloc[i]), e[i].strftime("%Y-%m-%d %H:%M"), x[i].strftime("%Y-%m-%d %H:%M"), int(round(T.R.iloc[i] * 100)), wk])
D["trades"] = [t for t in D["trades"] if t[0] != "V110"]
v109 = [t for t in D["trades"] if t[0] == "V109"]
tt = [["V110"] + t[1:] for t in v109] + new
tt.sort(key=lambda t: t[3])
D["trades"] += tt
weeks = D["weeks"]; e = np.array([t[5] for t in tt]); W = pd.Series(0.0, index=weeks)
for t in tt:
    if t[6] in W.index: W[t[6]] += t[5]
s = dict(id="V110", nom="v1.10 (Bitcoin et Ethereum) : PROPOSÉE",
         desc="v1.09 + Bitcoin et Ethereum par les ETF FBTC et ETHE (MetaQuotes-Demo n'a pas de BTCUSD/ETHUSD) : cassure de canal 50 bougies 15 min, "
              "stop 0,6 x ATR 14 jours, de 16h à 21h45 à Paris, du lundi au vendredi. Testé avant 2025 et en 2025-2026 (crypto/etf_test.py). Pas encore en démo.",
         trades=len(tt), gagnants=int((e > 0).sum()), perdants=int((e < 0).sum()), total=int(e.sum()),
         moy_trade=float(round(e.mean(), 1)), sem_pos=int(round(100 * (W > 0).mean())), moy_sem=int(round(W.mean())),
         pire_sem=int(W.min()), meilleure_sem=int(W.max()), par_jour=round(len(tt) / 256, 2), sans5=int(W.sum() - W.nlargest(5).sum()),
         sem_g=int((W > 0).sum()), sem_p=int((W < 0).sum()))
ref = next(x for x in D["summary"] if x["id"] == "V109")
for k in ref:
    if k not in s: s[k] = ref[k]
D["summary"] = [x for x in D["summary"] if x["id"] != "V110"]; D["summary"].insert(0, s)
json.dump(D, open(J, "w"), ensure_ascii=False)
h = open(H).read(); a = h.index("const D=") + len("const D="); b = h.index(";\n", a)
h = h[:a] + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + h[b:]
open(H, "w").write(h)
print({k: s[k] for k in ("trades", "gagnants", "perdants", "total", "moy_trade", "sem_g", "sem_p", "pire_sem", "meilleure_sem", "par_jour", "sans5")})
print("V109 :", {k: ref.get(k) for k in ("trades", "total", "sem_g", "sem_p", "pire_sem", "par_jour")}, "| crypto seule :", len(new), sum(t[5] for t in new))
