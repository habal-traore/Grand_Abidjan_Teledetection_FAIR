# Manuel pas à pas - reproduire les traitements du Grand Abidjan

**Version du manuel : 27 novembre 2026 ; adaptation publique du 28 novembre 2026.**

Les imports d’apprentissage sont maintenant externes. Définir `TRAINING_GEOMETRIES` avec les six géométries autorisées avant toute exécution GEE ; voir [gee/README.md](../gee/README.md). Les contrôles archivés décrivent les données historiques exactes et ne garantissent pas des résultats identiques avec d’autres échantillons. Les chemins d’exemple doivent être remplacés par vos propres chemins absolus. Ne pas réimporter une ancienne branche ou une sauvegarde privée dans l’historique public.

Ce manuel accompagne le dépôt
[`Grand_Abidjan_Teledetection_FAIR`](https://github.com/habal-traore/Grand_Abidjan_Teledetection_FAIR).
Il s’adresse à une personne qui n’a pas participé aux calculs initiaux.
Les commandes sont écrites pour **PowerShell sous Windows**.

## 1. Choisir son parcours

| Votre objectif | Parcours | Ce qu’il faut |
|---|---|---|
| Vérifier que le dépôt livré est intact | A, étapes 2 à 4 | Accès au dépôt, Python 3 |
| Tester les petits outils indépendants | A, étape 5 | Python et dépendances Rasterio/NumPy |
| Reproduire les simulations et leurs contrôles | B, étapes 6 à 15 | Données autorisées, ArcGIS Pro, Spatial Analyst |
| Refaire la classification V5 dans GEE | C, étapes 16 à 18 | Compte GEE autorisé, accès aux assets et aux collections |

**Commencer par le parcours A.** Il ne nécessite pas les données privées.
Un contrôle de fichiers réussi ne signifie pas que les traitements ont été
réexécutés, ni que les conclusions scientifiques sont validées.

Le parcours B repart des données locales préparées et de leurs références.
Il ne recrée pas, à lui seul, toutes les classifications satellitaires.
Le parcours C décrit l’essai V5 vérifié ; les autres variantes GEE ne sont
pas toutes couvertes par une nouvelle exécution.

```mermaid
flowchart TD
  A[Obtenir et vérifier le dépôt] --> B[Obtenir les données autorisées]
  B --> C[Contrôler les grilles et reconstruire les masques]
  C --> D[Rejouer V1, V2 et V3]
  B --> E[Recalculer les transitions et Markov historique]
  D --> F[Comparer V3 et Markov]
  E --> F
  E --> G[Comparer les deux protections avec départage stable]
  G --> H[Contrôler les territoires et la convergence]
```

## Parcours A — vérifier le dépôt sans données privées

### 2. Obtenir une copie autorisée du dépôt

Le dépôt est privé. Demander au responsable l’accès GitHub ou une archive
autorisée. Une erreur GitHub « 404 » peut simplement indiquer un défaut
d’autorisation ; elle ne prouve pas que le dépôt a été supprimé.

**Option Git**, si Git est installé et votre compte autorisé :

```powershell
git clone https://github.com/habal-traore/Grand_Abidjan_Teledetection_FAIR.git
Set-Location .\Grand_Abidjan_Teledetection_FAIR
git rev-parse HEAD
```

Conserver le commit affiché dans votre carnet d’exécution. Pour une
reproduction de la livraison initiale, le commit de fusion vérifié est :
`a433222fd1ae15b34b8a6c0353d9da80fe752870`. Les ajouts documentaires suivants
peuvent avoir un autre commit sans changer les calculs historiques.

**Option archive** : extraire le ZIP fourni, puis ouvrir PowerShell dans
le dossier contenant `README.md` et `validate_delivery.py`. Ne pas lancer
les commandes depuis le dossier parent du dépôt.

### 3. Vérifier Python et mémoriser le dossier du dépôt

```powershell
python --version
$RepoRoot = (Get-Location).Path
Test-Path (Join-Path $RepoRoot "validate_delivery.py")
```

Le dernier résultat doit être `True`. Si `python` n’est pas reconnu,
utiliser le chemin de votre installation Python ou ouvrir son terminal.
Le contrôle d’intégrité utilise seulement la bibliothèque standard Python.

### 4. Contrôler la livraison

```powershell
python .\validate_delivery.py
```

**Résultat attendu :** un objet JSON avec `"passed": true` et
`"errors": []`. Le nombre de fichiers peut évoluer avec la documentation.

Le programme vérifie le manifeste du dépôt, puis les empreintes et la
cohérence des preuves scientifiques archivées. Il ne contacte pas GEE et
ne relance pas ArcGIS. Une erreur d’empreinte doit être résolue avant de
continuer : repartir de la bonne version du dépôt et identifier le fichier
modifié. **Ne pas régénérer le manifeste pour faire disparaître l’erreur.**

Les fins de ligne et les BOM font partie des octets vérifiés. Éviter une
conversion automatique des fichiers archivés à l’ouverture dans un éditeur.
Le fichier `.gitattributes` de la livraison préserve ces octets.

### 5. Exécuter les tests indépendants

Cette étape utilise un environnement distinct de celui d’ArcGIS.
Le couple testé est Python 3.13.3 / NumPy 2.3.5 avec Rasterio 1.4.3.

Créer l’environnement **hors du dépôt** pour ne pas modifier son manifeste :

```powershell
$TestEnv = Join-Path (Split-Path $RepoRoot -Parent) "ga_tests_venv"
if (Test-Path $TestEnv) { throw "Choisir un nouveau nom pour l'environnement de tests." }
python -m venv $TestEnv
$TestPython = Join-Path $TestEnv "Scripts\python.exe"
& $TestPython -m pip install -r (Join-Path $RepoRoot "requirements-verification.txt")
& $TestPython -m unittest discover -s (Join-Path $RepoRoot "tests") -v
& $TestPython -m unittest discover -s (Join-Path $RepoRoot "reproducibility\2026-11-27\stabilisation") -p test_markov_departage_stable.py -v
```

**Résultat attendu :** quatre tests de transitions puis trois tests de
départage stable, tous terminés par `OK`. L’installation des paquets requiert
un accès à leur registre. Elle ne fournit pas ArcPy et ne doit pas être
effectuée dans l’environnement ArcGIS sous licence.

**Vous pouvez arrêter ici** si votre objectif est de contrôler le code et
les preuves livrés sans disposer des données géographiques.

## Parcours B — reproduire les traitements locaux

### 6. Obtenir les données et conserver leur organisation

Demander au responsable la copie autorisée des entrées et références.
Le dépôt ne contient pas les rasters, GeoPackages ou géodatabases.
Une simple copie du code ne suffit donc pas à rejouer le parcours B.

La variable `$DataRoot` devra désigner le dossier `Raster_diachronie_GEE`,
**pas** son sous-dossier `Projet_restructure_2026-11-23`.

Extrait de l’organisation attendue :

```text
Raster_diachronie_GEE/
├── Rasters/
│   ├── OCS_GA_2000_30m_UTM.tif
│   ├── OCS_GA_2020_30m_UTM.tif
│   ├── OCS_GA_2026_30m_UTM.tif
│   ├── OCS_GA_2026_V5_alignee_30m.tif
│   ├── OCS_Grand_Abidjan_2000_manual_v3.tif
│   ├── OCS_Grand_Abidjan_2020_manual_v2.tif
│   ├── masques, binaire urbain et potentiel de référence
│   └── métadonnées .tif.xml associées aux références
└── Projet_restructure_2026-11-23/
    ├── 01_sources/Dependances_externes/
    │   ├── ivory-coast.gpkg
    │   └── Grand_Abidjan.gpkg
    ├── 02_donnees_preparees/
    │   ├── Rasters/
    │   └── Geodatabases/Carte_diachronie.gdb/
    ├── 04_modelisation/Calibration_CA_Markov/
    ├── 05_resultats_reference/
    └── 07_code/notebooks_exploration/
```

Ce schéma est un extrait, pas une liste exhaustive. Les noms exacts des
entrées sont dans les scripts, configurations et rapports.

| Groupe d’entrées | Utilité |
|---|---|
| Classifications alignées et références de masques dans `Rasters` | Reconstruire et comparer les quatre masques/rasters préparés |
| Fichiers `.tif.xml` de ces références | Lire la trace du calcul historique lors de la reconstruction |
| Binaire urbain et potentiel dans le projet structuré | Entrées explicites des scénarios historiques |
| Routes, protections, distances V2 et masque de protection dans la GDB | Allocation spatiale et contraintes |
| TIFF de `05_resultats_reference` et simulations V1/V2 de la GDB | Comparaisons pixel par pixel |
| CSV de `04_modelisation/Calibration_CA_Markov` | Contrôle des matrices et quantités projetées |
| `Territoires_GA_30m` et `Territoires_GA_UTM30` dans la GDB | Bilans sur les 23 unités et la partie hors découpage |

Lire aussi [`DEPENDANCES_ET_ACCES.json`](../metadata/DEPENDANCES_ET_ACCES.json).
Les empreintes servent à reconnaître les éditions utilisées. Ne pas
remplacer une entrée absente par une version trouvée ailleurs sans créer
et documenter un nouvel essai.

### 7. Préparer ArcGIS et les chemins de travail

Environnement scientifique testé : ArcGIS Pro 3.7.3, Python 3.13.13,
NumPy 2.3.5, SciPy 1.16.3 et extension Spatial Analyst.
Les résultats identiques ne sont pas garantis avec d’autres versions.

Adapter **uniquement les chemins de l’exemple** à votre machine :

```powershell
$DataRoot = "REMPLACER_PAR_CHEMIN_ABSOLU_Raster_diachronie_GEE"
$ArcPyPython = "REMPLACER_PAR_CHEMIN_ABSOLU_python.exe_ARCGIS"
$AuditRoot = Join-Path $RepoRoot "reproducibility\2026-11-27"
$RunRoot = Join-Path $env:USERPROFILE ("Documents\GA_reproduction_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
if (-not (Test-Path $DataRoot)) { throw "Dossier source introuvable." }
if (-not (Test-Path $ArcPyPython)) { throw "Python ArcGIS introuvable." }
if (Test-Path $RunRoot) { throw "Le dossier de sortie doit être nouveau." }
New-Item -ItemType Directory -Path $RunRoot | Out-Null
& $ArcPyPython -c "import arcpy,numpy,scipy; print(arcpy.GetInstallInfo()['Version']); print(numpy.__version__,scipy.__version__); print(arcpy.CheckExtension('Spatial'))"
```

Trouver le chemin Python dans votre installation ArcGIS ; celui de l’auteur
n’est pas universel. Spatial Analyst doit être disponible avec votre licence.
Ne pas installer `arcpy` avec les dépendances du parcours A.

Le dossier `$RunRoot` est volontairement distinct du dépôt et des sources.
Les outils créent leurs sous-dossiers eux-mêmes : **ne pas créer d’avance**
`01_masques`, `02_v3`, etc. Si un calcul échoue après avoir créé sa sortie,
choisir un nouveau nom pour la reprise et conserver le premier journal.

### 8. Reconstruire les masques et préparer la configuration V3

```powershell
& $ArcPyPython (Join-Path $AuditRoot "reconstruire_masques_v3.py") --root $DataRoot --output (Join-Path $RunRoot "01_masques")
(Get-Content -Raw (Join-Path $RunRoot "01_masques\rapport.json") | ConvertFrom-Json).status
```

**Résultat attendu :** `passed`, quatre étapes avec zéro différence de
valeurs et de NoData. Les quatre sorties sont le masque historique commun,
le masque V5, le binaire urbain et le potentiel d’urbanisation.

Préparer ensuite une configuration locale sans modifier celle de l’archive :

```powershell
& $ArcPyPython (Join-Path $AuditRoot "preparer_config_v3_reconstruite.py") --masks-output (Join-Path $RunRoot "01_masques") --structured-root (Join-Path $DataRoot "Projet_restructure_2026-11-23") --output (Join-Path $RunRoot "v3_config.local.json")
```

Cette configuration relie V3 aux deux rasters reconstruits. Elle vérifie
leurs empreintes et garde les paramètres et dépendances vectorielles
explicites. Si elle refuse une empreinte, arrêter et identifier l’écart.

### 9. Rejouer V3

```powershell
& $ArcPyPython (Join-Path $AuditRoot "v3_reproductible\run_v3.py") --config (Join-Path $RunRoot "v3_config.local.json") --output (Join-Path $RunRoot "02_v3")
(Get-Content -Raw (Join-Path $RunRoot "02_v3\run_report.json") | ConvertFrom-Json).status
```

**Résultat attendu :** `passed`, trois TIFF et `work.gdb`, avec :

| Horizon | Pixels urbains | Surface urbaine |
|---|---:|---:|
| 2030 | 383 422 | 345,0798 km² |
| 2040 | 467 389 | 420,6501 km² |
| 2050 | 569 745 | 512,7705 km² |

Les champs `reference_different_pixels` doivent être nuls et
`reference_nodata_equal` vrais. Ces valeurs sont des repères de contrôle,
**pas des cibles à imposer en ajustant les paramètres**.

V3 est un scénario exploratoire à croissance imposée de 2 % par an. Sa
reproduction ne constitue pas une calibration CA-Markov.

### 10. Rejouer V1 et V2

```powershell
& $ArcPyPython (Join-Path $AuditRoot "variantes\reproduire_v1_v2.py") --root $DataRoot --output (Join-Path $RunRoot "03_v1_v2")
(Get-Content -Raw (Join-Path $RunRoot "03_v1_v2\rapport.json") | ConvertFrom-Json).status
```

**Résultat attendu :** `passed`, six TIFF et zéro différence avec leurs
références dans la GDB. Les quantités urbaines sont les mêmes que V3 dans
le tableau précédent, mais les localisations peuvent être différentes.
V1 et V2 n’appliquent pas la contrainte des deux espaces protégés. V2
requiert ses rasters de distances historiques ; ce bloc ne les reconstruit pas.

### 11. Recalculer Markov B historique

```powershell
& $ArcPyPython (Join-Path $AuditRoot "variantes\reproduire_markov_b.py") --root $DataRoot --output (Join-Path $RunRoot "04_markov_historique")
(Get-Content -Raw (Join-Path $RunRoot "04_markov_historique\rapport.json") | ConvertFrom-Json).status
```

**Résultat attendu :** `passed`. Le script reconstruit deux alignements,
recalcule matrices et quantités, puis produit les trois simulations :

| Horizon | Pixels urbains alloués | Surface effectivement allouée |
|---|---:|---:|
| 2030 | 380 722 | 342,6498 km² |
| 2040 | 442 356 | 398,1204 km² |
| 2050 | 497 922 | 448,1298 km² |

Vérifier `same_grid`, `different_nodata_pixels` et
`different_valid_pixels` pour chaque comparaison. Le champ
`matches_targets_in_original_allocation_cell` doit être vrai.

**Particularité conservée volontairement :** le scénario historique
n’exclut que la valeur `1` du masque de protection. La valeur `2` reste
admissible. On conserve cette erreur pour retrouver la référence ; on
ne doit pas présenter cette reproduction comme une protection complète.

### 12. Retrouver la convergence historique V3–Markov

```powershell
& $ArcPyPython (Join-Path $AuditRoot "variantes\verifier_convergence_scenarios.py") --root $DataRoot --v3 (Join-Path $RunRoot "02_v3") --markov (Join-Path $RunRoot "04_markov_historique") --output (Join-Path $RunRoot "05_convergence_historique")
```

**Résultat attendu :** `passed` dans `rapport.json`, raster de convergence
2050 identique à sa référence, tableau comparatif concordant.
Le désaccord spatial total en 2050 est de **148 709 pixels**, soit
**133,8381 km²**. Le Jaccard des extensions est un indicateur de recouvrement,
pas une mesure de précision prédictive.

### 13. Comparer les protections avec un départage stable

```powershell
& $ArcPyPython (Join-Path $AuditRoot "stabilisation\markov_departage_stable.py") --root $DataRoot --historical-report (Join-Path $RunRoot "04_markov_historique\rapport.json") --output (Join-Path $RunRoot "06_markov_stable") --seeds 42 2026
(Get-Content -Raw (Join-Path $RunRoot "06_markov_stable\rapport.json") | ConvertFrom-Json).status
```

**Résultat attendu :** `verified`, douze TIFF répartis dans quatre dossiers :

```text
06_markov_stable/
├── seed_42_historical/
├── seed_42_complete/
├── seed_2026_historical/
├── seed_2026_complete/
└── rapport.json
```

`historical` désigne ici **la règle de protection historique avec le nouveau
départage stable**. Ces fichiers ne sont pas les références historiques
bit à bit. `complete` exclut les deux polygones avec le même départage.

La sélection compare les scores, puis une priorité SplitMix64 du pixel et
de la graine, puis l’indice du pixel. Chaque allocation est vérifiée en
inversant l’ordre des candidats : `candidate_order_invariant` doit être vrai.
Ne pas comparer une règle avec une graine différente de l’autre règle.

Repères de la comparaison contrôlée :

| Graine | Pixels déplacés en 2030 | En 2040 | En 2050 |
|---|---:|---:|---:|
| 42 | 0 | 46 | 147 |
| 2026 | 0 | 45 | 145 |

Un pixel déplacé représente un retrait et un ajout ailleurs : 147 pixels
déplacés correspondent donc à 294 statuts urbains différents.
Les quantités restent celles de l’étape 11 ; aucun nouveau pixel urbain
n’est autorisé dans les deux protections avec la règle complète.
Deux graines ne constituent pas un intervalle de confiance.

### 14. Produire les bilans territoriaux et de convergence

Pour la graine 42 :

```powershell
& $ArcPyPython (Join-Path $AuditRoot "correction_markov\mesurer_impact_correction_markov.py") --root $DataRoot --historical (Join-Path $RunRoot "06_markov_stable\seed_42_historical") --corrected (Join-Path $RunRoot "06_markov_stable\seed_42_complete") --v3 (Join-Path $RunRoot "02_v3") --output (Join-Path $RunRoot "07_impact_seed_42")
```

Pour la seconde graine :

```powershell
& $ArcPyPython (Join-Path $AuditRoot "correction_markov\mesurer_impact_correction_markov.py") --root $DataRoot --historical (Join-Path $RunRoot "06_markov_stable\seed_2026_historical") --corrected (Join-Path $RunRoot "06_markov_stable\seed_2026_complete") --v3 (Join-Path $RunRoot "02_v3") --output (Join-Path $RunRoot "08_impact_seed_2026")
```

**Résultat attendu :** `verified`, un rapport JSON, un CSV territorial et
un raster de convergence 2050 dans chacun des nouveaux dossiers.
Les calculs incluent **23 unités plus une ligne hors découpage** à chaque
horizon. La somme des deltas territoriaux doit être nulle ; les retraits
et ajouts doivent retrouver les totaux globaux.

| Graine | Désaccord 2050 avec V3, règle historique stable | Règle complète stable |
|---|---:|---:|
| 42 | 133,7895 km² | 133,6581 km² |
| 2026 | 133,8327 km² | 133,6743 km² |

Le texte `interpretation` du diagnostic initial de l’outil générique
provient de la première correction. Pour les paires stables, lire les
compteurs et la politique stable de l’étape 13 : aucun statut ne change
en 2030. Les rapports stables archivés explicitent cette distinction.

### 15. Vérifier les transitions avec Rasterio

Reprendre `$TestPython` de l’étape 5. Les données utilisées sont les TIFF
d’alignement produits à l’étape 11 et le binaire reconstruit à l’étape 8.

```powershell
& $TestPython (Join-Path $AuditRoot "stabilisation\verifier_transitions_rasterio.py") --aligned (Join-Path $RunRoot "04_markov_historique") --urban-2026 (Join-Path $RunRoot "01_masques\Urbain_GA_2026_V5_commun_30m.tif") --tool-dir (Join-Path $RepoRoot "scripts\python") --output (Join-Path $RunRoot "09_transitions_rasterio")
```

**Résultat attendu :** `verified`, domaine de **4 262 454 pixels**, soit
**3 836,2086 km²**. Pour 2020–2026 :

| Mesure cartographique | Résultat |
|---|---:|
| Gains | 128 514 pixels ; 115,6626 km² |
| Pertes apparentes | 93 546 pixels ; 84,1914 km² |
| Solde net | +34 968 pixels ; +31,4712 km² |

Ce calcul n’impose pas de persistance aux dates historiques. Le solde
cartographique ne prouve pas une croissance réelle de même ampleur : les
erreurs de classification et la validation indépendante doivent être étudiées.

## Parcours C — refaire l’essai V5 dans Google Earth Engine

### 16. Vérifier les autorisations et choisir le bon script

Utiliser un compte et un projet GEE autorisés. L’auteur utilise notamment
l’asset `users/traore74/Limite_Grand_Abidjan` ; un autre utilisateur doit
obtenir l’accès autorisé ou documenter une autre entrée dans un nouvel essai.
Ne pas rendre l’asset public pour contourner un refus d’accès.

Dans `$AuditRoot`, lire d’abord :

- `GEE_V5_essai_02_protocole.json` : produits, paramètres et tâche observée ;
- `GEE_V5_essai_02_sans_produits_posterieurs.js` : script de l’essai vérifié ;
- `GEE_V5_essai_02_validation.json` : validation interne observée.

Le script contient les imports archivés. Il fixe **51 produits** : 36 du
composite principal et 15 complémentaires. Deux produits traités le
10 novembre ont été retirés par rapport au premier essai à 53 produits.
Ne pas ajouter des scènes pour rapprocher artificiellement les surfaces
du résultat attendu.

### 17. Exécuter dans une copie distincte et exporter en privé

1. Ouvrir le Code Editor GEE avec le compte autorisé.
2. Créer un **nouveau script**, puis y copier le script de l’essai 02.
3. Lire le bloc final `Export.image.toDrive` : dossier, nom, région, CRS,
   résolution et NoData. L’export vise un dossier Drive privé.
4. Pour éviter la confusion avec l’exécution archivée, choisir un nom et un
   dossier de sortie propres à votre essai. Consigner ces changements ; ne
   pas modifier les paramètres scientifiques pendant ce contrôle.
5. Exécuter avec **Run**, lire la console et vérifier les 51 produits.
6. Dans **Tasks**, lancer la tâche d’export préparée et noter son identifiant.
7. Attendre l’état terminé. Un calcul long n’est pas, à lui seul, une erreur.
8. Télécharger le TIFF obtenu depuis Drive dans `$RunRoot`, sans remplacer
   le TIFF historique de référence.

La résolution est 30 m et le CRS EPSG:32630. La mesure de surface console
`reduceRegion` ne doit pas être confondue avec un comptage des pixels du
GeoTIFF. La liste de produits fixée améliore la traçabilité sans garantir
à elle seule l’immuabilité éternelle des données du service.

### 18. Comparer votre export à la référence

Adapter le nom du TIFF téléchargé :

```powershell
$NewExport = Join-Path $RunRoot "mon_export_v5.tif"
$RawReference = Join-Path $DataRoot "Rasters\OCS_GA_2026_Landsat_RF_V5_30m.tif"
& $ArcPyPython (Join-Path $AuditRoot "comparer_v5_export.py") --reference $RawReference --candidate $NewExport --report (Join-Path $RunRoot "comparaison_mon_export_v5.json")
```

Pour une identité historique, le rapport doit indiquer `same_grid: true`,
`raster_identity_verified: true`, zéro différence de valeurs et de NoData.
Si les grilles diffèrent, l’outil s’arrête à ce constat : ne pas masquer
l’écart par une reprojection implicite.

Pour comparer aussi sur le masque final de l’article :

```powershell
& $ArcPyPython (Join-Path $AuditRoot "comparer_v5_article.py") --root $DataRoot --candidate $NewExport --output (Join-Path $RunRoot "10_v5_sur_masque_article")
```

Le contrôle observé retrouvait zéro différence multiclasses et urbaine,
avec **354 223 pixels urbains**, soit **318,8007 km²**. Une différence doit
être conservée et expliquée, pas corrigée en écrasant la référence.

La validation interne observée est de 366/499, soit 73,35 %, avec kappa
0,6300 et seulement 14 pixels urbains de validation. Elle ne remplace pas
la validation indépendante pondérée du manuscrit.

## Compléments facultatifs

### 19. Vérifier les harmonisations et le découpage OSM

Ces contrôles complètent la chaîne locale ; ils ne sont pas nécessaires
pour le seul parcours A.

Pour chaque version, utiliser un nouveau sous-dossier :

```powershell
foreach ($Version in @("2000", "2020", "2026_V5", "2026_historique")) {
    & $ArcPyPython (Join-Path $AuditRoot "verifier_harmonisation.py") --root $DataRoot --version $Version --output (Join-Path $RunRoot ("harmonisation_" + $Version))
    if ($LASTEXITCODE -ne 0) { throw "Échec de l'harmonisation : $Version" }
}
```

Pour recréer les découpages OSM sur des copies isolées :

```powershell
& $ArcPyPython (Join-Path $AuditRoot "reproduire_decoupage_osm_v3.py") --root $DataRoot --config (Join-Path $RunRoot "v3_config.local.json") --output (Join-Path $RunRoot "osm_decoupage")
```

Repères : 60 423 routes, 2 entités de protection, 44 340 routes après
filtre. Le statut `completed_not_yet_compared` signifie que le découpage
est terminé, **pas que l’identité des géométries est prouvée**. Les preuves
de comparaison historiques sont dans `osm_decoupage_comparaison_01.json`.
Un nouvel essai doit conserver ses propres contrôles de géométrie et d’attributs.

L’extrait Geofabrik utilisé est arrêté au 5 novembre 2026, 21:23:02 UTC.
L’URL `latest` de sa notice est mutable : obtenir la bonne édition par son
empreinte. La limite GeoPackage du découpage OSM diffère du shapefile local
et de la limite GEE actuelle ; elles ne doivent pas être interverties.

## 20. Lire les statuts sans se tromper

| Champ ou statut | Signification |
|---|---|
| `passed: true` dans une comparaison raster | Identité de la comparaison décrite |
| `status: passed` dans un runner historique | Contrôles de reproduction définis par ce runner réussis |
| `status: verified` dans l’essai stable | Contrôles de l’essai méthodologique réussis |
| `corrected_variant_verified` | Contraintes de la correction initiale vérifiées ; pas identité historique |
| `passed: false` dans le rapport de correction initiale | Le raster corrigé diffère de la référence ; ce constat est attendu |
| `passed_with_rounding_difference` | Écarts explicités par une base d’arrondi, à lire dans le rapport |
| `completed_not_yet_compared` | Traitement terminé mais comparaison encore distincte |

Un code de sortie nul ou la présence d’un TIFF ne suffit pas : lire le
statut, la portée et les compteurs du rapport. Ne pas interpréter « vérifié »
comme « scientifiquement validé pour prédire le futur ».

## 21. Dépannage

| Symptôme | Vérification et conduite à tenir |
|---|---|
| `ModuleNotFoundError: arcpy` | Utiliser `$ArcPyPython`, pas le Python du parcours A |
| Spatial Analyst indisponible | Vérifier la licence dans ArcGIS ; ne pas modifier les algorithmes pour contourner la licence |
| Entrée absente | Vérifier `$DataRoot`, l’arborescence, l’édition et les noms exacts |
| Métadonnée `.xml` absente | Obtenir les fichiers associés de la référence ; ne pas créer une trace historique fictive |
| Dossier ou rapport déjà existant | Choisir une nouvelle sortie et conserver le journal de l’essai précédent |
| Empreinte différente | Vérifier la copie et la version ; ne pas changer le SHA attendu arbitrairement |
| Grille non identique | Contrôler CRS, résolution, origine, dimensions et NoData ; ne pas accepter un simple rapprochement visuel |
| Même surface, pixels différents | Comparer les localisations, versions NumPy/SciPy et règle de départage |
| GEE refuse un asset | Demander l’accès autorisé ; ne pas le rendre public ou substituer une géométrie sans documenter un nouvel essai |
| Export GEE lent | Suivre la tâche et conserver son ID ; ne pas multiplier les exports identiques |
| Erreur après création d’une sortie | Garder le dossier partiel et relancer dans un nouveau dossier |

## 22. Constituer son dossier de reproduction

Conserver hors du dépôt source :

- commit Git ou identifiant de l’archive utilisée ;
- système et versions logicielles, disponibilité des licences ;
- sources, éditions, autorisations et empreintes ;
- commandes réellement exécutées et changements de chemins ;
- rapports JSON, tableaux CSV et journaux d’erreur éventuels ;
- tâche GEE et TIFF téléchargé, si le parcours C a été effectué ;
- paramètres et graines, avec distinction historique/corrigé/stable ;
- écarts constatés et leur interprétation, même si les surfaces semblent proches.

Ne pas ajouter automatiquement ces données à GitHub. Le dépôt reste privé
et les droits de certaines sources demeurent incomplets. La licence du
code, l’accès pérenne aux données, les incertitudes et la validation complète
du manuscrit restent des sujets distincts de la réussite d’un calcul.

Pour une demande d’aide, communiquer d’abord le numéro de l’étape, la
commande, les versions et le message d’erreur. Ne pas transmettre de mot
de passe, de clé, de jeton ou de données dont la diffusion n’est pas autorisée.

## 23. Repères et documents de référence

- [Bilan de livraison](DEPOT_FINAL_2026-11-27.md)
- [État de reproduction](ETAT_DE_REPRODUCTION.md)
- [Exécution et environnements](EXECUTION_ET_TRACABILITE.md)
- [Validation et incertitudes](VALIDATION_ET_INCERTITUDES.md)
- [Droits et licences](DROITS_ET_LICENCES.md)
- [Bilan FAIR](FAIR_CHECKLIST.md)
- [Métadonnées des environnements](../metadata/ENVIRONNEMENTS_VERIFIES.json)
- [Dépendances et accès](../metadata/DEPENDANCES_ET_ACCES.json)

**Fin d’un parcours réussi :** vos rapports attestent les contrôles
annoncés pour ce parcours et vos écarts sont documentés. Cela ne transforme
pas les points scientifiques ou documentaires non acquis en résultats validés.

