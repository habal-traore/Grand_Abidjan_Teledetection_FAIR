// =====================================================
// CLASSIFICATION LANDSAT 8 OLI PAN-SHARPENED
// GRAND ABIDJAN - 2020
// ÉCHANTILLONS MANUELS - 6 CLASSES BNETD ADAPTÉES
// Classification supervisée : Random Forest
// =====================================================


// =====================================================
// 1. ZONE D'ÉTUDE
// =====================================================

var aoi = ee.Geometry.Rectangle([-4.80, 5.10, -3.40, 5.72]);

var limiteGA = ee.FeatureCollection(
  'users/traore74/Limite_Grand_Abidjan'
);

Map.centerObject(limiteGA, 9);
Map.addLayer(limiteGA, {color: 'black'}, 'Limite Grand Abidjan', false);
Map.addLayer(aoi, {color: 'yellow'}, 'Zone étude', false);


// =====================================================
// 2. NOMENCLATURE BNETD ADAPTÉE - 6 CLASSES
// =====================================================
// 1 = Plans, cours et voies d’eau
// 2 = Zones marécageuses / terres humides
// 3 = Habitat humain et infrastructures
// 4 = Sol nu / autres terres
// 5 = Végétation arborée / forestière
// 6 = Cultures, jachères et végétation basse

var palette6 = [
  '0070C0', // 1 Eau
  '00BFFF', // 2 Zones humides
  'FF0000', // 3 Habitat humain / infrastructures
  'D2B48C', // 4 Sol nu / autres terres
  '006400', // 5 Végétation arborée / forestière
  'FFFF66'  // 6 Cultures / jachères / végétation basse
];


// =====================================================
// 3. FONCTIONS LANDSAT
// =====================================================

function maskClouds(image) {
  var qa = image.select('QA_PIXEL');

  var cloud = qa.bitwiseAnd(1 << 3).eq(0);
  var shadow = qa.bitwiseAnd(1 << 4).eq(0);

  return image.updateMask(cloud.and(shadow));
}


// Renommage Landsat 8 TOA avec bande panchromatique
function renameL8_TOA(image) {
  return image.select(
    ['B2',   'B3',    'B4',  'B5',  'B6',    'B7',    'B8'],
    ['blue', 'green', 'red', 'nir', 'swir1', 'swir2', 'pan']
  );
}


// Ajout des indices spectraux + texture PAN
function addIndices(image) {
  var ndvi = image.normalizedDifference(['nir', 'red']).rename('NDVI');

  var evi = image.expression(
    '2.5 * ((NIR - RED) / (NIR + 6 * RED - 7.5 * BLUE + 1))',
    {
      'NIR': image.select('nir'),
      'RED': image.select('red'),
      'BLUE': image.select('blue')
    }
  ).rename('EVI');

  var mndwi = image.normalizedDifference(['green', 'swir1']).rename('MNDWI');

  var ndbi = image.normalizedDifference(['swir1', 'nir']).rename('NDBI');

  var bsi = image.expression(
    '((SWIR1 + RED) - (NIR + BLUE)) / ((SWIR1 + RED) + (NIR + BLUE))',
    {
      'SWIR1': image.select('swir1'),
      'RED': image.select('red'),
      'NIR': image.select('nir'),
      'BLUE': image.select('blue')
    }
  ).rename('BSI');

  // Texture locale de la bande panchromatique
  // Utile pour distinguer habitat/infrastructures et sols nus
  var texture_pan = image.select('pan').reduceNeighborhood({
    reducer: ee.Reducer.stdDev(),
    kernel: ee.Kernel.square(1)
  }).rename('texture_pan');

  return image.addBands([
    ndvi,
    evi,
    mndwi,
    ndbi,
    bsi,
    texture_pan
  ]);
}


// Pan-sharpening RGB par transformation HSV
function panSharpenRGB(image) {
  var rgb = image.select(['red', 'green', 'blue']);

  var panNorm = image.select('pan')
    .unitScale(0, 0.40)
    .clamp(0, 1);

  var hsv = rgb.rgbToHsv();

  var sharpened = ee.Image.cat([
    hsv.select('hue'),
    hsv.select('saturation'),
    panNorm.rename('value')
  ]).hsvToRgb();

  return sharpened.rename(['red_ps', 'green_ps', 'blue_ps']);
}


// =====================================================
// 4. COMPOSITE LANDSAT 8 TOA - 2020
// =====================================================

var collection2020 = ee.ImageCollection('LANDSAT/LC08/C02/T1_TOA')
  .filterBounds(aoi)
  .filterDate('2020-01-01', '2020-12-31')
  .filter(ee.Filter.lt('CLOUD_COVER', 70))
  .map(maskClouds);

print('Nombre images Landsat 8 - 2020 :', collection2020.size());

var img2020 = collection2020
  .median()
  .clip(aoi);

img2020 = renameL8_TOA(img2020);
img2020 = addIndices(img2020);


// =====================================================
// 5. IMAGE PAN-SHARPENED
// =====================================================

var rgbPan2020 = panSharpenRGB(img2020);

var img2020_ps = rgbPan2020
  .addBands(img2020.select([
    'blue',
    'green',
    'red',
    'nir',
    'swir1',
    'swir2',
    'NDVI',
    'EVI',
    'MNDWI',
    'NDBI',
    'BSI',
    'texture_pan'
  ]))
  .clip(limiteGA);


// =====================================================
// 6. VISUALISATION DES IMAGES ET INDICES
// =====================================================

Map.addLayer(
  img2020,
  {bands: ['red', 'green', 'blue'], min: 0, max: 0.30, gamma: 1.3},
  '2020 - RGB naturel 30 m',
  false
);

Map.addLayer(
  rgbPan2020.clip(limiteGA),
  {bands: ['red_ps', 'green_ps', 'blue_ps'], min: 0, max: 1, gamma: 1.2},
  '2020 - RGB pan-sharpened 15 m',
  true
);

Map.addLayer(
  img2020,
  {bands: ['nir', 'red', 'green'], min: 0, max: 0.35, gamma: 1.3},
  '2020 - Fausse couleur végétation',
  false
);

Map.addLayer(
  img2020,
  {bands: ['swir1', 'nir', 'red'], min: 0, max: 0.40, gamma: 1.3},
  '2020 - SWIR/NIR/Red',
  false
);

Map.addLayer(
  img2020.select('NDVI'),
  {min: -1, max: 1, palette: ['blue', 'white', 'green']},
  '2020 - NDVI',
  false
);

Map.addLayer(
  img2020.select('MNDWI'),
  {min: -1, max: 1, palette: ['white', 'blue']},
  '2020 - MNDWI',
  false
);

Map.addLayer(
  img2020.select('NDBI'),
  {min: -1, max: 1, palette: ['white', 'red']},
  '2020 - NDBI',
  false
);

Map.addLayer(
  img2020.select('BSI'),
  {min: -1, max: 1, palette: ['green', 'white', 'brown']},
  '2020 - BSI',
  false
);

Map.addLayer(
  img2020.select('texture_pan'),
  {min: 0, max: 0.08, palette: ['white', 'black']},
  '2020 - Texture PAN',
  false
);


// =====================================================
// 7. POLYGONES D’APPRENTISSAGE MANUELS - 2020
// =====================================================
// IMPORTANT : les imports doivent exister dans ce script :
// eau
// Zones_humides
// Habitat_humain
// Sol_nu
// Vegetation_arboree
// Cultures

var trainingPolygons = ee.FeatureCollection([
  ee.Feature(eau, {'class': 1}),
  ee.Feature(Zones_humides, {'class': 2}),
  ee.Feature(Habitat_humain, {'class': 3}),
  ee.Feature(Sol_nu, {'class': 4}),
  ee.Feature(Vegetation_arboree, {'class': 5}),
  ee.Feature(Cultures, {'class': 6})
]);

Map.addLayer(
  trainingPolygons.style({
    color: 'yellow',
    fillColor: '00000000',
    width: 2
  }),
  {},
  'Polygones apprentissage manuels 2020',
  false
);

print('Polygones apprentissage manuels 2020 :', trainingPolygons);


// =====================================================
// 8. VARIABLES UTILISÉES POUR LA CLASSIFICATION
// =====================================================

var bands = [
  'red_ps',
  'green_ps',
  'blue_ps',
  'blue',
  'green',
  'red',
  'nir',
  'swir1',
  'swir2',
  'NDVI',
  'EVI',
  'MNDWI',
  'NDBI',
  'BSI',
  'texture_pan'
];


// =====================================================
// 9. EXTRACTION DES PIXELS D’APPRENTISSAGE
// =====================================================

var training = img2020_ps
  .select(bands)
  .sampleRegions({
    collection: trainingPolygons,
    properties: ['class'],
    scale: 15,
    geometries: false,
    tileScale: 4
  });

print('Pixels apprentissage Landsat 2020 :', training.size());

var histoTraining = training.aggregate_histogram('class');
print('Nombre de pixels par classe :', histoTraining);


// =====================================================
// 10. TRAIN / TEST
// =====================================================

var withRandom = training.randomColumn('random', 42);

var trainSet = withRandom.filter(ee.Filter.lt('random', 0.7));
var testSet = withRandom.filter(ee.Filter.gte('random', 0.7));

print('Train :', trainSet.size());
print('Test :', testSet.size());


// =====================================================
// 11. RANDOM FOREST
// =====================================================

var classifier = ee.Classifier.smileRandomForest({
  numberOfTrees: 300,
  seed: 42
}).train({
  features: trainSet,
  classProperty: 'class',
  inputProperties: bands
});


// =====================================================
// 12. CLASSIFICATION 2020
// =====================================================

var classified2020 = img2020_ps
  .select(bands)
  .classify(classifier)
  .clip(limiteGA)
  .rename('classification')
  .toByte();

Map.addLayer(
  classified2020,
  {
    min: 1,
    max: 6,
    palette: palette6
  },
  'Classification 2020 - manuelle - 6 classes',
  true
);


// =====================================================
// 13. VALIDATION
// =====================================================

var validated = testSet.classify(classifier);

var confusionMatrix = validated.errorMatrix(
  'class',
  'classification'
);

print('Matrice de confusion :', confusionMatrix);
print('Accuracy globale :', confusionMatrix.accuracy());
print('Kappa :', confusionMatrix.kappa());
print('Précision producteur :', confusionMatrix.producersAccuracy());
print('Précision utilisateur :', confusionMatrix.consumersAccuracy());


// =====================================================
// 14. EXPORT DES POLYGONES D’APPRENTISSAGE EN ASSET
// =====================================================

Export.table.toAsset({
  collection: trainingPolygons,
  description: 'training_2020_BNETD_manual_6_classes_v2',
  assetId: 'users/traore74/training_2020_BNETD_manual_6_classes_v2'
});


// =====================================================
// 15. EXPORT CLASSIFICATION VERS DRIVE
// =====================================================

Export.image.toDrive({
  image: classified2020,
  description: 'Classification_2020_BNETD_manual_6_classes_v2',
  folder: 'GEE_Exports',
  fileNamePrefix: 'classification_2020_BNETD_manual_6_classes_v2',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});


// =====================================================
// 16. EXPORT CLASSIFICATION VERS ASSET
// =====================================================

Export.image.toAsset({
  image: classified2020,
  description: 'classification_2020_BNETD_manual_6_classes_v2',
  assetId: 'users/traore74/classification_2020_BNETD_manual_6_classes_v2',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});

// =====================================================
// ÉVALUATION DE LA CLASSIFICATION
// =====================================================

// Application du modèle sur les données de test
var validated = testSet.classify(classifier);

// Matrice de confusion
var confusionMatrix = validated.errorMatrix(
  'class',
  'classification'
);

// Affichage des résultats
print('Matrice de confusion :', confusionMatrix);
print('Accuracy globale :', confusionMatrix.accuracy());
print('Kappa :', confusionMatrix.kappa());
print('Précision producteur :', confusionMatrix.producersAccuracy());
print('Précision utilisateur :', confusionMatrix.consumersAccuracy());

// =====================================================
// EXPORT DES INDICATEURS D'ÉVALUATION
// =====================================================

var evaluation2020 = ee.Feature(null, {
  'annee': 2020,
  'accuracy_globale': confusionMatrix.accuracy(),
  'kappa': confusionMatrix.kappa()
});

Export.table.toDrive({
  collection: ee.FeatureCollection([evaluation2020]),
  description: 'Evaluation_classification_2020',
  folder: 'GEE_Exports',
  fileNamePrefix: 'evaluation_classification_2020',
  fileFormat: 'CSV'
});