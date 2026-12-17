"""Mise par ligne (demande d'aurele le 10/11/2026 : ameliorer les trades et les gains) sur la v1.10/v1.11.
Idee : meme somme risquee au total, mais plus sur les lignes regulieres et moins sur les lignes en dents de scie.
Les multiplicateurs sont choisis UNIQUEMENT sur la periode P (2023 -> 02/11/2025 ; crypto depuis 01/2024) :
avantage moyen / variance de chaque ligne (Kelly), ramene a la moyenne, borne entre 0,5 et 2, arrondi.
Ils sont ensuite appliques a la derniere annee L (03/11/2025 -> 02/11/2026), jamais vue pendant le choix.
100 EUR par trade en moyenne. Sorties : mises_par_ligne_trades.csv, _semaines.csv, _jours.csv."""
import os, json, itertools
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
CUT = pd.Timestamp("2025-11-03")
L = ["DAX 1re bougie", "Or Initial Balance", "Or tendance du jour", "DAX supertrend 15 min",
     "Or cassure de canal 200 bougies", "Bitcoin cassure de canal (ETF FBTC)", "Ethereum cassure de canal (ETF ETHE)"]
# periode P, en R par trade
V = pd.read_pickle(os.path.join(HERE, "v103_trades.pkl")); V["day"] = pd.to_datetime(V.day); V = V[V.day < CUT]
P = {l: V[V.ligne == l].R.values for l in L[:3]}
s = pd.read_pickle(os.path.join(HERE, "supertrend_trades.pkl")); P[L[3]] = s[s.day < CUT].R.values
c = pd.read_pickle(os.path.join(HERE, "censix_trades.pkl"))
P[L[4]] = c[(c.sym == "XAUUSD") & (c.variante == "BREAKOUT200+stop0,6ATR") & (c.day < CUT) & (c.day >= "2023-01-01")].R.values
E = pd.read_csv(os.path.join(HERE, "..", "crypto", "etf_v110_trades.csv")); E["t"] = pd.to_datetime(E.entree_paris, format="%d/%m/%Y %H:%M"); E = E[E.t < CUT]
P[L[5]] = E[E.etf == "FBTC"].eur.values / 100; P[L[6]] = E[E.etf == "ETHE"].eur.values / 100
kel = np.array([P[l].mean() / P[l].var() for l in L])
brut = np.clip(kel / kel.mean(), 0.5, 2.0)
# derniere annee L
C = json.load(open(os.path.join(HERE, "carnet_1an.json")))
T = pd.DataFrame([t for t in C["trades"] if t[0] == "V110"], columns=["id", "nom", "sens", "ouv", "ferm", "eur", "semaine"])
T["jour"] = pd.to_datetime(T.ouv).dt.normalize(); T["sem0"] = pd.to_datetime(T.semaine)
nL = T.groupby("nom").size().reindex(L).values
norm = brut * len(T) / (brut * nL).sum()          # meme risque total que la mise egale
# multiplicateurs du robot v1.12 : arrondis, un seul pour les deux ETF crypto
MULT = np.array([0.6, 2.3, 0.6, 0.6, 0.9, 1.5, 1.5])
M = np.stack([(T.eur * (T.nom == l)).groupby(T.jour).sum().values for l in L])
Mw = np.stack([(T.eur * (T.nom == l)).groupby(T.sem0).sum().values for l in L])
def stat(w):
    d = w @ M; cu = np.cumsum(d); wk = w @ Mw
    return d.sum(), (cu - np.maximum.accumulate(cu)).min(), wk.min(), int((wk > 0).sum())
T["eur_v112"] = (T.eur * T.nom.map(dict(zip(L, MULT)))).round(1)
T[["nom", "sens", "ouv", "ferm", "eur", "eur_v112", "semaine"]].to_csv(os.path.join(HERE, "mises_par_ligne_trades.csv"), index=False)
agg = dict(trades=("eur", "size"), gagnants=("eur", lambda x: int((x > 0).sum())), perdants=("eur", lambda x: int((x < 0).sum())), mise_egale=("eur", "sum"), v112=("eur_v112", "sum"))
T.groupby("semaine").agg(**agg).round(0).to_csv(os.path.join(HERE, "mises_par_ligne_semaines.csv"))
T.groupby(T.jour.dt.strftime("%Y-%m-%d")).agg(**agg).round(0).to_csv(os.path.join(HERE, "mises_par_ligne_jours.csv"))
if __name__ == "__main__":
    print(pd.DataFrame({"nP": [len(P[l]) for l in L], "moyP_R": [P[l].mean() for l in L], "ecartP_R": [P[l].std() for l in L], "kelly": kel, "mult_exact": norm, "mult_v112": MULT, "nL": nL}, index=L).round(3).to_string())
    print("mise moyenne v1.12 :", round(100 * (MULT * nL).sum() / len(T), 1), "EUR")
    for lab, w in (("mise egale", np.ones(7)), ("exact (choisi sur P)", norm), ("v1.12 (arrondi)", MULT)):
        t, dd, pw, g = stat(w); print(f"{lab:22s} total {t:+7.0f} | pire baisse {dd:+6.0f} | pire semaine {pw:+6.0f} | semaines gagnantes {g}/{Mw.shape[1]} | gain / pire baisse {t / -dd:.1f}")
    t0, dd0, _, _ = stat(np.ones(7)); t, dd, pw, _ = stat(MULT)
    print(f"a pire baisse egale ({dd0:.0f}) : mises x {dd0 / dd:.2f}, gain {t * dd0 / dd:+.0f}")
    R = np.array([stat(MULT[list(p)]) for p in itertools.permutations(range(7))])
    print("memes mises distribuees au hasard entre les lignes (5 040 cas) : ratio aussi bon", round(100 * (R[:, 0] / -R[:, 1] >= t / -dd).mean(), 1), "% | pire semaine aussi petite", round(100 * (R[:, 2] >= pw).mean(), 1), "%")
    print(T.groupby("nom").agg(n=("eur", "size"), egal=("eur", "sum"), v112=("eur_v112", "sum")).round(0).to_string())
    print("gagnants", int((T.eur > 0).sum()), "perdants", int((T.eur < 0).sum()))
