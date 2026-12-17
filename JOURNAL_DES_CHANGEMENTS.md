# Journal des changements : du bot de la démo au bot final

Règle d'aurele (02/11/2026) : **on ne touche pas à la démo** tant qu'on n'a pas quelque chose de concret.
Le prochain bot déployé sera le bot **finalisé**. Ici, on note tout ce qu'on ajoute, retire ou rejette, avec la preuve.
Tous les résultats sont à 100 € de risque par trade, achat comme vente, en heure de Paris.
Journal semaine par semaine : https://claude.ai/artifact/Uko76BPScEdCUGMhJoGHo9

## Ce qui tourne en démo (ne pas modifier)
- Depuis le 03/11/2026 à 16h33 (Paris) : DayTrader_MT5 **v1.09** sur le graphique DE40 (magics 26110900 à 26110904 : protections persistantes + or fermé à 22h45 serveur) + TradeNotifier sur EURUSD H1, compte démo XXXXXXXX (masqué). Avant : v1.08 de 16h17 à 16h33, v1.07 de 15h07 à 16h17.
- 5 lignes : DAX 1re bougie (DAX1B), DAX supertrend (DAXST), or Initial Balance (ORIB), or tendance (ORTEND), or cassure de canal 200 bougies (ORBREAK), plus le filtre de tendance 20 jours. Mises : 200 € à l'achat et à la vente, perte max 600 €/jour, coupe-circuit −20 %.
- Copie de référence : sans_yen/DayTrader_MT5_v107.mq5 et sans_yen/deploy107/.
- Historique : v1.01 du 02/11 21h40 au 03/11 2h47, puis v1.06 du 03/11 2h47 au 03/11 15h07.
- Test de la v1.01 (30/12/2024 → 02/11/2026) : 593 trades, 220 gagnants / 373 perdants, +11 553 €, 45 % de semaines gagnantes.

## Candidats retenus pour le bot final (testés, pas déployés)
| Date | Changement | Preuve | Statut |
|---|---|---|---|
| 02/11/2026 | DAX1B : pas de trade si la 1re bougie dépasse 0,19 × ATR du jour | Tient sur des mois jamais vus : +1 298 € gagnés en 2025-26 | À AJOUTER |
| 02/11/2026 | DAX1B : pas de trade le lundi | Tient hors échantillon : +657 € en 2025-26 | À AJOUTER |
| 02/11/2026 | Nouvelle ligne or ORTEND : 1 trade par jour dans le sens de la tendance 20 jours (entrée 9h, sortie au plus tard 22h, heure de Paris) | 472 trades, +3 412 €, 54 % de semaines gagnantes. Fragile : dépend du spread de l'or | À AJOUTER, à surveiller |
| Total v1.02 | Démo + les 3 changements ci-dessus | 966 trades, 437 G / 529 P, +16 828 €, 55 % de semaines gagnantes, pire semaine −696 € | Code prêt dans sans_yen/DayTrader_MT5.mq5 (v1.02), NON déployé |

## Testés et rejetés
| Date | Idée | Pourquoi rejetée |
|---|---|---|
| 02/11/2026 | IA « chef d'orchestre » qui choisit la stratégie selon le marché | Ne bat pas le hasard ; aurele ne veut pas de chef d'orchestre |
| 02/11/2026 | 8 correctifs trouvés sur toute la période | Sur-apprentissage : pas mieux que retirer des trades au hasard sur des mois non vus. Seuls 2 tiennent (ci-dessus) |
| 02/11/2026 | Une seule stratégie DAX qui fusionne toutes les analyses (votes) | −2 098 € sur 2025-26, seulement 99 trades |
| 02/11/2026 | Labo : le bot invente ses règles (6 000 règles) | Apprend mieux que le hasard, mais −3 335 € après coûts |
| 02/11/2026 | Méthodes populaires sur l'or (cassure du range d'Asie, SMC sweep, ICT) | Perdent sur 14 ans |
| 02/11/2026 | Momentum de fin de séance | Perd sur tous les marchés après coûts |

## L'Apprenti : bot à setups qui apprend en continu (02/11/2026, demande d'aurele)
Scripts : robuste/apprenti.py (setups + mémoire), apprenti_sorties.py, apprenti2.py, apprenti_carnet.py.
- 95 454 setups observés sur 13 marchés sans yen, 8 familles. Mémoire = plus proches voisins, poids plus fort au récent, jamais de données futures.
- **Version 1** (trader si la chance de gain estimée ≥ 55-70 %, sortie 1:1) : REJETÉE. La mémoire annonce 60-70 % mais le vrai taux reste à 48 %, et chaque version perd (−718 € à −74 330 €).
- **Constat** : un taux de gain élevé (61 %) s'obtient avec un petit objectif, mais il perd de l'argent après coûts. Ce qui gagne, ce sont des stops serrés et des trades tenus jusqu'en fin de séance (environ 30-40 % de gagnants, gros gains).
- **Version 2** (la mémoire choisit aussi la sortie ; trade si le gain attendu est ≥ 0,10 R ; 1 trade par marché et par jour ; DAX, or, S&P 500, Nasdaq, Dow Jones) :
  - 2023-24 : +2 901 € ; 2025-26 : +14 271 € ; bat le hasard (p < 0,001) ; environ 4,3 trades par jour, au moins 3 trades 89 % des jours.
  - 2025-26 en détail : 2 007 trades, 785 G / 1 219 P (39 %), +14 096 €, 47 % de semaines gagnantes, pire semaine −1 660 €, sans les 5 meilleures semaines +852 €.
  - Fragile : le résultat change beaucoup selon le seuil (+4 416 € à +17 172 €). L'argent a été retiré après avoir vu les résultats (biais). Le S&P 500 perd sur 2025-26.
  - Statut : EN OBSERVATION, pas prêt pour le bot final.

## Analyse des pertes (03/11/2026, demande d'aurele : « 216 perdants pour 127 gagnants »)
Scripts : robuste/pertes.py (contexte + excursion de chaque trade), robuste/rectif.py (gestion du trade rejouée sur bougies 15 min).
Règle : un correctif trouvé sur la dernière année (03/11/2025 → 02/11/2026) doit AUSSI aider sur 2023 → 10/2025.
- **Pourquoi autant de perdants** : la ligne DAX 1re bougie gagne 26 % du temps (stop serré de l'autre côté de la 1re bougie, 74 % de ses trades touchent le stop), mais son gagnant moyen fait +322 € à +443 €. 37 des 216 perdants de la démo sont des petites pertes (moins de 30 €) en fin de journée.
- **Monter le taux de gain coûte de l'argent** (rejeté) : stop au prix d'entrée après +1 R → 42 % de gagnants mais −330 € (L) et −2 870 € (P) ; moitié à +1 R + stop à l'entrée → 52 % de gagnants mais −1 749 € (L) et −7 277 € (P).
- **Correctifs retenus (v1.03)**, tous sur l'or, vérifiés sur les deux périodes :
  - A. Or Initial Balance : fermer la moitié à +0,5 R. L +393 €, P +1 187 €.
  - B. Or Initial Balance : pas de trade si l'élan 5 jours va contre le trade. L +444 €, P +528 €.
  - C. Or tendance du jour : pas de trade quand la volatilité est agitée (ATR 14 / ATR 100 > 1,2). L +450 €, P +657 €.
  - v1.03 = v1.02 + A + B + C, dernière année : 444 trades (1,7/jour), 208 G / 235 P (47 %), +7 736 € (v1.02 : +6 526 €), 10 mois gagnants sur 12, pire mois −175 €, au plus 7 trades perdants de suite.
- **En option (D)** : pas de vente sur DAX 1re bougie. Neutre sur la dernière année, +1 541 € sur 2023-2025. La démo met déjà 50 € sur les ventes.

## Taille des positions (03/11/2026)
- Tests passés à 1 000 € risqués par trade (résultats × 10). v1.03 sur la dernière année : +77 360 €, pire baisse −12 440 €.
- **Règle « 1 trade sur 3 à 1 000 €, les 2 autres à 200 € »** (v1.03, dernière année) : de +25 240 € à +46 560 € selon le trade qui tombe à 1 000 €. Même risque moyen fixe (467 €/trade) : +36 102 €, pire baisse −5 805 € (contre −9 142 à −13 202 € avec la rotation). La rotation n'apporte que du hasard : NON RETENUE.
- DAX zone de bruit : le stop de secours est à 3 R (sortie normale vérifiée toutes les 30 min), donc une perte peut aller jusqu'à 3 fois la mise. Un stop à 1, 1,5 ou 2 R a été testé et fait pire sur les deux périodes : on garde 3 R.

## Recherche de lignes en plus pour atteindre 3 trades par jour (03/11/2026)
Méthode honnête : choisir sur 2023 → 02/11/2025, puis vérifier sur la dernière année (jamais vue pendant le choix).
- 224 combinaisons de setups sur l'or et le DAX (8 familles × 7 sorties × avec/sans filtre de tendance) : 2 seulement passent sur 2023-25 (DAX passage de la VWAP), et les 2 PERDENT sur la dernière année (−20 435 € et −23 359 € à 1 000 €/trade).
- 60 stratégies publiées (ORB 30 min DAX/US, Initial Balance indices, Londres or, chasse, Silver Bullet…) : les meilleures sur 2023-25 (ORB 30 min Nasdaq et S&P avec tendance) PERDENT sur la dernière année.
- L'Apprenti, marché par marché, varie trop d'une période à l'autre (DAX −18 680 € en 2023-24, puis +62 281 €, puis +30 288 €).
- Conclusion : aucune nouvelle ligne n'est validée. En ajouter maintenant ferait juste ajouter des trades perdants.

## Lignes DAX copiées sur d'autres marchés (03/11/2026, choix d'aurele)
Export M15 depuis le PC (script ExportM15_Indices, données dans data_m15b/, depuis 2022). Script robuste/nouveaux_marches.py. Même règles que la démo (filtre de tendance ; 1re bougie : pas le lundi, pas de grosse bougie). Résultats à 1 000 €/trade, P = jusqu'au 02/11/2025, L = dernière année.
- Indices européens (CAC 40, Euro Stoxx 50, AEX, Espagne, Suisse) : les 2 lignes PERDENT presque partout. Seule exception : la 1re bougie sur le CAC gagne sur P (+31 034 €) mais perd sur L (−6 925 €). DAX tech : frais trop élevés, inutilisable.
- Actions US (Nvidia, Tesla, Apple, AMD, Meta, Microsoft, Amazon, Google, Netflix) : la 1re bougie perd sur 7 actions sur 9. Seule la zone de bruit sur AMD gagne sur les deux périodes (+29 939 € puis +6 318 €), mais sur 30 essais un tel cas peut arriver par hasard.
- Conclusion : rien d'ajouté. Attention, le fait que les lignes DAX ne marchent nulle part ailleurs veut dire qu'une partie du résultat du DAX peut venir de la chance.

## À faire avant de finaliser
- Corriger le décalage horaire du DAX pendant les semaines où les heures d'été US/UE diffèrent (avant le 8 mars 2027).
- Comparer la démo réelle (journal.csv du PC) au test, semaine par semaine.
- Décision d'aurele avant tout remplacement de la démo.

## 03/11/2026 — Tri des skills « claude-trading-skills » (tradermonty)
- 74 skills lus et notés un par un : voir le Claude Doc https://claude.ai/artifact/24SgB9GJQpwg6nXpvM7PS1
- Repris sous forme adaptée, en français (proposés à l'installation) : « test-strategie-robuste » (d'après backtest-expert + edge-strategy-reviewer) et « revue-trades-bot » (d'après signal-postmortem + trade-performance-coach).
- Test des coûts ×2 sur la v1.03 : dernière année +68 454 €, période 2023-25 +100 880 € (à 1 000 €/trade). Robuste aux coûts.
- REJETÉ : coupe-circuit (drawdown-circuit-breaker) : pause de 24 h après 2 pertes fait tomber la dernière année de +77 360 € à +16 452 €.
- NON INSTALLÉ : mt5-robot-tester (ferme le terminal MT5 donc couperait la démo ; optimisation ±50 % = risque de sur-ajustement).
- Piste suivante : filtre « pas de trade autour des annonces US » (NFP, inflation, Fed) sur or et DAX, à tester sur P puis L.

## 03/11/2026 (vers 2h, heure de Paris) — Idées des skills testées sur la v1.03, puis robot v1.04
Toujours à 1 000 € de risque par trade. P = 2023 → 02/11/2025, L = dernière année.
- REJETÉ, filtre « annonces US » (emploi NFP, inflation CPI, Fed ; dates officielles FRED + Fed) : les trades qui traversent une annonce sont nos MEILLEURS (+0,75 R en moyenne sur P, +0,89 R sur L). Les retirer coûte −57 870 € sur P et −30 427 € sur L ; sortir juste avant l'annonce coûte −34 403 € / −15 581 €. Script robuste/news_filtre.py.
- REJETÉ, nouvelle ligne « réaction après l'annonce » (suivre ou contrer les 30 premières minutes, DAX et or) : DAX gagne sur P mais presque rien sur L (+384 € pour le meilleur réglage), or perd sur L. Moins de la moitié des réglages gagnent. Script robuste/news_reaction.py.
- REJETÉ, filtre COT (positions des fonds spéculatifs sur l'or, CFTC 088691) : toutes les variantes perdent ou ne changent rien sur L. Script robuste/cot_filtre.py, données cot_or.csv.
- ADOPTÉ (v1.04, preuve faible mais protection logique), garde-fou écart achat/vente : pas d'entrée si l'écart de la dernière bougie dépasse 2 × sa médiane des 20 jours. Ces trades perdent sur P (30 trades, −8 021 €) et sur L (2 trades, −1 598 €). Le retrait de 32 trades au hasard ferait aussi bien dans environ 5 % des cas seulement. Dans la réalité, ces trades coûteraient encore plus cher que dans le test (coûts fixes dans le test).
- AJOUTÉ (v1.04), alarme de dégradation sans arrêt automatique : message dans la notification de fermeture si les 60 derniers trades font moins de −16 × le risque (moins bien que 95 % du passé testé) ou moins de −31 × (pire que tout l'historique).
- Code : sans_yen/DayTrader_MT5_v104.mq5 = v1.02 + correctifs v1.03 (A moitié à +0,5 R sur ORIB, B élan 5 jours sur ORIB, C volatilité sur ORTEND) + D + E. Numéros magiques 26110400-403 (la démo reste en 261103xx). NON compilé, NON déployé : démo gelée.
- Estimation v1.04 : L environ +78 800 €, P environ +154 700 € (v1.03 : +77 186 € / +146 694 € dans ce calcul).
- Journal mensuel : v1.04 ajoutée (dernière année, 442 trades, +78 950 € à 1 000 €/trade ; 2 trades or tendance bloqués les 27 et 28/10/2026, −1 590 € évités).

## 03/11/2026 (vers 2h20, heure de Paris) — Dépôt finance-skills (himself65) testé, v1.05
26 skills lus, surtout des lecteurs de données sur les actions US et les réseaux sociaux. Idées testées, P puis L, 1 000 €/trade :
- REJETÉS (gagnent sur P, perdent sur L) : alignement H1/H4 (tradingview-mcp), sens de la nuit américaine (futures overnight), modèle de tendance Minervini (sepa-strategy). Script robuste/fs_filtres.py.
- 9 stratégies du backtest TradingView sur or et DAX, 15 min et 1 h (robuste/fs_strategies.py) : 11 réglages sur 72 gagnent sur les 2 périodes. Vérification des réglages voisins et des coûts ×2 (robuste/fs_robuste.py) : seul le SUPERTREND DAX 15 min tient (multiplicateur 3 à 4 et stop 1 à 2 ATR : 9 réglages sur 9 gagnants sur P et sur L ; la plupart tiennent aussi avec coûts ×2). Keltner, Donchian et croisement de moyennes : rejetés.
- ADOPTÉ (v1.05) : supertrend DAX 15 min, multiplicateur 4, stop 1,5 ATR (choisi sur P : +77 040 €), vérifié sur L : +23 037 € (223 trades, 32 % de gagnants). Prudence : test « sens au hasard » p = 0,07 sur P et 0,22 sur L. C'est un résultat prometteur, pas une preuve. Corrélation jour par jour avec la v1.03 : 0,39 sur L.
- v1.05 = v1.04 + supertrend DAX : dernière année +102 010 € (v1.04 : +78 950 €), 2,6 trades par jour, mais pire mois plus bas (environ −10 000 € au lieu de −1 800 €) et pire baisse −17 500 € (au lieu de −12 400 €).
- Code : sans_yen/DayTrader_MT5_v105.mq5 (ligne DAXST, magic 26110404). Ni compilé ni déployé.

## 03/11/2026 (vers 2h35, heure de Paris) — Dépôt trade-skills (himself65) testé : AUCUN ajout
Un seul skill (« trade ») : base de connaissances pour les options sur actions US, avec 38 « pièges » et des cas réels. Il demande des abonnements (Unusual Whales, Funda). Les règles applicables à notre bot ont été testées sur la v1.05 (P puis L, 1 000 €/trade) :
- Piège 31, limite de perte du jour (2 à 4 R) et arrêt après 2, 3 ou 4 pertes de suite (calcul exact, sans regarder l'avenir) : aucune variante ne gagne sur les 2 périodes. Rejeté. La limite actuelle du robot (300 € = 3 R à 100 €) est neutre : P −5 390 €, L +1 660 €.
- Piège 31, réduction de taille pendant les baisses (−5 % : ×0,75 ; −10 % : ×0,5) : P −25 393 €, L −24 962 €. Rejeté.
- Piège 31, risque cumulé (ne pas empiler 2 lignes DAX dans le même sens) : les trades empilés sont nos MEILLEURS. Les retirer coûte P −28 647 € et L −44 496 €. Rejeté.
- Piège 30, stop d'au moins 0,2 × ATR du jour sur la 1re bougie DAX : P −54 000 €, L −12 900 €. Rejeté : le stop serré EST l'avantage de cette ligne.
- Piège 4, se retourner après le stop (1re bougie DAX) : P +7 566 €, L −3 359 €. Rejeté.
- Piège 27, entrer sur le retest du milieu de la bougie : P −73 630 €, L −52 127 €. Rejeté.
Scripts : robuste/ts_tests.py, robuste/ts_dax1b.py. La v1.05 reste la meilleure version.

## 03/11/2026 (vers 2h40, heure de Paris) — Dépôt TradingAgents-AShare (KylinMountain) : AUCUN ajout
Ce dépôt n'a pas de stratégie de trading : c'est un système de 14 à 15 agents IA qui débattent (haussier contre baissier, puis les risques) pour conseiller l'achat ou la vente d'actions chinoises (A-shares) à quelques jours ou semaines. Il utilise des données chinoises (baostock), et chaque analyse coûte de nombreux appels à une IA payante. Un vrai test sur 3 ans est impossible sans biais, car l'IA connaît déjà l'historique. Son skill passe par leur service en ligne (app.510168.xyz) et le README fait de la publicité pour un revendeur d'API. Rien à intégrer. Sa « mémoire de réflexion » ressemble à notre Apprenti, déjà testé et perdant. La v1.05 reste la meilleure.

## 03/11/2026 (vers 2h50, heure de Paris) — Recherche de nouvelles stratégies + dépôt staskh/trading_skills : AUCUN ajout
- Supertrend 15 min avec les réglages du DAX FIGÉS (multiplicateur 4, stop 1,5 ATR), testé sur 19 autres marchés (robuste/st_marches.py). Il PERD sur les indices européens proches du DAX : CAC 40 −15 493 €, IBEX −32 433 €, SMI −34 956 €, AEX −15 399 € sur L. Il perd aussi sur l'or (−40 948 €) et sur la plupart des actions. Les indices US gagnent sur P mais presque plus sur L. Seul TSLA gagne sur les 2 périodes, avec les 9 réglages (+8 209 € sur P, +30 837 € sur L) : sur 20 marchés testés, ça peut être de la chance. TSLA est mis en observation.
- ALERTE sur la v1.05 : comme le supertrend ne marche pas sur les indices voisins, son résultat sur le DAX est peut-être en partie de la chance. À confirmer en démo avant d'y croire.
- Réduire les pertes du supertrend DAX (robuste/st_ameliore.py) : filtre ADX (scanner-bullish) : ADX ≥ 15 donne P −6 880 € et L +12 430 €, les autres seuils perdent. Tendance 20 jours : P −42 702 €. Stop suiveur (ib-trailing-stop), 6 variantes : toutes perdent sur les 2 périodes (de −8 791 € à −69 541 €). Tout est rejeté.
- Dépôt staskh/trading_skills : 29 skills pour actions et options US via le courtier Interactive Brokers (portefeuille, options, Greeks, stop-loss IB, scanner haussier SMA/RSI/MACD/ADX, calendrier économique). Rien pour MT5, DAX ou or. Les idées utilisables (ADX, stop suiveur, calendrier) sont testées ci-dessus et rejetées.

## 03/11/2026 vers 2h45 (Paris) : bot sur TOUS les marchés, stratégie adaptée à chaque marché (demande d'aurele)
- 26 marchés en plus du DAX et de l'or : 5 indices européens, 3 indices US, Nikkei, argent, 7 paires forex, 9 actions US.
- Menu fixé avant de regarder : 1re bougie, cassure 30 min, zone de bruit, tendance VWAP, Initial Balance, supertrend ×4 et ×3, chacun avec ou sans filtre de tendance 20 jours, et sur 2 sessions (Londres / New York) pour le forex, l'argent et le Nikkei.
- Choix sur P (2023 → 02/11/2025) : au moins 60 trades, gain moyen ≥ 0,03 R, les 2 moitiés de P gagnantes. Script robuste/tous_marches.py.
- Correction des données : Netflix divisé par 10 le 17/11/2025 (prix d'avant non ajustés dans l'export), coûts des actions = au moins 0,04 % du prix.
- Résultat : 8 marchés ont une stratégie valable sur P, 18 aucune. Sur la dernière année, ces 8 marchés font −83 013 € à 1 000 €/trade (GBP/USD −48 390 €, Dow −18 900 €, Nasdaq −16 400 €, S&P −4 360 €, EUR/USD −4 610 € ; Nikkei +7 540 €, Tesla +1 340 €, Netflix +710 €).
- Version « qui évolue » (chaque mois, meilleure stratégie des 6, 12 ou 24 derniers mois par marché ; robuste/tous_marches_wf.py) : perd encore plus, sur les 2 périodes (12 mois : −107 325 € avant, −144 434 € sur la dernière année).
- Journal mensuel : onglet « Tous les marchés (stratégie adaptée) » = v1.05 + les 8 marchés : +18 940 € sur la dernière année (v1.05 seule : +102 010 €), 8,8 trades par jour, 37 % de gagnants, 6 mois gagnants sur 12.
- Décision : RIEN d'intégré au bot. Adapter le choix au marché ne crée pas d'avantage : ces stratégies n'en ont pas, hors DAX et or, une fois les coûts payés.

## 03/11/2026 vers 2h50 (Paris) : journal nettoyé (demande d'aurele)
- Retirés du journal mensuel : L'Apprenti (−25 650 € à 1 000 €/trade), le Labo (−25 980 €), la stratégie unique DAX (−29 920 €), et les 6 marchés perdants de l'onglet « Tous les marchés ». Colonne « Confiance » retirée (elle ne servait qu'à l'Apprenti).
- Onglet devenu « v1.05 + Nikkei + Tesla (observation) » : +110 890 € sur la dernière année, 1 068 trades (4,2 par jour), 41 % de gagnants, 11 mois gagnants sur 12. Garder Nikkei et Tesla est un choix fait après avoir vu la dernière année : à confirmer en démo.
- Sauvegardes : robuste/carnet_1an_avant_tous.json, robuste/carnet_1an_avant_nettoyage.json.

## 03/11/2026 vers 3h (Paris) : stratégies faites pour le forex (robuste/fx_recherche.py)
- 7 paires sans yen, 4 familles, 26 réglages par paire : cassure de la fourchette asiatique à l'ouverture de Londres, retour à la moyenne pendant la nuit asiatique (les « scalpeurs de nuit »), retournement après le fixing de 16h à Londres (Melvin & Prins 2015, Evans 2018), effet heure du jour (Breedon & Ranaldo 2013).
- Avec les coûts habituels (écart prudent × 1,2) : AUCUN réglage ne passe sur 2023-25. Tout perd, sur les 2 périodes.
- AVANT coûts, il y a de vrais petits avantages : retour Asie EURCHF (9 réglages sur 9 gagnants sur les 2 périodes), cassure de Londres EURUSD (6 sur 6), fixing USDCHF. Mais ils gagnent 0,02 à 0,08 R par trade alors que les coûts en prennent 0,07 à 0,34 R.
- Il faudrait des coûts divisés par 2 (environ 0,6 pip tout compris) pour que la cassure de Londres EURUSD gagne (+4 498 € sur P, +5 115 € sur L) : pas réaliste en compte réel standard. Le compte démo MetaQuotes affiche presque 0 d'écart sur EURUSD, il serait donc trompeur.
- Décision : RIEN d'intégré au bot.

## 03/11/2026 vers 3h (Paris) : audit de la v1.05 ligne par ligne → v1.06 (demande d'aurele : « tout ce qui ne tient pas la route, enlève et corrige »)
Pour chaque ligne : P (2023 → 02/11/2025) et L (dernière année), en R ; frais ×2 ; comparaison au hasard (même trades, sens tiré au hasard, 5 000 tirages).
| Ligne | P | P frais ×2 | p hasard P | L | p hasard L | Verdict |
|---|---|---|---|---|---|---|
| Or Initial Balance | +22,9 R | +14,6 | 0,000 | +16,1 R | 0,002 | solide, gardée |
| Or tendance du jour | +40,1 R | +34,1 | 0,033 | +20,3 R | 0,034 | solide, gardée |
| DAX 1re bougie | +78,9 R | +64,2 | 0,036 | +25,3 R | 0,15 | gardée ; dépend de quelques gros gains (26 % de gagnants), c'est voulu |
| DAX supertrend | +77,0 R | +43,1 | 0,013 | +23,0 R | 0,12 | gardée ; 2023 légèrement négatif, à surveiller |
| DAX zone de bruit | +4,8 R (384 trades) | −12,0 | 0,26 | +15,5 R | 0,14 | **RETIRÉE** : ne tient pas sur P |
- v1.06 = v1.05 sans DAXBRUIT dans la config par défaut (code gardé), magic 26110600 à 26110603. Fichier sans_yen/DayTrader_MT5_v106.mq5. Ni compilée ni déployée.
- Dernière année à 1 000 €/trade : v1.06 +86 510 € (v1.05 : +102 010 €), 528 trades, 2,1 par jour, 43 % de gagnants, pire mois mai 2026 −14 310 € (v1.05 : −10 150 €). La zone de bruit gagnait cette année et amortissait mai, mais rien ne prouve que ça se répète.
- Onglet d'observation devenu « v1.06 + Nikkei + Tesla » : +95 390 €, pire mois mai 2026 −19 060 €. Tesla est presque à zéro sur la dernière année (+0,006 R par trade) : observation seulement.
- Vérifié et normal : mai 2026 vient surtout du supertrend DAX (−11 630 € en 17 trades), pas d'un bug.
- Sauvegarde : robuste/carnet_1an_avant_v106.json.

## 03/11/2026 vers 2h47 (Paris) : la v1.06 prend la main sur la démo (demande explicite d'aurele)
- DayTrader_MT5_v106.mq5 déposé dans MQL5\Experts et compilé : 0 erreur, 0 avertissement.
- Script MQL5\Scripts\PasseV106.mq5 : compte DEMO XXXXXXXX (masqué) vérifié, 0 position et 0 ordre ouverts. La v1.01 a été remplacée par la v1.06 sur le graphique DE40 M15 (modèle LanceDayTrader106.tpl). Lignes actives : DAX1B (magic 26110600), ORIB (26110601), ORTEND (26110602), DAXST (26110603).
- TradeNotifier v1.11 n'est pas touché (EURUSD H1). Il suit tous les magics.
- Réglages inchangés par rapport à la démo : risque 100 € à l'achat, 50 € à la vente, perte max 300 €/jour, coupe-circuit −20 %.
- ⚠️ Le bouton Algo Trading du terminal était COUPÉ au moment du remplacement : aurele doit le rallumer, sinon aucun trade.
- 03/11 vers 2h51 (Paris), choix d'aurele : risque 200 € à l'achat ET 200 € à la vente (InpRiskMoney=200, InpShortFactor=1.0). Limite de perte du jour montée à 600 € (3 × le risque, comme avant) pour ne pas couper le bot dès 2 pertes. v1.06 recompilée (0 erreur) et relancée sur DE40 M15 avec ces réglages par défaut. Algo Trading toujours COUPÉ à ce moment-là.

## 03/11/2026 vers 14h20 (Paris) : test du dépôt TradIA (juanserracasero-debug/TradIA)
- Le dépôt : bot Python de signaux pour BTC et ETH (Binance, données publiques), en simulation avec 10 € fictifs. Il tourne toutes les 15 min via GitHub Actions et envoie des emails (Mailjet). Score RSI 14 + croisement EMA 9/21 + MACD + Bollinger + volume, signal si score ≥ 3. Stop 0,75 %, objectif 1,5 %, clôture forcée à 22h45.
- Leur propre simulation (08 au 23/09/2026) : 13 trades, 5 gagnants, 8 perdants, −2,4 % au total.
- Nos marchés en M15, 2022-2026, 100 €/trade (robuste/tradia_test.py) : TOUT perd, sur les 7 marchés, en achat seul comme dans les 2 sens. Chiffres corrigés le 03/11 vers 14h25 (voir le bug plus bas) : DAX 2 sens −6 413 € (2 247 trades, −5,9 €/jour), or 2 sens −8 808 € (1 864 trades, −8,7 €/jour). Pas mieux que le hasard (p = 0,83 sur le DAX, 0,95 sur l'or).
- Rien intégré au bot. Idée retenue à part : un message « bot vivant » (heartbeat), pour savoir si le PC ou MT5 s'est arrêté.
- Trades : robuste/tradia_tous_trades.csv, et robuste/tradia_trades_oct2026.csv (DAX + or, depuis le 05/10).

## 03/11/2026 vers 14h25 (Paris) : test du dépôt iannini-DayTrade (iannini25)
- Le dépôt : application web brésilienne (React + Node) pour le Mini Índice WIN, avec signaux et code NTSL pour le logiciel Profit. Règle : achat si MM9 > MM21 ET clôture au-dessus du VWAP de la séance, vente dans le cas inverse. Stop 150 pts, objectif 250 pts, break-even à +100 pts, de 9h15 à 17h00 (heure de Brasília). Pas de résultats publiés.
- Rejoué sur nos 7 marchés M15, 2022-2026, 100 €/trade (robuste/iannini_test.py), 4 variantes : fidèle (stop/objectif en % du prix), + filtre RSI, stop en ATR avec break-even, stop 0,3 ATR / objectif 0,45 ATR sans break-even. TOUT perd. Fidèle : DAX −21 532 € (8,8 trades/jour), or −86 041 €. Meilleure variante : DAX −1 449 €, or −1 879 €.
- ⚠️ Bug trouvé et corrigé pendant ce test : après une sortie au stop ou à l'objectif EN COURS de bougie, le script ré-entrait à l'ouverture de cette même bougie, donc à un prix déjà passé. Avec ce bug, l'or donnait un faux +31 180 €. Corrigé dans iannini_test.py et tradia_test.py. À vérifier un jour dans nos anciens scripts de recherche à ré-entrée multiple dans la journée (les lignes de la v1.06 ne font qu'un trade par setup et par jour).
- Rien intégré. Trades : robuste/iannini_tous_trades.csv et robuste/iannini_trades_oct2026.csv.

## 03/11/2026 vers 14h35 (Paris) : test du skill Jakeschincariol/day-trader-skill
- Le dépôt : 11 skills Claude pour le day trading d'actions US (scanner, news, entrée, sortie, « Time Machine », risque, taille, ordres via Alpaca en papier, alertes, résultats d'entreprises, trades du Congrès). Données Yahoo gratuites. Une seule stratégie testable : la cassure du range d'ouverture de 15 min (ORB). Stop au milieu du range, objectif 2R par défaut (1R dans leur exemple), sortie à 15:55 New York, achat seulement.
- Rejoué sur 13 marchés M15 (4 indices dont le DAX + 9 actions US), 2022-2026, 100 €/trade, 4 variantes (achat ou 2 sens, 1R ou 2R), script robuste/dts_orb_test.py. Version fidèle (achat, 2R) : 8 942 trades, 3 643 gagnants, 5 299 perdants, −75 354 € (−61,9 €/jour, environ 7 trades/jour au total). DAX seul : −6 076 €. Sur 52 combinaisons, quelques-unes gagnent sur P et L (TSLA 2 sens 2R, AMD 1R), mais pas leurs réglages voisins : c'est ce que le hasard donne sur 52 essais.
- Rappel utile : notre ligne « DAX 1re bougie » est un ORB, et elle ne gagne qu'avec le filtre de tendance 20 jours et les 2 correctifs. Sans eux, l'ORB brut perd, ce qui est cohérent.
- Leur « Time Machine » (rejouer un setup sur son passé avant d'entrer) et le contrôle PASS/BLOCK existent déjà chez nous (tests contre le hasard, limites du robot). Rien intégré.
- ⚠️ NFLX : les pertes géantes viennent peut-être de mon ajustement de la division par 10, à vérifier avant tout test sur NFLX.
- Trades : robuste/dts_orb_tous_trades.csv, robuste/dts_orb_trades_oct2026.csv.

## 03/11/2026 vers 14h40 (Paris) : test de alpacahq/Momentum-Trading-Example
- Le dépôt : un exemple de code d'Alpaca (un seul script) pour petites actions US de 2 à 13 $ en bougies de 1 min. Achat entre 15 et 60 min après l'ouverture si : hausse de plus de 4 % depuis la veille, prix au-dessus du plus haut des 15 premières minutes, MACD positif et en hausse. Stop au dernier creux, objectif 3R, sortie si le MACD se retourne.
- Rejoué en M15 sur 13 marchés (robuste/alpaca_momentum_test.py), achat seulement, 100 €/trade. Fidèle (seuil 4 %) : 275 trades en presque 5 ans, 111 gagnants, 164 perdants, +76 € (P −250 €, L +326 €). Avec un seuil adapté (0,5 × ATR jour) : 1 692 trades, −1 803 €. Autour de zéro : aucun avantage. Le vrai terrain de cette stratégie (petites actions en 1 min) n'existe pas chez notre broker.
- À noter : AMD sort positif ici aussi (fidèle +505 € sur P, +154 € sur L ; p = 0,09), comme dans le test ORB. Ça fait deux fois. Ce n'est pas une preuve : AMD reste en observation, rien n'est intégré.
- Trades : robuste/alpaca_tous_trades.csv.

## 03/11/2026 vers 14h50 (Paris) : test de gianlucadetommaso/volatile
- Le dépôt : outil Python (TensorFlow, Yahoo) abandonné depuis mai 2023. Chaque jour, il trace une tendance (polynôme de degré 2 sur un an de prix) et note chaque action de « très sous la tendance » à « très au-dessus ». 4 bots d'exemple achètent selon la note et revendent à +3/−10 %, +10/−3 %, +10/−20 % ou +20/−10 %. Ce sont des positions de plusieurs semaines : PAS du day trading.
- Rejoué en journalier (robuste/volatile_test.py, tendance par moindres carrés à la place du modèle bayésien), 21 marchés, 100 € de risque par trade, financement de nuit compté. 2013-2021 : les 4 bots perdent (−197 €, −4 644 €, −1 663 €, −2 443 €). 2022-2026 : ils gagnent (+592 € à +5 357 €), mais des achats AU HASARD avec les mêmes sorties font autant par trade (p = 0,17 à 0,83). Le gain vient de la hausse des marchés (actions US, or), pas du modèle.
- Rien intégré. Trades : robuste/volatile_tous_trades.csv.

## 03/11/2026 vers 14h55 (Paris) : ⚠️ dépôt Blofin-Day-Trading/blofin-day-trading-bot = PIÈGE (logiciel malveillant)
- Le code n'a pas été exécuté. Lu seulement, puis supprimé de la machine de test.
- Le fichier caché .vscode/tasks.json se lance tout seul à l'ouverture du dossier dans VS Code ("runOn": "folderOpen", "task.allowAutomaticTasks": "on"). Il lit une adresse cachée en base64 dans .env.example (http://212.193.3.61:4873/, un serveur npm privé sur une simple adresse IP) et y installe le paquet « ioredis-om-typed », inconnu du registre officiel. C'est la méthode classique des voleurs de mots de passe et de portefeuilles crypto.
- Le README (4 langues, belles images de gains) sert d'appât. Aucune stratégie à tester.
- Règle : avant d'ouvrir un dépôt de « bot de trading » inconnu, vérifier .vscode/, package.json, les scripts d'installation et toute chaîne en base64.

## 03/11/2026 vers 14h45 (Paris) : test de censix/INTRADAY-PartAB → v1.07 (cassure de canal sur l'or)
- Le dépôt : chaîne d'exécution en R pour Interactive Brokers (2015), propre (aucun piège). 2 stratégies d'exemple prévues en bougies de 30-60 s : Bollinger (achat sous la bande basse, sortie à la moyenne) et cassure de canal (achat au-dessus du plus haut des N bougies, sortie au retour à la moyenne N ; N = 20 ou 200). Pas de stop, tout fermé le soir.
- Rejoué en M15 sur 7 marchés (robuste/censix_test.py). Bollinger : perd partout. Cassure N = 20 : perd partout. Cassure N = 200 : gagne seulement sur l'OR.
- Or, cassure 200 bougies, stop 0,6 ATR jour (100 € au stop) : 609 trades sur 2022-2026, +1 201 € sur 2022-24, +2 269 € sur 2025-26, pire baisse −1 193 €, p = 0,008 contre le hasard. 12 réglages voisins sur 12 (N 150-300, stop 0,45-0,75 ATR) gagnants sur 2022-25 ET sur la dernière année, encore gagnants avec frais doublés, à l'achat comme à la vente. Argent, DAX, indices US, forex : ne marche pas (ligne propre à l'or, à confirmer en démo).
- Corrélation journalière avec la v1.06 : 0,06 (avec « or tendance » : −0,04). Les deux lignes tradent ensemble 14 jours sur 120 seulement.
- **v1.07 = v1.06 + ligne ORBREAK** (sans_yen/DayTrader_MT5_v107.mq5), magics 26110700 à 26110704 (ORBREAK = 26110704). Réglages : InpOrBreakN = 200, InpOrBreakStopATR = 0,6. Entrées 10h00-22h45 serveur, tout fermé à 23h00 serveur. Compilée et mise en démo le 03/11 vers 15h (voir plus bas).
- Dernière année, à 1 000 €/trade : v1.07 +96 870 € (v1.06 : +86 510 €), soit +10 360 €. 652 trades (2,5 par jour), 288 gagnants, 362 perdants, 9 mois gagnants sur 12, pire mois −15 740 € (v1.06 : −14 310 €). ORBREAK seule : 124 trades, 62 gagnants, 61 perdants, +10 360 €, pire mois −2 320 €. Cette année, ses ventes ont gagné (+12 290 €) et ses achats un peu perdu (−1 930 €).
- Journal mensuel mis à jour (onglets v1.07 et « Or cassure de canal seule ») et republié. Sauvegarde : robuste/carnet_1an_avant_v107.json. Bandeau corrigé : la démo tourne en v1.06.

## 03/11/2026 vers 15h (Paris) : la v1.07 prend la main sur la démo (demande explicite d'aurele : « la V7 en démo et sur le dépôt GitHub »)
- Vérifié avant : aucune position ouverte sur les 4 lignes de la v1.06 (etat.txt à 14h54), entrées autorisées.
- DayTrader_MT5_v107.mq5 déposé dans MQL5\Experts et compilé dans MetaEditor : 0 erreur, 0 avertissement.
- Script MQL5\Scripts\PasseV107.mq5 compilé (0 erreur, 0 avertissement) avec le modèle Scripts\LanceDayTrader107.tpl. Il refuse un compte réel, refuse s'il reste une position ou un ordre des magics 26110300-302, 26110600-603 ou 26110700-704, remplace la v1.06 sur le graphique DE40 M15 et écrit le résultat dans MQL5\Files\passe_v107.txt.
- Réglages repris de la démo v1.06 : 200 € à l'achat et à la vente (InpRiskMoney=200, InpShortFactor=1.0), perte max 600 €/jour, coupe-circuit −20 %. TradeNotifier n'est pas touché.
- 15h07 (Paris) : aurele a lancé PasseV107 dans MT5 (Claude a seulement le droit de regarder MT5). Rapport passe_v107.txt : compte DEMO MetaQuotes-Demo, 0 position et 0 ordre ouverts, bouton Algo Trading ACTIVÉ, « OK : DayTrader_MT5_v107 (re)lancé sur DE40 » à la place de DayTrader_MT5_v106. TradeNotifier toujours sur EURUSD H1.
- etat.txt mis à jour par la v1.07 à 15h07 : capital 100 000, entrées autorisées, 5 lignes listées (DAX1B, ORIB, ORTEND, DAXST, ORBREAK), aucune position.
- À savoir : le graphique DE40 est en H1 (depuis le 03/11 vers 12h32). Sans effet sur les trades : le robot lit toujours les bougies M15 (et D1) en interne.
- Le suivi des trades réels (suivi_demo/journal_demo.py) compte déjà les magics de la v1.07.
- Fichiers : sans_yen/deploy107/ (robot, script, modèle de graphique).

## 03/11/2026 vers 16h10 (Paris) : v1.08, les protections survivent à un redémarrage de MT5 (bug signalé par aurele)
- Le bug (v1.01 à v1.07) : la perte max du jour (600 €) et le coupe-circuit (−20 % depuis le plus haut) étaient gardés seulement en mémoire. À chaque redémarrage de MT5 (crash, mise à jour Windows, changement de version), le capital de départ du jour était repris au capital du moment et le plus haut aussi. Exemple : −500 € à 14h, redémarrage, le robot pouvait encore perdre 600 € de plus. Arrivé 3 fois le 03/11.
- Correctif I (sans_yen/DayTrader_MT5_v108.mq5) :
  - Au démarrage, le capital du début de journée est recalculé depuis l'historique du compte : solde actuel moins le résultat des trades fermés aujourd'hui (profit, swap, commission, frais ; dépôts exclus). Le plus haut est recalculé en rejouant le solde deal par deal sur tout l'historique.
  - Les deux valeurs et l'état du coupe-circuit sont aussi sauvegardés en variables globales du terminal (touche F3 dans MT5 : DT_<compte>_day, _daystart, _peak, _kill), écrites sur le disque à chaque déclenchement, au moins une fois par minute quand elles changent, et à l'arrêt du robot.
  - On garde toujours la valeur la plus prudente des deux (la plus haute). Le coupe-circuit reste verrouillé après un redémarrage. Pour le relancer volontairement : InpResetKillSwitch = true une fois (le plus haut repart alors du capital actuel), puis remettre false.
  - Au démarrage, le journal Experts affiche « Protections reprises : capital début de journée …, résultat du jour …, plus haut …, coupe-circuit … ».
  - Bonus : une ligne qui a déjà joué son trade aujourd'hui sous la version d'avant (InpPrevMagicBase = 26110700, même rang, même symbole) ne le rejoue pas après le changement de version.
- Nouveaux magics : 26110800 à 26110804. Aucune règle de trading changée : mêmes entrées, mêmes sorties, mêmes mises (200 € à l'achat et à la vente), donc pas de nouveau backtest à faire, les résultats de la v1.07 restent valables.
- Limite connue : un trade ouvert la veille et encore ouvert au début du jour (impossible normalement, tout est fermé à 18h30 ou 23h serveur) ne serait pas compté dans le recalcul depuis l'historique ; la sauvegarde en variable globale le couvre.
- Pas encore compilé (pas de compilateur MQL5 ici) : à compiler dans MetaEditor avant la mise en démo. Fichiers prêts : sans_yen/deploy108/ (robot, script PasseV108.mq5 qui refuse s'il reste un trade des magics 2611(03|06|07)xx, modèle LanceDayTrader108.tpl). Le suivi (suivi_demo/journal_demo.py) compte déjà les magics 261108xx.
- NON déployé : attend le oui d'aurele.

## 03/11/2026 à 16h17 (Paris) : la v1.08 prend la main sur la démo (accord d'aurele à 16h12)
- DayTrader_MT5_v108.mq5 et PasseV108.mq5 déposés et compilés par Claude dans MetaEditor : 0 erreur, 0 avertissement.
- Vérifié avant : aucune position v1.07 ouverte (etat.txt à 16h12).
- 16h17 : aurele a lancé PasseV108. Rapport passe_v108.txt : compte DEMO, 0 position, 0 ordre, Algo Trading ACTIVÉ, « OK : DayTrader_MT5_v108 (re)lancé sur DE40 » à la place de la v1.07. TradeNotifier toujours sur EURUSD H1.
- etat.txt écrit à 16h17 : capital 100 000 €, résultat du jour 0 €, plus haut 100 000 €, coupe-circuit non, entrées autorisées, 5 lignes sans position.

## 03/11/2026 vers 16h45 (Paris) : bug n°2, l'or passe la nuit → v1.09 prête (PAS déployée)
- Le bug, confirmé dans les données et le code : depuis fin mars 2026, la dernière bougie 15 min de l'or est à 22h45 serveur tous les jours (avant : 23h45). Le marché ferme donc à 23h00 serveur. La v1.08 ferme l'or « à partir de 23h00 » en lisant l'heure du dernier prix (TimeCurrent), qui s'arrête à la fermeture. Résultat : ORIB, ORTEND et ORBREAK ne sont jamais fermés le soir, la position passe la nuit et sort le lendemain à l'ouverture (vers 1h serveur). Le stop reste en place, mais un trou à l'ouverture peut le dépasser.
- Pas pu vérifier journal.csv sur le PC (connexion au PC coupée à ce moment-là). D'après le suivi, la démo n'avait encore fait aucun trade sur l'or.
- Test (robuste/or_fermeture.py, avril → octobre 2026, 100 €/trade, 253 trades) : avec le bug, +1 903 €, 191 trades passent la nuit, pire trade −147 € (trou au-dessus du stop). Avec la v1.09 (sortie 22h45 serveur) : +1 943 €, 125 gagnants / 128 perdants, pire trade −102 €, 17 semaines gagnantes sur 32 (bug : 15), pire semaine −360 € (bug : −370 €). Le correctif ne rapporte presque rien (+40 €) : il supprime le risque de nuit jamais testé. Détail par semaine : sans_yen/TEST_V109_FERMETURE_OR.md.
- Correctif J (sans_yen/DayTrader_MT5_v109.mq5) : l'or est fermé à 22h45 serveur (InpGoldCloseHHMM), ou 15 min avant la fin de séance annoncée par le broker si elle est plus tôt ; l'heure utilisée est TimeTradeServer (avance même sans prix) ; pas d'entrée ORBREAK après cette heure. Magics 26110900 à 26110904. Le DAX n'est pas touché (fermé à 18h30, marché encore ouvert).
- Fichiers : sans_yen/deploy109/ (robot, PasseV109 qui refuse s'il reste un trade des magics 2611(03|06|07|08)xx, modèle). Le suivi démo compte les magics 261109xx.
- NON compilée, NON déployée, NON poussée : attend le oui d'aurele.

## 03/11/2026 à 16h33 (Paris) : la v1.09 prend la main sur la démo (accord d'aurele à 16h27)
- DayTrader_MT5_v109.mq5 et PasseV109.mq5 compilés par Claude : 0 erreur, 0 avertissement. Avant : aucune position, pas de journal.csv (aucun trade fermé en démo, donc aucun trade or passé la nuit).
- 16h33 : aurele a lancé PasseV109. Rapport : compte DEMO, 0 position, 0 ordre, Algo Trading ACTIVÉ, « OK : DayTrader_MT5_v109 (re)lancé sur DE40 » à la place de la v1.08. TradeNotifier toujours sur EURUSD H1. etat.txt à 16h33 : coupe-circuit non, entrées autorisées.
- En démo maintenant : v1.09, magics 26110900 à 26110904.

## 03/11/2026 vers 16h55 (Paris) : journal mensuel avec la v1.08 et la v1.09 (demande d'aurele)
- Onglet « v1.09 (or fermé à 22h45) : EN DÉMO », affiché en premier, et onglet « v1.08 » ajoutés. Bandeau : la démo tourne en v1.09 depuis 16h33. Sauvegarde : robuste/carnet_1an_avant_v109.json.
- v1.08 = mêmes trades que la v1.07 (aucune règle de trading changée) : +96 870 € sur la dernière année à 1 000 €/trade.
- v1.09 = trades de la v1.07 avec la sortie de l'or recalculée à 22h45 serveur (robuste/or_fermeture.py, 348 trades or sur 359 retrouvés, les 11 autres gardés tels quels) : 652 trades, 281 gagnants, 370 perdants, +92 640 € à 1 000 €/trade (−4 230 € par rapport à la v1.07), autant de mois gagnants que la v1.07, pire mois toujours mai 2026. Sortir 15 min plus tôt coûte un peu sur le papier, mais évite que l'or passe la nuit.

## 03/11/2026 vers 16h55 (Paris) : la limite de perte du jour rejouée sur la v1.09 (demande d'aurele)
- Onglet « v1.09 avec la limite de 600 €/jour » ajouté au journal mensuel : plus aucune entrée dès que la journée a perdu 3 fois la mise (trades fermés seulement ; le robot compte aussi les trades ouverts).
- Dernière année à 1 000 €/trade : 642 trades au lieu de 652 (10 retirés sur 7 jours), 278 gagnants, 363 perdants, +94 080 € au lieu de +92 640 € (+1 440 €). Pire jour à 200 €/trade : −838 € au lieu de −1 090 €. La limite sert de ceinture de sécurité, elle change peu le résultat.
- Pour comparer (non intégré) : limite à 2 fois la mise (400 €) +92 130 €, pire jour −686 € ; limite à 1 fois la mise (200 €, arrêt après la 1re perte du jour) +107 270 €, pire jour −628 €, mais 173 trades en moins. Ce dernier résultat est trouvé en regardant la même année : à tester sur des mois non vus avant d'y croire (un coupe-circuit après 2 pertes avait été rejeté le 02/11).

## 03/11/2026 vers 17h (Paris) : limite de perte du jour testée sur des mois non vus → on garde 600 €, l'arrêt après 1 perte est REJETÉ
- Test robuste/limite_jour_test.py : lignes de la v1.07/v1.09 (DAX1B, ORIB, ORTEND, DAXST, ORBREAK) de 2023 à 2026. P = 2023 → 02/11/2025 (mois jamais vus par la règle), L = dernière année. Plus d'entrée dès que les trades fermés du jour ont perdu la limite. Comparaison : retirer au hasard le même nombre de trades, 5 000 fois.
- À 100 €/trade, sur P (1 862 trades, +24 390 € sans limite) : limite 3 fois la mise (= 600 € à 200 €/trade) −1 010 €, p = 0,78 ; limite 2 fois −1 210 €, p = 0,38 ; arrêt après la 1re perte −5 490 € (486 trades retirés), p = 0,41. Sur L : +200 €, +210 €, +1 570 € (p = 0,01).
- Conclusion : l'arrêt après la 1re perte ne gagnait que sur la dernière année, il perd sur les 3 années d'avant. C'est de la chance, pas une règle. REJETÉ.
- La limite actuelle (3 fois la mise) coûte presque rien (−1 010 € sur près de 3 ans, +200 € sur la dernière) et réduit le pire jour (−4,9 R → −4,2 R sur P ; −5,8 R → −4,2 R sur L). On la garde comme ceinture de sécurité. Rien ne change dans le robot.

## 03/11/2026 vers 20h (Paris) : v1.10, Bitcoin et Ethereum (demande d'aurele) : PRÊTE, NON DÉPLOYÉE
- MetaQuotes-Demo n'a aucun BTCUSD ni ETHUSD (12 202 symboles listés). aurele a choisi de rester chez ce broker et de passer par les ETF cotés aux heures de Wall Street (16h30-23h00 serveur, 15h30-22h00 Paris, lundi-vendredi, pas de week-end). ETHA est désactivé chez ce broker.
- Export M15 de 10 ETF (script MQL5\Scripts\ExportCrypto.mq5, lancé par Claude depuis MetaEditor). Données : crypto/data/.
- Test (crypto/etf_test.py, 6 familles, 8 ETF, conception avant 2025, validation 2025-2026, 100 €/trade) : seule la **cassure de canal** tient (9 réglages sur 9 gagnants sur les deux périodes pour FBTC, GBTC, ETHE, FETH, ETHW). Rejetés : supertrend (perd en 2025-26), élan de la journée, élan de la 1re demi-heure, Bollinger (perdent), cassure du range d'ouverture (instable).
- Ligne K CRYPTOBRK : canal 50 bougies 15 min, stop 0,6 ATR 14 jours, sortie à la moyenne 50 ou à 22h45 serveur, signal dès 16h45 serveur. FBTC + ETHE. IBIT écarté (cent de spread plus lourd sur un prix de 44 $, ventes perdantes, nul avec coûts x 2).
- FBTC + ETHE : avant 2025 189 trades +2 226 € ; 2025-26 464 trades (230 G / 234 P) +2 617 € ; dernière année 249 trades (127 G / 122 P) +2 246 €, 25 semaines gagnantes sur 51. Coûts x 2 : +3 979 €. Hasard : p = 0,0002. Détail : crypto/RESULTATS_CRYPTO.md.
- v1.10 complète, dernière année : 901 trades, +11 510 € contre +9 264 € pour la v1.09 (+2 246 € à 100 €/trade, +22 460 € à 1 000 €/trade). Ajoutée au journal mensuel (sauvegarde robuste/carnet_1an_avant_v110.json).
- Robot : sans_yen/DayTrader_MT5_v110.mq5, magics 26111000 à 26111006 (InpPrevMagicBase 26110900). Fermeture 19h45 serveur les jours où Wall Street ferme tôt (InpEarlyCloseDays). Fichiers : sans_yen/deploy110/ (robot, PasseV110, modèle). NON compilée, NON déployée, NON poussée : attend le oui d'aurele.

## 06/11/2026 vers 20h (Paris) : limite de durée des trades (demande d'aurele) : REJETÉE
- Test sur la v1.10, dernière année, 100 €/trade, mêmes entrées, sortie forcée après 30 min, 1 h ou 2 h (robuste/limite_duree.py, détail sans_yen/TEST_LIMITE_DUREE.md).
- v1.10 actuelle +11 510 € ; 30 min max +356 € ; 1 h max +1 711 € ; 2 h max +2 097 €. Les lignes de tendance (DAX 1re bougie, supertrend DAX, or tendance, cassure de canal or) passent à zéro ou en perte : elles gagnent en durant. Seule l'Initial Balance or ne bouge presque pas.
- Aucune nouvelle version créée. Démo v1.09 non touchée.

## 06/11/2026 vers 21h20 (Paris) : v1.11, correctif « 2e ordre après redémarrage » : PRÊTE, NON DÉPLOYÉE
- Vu en démo (v1.09) le 06/11 : ORIB pose un achat limite XAUUSD 1,2 lot à 4050,50 à 17h15. Le PC s'éteint à 20h19. Au redémarrage de 21h12, le robot a oublié cet ordre et en pose un 2e identique. Les 2 ordres sont annulés à 21h15 comme prévu (jamais exécutés, 0 €). Si le prix était revenu, le risque aurait été doublé (400 € au lieu de 200 €).
- L ORIB : un ordre en attente déjà posé aujourd'hui (cette version ou celle d'avant) compte comme le trade du jour, et l'annulation de 22h15 serveur vise aussi les ordres de la version d'avant. Aucune règle de trading changée : résultats des tests identiques à la v1.10 (les tests ne simulent pas les redémarrages).
- Robot : sans_yen/DayTrader_MT5_v111.mq5 (base v1.10), magics 26111100 à 26111106 (InpPrevMagicBase 26110900). NON compilée, NON déployée, NON poussée.

## 10/11/2026 vers 18h30 (Paris) : « améliorer nos trades et nos gains » (demande d'aurele) → v1.12, mise par ligne : PRÊTE, NON DÉPLOYÉE
- Constat n°1 : la démo v1.09 a fait 0 trade en 6 jours de bourse, parce que MetaTrader est presque toujours fermé (04/11 : 1 min, 05/11 : 8 s, 09/11 : 10 s, 10/11 : 8 s). Sur la dernière année, les 20 meilleurs trades (2 % des 901) rapportent +13 859 €, plus que le gain total (+11 510 €) : un robot éteint la moitié du temps tombe à +5 772 € en médiane.
- M Mise par ligne (robuste/mises_par_ligne.py) : multiplicateurs choisis sur 2023 → 02/11/2025 seulement (avantage / variance par ligne, bornés 0,5 à 2, arrondis) : DAX1B 0,6, ORIB 2,3, ORTEND 0,6, DAXST 0,6, ORBREAK 0,9, CRYPTOBRK 1,5. Dernière année (jamais vue), 100 €/trade en moyenne : +11 817 € (mise égale +11 510 €), pire baisse −1 229 € (−1 660 €), pire semaine −622 € (−1 116 €), 31 semaines gagnantes sur 53 (29). Mêmes 901 trades, 408 G / 490 P. Hasard : 0,7 % des 5 040 répartitions des mêmes mises font aussi bien. À pire baisse égale, mises × 1,35 : +15 958 €.
- Limites : sur 2023-25 la mise égale gagne environ 14 % de plus au total (gros gains du DAX), la v1.12 lisse sans créer d'avantage ; plus de poids sur ORIB (67 trades par an) ; une perte ORIB = 2,3 × la mise de base (460 € avec 200 €, pour une limite du jour de 600 €).
- REJETÉS le même jour : crypto sans entrée après 18h (perd sur P), supertrend DAX sans l'heure perdante (elle change de période en période), ORBREAK dans un seul sens (le sens s'inverse). EN OBSERVATION : ORBREAK sans entrée après 17h Paris (P +240 €, p 0,13 ; L +437 €, p 0,013 ; perd sur P avec 16h).
- Robot : sans_yen/DayTrader_MT5_v112.mq5 (base v1.11), magics 26111200 à 26111206, InpPrevMagicBase 26110900. Multiplicateurs à 1 = v1.11. NON compilée, NON déployée, NON poussée. Rapport : sans_yen/AMELIORER_GAINS.md.

## 10/11/2026 vers 18h10 (Paris) : aurele choisit de passer la démo en v1.12 (carte de décision), fichiers prêts, EN ATTENTE du dépôt par aurele
- Choix d'aurele sur la carte « Choisir la suite pour améliorer les gains du bot » : « Passer la démo en v1.12 » (mise moyenne inchangée, 200 € de base).
- Fichiers : sans_yen/deploy112/ (DayTrader_MT5_v112.mq5, PasseV112.mq5 qui refuse s'il reste un trade ou un ordre d'une ancienne version, LanceDayTrader112.tpl). Petit correctif avant compilation : conversion (int) sur le MathMin de l'heure de fermeture des ETF.
- Depuis cette session, le PC est en lecture seule pour Claude : c'est aurele qui dépose les 3 fichiers (robot dans MQL5\Experts, script et modèle dans MQL5\Scripts), compile (F7) et lance PasseV112. La v1.10, la v1.11 et la v1.12 n'ont encore jamais été compilées : en cas d'erreur, lire logs\metaeditor.log sur le PC et corriger.
- Après le passage : vérifier MQL5\Files\passe_v112.txt et le journal du jour (7 lignes « Actif », magics 26111200 à 26111206, FBTC et ETHE acceptés).

## 13/11/2026 vers 14h15 (Paris) : relevé de la démo du 10 au 13/11 et v1.13, correctif « taille des trades sur l'or » : PRÊTE, NON DÉPLOYÉE
- Démo (toujours en v1.09, la v1.12 n'a pas été déposée) : 1 trade. Vente or ORBREAK 0,31 lot, ouverte le 10/11 à 17h58 (Paris) à 4 020,59, fermée le 11/11 à 15h39 à 4 017,34 : +89,58 € (+0,46 R selon le robot). Gardée 21h40, nuit comprise : MT5 n'était pas ouvert à 21h45 (fermeture de l'or), le robot l'a fermée au redémarrage du lendemain. Au pire du trade, l'or est monté jusqu'à 4 066,94 (46 $ contre nous).
- MT5 n'a presque pas tourné : 7 s le 10/11 à 14h41, puis à partir de 17h58 ; 16 s le 11/11 ; 7 min le 12/11 ; ouvert depuis 11h49 le 13/11.
- PROBLÈME TROUVÉ : TradeNotifier (calcul du broker, OrderCalcProfit) annonçait un risque de 1 738,84 € pour ce trade, le robot croyait 193,90 € (tick value du broker). Le gain réel (+89,58 € pour 3,25 $ × 0,31 lot) confirme le calcul du broker : le robot misait environ 9 fois trop sur l'or. Les R du journal du robot (MFE, MAE, résultat en R) sont aussi faussés d'autant.
- v1.13 = v1.12 + correctif N : taille des lots et risque calculés par le broker (OrderCalcProfit), en gardant la valeur la plus prudente ; message dans le journal si les deux valeurs ne collent pas. Aucune règle d'entrée ou de sortie changée. Magics 26111300-306. Fichiers : sans_yen/DayTrader_MT5_v113.mq5 et sans_yen/deploy113/ (robot, PasseV113, LanceDayTrader113.tpl). Pas encore compilée.
- 13/11 vers 14h10 (Paris) : aurele choisit « Installer la v1.13 » (carte de décision). Le dépôt sur le PC par Claude a été refusé (PC en lecture seule) : c'est aurele qui dépose, compile (F7) et lance PasseV113. EN ATTENTE.
- 14/11 vers 12h40 (Paris) : sur demande d'aurele (« fait le passe la v13 »), Claude a compilé la v1.13 et PasseV113 dans MetaEditor sur le PC (0 erreur ; le plantage de la veille venait de MetaEditor, réglé en le relançant). MT5 n'est accessible qu'en lecture : aurele doit glisser PasseV113 sur le graphique DE40. EN ATTENTE.
- 14/11 12h41 (Paris) : DÉMO PASSÉE EN v1.13. PasseV113 a retiré la v1.09 et posé la v1.13 sur DE40 (le rapport passe_v113.txt dit ECHEC car il a vérifié trop tôt, mais le journal MT5 montre « DayTrader_MT5_v113 loaded successfully » à 12h41:26). aurele l'a reposée à la main à 12h44 (même réglage). Magics 26111300-306, 7 lignes actives (dont CRYPTOBRK FBTC et ETHE), risques par ligne : DAX1B 120 €, ORIB 460 €, ORTEND 120 €, DAXST 120 €, ORBREAK 180 €, CRYPTOBRK 300 €. Algo Trading actif.

## 19/11/2026 vers 16h55 (Paris) : journal mensuel mis à jour avec la v1.13 (demande d'aurele)
- Ajout de la v1.13 (en démo depuis le 14/11 12h41) au journal mensuel, en tête de liste. Trades de test = ceux de la v1.12 (robuste/mises_par_ligne_trades.csv, colonne eur_v112) : le correctif N ne change aucun trade en test.
- Dernière année (03/11/2025-02/11/2026), 100 €/trade en moyenne : 901 trades, 408 gagnants, 490 perdants, +11 817 € (v1.10 : +11 510 €), 31 semaines gagnantes et 22 perdantes (v1.10 : 29/24), pire semaine −622 € (v1.10 : −1 116 €), meilleure +1 947 €.
- Notes du haut corrigées : la démo tourne en v1.13 (plus en v1.09). Script robuste/carnet_v113.py, sauvegarde robuste/carnet_1an_avant_v113.json.

## 23/11/2026 vers 16h30 (Paris) : week-end perdant et v1.14 (PRÊTE, NON COMPILÉE, NON DÉPLOYÉE)
- Démo du 20/11 au 23/11 : 5 trades fermés le 23/11, 0 gagnant, 5 perdants, −1 180,15 €. Capital : 99 198,39 €.
  - Or ORTEND (ouvert le 20/11 à 9h00) : −92,08 €.
  - Or ORBREAK (ouvert le 20/11 à 19h30) : −165,85 €.
  - FBTC (ouvert le 20/11 à 16h30) : −376,40 €.
  - ETHE (ouvert le 20/11 à 16h30) : −449,79 €.
  - Or ORTEND (ouvert le 23/11 à 9h45) : −96,03 €.
- Cause : le PC s'est éteint le 20/11 à 20h10 (Paris), avec 4 positions ouvertes. Elles valaient +633 € à 19h30. Elles sont restées ouvertes tout le week-end et ont touché leur stop à la réouverture.
- Deuxième défaut : la perte au stop des ventes crypto a été de 376 € et 450 € pour 300 € prévus.
- v1.14 = v1.13 + les correctifs suivants :
  - O : stop recalé sur le vrai prix obtenu, et lots en trop fermés si le risque dépasse la mise de plus de 10 %.
  - P : le vendredi, plus d'entrée et tout est fermé à 20h00 serveur, soit 19h Paris (InpFridayCloseHHMM, 0 = off).
  - Q : si MT5 se ferme un vendredi, le robot ferme ses positions avant de s'arrêter.
  - R : quand le marché est fermé, une seule tentative de fermeture toutes les 5 minutes au lieu d'une à chaque tick.
  - S : cassures de canal, plus d'entrée dans les 15 minutes avant la fermeture.
  - Magics 26111400-406. Fichier : sans_yen/DayTrader_MT5_v114.mq5.
- Test sur la dernière année (03/11/2025 → 02/11/2026), à 100 €/trade (robuste/v114_test.py ; détail par semaine et par jour dans v114_semaines.csv et v114_jours.csv) :

  | | v1.13 | v1.14 |
  |---|---|---|
  | Trades | 901 | 888 |
  | Gagnants | 408 | 397 |
  | Perdants | 490 | 491 |
  | Total | +11 510 € | +10 674 € |
  | Semaines gagnantes | 29/53 | 29/53 |
  | Pire semaine | −1 116 € | −1 141 € |
  | Pire baisse | −1 744 € | −1 882 € |

  - Le coût vient de la fermeture du vendredi (robuste/vendredi_test.py) : fermer à 19h, 20h, 21h ou 22h serveur coûte de 777 € à 1 444 € par an.
  - O, Q et R ne changent aucun trade en test, puisque le test suppose déjà le stop à la bonne distance du prix d'entrée.
  - Le week-end du 20/11 a coûté à lui seul environ 1 700 € de différence (+633 € à −1 084 €).

## 01/12/2026 vers 19h40 (Paris) : faux coupe-circuit et ordre limite oublié, correctifs T et U ajoutés à la v1.14 (toujours NON COMPILÉE, NON DÉPLOYÉE)
- PC injoignable du 23/11 au 01/12. Rattrapage : 2 trades sur l'or, +421,50 €. Capital : 99 619,89 €.
  - ORBREAK, vente ouverte le 25/11 à 12h45 : −121,14 €, stop touché à 21h22 pendant que MT5 était fermé.
  - ORIB, vente : +542,64 €. L'ordre limite a été posé le 24/11 à 16h45. Il n'a jamais été annulé, puisque le PC était éteint à 20h39. Il a été exécuté le 26/11 à 3h34, puis l'objectif a été atteint à 11h35.
  - Les deux trades ont été ajoutés à la main dans suivi_demo/corrections.csv. journal_demo.py accepte maintenant une correction qui décrit un trade entier.
- Défaut 1 : le 27/11 à 12h57, MT5 a démarré avant d'être connecté au compte.
  - Le robot a lu un capital de 0 €, en a conclu à une baisse de plus de 20 % et a déclenché le coupe-circuit.
  - Le coupe-circuit est enregistré dans la variable globale DT_<compte>_kill : le robot ne prend plus de trade depuis.
  - Pour le relancer : InpResetKillSwitch = true une fois, puis false.
- Défaut 2 : l'ordre limite ORIB était en GTC. Il n'est annulé à 22h15 serveur que si MT5 tourne.
- v1.14 complétée :
  - T : un capital à 0 (compte pas encore connecté) est ignoré pour le coupe-circuit et pour le capital de début de journée.
  - U : l'ordre limite ORIB est posé avec une expiration à 22h15 serveur chez le broker si le symbole l'accepte, sinon en GTC comme avant.
- Aucun effet en test : ni l'un ni l'autre ne change les trades du test sur un an. Magics inchangés (26111400-406).
- Attention : la variable globale du coupe-circuit est commune à v1.13 et v1.14. Il faut la remettre à zéro avant tout passage en v1.14.
