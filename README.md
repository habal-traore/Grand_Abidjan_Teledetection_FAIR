# Grand Abidjan : télédétection et simulations urbaines (2000-2050)

**Projet de reproductibilité scientifique** de l'article sur les dynamiques spatiotemporelles et les simulations prospectives de l'expansion urbaine du Grand Abidjan.

**Responsable scientifique :** Habal Kassoum Traoré.

> **Version publique préparée le 28 novembre 2026, fondée sur les contrôles du 27 novembre.** V5 et les simulations contrôlées sont reproduites ; une comparaison des deux règles de protection Markov avec départage stable et deux graines est terminée. Les preuves, commandes et limites sont consolidées dans le [bilan final](docs/DEPOT_FINAL_2026-11-27.md). Cette livraison ne certifie pas une reproduction complète du manuscrit ni une validation prédictive.

Pour commencer : **[manuel pas à pas de reproduction](docs/MANUEL_PAS_A_PAS.md)**, [exécution et environnements](docs/EXECUTION_ET_TRACABILITE.md), [état vérifié](docs/ETAT_DE_REPRODUCTION.md), [droits et accès](docs/DROITS_ET_LICENCES.md).

```powershell
python validate_delivery.py
```

Ce contrôle de l’archive utilise uniquement la bibliothèque standard Python. Les données sources restent externes ; les traitements ArcPy nécessitent ArcGIS Pro et Spatial Analyst.


## Accès public et portée

Cette version publie les méthodes, configurations et rapports disponibles ; elle ne certifie pas une reproduction intégrale du manuscrit. Les résultats historiques et les variantes corrigées restent distincts. Consulter le [bilan de préparation publique](docs/PUBLICATION_2026-11-28.md) avant de réutiliser les preuves.

Les scripts GEE contenant des imports privés sont des **adaptations publiques** : leurs noms historiques sont conservés pour les liens, mais leurs coordonnées ont été remplacées par une entrée externe obligatoire. Les empreintes d’origine restent dans les métadonnées et ne doivent pas être confondues avec celles de cette version.

Pour demander une donnée externe, ouvrir une issue indiquant la ressource et son empreinte, sans joindre de données privées. La transmission dépend des droits du fournisseur ; aucun accès n’est garanti par ce dépôt.

```powershell
python validate_delivery.py
python scripts/python/check_publication.py
```

Ces commandes contrôlent l’intégrité et les restrictions de la copie courante ; elles ne rejouent pas GEE/ArcPy et ne nettoient pas l’historique Git.

## Chaîne scientifique cible

1. **GEE** : les scripts retrouvés utilisent Landsat Collection 2 Tier 1 TOA (Landsat 7 en 2000, Landsat 8 en 2020 et dans la variante historique 2026, Landsat 8 + 9 dans V5). Les fenêtres temporelles, variables et résolutions dépendent de la version. V5 utilise 16 prédicteurs à 30 m et une séparation des polygones avant échantillonnage.
2. **Harmonisation géographique** : grille commune en **EPSG:32630**, résolution **30 m**, nomenclature à six classes et extraction de la classe urbaine.
3. **Analyse des changements** : surfaces, gains, pertes apparentes, transitions, fragments et statistiques par territoire.
4. **Validation indépendante** : interprétation Sentinel-2, matrice de confusion, estimation des surfaces ajustées et incertitudes.
5. **Simulations** : scénarios tendanciels V1-V3 et scénario Markov_CA_B pour 2030, 2040 et 2050.
6. **Restitution** : tableaux, cartes, graphiques et comparaison spatiale des scénarios.

Les étapes, hypothèses et outils ne doivent être qualifiés de **validés** que si leurs sources exactes, paramètres et sorties ont été contrôlés.

## Repères numériques du manuscrit

| Indicateur | Valeur |
|---|---:|
| Domaine raster commun | 3 836,21 km² |
| Surface urbaine cartographiée en 2000 | 144,83 km² |
| Surface urbaine cartographiée en 2020 | 287,33 km² |
| Surface urbaine cartographiée en 2026 | 318,80 km² |
| Gains apparents 2020-2026 | 115,66 km² |
| Pertes apparentes 2020-2026 | 84,19 km² |
| Solde net cartographique 2020-2026 | +31,47 km² |

Ces valeurs sont des **repères de contrôle**, pas des valeurs à imposer aux traitements. Les erreurs de classification limitent l'interprétation de la variation 2020-2026.

## Vérifications du 27 novembre 2026

Le dossier `reproducibility/2026-11-27/` rassemble les sources archivées, les scripts de contrôle, les scènes GEE imposées et les rapports. Consulter son `README.txt` avant exécution. Les rasters et géodatabases ne sont pas inclus. ArcGIS Pro 3.7.3 avec Spatial Analyst est requis pour les traitements ArcPy ; l’environnement général de tests ne le remplace pas.

Le potentiel d’urbanisation utilisé par V3 a aussi été reproduit à l’identique à partir de la classification V5 alignée et du masque existants : classes 4 à 6 autorisées, 3 309 667 pixels, zéro différence. Le masque commun, le masque V5, le binaire urbain et le potentiel ont ensuite été reconstruits en chaîne à partir des classifications alignées historiques : les quatre sorties retrouvent les grilles, NoData et pixels de leurs références.

V3 a également été relancé depuis le binaire urbain et le potentiel reconstruits : les simulations 2030, 2040 et 2050 retrouvent les pixels et NoData des références, avec respectivement 345,0798, 420,6501 et 512,7705 km² urbains. Les routes et protections ont ensuite été reproduites par découpage des deux GeoPackages locaux : géométries et attributs identiques aux références, avec 60 423 routes, 2 entités de protection et 44 340 routes après filtre. La notice originale confirme un extrait Geofabrik arrêté au 5 novembre 2026 à 21:23:02 UTC. Les empreintes relient cette notice au GeoPackage utilisé.

Sur le masque de l'article, le second essai V5 retrouve exactement 318,8007 km² urbains (354 223 pixels), avec zéro différence multiclasses ou urbaine. Le premier essai à 53 produits reste archivé avec ses 117 061 pixels bruts différents. Le retrait contrôlé de deux produits traités le 10 novembre, après les traces du raster du 6 novembre, suffit à reproduire celui-ci. Ce constat ne prouve pas la liste historique exacte des scènes ni la révision productrice. La validation actuelle du second essai est de 73,35 % (kappa 0,6300), avec seulement 14 pixels de validation urbaine. V3 est un scénario multicritère à croissance imposée de 2 %/an, sans calibration CA-Markov.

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

**Démarche FAIR partiellement mise en œuvre — bilan documentaire actualisé le 28 novembre 2026.** Le code, les configurations, les textes et les preuves de contrôle sont publics. Le code original relève de MIT et les textes originaux de CC BY 4.0, dans le périmètre de [LICENSE.md](LICENSE.md). Ces licences n’autorisent pas la redistribution des données externes.

Le [bilan FAIR](docs/FAIR_CHECKLIST.md) et son [état structuré](metadata/FAIR_STATUS.json) distinguent les acquis et les limites. Les priorités restantes sont l’archivage pérenne d’une version avec identifiant persistant, l’accès durable aux données historiques exactes et la clarification des droits des limites, territoires et échantillons. Aucun DOI ni certification FAIR n’est revendiqué.

Les géométries d’apprentissage sont externalisées. Les rasters et autres sources nécessaires à une reproduction complète ne sont pas fournis. La [procédure d’accès aux données](docs/ACCES_AUX_DONNEES.md) précise comment demander une copie autorisée, sans garantie de disponibilité ou de transmission. Ne pas joindre de données privées à une issue publique.

FAIR n’impose pas l’ouverture sans restriction de toutes les données. Les conditions d’accès et de réutilisation doivent néanmoins être explicites. Les contrôles logiciels et l’identité de certaines sorties historiques ne prouvent ni une conformité FAIR intégrale ni une validation prédictive.

**Référence :** Wilkinson, M. D., et al. (2016). *The FAIR Guiding Principles for scientific data management and stewardship*. *Scientific Data*, 3, 160018. [doi:10.1038/sdata.2016.18](https://doi.org/10.1038/sdata.2016.18).

## À faire pour atteindre une reproduction de bout en bout

- Completer les metadonnees des assets et identifier les revisions GEE productrices des rasters historiques.
- Poursuivre la validation indépendante et rétrospective ; la comparaison stable des deux règles de protection est livrée dans `stabilisation/`.
- Documenter AOI, masques, réseau routier et 23 unités territoriales.
- Fixer les versions logicielles et les graines aléatoires.
- Exécuter les scripts sur le jeu source et comparer toutes les sorties au manuscrit.
- Compléter les droits et modalités d’accès des données externes et préparer une archive citable après résolution des restrictions historiques.


## Limites territoriales et provenance

Le découpage OSM vérifié utilise `Grand_Abidjan.gpkg`. Cette géométrie diffère du shapefile local `Limite_Grand_Abidjan.shp` : différence symétrique géodésique d’environ 0,404 km² après projection commune. Aucun remplacement n’a été effectué. La lecture du 27 novembre confirme que l’asset GEE correspond exactement au shapefile local ; il diffère donc aussi de la limite du découpage OSM. Cette observation ne prouve pas l’état historique de l’asset. Auteur institutionnel et licence de la limite restent à documenter.

## Variantes prospectives vérifiées et contrainte à vérifier

Les six sorties V1/V2, les trois sorties Markov B, deux alignements de
calibration et la convergence V3-Markov 2050 retrouvent les références sans
différence de grille, NoData ou pixels. Les cibles Markov découlent bien des
transitions recalculées 2000-2020. La convergence 2050 retrouve un désaccord
de 133,8381 km². Les cellules sources correspondent exactement aux notebooks
originaux ; voir `reproducibility/2026-11-27/variantes/`.

**Anomalie conservée dans la reproduction :** Markov B exclut uniquement la
valeur 1 d’un masque portant les identifiants 1 et 2. Le second polygone
protégé reçoit 46 nouveaux pixels en 2040 et 146 en 2050 (0,1314 km² en
2050). V3 exclut les deux polygones ; V1/V2 n’appliquent pas cette contrainte.
Une reproduction exacte ne suffit donc pas à confirmer toutes les contraintes
annoncées. Les références n’ont pas été corrigées ni remplacées.

Trois CSV prospectifs concordent numériquement. Les surfaces de G11 concordent
aussi ; ses pourcentages sont calculés à partir des surfaces arrondies et
diffèrent de 0,0005 point pour deux catégories si l’on utilise les pixels
exacts. Les deux bases sont documentées. La validation prédictive, les
analyses des 23 territoires et les autres résultats du manuscrit restent
à contrôler ; les distances V2 et le masque de protection sont encore des
dépendances historiques explicites de ces nouveaux essais.

## Variante Markov B avec protections complètes

Une variante distincte exclut désormais les deux polygones, sans modifier
les références historiques. Les quantités projetées, paramètres, grilles et
NoData restent identiques ; aucun pixel urbain initial n’est perdu et aucun
nouveau pixel n’est alloué dans les protections aux trois horizons.
En 2050, 722 pixels sont retirés de leurs implantations historiques et 722
ajoutés ailleurs. Le désaccord avec V3 passe de 133,8381 à 133,6509 km².
Les variations sont comptées sur les 23 unités et la partie hors découpage,
avec conservation des totaux. Voir `reproducibility/2026-11-27/correction_markov/`.

**Limite d’interprétation :** en 2030, les 1 784 pixels dont le statut change
ont exactement le même score seuil dans les deux scénarios. Le retrait de
candidats modifie le choix parmi les ex æquo de `numpy.argpartition`, puis
les distances et voisinages des horizons suivants. Les réallocations ne
mesurent donc pas uniquement l’effet direct d’une implantation interdite.
Cette première comparaison est conservée comme diagnostic. La comparaison
stable sur une base commune est maintenant livrée ci-dessous. Aucune variante
n’est adoptée comme remplacement des résultats historiques du manuscrit.

## Comparaison finale avec départage stable

Les deux règles de protection sont comparées avec une priorité spatiale
SplitMix64 reproductible et les graines 42 et 2026. L’inversion de l’ordre
des candidats conserve exactement les sélections à chacun des douze calculs.
Les quantités, grilles, NoData et pixels urbains initiaux sont conservés.
La règle complète n’ajoute aucun pixel dans les deux protections.

En 2030, les deux règles donnent la même sélection. En 2050, la correction
déplace 147 pixels avec la graine 42 et 145 avec la graine 2026. Les bilans
de convergence et des 23 unités plus hors découpage sont contrôlés. Voir
`reproducibility/2026-11-27/stabilisation/` et le bilan final de livraison.
Ces deux graines mesurent une sensibilité des localisations ; elles ne
définissent pas un intervalle de confiance ou une validation prédictive.

