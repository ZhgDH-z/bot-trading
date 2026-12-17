# Revue de la branche `ameliorations` — commit 8b4323a (Melvin + son Claude), revue le 03/11/2026 vers 16h30 (Paris)

## Contenu
1. `sans_yen/DayTrader_MT5_v108.mq5` : une AUTRE v1.08, écrite à partir de la v1.07, mêmes magics (26110800-804) que la v1.08 de main qui tourne en démo depuis 16h17.
   - I : protections sauvegardées (variables globales). Déjà dans la v1.08 de main, en plus complet (recalcul depuis l'historique des deals + magics de la version d'avant).
   - J : fermeture de l'or à 22h50. Déjà traité par la v1.09 préparée dans le fil « Rendre les protections persistantes » (22h45 + horloge TimeTradeServer qui avance même sans cotation).
2. `robuste/ecart_horaire.py` : diagnostic heures serveur / heure d'été. Relancé ici : résultats identiques à ceux du commit.
3. `suivi_demo/demo_vs_test.py` : rapport démo contre backtest. Testé sur un faux journal (63 trades de septembre 2026) : tourne, totaux justes.
4. README : correction du diagnostic heure d'été (le serveur suit l'heure européenne, c'est New York qui glisse). Vérifié par ecart_horaire.py.

## Sécurité (fait vérifié)
Aucun .vscode, .github, script d'installation, exécutable, DLL, WebRequest, téléchargement, base64 ni adresse IP. Python : lecture de CSV/JSON du dépôt, écriture seulement du rapport HTML demandé. MQL5 : variables globales du terminal et fichiers DayTrader\ habituels.

## Test indépendant du bug de l'or (estimation : risque reconstitué à partir de l'ATR)
Trades or de la v1.07 depuis le 30/03/2026 qui sortent en fin de journée : 174, à 100 €/trade.
- Sortie avant 23h00 (backtest, = correctif) : +4 471 €, 107 gagnants / 66 perdants.
- Position gardée la nuit (v1.07 réelle) : +4 558 €, 107 / 65.
- Écart : +87 € en 7 mois, écart-type 27 €/trade. Pire nuit −124 € (vendredi 17/04, week-end), meilleure +104 €. Vendredis : −139 € sur 23 trades.
Conclusion : la nuit ne rapporte rien de prouvé, c'est du risque gratuit. Le correctif est juste, mais il est déjà fait (v1.09).
Détail trade par trade : test_or_nuit_trades.csv.

## Verdict
- NE PAS fusionner la branche telle quelle : elle remplacerait le fichier v1.08 en démo par un code différent avec les mêmes magics.
- À reprendre : demo_vs_test.py, ecart_horaire.py, correction du README.
- Règle proposée par l'ami (ne plus changer la stratégie de la démo pendant 8 à 12 semaines) : d'accord.
