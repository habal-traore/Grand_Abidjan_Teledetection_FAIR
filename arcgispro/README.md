# Traitements ArcGIS vérifiés

Les scripts de reproduction sont regroupés dans
`../reproducibility/2026-11-27/`. Utiliser le Python fourni par ArcGIS Pro
3.7.3 avec Spatial Analyst, NumPy 2.3.5 et SciPy 1.16.3.

Harmonisations, masques, découpage OSM, V1/V2/V3, Markov B et convergence
ont des comparaisons aux références archivées. Les variantes de protection
et de départage stable restent séparées des scénarios historiques.
Chaque outil exige des sorties nouvelles ; lire les README et protocoles.

Les anciens notebooks ne doivent pas être lancés directement sur les
sources : certains blocs historiques écrivent dans la géodatabase active.
`inventory_gdb.py` reste un outil d’inventaire ; il ne valide pas les modèles.
Les commandes consolidées sont dans `../docs/EXECUTION_ET_TRACABILITE.md`.
