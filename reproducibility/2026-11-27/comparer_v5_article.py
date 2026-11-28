"""Aligne le nouvel essai sur la grille V5 observee et compare sur le domaine de l'article."""
import argparse
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--candidate', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    if out == root or root in out.parents or out in root.parents:
        raise ValueError('Dossier de sortie distinct de la source requis')
    out.mkdir(exist_ok=False)
    import arcpy
    import numpy as np
    arcpy.ResetEnvironments()
    arcpy.SetLogHistory(False)
    arcpy.env.overwriteOutput = False
    if arcpy.CheckExtension('Spatial') != 'Available':
        raise RuntimeError('Spatial Analyst requis')
    arcpy.CheckOutExtension('Spatial')
    try:
        rdir = root/'Rasters'
        aligned_ref = rdir/'OCS_GA_2026_V5_alignee_30m.tif'
        aligned = out/'FAIR_V5_20261127_01_alignee.tif'
        with arcpy.EnvManager(snapRaster=str(aligned_ref), extent=str(aligned_ref),
                              cellSize=30, outputCoordinateSystem=arcpy.SpatialReference(32630),
                              workspace=str(out), scratchWorkspace=str(out), mask=None,
                              parallelProcessingFactor='0'):
            arcpy.management.ProjectRaster(str(args.candidate.resolve()), str(aligned),
                                           arcpy.SpatialReference(32630), 'NEAREST', 30)
        ref = arcpy.Raster(str(rdir/'Urbain_GA_2020_commun_30m.tif'))

        def load(path):
            r = arcpy.Raster(str(path))
            assert r.spatialReference.factoryCode == 32630
            assert abs(r.meanCellWidth-30) < 1e-7 and abs(r.meanCellHeight-30) < 1e-7
            col = (r.extent.XMin-ref.extent.XMin)/30
            row = (ref.extent.YMax-r.extent.YMax)/30
            assert abs(col-round(col)) < 1e-6 and abs(row-round(row)) < 1e-6
            col, row = int(round(col)), int(round(row))
            a = arcpy.RasterToNumPyArray(r).astype(np.int32)
            a[arcpy.RasterToNumPyArray(arcpy.sa.IsNull(r)).astype(bool)] = -9999
            result = np.full((ref.height, ref.width), -9999, dtype=np.int32)
            x0, y0 = max(0, col), max(0, row)
            x1, y1 = min(ref.width, col+r.width), min(ref.height, row+r.height)
            result[y0:y1,x0:x1] = a[y0-row:y1-row,x0-col:x1-col]
            return result

        mask = load(rdir/'Masque_commun_GA_2000_2020_2026_30m.tif') == 1
        u20 = load(rdir/'Urbain_GA_2020_commun_30m.tif')
        u26 = load(rdir/'Urbain_GA_2026_V5_commun_30m.tif')
        c00 = load(rdir/'OCS_GA_2000_30m_UTM.tif')
        old = load(aligned_ref)
        new = load(aligned)
        domain = mask & np.isin(c00, range(1,7)) & np.isin(u20,[0,1]) & np.isin(u26,[0,1])
        common = domain & np.isin(old, range(1,7)) & np.isin(new, range(1,7))
        result = dict(scope='Nouvel essai aligne NEAREST sur grille observee; domaine final de l article conserve',
                      candidate=str(args.candidate.resolve()), aligned_candidate=str(aligned),
                      domain_pixels=int(domain.sum()), common_pixels=int(common.sum()),
                      missing_candidate_on_domain=int((domain & ~np.isin(new,range(1,7))).sum()),
                      old_vs_article_binary_differences=int(((old[common]==3)!=(u26[common]==1)).sum()),
                      different_multiclass_pixels=int((old[common]!=new[common]).sum()),
                      different_urban_status_pixels=int(((new[common]==3)!=(u26[common]==1)).sum()),
                      article_urban_pixels=int((domain & (u26==1)).sum()),
                      candidate_urban_pixels=int((domain & (new==3)).sum()),
                      urban_gains_vs_article_pixels=int((common & (new==3) & (u26==0)).sum()),
                      urban_losses_vs_article_pixels=int((common & (new!=3) & (u26==1)).sum()),
                      candidate_apparent_loss_from_2020_pixels=int((common & (u20==1) & (new!=3)).sum()))
        (out/'rapport.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(result,ensure_ascii=False))
    finally:
        arcpy.CheckInExtension('Spatial')


if __name__ == '__main__':
    main()
