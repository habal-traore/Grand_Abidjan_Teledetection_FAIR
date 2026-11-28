"""Reproduit la formule du potentiel documentee dans les metadonnees ArcGIS."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    root, output = args.root.resolve(), args.output.resolve()
    if root == output or root in output.parents or output in root.parents:
        raise ValueError('Sorties distinctes de l arbre source requises')
    output.mkdir(parents=True, exist_ok=False)
    import arcpy
    import numpy as np
    arcpy.ResetEnvironments()
    arcpy.SetLogHistory(False)
    arcpy.env.overwriteOutput = False
    rd = root/'Rasters'
    reference = rd/'Espaces_potentiels_urbanisation_GA_2026_30m.tif'
    ocs = rd/'OCS_GA_2026_V5_alignee_30m.tif'
    mask = rd/'Masque_commun_GA_V5_30m.tif'
    metadata = Path(str(reference)+'.xml')
    processes = [dict(attributes=dict(e.attrib), text=e.text)
                 for e in ET.parse(metadata).getroot().iter()
                 if e.tag.split('}')[-1] == 'Process']
    report = dict(status='running', formula='Con((masque_V5 == 1) & (OCS_V5 >= 4) & (OCS_V5 <= 6), 1, 0)',
                  historical_processes=processes,
                  inputs=[dict(path=str(f), sha256=sha(f)) for f in (ocs,mask,reference,metadata)],
                  scope='Reconstruction sur grille observee; ne prouve pas les environnements historiques complets')
    if arcpy.CheckExtension('Spatial') != 'Available':
        raise RuntimeError('Spatial Analyst requis')
    arcpy.CheckOutExtension('Spatial')
    try:
        def grid(path):
            r = arcpy.Describe(str(path))
            return dict(width=r.width,height=r.height,epsg=r.spatialReference.factoryCode,
                        xmin=r.extent.XMin,ymin=r.extent.YMin,xmax=r.extent.XMax,
                        ymax=r.extent.YMax,dx=r.meanCellWidth,dy=r.meanCellHeight)
        rg = grid(reference)
        for f in (ocs,mask):
            fg = grid(f)
            if any(abs(fg[k]-rg[k]) > 1e-7 for k in rg):
                raise ValueError('Grille differente: '+str(f))
        destination = output/reference.name
        with arcpy.EnvManager(snapRaster=str(reference),extent=str(reference),cellSize=30,
                              outputCoordinateSystem=arcpy.SpatialReference(32630),
                              workspace=str(output),scratchWorkspace=str(output),mask=None):
            c, m = arcpy.Raster(str(ocs)), arcpy.Raster(str(mask))
            arcpy.sa.Con((m == 1) & (c >= 4) & (c <= 6),1,0).save(str(destination))
        def read(path):
            r = arcpy.Raster(str(path))
            return arcpy.RasterToNumPyArray(r), arcpy.RasterToNumPyArray(arcpy.sa.IsNull(r)).astype(bool)
        a, an = read(reference)
        b, bn = read(destination)
        common = ~(an | bn)
        report.update(reference_grid=rg,output_grid=grid(destination),
                      output=str(destination),output_sha256=sha(destination),
                      different_nodata_pixels=int((an != bn).sum()),
                      different_valid_pixels=int(((a != b) & common).sum()),
                      common_valid_pixels=int(common.sum()),
                      reference_candidate_pixels=int(((a == 1) & ~an).sum()),
                      reproduced_candidate_pixels=int(((b == 1) & ~bn).sum()))
        report['status'] = 'passed' if (report['reference_grid'] == report['output_grid'] and
            report['different_nodata_pixels'] == report['different_valid_pixels'] == 0) else 'failed'
    except Exception as exc:
        report.update(status='failed', error=str(exc))
        raise
    finally:
        (output/'rapport.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        arcpy.CheckInExtension('Spatial')
    print(json.dumps({k:report[k] for k in ('status','different_nodata_pixels','different_valid_pixels',
                                          'reference_candidate_pixels')},ensure_ascii=False))
    if report['status'] != 'passed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
