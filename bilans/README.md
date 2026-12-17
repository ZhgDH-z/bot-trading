# Bilans de la démo (tableau demandé par aurele le 19/11/2026)

Tableau : https://claude.ai/artifact/CcuUEChQPqHm5JjYTzqcMy (type Dashboard).
- Sources : `bilans` (bilans.csv) et `trades` (tous_trades.csv).
- Calculs : `totaux` et `semaines`.
- La page est dans le store, à `files/index.html` (copie locale : index.html).

## Mise à jour (à chaque passage du journal, surtout à 22h30)
1. Lancer `journal_demo.py`, puis `dax_fantome.py` (voir leurs README).
2. `python3 -I bilans.py` : réécrit bilans.csv et tous_trades.csv.
3. Copier les 2 CSV dans le scratchpad, les envoyer comme assets du tableau (un par appel), puis faire un `update` des datasets `bilans` et `trades` avec `source.url`, `updated` et `if_version`.
