# Journal « DAX fantôme » (demande d'aurele du 19/11/2026)

Le DE40 n'est pas tradable chez MetaQuotes-Demo. Ce journal rejoue quand même les lignes DAX du robot v1.13 (DAX1B et DAXST) sur les vrais prix du DE40, à **200 € de risque par trade**, comme si le bot pouvait trader le DAX.

- `dax_fantome.py` : les règles sont recopiées de `sans_yen/DayTrader_MT5_v113.mq5`. Le script est vérifié sur la dernière année :
  - DAXST : 223 entrées sur 223 identiques au backtest ;
  - DAX1B : 64 sur 70, les écarts viennent des semaines où l'heure d'été est décalée entre Paris et New York.
  - Le 19/11, le simulateur trouve la vente DAXST de 13h15 que le vrai robot a tenté de passer à 13h15 (refusée, code 10017).
- Non simulé : la perte max du jour, le coupe-circuit et le garde-fou « spread anormal ».
- Sorties :
  - `dax_fantome_trades.csv` : un trade par ligne, avec le gain ou la perte en € ;
  - `dax_fantome_jours.csv` : un total par jour ;
  - `dax_fantome_journal.csv` : les raisons de non-trade de DAX1B.

## Mise à jour (bilan de 22h30)
Prix : `MQL5\Files\export_dax\DE40_live.csv`, écrit par le service `ExportDE40Live`, s'il est installé. Sinon, relancer le script `ExportDax` (qui produit `DE40_M15.csv`).

```
cd /mnt/project-files/bot-trading-video/dax_fantome
python3 -I dax_fantome.py ../dax_etf/data/DE40_M15.csv <DE40_live.csv stagé> --depuis 2026-11-03 --mise 200 --sortie .
```

Les deux fichiers sont fusionnés : le gros historique sert à calculer l'ATR et la tendance, le fichier « live » apporte les derniers jours.
