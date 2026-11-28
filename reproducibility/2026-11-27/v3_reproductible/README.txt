GRAND ABIDJAN — EXTRACTION V3

Source : Carte_diachronie/Nouveau notebook (3).ipynb, cellules d’indices
3 (préparation routière) et 4 (simulation), comptés à partir de zéro.
SHA-256 du notebook inspecté :
45cf1d2b6229d4538f7af8dcd74a8b03c970e55de895acc48414d39870f257eb

Scénario exploratoire multicritère, croissance imposée 2 %/an.
Cette extraction ne constitue pas un modèle CA-Markov calibré.

UTILISATION (Python ArcGIS Pro avec Spatial Analyst)
Copier config.example.json vers config.local.json et adapter source_root.
python run_v3.py --config config.local.json --output NOUVELLE_EXECUTION_V3

Adapter source_root dans config.local.json à la copie structurée des données.
Le dossier de sortie doit être inexistant et séparé des sources. Le script
copie les entrées dans work.gdb avant de calculer. Aucun écrasement autorisé.
Les outils ArcGIS peuvent créer des verrous de lecture temporaires des GDB.
Les sources sont lues, jamais utilisées comme destinations de traitement.

ENVIRONNEMENT DE REFERENCE CAPTURE
ArcGIS Pro 3.7.3 ; NumPy 2.3.5 ; SciPy 1.16.3.
ArcGIS Pro et Spatial Analyst doivent être installés et licenciés.
Ce document ne fournit ni licence ni environnement redistribuable.

CHOIX CONSERVES
12 classes routières fclass ; distance euclidienne ; protection MAXIMUM_AREA.
Score = 0,60 exp(-d_urbain/1500) + 0,40 exp(-d_routes/1000).
Allocation par horizon 2030, 2040, 2050, pas de mise à jour annuelle.
La cible est arrondie depuis l’effectif atteint à l’horizon précédent.
L’urbain initial protégé est conservé ; seules les nouvelles implantations
sont exclues des protections. Aucun tirage aléatoire dans cette version V3.
Le départage des égalités reste celui de np.argpartition, comme la source.
Les changements de version NumPy peuvent donc affecter les pixels retenus.

DIFFERENCES D’IMPLEMENTATION
Chemins configurables ; absence de projet ArcGIS CURRENT et d’ajout à la carte.
Copies de travail et sorties TIFF séparées ; paramètres ArcGIS réinitialisés.
Conversion des tableaux en float64 et masque IsNull pour normaliser les NoData,
y compris quand la propriété ArcPy noDataValue renvoie None.
Comparaison V2 retirée (elle ne produit pas les simulations V3).
Masque candidat et aptitude sont calculés mais non exportés séparément.

VALIDATION
run_report.json contient versions, paramètres, empreintes TIFF d’entrée,
effectifs, surfaces et comparaison aux trois références (grille, NoData,
pixels). Les SHA-256 des TIFF de sortie sont informatifs : la comparaison
scientifique porte sur les pixels, pas sur l’identité binaire des fichiers.
Une différence produit un code de sortie non nul. Un échec conserve le rapport.
Les vecteurs copiés sont recensés par effectif, sans empreinte géométrique
canonique : leur provenance détaillée reste à compléter avant publication.

PORTEE
Ni classification GEE, ni préparation initiale du potentiel, ni validation
photo-interprétée ne sont régénérées. Aucun dépôt GitHub n’est publié.
