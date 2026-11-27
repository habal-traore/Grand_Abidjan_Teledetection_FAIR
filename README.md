# Grand Abidjan : télédétection et simulations urbaines (2000–2050)

**Projet de reproductibilité scientifique** de l'article sur les dynamiques spatiotemporelles et les simulations prospectives de l'expansion urbaine du Grand Abidjan.

**Responsable scientifique :** Habal Kassoum Traoré.

> **État du dépôt : amorçage méthodologique.** La chaîne complète n'est pas encore reproductible de bout en bout. Les scripts GEE originaux, les échantillons de classification, les masques et les codes ayant produit toutes les simulations doivent encore être recensés et vérifiés. Les nombres ci-dessous proviennent du manuscrit, et non d'une nouvelle exécution des calculs.

## Chaîne scientifique cible

1. **GEE** : Landsat Collection 2 Level-2 (2000, 2020 et 2026), masques de nuages, correction des facteurs d'échelle, composites, indices spectraux, apprentissage et classification Random Forest.
2. **Harmonisation géographique** : grille commune en **EPSG:32630**, résolution **30 m**, nomenclature à six classes et extraction de la classe urbaine.
3. **Analyse des changements** : surfaces, gains, pertes apparentes, transitions, fragments et statistiques par territoire.
4. **Validation indépendante** : interprétation Sentinel-2, matrice de confusion, estimation des surfaces ajustées et incertitudes.
5. **Simulations** : scénarios tendanciels V1–V3 et scénario Markov_CA_B pour 2030, 2040 et 2050.
6. **Restitution** : tableaux, cartes, graphiques et comparaison spatiale des scénarios.

Les étapes, hypothèses et outils ne doivent être qualifiés de **validés** que si leurs sources exactes, paramètres et sorties ont été contrôlés.

## Repères numériques du manuscrit (non recalculés ici)

| Indicateur | Valeur |
|---|---:|
| Domaine raster commun | 3 836,21 km² |
| Surface urbaine cartographiée en 2000 | 144,83 km² |
| Surface urbaine cartographiée en 2020 | 287,33 km² |
| Surface urbaine cartographiée en 2026 | 318,80 km² |
| Gains apparents 2020–2026 | 115,66 km² |
| Pertes apparentes 2020–2026 | 84,19 km² |
| Solde net cartographique 2020–2026 | +31,47 km² |

Ces valeurs sont des **repères de contrôle**, pas des valeurs à imposer aux traitements. Les erreurs de classification limitent l'interprétation de la variation 2020–2026.

## Organisation du dépôt

- `gee/` : scripts Earth Engine et documentation de leurs assets.
- `arcgispro/` : traitements nécessitant ArcGIS Pro/ArcPy.
- `scripts/python/` : outils Python indépendants et vérifiables.
- `config/` : paramètres explicites et hypothèses non encore confirmées.
- `metadata/` : provenance, droits d'accès, nomenclatures et inventaires.
- `docs/` : procédure d'exécution, validation, limites et plan FAIR.
- `tests/` : tests sur données synthétiques.
- `data/`, `results/` : espaces locaux, non destinés à être versionnés avec les rasters bruts.

## Statut FAIR et restrictions

Ce dépôt est **privé pendant la phase de vérification**. Aucun document à diffusion limitée, identifiant secret, raster propriétaire ou export non autorisé ne doit y être ajouté. Les données sources externes pourront être référencées par leurs identifiants et licences; un entrepôt pérenne pourra héberger les données partageables et les archives de version.

Les principes FAIR visent la possibilité de retrouver, accéder, faire interopérer et réutiliser les ressources. Ils n'impliquent ni une mise en accès libre de données sous restriction ni une reproductibilité déjà acquise.

**Référence :** Wilkinson, M. D., et al. (2016). *The FAIR Guiding Principles for scientific data management and stewardship*. *Scientific Data*, 3, 160018. https://doi.org/10.1038/sdata.2016.18

## À faire pour atteindre une reproduction de bout en bout

- Exporter les scripts GEE effectivement exécutés et les métadonnées des assets d'entraînement.
- Retrouver les paramètres complets de V1, V2, V3 et Markov_CA_B.
- Documenter AOI, masques, réseau routier et 23 unités territoriales.
- Fixer les versions logicielles et les graines aléatoires.
- Exécuter les scripts sur le jeu source et comparer toutes les sorties au manuscrit.
- Ajouter un protocole de redistribution, une licence du code et une archive citable après validation.
