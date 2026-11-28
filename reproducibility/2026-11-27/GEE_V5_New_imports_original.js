// ADAPTATION PUBLIQUE : les six geometries privees ont ete retirees.
// Fournir six geometries ee.Geometry autorisees dans TRAINING_GEOMETRIES.
// Voir gee/README.md. Ne pas remplacer par des echantillons arbitraires.
if (typeof TRAINING_GEOMETRIES === 'undefined') {
  throw new Error('Definir TRAINING_GEOMETRIES avec les six geometries autorisees; voir gee/README.md.');
}
if (!TRAINING_GEOMETRIES.Eau) { throw new Error('Geometrie manquante : Eau'); }
var Eau = TRAINING_GEOMETRIES.Eau;
if (!TRAINING_GEOMETRIES.Zones_humides) { throw new Error('Geometrie manquante : Zones_humides'); }
var Zones_humides = TRAINING_GEOMETRIES.Zones_humides;
if (!TRAINING_GEOMETRIES.Habitat_humain) { throw new Error('Geometrie manquante : Habitat_humain'); }
var Habitat_humain = TRAINING_GEOMETRIES.Habitat_humain;
if (!TRAINING_GEOMETRIES.Sol_nu) { throw new Error('Geometrie manquante : Sol_nu'); }
var Sol_nu = TRAINING_GEOMETRIES.Sol_nu;
if (!TRAINING_GEOMETRIES.Vegetation_arboree) { throw new Error('Geometrie manquante : Vegetation_arboree'); }
var Vegetation_arboree = TRAINING_GEOMETRIES.Vegetation_arboree;
if (!TRAINING_GEOMETRIES.Cultures) { throw new Error('Geometrie manquante : Cultures'); }
var Cultures = TRAINING_GEOMETRIES.Cultures;
