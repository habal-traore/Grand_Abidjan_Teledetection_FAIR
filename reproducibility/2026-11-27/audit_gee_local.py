"""Inventaire statique des copies GEE. Ne charge et n'exécute aucun code GEE."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import struct
from collections import Counter


SOURCES = [
    ('2000', '04_Classification_2000_BNETD_adapted (6 classes)',
     'GEE_2000_corps_original.js', 'GEE_2000_imports_original.js'),
    ('2020', '02_Classification_2020_BNETD_adapted (6 classes)',
     'GEE_2020_corps_original.js', 'GEE_2020_imports_original.js'),
    ('2026_historique', '03_classifcation_2026_BNETD_adapted (6 classes)',
     'GEE_2026_historique_corps_original.js', 'GEE_2026_historique_imports_original.js'),
    ('2026_V5', '03_classification_2026_Landsat_RF_V5',
     'GEE_V5_original.js', None),
    ('2026_V6', '03_classification_2026_BNETD_V6_OSM',
     'GEE_V6_corps_original.js', 'GEE_V6_imports_original.js'),
    ('visualisation_finale', '06_visualisation_finale_BNETD_adapted (6 classes)_Final',
     'GEE_visualisation_finale_original.js', None),
    ('2026_V5_New', '03_classifcation_2026_BNETD_adapted (6 classes) (New)',
     'GEE_V5_New_corps_original.js', 'GEE_V5_New_imports_original.js'),
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def imports_summary(text):
    """Décoder seulement les tableaux numériques JSON des MultiPolygon."""
    names = re.findall(r'(?:\bvar\s+|\n\s*)(\w+)\s*=\s*\n', text)
    matches = list(re.finditer(r'ee\.Geometry\.MultiPolygon\s*\(', text))
    if len(names) != len(matches):
        raise ValueError('Association des noms et géométries ambiguë')
    summary = []
    for name, match in zip(names, matches):
        start = text.index('[', match.end())
        depth = 0
        for end in range(start, len(text)):
            if text[end] == '[':
                depth += 1
            elif text[end] == ']':
                depth -= 1
                if depth == 0:
                    break
        coordinates = json.loads(text[start:end+1])
        summary.append({'name': name, 'geometry': 'MultiPolygon',
                        'polygon_components': len(coordinates),
                        'coordinate_pairs': sum(len(ring) for poly in coordinates for ring in poly)})
    return summary


def dbf_summary(path):
    """Lire l'en-tête et les références de classe sans outil SIG ni écriture."""
    with path.open('rb') as f:
        header = f.read(32)
        count, header_size, record_size = struct.unpack_from('<IHH', header, 4)
        fields = []
        offset = 1
        while f.tell() < header_size:
            descriptor = f.read(32)
            if not descriptor or descriptor[0] == 13:
                break
            name = descriptor[:11].split(b'\0')[0].decode('ascii')
            length = descriptor[16]
            fields.append((name, offset, length))
            offset += length
        f.seek(header_size)
        classes = Counter()
        deleted = 0
        for _ in range(count):
            row = f.read(record_size)
            if len(row) != record_size:
                raise ValueError('DBF incomplet')
            if row[0:1] == b'*':
                deleted += 1
                continue
            for name, offset, length in fields:
                if name.upper() == 'CLASSE_REF':
                    classes[row[offset:offset+length].decode('ascii').strip()] += 1
    return {'path': str(path), 'sha256': digest(path), 'header_records': count,
            'deleted_records': deleted, 'fields': [x[0] for x in fields],
            'CLASSE_REF_counts': dict(sorted(classes.items()))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-root', type=Path)
    parser.add_argument('--output', required=True, type=Path, help='Nouveau dossier distinct des archives')
    args = parser.parse_args()
    workspace = Path(__file__).resolve().parent
    output = args.output.resolve()
    if output == workspace or output in workspace.parents or workspace in output.parents:
        raise ValueError('Separer les sorties des archives')
    output.mkdir(parents=True, exist_ok=False)
    manifest = {'date': '2026-11-27', 'method': 'Copie UI des corps et imports, analyse statique uniquement',
        'repository': 'users/traore74/Image_Landsat_00_20_26_pansharpen_6_classes',
        'remote_revision': None, 'gee_executed_by_this_audit': False, 'sources': []}
    pp = workspace / 'GEE_V5_provenance.json'
    if pp.exists():
        state = json.loads(pp.read_text(encoding='utf-8'))
        manifest['observed_v5_execution'] = {k: state.get(k) for k in
            ('gee_executed', 'raster_identity_tested', 'raster_identity_verified', 'raster_comparison_report')}
    for version, script, body, imports in SOURCES:
        path = workspace / body
        text = path.read_text(encoding='utf-8')
        record = {'version': version, 'gee_script': script,
            'body': {'file': body, 'sha256': digest(path), 'lines': len(text.splitlines())},
            'referenced_assets': sorted(set(re.findall(r"['\"]((?:users|projects)/[^'\"]+)['\"]", text))),
            'collections': sorted(set(re.findall(r"['\"](LANDSAT/[^'\"]+)['\"]", text))),
            'export_prefixes': re.findall(r"fileNamePrefix:\s*['\"]([^'\"]+)['\"]", text),
            'imports': None}
        if imports:
            ipath = workspace / imports
            record['imports'] = {'file': imports, 'sha256': digest(ipath),
                'geometries': imports_summary(ipath.read_text(encoding='utf-8'))}
        elif version == '2026_V5':
            record['imports_status'] = 'Six noms requis dans le corps V5 ; imports non récupérés pour cette version exacte'
        else:
            record['imports_status'] = 'Assets déclarés directement dans le corps ; aucun import géométrique séparé observé'
        if version == '2026_V5_New':
            pp = workspace / 'GEE_V5_provenance.json'
            if pp.exists():
                provenance = json.loads(pp.read_text(encoding='utf-8'))
                record['history_observed_in_ui'] = provenance['history_observed_in_ui']
                record['body_equals_named_V5_ignoring_trailing_whitespace'] = provenance['body_equals_named_V5_ignoring_trailing_whitespace']
                record['candidate_provenance'] = {'file': pp.name, 'sha256': digest(pp)}
        manifest['sources'].append(record)
    if args.source_root:
        root = args.source_root.resolve()
        dbf = root / 'Projet_restructure_2026-11-23/01_sources/Export_V6_GEE/Echantillons_V6_2026_export.dbf'
        manifest['local_osm_dbf'] = dbf_summary(dbf)
    hist = manifest['sources'][2]['imports']['sha256']
    v6 = manifest['sources'][4]['imports']['sha256']
    manifest['V6_imports_identical_to_historical_2026'] = hist == v6
    manifest['local_verifications'] = []
    for relative in ('harmonisation_verification_01/rapport_harmonisation.json',
                     'harmonisation_legacy_01/rapport_harmonisation.json',
                     'comparaison_versions_2026.json', 'GEE_V5_provenance.json',
                     'comparaison_v5_export_01.json', 'comparaison_v5_article_01/rapport.json'):
        report = workspace / relative
        if report.exists():
            manifest['local_verifications'].append({'file': relative,
                'sha256': digest(report), 'result': json.loads(report.read_text(encoding='utf-8'))})
    (output / 'GEE_manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    rows = [
        ('2000', 'classification_2000_BNETD_manual_6_classes-v3',
         'Rasters/OCS_Grand_Abidjan_2000_manual_v3.tif',
         'Correspondance de version présumée ; nom différent ; pixels non comparés'),
        ('2020', 'classification_2020_BNETD_manual_6_classes_v2',
         'Rasters/OCS_Grand_Abidjan_2020_manual_v2.tif',
         'Correspondance de version présumée ; nom différent ; pixels non comparés'),
        ('visualisation_finale', 'classification_2026_corrigee_persistance_urbaine_v3',
         'Rasters/OCS_Grand_Abidjan_2026_corrigee_v3.tif',
         'Code retrouvé : class2026.where(urbain2020,3) ; lien au fichier local à vérifier par pixels'),
        ('2026_V5', 'OCS_GA_2026_Landsat_RF_V5_30m',
         'Rasters/OCS_GA_2026_Landsat_RF_V5_30m.tif',
         'Nom exact concordant ; révision productrice et pixels non vérifiés'),
        ('2026_V5', 'OCS_GA_2026_Landsat_RF_V5_30m',
         'Rasters/OCS_GA_2026_V5_alignee_30m.tif',
         'ProjectRaster NEAREST 30 m EPSG:32630 documenté et reproduit sur grille de référence ; voir rapport harmonisation'),
        ('2026_V6', 'OCS_GA_2026_RF_V6_OSM_30m', '',
         'Aucun GeoTIFF portant ce nom recensé dans le répertoire audité'),
        ('2026_V6', 'OCS_GA_2026_RF_V6_OSM_EQUILIBRE_30m', '',
         'Aucun GeoTIFF portant ce nom recensé dans le répertoire audité'),
    ]
    comparison = workspace / 'comparaison_v5_export_01.json'
    if comparison.exists():
        result = json.loads(comparison.read_text(encoding='utf-8'))
        rows = [tuple(list(row[:3]) + [
            'Essai actuel compare : identite=' + str(result['raster_identity_verified']) +
            ', pixels de classes differentes=' + str(result['different_classes_in_common_domain']) +
            ' ; revision historique non etablie']) if row[0] == '2026_V5' and
            row[2].endswith('OCS_GA_2026_Landsat_RF_V5_30m.tif') else row for row in rows]
    with (output / 'GEE_correspondances.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['version', 'prefixe_export_GEE', 'candidat_local_relatif', 'niveau_preuve'])
        writer.writerows(rows)
    print(json.dumps({'sources': len(manifest['sources']),
        'import_components': {r['version']: sum(x['polygon_components'] for x in r['imports']['geometries'])
                              for r in manifest['sources'] if r['imports']},
        'identical_V6_imports': hist == v6, 'dbf': manifest.get('local_osm_dbf')}, ensure_ascii=False))


if __name__ == '__main__':
    main()
