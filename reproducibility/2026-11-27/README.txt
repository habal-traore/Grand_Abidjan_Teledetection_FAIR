NOTE DU 28 NOVEMBRE 2026 : ce texte décrit la livraison privée historique. Les droits et accès actuels sont précisés dans docs/DROITS_ET_LICENCES.md et docs/PUBLICATION_2026-11-28.md, depuis la racine du dépôt. Les copies publiques sont adaptées ; les originaux privés ne sont pas redistribués.

GRAND ABIDJAN — DOSSIER DE REPRODUCTIBILITE DU 27 NOVEMBRE 2026

Dossier local prepare pour revision dans le depot existant. Aucun envoi GitHub.
Les rapports historiques sont conserves: leurs chemins absolus identifient
la machine de validation, pas une condition a reproduire telle quelle.
Les JSON et CSV sont en UTF-8. Les classes suivent les codes 1..6:
eau, zones humides, urbain, sol nu, vegetation arboree, cultures.

STATUT SCIENTIFIQUE
- V3: trois horizons reproduits avec zero difference de pixels.
- Harmonisation: 2000, 2020, V5 2026 et variante historique 2026 reproduites.
- GEE V5: essai 02 a 51 produits identique au raster historique (0 pixel
  different, grille et NoData identiques). Essai 01 a 53 produits conserve
  comme comparaison distincte: 117061 changements de classe (2.73 %).
  Meme grille, meme domaine classe. Sur domaine article: +8.5401 km2 urbains.
- Les autres scripts GEE sont archives, leur reproduction raster non demontree.
- V3 est exploratoire multicritere, croissance imposee 2 %/an; pas un
  modele CA-Markov calibre. Aucun resultat GEE V5 nouveau ne remplace la
  reference utilisee pour la validation de V3.

POINT D ENTREE GEE
Ouvrir GEE_V5_reexecution_sans_export.js dans un script GEE distinct.
La liste impose les 53 produits observes le 27 novembre, sans garantir que
leurs octets futurs ou ceux des assets restent immuables.
FAIR_PREPARE_EXPORT=false par defaut. Les fichiers *_original.js sont des
archives; les autres copies historiques peuvent creer des taches export.
Le fichier sans_export est derive; sa SHA propre figure dans le manifeste.
Assets personnels necessaires: users/traore74/Limite_Grand_Abidjan.
Les autres variantes peuvent necessiter des assets supplementaires; consulter
GEE_manifest.json et les sources. Aucun droit d acces nouveau n est fourni.
Les donnees Landsat utilisees sont TOA, pas Collection 2 Level-2.

EXECUTION LOCALE
Utiliser Python de ArcGIS Pro 3.7.3 sous licence avec Spatial Analyst.
Environnement observe: Python 3.13.13, NumPy 2.3.5, SciPy 1.16.3.
Aucune installation autonome par pip de ArcPy n est proposee.
Pour V3, copier v3_reproductible/config.example.json vers une configuration
locale hors versionnement et renseigner source_root. Conserver les chemins
relatifs des entrees et references, verifier les SHA attendues.
Depuis ce dossier, exemples avec Python ArcGIS Pro:
python v3_reproductible/run_v3.py --config CHEMIN_CONFIG_LOCAL.json --output CHEMIN_NOUVEAU_DOSSIER
python verifier_harmonisation.py --root CHEMIN_Raster_diachronie_GEE --output CHEMIN_NOUVEAU_DOSSIER
python verifier_harmonisation.py --root CHEMIN_Raster_diachronie_GEE --version 2026_historique --output CHEMIN_AUTRE_NOUVEAU_DOSSIER
python comparer_v5_export.py --reference CHEMIN_TIFF_BRUT_HISTORIQUE --candidate CHEMIN_NOUVEL_EXPORT --report CHEMIN_NOUVEAU_RAPPORT.json
python comparer_v5_article.py --root CHEMIN_Raster_diachronie_GEE --candidate CHEMIN_NOUVEL_EXPORT --output CHEMIN_NOUVEAU_DOSSIER
Aucune source ne doit servir de destination. Les dossiers de sortie doivent
etre nouveaux et separes des donnees. Pas besoin du projet ArcGIS CURRENT.

DONNEES NON INCLUSES
Rasters, GDB, APRX et caches sont exclus de ce dossier. Les fichiers requis
et empreintes figurent dans config.example.json et les rapports. L acces
aux TIFF historiques, au potentiel d urbanisation et aux couches OSM locales
reste necessaire. Le potentiel est regenere depuis la V5 alignee et le masque V5 existants; voir potentiel_verification_01/rapport.json. Les masques amont sont maintenant reconstruits et verifies: voir masques_verification_01/rapport.json.
Les empreintes exactes WKB et attributs des vecteurs sont verifiees; elles ne constituent pas une canonicalisation topologique.
Les geometres d apprentissage sont presents dans les sources GEE archivees;
leurs droits de redistribution restent a confirmer avant publication.
Aucune licence ou DOI n est invente. Ce dossier ne declare pas une chaine
FAIR complete ni une reproductibilite integrale acquise.

RAPPORTS A LIRE
BILAN_reproduction_V5_2026-11-27.txt
comparaison_v5_export_01.json et comparaison_v5_article_01/rapport.json
v3_execution_02/run_report.json
harmonisation_verification_01/rapport_harmonisation.json
harmonisation_legacy_01/rapport_harmonisation.json
GEE_V5_diagnostic_01.json et GEE_V5_scenes_01.csv
MANIFEST_SHA256.json: empreintes des fichiers du present dossier, hors manifeste.

AVANT INTEGRATION
Revoir les droits du code et des echantillons, les assets prives et l acces
aux donnees; examiner le README propose et les limites. La comparaison GEE
ne doit pas etre marquee comme reussie a l identique. L evolution historique
des scenes est une piste, pas une cause demontree des differences.

RELANCER LES OUTILS D INVENTAIRE
Depuis n importe quel dossier, fournir une sortie neuve hors des archives:
python audit_gee_local.py --output CHEMIN_NOUVEAU_DOSSIER_AUDIT
python mesurer_polygones_v5.py --output CHEMIN_NOUVEAU_RAPPORT.json
Ces outils ne remplacent plus les rapports archives. Le statut observe de V5
est distingue du fait que l inventaire statique lui-meme n execute pas GEE.

VERIFIER LE DOSSIER SANS DONNEES PRIVEES
python verifier_archive.py
Ce controle verifie les empreintes et la coherence des rapports archives.
Il ne reexecute ni GEE ni les traitements SIG.

REPRODUIRE LE POTENTIEL V3
python verifier_potentiel_v3.py --root CHEMIN_Raster_diachronie_GEE --output CHEMIN_NOUVEAU_DOSSIER
Formule retrouvee dans les metadonnees: classes 4..6 dans le masque V5.
Resultat verifie: zero difference de pixels et de NoData; 3309667 pixels autorises.
Ces pixels ne sont pas tous des candidats finaux V3: les protections et les
autres conditions de V3 sont appliquees ensuite. Le potentiel n est pas une
carte d aptitude calibree; c est un masque binaire d autorisation par classe.

RECONSTRUIRE LES MASQUES ET ENTREES RASTER V3 EN CHAINE
python reconstruire_masques_v3.py --root CHEMIN_Raster_diachronie_GEE --output CHEMIN_NOUVEAU_DOSSIER
Le masque commun utilise les classifications alignees 2000, 2020 et 2026
historique. Le masque V5 est calcule depuis ce masque reconstruit, puis le
binaire urbain et le potentiel sont calcules depuis le masque V5 reconstruit.
Les references sont uniquement lues pour les grilles et les comparaisons.
Quatre sorties verifiees: memes grilles et NoData, zero difference de pixels.
Cela ne constitue pas une regeneration des classifications depuis Landsat.

EXECUTER V3 AVEC LES ENTREES RECONSTRUITES
1. python reconstruire_masques_v3.py --root CHEMIN_Raster_diachronie_GEE --output CHEMIN_NOUVEAU_MASQUES
2. python preparer_config_v3_reconstruite.py --masks-output CHEMIN_NOUVEAU_MASQUES --structured-root CHEMIN_Projet_restructure_2026-11-23 --output CHEMIN_CONFIG_LOCAL.json
3. python v3_reproductible/run_v3.py --config CHEMIN_CONFIG_LOCAL.json --output CHEMIN_NOUVEAU_V3
Utiliser le Python ArcGIS Pro pour les etapes 1 et 3. Le preparateur de
configuration utilise seulement la bibliotheque standard et verifie le
rapport, la correspondance aux references et les empreintes reconstruites.
Les routes et protections restent lues depuis la copie structuree historique.
Trois horizons verifies depuis les nouveaux rasters: zero difference aux
references, NoData identiques. Surfaces: 345.0798, 420.6501, 512.7705 km2.
Rapport: v3_depuis_masques_01/run_report.json. Les rasters ne sont pas inclus.
Cette verification ne remplace pas la provenance Landsat historique, ni
la qualification des donnees OSM ou la calibration scientifique du modele.

PROVENANCE ET RECONSTRUCTION OSM
python auditer_vecteurs_v3.py --root CHEMIN_Raster_diachronie_GEE --work-gdb CHEMIN_WORK_GDB_V3 --config v3_reproductible/config.example.json --output CHEMIN_NOUVEAU_RAPPORT.json
python reproduire_decoupage_osm_v3.py --root CHEMIN_Raster_diachronie_GEE --config v3_reproductible/config.example.json --output CHEMIN_NOUVEAU_DECOUPAGE
python auditer_vecteurs_v3.py --root CHEMIN_Raster_diachronie_GEE --work-gdb CHEMIN_NOUVEAU_DECOUPAGE/work.gdb --config v3_reproductible/config.example.json --output CHEMIN_NOUVEAU_RAPPORT_DECOUPAGE.json
Le decoupage copie ivory-coast.gpkg et Grand_Abidjan.gpkg avant traitement.
Leurs empreintes avant/apres lecture sont verifiees. Les sources sont dans
Projet_restructure_2026-11-23/01_sources/Dependances_externes. Les GeoPackages
ne sont pas fournis par GitHub. Le script utilise ArcGIS Pro sous licence.
Resultat: 60423 routes, 2 protections, 44340 routes apres filtre de 12 fclass.
Geometries/attributs identiques aux couches historiques: voir OSM_PROVENANCE.json.
Les OID et l ordre des lignes sont exclus; les doublons sont conserves.
Un changement de representation WKB, orientation ou ordre des sommets peut
modifier les empreintes meme si une geometrie est topologiquement equivalente.
La notice originale retrouvee confirme Geofabrik et des donnees OSM arretees au 2026-11-05T21:23:02Z; voir OSM_source_provenance_confirmee.json.
Ne pas confondre date de decoupage ou modification GPKG avec capture OSM.
Attribution OSM a documenter: OpenStreetMap contributors; la source officielle
indique la licence ODbL: https://www.openstreetmap.org/copyright
La provenance et les droits de la limite Grand Abidjan restent a documenter.

PRECISIONS DE PROVENANCE DU 27 NOVEMBRE
Notice jointe au GeoPackage original: OSM_README_Geofabrik_original.txt.
Son empreinte et celle du GeoPackage original relient cette notice a la copie
utilisee pour reproduire les decoupages. L URL latest de la notice est mutable
et ne suffit pas a retelecharger la meme edition a l avenir. Conserver les
SHA et le millesime; aucune URL historique exacte verifiee n est inventee.

Les deux limites locales ne sont pas interchangeables: le shapefile WGS84
et la limite du GeoPackage Web Mercator ont une difference symetrique
geodesique d environ 0.403609 km2 apres projection commune EPSG32630.
Le decoupage OSM verifie utilise le GeoPackage. La geometrie de l asset GEE
users/traore74/Limite_Grand_Abidjan a ete lue le 27 novembre: identite
topologique avec le shapefile, difference de 0.403609 km2 avec le GeoPackage.
Ce constat ne prouve pas l etat historique de l asset. Voir
GEE_AOI_comparaison_limites_01.json. Les coordonnees lues restent locales.
Les 6 membres extraits du ZIP de limite sont identiques a ceux de l archive.
Ces dates ZIP ne prouvent pas la creation ou publication de la limite.
Auteur, source institutionnelle et licence de la limite restent non etablis.
L attribut surf_ha est conserve, mais son unite/calcul ne sont pas verifies.
Voir PROVENANCE_LIMITES.json et limite_provenance_audit_01.json.
python auditer_provenance_limite.py --root CHEMIN_Raster_diachronie_GEE --output CHEMIN_NOUVEAU_RAPPORT.json

RESULTAT COMPLEMENTAIRE: ESSAI 02
Les 51 produits du protocole GEE_V5_essai_02_protocole.json reproduisent
le raster brut historique avec zero difference de valeurs et de NoData.
Le TIFF est aussi identique par SHA256 au telechargement historique Drive.
Apres alignement sur le masque de l article: zero difference multiclasses
et urbaine; 354223 pixels urbains, soit 318.8007 km2 (pixels de 900 m2).
Les deux produits exclus ont une date de traitement du 10 novembre,
posterieure aux traces du raster du 6 novembre. Ce retrait suffit dans
les conditions actuelles; il ne prouve ni la liste historique exacte ni
la revision du script producteur. L essai 01 reste archive sans correction.
Le script GEE_V5_essai_02_sans_produits_posterieurs.js est celui execute:
son ajout final prepare un export prive supplementaire a valider dans GEE.
Pour une simple inspection, ne pas executer son bloc final Export.image.
Les scripts originaux sauvegardes et les rasters de reference restent intacts.
Validation actuelle: 366/499 (73.35 %), kappa 0.6300; classe urbaine
validee sur seulement 14 pixels. Identite de calcul et qualite thematique
sont deux questions distinctes.
Voir comparaison_v5_export_02.json, comparaison_v5_article_02/rapport.json
et V5_essai_02_et_limites_bilan.txt.

VARIANTES PROSPECTIVES: voir variantes/README.txt et le bilan.
V1/V2, Markov B et convergence reproduits; anomalie de contrainte Markov
B documentee (identifiant 2 non exclu). Aucun remplacement des references.

CORRECTION MARKOV DISTINCTE: voir correction_markov/README.txt.
Les deux polygones sont exclus; quantites conservees. Effets des ex aequo
mesures et documentes. Aucun remplacement des references historiques.
LIVRAISON FINALE: consulter docs/DEPOT_FINAL_2026-11-27.md a la racine du
depot et le dossier stabilisation/ pour la comparaison controlee terminee.
Les bilans intermediaires ci-dessous sont conserves pour la tracabilite;
leurs propositions de suite ne decrivent pas toujours l etat final.

