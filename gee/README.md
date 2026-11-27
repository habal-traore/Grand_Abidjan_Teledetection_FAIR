# Google Earth Engine : scripts d'origine à réunir

**Aucun script de production GEE n'est encore déclaré validé dans ce dépôt.**

Rechercher et exporter les scripts réellement utilisés, puis documenter :
1. AOI finale, système de coordonnées, éventuels découpages par scène.
2. Collections Landsat 7 ETM+ (2000), Landsat 8 OLI (2020 et 2026), fenêtres temporelles, `QA_PIXEL`, facteurs d'échelle.
3. Calcul exact des indices (NDVI, MNDWI, NDBI, BSI et autres indices réellement employés).
4. Polygones d'apprentissage **propres à chaque année**, identifiants d'assets, labels et répartition.
5. Paramètres Random Forest : nombre d'arbres, variables, seed, échantillonnage, validation.
6. Export : projection, résolution 30 m, région, masque NoData, noms et identifiants des tâches.

Ne pas publier d'asset GEE restreint ni d'identifiants de service. Un exemple technique écrit après coup ne doit jamais être présenté comme le script réellement exécuté.
