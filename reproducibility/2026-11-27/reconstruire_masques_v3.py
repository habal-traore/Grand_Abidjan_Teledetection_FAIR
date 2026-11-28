"""Reconstruit les masques historiques puis le potentiel, dans un dossier neuf."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    if root == out or root in out.parents or out in root.parents:
        raise ValueError('Dossier de sortie distinct de l arbre source requis')
    out.mkdir(parents=True, exist_ok=False)
    import arcpy
    import numpy as np
    arcpy.ResetEnvironments()
    arcpy.SetLogHistory(False)
    arcpy.env.overwriteOutput = False
    rd = root/'Rasters'
    names = ['OCS_GA_2000_30m_UTM.tif', 'OCS_GA_2020_30m_UTM.tif',
             'OCS_GA_2026_30m_UTM.tif', 'OCS_GA_2026_V5_alignee_30m.tif']
    report = dict(status='running', scope='Chaine reconstruite depuis les classifications alignees historiques; grilles observees imposees',
                  software=arcpy.GetInstallInfo(), inputs=[dict(path=str(rd/n),sha256=sha(rd/n)) for n in names], steps=[])
    if arcpy.CheckExtension('Spatial') != 'Available':
        raise RuntimeError('Spatial Analyst requis')
    arcpy.CheckOutExtension('Spatial')
    try:
        def grid(path):
            r = arcpy.Describe(str(path))
            return dict(width=r.width,height=r.height,epsg=r.spatialReference.factoryCode,
                        xmin=r.extent.XMin,ymin=r.extent.YMin,xmax=r.extent.XMax,
                        ymax=r.extent.YMax,dx=r.meanCellWidth,dy=r.meanCellHeight)

        def compare(name, formula, dependencies, calculate):
            reference, destination = rd/name, out/name
            metadata = Path(str(reference)+'.xml')
            records = [dict(attributes=dict(e.attrib),text=e.text)
                       for e in ET.parse(metadata).getroot().iter()
                       if e.tag.split('}')[-1] == 'Process']
            entry = dict(name=name,formula=formula,dependencies=dependencies,
                         reference=str(reference),reference_sha256=sha(reference),
                         metadata_sha256=sha(metadata),historical_processes=records)
            report['steps'].append(entry)
            with arcpy.EnvManager(snapRaster=str(reference),extent=str(reference),cellSize=30,
                                  outputCoordinateSystem=arcpy.SpatialReference(32630),
                                  workspace=str(out),scratchWorkspace=str(out),mask=None,
                                  parallelProcessingFactor='0'):
                calculate().save(str(destination))
            def read(path):
                r = arcpy.Raster(str(path))
                return arcpy.RasterToNumPyArray(r), arcpy.RasterToNumPyArray(arcpy.sa.IsNull(r)).astype(bool)
            rg, dg = grid(reference), grid(destination)
            entry.update(reference_grid=rg,output_grid=dg,output=str(destination),output_sha256=sha(destination))
            same = all(abs(rg[k]-dg[k]) < 1e-7 for k in rg)
            entry['same_grid'] = same
            if not same:
                entry['passed'] = False
                raise ValueError('Grille reconstruite differente: '+name)
            a, an = read(reference)
            b, bn = read(destination)
            common = ~(an | bn)
            values, counts = np.unique(b[~bn],return_counts=True)
            entry.update(different_nodata_pixels=int((an != bn).sum()),
                         different_valid_pixels=int(((a != b) & common).sum()),
                         common_valid_pixels=int(common.sum()),
                         output_class_counts=dict(zip(map(str,values),map(int,counts))))
            entry['passed'] = entry['different_nodata_pixels'] == entry['different_valid_pixels'] == 0
            if not entry['passed']:
                raise ValueError('Pixels reconstruits differents: '+name)
            return arcpy.Raster(str(destination))

        c00,c20,c26,v5 = [arcpy.Raster(str(rd/n)) for n in names]
        common = compare('Masque_commun_GA_2000_2020_2026_30m.tif',
            'Con((OCS2000>=1)&(OCS2000<=6)&(OCS2020>=1)&(OCS2020<=6)&(OCS2026historique>=1)&(OCS2026historique<=6),1,0)', names[:3],
            lambda: arcpy.sa.Con((c00>=1)&(c00<=6)&(c20>=1)&(c20<=6)&(c26>=1)&(c26<=6),1,0))
        mask = compare('Masque_commun_GA_V5_30m.tif',
            'Con((masque_commun==1)&(OCS_V5>=1)&(OCS_V5<=6),1); false=NoData',
            ['RECONSTRUIT:Masque_commun_GA_2000_2020_2026_30m.tif',names[3]],
            lambda: arcpy.sa.Con((common==1)&(v5>=1)&(v5<=6),1))
        compare('Urbain_GA_2026_V5_commun_30m.tif',
            'Con(masque_V5==1,Con(OCS_V5==3,1,0)); false=NoData',
            ['RECONSTRUIT:Masque_commun_GA_V5_30m.tif',names[3]],
            lambda: arcpy.sa.Con(mask==1,arcpy.sa.Con(v5==3,1,0)))
        compare('Espaces_potentiels_urbanisation_GA_2026_30m.tif',
            'Con((masque_V5==1)&(OCS_V5>=4)&(OCS_V5<=6),1,0)',
            ['RECONSTRUIT:Masque_commun_GA_V5_30m.tif',names[3]],
            lambda: arcpy.sa.Con((mask==1)&(v5>=4)&(v5<=6),1,0))
        report['status'] = 'passed'
    except Exception as exc:
        report.update(status='failed',error=str(exc))
        raise
    finally:
        (out/'rapport.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        arcpy.CheckInExtension('Spatial')
    print(json.dumps({'status':report['status'],'steps':[{k:s[k] for k in ('name','passed','different_nodata_pixels','different_valid_pixels','output_class_counts')} for s in report['steps']]},ensure_ascii=False))


if __name__ == '__main__':
    main()
