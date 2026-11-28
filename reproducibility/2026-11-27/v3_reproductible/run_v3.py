"""Extraction V3, notebook (3), cellules 3 et 4 (indices à partir de zéro).

Exécuter avec Python ArcGIS Pro. Les sources restent inchangées.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path,
                        help='Nouveau dossier, obligatoirement inexistant')
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding='utf-8'))
    root = Path(config['source_root']).resolve()
    output = args.output.resolve()
    if output == root or root in output.parents or output in root.parents:
        raise ValueError('La sortie doit être séparée de l’arbre des sources.')
    if output.exists():
        raise FileExistsError(output)

    import arcpy
    import numpy as np
    import scipy
    from scipy.ndimage import distance_transform_edt

    # Copie intégrale des entrées GDB dans un espace isolé avant les traitements.
    output.mkdir(parents=True, exist_ok=False)
    report = {'status': 'running', 'config': config, 'python': sys.version,
              'arcgis': arcpy.GetInstallInfo(), 'numpy': np.__version__,
              'scipy': scipy.__version__, 'inputs': {}, 'results': []}
    report_path = output / 'run_report.json'
    try:
        arcpy.SetLogHistory(False)
        arcpy.ResetEnvironments()
        arcpy.env.overwriteOutput = False
        work_gdb = str(output / 'work.gdb')
        arcpy.management.CreateFileGDB(str(output), 'work.gdb')
        paths = {}
        for key, relative in config['inputs'].items():
            source = root / relative
            if not arcpy.Exists(str(source)):
                raise FileNotFoundError(source)
            target = str(Path(work_gdb) / key)
            if key in ('routes', 'protections'):
                arcpy.management.CopyFeatures(str(source), target)
                report['inputs'][key] = {'source': str(source),
                    'rows': int(arcpy.management.GetCount(target)[0])}
            else:
                report['inputs'][key] = {'source': str(source), 'sha256': sha256(source)}
                expected = config['input_sha256'][key]
                if report['inputs'][key]['sha256'].lower() != expected.lower():
                    raise ValueError('Empreinte d’entrée différente : ' + key)
                arcpy.management.CopyRaster(str(source), target)
            paths[key] = target

        ref = arcpy.Describe(paths['urban'])
        p = config['parameters']
        resolution = p['resolution_m']
        if ref.spatialReference.factoryCode != p['epsg']:
            raise ValueError('Projection de référence incompatible')
        if max(abs(ref.meanCellWidth-resolution), abs(ref.meanCellHeight-resolution)) > .001:
            raise ValueError('Résolution de référence incompatible')

        def grid(path):
            d = arcpy.Describe(str(path))
            return (d.width, d.height, d.spatialReference.factoryCode,
                    d.meanCellWidth, d.meanCellHeight,
                    d.extent.XMin, d.extent.YMin, d.extent.XMax, d.extent.YMax)

        def check_grid(path):
            a, b = grid(paths['urban']), grid(path)
            if a[:3] != b[:3] or any(abs(x-y) > .001 for x, y in zip(a[3:], b[3:])):
                raise ValueError('Grille incompatible : ' + str(path))

        def read(path):
            # Conversion flottante avant substitution NoData, compatible avec uint8.
            raster = arcpy.Raster(str(path))
            array = arcpy.RasterToNumPyArray(raster).astype(np.float64)
            # noDataValue peut renvoyer None pour un raster GDB pourtant masqué.
            nulls = arcpy.RasterToNumPyArray(arcpy.sa.IsNull(raster)).astype(bool)
            array[nulls] = -9999
            return array

        check_grid(paths['potential'])
        if arcpy.CheckExtension('Spatial') != 'Available':
            raise RuntimeError('Extension Spatial Analyst indisponible')
        arcpy.CheckOutExtension('Spatial')
        try:
            # Réinitialiser les paramètres de session avant de fixer la grille.
            arcpy.ResetEnvironments()
            with arcpy.EnvManager(workspace=work_gdb, scratchWorkspace=work_gdb,
                    overwriteOutput=False, snapRaster=paths['urban'],
                    cellSize=resolution, extent=paths['urban'],
                    outputCoordinateSystem=arcpy.SpatialReference(p['epsg']),
                    parallelProcessingFactor='0'):
                field = arcpy.AddFieldDelimiters(paths['routes'], 'fclass')
                values = ', '.join("'" + x.replace("'", "''") + "'" for x in p['road_classes'])
                arcpy.management.MakeFeatureLayer(paths['routes'], 'v3_routes',
                                                 f'{field} IN ({values})')
                selected = str(Path(work_gdb) / 'structured_routes')
                arcpy.management.CopyFeatures('v3_routes', selected)
                count = int(arcpy.management.GetCount(selected)[0])
                report['selected_routes'] = count
                if not count:
                    raise ValueError('Aucune route sélectionnée')
                distance = arcpy.sa.EucDistance(selected, cell_size=resolution)
                distance_path = str(Path(work_gdb) / 'road_distance')
                arcpy.sa.Con(~arcpy.sa.IsNull(arcpy.sa.Raster(paths['urban'])), distance).save(distance_path)
                protection_path = str(Path(work_gdb) / 'protected_mask')
                arcpy.conversion.PolygonToRaster(paths['protections'],
                    arcpy.Describe(paths['protections']).OIDFieldName,
                    protection_path, 'MAXIMUM_AREA', 'NONE', resolution)
                check_grid(distance_path)
                check_grid(protection_path)
                urban, potential = read(paths['urban']), read(paths['potential'])
                roads, protection = read(distance_path), read(protection_path)
                if not set(np.unique(urban)).issubset({0, 1, -9999}):
                    raise ValueError('Codage urbain incompatible')
                valid = urban != -9999
                current = (urban == 1) & valid
                candidates = ((potential == 1) & valid & ~current &
                              (protection == -9999) & (roads != -9999) & np.isfinite(roads))
                if not candidates.any():
                    raise ValueError('Aucun candidat')
                previous_year = p['initial_year']
                previous_count = int(current.sum())
                report['initial_pixels'] = previous_count
                for year in p['years']:
                    target_count = int(round(previous_count * (1+p['annual_rate']) ** (year-previous_year)))
                    requested = max(0, target_count-previous_count)
                    indices = np.flatnonzero(candidates & ~current)
                    n = min(requested, indices.size)
                    if n:
                        distances = distance_transform_edt(~current, sampling=(resolution, resolution))
                        score = (p['urban_weight'] * np.exp(-distances/p['urban_distance_m']) +
                                 p['road_weight'] * np.exp(-np.maximum(roads, 0)/p['road_distance_m']))
                        scores = score.ravel()[indices]
                        # Conserver l’algorithme historique ; aucun nouveau départage.
                        chosen = indices[np.argpartition(scores, -n)[-n:]]
                        current.ravel()[chosen] = True
                    name = f'Simulation_Urbain_GA_{year}_V3.tif'
                    destination = output / name
                    array = np.where(valid, current.astype(np.uint8), 255).astype(np.uint8)
                    raster = arcpy.NumPyArrayToRaster(array,
                        arcpy.Point(ref.extent.XMin, ref.extent.YMin), resolution, resolution, 255)
                    raster.save(str(destination))
                    arcpy.management.DefineProjection(str(destination), arcpy.SpatialReference(p['epsg']))
                    reference = root / config['reference_directory'] / name
                    check_grid(reference)
                    expected = read(reference)
                    equal_mask = np.array_equal(expected != -9999, valid)
                    differences = int(np.count_nonzero(expected[valid] != array[valid]))
                    previous_count = int(current.sum())
                    report['results'].append({'year': year, 'urban_pixels': previous_count,
                        'area_km2': previous_count*resolution**2/1e6, 'requested': requested,
                        'added': int(n), 'reference_nodata_equal': equal_mask,
                        'reference_different_pixels': differences, 'sha256': sha256(destination)})
                    previous_year = year
            report['status'] = ('passed' if all(x['reference_nodata_equal'] and
                x['reference_different_pixels'] == 0 for x in report['results']) else 'mismatch')
        finally:
            arcpy.CheckInExtension('Spatial')
    except Exception as error:
        report['status'] = 'failed'
        report['error'] = repr(error)
        raise
    finally:
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    if report['status'] != 'passed':
        raise SystemExit('Comparaison différente : consulter run_report.json')


if __name__ == '__main__':
    main()
