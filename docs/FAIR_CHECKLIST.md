# Bilan FAIR du dépôt public

**Mise à jour : 28 novembre 2026.** Ce bilan documentaire interne porte sur le code, les textes et les métadonnées publics, ainsi que sur la description des données externes. Il ne constitue ni une certification FAIR, ni une validation scientifique intégrale du manuscrit.

**État global : démarche FAIR partiellement mise en œuvre.** Le passage en public et les licences MIT/CC BY 4.0 sont acquis pour les contributions originales concernées. L’accès pérenne et les droits de certaines données restent incomplets.

| Dimension | Acquis actuels | Limites et actions restantes |
|---|---|---|
| **F — Facile à trouver** | Dépôt public, titre et auteur identifiés, `CITATION.cff`, paramètres, protocoles, inventaires et empreintes | Aucune archive pérenne à identifiant persistant n’est référencée. Figer une version dans un entrepôt approprié, avec DOI ou autre identifiant persistant, puis relier dépôt, métadonnées et article |
| **A — Accessible** | Code et rapports publics par HTTPS ; dépendances identifiées ; procédure de demande d’accès publiée | Rasters, échantillons et assets GEE restent externes. Décrire pour chaque ressource le fournisseur, l’édition pérenne et les conditions effectives d’obtention. Une demande ne garantit pas la transmission |
| **I — Interopérable** | CRS, résolution, nomenclatures, unités, grilles et NoData documentés ; configurations et métadonnées structurées | Compléter la description des formats et relations entre ressources selon les pratiques du domaine. ArcGIS Pro/Spatial Analyst est une contrainte d’exécution ; son utilisation ne suffit pas, à elle seule, à conclure sur l’interopérabilité des données |
| **R — Réutilisable** | Code original sous MIT, textes originaux sous CC BY 4.0, environnements et paramètres documentés, provenance et contrôles archivés | Licences et origine de certaines données territoriales non établies ; géométries d’apprentissage non redistribuées ; accès aux données historiques exactes à pérenniser. Les licences du code et des textes ne couvrent pas ces données |

## Priorités restantes

1. Compléter les sources institutionnelles et droits de la limite, des 23 territoires et des échantillons ; conserver les inconnues explicites tant qu’elles ne sont pas résolues.
2. Compléter les fiches des données externes avec les modalités d’accès autorisées, les éditions exactes et leurs identifiants. L’URL Geofabrik `latest` ne remplace pas une édition historique identifiable et accessible.
3. Préparer une version figée et une archive pérenne des seuls éléments dont les droits permettent la diffusion ; renseigner son identifiant persistant dans la citation et les métadonnées après attribution réelle.

Les restrictions d’accès peuvent être compatibles avec FAIR si elles sont décrites et gérées. FAIR n’exige pas une ouverture sans restriction de toutes les données. Une empreinte identifie un fichier mais ne garantit ni sa disponibilité ni un droit de réutilisation.

## Distinguer les contrôles

`validate_delivery.py` vérifie l’intégrité des fichiers, la cohérence des preuves archivées et les restrictions de la copie courante. Il ne mesure pas une conformité FAIR et ne rejoue pas GEE/ArcPy. Les réexécutions historiques documentées ne constituent pas une validation prédictive. La validation indépendante complète et les révisions historiques non prouvées restent des limites scientifiques distinctes.

Le nettoyage des anciennes références GitHub est suivi séparément dans [historique et clones](HISTORIQUE_ET_CLONES.md). Il ne remplace pas la clarification des droits ou l’organisation de l’accès aux données.

## Documents de référence

- [Métadonnées FAIR structurées](../metadata/FAIR_STATUS.json)
- [Dépendances et accès](../metadata/DEPENDANCES_ET_ACCES.json)
- [Procédure d’accès aux données](ACCES_AUX_DONNEES.md)
- [Droits et licences](DROITS_ET_LICENCES.md)
- [État de reproduction](ETAT_DE_REPRODUCTION.md) et [validation et incertitudes](VALIDATION_ET_INCERTITUDES.md)

Référence : Wilkinson et al. (2016), *The FAIR Guiding Principles for scientific data management and stewardship*, [doi:10.1038/sdata.2016.18](https://doi.org/10.1038/sdata.2016.18).
