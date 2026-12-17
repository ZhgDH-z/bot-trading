"""Seule piste qui tient : 1re bougie 15 min du Nasdaq (15h30 Paris), on suit, sortie 30-60 min.
Verif : voisins (duree, stop), hasard (sens au hasard + heure au hasard), semaine par semaine."""
import os, sys, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from scalp_m15 import simulate, summary
rng = np.random.default_rng(7)
print("Voisins (couts prudents) : euros A (2022-24) / B (2025-26 non vus)")
for Hb in (2, 3, 4, 6):
    for k in (0.75, 1.0, 1.5, 2.0):
        T = simulate("USTECH100M", "Ouverture_US_suivi", Hb, k, True)
        T = T[T.cost_R < 1]
        A = T[T.day < "2025-01-01"]; B = T[T.day >= "2025-01-01"]
        print(f"  {Hb*15:3d} min stop {k}ATR : A {A.R.sum()*100:+8.0f}  B {B.R.sum()*100:+8.0f}  gagnants B {(B.R>0).mean()*100:.0f}%")
T = simulate("USTECH100M", "Ouverture_US_suivi", 4, 1.0, True); T = T[T.cost_R < 1]
s = summary(T, "nasdaq"); print(s)
B = T[T.day >= "2025-01-01"].copy()
# hasard : sens au hasard, memes trades
g, c = B.R_gross.values, B.cost_R.values
sims = np.array([(g * rng.choice([-1, 1], len(g)) - c).sum() for _ in range(5000)])
print("B reel", round(B.R.sum()*100), "hasard median", round(np.median(sims)*100), "p", (sims >= B.R.sum()).mean())
B["eur"] = (B.R * 100).round(1)
B["semaine"] = B.time.dt.to_period("W-SUN").dt.start_time.dt.strftime("%d/%m/%Y")
W = B.groupby("semaine", sort=False).agg(trades=("eur", "size"), gagnants=("eur", lambda x: (x > 0).sum()),
                                         perdants=("eur", lambda x: (x <= 0).sum()), total=("eur", "sum"))
print(W.to_string()); print("semaines gagnantes", (W.total > 0).sum(), "/", len(W))
B[["time", "side", "duree_min", "eur"]].to_csv(os.path.join(H, "nasdaq_ouverture_trades_2025_2026.csv"), index=False)
W.to_csv(os.path.join(H, "nasdaq_ouverture_semaines.csv"))
