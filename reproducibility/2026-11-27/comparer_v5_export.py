"""Compare un export V5 au TIFF brut, sans reprojection ni modification des rasters."""
import argparse
import hashlib
import json
from pathlib import Path


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reference', type=Path, required=True)
    parser.add_argument('--candidate', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    ref, cand, output = [x.resolve() for x in
                         (args.reference, args.candidate, args.report)]
    if output.exists() or output in (ref, cand):
        raise ValueError('Le rapport doit etre un nouveau fichier distinct')
    import arcpy
    import numpy as np
    arcpy.ResetEnvironments()
    arcpy.SetLogHistory(False)
    if arcpy.CheckExtension('Spatial') != 'Available':
        raise RuntimeError('Spatial Analyst requis pour lire les masques NoData')
    arcpy.CheckOutExtension('Spatial')
    try:
        def grid(path):
            r = arcpy.Describe(str(path))
            return dict(width=r.width, height=r.height,
                        epsg=r.spatialReference.factoryCode,
                        wkt=r.spatialReference.exportToString().split(';')[0],
                        dx=r.meanCellWidth, dy=r.meanCellHeight,
                        xmin=r.extent.XMin, ymin=r.extent.YMin,
                        xmax=r.extent.XMax, ymax=r.extent.YMax)

        rg, cg = grid(ref), grid(cand)
        same = all(rg[k] == cg[k] for k in ('width', 'height', 'epsg'))
        same = same and rg['wkt'] == cg['wkt']
        same = same and all(abs(rg[k]-cg[k]) < 1e-7 for k in
                            ('dx', 'dy', 'xmin', 'ymin', 'xmax', 'ymax'))
        report = dict(reference=str(ref), candidate=str(cand),
                      reference_sha256=sha(ref), candidate_sha256=sha(cand),
                      reference_grid=rg, candidate_grid=cg, same_grid=same,
                      raster_identity_verified=False,
                      comparison_scope='Grille brute, aucun reechantillonnage')
        if same:
            def read(path):
                r = arcpy.Raster(str(path))
                return (arcpy.RasterToNumPyArray(r),
                        arcpy.RasterToNumPyArray(arcpy.sa.IsNull(r)).astype(bool))
            a, an = read(ref)
            b, bn = read(cand)
            common = ~(an | bn)
            report['different_nodata_pixels'] = int(np.count_nonzero(an != bn))
            report['common_valid_pixels'] = int(common.sum())
            report['different_valid_pixels'] = int(np.count_nonzero((a != b) & common))
            ad = ~an & np.isin(a, range(1, 7))
            bd = ~bn & np.isin(b, range(1, 7))
            domain = ad & bd
            report['different_classified_domain_pixels'] = int(np.count_nonzero(ad != bd))
            report['common_classified_domain_pixels'] = int(domain.sum())
            report['different_classes_in_common_domain'] = int(np.count_nonzero((a != b) & domain))
            report['different_urban_status_in_common_domain'] = int(
                np.count_nonzero(((a == 3) != (b == 3)) & domain))
            report['classified_domain_definition'] = 'Pixels non NoData dont le code appartient a 1..6; codes 0 et 255 exclus'
            report['class_order'] = list(range(1, 7))
            report['transition_reference_rows_candidate_columns'] = [
                [int(np.count_nonzero(common & (a == i) & (b == j)))
                 for j in range(1, 7)] for i in range(1, 7)]
            for name, values, null in [('reference', a, an), ('candidate', b, bn)]:
                codes, counts = np.unique(values[~null], return_counts=True)
                report[name+'_class_counts'] = dict(zip(map(str, codes), map(int, counts)))
                report[name+'_urban_pixels'] = int(np.count_nonzero((values == 3) & ~null))
            report['raster_identity_verified'] = (
                report['different_nodata_pixels'] == 0 and
                report['different_valid_pixels'] == 0)
        else:
            report['obstacle'] = 'Grilles differentes: comparaison pixel suspendue, aucune correction implicite'
        output.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
        print(json.dumps({k: report[k] for k in
                          ('same_grid', 'raster_identity_verified')}, ensure_ascii=False))
    finally:
        arcpy.CheckInExtension('Spatial')


if __name__ == '__main__':
    main()
