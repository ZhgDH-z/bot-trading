# Journal « ANT fantôme » (demande d'aurele du 20/11/2026)

Anthropic est cotée au Nasdaq depuis le 19/11/2026, sous le symbole **ANT** (introduction à 83 $). aurele a choisi la piste 1 :
1. vérifier si le broker (MetaQuotes-Demo) a le symbole et s'il est tradable ;
2. suivre chaque jour, sans passer d'ordre, ce qu'aurait fait la règle « ouverture US, on suit ».

Ce n'est **pas** une validation : il n'y a pas d'historique, donc pas de test sur des mois non vus ni de comparaison au hasard. Rien n'entre dans le robot sans ce test.

## La règle suivie (copiée de `scalping/nasdaq_ouverture.py`)
- 1re bougie 15 min de la séance US : 16h30 serveur, soit 9h30 à New York et en général 15h30 à Paris.
- Bougie haussière → achat. Bougie baissière → vente. Bougie plate → rien.
- Entrée à la clôture de cette bougie (vers 15h45 à Paris). Stop à 1 ATR 15 min. Sortie au stop, sinon au bout d'1 h.
- Coûts : écart × 1,2, avec au moins 1 cent.
- Résultats en euros à 100 € et à 200 € de risque par trade.
- Différence avec le test Nasdaq : une action ne cote pas la nuit. La 1re bougie contient donc l'écart de la nuit, et l'ATR est un peu plus grand.

## Fichiers
- `ExportANTLive.mq5` : un **service** MT5 qui ne passe aucun ordre.
  - Toutes les heures, il cherche dans tous les symboles du serveur ceux qui s'appellent ANT, ou dont la description contient « Anthropic ». Il écrit le résultat dans `MQL5\Files\export_ant\ANT_recherche.csv` (avec le mode de trading : 4 = complet, 0 = désactivé).
  - Toutes les 5 minutes, il écrit les bougies 15 min fermées dans `MQL5\Files\export_ant\ANT_live.csv`.
- `ant_fantome.py` : le simulateur. Il produit `ant_fantome_trades.csv`, `ant_fantome_jours.csv` et `ant_fantome_journal.csv` (les jours sans trade, avec la raison).

## Installation sur le PC (avec le oui d'aurele)
Déposer `ExportANTLive.mq5` dans `MQL5\Services`, compiler avec F7 dans MetaEditor, puis faire Navigateur > Services > clic droit > Ajouter un service > ExportANTLive.

## Mise à jour (bilan de 22h30)
```
cd /mnt/project-files/bot-trading-video/ant_fantome
python3 -I ant_fantome.py <ANT_live.csv stagé> --sortie .
```
