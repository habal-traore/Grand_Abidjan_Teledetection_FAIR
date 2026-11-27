"""Controle les empreintes et statuts des preuves archivees, sans ArcGIS ni GEE."""
import hashlib
import json
from pathlib import Path


def verify(root):
    root = Path(root).resolve()
    failures = []
    manifest = json.loads((root/'MANIFEST_SHA256.json').read_text(encoding='utf-8'))
    for item in manifest:
        path = (root/item['path']).resolve()
        if root not in path.parents:
            failures.append('Chemin hors archive: '+item['path'])
        elif not path.is_file():
            failures.append('Absent: '+item['path'])
        elif hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
            failures.append('Empreinte differente: '+item['path'])
    def read(path):
        return json.loads((root/path).read_text(encoding='utf-8'))
    stable = read('stabilisation/rapport.json')
    if stable['status'] != 'verified' or len(stable['runs']) != 12 or len(stable['paired_comparisons']) != 6 or any(
            not x['verified'] or not x['candidate_order_invariant'] or not x['persisted_grid_nodata_values_verified'] for x in stable['runs']):
        failures.append('Comparaison stable non verifiee')
    for pair in stable['paired_comparisons']:
        if pair['removed_pixels'] != pair['added_pixels'] or pair['complete_new_in_protections_pixels'] or (pair['year']==2030 and pair['changed_status_pixels']):
            failures.append('Effet de protection stable incoherent')
    for seed in stable['seeds']:
        effect = read('stabilisation/impact_seed_'+str(seed)+'.json')
        if effect['status'] != 'verified' or effect['territories']['feature_count'] != 23:
            failures.append('Impact stable territorial non verifie')
        if hashlib.sha256((root/('stabilisation/territoires_seed_'+str(seed)+'.csv')).read_bytes()).hexdigest() != effect['territorial_csv_sha256']:
            failures.append('CSV stable territorial different du rapport')
        for result in effect['results']:
            pair = next(x for x in stable['paired_comparisons'] if x['seed']==seed and x['year']==result['year'])
            if not result['verification_passed'] or pair['removed_pixels'] != result['removed_from_historical_pixels']:
                failures.append('Bilans stables non concordants')
            rows = [x for x in effect['territorial_rows'] if x['Annee']==result['year']]
            if len(rows)!=24 or sum(x['Delta_pixels'] for x in rows) or sum(x['Pixels_retires'] for x in rows)!=pair['removed_pixels'] or sum(x['Pixels_ajoutes'] for x in rows)!=pair['added_pixels']:
                failures.append('Sommes territoriales stables incoherentes')
    transitions = read('stabilisation/transitions_rasterio_rapport.json')
    if transitions['status']!='verified' or transitions['domain_pixels']!=4262454 or any(
            not x['net_count_identity_verified'] or not x['domain_verified'] for x in transitions['results']):
        failures.append('Transitions independantes non verifiees')
    tests = read('stabilisation/tests_executed.json')
    if not tests['passed'] or any(x['returncode'] for x in tests['runs']):
        failures.append('Tests logiciels non passes')
    corrected = read('correction_markov/correction_rapport.json')
    impact = read('correction_markov/impact_rapport.json')
    protocol = read('correction_markov/markov_b_correction_protocole_01.json')
    historical = read('variantes/markov_b_rapport.json')
    if corrected['status'] != 'corrected_variant_verified' or len(corrected['results']) != 3 or any(
            not x['corrected_constraints_passed'] or x['new_urban_in_protection'] or x['lost_initial_urban_pixels'] for x in corrected['results']):
        failures.append('Variante Markov corrigee non verifiee')
    if any(corrected[k] != historical[k] for k in ('projection','parameters','inputs')) or not protocol['projection_parameters_inputs_equal_to_historical']:
        failures.append('Parametres ou projection modifies dans la correction')
    if impact['status'] != 'verified' or impact['territories']['feature_count'] != 23 or any(not x['verification_passed'] for x in impact['results']):
        failures.append('Impact de la correction non verifie')
    if not impact['first_horizon_selection_diagnostic']['all_changed_pixels_tied_at_shared_selection_threshold']:
        failures.append('Diagnostic des ex aequo non confirme')
    for result in impact['results']:
        rows = [x for x in impact['territorial_rows'] if x['Annee'] == result['year']]
        if len(rows) != 24 or sum(x['Delta_pixels'] for x in rows) or sum(x['Pixels_retires'] for x in rows) != result['removed_from_historical_pixels'] or sum(x['Pixels_ajoutes'] for x in rows) != result['added_elsewhere_pixels']:
            failures.append('Bilan territorial de correction incoherent')
    if hashlib.sha256((root/'correction_markov/impact_territorial_correction.csv').read_bytes()).hexdigest() != impact['territorial_csv_sha256']:
        failures.append('CSV territorial different du rapport de correction')
    variants = read('variantes/v1_v2_rapport.json')
    markov = read('variantes/markov_b_rapport.json')
    convergence = read('variantes/convergence_rapport.json')
    if variants['status'] != 'passed' or len(variants['results']) != 6 or any(
            not x['passed'] or x['different_valid_pixels'] or x['different_nodata_pixels'] for x in variants['results']):
        failures.append('V1/V2 non reproduites')
    if markov['status'] != 'passed' or len(markov['results']) != 3 or len(markov['alignments']) != 2 or any(
            not x['passed'] or x['different_valid_pixels'] or x['different_nodata_pixels'] for x in markov['results']+markov['alignments']):
        failures.append('Markov B ou alignements non reproduits')
    if not markov['projection']['matches_targets_in_original_allocation_cell']:
        failures.append('Cibles Markov non reliees a la projection')
    if convergence['status'] != 'passed' or not convergence['convergence_raster']['passed'] or not convergence['csv_comparison']['passed']:
        failures.append('Convergence non reproduite')
    provenance = read('variantes/variantes_sources_provenance_01.json')
    if len(provenance['cells']) != 9 or any(not x['original_code_exact_matches'] for x in provenance['cells']):
        failures.append('Cellules des variantes non reliees aux originaux')
    constraints = read('variantes/contraintes_scenarios_audit_01.json')
    if not constraints['protection_union_matches_regenerated_v3'] or constraints['historical_mask_codes'] != [1,2]:
        failures.append('Provenance du masque de protection incoherente')
    for x in constraints['results']:
        if x['new_urban_in_any_protected_polygon_pixels'] != sum(x['new_urban_by_protection_code'].values()):
            failures.append('Comptage des protections incoherent')
    tables = read('variantes/tableaux_prospectifs_verification_02.json')
    if tables['status'] != 'passed_with_rounding_difference' or any(
            not x['passed'] and not (x.get('percentages_match_displayed_rounded_surfaces',False)
                and all(d['field']=='Part_union_pct' for d in x['differences'])) for x in tables['checks']):
        failures.append('Tableaux prospectifs incoherents')
    if read('v3_execution_02/run_report.json')['status'] != 'passed':
        failures.append('V3 non validee')
    osm_source = read('OSM_source_provenance_confirmee.json')
    notice = root/'OSM_README_Geofabrik_original.txt'
    if hashlib.sha256(notice.read_bytes()).hexdigest() != osm_source['readme_sha256'] or not osm_source['source_matches_copied_gpkg']:
        failures.append('Preuve de source OSM incoherente')
    boundary = read('limite_provenance_audit_01.json')
    gee_boundary = read('GEE_AOI_comparaison_limites_01.json')
    shp = next(x for x in gee_boundary['comparisons'] if x['role'] == 'shapefile')
    gpkg = next(x for x in gee_boundary['comparisons'] if x['role'] == 'geopackage')
    if not shp['topological_equals_after_projection'] or shp['symmetric_difference_geodesic_m2'] != 0 or gpkg['topological_equals_after_projection']:
        failures.append('Correspondance des limites GEE incoherente')
    drive = read('comparaison_V5_Drive_reference_locale.json')
    if not drive['same_grid'] or not drive['raster_identity_verified']:
        failures.append('Reference Drive et locale non identiques')
    if not all(x['extracted_file_identical'] for x in boundary['archive']['members']):
        failures.append('Archive shapefile et extraction non identiques')
    for name in ('vecteurs_v3_audit_01.json','osm_decoupage_comparaison_01.json'):
        vectors = read(name)
        if vectors['status'] != 'passed' or not all(c['equal'] for c in vectors['comparisons']):
            failures.append('Vecteurs non identiques: '+name)
    clipping = read('osm_decoupage_verification_01/rapport.json')
    if clipping['status'] != 'completed_not_yet_compared' or any(
            x['sha256'] != x['original_sha256_after'] for x in clipping['sources']):
        failures.append('Sources GeoPackage modifiees ou decoupage non termine')
    chained = read('v3_depuis_masques_01/run_report.json')
    if chained['status'] != 'passed' or len(chained['results']) != 3 or any(
            x['reference_different_pixels'] or not x['reference_nodata_equal'] for x in chained['results']):
        failures.append('V3 depuis masques reconstruits non identique')
    masks = read('masques_verification_01/rapport.json')
    if masks['status'] != 'passed' or len(masks['steps']) != 4 or any(
            not step['passed'] or step['different_valid_pixels'] or step['different_nodata_pixels'] for step in masks['steps']):
        failures.append('Chaine des masques non reproduite')
    potential = read('potentiel_verification_01/rapport.json')
    if potential['status'] != 'passed' or potential['different_valid_pixels'] != 0 or potential['different_nodata_pixels'] != 0:
        failures.append('Potentiel non reproduit')
    raw = read('comparaison_v5_export_01.json')
    raw2 = read('comparaison_v5_export_02.json')
    protocol2 = read('GEE_V5_essai_02_protocole.json')
    if not raw2['same_grid'] or not raw2['raster_identity_verified'] or raw2['different_valid_pixels'] or raw2['different_nodata_pixels']:
        failures.append('Essai V5 02 non identique')
    if raw2['candidate_sha256'] != read('GEE_V5_reference_Drive_provenance.json')['download_sha256'] or not protocol2['byte_identical_to_historical_drive_download']:
        failures.append('Empreinte V5 02 et reference Drive differente')
    if protocol2['historical_scene_list_proven'] or len(protocol2['remaining_products']) != 51 or len(protocol2['excluded_products']) != 2:
        failures.append('Portee de preuve ou scenes de l essai 02 incoherentes')
    article2 = read('comparaison_v5_article_02/rapport.json')
    if article2['different_multiclass_pixels'] or article2['different_urban_status_pixels'] or article2['candidate_urban_pixels'] != 354223:
        failures.append('Essai V5 02 different sur domaine article')
    if not raw['same_grid'] or raw['raster_identity_verified']:
        failures.append('Statut de comparaison V5 inattendu')
    matrix = raw['transition_reference_rows_candidate_columns']
    if sum(map(sum,matrix)) != raw['common_classified_domain_pixels']:
        failures.append('Effectifs de transitions incoherents')
    if sum(matrix[i][j] for i in range(6) for j in range(6) if i != j) != raw['different_classes_in_common_domain']:
        failures.append('Differences de classes incoherentes')
    article = read('comparaison_v5_article_01/rapport.json')
    gains, losses = article['urban_gains_vs_article_pixels'], article['urban_losses_vs_article_pixels']
    if gains-losses != article['candidate_urban_pixels']-article['article_urban_pixels']:
        failures.append('Solde urbain incoherent')
    if gains+losses != article['different_urban_status_pixels']:
        failures.append('Changements urbains incoherents')
    return failures


if __name__ == '__main__':
    errors = verify(Path(__file__).resolve().parent)
    print(json.dumps({'passed': not errors, 'errors': errors}, ensure_ascii=False))
    raise SystemExit(bool(errors))
