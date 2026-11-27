"""Assemble les copies locales du code et des imports V5 New, sans exécuter GEE."""
import hashlib
import json
from pathlib import Path
from audit_gee_local import imports_summary


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    root = Path(__file__).resolve().parent
    body = root / 'GEE_V5_New_corps_original.js'
    imports = root / 'GEE_V5_New_imports_original.js'
    named = root / 'GEE_V5_original.js'
    normalize = lambda s: '\n'.join(line.rstrip() for line in s.splitlines()).strip()
    body_text = body.read_text(encoding='utf-8')
    equal = normalize(body_text) == normalize(named.read_text(encoding='utf-8'))
    if not equal:
        raise ValueError('Le corps de New diffère de V5 au-delà des blancs de fin de ligne')
    geometries = imports_summary(imports.read_text(encoding='utf-8'))
    required = {'Eau', 'Zones_humides', 'Habitat_humain', 'Sol_nu', 'Vegetation_arboree', 'Cultures'}
    if {x['name'] for x in geometries} != required:
        raise ValueError('Imports incomplets')
    if 'var EXPORT_RESULTS = false;' not in body_text:
        raise ValueError('Etat des exports inattendu')
    output = root / 'GEE_V5_complet_candidat.js'
    with output.open('x', encoding='utf-8', newline='\n') as f:
        f.write('// Copie autonome de consultation : V5 New + ses six imports.\n')
        f.write('// Provenance : GEE_V5_provenance.json. Aucun original GEE modifie.\n')
        f.write('// Candidat a reproduire ; identite avec le raster local non demontree.\n\n')
        f.write(imports.read_text(encoding='utf-8').rstrip() + '\n\n')
        f.write(body_text.rstrip() + '\n')
    provenance = {
        'date_of_collection': '2026-11-27',
        'repository': 'users/traore74/Image_Landsat_00_20_26_pansharpen_6_classes',
        'script': '03_classifcation_2026_BNETD_adapted (6 classes) (New)',
        'history_observed_in_ui': [
            {'displayed_time': 'Nov 5, 15:03', 'description_time': '2026-11-05 14:03:16',
             'description_timezone': 'not specified in accessible tooltip', 'author': 'traore74',
             'message': 'Updated 03_classifcation_2026_BNETD_adapted (6 classes) (New) (added 935 lines, deleted 464 lines).'},
            {'displayed_time': 'Nov 5, 15:01', 'description_time': '2026-11-05 14:01:21',
             'description_timezone': 'not specified in accessible tooltip', 'author': 'traore74',
             'message': 'Renamed /03_classifcation_2026_BNETD_adapted (6 classes) (copy) to 03_classifcation_2026_BNETD_adapted (6 classes) (New).'}],
        'remote_commit_id': None,
        'source_files': [{'file': p.name, 'sha256': sha(p)} for p in (body, imports, named)],
        'body_equals_named_V5_ignoring_trailing_whitespace': equal,
        'imports_equal_V6_byte_for_byte': imports.read_bytes() == (root/'GEE_V6_imports_original.js').read_bytes(),
        'geometries': geometries,
        'assembled_file': {'file': output.name, 'sha256': sha(output)},
        'export_results': False,
        'gee_executed': False,
        'raster_identity_verified': False,
        'next_verification': 'Execution isolee et comparaison au raster brut OCS_GA_2026_Landsat_RF_V5_30m.tif avant alignement'
    }
    with (root/'GEE_V5_provenance.json').open('x', encoding='utf-8') as f:
        json.dump(provenance, f, ensure_ascii=False, indent=2)
    print(json.dumps({'body_equal': equal, 'geometries': len(geometries),
                      'components': sum(g['polygon_components'] for g in geometries),
                      'candidate': output.name}, ensure_ascii=False))


if __name__ == '__main__':
    main()
