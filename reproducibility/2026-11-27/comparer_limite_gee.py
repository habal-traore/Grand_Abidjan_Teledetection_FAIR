"""Compare une geometrie GEE archivee aux deux limites locales en lecture seule."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--gee-json',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    root,out=args.root.resolve(),args.output.resolve()
    if out.exists() or root in out.parents:
        raise ValueError('Rapport nouveau hors des sources requis')
    import arcpy
    arcpy.SetLogHistory(False)
    data=json.loads(args.gee_json.read_text(encoding='utf-8-sig'))
    if isinstance(data,str):data=json.loads(data)
    g=arcpy.AsShape(data,False)
    projected=g.projectAs(arcpy.SpatialReference(32630))
    report={'asset':'users/traore74/Limite_Grand_Abidjan','observed_feature_count':1,
            'geometry_read_date':'2026-11-27','source_sha256':hashlib.sha256(args.gee_json.read_bytes()).hexdigest(),
            'gee_point_count':g.pointCount,'gee_part_count':g.partCount,
            'comparison_epsg':32630,'comparisons':[],
            'limitations':'Lecture actuelle de la geometrie; ne prouve pas son etat au jour de l export historique ni ses droits'}
    paths=[('shapefile',root/'Limites_GA/drive-download-20261012T152236Z-1-001/Limite_Grand_Abidjan.shp'),
           ('geopackage',root/'Projet_restructure_2026-11-23/01_sources/Dependances_externes/Grand_Abidjan.gpkg'/'main.Grand_Abidjan')]
    for role,path in paths:
        with arcpy.da.SearchCursor(str(path),['SHAPE@']) as rows:shapes=[x[0] for x in rows]
        if len(shapes)!=1:raise ValueError('Limite non unitaire')
        local=shapes[0].projectAs(arcpy.SpatialReference(32630))
        report['comparisons'].append(dict(role=role,path=str(path),local_point_count=shapes[0].pointCount,
            topological_equals_after_projection=projected.equals(local),
            symmetric_difference_geodesic_m2=projected.symmetricDifference(local).getArea('GEODESIC','SQUAREMETERS')))
    with out.open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps(report,ensure_ascii=True))


if __name__=='__main__':main()
