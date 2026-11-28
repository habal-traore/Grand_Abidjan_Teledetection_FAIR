COMPARAISON FINALE AVEC DEPARTAGE STABLE

Les fichiers de ce dossier terminent la comparaison des deux regles de
protection sur une base commune. Ils ne remplacent aucune reference.
Algorithme: score float32 decroissant, puis SplitMix64(indice global XOR
graine) croissant, puis indice global croissant. L ordre des candidats
inverse est teste a chaque allocation; memes selections confirmees.
Graines: 42 et 2026. Deux graines ne sont pas un intervalle de confiance.

Avec le Python ArcGIS, depuis ce dossier:
python markov_departage_stable.py --root SOURCE --historical-report RAPPORT_MARKOV_HISTORIQUE --output NOUVEAU_DOSSIER --seeds 42 2026
Le rapport historique verifie de ../variantes/ donne les quantites; pour
recalculer, produire d abord ce rapport avec le runner historique.
Les sorties doivent etre nouvelles, hors des sources et de l archive.
Les TIFF sont stockes localement, pas dans GitHub.

Les rapports impact_seed_*.json et les CSV associes reprennent les bilans
de mesurer_impact_correction_markov.py applique aux paires stables. Seule
l annotation de la politique de selection est adaptee dans la livraison,
sans changer les compteurs. Les empreintes des journaux amont sont conservees.

En 2030, les deux regles donnent exactement la meme selection. En 2050,
la correction deplace 147 pixels pour la graine 42 et 145 pour 2026.
La regle complete ne cree aucun pixel urbain dans les deux protections.
Quantites, domaine, grille et base urbaine conserves. Les bilans des
23 unites et du hors decoupage se compensent exactement.

Le controle Rasterio recalcule independamment les transitions historiques
sur les alignements verifies, sans persistance imposee. Son outil exige
les TIFF d alignement, le binaire 2026, le chemin scripts/python du depot
et un nouveau dossier de sortie. Voir son --help et le guide docs/.
