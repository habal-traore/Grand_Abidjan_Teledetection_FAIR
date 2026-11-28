NOTE DU 28 NOVEMBRE 2026 : ce texte décrit la livraison privée historique. Les droits et accès actuels sont précisés dans docs/DROITS_ET_LICENCES.md et docs/PUBLICATION_2026-11-28.md, depuis la racine du dépôt. Les copies publiques sont adaptées ; les originaux privés ne sont pas redistribués.

# Livraison privée du 27 novembre 2026

Cette livraison termine la préparation et le dépôt GitHub de l’audit réalisé.
Elle ne certifie pas une reproduction intégrale du manuscrit ni une conformité
FAIR achevée. Les restrictions ci-dessous sont des limites scientifiques et
documentaires explicites, pas des contrôles déclarés réussis.

## Résultats contrôlés

| Élément | Résultat |
|---|---|
| V5, essai à 51 produits fixés | Identité du raster historique, grille et NoData ; TIFF identique au téléchargement Drive |
| Harmonisation | Quatre cas reproduits |
| Masques et potentiel | Chaîne reconstruite, zéro pixel différent |
| Découpage OSM | Géométries et attributs retrouvés ; notice Geofabrik du 5 novembre vérifiée |
| V1, V2, V3, Markov B historique | Sorties contrôlées identiques aux références |
| Convergence historique 2050 | Identique ; désaccord V3/Markov de 133,8381 km² |
| Transitions indépendantes Rasterio | 2020–2026 : gains 115,6626, pertes 84,1914, solde +31,4712 km² |
| Protection Markov B | Omission de l’identifiant 2 dans l’historique identifiée et conservée dans la reproduction |
| Variante corrigée initiale | Zéro nouvelle allocation dans les deux protections ; effets des ex æquo documentés |
| Comparaison avec départage stable | Deux règles × deux graines × trois horizons ; contrôles des quantités, protections, persistance et ordre des candidats |

Les comparaisons stables remplacent, pour l’analyse de sensibilité, la
comparaison initiale confondue avec les effets d’ordre de `argpartition`.
Elles ne remplacent pas les rasters ou les conclusions du manuscrit.

## Protection et scores égaux

La règle stable classe d’abord les scores float32 décroissants. Les scores
égaux sont départagés par une priorité SplitMix64 calculée à partir de
l’indice global du pixel et d’une graine explicite ; l’indice du pixel
départage une éventuelle collision. L’inversion de l’ordre des candidats
est contrôlée à chaque allocation et ne change pas la sélection.

| Graine | Pixels déplacés en 2030 | En 2040 | En 2050 |
|---|---:|---:|---:|
| 42 | 0 | 46 | 147 |
| 2026 | 0 | 45 | 145 |

Un pixel déplacé signifie un retrait et un ajout ailleurs. Les surfaces
restent de 342,6498 / 398,1204 / 448,1298 km² aux trois horizons. La règle
complète n’autorise aucun nouveau pixel urbain dans les deux protections.
Les variations territoriales incluent les 23 unités et la partie hors
découpage ; leurs sommes sont contrôlées. V3 est gardé fixe pour ces
comparaisons, avec son allocation historique.

En 2050, le désaccord avec V3 passe de 133,7895 à 133,6581 km² pour la
graine 42, et de 133,8327 à 133,6743 km² pour la graine 2026. Les deux
graines montrent une sensibilité des localisations : elles ne définissent
ni un intervalle de confiance ni une validation de la prévision.

## Accès et droits

Le dépôt reste privé. Il contient le code, les protocoles, les rapports,
les empreintes et les tableaux de contrôle. Il n’héberge pas les rasters,
GeoPackages, géodatabases, documents à diffusion limitée ou secrets.
Les coordonnées d’apprentissage V5 sont incluses avec l’autorisation
explicite donnée pour ce dépôt privé ; cette autorisation n’est pas une
licence de redistribution publique.

La licence du code et celle de la documentation ne sont pas attribuées
arbitrairement. L’origine institutionnelle et les droits de la limite et
des territoires restent à renseigner. La notice OSM indique ODbL 1.0 ;
elle n’accorde pas de droits sur les autres sources.

## Ce qui reste non acquis

- Recalcul indépendant complet de la validation pondérée Sentinel-2 et des incertitudes du manuscrit.
- Réexécution de toutes les classifications historiques GEE et preuve de leur révision et de leurs collections exactes.
- Reproduction intégrale des cartes, statistiques et variantes non couvertes par les rapports archivés.
- Reconstruction de toutes les dépendances intermédiaires historiques, notamment les distances V2.
- Licences, accès pérenne aux données externes et archive publique citable avec DOI.

Ces limites n’empêchent pas la livraison privée du code et des preuves
effectivement contrôlés. Elles empêchent d’annoncer que tout le manuscrit
est validé, que les résultats corrigés sont adoptés, ou que le dépôt est
prêt à être rendu public sans revue scientifique et documentaire.
