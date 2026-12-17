"""Ajoute la v1.13 (en demo depuis le 14/11/2026) au journal mensuel (carnet_1an.json + journal_mensuel.html).
v1.13 = v1.12 (mise par ligne, robuste/mises_par_ligne.py) + correctif N (lots calcules par le broker).
Le correctif N ne change aucune entree ni sortie : en test, la v1.13 donne les trades de la v1.12 (colonne eur_v112).
"""
import json, os, sys, numpy as np, pandas as pd
RB = sys.argv[1]
J = os.path.join(RB, "carnet_1an.json"); H = os.path.join(RB, "journal_mensuel.html")
D = json.load(open(J))
json.dump(D, open(os.path.join(RB, "carnet_1an_avant_v113.json"), "w"), ensure_ascii=False)
T = pd.read_csv(os.path.join(RB, "mises_par_ligne_trades.csv"))
tt = [["V113", r.nom, int(r.sens), r.ouv, r.ferm, float(r.eur_v112), r.semaine] for r in T.itertuples()]
tt.sort(key=lambda t: t[3])
D["trades"] = [t for t in D["trades"] if t[0] != "V113"] + tt
weeks = D["weeks"]; e = np.array([t[5] for t in tt]); W = pd.Series(0.0, index=weeks)
for t in tt:
    if t[6] in W.index: W[t[6]] += t[5]
s = dict(id="V113", nom="v1.13 (mise par ligne) : EN DÉMO",
         desc="En démo depuis le 14/11/2026 à 12h41. C'est la v1.10 (DAX, or, Bitcoin et Ethereum) avec une mise différente par ligne (v1.12) : "
              "Initial Balance or × 2,3, Bitcoin et Ethereum × 1,5, cassure de canal or × 0,9, lignes DAX et or tendance × 0,6. "
              "La mise moyenne reste la même. Plus le correctif de taille des trades sur l'or (lots calculés par le broker), qui ne change aucun trade en test.",
         trades=len(tt), gagnants=int((e > 0).sum()), perdants=int((e < 0).sum()), total=int(round(e.sum())),
         moy_trade=float(round(e.mean(), 1)), sem_pos=int(round(100 * (W > 0).mean())), moy_sem=int(round(W.mean())),
         pire_sem=int(round(W.min())), meilleure_sem=int(round(W.max())), par_jour=round(len(tt) / 256, 2),
         sans5=int(round(W.sum() - W.nlargest(5).sum())), sem_g=int((W > 0).sum()), sem_p=int((W < 0).sum()))
for x in D["summary"]:
    if x["id"] == "V110":
        x["nom"] = "v1.10 (Bitcoin et Ethereum, mise égale)"
        x["desc"] = x["desc"].replace(" Pas encore en démo.", " Jamais mise en démo seule : elle est dans la v1.13 avec une mise par ligne.")
    if x["id"] == "V109":
        x["nom"] = "v1.09 (or fermé à 22h45) : démo du 03/11 au 14/11"
D["summary"] = [x for x in D["summary"] if x["id"] != "V113"]; D["summary"].insert(0, s)
json.dump(D, open(J, "w"), ensure_ascii=False)
h = open(H).read(); a = h.index("const D=") + len("const D="); b = h.index(";\n", a)
h = h[:a] + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + h[b:]
old1 = "🔒 <b>La démo tourne avec la v1.09</b> depuis le 03/11/2026 à 16h33 (avant : v1.08 de 16h17 à 16h33, v1.07 de 15h07 à 16h17, v1.06 depuis 2h47, et « Bot de la démo v1.01 » au tout début)."
new1 = ("🔒 <b>La démo tourne avec la v1.13</b> depuis le 14/11/2026 à 12h41 (avant : v1.09 du 03/11 16h33 au 14/11, v1.08, v1.07 et v1.06 le 03/11, "
        "et « Bot de la démo v1.01 » au tout début).")
old2 = "🆕 <b>v1.10 proposée (pas en démo)</b> : la v1.09 + Bitcoin et Ethereum par les ETF FBTC et ETHE, de 16h à 21h45 à Paris, du lundi au vendredi."
new2 = ("🆕 <b>v1.13 = v1.10 + mise par ligne</b> : DAX, or, Bitcoin et Ethereum (ETF FBTC et ETHE, de 16h à 21h45 à Paris en semaine), "
        "avec plus de mise sur les lignes régulières et moins sur les autres. La v1.11 et la v1.12 sont des étapes de la v1.13 (mêmes trades en test).")
assert old1 in h and old2 in h
h = h.replace(old1, new1).replace(old2, new2)
open(H, "w").write(h)
ref = next(x for x in D["summary"] if x["id"] == "V110")
print({k: s[k] for k in ("trades", "gagnants", "perdants", "total", "moy_trade", "sem_g", "sem_p", "pire_sem", "meilleure_sem", "par_jour", "sans5")})
print("V110 :", {k: ref[k] for k in ("total", "sem_g", "sem_p", "pire_sem", "meilleure_sem")})
