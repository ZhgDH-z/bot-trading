"""Fonds DAX (Global X DAX Germany ETF) et EWG (iShares MSCI Germany) sur MetaQuotes-Demo (19/11/2026).
Cotes 16h30-23h00 serveur (15h30-22h00 Paris), lundi-vendredi. Mode de trading 4 (complet) pour les deux.
Meme protocole que les ETF crypto (fixe AVANT de regarder) : conception A = avant 2025, validation B = 2025-2026,
couts = spread de chaque bougie (au moins 1 cent) x 1,2 puis x 2, 100 EUR de risque par trade, tout ferme a 22h45 serveur.
Une famille n'est gardee que si la majorite des reglages voisins gagne sur A ET B, si elle tient avec couts x 2
et si p < 0,05 contre le hasard."""
import os, sys, itertools, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "crypto"))
import crypto_test as ct
ct.DATA = os.path.join(HERE, "data")
from etf_test import GRID
SYMS = ["DAX", "EWG"]
if __name__ == "__main__":
    rows = []
    for sym in SYMS:
        d = ct.load(sym, False)
        for fam, (fn, grid) in GRID.items():
            for vals in itertools.product(*grid.values()):
                kw = dict(zip(grid.keys(), vals)); s = ct.stats(fn(d, **kw)); s.update(sym=sym, famille=fam, reglage=str(kw)); rows.append(s)
        print(sym, "ok", flush=True)
    R = pd.DataFrame(rows); R.to_pickle(os.path.join(HERE, "dax_grille.pkl"))
    g = R.groupby(["famille", "sym"]).agg(reg=("n", "size"), n_moy=("n", "mean"), A_pos=("eurA", lambda x: (x > 0).sum()),
        B_pos=("eurB", lambda x: (x > 0).sum()), A_moy=("eurA", "mean"), B_moy=("eurB", "mean"), x2_moy=("coutx2", "mean"), p_min=("p", "min"))
    pd.set_option("display.width", 220); print(g.round(2).to_string())
