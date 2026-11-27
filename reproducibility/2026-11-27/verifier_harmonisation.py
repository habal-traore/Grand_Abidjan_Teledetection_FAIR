"""Vérifie trois reprojections locales sur leurs grilles de référence.

Le choix de snapRaster/extent reconstruit explicitement la grille observée ;
il ne prouve pas les environnements exacts de la session historique ArcGIS.
"""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', required=True, type=Path)
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--version', choices=['2000', '2020', '2026_V5', '2026_historique'])
    args = p.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    if out == root or root in out.parents or out in root.parents:
        raise ValueError('Séparer le dossier de sortie de l’arbre source')
    out.mkdir(parents=True, exist_ok=False)
    report = {'status': 'running', 'scope': 'Reconstruction sur les grilles observées',
              'source_root': str(root), 'reprojections': [], 'historical_messages': []}
    try:
        import arcpy
        import numpy as np
        arcpy.ResetEnvironments()
        arcpy.SetLogHistory(False)
        arcpy.env.overwriteOutput = False
        report['arcgis'] = arcpy.GetInstallInfo()
        raster_dir = root / 'Rasters'
        cases = [
            ('2000', 'OCS_Grand_Abidjan_2000_manual_v3.tif', 'OCS_GA_2000_30m_UTM.tif'),
            ('2020', 'OCS_Grand_Abidjan_2020_manual_v2.tif', 'OCS_GA_2020_30m_UTM.tif'),
            ('2026_V5', 'OCS_GA_2026_Landsat_RF_V5_30m.tif', 'OCS_GA_2026_V5_alignee_30m.tif'),
            ('2026_historique', 'OCS_Grand_Abidjan_2026_corrigee_v3.tif', 'OCS_GA_2026_30m_UTM.tif')]
        if args.version:
            cases = [c for c in cases if c[0] == args.version]

        def grid(path):
            r = arcpy.Describe(str(path))
            return {'width': r.width, 'height': r.height,
                    'epsg': r.spatialReference.factoryCode,
                    'cell_width': r.meanCellWidth, 'cell_height': r.meanCellHeight,
                    'xmin': r.extent.XMin, 'ymin': r.extent.YMin,
                    'xmax': r.extent.XMax, 'ymax': r.extent.YMax}

        def read(path):
            # IsNull exige Spatial Analyst : contrôle de licence explicite ci-dessous.
            r = arcpy.Raster(str(path))
            a = arcpy.RasterToNumPyArray(r).astype(np.int32)
            null = arcpy.RasterToNumPyArray(arcpy.sa.IsNull(r)).astype(bool)
            return a, null

        if arcpy.CheckExtension('Spatial') != 'Available':
            raise RuntimeError('Spatial Analyst requis pour le contrôle des masques')
        arcpy.CheckOutExtension('Spatial')
        try:
            for year, source_name, target_name in cases:
                src, ref = raster_dir / source_name, raster_dir / target_name
                metadata = Path(str(ref) + '.xml')
                xml_root = ET.parse(metadata).getroot()
                history = [{'attributes': dict(e.attrib), 'text': e.text}
                           for e in xml_root.iter() if e.tag.split('}')[-1] == 'Process']
                entry = {'version': year, 'source': str(src), 'reference': str(ref),
                         'source_sha256': sha(src), 'reference_sha256': sha(ref),
                         'metadata_sha256': sha(metadata), 'recorded_processes': history,
                         'source_grid': grid(src), 'reference_grid': grid(ref)}
                report['reprojections'].append(entry)
                destination = out / target_name
                with arcpy.EnvManager(snapRaster=str(ref), extent=str(ref),
                        cellSize=30, outputCoordinateSystem=arcpy.SpatialReference(32630),
                        workspace=str(out), scratchWorkspace=str(out), mask=None,
                        parallelProcessingFactor='0'):
                    arcpy.management.ProjectRaster(str(src), str(destination),
                        arcpy.SpatialReference(32630), 'NEAREST', 30)
                # Lire sans extent/mask imposé pour comparer les fichiers entiers.
                a, an = read(destination)
                b, bn = read(ref)
                dg, rg = grid(destination), grid(ref)
                same_grid = all(abs(dg[k]-rg[k]) < 1e-6 for k in dg)
                same_shape = a.shape == b.shape
                entry.update(output=str(destination), output_sha256=sha(destination),
                             output_grid=dg, same_grid=same_grid, same_shape=same_shape)
                if same_shape:
                    both = ~an & ~bn
                    entry['nodata_equal'] = bool(np.array_equal(an, bn))
                    entry['different_valid_pixels'] = int(np.count_nonzero(a[both] != b[both]))
                    entry['compared_valid_pixels'] = int(both.sum())
                    entry['urban_reference_pixels'] = int(((b == 3) & ~bn).sum())
                entry['passed'] = bool(same_grid and same_shape and
                    entry.get('nodata_equal') and entry.get('different_valid_pixels') == 0)
                print(year, 'passed=' + str(entry['passed']), flush=True)
        finally:
            arcpy.CheckInExtension('Spatial')
        history_dir = root / 'Projet_restructure_2026-11-23/90_archives/historique_ArcGIS/GpMessages'
        for path in history_dir.iterdir():
            if not path.is_file():
                continue
            try:
                text = path.read_text(encoding='utf-8')
            except (UnicodeError, OSError):
                continue
            if 'V5_alignee' in text:
                report['historical_messages'].append({'path': str(path),
                    'sha256': sha(path), 'content': text})
        report['status'] = 'passed' if all(e['passed'] for e in report['reprojections']) else 'mismatch'
    except Exception as e:
        report['status'] = 'failed'
        report['error'] = repr(e)
        raise
    finally:
        (out / 'rapport_harmonisation.json').write_text(
            json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    if report['status'] != 'passed':
        raise SystemExit('Différence détectée : lire le rapport')


if __name__ == '__main__':
    main()
