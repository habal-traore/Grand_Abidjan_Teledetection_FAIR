# Grand Abidjan : télédétection et simulations urbaines (2000–2050)

**Projet de reproductibilité scientifique** de l'article sur les dynamiques spatiotemporelles et les simulations prospectives de l'expansion urbaine du Grand Abidjan.

**Responsable scientifique :** Habal Kassoum Traoré.

> **État au 27 novembre 2026 : reproduction partielle vérifiée.** La simulation exploratoire V3 et quatre harmonisations ont été reproduites sur les données locales avec zéro différence de pixels. La réexécution actuelle de GEE V5 est tracée, mais diffère du raster historique : 117 061 pixels de classes différentes sur le domaine brut commun (2,73 %). La chaîne complète n'est pas encore reproductible de bout en bout. Les repères du manuscrit ci-dessous ne sont pas des cibles à imposer.

## Chaîne scientifique cible

1. **GEE** : les scripts retrouvés utilisent Landsat Collection 2 Tier 1 TOA (Landsat 7 en 2000, Landsat 8 en 2020 et dans la variante historique 2026, Landsat 8 + 9 dans V5). Les fenêtres temporelles, variables et résolutions dépendent de la version. V5 utilise 16 prédicteurs à 30 m et une séparation des polygones avant échantillonnage.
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

## Vérifications du 27 novembre 2026

Le dossier `reproducibility/2026-11-27/` rassemble les sources archivées, les scripts de contrôle, les scènes GEE imposées et les rapports. Consulter son `README.txt` avant exécution. Les rasters et géodatabases ne sont pas inclus. ArcGIS Pro 3.7.3 avec Spatial Analyst est requis pour les traitements ArcPy ; l'environnement Python 3.11 général ci-dessous ne le remplace pas.

Le potentiel d’urbanisation utilisé par V3 a aussi été reproduit à l’identique à partir de la classification V5 alignée et du masque existants : classes 4 à 6 autorisées, 3 309 667 pixels, zéro différence. Le masque commun, le masque V5, le binaire urbain et le potentiel ont ensuite été reconstruits en chaîne à partir des classifications alignées historiques : les quatre sorties retrouvent les grilles, NoData et pixels de leurs références.

V3 a également été relancé depuis le binaire urbain et le potentiel reconstruits : les simulations 2030, 2040 et 2050 retrouvent les pixels et NoData des références, avec respectivement 345,0798, 420,6501 et 512,7705 km² urbains. Les routes et protections ont ensuite été reproduites par découpage des deux GeoPackages locaux : géométries et attributs identiques aux références, avec 60 423 routes, 2 entités de protection et 44 340 routes après filtre. La notice originale confirme un extrait Geofabrik arrêté au 5 novembre 2026 à 21:23:02 UTC. Les empreintes relient cette notice au GeoPackage utilisé.

Sur le masque de l'article, l'essai V5 donne 327,3408 km² urbains contre 318,8007 km² dans la référence. La différence n'est pas attribuée à une cause établie. Deux produits actuels ont une date de traitement postérieure au raster historique ; la composition des collections à l'époque reste à retrouver. V3 est un scénario multicritère à croissance imposée de 2 %/an, sans calibration CA-Markov.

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

- Completer les metadonnees des assets et identifier les revisions GEE productrices des rasters historiques.
- Retrouver les parametres de V1, V2 et Markov_CA_B ; conserver les parametres V3 deja verifies.
- Documenter AOI, masques, réseau routier et 23 unités territoriales.
- Fixer les versions logicielles et les graines aléatoires.
- Exécuter les scripts sur le jeu source et comparer toutes les sorties au manuscrit.
- Ajouter un protocole de redistribution, une licence du code et une archive citable après validation.


## Limites territoriales et provenance

Le découpage OSM vérifié utilise `Grand_Abidjan.gpkg`. Cette géométrie diffère du shapefile local `Limite_Grand_Abidjan.shp` : différence symétrique géodésique d’environ 0,404 km² après projection commune. Aucun remplacement n’a été effectué. La correspondance géométrique de l’asset GEE avec ces deux limites n’est pas encore vérifiée. Auteur institutionnel et licence de la limite restent à documenter.
