Reproduction des variantes V1, V2 et Markov B, et convergence V3/Markov.
Lire BILAN_variantes_2026-11-27.txt avant toute interpretation.
Les outils requierent le dossier source complet et ArcGIS Pro 3.7.3 avec
Spatial Analyst, NumPy 2.3.5 et SciPy 1.16.3 pour les traitements raster.
Les sorties doivent etre nouvelles et hors des sources. Aucun notebook
original n est execute directement. Aucun script ne modifie les references.

Commandes (adapter les chemins, utiliser le Python ArcGIS pour ArcPy):
python reproduire_markov_b.py --root SOURCE --output NOUVEAU_MARKOV
python reproduire_v1_v2.py --root SOURCE --output NOUVEAU_V1_V2
python verifier_convergence_scenarios.py --root SOURCE --v3 SORTIES_V3 --markov NOUVEAU_MARKOV --output NOUVELLE_CONVERGENCE
python auditer_sources_variantes.py --root SOURCE --output NOUVEAU_RAPPORT.json
python auditer_contraintes_scenarios.py --root SOURCE --v1-v2 NOUVEAU_V1_V2 --v3 SORTIES_V3 --markov NOUVEAU_MARKOV --output NOUVEAU_RAPPORT.json
python verifier_tableaux_prospectifs.py --root SOURCE --v3-report RAPPORT_V3 --markov-report RAPPORT_MARKOV --convergence-report RAPPORT_CONVERGENCE --output NOUVEAU_RAPPORT.json

SORTIES_V3 doit contenir les trois TIFF et work.gdb/protected_mask produits
par le runner V3 archive au dossier parent. Les chemins dans les rapports
correspondent aux executions observees; les nouveaux chemins sont arguments.
La selection des ex aequo depend de NumPy. Ne pas changer de bibliotheques
sans renouveler les comparaisons spatiales.

Resultats: tous les rasters controles sont identiques aux references.
Une anomalie de contrainte est conservee et documentee, pas corrigee en
silence: Markov B n exclut que l identifiant 1 du masque de protection.
Le polygone 2 recoit 146 nouveaux pixels en 2050. Reproduction reussie
ne signifie donc pas que toutes les contraintes annoncees sont appliquees.
Les trois CSV de surfaces/desaccord/bilan concordent; G11 utilise les
surfaces arrondies pour les pourcentages. Voir le rapport detaille.
Pas de rasters, de bases vectorielles ni de geometries ajoutes dans GitHub.
