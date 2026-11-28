// Entree conseillee: preparation export desactivee par defaut.
var FAIR_PREPARE_EXPORT = false;
// Essai FAIR 2026-11-27 : liste de 53 produits observee ce jour.
// Ne demontre pas la composition historique du 6 novembre.
var FAIR_PRODUCT_IDS = [
  "LC08_L1TP_195056_20260116_20260122_02_T1",
  "LC08_L1TP_195056_20260201_20260205_02_T1",
  "LC08_L1TP_195056_20260217_20260221_02_T1",
  "LC08_L1TP_195056_20260305_20260313_02_T1",
  "LC08_L1TP_195056_20260321_20260329_02_T1",
  "LC08_L1TP_195056_20260406_20260415_02_T1",
  "LC08_L1TP_195057_20260116_20260122_02_T1",
  "LC08_L1TP_195057_20260201_20260205_02_T1",
  "LC08_L1TP_195057_20260305_20260313_02_T1",
  "LC08_L1TP_195057_20260321_20260329_02_T1",
  "LC08_L1TP_195057_20260406_20260415_02_T1",
  "LC08_L1TP_195057_20260422_20260501_02_T1",
  "LC08_L1TP_196056_20260107_20260114_02_T1",
  "LC08_L1TP_196056_20260123_20260130_02_T1",
  "LC08_L1TP_196056_20260208_20260218_02_T1",
  "LC08_L1TP_196056_20260224_20260227_02_T1",
  "LC08_L1TP_196056_20260312_20260314_02_T1",
  "LC08_L1TP_196056_20260328_20260406_02_T1",
  "LC08_L1TP_196056_20260413_20260423_02_T1",
  "LC09_L1TP_195056_20260108_20260108_02_T1",
  "LC09_L1TP_195056_20260124_20260124_02_T1",
  "LC09_L1TP_195056_20260209_20260209_02_T1",
  "LC09_L1TP_195056_20260225_20260225_02_T1",
  "LC09_L1TP_195056_20260313_20260313_02_T1",
  "LC09_L1TP_195056_20260430_20260430_02_T1",
  "LC09_L1TP_195057_20260108_20260108_02_T1",
  "LC09_L1TP_195057_20260124_20260124_02_T1",
  "LC09_L1TP_195057_20260209_20260209_02_T1",
  "LC09_L1TP_195057_20260225_20260225_02_T1",
  "LC09_L1TP_195057_20260313_20260313_02_T1",
  "LC09_L1TP_195057_20260430_20260430_02_T1",
  "LC09_L1TP_196056_20260131_20260131_02_T1",
  "LC09_L1TP_196056_20260216_20260216_02_T1",
  "LC09_L1TP_196056_20260304_20260305_02_T1",
  "LC09_L1TP_196056_20260320_20260320_02_T1",
  "LC09_L1TP_196056_20260405_20260405_02_T1",
  "LC08_L1TP_195056_20260508_20260515_02_T1",
  "LC08_L1TP_195056_20261015_20261021_02_T1",
  "LC08_L1TP_195056_20261031_20261110_02_T1",
  "LC08_L1TP_195057_20260625_20260707_02_T1",
  "LC08_L1TP_195057_20261015_20261021_02_T1",
  "LC08_L1TP_195057_20261031_20261110_02_T1",
  "LC08_L1TP_196056_20260531_20260605_02_T1",
  "LC08_L1TP_196056_20260616_20260626_02_T1",
  "LC08_L1TP_196056_20261022_20261030_02_T1",
  "LC09_L1TP_195056_20260804_20260804_02_T1",
  "LC09_L1TP_195056_20261023_20261023_02_T1",
  "LC09_L1TP_195057_20260719_20260719_02_T1",
  "LC09_L1TP_195057_20260804_20260804_02_T1",
  "LC09_L1TP_195057_20260820_20260820_02_T1",
  "LC09_L1TP_195057_20261007_20261007_02_T1",
  "LC09_L1TP_195057_20261023_20261023_02_T1",
  "LC09_L1TP_196056_20260523_20260523_02_T1"
];
// Copie autonome de consultation : V5 New + ses six imports.
// Provenance : GEE_V5_provenance.json. Aucun original GEE modifie.
// Candidat a reproduire ; identite avec le raster local non demontree.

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



/***************************************************************
 GRAND ABIDJAN - CLASSIFICATION LANDSAT 2026
 VERSION V5 - RANDOM FOREST AMELIORE

 SOURCE :
 Landsat 8 et Landsat 9 Collection 2 Tier 1 TOA

 REFERENCE :
 Ancien script Landsat 8 TOA pan-sharpened BNETD.

 OBJECTIFS :
 - Corriger les faux positifs urbains
 - Mieux distinguer urbain, sols nus et defrichements
 - Conserver les 6 classes BNETD
 - Separer apprentissage et validation par polygone
 - Exporter a 30 m vers ArcGIS Pro

 IMPORTS OBLIGATOIRES (geometries existantes) :
 Eau
 Zones_humides
 Habitat_humain
 Sol_nu
 Vegetation_arboree
 Cultures

 NE PAS ECRASER L'ANCIENNE CLASSIFICATION 2026.
***************************************************************/


// ============================================================
// 1. PARAMETRES GENERAUX
// ============================================================

var limiteGA = ee.FeatureCollection(
  'users/traore74/Limite_Grand_Abidjan'
);

var region = limiteGA.geometry();

var CRS = 'EPSG:32630';
var SCALE = 30;

var PROJ = ee.Projection(CRS).atScale(SCALE);

var SEED = 42;
var N_TREES = 300;

var TRAIN_PIXELS_PER_CLASS = 500;
var VALID_PIXELS_PER_CLASS = 150;

// Premiere saison : comparable a notre ancienne methode.
var MAIN_START = '2026-01-01';
var MAIN_END   = '2026-05-01';

// Deuxieme saison : informations complementaires.
var EXTRA_START = '2026-05-01';
var EXTRA_END   = '2026-11-01';

// Desactiver pour ne pas surcharger la carte.
var SHOW_DIAGNOSTICS = false;

// Activer seulement apres verification.
var EXPORT_RESULTS = false;

Map.centerObject(limiteGA, 9);


// ============================================================
// 2. NOMENCLATURE BNETD
// ============================================================

// 1 = Eau
// 2 = Zones humides
// 3 = Habitat et infrastructures
// 4 = Sol nu et autres terres
// 5 = Vegetation arboree et forestiere
// 6 = Cultures, jacheres et vegetation basse

var palette6 = [
  '0070C0',
  '00BFFF',
  'FF0000',
  'D2B48C',
  '006400',
  'FFFF66'
];

var classValues = [1, 2, 3, 4, 5, 6];


// ============================================================
// 3. PREPARATION LANDSAT 8 ET 9 TOA
// ============================================================

function prepareLandsat(image) {

  var qa = image.select('QA_PIXEL');

  // Bits 0 a 5 :
  // Fill, nuages dilates, cirrus, nuages,
  // ombres de nuages, neige.

  var cloudMask = qa
    .bitwiseAnd(63)
    .eq(0);

  var saturationMask = image
    .select('QA_RADSAT')
    .eq(0);

  var spectral = image.select(
    [
      'B2',
      'B3',
      'B4',
      'B5',
      'B6',
      'B7',
      'B8'
    ],
    [
      'blue',
      'green',
      'red',
      'nir',
      'swir1',
      'swir2',
      'pan'
    ]
  );

  return spectral
    .updateMask(cloudMask)
    .updateMask(saturationMask)
    .copyProperties(
      image,
      ['system:time_start']
    );
}


// ============================================================
// 4. COLLECTION LANDSAT 8 + LANDSAT 9
// ============================================================

function getLandsat(start, end) {

  var l8 = ee.ImageCollection(
    'LANDSAT/LC08/C02/T1_TOA'
  )
  .filterBounds(region)
  .filterDate(start, end)
  .filter(ee.Filter.lt('CLOUD_COVER', 80))
  .filter(ee.Filter.inList('LANDSAT_PRODUCT_ID', FAIR_PRODUCT_IDS));

  var l9 = ee.ImageCollection(
    'LANDSAT/LC09/C02/T1_TOA'
  )
  .filterBounds(region)
  .filterDate(start, end)
  .filter(ee.Filter.lt('CLOUD_COVER', 80))
  .filter(ee.Filter.inList('LANDSAT_PRODUCT_ID', FAIR_PRODUCT_IDS));

  return l8.merge(l9)
    .map(prepareLandsat);
}

var collectionMain = getLandsat(
  MAIN_START,
  MAIN_END
);

var collectionExtra = getLandsat(
  EXTRA_START,
  EXTRA_END
);

var collectionAll = collectionMain
  .merge(collectionExtra);

print('==========================');
print('1. DONNEES LANDSAT');
print('==========================');

print('Images janvier-avril',
      collectionMain.size());

print('Images mai-octobre',
      collectionExtra.size());

print('Images janvier-octobre',
      collectionAll.size());


// ============================================================
// 5. COMPOSITES
// ============================================================

// Composite principal.
var mainMedian = collectionMain.median();

// Composite complementaire.
var extraMedian = collectionExtra.median();

// Composite de secours annuel.
var allMedian = collectionAll.median();

// Combler seulement les pixels masques.
// Les images de secours restent identifiables
// grace aux cartes du nombre d'observations.

var mainImage = mainMedian
  .unmask(allMedian)
  .clip(region);

var extraImage = extraMedian
  .unmask(allMedian)
  .clip(region);

// Nombre d'observations claires.
var countMain = collectionMain
  .select('red')
  .count()
  .rename('obs_main')
  .clip(region);

var countExtra = collectionExtra
  .select('red')
  .count()
  .rename('obs_extra')
  .clip(region);


// ============================================================
// 6. FONCTIONS D'INDICES
// ============================================================

function indexND(image, bandA, bandB, name) {

  return image.expression(
    '(A - B) / (A + B + 0.000001)',
    {
      A: image.select(bandA),
      B: image.select(bandB)
    }
  )
  .clamp(-1, 1)
  .rename(name);
}

function calculateBSI(image, name) {

  return image.expression(
    '((S1 + R) - (N + B)) / ' +
    '((S1 + R) + (N + B) + 0.000001)',
    {
      S1: image.select('swir1'),
      R: image.select('red'),
      N: image.select('nir'),
      B: image.select('blue')
    }
  )
  .clamp(-1, 1)
  .rename(name);
}

function calculateEVI(image, name) {

  return image.expression(
    '2.5 * ((N - R) / ' +
    '(N + 6 * R - 7.5 * B + 1))',
    {
      N: image.select('nir'),
      R: image.select('red'),
      B: image.select('blue')
    }
  )
  .clamp(-2, 2)
  .rename(name);
}


// ============================================================
// 7. INDICES SPECTRAUX PRINCIPAUX
// ============================================================

var NDVI = indexND(
  mainImage, 'nir', 'red', 'NDVI'
);

var NDWI = indexND(
  mainImage, 'green', 'nir', 'NDWI'
);

var MNDWI = indexND(
  mainImage, 'green', 'swir1', 'MNDWI'
);

var NDBI = indexND(
  mainImage, 'swir1', 'nir', 'NDBI'
);

var BSI = calculateBSI(
  mainImage, 'BSI'
);

var EVI = calculateEVI(
  mainImage, 'EVI'
);


// ============================================================
// 8. INDICES SAISONNIERS COMPLEMENTAIRES
// ============================================================

// Les variables saisonnieres servent notamment
// a distinguer vegetation et sols exposes.

var extraNDVI = indexND(
  extraImage,
  'nir',
  'red',
  'extra_NDVI'
);

var extraBSI = calculateBSI(
  extraImage,
  'extra_BSI'
);


// ============================================================
// 9. TEXTURE DE LA BANDE PANCHROMATIQUE
// ============================================================

// La bande PAN est native a 15 m.
// Nous calculons une texture locale puis
// l'utilisons dans un modele final a 30 m.

var texturePAN = mainImage
  .select('pan')
  .reduceNeighborhood({
    reducer: ee.Reducer.stdDev(),
    kernel: ee.Kernel.square(1)
  })
  .rename('texture_pan');


// ============================================================
// 10. VARIABLES DU MODELE
// ============================================================

// Bandes spectrales principales (6)
// Bande panchromatique (1)
// Indices principaux (6)
// Indices saisonniers (2)
// Texture panchromatique (1)
//
// Total : 16 variables.

var predictors = mainImage
  .select([
    'blue',
    'green',
    'red',
    'nir',
    'swir1',
    'swir2',
    'pan'
  ])
  .addBands([
    NDVI,
    NDWI,
    MNDWI,
    NDBI,
    BSI,
    EVI,
    extraNDVI,
    extraBSI,
    texturePAN
  ])
  .toFloat()
  .clip(region);

var bands = predictors.bandNames();

print('==========================');
print('2. VARIABLES');
print('==========================');

print('Variables du modele', bands);


// ============================================================
// 11. CONVERSION DES GEOMETRIES EXISTANTES
// ============================================================

// IMPORTANT :
// Ces noms correspondent exactement aux
// six imports de ton ancien script.
//
// Les MultiPolygon sont decomposes en
// polygones individuels.
//
// Cela permet de separer apprentissage et test
// avant de tirer les pixels.

function geometryToFeatures(geometry, code) {

  var g = ee.Geometry(geometry);

  var components = ee.List(g.geometries());

  return ee.FeatureCollection(
    components.map(function(part) {

      return ee.Feature(
        ee.Geometry(part),
        {'class': code}
      );

    })
  );
}

var pEau = geometryToFeatures(
  Eau, 1
);

var pHumide = geometryToFeatures(
  Zones_humides, 2
);

var pUrbain = geometryToFeatures(
  Habitat_humain, 3
);

var pSolNu = geometryToFeatures(
  Sol_nu, 4
);

var pForet = geometryToFeatures(
  Vegetation_arboree, 5
);

var pCultures = geometryToFeatures(
  Cultures, 6
);

print('==========================');
print('3. POLYGONES');
print('==========================');

print('Eau', pEau.size());
print('Zones humides', pHumide.size());
print('Urbain', pUrbain.size());
print('Sol nu', pSolNu.size());
print('Vegetation arboree', pForet.size());
print('Cultures', pCultures.size());


// ============================================================
// 12. SEPARATION DES POLYGONES
// ============================================================

// 70 % apprentissage
// 30 % validation
//
// Au moins un polygone dans chaque groupe
// si chaque classe possede >= 2 polygones.
//
// Si une classe n'a qu'un polygone,
// il faut ajouter des polygones independants
// pour disposer d'une validation utilisable.

function splitPolygons(fc, seed) {

  var randomized = fc
    .randomColumn('random', seed)
    .sort('random');

  var n = randomized.size();

  var nTrain = n.multiply(0.70)
    .floor()
    .max(1)
    .min(n.subtract(1));

  var features = randomized.toList(n);

  var train = ee.FeatureCollection(
    features.slice(0, nTrain)
  );

  var valid = ee.FeatureCollection(
    features.slice(nTrain, n)
  );

  return {
    train: train,
    valid: valid
  };
}

var sEau = splitPolygons(pEau, 41);
var sHumide = splitPolygons(pHumide, 42);
var sUrbain = splitPolygons(pUrbain, 43);
var sSolNu = splitPolygons(pSolNu, 44);
var sForet = splitPolygons(pForet, 45);
var sCultures = splitPolygons(pCultures, 46);

var trainPolygons = sEau.train
  .merge(sHumide.train)
  .merge(sUrbain.train)
  .merge(sSolNu.train)
  .merge(sForet.train)
  .merge(sCultures.train);

var validPolygons = sEau.valid
  .merge(sHumide.valid)
  .merge(sUrbain.valid)
  .merge(sSolNu.valid)
  .merge(sForet.valid)
  .merge(sCultures.valid);

print('==========================');
print('4. SEPARATION SPATIALE');
print('==========================');

print('Polygones apprentissage',
  trainPolygons.aggregate_histogram('class'));

print('Polygones validation',
  validPolygons.aggregate_histogram('class'));


// ============================================================
// 13. CREATION DES RASTERS DE REFERENCE
// ============================================================

// Valeur 0 hors des polygones.
// Codes 1 a 6 a l'interieur.
//
// Le raster est masque hors des echantillons.

function rasterizeLabels(fc) {

  var labels = ee.Image.constant(0)
    .toByte()
    .paint(fc, 'class')
    .rename('class');

  return labels
    .updateMask(labels.gt(0))
    .clip(region);
}

var trainLabels = rasterizeLabels(
  trainPolygons
);

var validLabels = rasterizeLabels(
  validPolygons
);


// ============================================================
// 14. ECHANTILLONNAGE STRATIFIE
// ============================================================

// Nombre maximal d'echantillons par classe.
// A 30 m, pour limiter la charge de calcul.

var trainingSamples = predictors
  .addBands(trainLabels)
  .stratifiedSample({
    numPoints: 0,
    classBand: 'class',
    classValues: classValues,
    classPoints: [
      TRAIN_PIXELS_PER_CLASS,
      TRAIN_PIXELS_PER_CLASS,
      TRAIN_PIXELS_PER_CLASS,
      TRAIN_PIXELS_PER_CLASS,
      TRAIN_PIXELS_PER_CLASS,
      TRAIN_PIXELS_PER_CLASS
    ],
    region: region,
    projection: PROJ,
    scale: SCALE,
    seed: SEED,
    tileScale: 4,
    geometries: false
  });

var validationSamples = predictors
  .addBands(validLabels)
  .stratifiedSample({
    numPoints: 0,
    classBand: 'class',
    classValues: classValues,
    classPoints: [
      VALID_PIXELS_PER_CLASS,
      VALID_PIXELS_PER_CLASS,
      VALID_PIXELS_PER_CLASS,
      VALID_PIXELS_PER_CLASS,
      VALID_PIXELS_PER_CLASS,
      VALID_PIXELS_PER_CLASS
    ],
    region: region,
    projection: PROJ,
    scale: SCALE,
    seed: SEED + 10,
    tileScale: 4,
    geometries: false
  });

print('==========================');
print('5. ECHANTILLONS');
print('==========================');

print('Pixels apprentissage par classe',
  trainingSamples.aggregate_histogram('class'));

print('Pixels validation par classe',
  validationSamples.aggregate_histogram('class'));


// ============================================================
// 15. RANDOM FOREST
// ============================================================

var classifier = ee.Classifier
  .smileRandomForest({
    numberOfTrees: N_TREES,
    minLeafPopulation: 2,
    bagFraction: 0.65,
    seed: SEED
  })
  .train({
    features: trainingSamples,
    classProperty: 'class',
    inputProperties: bands
  });

print('==========================');
print('6. CLASSIFICATEUR');
print('==========================');

print('Importance des variables et modele',
  classifier.explain());


// ============================================================
// 16. CLASSIFICATION 2026
// ============================================================

var classified2026 = predictors
  .classify(classifier)
  .rename('classification')
  .toByte()
  .clip(region);

// Aucun maintien automatique des pixels
// classes urbains en 2020.
//
// La nouvelle classification doit etre
// evaluee independamment de cette hypothese.


// ============================================================
// 17. VALIDATION
// ============================================================

var predictedValidation = validationSamples
  .classify(classifier);

// Ordre explicite des 6 classes.

var confusion = predictedValidation
  .errorMatrix(
    'class',
    'classification',
    ee.List.sequence(1, 6)
  );

print('==========================');
print('7. VALIDATION');
print('==========================');

print('Matrice de confusion',
  confusion);

print('Precision globale',
  confusion.accuracy());

print('Kappa',
  confusion.kappa());

print('Precision producteur',
  confusion.producersAccuracy());

print('Precision utilisateur',
  confusion.consumersAccuracy());

// La classe 3 (urbain) correspond
// a la troisieme ligne/colonne
// de la matrice, selon l'ordre 1..6.


// ============================================================
// 18. SUPERFICIE URBAINE PROVISOIRE
// ============================================================

var urban2026 = classified2026
  .eq(3)
  .rename('urban');

var areaUrban = ee.Image.pixelArea()
  .divide(1000000)
  .rename('area')
  .updateMask(urban2026)
  .reduceRegion({
    reducer: ee.Reducer.sum(),
    geometry: region,
    crs: CRS,
    scale: SCALE,
    maxPixels: 1e13,
    tileScale: 4
  });

print('==========================');
print('8. SURFACE URBAINE');
print('==========================');

print('Surface urbaine 2026 km2',
  areaUrban.get('area'));

print(
  'ATTENTION : comparaison avec ArcGIS Pro',
  'uniquement apres alignement sur le meme masque.'
);


// ============================================================
// 19. VISUALISATION
// ============================================================

Map.addLayer(
  mainImage,
  {
    bands: ['red', 'green', 'blue'],
    min: 0.02,
    max: 0.35,
    gamma: 1.2
  },
  'Landsat 2026 - RVB',
  true
);

Map.addLayer(
  classified2026,
  {
    min: 1,
    max: 6,
    palette: palette6
  },
  'Nouvelle classification 2026 V5',
  false
);

Map.addLayer(
  urban2026.selfMask(),
  {
    palette: ['FF0000']
  },
  'Urbain 2026 V5 - classe 3',
  false
);

Map.addLayer(
  trainPolygons.style({
    color: 'FFFF00',
    fillColor: '00000000',
    width: 2
  }),
  {},
  'Polygones apprentissage',
  false
);

Map.addLayer(
  validPolygons.style({
    color: '00FFFF',
    fillColor: '00000000',
    width: 2
  }),
  {},
  'Polygones validation',
  false
);

if (SHOW_DIAGNOSTICS) {

  Map.addLayer(
    countMain,
    {
      min: 0,
      max: 15,
      palette: [
        'FF0000',
        'FFFF00',
        '00AA00'
      ]
    },
    'Nombre observations janvier-avril',
    false
  );

  Map.addLayer(
    NDVI,
    {
      min: -0.3,
      max: 0.9,
      palette: [
        '8C510A',
        'F6E8C3',
        '01665E'
      ]
    },
    'NDVI 2026',
    false
  );

  Map.addLayer(
    BSI,
    {
      min: -0.5,
      max: 0.5,
      palette: [
        '006837',
        'FFFFBF',
        'A50026'
      ]
    },
    'BSI 2026',
    false
  );

}

Map.addLayer(
  limiteGA.style({
    color: '000000',
    fillColor: '00000000',
    width: 2
  }),
  {},
  'Limite Grand Abidjan',
  true
);


// ============================================================
// 20. EXPORT VERS GOOGLE DRIVE
// ============================================================

// Par defaut, EXPORT_RESULTS = false.
// Activer apres controle de la classification
// et de la matrice de confusion.

if (EXPORT_RESULTS) {

  var exportOCS = classified2026
    .unmask(255)
    .toByte();

  if (!FAIR_PREPARE_EXPORT) { print('FAIR_EXPORT_DISABLED'); return; }
  Export.image.toDrive({
    image: exportOCS,
    description: 'OCS_GA_2026_Landsat_RF_V5_30m',
    folder: 'GEE_Exports',
    fileNamePrefix: 'OCS_GA_2026_Landsat_RF_V5_30m',
    region: region,
    crs: CRS,
    scale: SCALE,
    maxPixels: 1e13,
    fileFormat: 'GeoTIFF',
    formatOptions: {
      noData: 255
    }
  });

  // Binaire urbain : 1 urbain, 0 non urbain.
  var exportUrban = classified2026
    .eq(3)
    .unmask(255)
    .toByte();

  if (!FAIR_PREPARE_EXPORT) { print('FAIR_EXPORT_DISABLED'); return; }
  Export.image.toDrive({
    image: exportUrban,
    description: 'Urbain_GA_2026_RF_V5_30m',
    folder: 'GEE_Exports',
    fileNamePrefix: 'Urbain_GA_2026_RF_V5_30m',
    region: region,
    crs: CRS,
    scale: SCALE,
    maxPixels: 1e13,
    fileFormat: 'GeoTIFF',
    formatOptions: {
      noData: 255
    }
  });

  // Export du tableau des precisions.
  var evaluation = ee.Feature(null, {
    annee: 2026,
    methode: 'Random Forest Landsat 8_9 TOA',
    resolution_m: SCALE,
    precision_globale: confusion.accuracy(),
    kappa: confusion.kappa()
  });

  Export.table.toDrive({
    collection: ee.FeatureCollection([evaluation]),
    description: 'Evaluation_2026_Landsat_RF_V5',
    folder: 'GEE_Exports',
    fileNamePrefix: 'Evaluation_2026_Landsat_RF_V5',
    fileFormat: 'CSV'
  });

}


// ============================================================
// FIN DU SCRIPT V5
// ============================================================

// Un seul export prive, noms distincts, original EXPORT_RESULTS reste false.
// La verification des identifiants precede la creation de la tache.
collectionAll.aggregate_array('LANDSAT_PRODUCT_ID').evaluate(function(actual,error){
  if(error){ print('FAIR_SCENES_ERROR',error); return; }
  var expected = FAIR_PRODUCT_IDS.slice().sort();
  var observed = actual.slice().sort();
  if(JSON.stringify(expected)!==JSON.stringify(observed)){
    print('FAIR_ABORT_SCENES_CHANGED',actual); return;
  }
  print('FAIR_SCENES_VERIFIED',actual.length);
  if (!FAIR_PREPARE_EXPORT) { print('FAIR_EXPORT_DISABLED'); return; }
  Export.image.toDrive({
    image: classified2026.unmask(255).toByte(),
    description: 'FAIR_V5_20261127_01_OCS',
    folder: 'FAIR_V5_verification_20261127_01',
    fileNamePrefix: 'FAIR_V5_20261127_01_OCS',
    region: region, crs: CRS, scale: SCALE, maxPixels: 1e13,
    fileFormat: 'GeoTIFF', formatOptions: {noData:255}
  });
});
