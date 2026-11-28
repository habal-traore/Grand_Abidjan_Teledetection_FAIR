# Exécuter et vérifier le dépôt

## Contrôle sans données externes

Depuis la racine du dépôt, avec Python 3 :

```powershell
python validate_delivery.py
```

Ce contrôle vérifie le manifeste complet puis les preuves scientifiques
archivées via `verifier_archive.py`. Il ne
rejoue pas ArcGIS ou GEE. Un succès ne signifie pas validation prédictive.

## Environnements

- Traitements raster scientifiques : Python d’ArcGIS Pro 3.7.3, Spatial Analyst, Python 3.13.13, NumPy 2.3.5, SciPy 1.16.3, sur Windows.
- Tests indépendants et transitions Rasterio : Python 3.13.3, NumPy 2.3.5, Rasterio 1.4.3 dans un environnement isolé.
- Vérification de l’archive : bibliothèque standard Python uniquement.

L’environnement général ne fournit pas ArcPy. Ne pas remplacer l’environnement
Esri ou installer ces dépendances dans l’environnement ArcGIS sous licence.
Les versions testées sont consignées dans les rapports et métadonnées.

## Données requises

Les rasters et bases restent externes au dépôt. `SOURCE` désigne le dossier
`Raster_diachronie_GEE` contenant `Rasters` et le projet structuré
`Projet_restructure_2026-11-23`. Les chemins, noms et empreintes sont dans
les configurations et rapports archivés. Si une entrée manque ou diffère,
obtenir la copie autorisée correspondant à son empreinte ; ne pas remplacer
silencieusement une source ou une limite.

## Chaîne locale vérifiée

Dans les commandes, `python` désigne le Python ArcGIS pour tout script ArcPy.
Chaque dossier de sortie doit être nouveau et hors des sources et de
l’archive du dépôt. Exécuter depuis `reproducibility/2026-11-27/` :

```powershell
python reconstruire_masques_v3.py --root SOURCE --output NOUVEAUX_MASQUES
python preparer_config_v3_reconstruite.py --masks-output NOUVEAUX_MASQUES --structured-root SOURCE/Projet_restructure_2026-11-23 --output NOUVELLE_CONFIG.json
python v3_reproductible/run_v3.py --config NOUVELLE_CONFIG.json --output NOUVEAU_V3
python variantes/reproduire_v1_v2.py --root SOURCE --output NOUVEAU_V1_V2
python variantes/reproduire_markov_b.py --root SOURCE --output NOUVEAU_MARKOV
python variantes/verifier_convergence_scenarios.py --root SOURCE --v3 NOUVEAU_V3 --markov NOUVEAU_MARKOV --output NOUVELLE_CONVERGENCE
python stabilisation/markov_departage_stable.py --root SOURCE --historical-report NOUVEAU_MARKOV/rapport.json --output NOUVEL_ESSAI_STABLE --seeds 42 2026
```

Les prérequis et commandes détaillées des harmonisations, du découpage OSM,
des contraintes, de la correction initiale et des tableaux sont dans les
README de l’archive et de ses sous-dossiers. V1/V2 utilisent leurs distances
historiques et Markov son masque historique explicitement documentés.

Pour les bilans des règles stables, réutiliser l’outil
`correction_markov/mesurer_impact_correction_markov.py` avec les dossiers
`seed_42_historical` et `seed_42_complete`, puis avec la graine 2026.
Le champ textuel de diagnostic initial des ex æquo de cet outil provient
du diagnostic de la première correction ; les rapports stables livrés
explicitent la règle utilisée. Les compteurs et bilans sont conservés.

## GEE V5

Les scripts sauvegardés d’origine, imports et deux essais sont archivés.
Le protocole de l’essai 02 liste les 51 produits et la tâche d’export.
Le script exécuté prépare un export Drive privé ; examiner son bloc final
avant de le lancer dans un script GEE distinct. Aucun export public ni
accès public aux assets n’est requis ou créé par le dépôt.
Comparer tout nouvel export à la référence avec `comparer_v5_export.py`.
La rétention de l’interface des tâches ne constitue pas un historique pérenne.

## Tests indépendants

Dans un environnement distinct avec les dépendances de
`requirements-verification.txt` :

```powershell
python -m unittest discover -s tests -v
python -m unittest discover -s reproducibility/2026-11-27/stabilisation -p test_markov_departage_stable.py -v
```

Les comparaisons scientifiques ArcPy et GEE ont leurs propres rapports ;
ces tests synthétiques ne les remplacent pas. Les transitions historiques
ne doivent pas imposer la persistance urbaine, qui est une hypothèse des
scénarios futurs.
