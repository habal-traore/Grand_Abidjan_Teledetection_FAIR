"""Compare les versions 2026 sur le domaine commun, sans modifier les sources."""
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', required=True, type=Path)
    p.add_argument('--report', required=True, type=Path)
    args = p.parse_args()
    if args.report.exists():
        raise FileExistsError(args.report)
    import arcpy
    import numpy as np
    arcpy.ResetEnvironments()
    arcpy.SetLogHistory(False)
    arcpy.env.overwriteOutput = False
    rdir = args.root / 'Rasters'
    ref = arcpy.Raster(str(rdir / 'Urbain_GA_2020_commun_30m.tif'))
    if arcpy.CheckExtension('Spatial') != 'Available':
        raise RuntimeError('Spatial Analyst requis')
    arcpy.CheckOutExtension('Spatial')
    grids = {}
    try:
        def load(name):
            r = arcpy.Raster(str(rdir / name))
            if r.spatialReference.factoryCode != ref.spatialReference.factoryCode:
                raise ValueError('Projection différente : ' + name)
            if abs(r.meanCellWidth-30) > 1e-6 or abs(r.meanCellHeight-30) > 1e-6:
                raise ValueError('Résolution différente : ' + name)
            col = (r.extent.XMin-ref.extent.XMin)/30
            row = (ref.extent.YMax-r.extent.YMax)/30
            if abs(col-round(col)) > 1e-6 or abs(row-round(row)) > 1e-6:
                raise ValueError('Origines non alignées : ' + name)
            col, row = int(round(col)), int(round(row))
            a = arcpy.RasterToNumPyArray(r).astype(np.int32)
            a[arcpy.RasterToNumPyArray(arcpy.sa.IsNull(r)).astype(bool)] = -9999
            result = np.full((ref.height, ref.width), -9999, dtype=np.int32)
            x0, y0 = max(0,col), max(0,row)
            x1, y1 = min(ref.width,col+r.width), min(ref.height,row+r.height)
            result[y0:y1,x0:x1] = a[y0-row:y1-row,x0-col:x1-col]
            grids[name] = {'width': r.width, 'height': r.height,
                          'column_offset': col, 'row_offset': row}
            return result

        mask = load('Masque_commun_GA_2000_2020_2026_30m.tif') == 1
        u20 = load('Urbain_GA_2020_commun_30m.tif')
        u26 = load('Urbain_GA_2026_V5_commun_30m.tif')
        v5 = load('OCS_GA_2026_V5_alignee_30m.tif')
        old = load('OCS_GA_2026_30m_UTM.tif')
        c00 = load('OCS_GA_2000_30m_UTM.tif')
        valid = mask & np.isin(c00, range(1,7)) & np.isin(u20,[0,1]) & np.isin(u26,[0,1])
        both = valid & np.isin(v5,range(1,7))
        historical = valid & np.isin(old,range(1,7))
        common = both & historical
        report = {'scope': 'Comparaisons sur domaine final valide ; translation entière de grille, sans interpolation',
            'source_root': str(args.root), 'grids': grids, 'domain_pixels': int(valid.sum()),
            'domain_km2': int(valid.sum())*.0009,
            'v5_comparable_pixels': int(both.sum()),
            'v5_missing_on_domain': int((valid & ~both).sum()),
            'v5_vs_article_binary_differences': int(np.count_nonzero((v5[both] == 3) != (u26[both] == 1))),
            'article_urban_pixels': int((valid & (u26 == 1)).sum()),
            'article_apparent_loss_pixels_2020_2026': int((valid & (u20 == 1) & (u26 == 0)).sum()),
            'historical_comparable_pixels': int(historical.sum()),
            'historical_urban_pixels': int((historical & (old == 3)).sum()),
            'historical_apparent_loss_pixels_2020_2026': int((historical & (u20 == 1) & (old != 3)).sum()),
            'historical_vs_v5_common_pixels': int(common.sum()),
            'historical_vs_v5_multiclass_differences': int(np.count_nonzero(old[common] != v5[common])),
            'historical_vs_v5_urban_differences': int(np.count_nonzero((old[common] == 3) != (v5[common] == 3)))}
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
        print(json.dumps({k:v for k,v in report.items() if k not in ('grids','source_root')}, ensure_ascii=False))
    finally:
        arcpy.CheckInExtension('Spatial')


if __name__ == '__main__':
    main()
