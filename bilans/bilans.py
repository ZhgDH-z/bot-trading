"""Bilans quotidiens (demande d'aurele du 19/11/2026) : un bilan par jour ouvre depuis le 03/11/2026 pour la demo reelle
et le DAX fantome (200 EUR par trade). Entrees : suivi_demo/donnees/{trades,jours}.csv et dax_fantome/dax_fantome_trades.csv.
Un trade compte le jour ou il se FERME (comme le bilan de 22h30). Sorties : bilans.csv et tous_trades.csv."""
import os, pandas as pd, numpy as np
B = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(B, "..")
JOURS_FR = ["lun.", "mar.", "mer.", "jeu.", "ven.", "sam.", "dim."]
def fr(d): return f"{JOURS_FR[d.dayofweek]} {d:%d/%m}"
def date_fr(s):  # "11/11 15h39" -> Timestamp 2026
    return pd.to_datetime("2026/" + s.str.replace("/", "/", regex=False).str.split(" ").str[0].str.split("/").str[::-1].str.join("/")
                          + " " + s.str.split(" ").str[1].str.replace("h", ":"), format="%Y/%m/%d %H:%M", errors="coerce")
D = pd.read_csv(os.path.join(R, "suivi_demo", "donnees", "trades.csv"))
D["t_ouv"] = date_fr(D.ouverture); D["t_ferm"] = date_fr(D.fermeture.fillna(""))
D["jour"] = D.t_ferm.dt.normalize()
F = pd.read_csv(os.path.join(R, "dax_fantome", "dax_fantome_trades.csv"))
F["t_ouv"] = pd.to_datetime(F.entree_paris, format="%d/%m/%Y %H:%M"); F["t_ferm"] = pd.to_datetime(F.sortie_paris, format="%d/%m/%Y %H:%M")
F["jour"] = F.t_ferm.dt.normalize()
N = pd.read_csv(os.path.join(R, "suivi_demo", "donnees", "jours.csv")).set_index("date").note
fin = max(D.t_ouv.max(), F.t_ferm.max()).normalize()
jours = pd.bdate_range("2026-11-03", fin)
rows = []
for j in jours:
    d = D[D.jour == j]; f = F[F.jour == j]; enc = D[(D.t_ferm.isna()) & (D.t_ouv.dt.normalize() <= j)] if j == fin else D.iloc[0:0]
    rows.append(dict(date=j.strftime("%Y-%m-%d"), jour=fr(j), semaine=f"Semaine du {fr(j - pd.Timedelta(days=j.dayofweek))}",
        demo_trades=len(d), demo_gagnants=int((d.resultat_eur > 0).sum()), demo_perdants=int((d.resultat_eur <= 0).sum()),
        demo_eur=round(d.resultat_eur.sum(), 2), demo_100=round(d.resultat_100.sum(), 2), demo_en_cours=len(enc),
        dax_trades=len(f), dax_gagnants=int((f.eur > 0).sum()), dax_perdants=int((f.eur <= 0).sum()), dax_eur200=round(f.eur.sum(), 2),
        note=N.get(j.strftime("%Y-%m-%d"), "")))
pd.DataFrame(rows).to_csv(os.path.join(B, "bilans.csv"), index=False)
T = pd.concat([
    pd.DataFrame(dict(id=D.position.astype(str), source="Démo réelle", ligne=D.ligne_nom, marche=D.marche, sens=D.sens,
        ouverture=D.t_ouv.dt.strftime("%d/%m %H:%M"), fermeture=D.t_ferm.dt.strftime("%d/%m %H:%M").fillna("en cours"),
        jour=D.jour.dt.strftime("%Y-%m-%d").fillna(""), eur=D.resultat_eur.round(2), mise="200 € (réel, × ligne)")),
    pd.DataFrame(dict(id=["F" + str(i + 1) for i in range(len(F))], source="DAX fantôme",
        ligne=F.ligne.map({"DAX1B": "DAX 1re bougie", "DAXST": "DAX supertrend"}), marche="DE40", sens=F.sens,
        ouverture=F.t_ouv.dt.strftime("%d/%m %H:%M"), fermeture=F.t_ferm.dt.strftime("%d/%m %H:%M"),
        jour=F.jour.dt.strftime("%Y-%m-%d"), eur=F.eur.round(2), mise="200 €"))])
T.sort_values(["jour", "ouverture"], ascending=False).to_csv(os.path.join(B, "tous_trades.csv"), index=False)
print(pd.DataFrame(rows).to_string()); print(len(T), "trades")
