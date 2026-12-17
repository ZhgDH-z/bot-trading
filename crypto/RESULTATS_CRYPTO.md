# Bitcoin et Ethereum dans DayTrader (03/11/2026)

**Résumé : la crypto passe le test, mais par des ETF (FBTC et ETHE) en semaine, de 16h à 21h45 à Paris. Petit gain par trade, mais solide. Proposée en v1.10, pas déployée.**

## Ce qu'on peut trader sur MetaQuotes-Demo (fait vérifié le 03/11 à 19h50)
- Aucun BTCUSD ni ETHUSD sur les 12 202 symboles du serveur (script `ListeCrypto`, fichier `liste_symboles.csv`).
- Il y a des ETF américains qui suivent le Bitcoin et l'Ethereum. Ils cotent de 16h30 à 23h00 heure serveur (15h30 à 22h00 à Paris), du lundi au vendredi. **Pas de week-end.**
- Bitcoin : IBIT, FBTC, GBTC, BITB (depuis janvier 2024), BITO (contrats à terme, depuis octobre 2021).
- Ethereum : ETHE, FETH, ETHW (depuis juillet 2024). **ETHA est désactivé** chez ce broker (mode de trading 0). Le symbole ETH avant juillet 2024, c'est une autre action (Ethan Allen) : données écartées.
- Fiche de chaque ETF : 1 action minimum, pas de swap, spread de 0 à 1 cent sur la démo.

## Protocole (règles fixées avant de regarder)
- Conception : tout ce qui est avant 2025 (BITO 2022-2024, IBIT 2024, ETHE 2e semestre 2024). Validation : 2025-2026.
- 6 familles intraday, 9 à 12 réglages voisins chacune, sur 8 ETF (`etf_test.py`) : cassure du range d'ouverture, cassure de canal, supertrend, élan de la journée, élan de la 1re demi-heure (Gao et al. 2018), retour à la moyenne (Bollinger).
- Coûts : spread de chaque bougie (au moins 1 cent) × 1,2, puis × 2 pour le test de stress. 100 € de risque par trade.
- Tout est fermé à 22h45 serveur (21h45 à Paris).

## Résultat par famille
| Famille | Verdict |
|---|---|
| **Cassure de canal** (celle de l'or en v1.07) | **Gagne partout** : 9 réglages sur 9 gagnants avant 2025 ET en 2025-2026 sur FBTC, GBTC, ETHE, FETH, ETHW |
| Cassure du range d'ouverture | Instable : gagne sur certains ETF, perd sur IBIT en 2025-2026 |
| Supertrend | Gagne avant 2025 sur le Bitcoin, perd en 2025-2026 : rejeté |
| Élan de la journée, élan 1re demi-heure | Perdent : rejetés |
| Bollinger (retour à la moyenne) | Perd partout : rejeté |

## Réglage retenu pour la v1.10
- Cassure du canal des **50 bougies de 15 min**. Achat si la clôture passe au-dessus du plus haut, vente si elle passe sous le plus bas.
- Stop à 0,6 × ATR 14 jours. Sortie quand le prix revient sur la moyenne des 50 bougies, ou à 21h45 à Paris.
- 1re entrée possible à 16h00 à Paris (signal sur la bougie de 16h45 serveur).
- **FBTC pour le Bitcoin, ETHE pour l'Ethereum.** IBIT est écarté : son prix plus bas (44 $) rend le cent de spread plus lourd. Ses ventes perdent et il tombe à zéro avec les coûts × 2.

## Chiffres à 100 € par trade (FBTC + ETHE ensemble)
| Période | Trades | Gagnants | Perdants | Résultat | Par trade |
|---|---|---|---|---|---|
| Avant 2025 (conception) | 189 | 117 | 72 | +2 226 € | +11,8 € |
| 2025-2026 (validation) | 464 | 230 | 234 | +2 617 € | +5,6 € |
| Dernière année (03/11/2025 → 02/11/2026) | 249 | 127 | 122 | +2 246 € | +9,0 € |

- Dernière année : 142 jours avec trade, +15,8 € par jour de trade en moyenne, meilleur jour +786 €, pire jour −204 €. 51 semaines : 25 gagnantes, 26 perdantes. Meilleure semaine +884 €, pire semaine −167 €.
- Tout l'historique : 0,9 trade par jour ouvré, durée médiane 4h30, pire baisse −1 270 €.
- Par ETF (tout l'historique) : FBTC +2 466 € (achat +1 579 €, vente +887 €), ETHE +2 377 € (achat +786 €, vente +1 591 €).
- Coûts × 2 : +3 979 €. Contre le hasard (même trades, sens tiré au sort, 5 000 tirages) : p = 0,0002.
- **v1.10 complète (v1.09 + crypto), dernière année** : 901 trades, 408 gagnants, 490 perdants, +11 510 € contre +9 264 € pour la v1.09 (soit **+2 246 €**, ou +22 460 € à 1 000 € par trade). 3,5 trades par jour.

## Points faibles (à savoir avant de déployer)
- Gain par trade petit (+5 à +12 €) : la moitié des semaines perdent. Ça paie sur la durée, pas chaque semaine.
- Les 6 dernières semaines sont légèrement négatives (−18 à −135 € par semaine).
- Peu d'historique Ethereum avant 2025 (5 mois). Les 3 ETF Bitcoin sont le même actif : leur accord n'est pas une preuve indépendante.
- La démo a des spreads plus serrés que le réel. Commission sur les actions chez MetaQuotes-Demo : inconnue (la fiche n'en donne pas).
- Jours où Wall Street ferme à 19h00 à Paris (27/11/2026, 24/12/2026, 26/11/2027) : le robot ferme à 18h45 à Paris (réglage `InpEarlyCloseDays`, à compléter chaque année).

## Dernière année, semaine par semaine (FBTC + ETHE, 100 € par trade)
| Semaine | Trades | Gagnants | Perdants | Résultat |
|---|---|---|---|---|
| 03/11 → 09/11/2025 | 4 | 3 | 1 | +236 € |
| 10/11 → 16/11/2025 | 4 | 3 | 1 | +219 € |
| 17/11 → 23/11/2025 | 8 | 6 | 2 | +229 € |
| 24/11 → 30/11/2025 | 4 | 3 | 1 | +100 € |
| 01/12 → 07/12/2025 | 5 | 4 | 1 | -29 € |
| 08/12 → 14/12/2025 | 5 | 3 | 2 | +36 € |
| 15/12 → 21/12/2025 | 7 | 3 | 4 | +65 € |
| 22/12 → 28/12/2025 | 2 | 0 | 2 | -113 € |
| 29/12 → 04/01/2026 | 4 | 2 | 2 | -10 € |
| 05/01 → 11/01/2026 | 3 | 3 | 0 | +106 € |
| 12/01 → 18/01/2026 | 7 | 4 | 3 | +81 € |
| 19/01 → 25/01/2026 | 5 | 2 | 3 | -167 € |
| 26/01 → 01/02/2026 | 6 | 3 | 3 | +127 € |
| 02/02 → 08/02/2026 | 7 | 3 | 4 | +305 € |
| 09/02 → 15/02/2026 | 6 | 2 | 4 | -5 € |
| 16/02 → 22/02/2026 | 2 | 0 | 2 | -19 € |
| 23/02 → 01/03/2026 | 6 | 5 | 1 | +275 € |
| 02/03 → 08/03/2026 | 6 | 4 | 2 | +70 € |
| 09/03 → 15/03/2026 | 2 | 0 | 2 | -130 € |
| 16/03 → 22/03/2026 | 4 | 3 | 1 | -40 € |
| 23/03 → 29/03/2026 | 5 | 1 | 4 | -40 € |
| 30/03 → 05/04/2026 | 4 | 1 | 3 | -87 € |
| 06/04 → 12/04/2026 | 3 | 1 | 2 | +2 € |
| 13/04 → 19/04/2026 | 3 | 0 | 3 | -123 € |
| 20/04 → 26/04/2026 | 3 | 0 | 3 | -96 € |
| 27/04 → 03/05/2026 | 7 | 2 | 5 | -114 € |
| 04/05 → 10/05/2026 | 4 | 3 | 1 | +100 € |
| 11/05 → 17/05/2026 | 9 | 5 | 4 | -22 € |
| 18/05 → 24/05/2026 | 7 | 5 | 2 | +111 € |
| 01/06 → 07/06/2026 | 10 | 6 | 4 | +277 € |
| 08/06 → 14/06/2026 | 4 | 2 | 2 | -20 € |
| 15/06 → 21/06/2026 | 6 | 4 | 2 | +72 € |
| 22/06 → 28/06/2026 | 4 | 2 | 2 | -12 € |
| 29/06 → 05/07/2026 | 3 | 1 | 2 | -62 € |
| 06/07 → 12/07/2026 | 6 | 2 | 4 | +34 € |
| 13/07 → 19/07/2026 | 4 | 1 | 3 | -21 € |
| 20/07 → 26/07/2026 | 8 | 4 | 4 | -33 € |
| 27/07 → 02/08/2026 | 3 | 1 | 2 | +4 € |
| 03/08 → 09/08/2026 | 4 | 3 | 1 | +122 € |
| 10/08 → 16/08/2026 | 5 | 3 | 2 | +9 € |
| 17/08 → 23/08/2026 | 10 | 6 | 4 | +884 € |
| 24/08 → 30/08/2026 | 7 | 2 | 5 | -150 € |
| 31/08 → 06/09/2026 | 4 | 4 | 0 | +268 € |
| 07/09 → 13/09/2026 | 1 | 0 | 1 | -103 € |
| 14/09 → 20/09/2026 | 5 | 3 | 2 | +148 € |
| 21/09 → 27/09/2026 | 4 | 3 | 1 | +111 € |
| 28/09 → 04/10/2026 | 3 | 0 | 3 | -133 € |
| 05/10 → 11/10/2026 | 3 | 0 | 3 | -83 € |
| 12/10 → 18/10/2026 | 4 | 2 | 2 | -48 € |
| 19/10 → 25/10/2026 | 6 | 2 | 4 | -67 € |
| 26/10 → 01/11/2026 | 3 | 2 | 1 | -18 € |

## Trades depuis le 05/10/2026

| Entrée (Paris) | Sortie (Paris) | ETF | Sens | Résultat |
|---|---|---|---|---|
| 07/10/2026 19:45 | 07/10/2026 21:30 | ETHE | vente | -54 € |
| 08/10/2026 17:30 | 08/10/2026 21:30 | FBTC | vente | -29 € |
| 08/10/2026 17:30 | 08/10/2026 21:30 | ETHE | vente | -0 € |
| 12/10/2026 16:00 | 12/10/2026 21:30 | ETHE | achat | -50 € |
| 14/10/2026 16:00 | 14/10/2026 21:30 | ETHE | vente | +45 € |
| 14/10/2026 16:15 | 14/10/2026 21:30 | FBTC | vente | +31 € |
| 16/10/2026 16:15 | 16/10/2026 17:45 | ETHE | achat | -74 € |
| 20/10/2026 16:15 | 20/10/2026 21:30 | FBTC | achat | -53 € |
| 20/10/2026 17:00 | 20/10/2026 21:30 | ETHE | achat | -70 € |
| 21/10/2026 16:00 | 21/10/2026 21:30 | FBTC | achat | +58 € |
| 21/10/2026 17:00 | 21/10/2026 21:30 | ETHE | achat | -13 € |
| 22/10/2026 17:15 | 22/10/2026 21:30 | ETHE | vente | +19 € |
| 22/10/2026 19:00 | 22/10/2026 21:30 | FBTC | vente | -8 € |
| 28/10/2026 18:45 | 28/10/2026 20:00 | FBTC | achat | +30 € |
| 28/10/2026 18:45 | 28/10/2026 20:00 | ETHE | achat | +30 € |
| 29/10/2026 15:45 | 29/10/2026 17:45 | FBTC | achat | -78 € |

Tous les trades : `crypto/etf_v110_trades.csv`. Scripts : `crypto_test.py`, `etf_test.py`, `etf_final.py`, `carnet_v110.py`.
