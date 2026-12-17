# Scalping : est-ce qu'on peut en faire une amélioration du bot ? (06/11/2026)

**Verdict en une ligne : non, pas avec MetaQuotes-Demo et ces marchés. Les coûts mangent 2 à 10 fois l'avantage brut des trades courts. Une seule piste survit, et elle est trop faible pour l'intégrer.**

Démo v1.09 non touchée, rien poussé sur GitHub, aucun accès au PC. Heures en heure de Paris.

## 1. Ce que dit la recherche (fait vérifié, sources publiques)

- Les traders particuliers en forex perdent en moyenne, et plus ils tradent souvent, plus ils perdent : le coût du spread se paie à chaque trade (Abbey & Doukas, *Do Currency Traders Make Money?* ; Nottingham Trent, *The Retail FX Trader: Random Trading and the Negative Sum Game*).
- Les brokers européens doivent afficher la part de comptes CFD perdants : en général entre 70 % et 89 % (règle ESMA, fait vérifié).
- Le scalping qui gagne vraiment est fait par des sociétés à haute fréquence, avec des coûts quasi nuls et des serveurs à côté de la bourse. Un robot MT5 chez un broker démo n'a aucun de ces avantages (mon avis).

## 2. La barrière des coûts (mesurée sur nos données 2025-2026)

Part d'un mouvement « normal » mangée par le spread. Spread de l'export MT5 (optimiste : c'est souvent le spread le plus bas de la bougie). Les valeurs 5 min et 1 min sont des estimations (racine du temps).

| Marché | Spread | Bougie 15 min | Coût en 15 min | Coût en 5 min | Coût en 1 min |
|---|---|---|---|---|---|
| Or (XAUUSD) | 0,05 | 9,7 $ | 0,5 % | 0,9 % | 2,0 % |
| DAX (DE40) | 0,5 | 43 pts | 1,2 % | 2,0 % | 4,5 % |
| EURUSD | 0,1 pip | 8 pips | 1,2 % | 2,1 % | 4,7 % |
| Dow (US30) | 1,0 | 66 pts | 1,5 % | 2,6 % | 5,9 % |
| GBPUSD | — | — | 3,0 % | 5,2 % | 11,6 % |
| S&P 500 | 0,4 | 9,8 pts | 4,1 % | 7,1 % | 15,8 % |
| Nasdaq | 2,2 | 49 pts | 4,5 % | 7,8 % | 17,5 % |
| Argent, AUDUSD, USDCHF, EURGBP, EURCHF | — | — | 8 à 26 % | 13 à 46 % | 30 à 102 % |

Plus le trade est court, plus le coût pèse. En 1 minute, sur EURCHF, le spread est plus grand que le mouvement moyen.

## 3. Le test : 6 stratégies de scalping classiques, 198 combinaisons

Bougies 15 min, sortie après 15, 30 ou 60 min (ou au stop), stop à 0,5 ou 1 ATR, 100 € de risque par trade. Choix sur 2022-2024, contrôle sur **01/2025 → 02/11/2026 (mois non vus)**, comparaison au hasard. Coûts « prudents » = table du projet × 1,2 (celle qu'on utilise partout).

| Stratégie (stop 1 ATR, couts prudents) | Trades/jour | Avantage brut par trade | Coût par trade | Net par trade |
|---|---|---|---|---|
| RSI 2 retour à la moyenne (indices, or, EURUSD, GBPUSD) | 16 à 19 | +0,05 à +0,11 R | 0,29 à 0,38 R | −0,18 à −0,31 R |
| Grosse bougie, on suit | 15 à 17 | 0 à +0,05 R | 0,20 R | −0,15 à −0,20 R |
| Grosse bougie, on joue le retour | 15 à 17 | +0,03 à +0,05 R | 0,20 R | −0,16 R |
| « Scalper de nuit » Bollinger 0h-7h (forex, or) | 11 à 14 | +0,03 à +0,05 R | 0,38 R | −0,33 R |
| Ouverture US 15h30, on suit (3 indices) | 2,8 | +0,04 à +0,30 R | 0,18 R | voir plus bas |
| Ouverture DAX 9h, on joue le retour | 1 | ≈ 0 | 0,12 R | −0,13 R |

Exemple chiffré : RSI 2 sur 15 min = **−102 917 € sur les mois non vus**, à 19 trades par jour. Les grosses pertes viennent toutes des coûts : il y a un petit avantage brut, mais le spread est 3 à 7 fois plus gros.

Même avec le spread optimiste de l'export, 13 combinaisons sur 198 gagnent sur les deux périodes, ce qui est proche du hasard. Avec les coûts prudents, **il n'en reste qu'une**.

Piège trouvé et retiré : un trade Dow du 06/01/2025 à +65 000 € venait d'une bougie cassée (ATR presque nul après les fêtes). Sans ce filtre, « Ouverture US » paraissait gagner +56 000 €. C'était faux.

## 4. La seule piste : ouverture du Nasdaq, on suit la 1re bougie

Règle : à 15h45 (Paris), on suit le sens de la bougie 15h30-15h45 du Nasdaq (USTECH100M). Stop à 1 ATR 15 min, sortie au plus tard 1 h après. 1 trade par jour, achat ou vente.

- 2022-2024 : +8 798 €. Mois non vus (01/2025 → 02/11/2026) : **+3 119 €**, soit environ +1 700 € par an à 100 €/trade (fait mesuré).
- 429 trades, **119 gagnants, 310 perdants** (28 %). Un perdant coûte en moyenne −107 €, un gagnant rapporte en moyenne +304 €.
- 42 semaines gagnantes sur 95. Pire creux : −5 128 €.
- Contre le hasard (même trades, sens au hasard) : p = 0,085. **Ce n'est pas assez net** (on veut moins de 0,05).
- Le meilleur trade fait +1 668 € à lui seul ; sans lui, il reste environ +1 450 €.
- Les réglages voisins tiennent plutôt bien (13 sur 16 positifs sur les mois non vus), mais c'est le meilleur de 198 essais : il y a un risque de chance.
- Ce n'est pas du vrai scalping : le trade dure de 15 min à 1 h (médiane 15 min, parce que le stop est touché vite).

**Mon avis : on ne l'intègre pas au bot pour l'instant.** C'est trop faible, pas assez différent du hasard, et le gain (+1 700 €/an) est 7 fois plus petit que celui des lignes actuelles (+11 510 €/an pour la v1.10). On peut la garder en observation.

## 5. Et avec des données 1 minute ou 5 minutes ?

Un vrai scalping (trades de 1 à 10 min) demande ces données. On peut les exporter depuis MT5 sur ton PC (le script `sans_yen/ExportM5.mq5` existe déjà, un ExportM1 se fait en 2 minutes), avec ton accord et en te prévenant avant.

Je suis franc : je ne m'attends pas à mieux. En 5 min, le coût double par rapport au 15 min, et en 1 min il est 4 fois plus gros, alors que l'avantage brut mesuré est déjà inférieur au coût en 15 min. Les seuls marchés où ça vaudrait un essai sont **l'or et le DAX** (les moins chers).

Ce qui changerait vraiment la donne : un broker à spread brut + commission (type compte ECN). Ça sort du cadre « gratuit, démo MetaQuotes ».

## 6. Ce que je propose à la place (mon avis)

1. Garder les trades longs actuels (c'est là qu'est l'avantage, cf. test limite de durée : couper à 30 min fait passer +11 510 € à +356 €).
2. Si tu veux plus d'action sans perdre d'argent : ajouter des lignes **qui durent quelques heures** sur l'or et le DAX, pas des lignes de quelques minutes.
3. Option : export M5 de l'or et du DAX pour un dernier test scalping, si tu y tiens.

## Fichiers

- `scalping/couts.py`, `scalping/couts_spread.csv` : barrière des coûts.
- `scalping/scalp_m15.py`, `scalping/scalp_m15_grille.csv`, `scalping/scalp_m15_trades.pkl` : les 198 combinaisons.
- `scalping/nasdaq_ouverture.py`, `scalping/nasdaq_ouverture_trades_2025_2026.csv`, `scalping/nasdaq_ouverture_semaines.csv` : la piste Nasdaq.

## Annexe A : piste Nasdaq, semaine par semaine (mois non vus, 100 € par trade)

| Semaine du | Trades | Gagnants | Perdants | Total |
|---|---|---|---|---|
| 06/01/2025 | 1 | 0 | 1 | -105 € |
| 13/01/2025 | 1 | 0 | 1 | -106 € |
| 20/01/2025 | 5 | 1 | 4 | +12 € |
| 27/01/2025 | 4 | 1 | 3 | -128 € |
| 03/02/2025 | 4 | 1 | 3 | +126 € |
| 10/02/2025 | 4 | 0 | 4 | -444 € |
| 17/02/2025 | 5 | 2 | 3 | +674 € |
| 24/02/2025 | 5 | 2 | 3 | +1200 € |
| 03/03/2025 | 5 | 0 | 5 | -527 € |
| 10/03/2025 | 5 | 3 | 2 | +431 € |
| 17/03/2025 | 5 | 1 | 4 | -389 € |
| 24/03/2025 | 5 | 0 | 5 | -483 € |
| 31/03/2025 | 4 | 0 | 4 | -422 € |
| 07/04/2025 | 3 | 1 | 2 | -168 € |
| 14/04/2025 | 2 | 0 | 2 | -211 € |
| 21/04/2025 | 5 | 2 | 3 | +390 € |
| 28/04/2025 | 5 | 1 | 4 | -232 € |
| 05/05/2025 | 5 | 2 | 3 | +9 € |
| 12/05/2025 | 5 | 1 | 4 | +4 € |
| 19/05/2025 | 5 | 2 | 3 | +12 € |
| 26/05/2025 | 4 | 1 | 3 | -132 € |
| 02/06/2025 | 5 | 1 | 4 | -252 € |
| 09/06/2025 | 5 | 1 | 4 | -319 € |
| 16/06/2025 | 4 | 2 | 2 | +415 € |
| 23/06/2025 | 5 | 2 | 3 | +414 € |
| 30/06/2025 | 5 | 3 | 2 | +530 € |
| 07/07/2025 | 5 | 1 | 4 | -116 € |
| 14/07/2025 | 5 | 2 | 3 | -63 € |
| 21/07/2025 | 5 | 4 | 1 | +1208 € |
| 28/07/2025 | 4 | 0 | 4 | -455 € |
| 04/08/2025 | 5 | 2 | 3 | +280 € |
| 11/08/2025 | 5 | 0 | 5 | -570 € |
| 18/08/2025 | 4 | 1 | 3 | +781 € |
| 25/08/2025 | 5 | 1 | 4 | +218 € |
| 01/09/2025 | 5 | 3 | 2 | +966 € |
| 08/09/2025 | 5 | 0 | 5 | -570 € |
| 15/09/2025 | 5 | 2 | 3 | +205 € |
| 22/09/2025 | 4 | 1 | 3 | -191 € |
| 29/09/2025 | 5 | 2 | 3 | -137 € |
| 06/10/2025 | 5 | 1 | 4 | -149 € |
| 13/10/2025 | 5 | 0 | 5 | -532 € |
| 20/10/2025 | 4 | 2 | 2 | +434 € |
| 27/10/2025 | 5 | 1 | 4 | -271 € |
| 03/11/2025 | 5 | 1 | 4 | -148 € |
| 10/11/2025 | 5 | 2 | 3 | +303 € |
| 17/11/2025 | 4 | 1 | 3 | +113 € |
| 24/11/2025 | 5 | 1 | 4 | +18 € |
| 01/12/2025 | 5 | 1 | 4 | -6 € |
| 08/12/2025 | 4 | 0 | 4 | -439 € |
| 15/12/2025 | 5 | 1 | 4 | +95 € |
| 22/12/2025 | 4 | 0 | 4 | -464 € |
| 29/12/2025 | 4 | 1 | 3 | -170 € |
| 05/01/2026 | 5 | 1 | 4 | -166 € |
| 12/01/2026 | 5 | 2 | 3 | +658 € |
| 19/01/2026 | 5 | 2 | 3 | +829 € |
| 26/01/2026 | 4 | 1 | 3 | -254 € |
| 02/02/2026 | 5 | 1 | 4 | -39 € |
| 09/02/2026 | 5 | 1 | 4 | +351 € |
| 16/02/2026 | 5 | 0 | 5 | -533 € |
| 23/02/2026 | 5 | 3 | 2 | +1913 € |
| 02/03/2026 | 5 | 1 | 4 | -221 € |
| 09/03/2026 | 5 | 3 | 2 | +297 € |
| 16/03/2026 | 5 | 2 | 3 | -168 € |
| 23/03/2026 | 1 | 0 | 1 | -104 € |
| 30/03/2026 | 4 | 3 | 1 | +596 € |
| 13/04/2026 | 3 | 1 | 2 | -211 € |
| 20/04/2026 | 4 | 0 | 4 | -432 € |
| 27/04/2026 | 5 | 2 | 3 | -113 € |
| 04/05/2026 | 5 | 2 | 3 | +246 € |
| 11/05/2026 | 5 | 0 | 5 | -529 € |
| 18/05/2026 | 5 | 0 | 5 | -524 € |
| 25/05/2026 | 5 | 1 | 4 | +136 € |
| 01/06/2026 | 5 | 1 | 4 | -237 € |
| 08/06/2026 | 4 | 0 | 4 | -416 € |
| 15/06/2026 | 5 | 3 | 2 | +82 € |
| 22/06/2026 | 5 | 2 | 3 | +227 € |
| 29/06/2026 | 5 | 1 | 4 | +15 € |
| 06/07/2026 | 5 | 3 | 2 | +1036 € |
| 13/07/2026 | 5 | 0 | 5 | -525 € |
| 20/07/2026 | 5 | 2 | 3 | +95 € |
| 27/07/2026 | 4 | 1 | 3 | +52 € |
| 03/08/2026 | 5 | 3 | 2 | +775 € |
| 10/08/2026 | 5 | 1 | 4 | +317 € |
| 17/08/2026 | 5 | 2 | 3 | -36 € |
| 24/08/2026 | 5 | 0 | 5 | -533 € |
| 31/08/2026 | 5 | 0 | 5 | -534 € |
| 07/09/2026 | 5 | 2 | 3 | -158 € |
| 14/09/2026 | 5 | 2 | 3 | -30 € |
| 21/09/2026 | 5 | 3 | 2 | +1131 € |
| 28/09/2026 | 5 | 2 | 3 | -114 € |
| 05/10/2026 | 5 | 0 | 5 | -534 € |
| 12/10/2026 | 2 | 1 | 1 | +116 € |
| 19/10/2026 | 5 | 1 | 4 | -130 € |
| 26/10/2026 | 4 | 2 | 2 | +254 € |
| 02/11/2026 | 1 | 0 | 1 | -105 € |

## Annexe B : piste Nasdaq, chaque trade (1 par jour au maximum)

| Jour (Paris) | Sens | Durée | Gain/perte |
|---|---|---|---|
| 08/01/2025 15h30 | achat | 15 min | -105 € |
| 13/01/2025 15h30 | achat | 15 min | -106 € |
| 20/01/2025 15h30 | achat | 15 min | -108 € |
| 21/01/2025 15h30 | vente | 15 min | -109 € |
| 22/01/2025 15h30 | achat | 60 min | +454 € |
| 23/01/2025 15h30 | achat | 15 min | -112 € |
| 24/01/2025 15h30 | vente | 15 min | -113 € |
| 27/01/2025 15h30 | achat | 60 min | +195 € |
| 28/01/2025 15h30 | vente | 15 min | -106 € |
| 29/01/2025 15h30 | vente | 15 min | -109 € |
| 30/01/2025 15h30 | vente | 15 min | -107 € |
| 03/02/2025 15h30 | achat | 15 min | -106 € |
| 04/02/2025 15h30 | achat | 60 min | +452 € |
| 05/02/2025 15h30 | achat | 15 min | -110 € |
| 06/02/2025 15h30 | achat | 30 min | -111 € |
| 10/02/2025 15h30 | achat | 15 min | -113 € |
| 11/02/2025 15h30 | achat | 30 min | -111 € |
| 13/02/2025 15h30 | achat | 15 min | -108 € |
| 14/02/2025 15h30 | vente | 15 min | -112 € |
| 17/02/2025 15h30 | vente | 15 min | -121 € |
| 18/02/2025 15h30 | vente | 60 min | +291 € |
| 19/02/2025 15h30 | vente | 60 min | -43 € |
| 20/02/2025 15h30 | vente | 60 min | +660 € |
| 21/02/2025 15h30 | vente | 15 min | -112 € |
| 24/02/2025 15h30 | vente | 60 min | +927 € |
| 25/02/2025 15h30 | vente | 60 min | +596 € |
| 26/02/2025 15h30 | vente | 15 min | -109 € |
| 27/02/2025 15h30 | vente | 15 min | -107 € |
| 28/02/2025 15h30 | achat | 15 min | -106 € |
| 03/03/2025 15h30 | vente | 15 min | -107 € |
| 04/03/2025 15h30 | vente | 15 min | -104 € |
| 05/03/2025 15h30 | achat | 15 min | -105 € |
| 06/03/2025 15h30 | vente | 15 min | -105 € |
| 07/03/2025 15h30 | achat | 30 min | -105 € |
| 10/03/2025 15h30 | vente | 60 min | -104 € |
| 11/03/2025 15h30 | achat | 60 min | +234 € |
| 12/03/2025 15h30 | vente | 60 min | -104 € |
| 13/03/2025 15h30 | vente | 60 min | +108 € |
| 14/03/2025 15h30 | achat | 60 min | +297 € |
| 17/03/2025 15h30 | achat | 15 min | -104 € |
| 18/03/2025 15h30 | vente | 60 min | +30 € |
| 19/03/2025 15h30 | vente | 30 min | -106 € |
| 20/03/2025 15h30 | achat | 15 min | -104 € |
| 21/03/2025 15h30 | vente | 15 min | -105 € |
| 24/03/2025 15h30 | vente | 30 min | -108 € |
| 25/03/2025 15h30 | achat | 60 min | -59 € |
| 26/03/2025 15h30 | vente | 45 min | -106 € |
| 27/03/2025 15h30 | achat | 60 min | -105 € |
| 28/03/2025 15h30 | achat | 15 min | -104 € |
| 31/03/2025 15h30 | vente | 15 min | -107 € |
| 01/04/2025 15h30 | achat | 30 min | -106 € |
| 02/04/2025 15h30 | achat | 30 min | -107 € |
| 04/04/2025 15h30 | vente | 15 min | -102 € |
| 07/04/2025 15h30 | vente | 15 min | -102 € |
| 08/04/2025 15h30 | vente | 15 min | -103 € |
| 09/04/2025 15h30 | achat | 60 min | +36 € |
| 14/04/2025 15h30 | vente | 15 min | -105 € |
| 15/04/2025 15h30 | achat | 45 min | -106 € |
| 21/04/2025 15h30 | vente | 15 min | -107 € |
| 22/04/2025 15h30 | achat | 60 min | +318 € |
| 23/04/2025 15h30 | achat | 45 min | -106 € |
| 24/04/2025 15h30 | achat | 60 min | +390 € |
| 25/04/2025 15h30 | vente | 30 min | -105 € |
| 28/04/2025 15h30 | achat | 15 min | -109 € |
| 29/04/2025 15h30 | achat | 60 min | +196 € |
| 30/04/2025 15h30 | vente | 30 min | -105 € |
| 01/05/2025 15h30 | vente | 15 min | -108 € |
| 02/05/2025 15h30 | achat | 15 min | -106 € |
| 05/05/2025 15h30 | achat | 60 min | +169 € |
| 06/05/2025 15h30 | achat | 15 min | -108 € |
| 07/05/2025 15h30 | achat | 15 min | -107 € |
| 08/05/2025 15h30 | vente | 60 min | +163 € |
| 09/05/2025 15h30 | vente | 15 min | -108 € |
| 12/05/2025 15h30 | vente | 15 min | -106 € |
| 13/05/2025 15h30 | achat | 60 min | +436 € |
| 14/05/2025 15h30 | achat | 15 min | -109 € |
| 15/05/2025 15h30 | achat | 15 min | -107 € |
| 16/05/2025 15h30 | vente | 15 min | -109 € |
| 19/05/2025 15h30 | achat | 60 min | +266 € |
| 20/05/2025 15h30 | vente | 60 min | -110 € |
| 21/05/2025 15h30 | achat | 60 min | +66 € |
| 22/05/2025 15h30 | vente | 15 min | -106 € |
| 23/05/2025 15h30 | achat | 15 min | -104 € |
| 27/05/2025 15h30 | vente | 15 min | -108 € |
| 28/05/2025 15h30 | achat | 15 min | -111 € |
| 29/05/2025 15h30 | vente | 60 min | +192 € |
| 30/05/2025 15h30 | vente | 30 min | -106 € |
| 02/06/2025 15h30 | achat | 15 min | -108 € |
| 03/06/2025 15h30 | achat | 60 min | +181 € |
| 04/06/2025 15h30 | achat | 30 min | -110 € |
| 05/06/2025 15h30 | vente | 60 min | -108 € |
| 06/06/2025 15h30 | achat | 15 min | -108 € |
| 09/06/2025 15h30 | vente | 15 min | -113 € |
| 10/06/2025 15h30 | achat | 60 min | +118 € |
| 11/06/2025 15h30 | vente | 15 min | -110 € |
| 12/06/2025 15h30 | achat | 15 min | -107 € |
| 13/06/2025 15h30 | achat | 15 min | -107 € |
| 16/06/2025 15h30 | achat | 60 min | +486 € |
| 17/06/2025 15h30 | vente | 15 min | -108 € |
| 18/06/2025 15h30 | vente | 15 min | -110 € |
| 19/06/2025 15h30 | vente | 60 min | +147 € |
| 23/06/2025 15h30 | achat | 60 min | +425 € |
| 24/06/2025 15h30 | achat | 15 min | -109 € |
| 25/06/2025 15h30 | achat | 15 min | -116 € |
| 26/06/2025 15h30 | vente | 15 min | -112 € |
| 27/06/2025 15h30 | achat | 60 min | +326 € |
| 30/06/2025 15h30 | vente | 30 min | -114 € |
| 01/07/2025 15h30 | vente | 15 min | -112 € |
| 02/07/2025 15h30 | achat | 60 min | +298 € |
| 03/07/2025 15h30 | achat | 60 min | +384 € |
| 04/07/2025 15h30 | achat | 60 min | +74 € |
| 07/07/2025 15h30 | achat | 15 min | -112 € |
| 08/07/2025 15h30 | vente | 60 min | -112 € |
| 09/07/2025 15h30 | achat | 60 min | -113 € |
| 10/07/2025 15h30 | vente | 60 min | +332 € |
| 11/07/2025 15h30 | vente | 15 min | -110 € |
| 14/07/2025 15h30 | vente | 15 min | -112 € |
| 15/07/2025 15h30 | vente | 30 min | -111 € |
| 16/07/2025 15h30 | vente | 60 min | +40 € |
| 17/07/2025 15h30 | achat | 60 min | +235 € |
| 18/07/2025 15h30 | vente | 15 min | -116 € |
| 21/07/2025 15h30 | achat | 60 min | +482 € |
| 22/07/2025 15h30 | vente | 60 min | +372 € |
| 23/07/2025 15h30 | vente | 60 min | +135 € |
| 24/07/2025 15h30 | vente | 15 min | -114 € |
| 25/07/2025 15h30 | achat | 60 min | +333 € |
| 28/07/2025 15h30 | achat | 45 min | -115 € |
| 29/07/2025 15h30 | achat | 15 min | -119 € |
| 30/07/2025 15h30 | achat | 15 min | -115 € |
| 01/08/2025 15h30 | vente | 45 min | -106 € |
| 04/08/2025 15h30 | achat | 60 min | +137 € |
| 05/08/2025 15h30 | achat | 30 min | -111 € |
| 06/08/2025 15h30 | achat | 15 min | -110 € |
| 07/08/2025 15h30 | achat | 15 min | -111 € |
| 08/08/2025 15h30 | achat | 60 min | +474 € |
| 11/08/2025 15h30 | achat | 15 min | -114 € |
| 12/08/2025 15h30 | achat | 15 min | -108 € |
| 13/08/2025 15h30 | achat | 15 min | -116 € |
| 14/08/2025 15h30 | achat | 15 min | -119 € |
| 15/08/2025 15h30 | vente | 30 min | -114 € |
| 18/08/2025 15h30 | achat | 15 min | -112 € |
| 19/08/2025 15h30 | vente | 30 min | -114 € |
| 20/08/2025 15h30 | vente | 60 min | +1116 € |
| 21/08/2025 15h30 | vente | 30 min | -109 € |
| 25/08/2025 15h30 | vente | 15 min | -115 € |
| 26/08/2025 15h30 | achat | 15 min | -113 € |
| 27/08/2025 15h30 | vente | 15 min | -115 € |
| 28/08/2025 15h30 | achat | 15 min | -111 € |
| 29/08/2025 15h30 | vente | 60 min | +672 € |
| 01/09/2025 15h30 | achat | 60 min | +31 € |
| 02/09/2025 15h30 | achat | 60 min | +73 € |
| 03/09/2025 15h30 | vente | 15 min | -110 € |
| 04/09/2025 15h30 | achat | 15 min | -111 € |
| 05/09/2025 15h30 | vente | 60 min | +1083 € |
| 08/09/2025 15h30 | achat | 15 min | -115 € |
| 09/09/2025 15h30 | achat | 15 min | -114 € |
| 10/09/2025 15h30 | vente | 15 min | -112 € |
| 11/09/2025 15h30 | vente | 15 min | -111 € |
| 12/09/2025 15h30 | vente | 15 min | -118 € |
| 15/09/2025 15h30 | achat | 60 min | +317 € |
| 16/09/2025 15h30 | vente | 60 min | +225 € |
| 17/09/2025 15h30 | vente | 15 min | -115 € |
| 18/09/2025 15h30 | vente | 15 min | -109 € |
| 19/09/2025 15h30 | vente | 15 min | -113 € |
| 23/09/2025 15h30 | vente | 15 min | -118 € |
| 24/09/2025 15h30 | vente | 60 min | +143 € |
| 25/09/2025 15h30 | vente | 15 min | -109 € |
| 26/09/2025 15h30 | achat | 30 min | -108 € |
| 29/09/2025 15h30 | achat | 60 min | +180 € |
| 30/09/2025 15h30 | vente | 60 min | +22 € |
| 01/10/2025 15h30 | achat | 15 min | -109 € |
| 02/10/2025 15h30 | vente | 15 min | -116 € |
| 03/10/2025 15h30 | achat | 15 min | -114 € |
| 06/10/2025 15h30 | vente | 15 min | -111 € |
| 07/10/2025 15h30 | achat | 30 min | -113 € |
| 08/10/2025 15h30 | achat | 60 min | +302 € |
| 09/10/2025 15h30 | vente | 15 min | -114 € |
| 10/10/2025 15h30 | achat | 15 min | -113 € |
| 13/10/2025 15h30 | vente | 15 min | -105 € |
| 14/10/2025 15h30 | vente | 15 min | -105 € |
| 15/10/2025 15h30 | vente | 15 min | -109 € |
| 16/10/2025 15h30 | achat | 15 min | -108 € |
| 17/10/2025 15h30 | vente | 15 min | -104 € |
| 20/10/2025 15h30 | achat | 60 min | +435 € |
| 21/10/2025 15h30 | vente | 45 min | -113 € |
| 22/10/2025 15h30 | vente | 15 min | -110 € |
| 23/10/2025 15h30 | achat | 60 min | +222 € |
| 27/10/2025 15h30 | achat | 15 min | -110 € |
| 28/10/2025 15h30 | vente | 30 min | -110 € |
| 29/10/2025 15h30 | vente | 60 min | +160 € |
| 30/10/2025 15h30 | achat | 15 min | -104 € |
| 31/10/2025 15h30 | achat | 60 min | -107 € |
| 03/11/2025 15h30 | vente | 60 min | +278 € |
| 04/11/2025 15h30 | achat | 15 min | -107 € |
| 05/11/2025 15h30 | vente | 15 min | -107 € |
| 06/11/2025 15h30 | vente | 15 min | -107 € |
| 07/11/2025 15h30 | vente | 15 min | -105 € |
| 10/11/2025 15h30 | achat | 15 min | -109 € |
| 11/11/2025 15h30 | achat | 15 min | -109 € |
| 12/11/2025 15h30 | vente | 60 min | +191 € |
| 13/11/2025 15h30 | vente | 15 min | -106 € |
| 14/11/2025 15h30 | achat | 60 min | +436 € |
| 17/11/2025 15h30 | achat | 30 min | -105 € |
| 18/11/2025 15h30 | vente | 15 min | -104 € |
| 19/11/2025 15h30 | achat | 60 min | +428 € |
| 20/11/2025 15h30 | achat | 30 min | -105 € |
| 24/11/2025 15h30 | achat | 60 min | +362 € |
| 25/11/2025 15h30 | vente | 15 min | -106 € |
| 26/11/2025 15h30 | achat | 15 min | -108 € |
| 27/11/2025 15h30 | vente | 60 min | -16 € |
| 28/11/2025 15h30 | vente | 15 min | -114 € |
| 01/12/2025 15h30 | vente | 15 min | -107 € |
| 02/12/2025 15h30 | achat | 15 min | -110 € |
| 03/12/2025 15h30 | vente | 30 min | -106 € |
| 04/12/2025 15h30 | vente | 60 min | -109 € |
| 05/12/2025 15h30 | achat | 60 min | +426 € |
| 08/12/2025 15h30 | achat | 15 min | -113 € |
| 09/12/2025 15h30 | vente | 30 min | -110 € |
| 10/12/2025 15h30 | vente | 15 min | -109 € |
| 11/12/2025 15h30 | vente | 45 min | -108 € |
| 15/12/2025 15h30 | vente | 15 min | -112 € |
| 16/12/2025 15h30 | achat | 15 min | -106 € |
| 17/12/2025 15h30 | vente | 60 min | +527 € |
| 18/12/2025 15h30 | vente | 15 min | -107 € |
| 19/12/2025 15h30 | achat | 45 min | -107 € |
| 22/12/2025 15h30 | vente | 15 min | -114 € |
| 23/12/2025 15h30 | achat | 15 min | -112 € |
| 24/12/2025 15h30 | vente | 15 min | -121 € |
| 26/12/2025 15h30 | achat | 15 min | -117 € |
| 29/12/2025 15h30 | achat | 15 min | -109 € |
| 30/12/2025 15h30 | vente | 15 min | -113 € |
| 31/12/2025 15h30 | vente | 60 min | +164 € |
| 02/01/2026 15h30 | achat | 30 min | -112 € |
| 05/01/2026 15h30 | vente | 15 min | -109 € |
| 06/01/2026 15h30 | achat | 60 min | +274 € |
| 07/01/2026 15h30 | achat | 30 min | -113 € |
| 08/01/2026 15h30 | vente | 15 min | -110 € |
| 09/01/2026 15h30 | achat | 15 min | -108 € |
| 12/01/2026 15h30 | achat | 60 min | +129 € |
| 13/01/2026 15h30 | achat | 15 min | -108 € |
| 14/01/2026 15h30 | vente | 15 min | -108 € |
| 15/01/2026 15h30 | achat | 15 min | -109 € |
| 16/01/2026 15h30 | vente | 60 min | +854 € |
| 19/01/2026 15h30 | vente | 15 min | -108 € |
| 20/01/2026 15h30 | achat | 15 min | -106 € |
| 21/01/2026 15h30 | achat | 60 min | +513 € |
| 22/01/2026 15h30 | vente | 60 min | -11 € |
| 23/01/2026 15h30 | achat | 60 min | +541 € |
| 26/01/2026 15h30 | achat | 60 min | +73 € |
| 27/01/2026 15h30 | vente | 15 min | -113 € |
| 28/01/2026 15h30 | achat | 15 min | -109 € |
| 30/01/2026 15h30 | achat | 15 min | -105 € |
| 02/02/2026 15h30 | achat | 60 min | +385 € |
| 03/02/2026 15h30 | vente | 15 min | -110 € |
| 04/02/2026 15h30 | vente | 15 min | -106 € |
| 05/02/2026 15h30 | achat | 15 min | -104 € |
| 06/02/2026 15h30 | achat | 15 min | -104 € |
| 09/02/2026 15h30 | achat | 15 min | -106 € |
| 10/02/2026 15h30 | vente | 15 min | -108 € |
| 11/02/2026 15h30 | vente | 15 min | -106 € |
| 12/02/2026 15h30 | vente | 60 min | +775 € |
| 13/02/2026 15h30 | vente | 15 min | -104 € |
| 16/02/2026 15h30 | vente | 15 min | -109 € |
| 17/02/2026 15h30 | achat | 15 min | -105 € |
| 18/02/2026 15h30 | achat | 15 min | -107 € |
| 19/02/2026 15h30 | achat | 15 min | -106 € |
| 20/02/2026 15h30 | achat | 15 min | -106 € |
| 23/02/2026 15h30 | vente | 15 min | -108 € |
| 24/02/2026 15h30 | achat | 15 min | -108 € |
| 25/02/2026 15h30 | achat | 60 min | +103 € |
| 26/02/2026 15h30 | vente | 60 min | +1668 € |
| 27/02/2026 15h30 | achat | 60 min | +357 € |
| 02/03/2026 15h30 | achat | 60 min | +197 € |
| 03/03/2026 15h30 | vente | 15 min | -104 € |
| 04/03/2026 15h30 | vente | 15 min | -104 € |
| 05/03/2026 15h30 | achat | 45 min | -105 € |
| 06/03/2026 15h30 | vente | 15 min | -104 € |
| 09/03/2026 15h30 | achat | 60 min | +125 € |
| 10/03/2026 15h30 | achat | 60 min | +70 € |
| 11/03/2026 15h30 | achat | 30 min | -104 € |
| 12/03/2026 15h30 | achat | 30 min | -104 € |
| 13/03/2026 15h30 | vente | 60 min | +310 € |
| 16/03/2026 15h30 | vente | 15 min | -106 € |
| 17/03/2026 15h30 | achat | 30 min | -105 € |
| 18/03/2026 15h30 | achat | 60 min | +113 € |
| 19/03/2026 15h30 | achat | 60 min | -84 € |
| 20/03/2026 15h30 | achat | 60 min | +13 € |
| 27/03/2026 15h30 | vente | 15 min | -104 € |
| 30/03/2026 15h30 | vente | 60 min | +324 € |
| 31/03/2026 15h30 | achat | 60 min | +143 € |
| 01/04/2026 15h30 | achat | 60 min | +234 € |
| 02/04/2026 15h30 | vente | 15 min | -106 € |
| 15/04/2026 15h30 | vente | 15 min | -109 € |
| 16/04/2026 15h30 | vente | 60 min | +4 € |
| 17/04/2026 15h30 | achat | 15 min | -106 € |
| 20/04/2026 15h30 | vente | 15 min | -108 € |
| 21/04/2026 15h30 | vente | 15 min | -110 € |
| 22/04/2026 15h30 | vente | 30 min | -108 € |
| 23/04/2026 15h30 | achat | 15 min | -106 € |
| 27/04/2026 15h30 | vente | 60 min | +25 € |
| 28/04/2026 15h30 | achat | 15 min | -105 € |
| 29/04/2026 15h30 | vente | 15 min | -108 € |
| 30/04/2026 15h30 | vente | 60 min | +183 € |
| 01/05/2026 15h30 | achat | 15 min | -108 € |
| 04/05/2026 15h30 | achat | 60 min | +146 € |
| 05/05/2026 15h30 | achat | 30 min | -110 € |
| 06/05/2026 15h30 | achat | 15 min | -105 € |
| 07/05/2026 15h30 | vente | 15 min | -109 € |
| 08/05/2026 15h30 | achat | 60 min | +423 € |
| 11/05/2026 15h30 | achat | 15 min | -107 € |
| 12/05/2026 15h30 | achat | 15 min | -106 € |
| 13/05/2026 15h30 | vente | 45 min | -106 € |
| 14/05/2026 15h30 | achat | 15 min | -106 € |
| 15/05/2026 15h30 | vente | 15 min | -104 € |
| 18/05/2026 15h30 | vente | 15 min | -104 € |
| 19/05/2026 15h30 | achat | 30 min | -104 € |
| 20/05/2026 15h30 | achat | 15 min | -106 € |
| 21/05/2026 15h30 | vente | 15 min | -105 € |
| 22/05/2026 15h30 | achat | 15 min | -106 € |
| 25/05/2026 15h30 | achat | 30 min | -113 € |
| 26/05/2026 15h30 | achat | 60 min | +569 € |
| 27/05/2026 15h30 | vente | 15 min | -106 € |
| 28/05/2026 15h30 | vente | 15 min | -106 € |
| 29/05/2026 15h30 | achat | 45 min | -108 € |
| 01/06/2026 15h30 | achat | 15 min | -106 € |
| 02/06/2026 15h30 | vente | 15 min | -108 € |
| 03/06/2026 15h30 | vente | 30 min | -108 € |
| 04/06/2026 15h30 | vente | 15 min | -104 € |
| 05/06/2026 15h30 | vente | 60 min | +188 € |
| 08/06/2026 15h30 | vente | 60 min | -104 € |
| 09/06/2026 15h30 | achat | 15 min | -106 € |
| 10/06/2026 15h30 | achat | 15 min | -103 € |
| 11/06/2026 15h30 | vente | 30 min | -104 € |
| 15/06/2026 15h30 | achat | 60 min | +20 € |
| 16/06/2026 15h30 | achat | 45 min | -106 € |
| 17/06/2026 15h30 | vente | 60 min | +212 € |
| 18/06/2026 15h30 | vente | 15 min | -105 € |
| 19/06/2026 15h30 | achat | 60 min | +62 € |
| 22/06/2026 15h30 | vente | 15 min | -106 € |
| 23/06/2026 15h30 | achat | 60 min | +199 € |
| 24/06/2026 15h30 | vente | 15 min | -104 € |
| 25/06/2026 15h30 | vente | 60 min | +341 € |
| 26/06/2026 15h30 | vente | 15 min | -103 € |
| 29/06/2026 15h30 | achat | 15 min | -105 € |
| 30/06/2026 15h30 | achat | 60 min | +436 € |
| 01/07/2026 15h30 | vente | 15 min | -105 € |
| 02/07/2026 15h30 | achat | 45 min | -103 € |
| 03/07/2026 15h30 | achat | 30 min | -108 € |
| 06/07/2026 15h30 | achat | 60 min | +256 € |
| 07/07/2026 15h30 | vente | 60 min | +741 € |
| 08/07/2026 15h30 | achat | 30 min | -103 € |
| 09/07/2026 15h30 | achat | 15 min | -106 € |
| 10/07/2026 15h30 | achat | 60 min | +248 € |
| 13/07/2026 15h30 | vente | 15 min | -106 € |
| 14/07/2026 15h30 | achat | 30 min | -105 € |
| 15/07/2026 15h30 | vente | 30 min | -106 € |
| 16/07/2026 15h30 | vente | 30 min | -104 € |
| 17/07/2026 15h30 | vente | 15 min | -105 € |
| 20/07/2026 15h30 | achat | 15 min | -105 € |
| 21/07/2026 15h30 | vente | 30 min | -106 € |
| 22/07/2026 15h30 | achat | 60 min | +13 € |
| 23/07/2026 15h30 | achat | 15 min | -104 € |
| 24/07/2026 15h30 | vente | 60 min | +398 € |
| 27/07/2026 15h30 | vente | 15 min | -106 € |
| 28/07/2026 15h30 | vente | 60 min | -39 € |
| 29/07/2026 15h30 | achat | 15 min | -104 € |
| 30/07/2026 15h30 | achat | 60 min | +301 € |
| 03/08/2026 15h30 | achat | 60 min | +404 € |
| 04/08/2026 15h30 | achat | 60 min | +344 € |
| 05/08/2026 15h30 | achat | 15 min | -106 € |
| 06/08/2026 15h30 | achat | 60 min | +238 € |
| 07/08/2026 15h30 | achat | 15 min | -105 € |
| 10/08/2026 15h30 | vente | 15 min | -107 € |
| 11/08/2026 15h30 | vente | 30 min | -107 € |
| 12/08/2026 15h30 | vente | 15 min | -107 € |
| 13/08/2026 15h30 | achat | 60 min | +748 € |
| 14/08/2026 15h30 | achat | 15 min | -110 € |
| 17/08/2026 15h30 | vente | 15 min | -108 € |
| 18/08/2026 15h30 | vente | 60 min | +196 € |
| 19/08/2026 15h30 | vente | 60 min | +87 € |
| 20/08/2026 15h30 | achat | 15 min | -105 € |
| 21/08/2026 15h30 | vente | 15 min | -107 € |
| 24/08/2026 15h30 | vente | 15 min | -106 € |
| 25/08/2026 15h30 | achat | 15 min | -106 € |
| 26/08/2026 15h30 | achat | 30 min | -106 € |
| 27/08/2026 15h30 | achat | 15 min | -106 € |
| 28/08/2026 15h30 | achat | 15 min | -109 € |
| 31/08/2026 15h30 | vente | 15 min | -107 € |
| 01/09/2026 15h30 | vente | 15 min | -106 € |
| 02/09/2026 15h30 | vente | 45 min | -106 € |
| 03/09/2026 15h30 | achat | 30 min | -105 € |
| 04/09/2026 15h30 | vente | 15 min | -109 € |
| 07/09/2026 15h30 | achat | 60 min | +30 € |
| 08/09/2026 15h30 | vente | 15 min | -106 € |
| 09/09/2026 15h30 | achat | 60 min | +129 € |
| 10/09/2026 15h30 | achat | 15 min | -105 € |
| 11/09/2026 15h30 | achat | 15 min | -106 € |
| 14/09/2026 15h30 | achat | 60 min | +106 € |
| 15/09/2026 15h30 | achat | 30 min | -107 € |
| 16/09/2026 15h30 | achat | 60 min | +184 € |
| 17/09/2026 15h30 | vente | 15 min | -106 € |
| 18/09/2026 15h30 | achat | 15 min | -107 € |
| 21/09/2026 15h30 | achat | 60 min | +661 € |
| 22/09/2026 15h30 | achat | 60 min | +19 € |
| 23/09/2026 15h30 | vente | 60 min | +663 € |
| 24/09/2026 15h30 | achat | 15 min | -105 € |
| 25/09/2026 15h30 | achat | 30 min | -106 € |
| 28/09/2026 15h30 | vente | 15 min | -106 € |
| 29/09/2026 15h30 | vente | 15 min | -106 € |
| 30/09/2026 15h30 | achat | 60 min | +49 € |
| 01/10/2026 15h30 | vente | 60 min | +153 € |
| 02/10/2026 15h30 | achat | 15 min | -105 € |
| 05/10/2026 15h30 | achat | 15 min | -106 € |
| 06/10/2026 15h30 | achat | 60 min | -108 € |
| 07/10/2026 15h30 | vente | 15 min | -107 € |
| 08/10/2026 15h30 | vente | 30 min | -106 € |
| 09/10/2026 15h30 | vente | 60 min | -107 € |
| 12/10/2026 15h30 | vente | 60 min | +224 € |
| 13/10/2026 15h30 | achat | 60 min | -108 € |
| 19/10/2026 15h30 | vente | 30 min | -106 € |
| 20/10/2026 15h30 | vente | 15 min | -104 € |
| 21/10/2026 15h30 | vente | 15 min | -105 € |
| 22/10/2026 15h30 | achat | 15 min | -105 € |
| 23/10/2026 15h30 | achat | 60 min | +291 € |
| 26/10/2026 15h30 | achat | 60 min | +172 € |
| 27/10/2026 15h30 | achat | 60 min | +262 € |
| 28/10/2026 15h30 | vente | 60 min | -77 € |
| 29/10/2026 15h30 | vente | 60 min | -103 € |
| 02/11/2026 15h30 | vente | 30 min | -105 € |
