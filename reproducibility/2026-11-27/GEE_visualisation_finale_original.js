// =====================================================
// VISUALISATION FINALE - VERSION NETTOYÉE
// CLASSIFICATIONS LANDSAT PAN-SHARPENED - BNETD ADAPTÉ
// GRAND ABIDJAN - 2000 / 2020 / 2026
// 6 classes
// 2000 / 2020 / 2026 : classifications manuelles
// 2000 retenue : v3
// Correction par persistance urbaine uniquement pour l'analyse diachronique
// =====================================================


// =====================================================
// 1. IMPORTS - CLASSIFICATIONS FINALES
// =====================================================

var limiteGA = ee.FeatureCollection(
  'users/traore74/Limite_Grand_Abidjan'
);

// Classification 2000 finale retenue : version manuelle v3
var class2000 = ee.Image(
  'users/traore74/classification_2000_BNETD_manual_6_classes_v3'
).clip(limiteGA);

// Classification 2020 finale retenue : version manuelle v2
var class2020 = ee.Image(
  'users/traore74/classification_2020_BNETD_manual_6_classes_v2'
).clip(limiteGA);

// Classification 2026 finale retenue : version manuelle v2
var class2026 = ee.Image(
  'users/traore74/classification_2026_BNETD_manual_6_classes_v2'
).clip(limiteGA);

Map.centerObject(limiteGA, 9);

Map.addLayer(
  limiteGA,
  {color: 'black'},
  'Limite Grand Abidjan',
  false
);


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
  '2B83BA', // 1 Plans, cours et voies d’eau
  '7FCDBB', // 2 Zones marécageuses / terres humides
  'D7191C', // 3 Habitat humain et infrastructures
  'C2A5CF', // 4 Sol nu / autres terres
  '006837', // 5 Végétation arborée / forestière
  'D9EF8B'  // 6 Cultures, jachères et végétation basse
];

var labelEau = '1. Plans, cours et voies d’eau';
var labelZH = '2. Zones marécageuses / terres humides';
var labelUrbain = '3. Habitat humain et infrastructures';
var labelSolNu = '4. Sol nu / autres terres';
var labelVegArboree = '5. Végétation arborée / forestière';
var labelCultures = '6. Cultures, jachères et végétation basse';

var classLabels = ee.Dictionary({
  '1': labelEau,
  '2': labelZH,
  '3': labelUrbain,
  '4': labelSolNu,
  '5': labelVegArboree,
  '6': labelCultures
});

var chartColorsClasses = [
  '2B83BA',
  '7FCDBB',
  'D7191C',
  'C2A5CF',
  '006837',
  'D9EF8B'
];


// =====================================================
// 3. VÉRIFICATIONS DE BASE
// =====================================================

print('Nomenclature BNETD adaptée :');
print('1 = Plans, cours et voies d’eau');
print('2 = Zones marécageuses / terres humides');
print('3 = Habitat humain et infrastructures');
print('4 = Sol nu / autres terres');
print('5 = Végétation arborée / forestière');
print('6 = Cultures, jachères et végétation basse');

print('Classification 2000 utilisée : classification_2000_BNETD_manual_6_classes_v3');
print('Classification 2020 utilisée : classification_2020_BNETD_manual_6_classes_v2');
print('Classification 2026 utilisée : classification_2026_BNETD_manual_6_classes_v2');

print('Bandes class2000 :', class2000.bandNames());
print('Bandes class2020 :', class2020.bandNames());
print('Bandes class2026 :', class2026.bandNames());


// =====================================================
// 4. AFFICHAGE DES CLASSIFICATIONS BRUTES
// =====================================================

Map.addLayer(
  class2000,
  {
    min: 1,
    max: 6,
    palette: palette6
  },
  '2000 - Classification manuelle BNETD - 6 classes v3',
  false
);

Map.addLayer(
  class2020,
  {
    min: 1,
    max: 6,
    palette: palette6
  },
  '2020 - Classification manuelle BNETD - 6 classes v2',
  true
);

Map.addLayer(
  class2026,
  {
    min: 1,
    max: 6,
    palette: palette6
  },
  '2026 - Classification manuelle BNETD - 6 classes brute v2',
  false
);


// =====================================================
// 5. FONCTIONS DE CALCUL DES SURFACES
// =====================================================

var pixelArea = ee.Image.pixelArea().divide(1e6); // km²

function surfaceParClasse(image, annee) {
  var areaImage = pixelArea.addBands(image.rename('class'));

  var stats = areaImage.reduceRegion({
    reducer: ee.Reducer.sum().group({
      groupField: 1,
      groupName: 'class'
    }),
    geometry: limiteGA.geometry(),
    scale: 15,
    maxPixels: 1e13,
    tileScale: 4
  });

  print('Surfaces par classe en km² - ' + annee + ' :', stats);
}

function surfaceUrbaine(image, annee) {
  var urbain = image.eq(3);

  var surface = pixelArea.updateMask(urbain).reduceRegion({
    reducer: ee.Reducer.sum(),
    geometry: limiteGA.geometry(),
    scale: 15,
    maxPixels: 1e13,
    tileScale: 4
  });

  print('Surface urbaine / infrastructures en km² - ' + annee + ' :', surface);
}

function surfaceMasque(mask, label) {
  var surface = pixelArea.updateMask(mask).reduceRegion({
    reducer: ee.Reducer.sum(),
    geometry: limiteGA.geometry(),
    scale: 15,
    maxPixels: 1e13,
    tileScale: 4
  });

  print('Surface ' + label + ' en km² :', surface);
}

function surfaceMaskValue(mask) {
  return pixelArea.updateMask(mask).reduceRegion({
    reducer: ee.Reducer.sum(),
    geometry: limiteGA.geometry(),
    scale: 15,
    maxPixels: 1e13,
    tileScale: 8
  }).get('area');
}

function surfacesParClasseOptimise(image, annee) {
  var areaImage = pixelArea.addBands(image.rename('class'));

  var stats = areaImage.reduceRegion({
    reducer: ee.Reducer.sum().group({
      groupField: 1,
      groupName: 'class'
    }),
    geometry: limiteGA.geometry(),
    scale: 15,
    maxPixels: 1e13,
    tileScale: 8
  });

  var groups = ee.List(stats.get('groups'));

  var features = groups.map(function(item) {
    item = ee.Dictionary(item);

    var classe = ee.Number(item.get('class')).int();
    var classeText = classe.format();
    var surface = ee.Number(item.get('sum'));

    return ee.Feature(null, {
      'annee': annee,
      'classe_code': classe,
      'classe_label': classLabels.get(classeText),
      'surface_km2': surface
    });
  });

  return ee.FeatureCollection(features);
}


// =====================================================
// 6. SURFACES PAR CLASSE - CLASSIFICATIONS BRUTES
// =====================================================

surfaceParClasse(class2000, '2000');
surfaceParClasse(class2020, '2020');
surfaceParClasse(class2026, '2026 brute');


// =====================================================
// 7. SURFACES URBAINES BRUTES
// =====================================================

surfaceUrbaine(class2000, '2000');
surfaceUrbaine(class2020, '2020');
surfaceUrbaine(class2026, '2026 brute');

// =====================================================
// 8. DYNAMIQUE D’URBANISATION - CLASSIFICATIONS BRUTES
// =====================================================

var urbain2000 = class2000.eq(3);
var urbain2020 = class2020.eq(3);
var urbain2026 = class2026.eq(3);

// Nouvel urbain brut entre 2000 et 2020
var newUrban_2000_2020 = urbain2020
  .and(urbain2000.not())
  .selfMask()
  .clip(limiteGA);

// Nouvel urbain brut entre 2020 et 2026
var newUrban_2020_2026_brut = urbain2026
  .and(urbain2020.not())
  .selfMask()
  .clip(limiteGA);

// Nouvel urbain brut entre 2000 et 2026
var newUrban_2000_2026_brut = urbain2026
  .and(urbain2000.not())
  .selfMask()
  .clip(limiteGA);

// Urbain perdu entre 2020 et 2026
var lostUrban_2020_2026 = urbain2020
  .and(urbain2026.not())
  .selfMask()
  .clip(limiteGA);

// Urbain stable entre 2020 et 2026
var stableUrban_2020_2026 = urbain2020
  .and(urbain2026)
  .selfMask()
  .clip(limiteGA);

Map.addLayer(
  newUrban_2000_2020,
  {palette: ['orange']},
  'Nouvel urbain 2000-2020',
  false
);

Map.addLayer(
  newUrban_2020_2026_brut,
  {palette: ['purple']},
  'Nouvel urbain 2020-2026 brut',
  false
);

Map.addLayer(
  newUrban_2000_2026_brut,
  {palette: ['red']},
  'Nouvel urbain 2000-2026 brut',
  false
);

Map.addLayer(
  lostUrban_2020_2026,
  {palette: ['black']},
  'Urbain 2020 devenu non urbain en 2026 - avant correction',
  false
);

Map.addLayer(
  stableUrban_2020_2026,
  {palette: ['darkred']},
  'Urbain stable 2020-2026 - avant correction',
  false
);

surfaceMasque(newUrban_2000_2020, 'nouvel urbain 2000-2020');
surfaceMasque(newUrban_2020_2026_brut, 'nouvel urbain 2020-2026 brut');
surfaceMasque(newUrban_2000_2026_brut, 'nouvel urbain 2000-2026 brut');
surfaceMasque(lostUrban_2020_2026, 'urbain 2020 devenu non urbain en 2026 avant correction');
surfaceMasque(stableUrban_2020_2026, 'urbain stable 2020-2026 avant correction');


// =====================================================
// 9. CORRECTION PAR PERSISTANCE URBAINE
// =====================================================
// Hypothèse méthodologique : un pixel classé urbain en 2020 est considéré
// comme urbain en 2026.
// Cette correction est utilisée uniquement pour l’analyse diachronique
// de l’urbanisation. Elle ne remplace pas la classification brute.

var class2026_corrigee = class2026.where(urbain2020, 3);
var urbain2026_corrige = class2026_corrigee.eq(3);

Map.addLayer(
  class2026_corrigee,
  {
    min: 1,
    max: 6,
    palette: palette6
  },
  '2026 - Classification corrigée par persistance urbaine',
  false
);

surfaceUrbaine(class2026_corrigee, '2026 corrigée par persistance urbaine');


// =====================================================
// 10. DYNAMIQUE D’URBANISATION CORRIGÉE
// =====================================================

var newUrban_2020_2026_corrige = urbain2026_corrige
  .and(urbain2020.not())
  .selfMask()
  .clip(limiteGA);

var newUrban_2000_2026_corrige = urbain2026_corrige
  .and(urbain2000.not())
  .selfMask()
  .clip(limiteGA);

var stableUrban_2020_2026_corrige = urbain2020
  .and(urbain2026_corrige)
  .selfMask()
  .clip(limiteGA);

Map.addLayer(
  newUrban_2020_2026_corrige,
  {palette: ['purple']},
  'Nouvel urbain 2020-2026 corrigé',
  true
);

Map.addLayer(
  newUrban_2000_2026_corrige,
  {palette: ['red']},
  'Nouvel urbain 2000-2026 corrigé',
  false
);

Map.addLayer(
  stableUrban_2020_2026_corrige,
  {palette: ['darkred']},
  'Urbain stable 2020-2026 corrigé',
  false
);

surfaceMasque(newUrban_2020_2026_corrige, 'nouvel urbain 2020-2026 corrigé');
surfaceMasque(newUrban_2000_2026_corrige, 'nouvel urbain 2000-2026 corrigé');
surfaceMasque(stableUrban_2020_2026_corrige, 'urbain stable 2020-2026 corrigé');


// =====================================================
// 11. GRAPHIQUES DE SYNTHÈSE - VERSION OPTIMISÉE
// =====================================================

var surfacesClassesGraph = surfacesParClasseOptimise(class2000, '2000')
  .merge(surfacesParClasseOptimise(class2020, '2020'))
  .merge(surfacesParClasseOptimise(class2026_corrigee, '2026 corrigée'));

print('Tableau graphique - surfaces par classe :', surfacesClassesGraph);

var chartClasses = ui.Chart.feature.groups({
  features: surfacesClassesGraph,
  xProperty: 'annee',
  yProperty: 'surface_km2',
  seriesProperty: 'classe_label'
})
.setChartType('ColumnChart')
.setOptions({
  title: 'Évolution des surfaces par classe d’occupation du sol',
  hAxis: {
    title: 'Année'
  },
  vAxis: {
    title: 'Surface (km²)'
  },
  legend: {
    position: 'right',
    textStyle: {
      fontSize: 11
    }
  },
  colors: chartColorsClasses,
  bar: {
    groupWidth: '75%'
  }
});

print(chartClasses);

var surfacesUrbainesGraph = ee.FeatureCollection([
  ee.Feature(null, {
    'annee': '2000',
    'surface_km2': surfaceMaskValue(class2000.eq(3))
  }),
  ee.Feature(null, {
    'annee': '2020',
    'surface_km2': surfaceMaskValue(class2020.eq(3))
  }),
  ee.Feature(null, {
    'annee': '2026 brute',
    'surface_km2': surfaceMaskValue(class2026.eq(3))
  }),
  ee.Feature(null, {
    'annee': '2026 corrigée',
    'surface_km2': surfaceMaskValue(class2026_corrigee.eq(3))
  })
]);

var chartUrbain = ui.Chart.feature.byFeature({
  features: surfacesUrbainesGraph,
  xProperty: 'annee',
  yProperties: ['surface_km2']
})
.setChartType('ColumnChart')
.setOptions({
  title: 'Évolution de la surface urbaine / infrastructures',
  hAxis: {
    title: 'Année'
  },
  vAxis: {
    title: 'Surface urbaine (km²)'
  },
  legend: {
    position: 'none'
  },
  colors: ['D7191C'],
  bar: {
    groupWidth: '60%'
  }
});

print(chartUrbain);

// =====================================================
// 11.1. GRAPHIQUE : NOUVELLES SURFACES URBANISÉES
// =====================================================

var nouvellesSurfacesUrbainesGraph = ee.FeatureCollection([
  ee.Feature(null, {
    'periode': '2000-2020',
    'surface_km2': surfaceMaskValue(newUrban_2000_2020)
  }),
  ee.Feature(null, {
    'periode': '2020-2026 brute',
    'surface_km2': surfaceMaskValue(newUrban_2020_2026_brut)
  }),
  ee.Feature(null, {
    'periode': '2020-2026 corrigée',
    'surface_km2': surfaceMaskValue(newUrban_2020_2026_corrige)
  }),
  ee.Feature(null, {
    'periode': '2000-2026 brute',
    'surface_km2': surfaceMaskValue(newUrban_2000_2026_brut)
  }),
  ee.Feature(null, {
    'periode': '2000-2026 corrigée',
    'surface_km2': surfaceMaskValue(newUrban_2000_2026_corrige)
  })
]);

var chartNewUrban = ui.Chart.feature.byFeature({
  features: nouvellesSurfacesUrbainesGraph,
  xProperty: 'periode',
  yProperties: ['surface_km2']
})
.setChartType('ColumnChart')
.setOptions({
  title: 'Nouvelles surfaces urbanisées selon les périodes',
  hAxis: {
    title: 'Période',
    slantedText: true,
    slantedTextAngle: 35
  },
  vAxis: {
    title: 'Surface (km²)'
  },
  legend: {
    position: 'none'
  },
  colors: ['D7191C'],
  bar: {
    groupWidth: '60%'
  }
});

print(chartNewUrban);


// =====================================================
// 11.2. GRAPHIQUE : CONTRÔLE MÉTHODOLOGIQUE 2020-2026
// =====================================================

var controle2020_2026Graph = ee.FeatureCollection([
  ee.Feature(null, {
    'categorie': 'Urbain stable',
    'Avant correction': surfaceMaskValue(stableUrban_2020_2026),
    'Après correction': surfaceMaskValue(stableUrban_2020_2026_corrige)
  }),

  ee.Feature(null, {
    'categorie': 'Urbain perdu',
    'Avant correction': surfaceMaskValue(lostUrban_2020_2026),
    'Après correction': 0
  }),

  ee.Feature(null, {
    'categorie': 'Nouvel urbain',
    'Avant correction': surfaceMaskValue(newUrban_2020_2026_brut),
    'Après correction': surfaceMaskValue(newUrban_2020_2026_corrige)
  })
]);

var chartControle = ui.Chart.feature.byFeature({
  features: controle2020_2026Graph,
  xProperty: 'categorie',
  yProperties: ['Avant correction', 'Après correction']
})
.setChartType('ColumnChart')
.setOptions({
  title: 'Contrôle méthodologique de la dynamique urbaine 2020-2026',
  hAxis: {
    title: 'Catégorie de changement'
  },
  vAxis: {
    title: 'Surface (km²)'
  },
  legend: {
    position: 'top'
  },
  colors: ['000000', 'D7191C'],
  bar: {
    groupWidth: '70%'
  }
});

print(chartControle);

print('Tableau - surfaces urbaines :', surfacesUrbainesGraph);
print('Tableau - nouvelles surfaces urbanisées :', nouvellesSurfacesUrbainesGraph);
print('Tableau - contrôle méthodologique 2020-2026 :', controle2020_2026Graph);


// =====================================================
// 12. EXPORTS DES CARTES DE CHANGEMENT VERS DRIVE
// =====================================================
// Les noms d’exports gardent la mention manual et v3 pour éviter
// toute confusion avec les anciens exports ou les essais BNETD_support.

Export.image.toDrive({
  image: newUrban_2000_2020.byte(),
  description: 'Nouvel_urbain_2000_2020_BNETD_manual_v3_final',
  folder: 'GEE_Exports',
  fileNamePrefix: 'nouvel_urbain_2000_2020_BNETD_manual_v3_final',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});

Export.image.toDrive({
  image: newUrban_2020_2026_brut.byte(),
  description: 'Nouvel_urbain_2020_2026_BNETD_manual_v3_brut',
  folder: 'GEE_Exports',
  fileNamePrefix: 'nouvel_urbain_2020_2026_BNETD_manual_v3_brut',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});

Export.image.toDrive({
  image: newUrban_2000_2026_brut.byte(),
  description: 'Nouvel_urbain_2000_2026_BNETD_manual_v3_brut',
  folder: 'GEE_Exports',
  fileNamePrefix: 'nouvel_urbain_2000_2026_BNETD_manual_v3_brut',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});

Export.image.toDrive({
  image: lostUrban_2020_2026.byte(),
  description: 'Urbain_2020_devenu_non_urbain_2026_avant_correction_v3',
  folder: 'GEE_Exports',
  fileNamePrefix: 'urbain_2020_devenu_non_urbain_2026_avant_correction_v3',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});

Export.image.toDrive({
  image: class2026_corrigee.byte(),
  description: 'Classification_2026_corrigee_persistance_urbaine_v3',
  folder: 'GEE_Exports',
  fileNamePrefix: 'classification_2026_corrigee_persistance_urbaine_v3',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});

Export.image.toDrive({
  image: newUrban_2020_2026_corrige.byte(),
  description: 'Nouvel_urbain_2020_2026_BNETD_manual_v3_corrige',
  folder: 'GEE_Exports',
  fileNamePrefix: 'nouvel_urbain_2020_2026_BNETD_manual_v3_corrige',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});

Export.image.toDrive({
  image: newUrban_2000_2026_corrige.byte(),
  description: 'Nouvel_urbain_2000_2026_BNETD_manual_v3_corrige',
  folder: 'GEE_Exports',
  fileNamePrefix: 'nouvel_urbain_2000_2026_BNETD_manual_v3_corrige',
  region: limiteGA.geometry(),
  scale: 15,
  maxPixels: 1e13
});


// =====================================================
// 13. EXPORTS VERS ASSET - OPTIONNEL
// =====================================================
// Ces exports sont volontairement commentés pour éviter les erreurs
// si les assets existent déjà. À décommenter seulement si tu veux
// sauvegarder ces couches de changement en assets.
//
// Export.image.toAsset({
//   image: class2026_corrigee.byte(),
//   description: 'classification_2026_corrigee_persistance_urbaine_v3',
//   assetId: 'users/traore74/classification_2026_corrigee_persistance_urbaine_v3',
//   region: limiteGA.geometry(),
//   scale: 15,
//   maxPixels: 1e13
// });
//
// Export.image.toAsset({
//   image: newUrban_2020_2026_corrige.byte(),
//   description: 'nouvel_urbain_2020_2026_corrige_v3',
//   assetId: 'users/traore74/nouvel_urbain_2020_2026_corrige_v3',
//   region: limiteGA.geometry(),
//   scale: 15,
//   maxPixels: 1e13
// });
//
// Export.image.toAsset({
//   image: newUrban_2000_2026_corrige.byte(),
//   description: 'nouvel_urbain_2000_2026_corrige_v3',
//   assetId: 'users/traore74/nouvel_urbain_2000_2026_corrige_v3',
//   region: limiteGA.geometry(),
//   scale: 15,
//   maxPixels: 1e13
// });