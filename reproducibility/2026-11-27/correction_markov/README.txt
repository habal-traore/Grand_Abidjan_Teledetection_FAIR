VARIANTE DE COMPARAISON: Markov B, deux polygones proteges

Lire BILAN_correction_Markov_2026-11-27.txt. Aucun remplacement du scenario
historique, de ses references ou des resultats du manuscrit.
Les trois fichiers de sortie gardent le suffixe Markov_CA_B pour permettre
la comparaison avec le runner historique; leur DOSSIER et le champ variant
du rapport identifient la correction. Ne pas les melanger aux references.

Avec le Python ArcGIS Pro 3.7.3, Spatial Analyst, NumPy 2.3.5, SciPy 1.16.3:
python reproduire_markov_b_protections_completes.py --root SOURCE --output NOUVEAU_CORRIGE
python mesurer_impact_correction_markov.py --root SOURCE --historical SORTIES_MARKOV_HISTORIQUE --corrected NOUVEAU_CORRIGE --v3 SORTIES_V3 --output NOUVEL_IMPACT

Les dossiers de sortie doivent etre nouveaux et distincts des sources.
SORTIES_MARKOV_HISTORIQUE provient du runner de ../variantes/.
La seule modification de calcul est protection != NoData au lieu de == 1.
Le diff archive detaille aussi les ajouts de rapport et de verification.
Le champ passed des comparaisons avec les references historiques est false,
ce qui est attendu pour la correction. Les controles de la variante sont
corrected_constraints_passed et le statut corrected_variant_verified.

Resultats: memes quantites, grilles et NoData; base urbaine conservee;
aucune nouvelle allocation dans les deux protections. En 2050, 722 pixels
retires et 722 ajoutes ailleurs. Desaccord avec V3: 133.6509 km2 au lieu
de 133.8381. Les tableaux territoriaux incluent les 23 unites et la partie
hors decoupage, avec conservation des totaux.

Limite majeure: les selections par argpartition ne departagent pas les
scores egaux selon une regle spatiale explicite. En 2030, tous les pixels
qui changent sont au meme score seuil dans les deux scenarios. Les effets
spatiaux incluent donc ce choix parmi les ex aequo et sa propagation.
Une regle stable et une comparaison controlee sont necessaires avant
d isoler un effet pur de la protection ou de reviser le manuscrit.

Les noms territoriaux viennent du decoupage historique. Origine et droits
non etablis par cet essai. Aucun raster ou vecteur ajoute au depot.
