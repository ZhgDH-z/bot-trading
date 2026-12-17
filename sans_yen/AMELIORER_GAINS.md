# Comment améliorer nos trades et nos gains (10/11/2026)

Demande d'aurele : « regarde de quelle manière tu peux améliorer nos trades ainsi que nos gains ».
Tous les chiffres : 100 € par trade en moyenne, dernière année (03/11/2025 → 02/11/2026), heure de Paris.
Base : v1.10 / v1.11 (7 lignes, 901 trades, 408 gagnants, 490 perdants, +11 510 €).

## 1. Le plus gros manque à gagner : le robot ne tourne pas
- Depuis le lancement de la v1.09 (03/11 à 16h33), la démo a fait **0 trade en 6 jours de bourse**.
- MetaTrader n'est resté ouvert que le 03/11 jusqu'au soir et quelques heures le 06/11. Le 04/11 : 1 minute. Le 05/11 : 8 secondes. Le 09/11 : 10 secondes (16h33). Le 10/11 : 8 secondes (14h41).
- Le test attend environ 2,5 trades par jour pour la v1.09, soit une quinzaine de trades ratés, et en moyenne +36 € par jour à 100 € par trade (+72 € par jour avec les 200 € de la démo).
- Pourquoi c'est grave : sur l'année, **les 20 meilleurs trades (2 % des 901) rapportent +13 859 €, plus que le gain total (+11 510 €)**. Sans eux, l'année est perdante. Un robot éteint rate forcément une partie de ces trades.
- Simulation (jours allumés tirés au hasard, 10 000 tirages) :

| Robot allumé | Gain médian sur l'année | 5 % des cas les pires | Risque d'année perdante |
|---|---|---|---|
| 100 % des jours | +11 510 € | +11 510 € | 0 % |
| 75 % des jours | +8 644 € | +4 681 € | 0 % |
| 50 % des jours | +5 772 € | +1 488 € | 1,4 % |
| 25 % des jours | +2 816 € | −785 € | 10,3 % |

Conclusion : aucune amélioration de stratégie ne rapporte autant que de laisser MetaTrader ouvert toute la journée (PC allumé, ou serveur gratuit déjà étudié).

## 2. Nouveau, testé et retenu : une mise différente par ligne (v1.12)
Idée : on risque la même somme au total, mais plus sur les lignes régulières et moins sur les lignes en dents de scie.
Les multiplicateurs ont été choisis **uniquement sur 2023 → 02/11/2025**, puis appliqués à la dernière année, jamais vue pendant le choix.

| Ligne | Mise actuelle | Mise v1.12 | Résultat actuel | Résultat v1.12 |
|---|---|---|---|---|
| Or Initial Balance | 100 € | 230 € | +1 559 € | +3 586 € |
| Bitcoin (ETF FBTC) | 100 € | 150 € | +991 € | +1 486 € |
| Ethereum (ETF ETHE) | 100 € | 150 € | +1 255 € | +1 882 € |
| Or cassure de canal | 100 € | 90 € | +799 € | +719 € |
| DAX 1re bougie | 100 € | 60 € | +2 526 € | +1 516 € |
| DAX supertrend | 100 € | 60 € | +2 306 € | +1 384 € |
| Or tendance du jour | 100 € | 60 € | +2 074 € | +1 244 € |

| | Mise égale (actuel) | v1.12 |
|---|---|---|
| Gain sur l'année | +11 510 € | +11 817 € |
| Pire baisse du capital | −1 660 € | −1 229 € |
| Pire semaine | −1 116 € | −622 € |
| Semaines gagnantes | 29 sur 53 | 31 sur 53 |
| Trades, gagnants, perdants | 901, 408, 490 | 901, 408, 490 (mêmes trades) |

- Comparaison au hasard : en distribuant ces mêmes mises au hasard entre les 7 lignes (5 040 cas), seuls 0,7 % des cas font aussi bien.
- Robuste au réglage : avec des bornes 0,5-1,5, 0,33-3 ou 0,75-1,5, le résultat va dans le même sens à chaque fois.
- Ce que ça donne en gain : la baisse étant plus petite, on peut monter toutes les mises de 35 % pour la même pire baisse qu'aujourd'hui (−1 660 €). Le gain passe alors à **+15 958 € au lieu de +11 510 € (+4 448 €, soit +39 %)**.
- Limites, dites franchement :
  - Sur 2023-2025, la mise égale aurait gagné environ 14 % de plus au total (les lignes DAX y faisaient les plus gros gains), avec des baisses plus fortes. La v1.12 lisse, elle ne crée pas d'avantage.
  - Le bot dépend plus de l'Initial Balance or (67 trades par an). Une perte sur cette ligne coûte 2,3 fois la mise de base.
- Robot : sans_yen/DayTrader_MT5_v112.mq5 (v1.11 + multiplicateurs, magics 26111200 à 26111206). Non compilé, non déployé. Tous les multiplicateurs à 1 redonnent la v1.11.

## 3. Testé aujourd'hui et rejeté
| Idée | Avant (2023-25) | Dernière année | Verdict |
|---|---|---|---|
| Or cassure de canal : pas d'entrée après 17h | +240 € (hasard 13 %) | +437 € (hasard 1,3 %) | Petite piste, non prouvée : avec 16h elle perd 414 € sur 2023-25. En observation |
| Bitcoin / Ethereum : pas d'entrée après 18h | −660 € | +162 € | Rejeté |
| Supertrend DAX : retirer l'heure perdante (14h) | −260 € | +1 510 € | Rejeté, cette heure gagnait avant : l'heure perdante change d'une période à l'autre |
| Or cassure de canal : achats seulement ou ventes seulement | les achats gagnent | les ventes gagnent | Rejeté, le sens s'inverse |

Avec les dizaines d'idées déjà rejetées (voir JOURNAL_DES_CHANGEMENTS.md), le message est clair : il n'y a plus grand-chose à gagner en filtrant les trades. Les leviers qui restent sont la présence du robot et la taille des mises.

## 4. Taille des mises : ce que disent les chiffres
- Les gains sont proportionnels à la mise : 100 € → +11 510 €, 200 € (démo) → +23 020 €, 500 € → +57 550 €. Les baisses aussi.
- En rejouant l'année 10 000 fois avec des semaines tirées au hasard parmi les 53 : pire baisse médiane −2 129 €, −4 156 € dans 5 % des cas, −5 594 € dans 1 % des cas (pour 100 € par trade). Année perdante dans 0,9 % des cas.
- Repère prudent : une mauvaise passe probable vaut environ 42 fois la mise. Pour rester sous le coupe-circuit de −20 %, la mise ne doit pas dépasser 0,5 % du capital. La démo est à 0,2 % (200 € pour 100 000 €).

## 5. Détail semaine par semaine (mêmes 901 trades, mise égale contre v1.12)
| Semaine du | Trades | Gagnants | Perdants | Mise égale | v1.12 |
|---|---|---|---|---|---|
| 03/11/2025 | 14 | 8 | 6 | +438 € | +221 € |
| 10/11/2025 | 12 | 10 | 2 | +1408 € | +1059 € |
| 17/11/2025 | 17 | 7 | 10 | +118 € | +208 € |
| 24/11/2025 | 16 | 9 | 7 | -42 € | +290 € |
| 01/12/2025 | 13 | 6 | 7 | -213 € | -204 € |
| 08/12/2025 | 20 | 11 | 9 | +330 € | +436 € |
| 15/12/2025 | 21 | 10 | 11 | +923 € | +648 € |
| 22/12/2025 | 15 | 4 | 11 | -644 € | -393 € |
| 29/12/2025 | 12 | 5 | 7 | +1223 € | +790 € |
| 05/01/2026 | 15 | 9 | 6 | -176 € | +153 € |
| 12/01/2026 | 27 | 8 | 19 | -923 € | -622 € |
| 19/01/2026 | 19 | 10 | 9 | -193 € | -244 € |
| 26/01/2026 | 13 | 7 | 6 | +748 € | +836 € |
| 02/02/2026 | 11 | 6 | 5 | +1093 € | +930 € |
| 09/02/2026 | 15 | 7 | 8 | +267 € | +222 € |
| 16/02/2026 | 10 | 4 | 6 | +508 € | +297 € |
| 23/02/2026 | 18 | 12 | 6 | +343 € | +1091 € |
| 02/03/2026 | 11 | 5 | 6 | -112 € | -50 € |
| 09/03/2026 | 12 | 5 | 7 | -423 € | -227 € |
| 16/03/2026 | 17 | 8 | 9 | +955 € | +446 € |
| 23/03/2026 | 13 | 5 | 8 | +418 € | +496 € |
| 30/03/2026 | 12 | 4 | 8 | -263 € | -240 € |
| 06/04/2026 | 10 | 2 | 8 | -455 € | -445 € |
| 13/04/2026 | 16 | 8 | 8 | +1921 € | +1223 € |
| 20/04/2026 | 19 | 5 | 14 | -622 € | -519 € |
| 27/04/2026 | 23 | 10 | 13 | +371 € | +294 € |
| 04/05/2026 | 17 | 7 | 10 | +63 € | +51 € |
| 11/05/2026 | 22 | 9 | 13 | -412 € | -116 € |
| 18/05/2026 | 25 | 9 | 16 | -352 € | +96 € |
| 25/05/2026 | 13 | 4 | 9 | -585 € | -340 € |
| 01/06/2026 | 25 | 16 | 9 | +952 € | +1008 € |
| 08/06/2026 | 18 | 8 | 10 | +60 € | -290 € |
| 15/06/2026 | 24 | 10 | 14 | -136 € | -77 € |
| 22/06/2026 | 18 | 8 | 10 | +32 € | +114 € |
| 29/06/2026 | 18 | 7 | 11 | +696 € | +334 € |
| 06/07/2026 | 21 | 8 | 13 | -61 € | -6 € |
| 13/07/2026 | 13 | 6 | 7 | +115 € | +83 € |
| 20/07/2026 | 18 | 6 | 12 | -67 € | -251 € |
| 27/07/2026 | 21 | 5 | 16 | -1116 € | -550 € |
| 03/08/2026 | 19 | 12 | 7 | +1326 € | +1049 € |
| 10/08/2026 | 20 | 12 | 8 | +166 € | +113 € |
| 17/08/2026 | 22 | 15 | 7 | +1473 € | +1947 € |
| 24/08/2026 | 22 | 6 | 16 | -496 € | -423 € |
| 31/08/2026 | 16 | 8 | 8 | -336 € | +70 € |
| 07/09/2026 | 15 | 7 | 8 | +41 € | -100 € |
| 14/09/2026 | 23 | 9 | 14 | +1265 € | +926 € |
| 21/09/2026 | 19 | 9 | 9 | +55 € | +109 € |
| 28/09/2026 | 19 | 8 | 11 | -261 € | -52 € |
| 05/10/2026 | 15 | 4 | 9 | -312 € | -316 € |
| 12/10/2026 | 21 | 9 | 12 | -159 € | -19 € |
| 19/10/2026 | 20 | 11 | 9 | +607 € | +400 € |
| 26/10/2026 | 15 | 10 | 5 | +2057 € | +1421 € |
| 02/11/2026 | 1 | 0 | 1 | -103 € | -62 € |
| **Total** | **901** | **408** | **490** | **+11510 €** | **+11815 €** |

Détail jour par jour : robuste/mises_par_ligne_jours.csv. Gain ou perte de chaque trade : robuste/mises_par_ligne_trades.csv. Script : robuste/mises_par_ligne.py.
