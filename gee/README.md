# Scripts GEE archivés et essai V5 vérifié

Les corps et imports retrouvés sont dans `../reproducibility/2026-11-27/`.
L’essai V5 à 51 produits fixés retrouve exactement la référence historique,
grille et NoData compris ; son TIFF est identique au téléchargement Drive.
Les paramètres, produits, validation et identifiant de tâche sont dans
`GEE_V5_essai_02_protocole.json` et les rapports associés.

Les scripts utilisent Collection 2 Tier 1 TOA selon les versions : Landsat
7 pour 2000, Landsat 8 pour 2020 et la variante historique 2026, Landsat
8 et 9 pour V5. Ne pas leur appliquer des facteurs de conversion Level-2.

Le script exécuté de l’essai 02 prépare un export privé dans son bloc final.
Le relancer uniquement dans un script distinct après lecture du protocole.
Les révisions et listes de scènes historiques exactes ne sont pas toutes
prouvées par la seule identité des résultats. Les autres classifications
n’ont pas toutes été réexécutées.

Les coordonnées d’apprentissage V5 sont incluses avec autorisation pour
ce dépôt privé. Aucun accès public aux assets ni identifiant de service
n’est créé ou ajouté par le dépôt.
