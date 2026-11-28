# Accès aux données et conditions de réutilisation

**Mise à jour : 28 novembre 2026.** Le dépôt publie du code, des configurations, des textes et des preuves de contrôle. Les rasters, géodatabases, géométries d’apprentissage et données de validation nécessaires à toutes les réexécutions ne sont pas distribués dans la copie publique.

## Ressources accessibles directement

- Code original : MIT ; textes originaux : CC BY 4.0, dans le périmètre et avec les exclusions de [LICENSE.md](../LICENSE.md).
- Paramètres, environnements, inventaires et empreintes : dossiers `config/`, `metadata/` et `reproducibility/2026-11-27/`.
- Données satellitaires et OSM : sources externes et éditions décrites dans [le registre des dépendances](../metadata/DEPENDANCES_ET_ACCES.json). L’accès à une collection ne garantit pas l’identité d’une édition historique.

## Demander une ressource externe

Ouvrir une [issue dans le dépôt](https://github.com/habal-traore/Grand_Abidjan_Teledetection_FAIR/issues/new) à l’attention du responsable scientifique, Habal Kassoum Traoré, en précisant :

1. Le nom et le rôle de la ressource recherchée : raster, masque, géométrie d’apprentissage, limite, territoire ou jeu de validation.
2. L’année ou la variante, le protocole ou fichier de métadonnées qui la référence et, si disponible, son empreinte SHA-256.
3. L’usage scientifique envisagé et les ressources manquantes pour l’exécution.

L’issue est publique : ne pas y joindre de coordonnées d’apprentissage, données privées, identifiants de compte, clés ou fichiers à diffusion limitée. Si un échange de données est autorisé, convenir ensuite d’un canal approprié avec le responsable. Aucun téléchargement privé ni accès à un asset GEE n’est créé par cette procédure.

## Conditions et limites

La demande est une prise de contact, pas une autorisation de redistribution ni une garantie de disponibilité ou de délai. Avant transmission, le responsable doit vérifier les droits, les conditions du fournisseur et la correspondance de l’édition demandée. Si la ressource ne peut pas être transmise, sa description et son empreinte restent des éléments de provenance ; elles ne remplacent pas la donnée.

| Ressource | Point à vérifier avant réutilisation |
|---|---|
| Échantillons et géométries GEE | Autorisation pour les géométries exactes et accès aux assets ; les imports publics exigent `TRAINING_GEOMETRIES` |
| Rasters et géodatabases historiques | Disponibilité d’une copie autorisée correspondant aux empreintes et à la grille attendue |
| Limite et 23 territoires | Origine institutionnelle et licence encore à établir ; aucune licence publique n’est déduite des licences du code |
| OSM / Geofabrik | Attribution et ODbL indiquées dans la notice ; obtenir l’édition historique exacte, l’URL `latest` étant mutable |
| Validation Sentinel-2 | Accès aux données d’interprétation et droits à préciser ; contrôle indépendant complet non encore recalculé |
| ArcGIS Pro / Spatial Analyst | Installation et licences auprès du fournisseur ; non fournies par le dépôt ni par une demande de données |

## Formulation utilisable dans l’article

> Le code, les paramètres et les éléments de traçabilité sont accessibles dans le dépôt public Grand_Abidjan_Teledetection_FAIR, dans une démarche FAIR. Certaines données sources restent externes et soumises à des conditions d’accès et de réutilisation. Elles peuvent être demandées au responsable scientifique selon la procédure du dépôt ; leur transmission dépend de leur disponibilité et des droits applicables. Une reproduction intégrale du manuscrit n’est pas revendiquée à ce stade.

Voir [le bilan FAIR](FAIR_CHECKLIST.md), [les droits](DROITS_ET_LICENCES.md) et [les instructions d’exécution](EXECUTION_ET_TRACABILITE.md).
