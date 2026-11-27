// Lecture de la geometrie actuelle, sans export ni sauvegarde d asset.
// Copier le JSON affiche dans un fichier local pour comparer_limite_gee.py.
// La source institutionnelle et les droits restent a documenter.
var aoi = ee.FeatureCollection('users/traore74/Limite_Grand_Abidjan');
print('FAIR_AOI_COUNT', aoi.size());
aoi.geometry().evaluate(function(g, e) {
  if (e) { print('FAIR_AOI_ERROR', e); }
  else { print('FAIR_AOI_JSON', JSON.stringify(g)); }
});
