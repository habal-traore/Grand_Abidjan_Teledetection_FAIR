# Ordre d'exécution cible

Chaque traitement doit produire un journal comprenant : date UTC, commit Git, version du logiciel, paramètres, versions/empreintes des entrées, sorties et contrôles.

| N° | Étape | Outil principal | Preuve à conserver |
|---|---|---|---|
| 00 | AOI, territoires et sources | SIG | Fichiers et provenance |
| 01 | Composite Landsat et indices | GEE | Script, dates, assets, paramètres |
| 02 | Apprentissage / classification RF | GEE | Strates, classes, échantillons, paramètres |
| 03 | Export de cartes OCS | GEE | Tâches d'export et identifiants |
| 04 | Harmonisation, masque, binaires | ArcPy/Python | Grille commune, statistiques de pixels |
| 05 | Changements urbains | Python | Transitions, surfaces, sommes |
| 06 | Validation | SIG/Python | Points, matrice pondérée, IC |
| 07 | Modèles spatiaux | ArcPy/Python | Sources, paramètres, seed, sorties |
| 08 | Diagnostics et comparaisons | Python | Tableaux par date, territoire, scénario |
| 09 | Cartographie et graphiques | ArcPy/Python | SVG/PNG/PDF et scripts exacts |
| 10 | Archive de version | GitHub/Zenodo | Release, licences, identifiants |

Ne pas appliquer de persistance forcée aux cartes **historiques** ; la persistance des zones urbaines est une hypothèse des **scénarios futurs**, à documenter séparément.
