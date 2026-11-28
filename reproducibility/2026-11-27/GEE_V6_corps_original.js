
/***************************************************************
 GRAND ABIDJAN - CLASSIFICATION LANDSAT 2026
 VERSION V6 CORRIGEE - RANDOM FOREST + OSM

 OBJECTIFS :
 - Conserver les 6 classes BNETD
 - Conserver les 16 variables explicatives Landsat
 - Integrer les 136 points OSM verifies
 - Comparer un modele temoin, OSM complet et OSM equilibre
 - Corriger la validation vide
 - Calculer les precisions et les superficies
 - Exporter les classifications a 30 m

 IMPORTS A CONSERVER DANS GOOGLE EARTH ENGINE :
 Eau
 Zones_humides
 Habitat_humain
 Sol_nu
 Vegetation_arboree
 Cultures

 IMPORTANT :
 Les exports sont desactives pour le premier test.
***************************************************************/


// ============================================================
// 1. PARAMETRES GENERAUX
// ============================================================

var limiteGA = ee.FeatureCollection(
  'users/traore74/Limite_Grand_Abidjan'
);

var region = limiteGA.geometry();

var pointsOSM = ee.FeatureCollection(
  'users/traore74/Echantillons_V6_2026_export'
);

var CRS = 'EPSG:32630';
var SCALE = 30;
var PROJ = ee.Projection(CRS).atScale(SCALE);

var SEED = 42;
var N_TREES = 300;

var TRAIN_PER_CLASS = 500;
var VALID_PER_CLASS = 150;

// Distance minimale entre les points OSM
// et les points de validation.
var OSM_VALID_BUFFER_M = 90;

// Nombre maximal de points OSM par classe
// pour le scenario equilibre.
// Comme la classe 4 contient 8 points,
// nous retenons 8 points par classe.
var OSM_BALANCED_PER_CLASS = 8;

// Periode principale.
var MAIN_START = '2026-01-01';
var MAIN_END = '2026-05-01';

// Periode complementaire.
var EXTRA_START = '2026-05-01';
var EXTRA_END = '2026-11-01';

// Ne pas lancer les exports pour le moment.
var EXPORT_RESULTS = false;

// Diagnostics facultatifs.
var SHOW_DIAGNOSTICS = false;

Map.centerObject(limiteGA, 9);


// ============================================================
// 2. NOMENCLATURE BNETD
// ============================================================

// 1 = Eau
// 2 = Zones humides
// 3 = Habitat humain et infrastructures
// 4 = Sol nu et autres terres
// 5 = Vegetation arboree et forestiere
// 6 = Cultures, jacheres et vegetation basse

var classValues = [1, 2, 3, 4, 5, 6];

var palette6 = [
  '0070C0',
  '00BFFF',
  'FF0000',
  'D2B48C',
  '006400',
  'FFFF66'
];

print('================================');
print('CLASSIFICATION LANDSAT 2026 V6');
print('================================');

print(
  'Nombre de points OSM importes',
  pointsOSM.size()
);

print(
  'Repartition OSM originale',
  pointsOSM.aggregate_histogram('CLASSE_REF')
);

print(
  'Premier point OSM',
  pointsOSM.first()
);


// ============================================================
// 3. PREPARATION LANDSAT 8 ET 9 TOA
// ============================================================

function prepareLandsat(image) {

  var qa = image.select('QA_PIXEL');

  // Masque QA_PIXEL bits 0 a 5 :
  // fill, nuages dilates, cirrus,
  // nuages, ombres et neige.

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
// 4. COLLECTIONS LANDSAT
// ============================================================

function getLandsat(start, end) {

  var l8 = ee.ImageCollection(
    'LANDSAT/LC08/C02/T1_TOA'
  )
  .filterBounds(region)
  .filterDate(start, end)
  .filter(
    ee.Filter.lt('CLOUD_COVER', 80)
  );

  var l9 = ee.ImageCollection(
    'LANDSAT/LC09/C02/T1_TOA'
  )
  .filterBounds(region)
  .filterDate(start, end)
  .filter(
    ee.Filter.lt('CLOUD_COVER', 80)
  );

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

print('================================');
print('1. IMAGES LANDSAT');
print('================================');

print(
  'Images janvier-avril',
  collectionMain.size()
);

print(
  'Images mai-octobre',
  collectionExtra.size()
);

print(
  'Images janvier-octobre',
  collectionAll.size()
);


// ============================================================
// 5. COMPOSITES
// ============================================================

var mainMedian = collectionMain.median();

var extraMedian = collectionExtra.median();

var allMedian = collectionAll.median();

// Les valeurs masquees sont completees
// par la mediane de janvier a octobre.

var mainImage = mainMedian
  .unmask(allMedian)
  .clip(region);

var extraImage = extraMedian
  .unmask(allMedian)
  .clip(region);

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

function indexND(image, a, b, name) {

  return image.expression(
    '(A-B)/(A+B+0.000001)',
    {
      A: image.select(a),
      B: image.select(b)
    }
  )
  .clamp(-1, 1)
  .rename(name);
}

function calculateBSI(image, name) {

  return image.expression(
    '((S+R)-(N+B))/((S+R)+(N+B)+0.000001)',
    {
      S: image.select('swir1'),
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
    '2.5*((N-R)/(N+6*R-7.5*B+1))',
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
  mainImage,
  'nir',
  'red',
  'NDVI'
);

var NDWI = indexND(
  mainImage,
  'green',
  'nir',
  'NDWI'
);

var MNDWI = indexND(
  mainImage,
  'green',
  'swir1',
  'MNDWI'
);

var NDBI = indexND(
  mainImage,
  'swir1',
  'nir',
  'NDBI'
);

var BSI = calculateBSI(
  mainImage,
  'BSI'
);

var EVI = calculateEVI(
  mainImage,
  'EVI'
);


// ============================================================
// 8. INDICES SAISONNIERS
// ============================================================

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
// 9. TEXTURE PANCHROMATIQUE
// ============================================================

var texturePAN = mainImage
  .select('pan')
  .reduceNeighborhood({
    reducer: ee.Reducer.stdDev(),
    kernel: ee.Kernel.square(1)
  })
  .rename('texture_pan');


// ============================================================
// 10. VARIABLES EXPLICATIVES
// ============================================================

// 7 bandes spectrales dont PAN
// 6 indices principaux
// 2 indices saisonniers
// 1 texture
//
// Total : 16 variables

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

print('================================');
print('2. VARIABLES EXPLICATIVES');
print('================================');

print('Bandes du modele', bands);


// ============================================================
// 11. CONVERSION DES POLYGONES MANUELS
// ============================================================

function geometryToFeatures(geometry, code) {

  var g = ee.Geometry(geometry);

  var components = ee.List(
    g.geometries()
  );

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

print('================================');
print('3. POLYGONES');
print('================================');

print('Eau', pEau.size());

print(
  'Zones humides',
  pHumide.size()
);

print('Urbain', pUrbain.size());

print('Sol nu', pSolNu.size());

print(
  'Vegetation arboree',
  pForet.size()
);

print(
  'Cultures',
  pCultures.size()
);


// ============================================================
// 12. SEPARATION DES POLYGONES
// ============================================================

function splitPolygons(fc, seed) {

  var randomized = fc
    .randomColumn('random', seed)
    .sort('random');

  var n = randomized.size();

  var nTrain = n
    .multiply(0.70)
    .floor()
    .max(1)
    .min(n.subtract(1));

  var features = randomized.toList(n);

  return {
    train: ee.FeatureCollection(
      features.slice(0, nTrain)
    ),
    valid: ee.FeatureCollection(
      features.slice(nTrain, n)
    )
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

print('================================');
print('4. SEPARATION APPRENTISSAGE');
print('================================');

print(
  'Polygones apprentissage',
  trainPolygons.aggregate_histogram('class')
);

print(
  'Polygones validation',
  validPolygons.aggregate_histogram('class')
);


// ============================================================
// 13. RASTERS DE REFERENCE
// ============================================================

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
// 14. ECHANTILLONNAGE INITIAL
// ============================================================

var trainingSamples = predictors
  .addBands(trainLabels)
  .stratifiedSample({
    numPoints: 0,
    classBand: 'class',
    classValues: classValues,
    classPoints: [
      TRAIN_PER_CLASS,
      TRAIN_PER_CLASS,
      TRAIN_PER_CLASS,
      TRAIN_PER_CLASS,
      TRAIN_PER_CLASS,
      TRAIN_PER_CLASS
    ],
    region: region,
    projection: PROJ,
    scale: SCALE,
    seed: SEED,
    tileScale: 4,
    geometries: false
  });

// IMPORTANT : geometries true.
// Cela permet de mesurer les distances.

var validationSamples = predictors
  .addBands(validLabels)
  .stratifiedSample({
    numPoints: 0,
    classBand: 'class',
    classValues: classValues,
    classPoints: [
      VALID_PER_CLASS,
      VALID_PER_CLASS,
      VALID_PER_CLASS,
      VALID_PER_CLASS,
      VALID_PER_CLASS,
      VALID_PER_CLASS
    ],
    region: region,
    projection: PROJ,
    scale: SCALE,
    seed: SEED + 10,
    tileScale: 4,
    geometries: true
  });

print('================================');
print('5. ECHANTILLONS INITIAUX');
print('================================');

print(
  'Apprentissage initial',
  trainingSamples.aggregate_histogram('class')
);

print(
  'Validation initiale',
  validationSamples.aggregate_histogram('class')
);


// ============================================================
// 15. PREPARATION DES POINTS OSM
// ============================================================

// Les classes sont conservees en codage BNETD.
// 3 = Urbain
// 4 = Sol nu
// 5 = Vegetation arboree

var osmLabels = pointsOSM
  .filter(
    ee.Filter.eq('VERIF_2026', 'Oui')
  )
  .filter(
    ee.Filter.inList(
      'CLASSE_REF',
      [3, 4, 5]
    )
  )
  .map(function(f) {

    return ee.Feature(
      f.geometry(),
      {
        'class': ee.Number(
          f.get('CLASSE_REF')
        ).toInt(),
        'origine': 'OSM_verifie'
      }
    );

  });

print('================================');
print('6. POINTS OSM VERIFIES');
print('================================');

print(
  'Nombre OSM',
  osmLabels.size()
);

print(
  'Repartition OSM',
  osmLabels.aggregate_histogram('class')
);


// ============================================================
// 16. EXTRACTION DES SIGNATURES OSM
// ============================================================

var osmTrainingSamples = predictors
  .sampleRegions({
    collection: osmLabels,
    properties: ['class'],
    projection: PROJ,
    scale: SCALE,
    tileScale: 4,
    geometries: false
  });

print(
  'OSM avec donnees spectrales',
  osmTrainingSamples.size()
);

print(
  'OSM exploitables par classe',
  osmTrainingSamples.aggregate_histogram('class')
);


// ============================================================
// 17. VALIDATION COMMUNE CORRIGEE
// ============================================================

// CORRECTION PRINCIPALE :
// On conserve un champ numerique n_osm_proches.
//
// 0 = aucun point OSM dans un rayon de 90 m
// >0 = au moins un point OSM trop proche
//
// Ce choix evite la confusion entre
// les types booleen et numerique.

var validationAvecVoisins = validationSamples
  .map(function(f) {

    var nombreVoisins = osmLabels
      .filterBounds(
        f.geometry().buffer(
          OSM_VALID_BUFFER_M
        )
      )
      .size();

    return f.set(
      'n_osm_proches',
      nombreVoisins
    );

  });

// Une seule declaration de validationSamplesV6.
// L'ancienne version en contenait deux.

var validationSamplesV6 = validationAvecVoisins
  .filter(
    ee.Filter.eq('n_osm_proches', 0)
  );

var nValidationInitiale = validationSamples.size();

var nValidationRestante = validationSamplesV6.size();

var nValidationExclue = nValidationInitiale
  .subtract(nValidationRestante);

var validationDisponible = nValidationRestante.gt(0);

print('================================');
print('7. VALIDATION COMMUNE CORRIGEE');
print('================================');

print(
  'Validation initiale',
  nValidationInitiale
);

print(
  'Validation restante',
  nValidationRestante
);

print(
  'Validation exclue',
  nValidationExclue
);

print(
  'Validation restante par classe',
  validationSamplesV6.aggregate_histogram('class')
);

print(
  'Distribution du nombre de voisins OSM',
  validationAvecVoisins.aggregate_histogram(
    'n_osm_proches'
  )
);

print(
  'Validation exploitable',
  validationDisponible
);


// ============================================================
// 18. APPRENTISSAGE OSM COMPLET
// ============================================================

// Cette version contient les 136 points OSM.
// Elle permet d'evaluer l'effet de l'ajout complet.

var trainingSamplesV6 = trainingSamples
  .merge(osmTrainingSamples);

print('================================');
print('8. APPRENTISSAGE OSM COMPLET');
print('================================');

print(
  'Echantillons temoins',
  trainingSamples.size()
);

print(
  'OSM ajoutes',
  osmTrainingSamples.size()
);

print(
  'Effectif final V6 complet',
  trainingSamplesV6.size()
);

print(
  'Classes V6 complet',
  trainingSamplesV6.aggregate_histogram('class')
);


// ============================================================
// 19. APPRENTISSAGE OSM EQUILIBRE
// ============================================================

// Objectif : eviter que les 116 nouveaux points
// urbains dominent les autres classes.
//
// On tire aleatoirement jusqu'a 8 exemples
// pour chacune des classes 3, 4 et 5.
//
// Le jeu complet reste utilise dans le modele
// V6 complet pour comparaison.

function tirageOSMClasse(code, n, seed) {

  return osmTrainingSamples
    .filter(
      ee.Filter.eq('class', code)
    )
    .randomColumn('tirage', seed)
    .sort('tirage')
    .limit(n);
}

var osmUrbainEquilibre = tirageOSMClasse(
  3,
  OSM_BALANCED_PER_CLASS,
  103
);

var osmSolNuEquilibre = tirageOSMClasse(
  4,
  OSM_BALANCED_PER_CLASS,
  104
);

var osmForetEquilibre = tirageOSMClasse(
  5,
  OSM_BALANCED_PER_CLASS,
  105
);

var osmTrainingBalanced = osmUrbainEquilibre
  .merge(osmSolNuEquilibre)
  .merge(osmForetEquilibre);

var trainingSamplesBalanced = trainingSamples
  .merge(osmTrainingBalanced);

print('================================');
print('9. APPRENTISSAGE OSM EQUILIBRE');
print('================================');

print(
  'OSM equilibres par classe',
  osmTrainingBalanced.aggregate_histogram('class')
);

print(
  'Effectif apprentissage equilibre',
  trainingSamplesBalanced.size()
);


// ============================================================
// 20. FONCTION RANDOM FOREST
// ============================================================

function entrainerRF(samples) {

  return ee.Classifier
    .smileRandomForest({
      numberOfTrees: N_TREES,
      minLeafPopulation: 2,
      bagFraction: 0.65,
      seed: SEED
    })
    .train({
      features: samples,
      classProperty: 'class',
      inputProperties: bands
    });
}

// Modele temoin sans OSM.
var classifierTemoin = entrainerRF(
  trainingSamples
);

// Modele utilisant les 136 points OSM.
var classifierV6 = entrainerRF(
  trainingSamplesV6
);

// Modele avec ajout OSM equilibre.
var classifierBalanced = entrainerRF(
  trainingSamplesBalanced
);

print('================================');
print('10. RANDOM FOREST');
print('================================');

print(
  'Modele temoin',
  classifierTemoin.explain()
);

print(
  'Modele OSM complet',
  classifierV6.explain()
);

print(
  'Modele OSM equilibre',
  classifierBalanced.explain()
);


// ============================================================
// 21. CLASSIFICATIONS
// ============================================================

var classifiedTemoin = predictors
  .classify(classifierTemoin)
  .rename('classification')
  .toByte()
  .clip(region);

var classified2026V6 = predictors
  .classify(classifierV6)
  .rename('classification')
  .toByte()
  .clip(region);

var classifiedBalanced = predictors
  .classify(classifierBalanced)
  .rename('classification')
  .toByte()
  .clip(region);

// Masques urbains.
var urbanTemoin = classifiedTemoin
  .eq(3)
  .rename('urban');

var urban2026V6 = classified2026V6
  .eq(3)
  .rename('urban');

var urbanBalanced = classifiedBalanced
  .eq(3)
  .rename('urban');


// ============================================================
// 22. VALIDATION DES TROIS MODELES
// ============================================================

// Les trois modeles utilisent exactement
// la meme validation commune.

var predictionTemoin = validationSamplesV6
  .classify(classifierTemoin);

var predictionV6 = validationSamplesV6
  .classify(classifierV6);

var predictionBalanced = validationSamplesV6
  .classify(classifierBalanced);

var ordreClasses = ee.List.sequence(1, 6);

var matriceTemoin = predictionTemoin
  .errorMatrix(
    'class',
    'classification',
    ordreClasses
  );

var confusion = predictionV6
  .errorMatrix(
    'class',
    'classification',
    ordreClasses
  );

var matriceBalanced = predictionBalanced
  .errorMatrix(
    'class',
    'classification',
    ordreClasses
  );

// Les matrices ne sont exploitables que
// si la validation contient des observations.

function indicateurSiValidation(valeur) {

  return ee.Algorithms.If(
    validationDisponible,
    valeur,
    null
  );
}

var precisionTemoin = indicateurSiValidation(
  matriceTemoin.accuracy()
);

var precisionV6 = indicateurSiValidation(
  confusion.accuracy()
);

var precisionBalanced = indicateurSiValidation(
  matriceBalanced.accuracy()
);

var kappaTemoin = indicateurSiValidation(
  matriceTemoin.kappa()
);

var kappaV6 = indicateurSiValidation(
  confusion.kappa()
);

var kappaBalanced = indicateurSiValidation(
  matriceBalanced.kappa()
);

var gainPrecision = indicateurSiValidation(
  confusion.accuracy()
    .subtract(
      matriceTemoin.accuracy()
    )
);

var gainBalanced = indicateurSiValidation(
  matriceBalanced.accuracy()
    .subtract(
      matriceTemoin.accuracy()
    )
);

print('================================');
print('11. COMPARAISON DES TROIS MODELES');
print('================================');

print(
  'Nombre de points de validation',
  nValidationRestante
);

print(
  'Matrice temoin',
  matriceTemoin
);

print(
  'Matrice V6 OSM complet',
  confusion
);

print(
  'Matrice V6 OSM equilibre',
  matriceBalanced
);

print(
  'Precision globale temoin',
  precisionTemoin
);

print(
  'Precision globale V6 complet',
  precisionV6
);

print(
  'Precision globale V6 equilibre',
  precisionBalanced
);

print(
  'Kappa temoin',
  kappaTemoin
);

print(
  'Kappa V6 complet',
  kappaV6
);

print(
  'Kappa V6 equilibre',
  kappaBalanced
);

print(
  'Gain precision V6 complet',
  gainPrecision
);

print(
  'Gain precision V6 equilibre',
  gainBalanced
);

// Precisions detaillees par classe.

print(
  'Precision producteur temoin',
  indicateurSiValidation(
    matriceTemoin.producersAccuracy()
  )
);

print(
  'Precision producteur V6 complet',
  indicateurSiValidation(
    confusion.producersAccuracy()
  )
);

print(
  'Precision producteur V6 equilibre',
  indicateurSiValidation(
    matriceBalanced.producersAccuracy()
  )
);

print(
  'Precision utilisateur temoin',
  indicateurSiValidation(
    matriceTemoin.consumersAccuracy()
  )
);

print(
  'Precision utilisateur V6 complet',
  indicateurSiValidation(
    confusion.consumersAccuracy()
  )
);

print(
  'Precision utilisateur V6 equilibre',
  indicateurSiValidation(
    matriceBalanced.consumersAccuracy()
  )
);


// ============================================================
// 23. CALCUL DES SUPERFICIES URBAINES
// ============================================================

function calculSurfaceUrbaine(urbanImage) {

  var surface = ee.Image.pixelArea()
    .divide(1000000)
    .rename('area')
    .updateMask(urbanImage)
    .reduceRegion({
      reducer: ee.Reducer.sum(),
      geometry: region,
      crs: CRS,
      scale: SCALE,
      maxPixels: 1e13,
      tileScale: 4
    });

  return ee.Number(
    surface.get('area')
  );
}

var surfaceTemoin = calculSurfaceUrbaine(
  urbanTemoin
);

var surfaceV6 = calculSurfaceUrbaine(
  urban2026V6
);

var surfaceBalanced = calculSurfaceUrbaine(
  urbanBalanced
);

var differenceSurface = surfaceV6
  .subtract(surfaceTemoin);

var differenceBalanced = surfaceBalanced
  .subtract(surfaceTemoin);

print('================================');
print('12. SURFACES URBAINES 2026');
print('================================');

print(
  'Surface urbaine temoin km2',
  surfaceTemoin
);

print(
  'Surface urbaine V6 complet km2',
  surfaceV6
);

print(
  'Surface urbaine V6 equilibre km2',
  surfaceBalanced
);

print(
  'Difference V6 complet - temoin km2',
  differenceSurface
);

print(
  'Difference V6 equilibre - temoin km2',
  differenceBalanced
);


// ============================================================
// 24. TRANSITIONS ENTRE CLASSIFICATIONS
// ============================================================

// Codage :
// 0 = non urbain dans les deux modeles
// 1 = urbain ajoute
// 2 = urbain retire
// 3 = urbain dans les deux modeles

var transitionModeles = urbanTemoin
  .multiply(2)
  .add(urban2026V6)
  .rename('transition')
  .toByte();

var transitionBalanced = urbanTemoin
  .multiply(2)
  .add(urbanBalanced)
  .rename('transition')
  .toByte();


// ============================================================
// 25. CARTOGRAPHIE
// ============================================================

Map.addLayer(
  mainImage,
  {
    bands: ['red', 'green', 'blue'],
    min: 0.02,
    max: 0.35,
    gamma: 1.2
  },
  'Landsat 2026 RGB',
  true
);

Map.addLayer(
  classifiedTemoin,
  {
    min: 1,
    max: 6,
    palette: palette6
  },
  'Classification TEMOIN',
  false
);

Map.addLayer(
  classified2026V6,
  {
    min: 1,
    max: 6,
    palette: palette6
  },
  'Classification V6 OSM COMPLET',
  false
);

Map.addLayer(
  classifiedBalanced,
  {
    min: 1,
    max: 6,
    palette: palette6
  },
  'Classification V6 OSM EQUILIBRE',
  false
);

Map.addLayer(
  urbanTemoin.selfMask(),
  {
    palette: ['FF0000']
  },
  'Urbain TEMOIN',
  false
);

Map.addLayer(
  urban2026V6.selfMask(),
  {
    palette: ['FF0000']
  },
  'Urbain V6 COMPLET',
  false
);

Map.addLayer(
  urbanBalanced.selfMask(),
  {
    palette: ['FF0000']
  },
  'Urbain V6 EQUILIBRE',
  false
);

Map.addLayer(
  transitionModeles,
  {
    min: 0,
    max: 3,
    palette: [
      'DDDDDD',
      '00FF00',
      'FF8800',
      'FF0000'
    ]
  },
  'Transitions temoin / V6 complet',
  false
);

Map.addLayer(
  transitionBalanced,
  {
    min: 0,
    max: 3,
    palette: [
      'DDDDDD',
      '00FF00',
      'FF8800',
      'FF0000'
    ]
  },
  'Transitions temoin / V6 equilibre',
  false
);

Map.addLayer(
  osmLabels,
  {
    color: 'FFFF00'
  },
  '136 points OSM verifies',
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
    'NDVI',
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
    'BSI',
    false
  );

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
    'Observations janvier-avril',
    false
  );

  Map.addLayer(
    countExtra,
    {
      min: 0,
      max: 15,
      palette: [
        'FF0000',
        'FFFF00',
        '00AA00'
      ]
    },
    'Observations mai-octobre',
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
// 26. EXPORTS GOOGLE DRIVE
// ============================================================

// Les exports restent desactives au premier test.
// Ne pas exporter si la validation est vide.
//
// Modifier EXPORT_RESULTS = true uniquement
// apres verification des resultats.

if (EXPORT_RESULTS) {

  // -------------------------------------------
  // 26.1 Classification V6 OSM complet
  // -------------------------------------------

  Export.image.toDrive({
    image: classified2026V6
      .unmask(255)
      .toByte(),
    description: 'OCS_GA_2026_RF_V6_OSM_30m',
    folder: 'GEE_Exports',
    fileNamePrefix: 'OCS_GA_2026_RF_V6_OSM_30m',
    region: region,
    crs: CRS,
    scale: SCALE,
    maxPixels: 1e13,
    fileFormat: 'GeoTIFF',
    formatOptions: {
      noData: 255
    }
  });

  // -------------------------------------------
  // 26.2 Classification V6 OSM equilibre
  // -------------------------------------------

  Export.image.toDrive({
    image: classifiedBalanced
      .unmask(255)
      .toByte(),
    description: 'OCS_GA_2026_RF_V6_OSM_EQUILIBRE_30m',
    folder: 'GEE_Exports',
    fileNamePrefix: 'OCS_GA_2026_RF_V6_OSM_EQUILIBRE_30m',
    region: region,
    crs: CRS,
    scale: SCALE,
    maxPixels: 1e13,
    fileFormat: 'GeoTIFF',
    formatOptions: {
      noData: 255
    }
  });

  // -------------------------------------------
  // 26.3 Urbain V6 complet
  // -------------------------------------------

  Export.image.toDrive({
    image: urban2026V6
      .unmask(255)
      .toByte(),
    description: 'Urbain_GA_2026_V6_OSM_30m',
    folder: 'GEE_Exports',
    fileNamePrefix: 'Urbain_GA_2026_V6_OSM_30m',
    region: region,
    crs: CRS,
    scale: SCALE,
    maxPixels: 1e13,
    fileFormat: 'GeoTIFF',
    formatOptions: {
      noData: 255
    }
  });

  // -------------------------------------------
  // 26.4 Urbain V6 equilibre
  // -------------------------------------------

  Export.image.toDrive({
    image: urbanBalanced
      .unmask(255)
      .toByte(),
    description: 'Urbain_GA_2026_V6_OSM_EQUILIBRE_30m',
    folder: 'GEE_Exports',
    fileNamePrefix: 'Urbain_GA_2026_V6_OSM_EQUILIBRE_30m',
    region: region,
    crs: CRS,
    scale: SCALE,
    maxPixels: 1e13,
    fileFormat: 'GeoTIFF',
    formatOptions: {
      noData: 255
    }
  });

  // -------------------------------------------
  // 26.5 Tableau de comparaison
  // -------------------------------------------

  var evaluation = ee.Feature(null, {
    annee: 2026,
    methode: 'Random Forest Landsat 8-9 TOA OSM',
    resolution_m: SCALE,

    points_OSM: osmLabels.size(),
    points_OSM_spectraux: osmTrainingSamples.size(),
    points_OSM_equilibres: osmTrainingBalanced.size(),

    points_validation_initiale: nValidationInitiale,
    points_validation_restante: nValidationRestante,

    precision_temoin: precisionTemoin,
    precision_V6_complet: precisionV6,
    precision_V6_equilibre: precisionBalanced,

    kappa_temoin: kappaTemoin,
    kappa_V6_complet: kappaV6,
    kappa_V6_equilibre: kappaBalanced,

    surface_temoin_km2: surfaceTemoin,
    surface_V6_complet_km2: surfaceV6,
    surface_V6_equilibre_km2: surfaceBalanced
  });

  Export.table.toDrive({
    collection: ee.FeatureCollection([
      evaluation
    ]),
    description: 'Evaluation_GA_2026_RF_V6_OSM',
    folder: 'GEE_Exports',
    fileNamePrefix: 'Evaluation_GA_2026_RF_V6_OSM',
    fileFormat: 'CSV'
  });

}


// ============================================================
// 27. FIN
// ============================================================

print('================================');
print('CLASSIFICATION LANDSAT V6 TERMINEE');
print('================================');

print(
  'Exports actives',
  EXPORT_RESULTS
);

print(
  'IMPORTANT : verifier les precisions,',
  'les surfaces et les cartes avant export.'
);

// ============================================================
// 28. DIAGNOSTIC DES NOUVELLES SURFACES URBAINES
// ============================================================

// Pixels non urbains dans le temoin,
// devenus urbains dans la V6 equilibree.

var nouveauxUrbains = classifiedTemoin.neq(3)
  .and(classifiedBalanced.eq(3))
  .selfMask();

// Pixels urbains du temoin,
// devenus non urbains dans la V6 equilibree.

var urbainsRetires = classifiedTemoin.eq(3)
  .and(classifiedBalanced.neq(3))
  .selfMask();

// Calcul de superficie en km2.

function surfaceMasqueKm2(masque) {
  return ee.Image.pixelArea()
    .divide(1e6)
    .rename('surface')
    .updateMask(masque)
    .reduceRegion({
      reducer: ee.Reducer.sum(),
      geometry: region,
      crs: CRS,
      scale: SCALE,
      maxPixels: 1e13,
      tileScale: 4
    })
    .get('surface');
}

print('================================');
print('13. ORIGINE DES NOUVEAUX PIXELS URBAINS');
print('================================');

print(
  'Surface nouvellement urbaine km2',
  surfaceMasqueKm2(nouveauxUrbains)
);

print(
  'Surface urbaine retiree km2',
  surfaceMasqueKm2(urbainsRetires)
);

// Examiner les conversions par classe d'origine.

[1, 2, 4, 5, 6].forEach(function(code) {

  var conversion = classifiedTemoin.eq(code)
    .and(classifiedBalanced.eq(3));

  print(
    'Conversion classe ' + code + ' vers urbain km2',
    surfaceMasqueKm2(conversion)
  );

});

// Precision par classe : ordre 1 a 6.
// Indice 2 = classe 3 (urbain).
// Indice 3 = classe 4 (sol nu).

print(
  'Precision producteur temoin : 6 classes',
  matriceTemoin.producersAccuracy()
);

print(
  'Precision producteur V6 equilibree : 6 classes',
  matriceBalanced.producersAccuracy()
);

print(
  'Precision utilisateur temoin : 6 classes',
  matriceTemoin.consumersAccuracy()
);

print(
  'Precision utilisateur V6 equilibree : 6 classes',
  matriceBalanced.consumersAccuracy()
);

// Cartes des changements.

Map.addLayer(
  nouveauxUrbains,
  {palette: ['00FF00']},
  'V6 equilibree - nouveaux pixels urbains',
  false
);

Map.addLayer(
  urbainsRetires,
  {palette: ['FF8800']},
  'V6 equilibree - pixels urbains retires',
  false
);

// ============================================================
// 29. CONTROLE SPATIAL DES CONVERSIONS V6
// ============================================================

// Sol nu devenu urbain.
var solNuVersUrbain = classifiedTemoin.eq(4)
  .and(classifiedBalanced.eq(3))
  .selfMask();

// Eau devenue urbaine.
var eauVersUrbain = classifiedTemoin.eq(1)
  .and(classifiedBalanced.eq(3))
  .selfMask();

// Zone humide devenue urbaine.
var humideVersUrbain = classifiedTemoin.eq(2)
  .and(classifiedBalanced.eq(3))
  .selfMask();

// Culture ou vegetation basse devenue urbaine.
var culturesVersUrbain = classifiedTemoin.eq(6)
  .and(classifiedBalanced.eq(3))
  .selfMask();

Map.addLayer(
  solNuVersUrbain,
  {palette: ['FF0000']},
  'CONTROLE - Sol nu vers urbain',
  false
);

Map.addLayer(
  eauVersUrbain,
  {palette: ['00FFFF']},
  'CONTROLE - Eau vers urbain',
  false
);

Map.addLayer(
  humideVersUrbain,
  {palette: ['FF00FF']},
  'CONTROLE - Zone humide vers urbain',
  false
);

Map.addLayer(
  culturesVersUrbain,
  {palette: ['FFFF00']},
  'CONTROLE - Cultures vers urbain',
  false
);

print(
  'Sol nu vers urbain km2',
  surfaceMasqueKm2(solNuVersUrbain)
);

print(
  'Eau vers urbain km2',
  surfaceMasqueKm2(eauVersUrbain)
);

print(
  'Zone humide vers urbain km2',
  surfaceMasqueKm2(humideVersUrbain)
);

print(
  'Cultures vers urbain km2',
  surfaceMasqueKm2(culturesVersUrbain)
);

