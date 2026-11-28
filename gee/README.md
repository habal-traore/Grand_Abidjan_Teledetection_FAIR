# Scripts Earth Engine : accès et reproduction

Les scripts et protocoles sont dans `../reproducibility/2026-11-27/`. Les noms de fichiers historiques restent des identifiants de provenance ; les copies contenant des imports ont été adaptées pour la publication.

## Géométries externes obligatoires

Les six géométries d’apprentissage ne sont pas redistribuées. Avant le script, définir un objet `TRAINING_GEOMETRIES` dont les clés sont `Eau`, `Zones_humides`, `Habitat_humain`, `Sol_nu`, `Vegetation_arboree` et `Cultures`. Chaque valeur doit être une `ee.Geometry` autorisée, avec les composantes polygonales correspondant au protocole historique. On peut importer ces géométries depuis les Imports du Code Editor puis construire cet objet. Le script échoue explicitement si une clé manque ; il ne crée pas d’échantillon de substitution.

Des géométries nouvelles ou fusionnées différemment changent la séparation des polygones, l’apprentissage et les résultats. L’identité historique n’est revendiquée que pour les données exactes des contrôles archivés. Leur accès doit être demandé au responsable, sous réserve des droits.

## Collections et paramètres

Les scripts utilisent Landsat Collection 2 Tier 1 TOA : Landsat 7 en 2000, Landsat 8 en 2020 et dans la variante historique 2026, Landsat 8 + 9 dans V5. Ne pas appliquer les facteurs Level-2. Le protocole `GEE_V5_essai_02_protocole.json` décrit les 51 produits fixés. L’identité du résultat ne prouve pas toutes les révisions historiques.

Les corps et imports sont distincts dans les fichiers historiques ; les scripts complets assemblés intègrent les mêmes entrées externes. Examiner les blocs d’export Drive avant exécution ; ils décrivent des opérations privées dans le compte de l’utilisateur et ne sont pas exécutés par les contrôles Python. Vérifier les accès aux assets et comparer tout export avec les outils du dépôt.

Les manifestes actuels contrôlent les copies publiques. Les empreintes privées d’origine sont conservées dans `metadata/BASELINE_PUBLICATION.json` ; aucune réexécution scientifique n’a été réalisée lors de cette adaptation.
