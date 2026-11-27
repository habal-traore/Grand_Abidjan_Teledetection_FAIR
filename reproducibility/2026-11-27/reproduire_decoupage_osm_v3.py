"""Rejoue PairwiseClip sur des copies isolees des GeoPackages disponibles."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sqlite3


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--config', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    if root == out or root in out.parents or out in root.parents:
        raise ValueError('Sortie distincte de l arbre source requise')
    out.mkdir(parents=True,exist_ok=False)
    report = dict(status='running',method='PairwiseClip copies GeoPackage; sortie EPSG32630; aucun snap ou tolerance ajoute',sources=[])
    try:
        import arcpy
        arcpy.SetLogHistory(False)
        arcpy.ResetEnvironments()
        arcpy.env.overwriteOutput = False
        arcpy.env.outputCoordinateSystem = arcpy.SpatialReference(32630)
        source = root/'Projet_restructure_2026-11-23/01_sources/Dependances_externes'
        for name in ['ivory-coast.gpkg','Grand_Abidjan.gpkg']:
            f = source/name
            with sqlite3.connect(f.as_uri()+'?mode=ro',uri=True) as db:
                catalogue = db.execute('SELECT table_name,data_type,identifier,description,last_change,srs_id FROM gpkg_contents').fetchall()
            before = sha(f)
            shutil.copyfile(f,out/name)
            if sha(out/name) != before:
                raise ValueError('Copie differente: '+name)
            report['sources'].append(dict(name=name,path=str(f),sha256=before,bytes=f.stat().st_size,
                                          gpkg_contents=catalogue,last_change_is_not_extraction_date=True))
        gdb = out/'work.gdb'
        arcpy.management.CreateFileGDB(str(out),'work.gdb')
        aoi = str(out/'Grand_Abidjan.gpkg'/'main.Grand_Abidjan')
        osm = out/'ivory-coast.gpkg'
        for layer,name in [('main.gis_osm_roads_free','routes'),('main.gis_osm_protected_areas_a_free','protections')]:
            arcpy.analysis.PairwiseClip(str(osm/layer),aoi,str(gdb/name))
        cfg = json.loads(args.config.read_text(encoding='utf-8'))
        field = arcpy.AddFieldDelimiters(str(gdb/'routes'),'fclass')
        values = ','.join("'"+v.replace("'","''")+"'" for v in cfg['parameters']['road_classes'])
        arcpy.management.MakeFeatureLayer(str(gdb/'routes'),'osm_v3_selected',field+' IN ('+values+')')
        arcpy.management.CopyFeatures('osm_v3_selected',str(gdb/'structured_routes'))
        report.update(status='completed_not_yet_compared',arcgis=arcpy.GetInstallInfo(),
                      counts={n:int(arcpy.management.GetCount(str(gdb/n))[0]) for n in ['routes','protections','structured_routes']})
        # Confirmer que les deux sources originales n ont pas change pendant la lecture/copie.
        for item in report['sources']:
            item['original_sha256_after'] = sha(Path(item['path']))
            if item['original_sha256_after'] != item['sha256']:
                raise ValueError('Source originale modifiee pendant le traitement')
    except Exception as exc:
        report.update(status='failed',error=str(exc))
        raise
    finally:
        (out/'rapport.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':report['status'],'counts':report['counts']},ensure_ascii=True))


if __name__ == '__main__':
    main()
