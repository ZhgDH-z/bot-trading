# Journal des trades réels de la démo (DayTrader v1.06)

Tableau publié : https://claude.ai/artifact/FTeSZ1evqSUkh3S6piMmSd (type Dashboard, 4 sources CSV).

## Mise à jour (lecture seule du PC, prévenir aurele avant)
1. Copier depuis `C:\Users\Aurèle\AppData\Roaming\MetaQuotes\Terminal\D0E8209F77C8CF37AD8BF550E51FF075\` :
   `MQL5\Files\DayTrader\journal.csv` (existe dès le 1er trade fermé), `etat.txt`, `outbox\*.txt`, `archive\*.txt`,
   `MQL5\Logs\AAAAMMJJ.log`, `logs\AAAAMMJJ.log` (jours depuis le 03/11/2026).
2. `python3 -I journal_demo.py <copie_du_terminal> donnees` : écrit trades.csv, jours.csv, evenements.csv, etat.csv.
3. Uploader chaque CSV comme asset du tableau, puis `update` du dataset correspondant (`source.url`, `updated`, `edit`).

## Sources des colonnes
- Trades fermés : `journal.csv` du robot (heures serveur converties en heure de Paris : serveur = UTC+2, UTC+3 l'été américain).
- Stop et objectif : fichier OUVERTURE (outbox/archive), seule trace des niveaux posés.
- « À 100 € » = résultat en R × 100 (la démo risque 200 € par trade).
- Événements : journaux MT5 (ordres refusés, coupures, relances, Algo Trading, rapports).

4. Piège : copier les CSV dans le scratchpad avant l'envoi (un envoi direct depuis /mnt/project-files échoue et redemande l'autorisation à aurele).
