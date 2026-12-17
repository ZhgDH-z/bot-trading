# Fonds DAX et EWG l'après-midi : test du 19/11/2026

**Verdict : rejeté. Aucune stratégie ne gagne après les frais, ni avant 2025, ni en 2025-2026. Rien n'est ajouté au robot et la démo n'est pas touchée.**

## Ce qui a été exporté (script `ExportDax.mq5`, lancé depuis MetaEditor le 19/11 vers 18h40, heure de Paris)
- **DAX** (Global X DAX Germany ETF) : tradable (mode de trading 4 = complet), coté de 15h30 à 22h00 à Paris, du lundi au vendredi. Il est **très peu échangé** : en médiane 1 à 6 ticks par bougie de 15 min, et seulement 26 500 bougies en 10 ans (environ 10 par jour au lieu de 26). Son spread monte à 0,07 $ en 2025 et à 0,21 $ en 2026, pour un prix de 45 $.
- **EWG** (iShares MSCI Germany), ajouté pour comparaison : même horaire, tradable, beaucoup plus liquide (spread de 0,01 $).
- **DE40** : la fiche confirme « mode de trading 0 » (désactivé).

## Protocole (le même que pour les ETF crypto, fixé avant de regarder)
- Conception : 2016-2024. Validation : 2025-2026.
- 6 familles et 9 à 12 réglages voisins par famille : cassure du range d'ouverture, cassure de canal, supertrend (l'équivalent de DAXST), élan de la journée, élan de la 1re demi-heure, Bollinger.
- 100 € de risque par trade. Coût : spread de chaque bougie, au moins 1 cent, × 1,2.
- Tout est fermé à 21h45, heure de Paris.

## Résultats (réglage du milieu de chaque famille, 100 € par trade, coût plafonné à 0,5 R par trade)

| ETF | Famille | Trades | Gagnants | Perdants | Sans frais | Avec frais | 2025-2026 | Dernière année |
|---|---|---|---|---|---|---|---|---|
| EWG | Range d'ouverture | 2 624 | 1 239 | 1 385 | +1 998 € | −24 032 € | +321 € | +309 € |
| EWG | Canal | 969 | 442 | 527 | +916 € | −4 527 € | −895 € | −788 € |
| EWG | Supertrend | 784 | 311 | 473 | +4 928 € | −6 720 € | +58 € | +35 € |
| EWG | Élan | 2 623 | 1 189 | 1 434 | +4 728 € | −12 158 € | −1 299 € | −1 392 € |
| EWG | 1re demi-heure | 2 456 | 911 | 1 545 | +1 661 € | −14 092 € | −1 159 € | −932 € |
| EWG | Bollinger | 1 081 | 414 | 667 | −1 472 € | −15 869 € | −2 572 € | −1 204 € |
| DAX | Range d'ouverture | 439 | 156 | 283 | −260 € | −13 144 € | −12 819 € | −6 380 € |
| DAX | Canal | 603 | 231 | 372 | −815 € | −10 118 € | −6 415 € | −3 909 € |
| DAX | Supertrend | 559 | 203 | 356 | −1 447 € | −12 922 € | −8 363 € | −6 100 € |
| DAX | Élan | 1 012 | 357 | 655 | −2 079 € | −22 406 € | −13 660 € | −8 522 € |
| DAX | 1re demi-heure | 271 | 42 | 229 | −198 € | −9 012 € | −8 158 € | −3 690 € |
| DAX | Bollinger | 395 | 142 | 253 | −525 € | −9 735 € | −6 810 € | −2 212 € |

- Sur la grille complète (66 réglages par ETF), **0 réglage gagne avant 2025** et 2 seulement gagnent en 2025-2026 (supertrend EWG, quelques euros).
- Contre le hasard : p entre 0,07 et 0,81. Aucun ne passe le seuil de 0,05.
- Comme aucune ligne n'est retenue, il n'y a pas de détail par semaine ni par jour.

## Pourquoi ça ne marche pas
1. **Sur le fonds DAX, il n'y a aucun avantage, même sans frais.** Toutes les familles perdent avant frais. Le fonds est trop peu échangé : prix qui sautent, bougies manquantes, spread énorme.
2. **Sur EWG, il y a un petit avantage avant frais** (+0,01 à +0,06 R par trade), mais le spread coûte plus cher (0,05 à 0,14 R par trade).
3. **L'après-midi américain arrive trop tard.** Le gros mouvement du marché allemand se fait le matin (9h à 12h). À 15h30, l'ETF ouvre avec ce mouvement déjà dans son prix.

## Ce qui reste possible pour trader le DAX
- Ouvrir une démo chez un broker qui propose l'indice **GER40/DE40 en CFD tradable** (heures de Francfort). C'est le seul moyen de faire tourner DAX1B et DAXST. Le compte est à ouvrir par aurele.
- Sinon, garder l'or et la crypto (configuration actuelle de la démo).

Fichiers : `ExportDax.mq5`, `dax_test.py`, `data/` (exports), `resume_familles.txt`.
