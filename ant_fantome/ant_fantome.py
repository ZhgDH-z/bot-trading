"""ANT fantome (demande d'aurele le 20/11/2026) : rejoue chaque jour, sur les vrais prix de l'action Anthropic (Nasdaq : ANT,
entree en bourse le 19/11/2026), la regle « ouverture US, on suit » du rapport scalping (scalping/nasdaq_ouverture.py),
sans passer aucun ordre.
Regle : la 1re bougie 15 min de la seance US (16h30 serveur = 9h30 New York, en general 15h30 Paris).
  - cloture > ouverture : achat ; cloture < ouverture : vente ; bougie plate : rien ;
  - entree au prix de cloture de cette bougie (16h45 serveur) ;
  - stop a 1 ATR (Wilder 14 sur bougies 15 min, il faut au moins 14 bougies avant) ;
  - sortie au stop, sinon a la cloture de la 4e bougie suivante (1 h maximum).
Couts : bougies = prix BID ; l'achat paie l'ecart a l'entree, la vente a la sortie ; ecart = max(spread, 1 cent) x 1,2 (prudent).
Resultats en R puis en euros a 100 EUR et a 200 EUR de risque par trade (1 R = distance du stop).
ATTENTION : test sans historique (action cotee depuis le 19/11/2026). Ce n'est PAS une validation, c'est un suivi.
Usage : python3 -I ant_fantome.py <ANT_live.csv ...> [--point 0.01] [--sortie dossier]"""
import os, argparse, numpy as np, pandas as pd

def paris(t):
    """heure serveur MetaQuotes = New York + 7 h -> heure de Paris"""
    t = pd.to_datetime(pd.Series(t)) - pd.Timedelta(hours=7)
    return t.dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="shift_forward").dt.tz_convert("Europe/Paris").dt.tz_localize(None)

def charge(fichiers, point):
    d = pd.concat([pd.read_csv(f) for f in fichiers])
    d["time"] = pd.to_datetime(d["time"], format="%Y.%m.%d %H:%M")
    d = d.drop_duplicates("time", keep="last").sort_values("time").reset_index(drop=True)
    d["sp"] = np.maximum(d.spread_points.astype(float) * point, 0.01) * 1.2
    h, l, c = d.high.values, d.low.values, d.close.values
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))); tr[0] = h[0] - l[0]
    atr = np.zeros(len(d)); a = 0.0
    for k in range(len(d)): a = tr[k] if k == 0 else a + (tr[k] - a) / 14.0; atr[k] = a
    d["atr"] = atr
    return d

def simule(d):
    out, journal = [], []
    for i in d.index[d.time.dt.strftime("%H:%M") == "16:30"]:
        jour = d.time[i].strftime("%Y-%m-%d")
        o, c, atr = d.open[i], d.close[i], d.atr[i]
        if i < 14 or atr <= 0: journal.append(dict(jour=jour, motif="pas assez de bougies pour l'ATR")); continue
        if c == o: journal.append(dict(jour=jour, motif="1re bougie plate")); continue
        if i + 4 >= len(d) or d.time[i + 4] - d.time[i] > pd.Timedelta(minutes=90):
            journal.append(dict(jour=jour, motif="bougies suivantes manquantes (pas encore fermees ?)")); continue
        s = 1 if c > o else -1; e = c; dist = atr; sl = e - s * dist; x = None; motif = "1 h"
        for j in range(1, 5):
            if (s == 1 and d.low[i + j] <= sl) or (s == -1 and d.high[i + j] >= sl): x = sl; motif = "stop"; break
        if x is None: x = d.close[i + j]
        sp_in, sp_out = d.sp[i], d.sp[i + j]
        pe = e + (sp_in if s > 0 else 0); px = x + (0 if s > 0 else sp_out)
        R = s * (px - pe) / dist
        out.append(dict(jour=jour, sens="achat" if s > 0 else "vente", entree_serveur=d.time[i] + pd.Timedelta(minutes=15),
                        sortie_serveur=d.time[i + j] + pd.Timedelta(minutes=15), prix_entree=round(e, 2), stop=round(sl, 2),
                        prix_sortie=round(x, 2), motif_sortie=motif, R=round(R, 3), eur100=round(R * 100, 2), eur200=round(R * 200, 2)))
    return pd.DataFrame(out), pd.DataFrame(journal)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("fichiers", nargs="+")
    ap.add_argument("--point", type=float, default=0.01); ap.add_argument("--sortie", default=".")
    a = ap.parse_args()
    d = charge(a.fichiers, a.point); T, J = simule(d)
    cols = ["jour", "sens", "entree_paris", "sortie_paris", "prix_entree", "stop", "prix_sortie", "motif_sortie", "R", "eur100", "eur200"]
    if len(T):
        for c in ("entree", "sortie"):
            T[f"{c}_paris"] = paris(T[f"{c}_serveur"]).dt.strftime("%d/%m/%Y %H:%M").values
    else:
        T = pd.DataFrame(columns=cols)
    T[cols].to_csv(os.path.join(a.sortie, "ant_fantome_trades.csv"), index=False)
    J.to_csv(os.path.join(a.sortie, "ant_fantome_journal.csv"), index=False)
    jours = T.groupby("jour").agg(trades=("R", "size"), gagnants=("R", lambda x: int((x > 0).sum())),
                                  perdants=("R", lambda x: int((x <= 0).sum())), eur100=("eur100", "sum"), eur200=("eur200", "sum")).round(2)
    jours.to_csv(os.path.join(a.sortie, "ant_fantome_jours.csv"))
    print(f"bougies : {d.time.iloc[0]} -> {d.time.iloc[-1]} (serveur), {len(d)} bougies")
    print(T[cols].to_string(index=False)); print(jours.to_string())
    if len(J): print(J.to_string(index=False))
    print(f"TOTAL : {len(T)} trades, {int((T.R > 0).sum())} gagnants, {int((T.R <= 0).sum())} perdants, "
          f"{T.eur100.sum():+.2f} EUR a 100 EUR, {T.eur200.sum():+.2f} EUR a 200 EUR")

if __name__ == "__main__":
    main()
