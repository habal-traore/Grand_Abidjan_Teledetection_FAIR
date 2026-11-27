// =====================================================
// CLASSIFICATION LANDSAT 7 ETM+ PAN-SHARPENED
// GRAND ABIDJAN - 2000
// Échantillons issus du raster BNETD reclassé en 6 classes
// Classification supervisée : Random Forest
// =====================================================


// =====================================================
// 1. IMPORTS
// =====================================================
// =====================================================
// CLASSIFICATION LANDSAT 7 ETM+ PAN-SHARPENED
// GRAND ABIDJAN - 2000
// Échantillons manuels BNETD adapté - 6 classes
// Classification supervisée : Random Forest
// =====================================================


// =====================================================
// 1. IMPORTS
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
  'FF0000', // 3 Urbain / infrastructures
  'D2B48C', // 4 Sol nu
  '006400', // 5 Végétation arborée / forestière
  'FFFF66'  // 6 Cultures / jachères / végétation basse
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


// Renommage Landsat 7 TOA avec bande panchromatique
function renameL7_TOA(image) {
  return image.select(
    ['B1',   'B2',    'B3',  'B4',  'B5',    'B7',    'B8'],
    ['blue', 'green', 'red', 'nir', 'swir1', 'swir2', 'pan']
  );
}


// Ajout des indices spectraux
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

  return image.addBands([ndvi, evi, mndwi, ndbi, bsi]);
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
// 4. COMPOSITE LANDSAT 7 TOA - 2000
// =====================================================

var collection2000 = ee.ImageCollection('LANDSAT/LE07/C02/T1_TOA')
  .filterBounds(aoi)
  .filterDate('2000-01-01', '2000-12-31')
  .filter(ee.Filter.lt('CLOUD_COVER', 70))
  .map(maskClouds);

print('Nombre images Landsat 7 - 2000 :', collection2000.size());

var img2000 = collection2000
  .median()
  .clip(aoi);

img2000 = renameL7_TOA(img2000);
img2000 = addIndices(img2000);


// =====================================================
// 5. IMAGE PAN-SHARPENED
// =====================================================

var rgbPan2000 = panSharpenRGB(img2000);

var img2000_ps = rgbPan2000
  .addBands(img2000.select([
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
    'BSI'
  ]))
  .clip(limiteGA);


// =====================================================
// 6. VISUALISATION DES IMAGES ET INDICES
// =====================================================

Map.addLayer(
  img2000,
  {bands: ['red', 'green', 'blue'], min: 0, max: 0.30, gamma: 1.3},
  '2000 - RGB naturel 30 m',
  false
);

Map.addLayer(
  rgbPan2000.clip(limiteGA),
  {bands: ['red_ps', 'green_ps', 'blue_ps'], min: 0, max: 1, gamma: 1.2},
  '2000 - RGB pan-sharpened 15 m',
  true
);

Map.addLayer(
  img2000,
  {bands: ['nir', 'red', 'green'], min: 0, max: 0.35, gamma: 1.3},
  '2000 - Fausse couleur végétation',
  false
);

Map.addLayer(
  img2000,
  {bands: ['swir1', 'nir', 'red'], min: 0, max: 0.40, gamma: 1.3},
  '2000 - SWIR/NIR/Red',
  false
);

Map.addLayer(
  img2000.select('NDVI'),
  {min: -1, max: 1, palette: ['blue', 'white', 'green']},
  '2000 - NDVI',
  false
);

Map.addLayer(
  img2000.select('MNDWI'),
  {min: -1, max: 1, palette: ['white', 'blue']},
  '2000 - MNDWI',
  false
);

Map.addLayer(
  img2000.select('NDBI'),
  {min: -1, max: 1, palette: ['white', 'red']},
  '2000 - NDBI',
  false
);

Map.addLayer(
  img2000.select('BSI'),
  {min: -1, max: 1, palette: ['green', 'white', 'brown']},
  '2000 - BSI',
  false
);


// =====================================================
// 7. POLYGONES D’APPRENTISSAGE MANUELS - 2000
// =====================================================
// Nomenclature BNETD adaptée :
// 1 = Plans, cours et voies d’eau
// 2 = Zones marécageuses / terres humides
// 3 = Habitat humain et infrastructures
// 4 = Sol nu / autres terres
// 5 = Végétation arborée / forestière
// 6 = Cultures, jachères et végétation basse

var trainingPolygons = ee.FeatureCollection([
  ee.Feature(Eau, {'class': 1}),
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
  'Polygones apprentissage manuels 2000',
  false
);

print('Polygones apprentissage manuels 2000 :', trainingPolygons);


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
  'BSI'
];


// =====================================================
// 9. EXTRACTION DES PIXELS D’APPRENTISSAGE
// =====================================================

var training = img2000_ps
  .select(bands)
  .sampleRegions({
    collection: trainingPolygons,
    properties: ['class'],
    scale: 15,
    geometries: false,
    tileScale: 4
  });

print('Pixels apprentissage Landsat 2000 - polygones manuels :', training.size());


// Contrôle du nombre de pixels par classe
var histoTraining = training.aggregate_histogram('class');
print('Nombre de pixels par classe dans l’apprentissage :', histoTraining);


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
  numberOfTrees: 200,
  seed: 42
}).train({
  features: trainSet,
  classProperty: 'class',
  inputProperties: bands
});


// =====================================================
// 12. CLASSIFICATION 2000 - BNETD ADAPTÉ MANUEL
// =====================================================

var classified2000_manual = img2000_ps
  .select(bands)
  .classify(classifier)
  .clip(limiteGA)
  .rename('classification')
  .toByte();

Map.addLayer(
  classified2000_manual,
  {
    min: 1,
    max: 6,
    palette: palette6
  },
  'Classification 2000 - BNETD manuel - 6 classes',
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
  description: 'training_2000_BNETD_manual_6_classes_v3',
  assetId: 'users/traore74/training_2000_BNETD_manual_6_classes_v3'
});


// =====================================================
// 15. EXPORT CLASSIFICATION VERS DRIVE
// =====================================================

Export.image.toDrive({
  image: classified2000_manual,
  description: 'Classification_2000_BNETD_manual_6_classes',
  folder: 'GEE_Exports',
  fileNamePrefix: 'classification_2000_BNETD_manual_6_classes',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});


// =====================================================
// 16. EXPORT CLASSIFICATION VERS ASSET
// =====================================================

Export.image.toAsset({
  image: classified2000_manual,
  description: 'classification_2000_BNETD_manual_6_classes',
  assetId: 'users/traore74/classification_2000_BNETD_manual_6_classes',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});
var aoi = ee.Geometry.Rectangle([-4.80, 5.10, -3.40, 5.72]);

var limiteGA = ee.FeatureCollection(
  'users/traore74/Limite_Grand_Abidjan'
);

// Raster BNETD reclassé en 6 classes, importé depuis QGIS
// Attention : référence 2020 utilisée comme support d’échantillonnage
var bnetd6 = ee.Image(
  'users/traore74/BNETD_Grand_Abidjan_reclasse_6_classes'
)
.select(0)
.rename('class')
.toByte()
.clip(limiteGA);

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
  'FF0000', // 3 Urbain / infrastructures
  'D2B48C', // 4 Sol nu
  '006400', // 5 Végétation arborée / forestière
  'FFFF66'  // 6 Cultures / jachères / végétation basse
];

Map.addLayer(
  bnetd6,
  {min: 1, max: 6, palette: palette6},
  'BNETD 2020 reclassé - 6 classes',
  false
);


// =====================================================
// 3. FONCTIONS LANDSAT
// =====================================================

function maskClouds(image) {
  var qa = image.select('QA_PIXEL');

  var cloud = qa.bitwiseAnd(1 << 3).eq(0);
  var shadow = qa.bitwiseAnd(1 << 4).eq(0);

  return image.updateMask(cloud.and(shadow));
}


// Renommage Landsat 7 TOA avec bande panchromatique
function renameL7_TOA(image) {
  return image.select(
    ['B1',   'B2',    'B3',  'B4',  'B5',    'B7',    'B8'],
    ['blue', 'green', 'red', 'nir', 'swir1', 'swir2', 'pan']
  );
}


// Ajout des indices spectraux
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

  return image.addBands([ndvi, evi, mndwi, ndbi, bsi]);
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
// 4. COMPOSITE LANDSAT 7 TOA - 2000
// =====================================================

var collection2000 = ee.ImageCollection('LANDSAT/LE07/C02/T1_TOA')
  .filterBounds(aoi)
  .filterDate('2000-01-01', '2000-12-31')
  .filter(ee.Filter.lt('CLOUD_COVER', 70))
  .map(maskClouds);

print('Nombre images Landsat 7 - 2000 :', collection2000.size());

var img2000 = collection2000
  .median()
  .clip(aoi);

img2000 = renameL7_TOA(img2000);
img2000 = addIndices(img2000);


// =====================================================
// 5. IMAGE PAN-SHARPENED
// =====================================================

var rgbPan2000 = panSharpenRGB(img2000);

var img2000_ps = rgbPan2000
  .addBands(img2000.select([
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
    'BSI'
  ]))
  .clip(limiteGA);


// =====================================================
// 6. VISUALISATION DES IMAGES ET INDICES
// =====================================================

Map.addLayer(
  img2000,
  {bands: ['red', 'green', 'blue'], min: 0, max: 0.30, gamma: 1.3},
  '2000 - RGB naturel 30 m',
  false
);

Map.addLayer(
  rgbPan2000.clip(limiteGA),
  {bands: ['red_ps', 'green_ps', 'blue_ps'], min: 0, max: 1, gamma: 1.2},
  '2000 - RGB pan-sharpened 15 m',
  true
);

Map.addLayer(
  img2000,
  {bands: ['nir', 'red', 'green'], min: 0, max: 0.35, gamma: 1.3},
  '2000 - Fausse couleur végétation',
  false
);

Map.addLayer(
  img2000,
  {bands: ['swir1', 'nir', 'red'], min: 0, max: 0.40, gamma: 1.3},
  '2000 - SWIR/NIR/Red',
  false
);

Map.addLayer(
  img2000.select('NDVI'),
  {min: -1, max: 1, palette: ['blue', 'white', 'green']},
  '2000 - NDVI',
  false
);

Map.addLayer(
  img2000.select('MNDWI'),
  {min: -1, max: 1, palette: ['white', 'blue']},
  '2000 - MNDWI',
  false
);

Map.addLayer(
  img2000.select('NDBI'),
  {min: -1, max: 1, palette: ['white', 'red']},
  '2000 - NDBI',
  false
);

Map.addLayer(
  img2000.select('BSI'),
  {min: -1, max: 1, palette: ['green', 'white', 'brown']},
  '2000 - BSI',
  false
);


// =====================================================
// 7. NETTOYAGE DU RASTER BNETD POUR ÉCHANTILLONNAGE
// =====================================================
// On enlève la valeur 0 éventuelle et on garde les zones homogènes.

var bnetd6_masked = bnetd6
  .updateMask(bnetd6.gte(1))
  .updateMask(bnetd6.lte(6));

var modeLocal = bnetd6_masked.focal_mode({
  radius: 1,
  units: 'pixels'
});

var zonesHomogenes = bnetd6_masked.eq(modeLocal);

var bnetd6_clean = bnetd6_masked
  .updateMask(zonesHomogenes)
  .clip(limiteGA)
  .toByte();

Map.addLayer(
  bnetd6_clean,
  {min: 1, max: 6, palette: palette6},
  'BNETD 2020 - zones homogènes',
  false
);


// =====================================================
// 8. CONTRÔLE DES CLASSES DU RASTER BNETD
// =====================================================

var histoBNETD = bnetd6_clean.reduceRegion({
  reducer: ee.Reducer.frequencyHistogram(),
  geometry: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13,
  tileScale: 4
});

print('Histogramme des classes BNETD nettoyées :', histoBNETD);


// =====================================================
// 9. ÉCHANTILLONNAGE STRATIFIÉ AUTOMATIQUE
// =====================================================

var samplesBNETD = bnetd6_clean.stratifiedSample({
  numPoints: 300,
  classBand: 'class',
  classValues: [1, 2, 3, 4, 5, 6],
  classPoints: [300, 300, 300, 300, 300, 300],
  region: limiteGA.geometry(),
  scale: 15,
  seed: 42,
  geometries: true,
  tileScale: 4,
  dropNulls: true
});

print('Échantillons BNETD 2020 utilisés comme support pour 2000 :', samplesBNETD);
print('Nombre total échantillons :', samplesBNETD.size());

Map.addLayer(
  samplesBNETD,
  {},
  'Points apprentissage BNETD support 2000',
  false
);


// =====================================================
// 10. VARIABLES UTILISÉES POUR LA CLASSIFICATION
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
  'BSI'
];


// =====================================================
// 11. EXTRACTION DES VALEURS LANDSAT 2000 SUR LES POINTS BNETD
// =====================================================

var training = img2000_ps
  .select(bands)
  .sampleRegions({
    collection: samplesBNETD,
    properties: ['class'],
    scale: 15,
    geometries: false,
    tileScale: 4
  });

print('Pixels apprentissage Landsat 2000 + labels BNETD :', training.size());


// =====================================================
// 12. TRAIN / TEST
// =====================================================

var withRandom = training.randomColumn('random', 42);

var trainSet = withRandom.filter(ee.Filter.lt('random', 0.7));
var testSet = withRandom.filter(ee.Filter.gte('random', 0.7));

print('Train :', trainSet.size());
print('Test :', testSet.size());


// =====================================================
// 13. RANDOM FOREST
// =====================================================

var classifier = ee.Classifier.smileRandomForest({
  numberOfTrees: 200,
  seed: 42
}).train({
  features: trainSet,
  classProperty: 'class',
  inputProperties: bands
});


// =====================================================
// 14. CLASSIFICATION 2000 BNETD ADAPTÉE
// =====================================================

var classified2000_BNETD = img2000_ps
  .select(bands)
  .classify(classifier)
  .clip(limiteGA)
  .rename('classification')
  .toByte();

Map.addLayer(
  classified2000_BNETD,
  {min: 1, max: 6, palette: palette6},
  'Classification 2000 - BNETD adapté - 6 classes',
  true
);


// =====================================================
// 15. VALIDATION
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
// EXPORT DES POLYGONES D’APPRENTISSAGE 2000 EN ASSET
// =====================================================

Export.table.toAsset({
  collection: trainingPolygons,
  description: 'training_2000_BNETD_manual_6_classes_v3',
  assetId: 'users/traore74/training_2000_BNETD_manual_6_classes_v3'
});


// =====================================================
// EXPORT CLASSIFICATION 2000 VERS DRIVE
// =====================================================

Export.image.toDrive({
  image: classified2000_manual,
  description: 'Classification_2000_BNETD_manual_6_classes_v3',
  folder: 'GEE_Exports',
  fileNamePrefix: 'classification_2000_BNETD_manual_6_classes-v3',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});


// =====================================================
// EXPORT CLASSIFICATION 2000 VERS ASSET
// =====================================================

Export.image.toAsset({
  image: classified2000_manual,
  description: 'classification_2000_BNETD_manual_6_classes_v3',
  assetId: 'users/traore74/classification_2000_BNETD_manual_6_classes_v3',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});