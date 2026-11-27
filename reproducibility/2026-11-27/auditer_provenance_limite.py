"""Compare les deux limites locales et archive les preuves de provenance, sans modification."""
import argparse
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile


def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args = p.parse_args()
    root, out = args.root.resolve(), args.output.resolve()
    if out.exists() or root in out.parents:
        raise ValueError('Rapport nouveau hors des sources requis')
    import arcpy
    arcpy.SetLogHistory(False)
    arcpy.ResetEnvironments()
    shp = root/'Limites_GA/drive-download-20261012T152236Z-1-001/Limite_Grand_Abidjan.shp'
    gpkg = root/'Projet_restructure_2026-11-23/01_sources/Dependances_externes/Grand_Abidjan.gpkg'
    paths = [('shapefile',shp),('geopackage',gpkg/'main.Grand_Abidjan')]
    report = dict(scope='Comparaison geometrique des limites locales; aucune attribution institutionnelle deduite',datasets=[])
    geometries=[]
    for label,path in paths:
        desc = arcpy.Describe(str(path))
        shapes=[]
        fields=[f.name for f in arcpy.ListFields(str(path)) if f.type not in ('Geometry','Blob','Raster')]
        with arcpy.da.SearchCursor(str(path),fields+['SHAPE@']) as rows:
            attributes=[]
            for row in rows:
                shapes.append(row[-1]);attributes.append(dict(zip(fields,row[:-1])))
        if len(shapes)!=1:
            raise ValueError('Limite non unitaire: '+label)
        geom=shapes[0]
        projected=geom.projectAs(arcpy.SpatialReference(32630))
        geometries.append(projected)
        entry=dict(role=label,path=str(path),rows=len(shapes),epsg=desc.spatialReference.factoryCode,
                   crs_wkt=desc.spatialReference.exportToString().split(';')[0],attributes=attributes,
                   point_count=geom.pointCount,part_count=geom.partCount,
                   exact_wkb_sha256=hashlib.sha256(bytes(geom.WKB)).hexdigest(),
                   area_geodesic_km2=geom.getArea('GEODESIC','SQUAREKILOMETERS'))
        try:
            xml=arcpy.metadata.Metadata(str(path)).xml
            entry['metadata_xml_sha256']=hashlib.sha256(xml.encode('utf-8')).hexdigest()
            if xml:
                tree=ET.fromstring(xml)
                entry['descriptions']=[dict(tag=e.tag.split('}')[-1],text=''.join(e.itertext()))
                    for e in tree.iter() if e.tag.split('}')[-1] in ('idAbs','idCredit','useLimit','idPurp')]
                entry['processes']=[dict(attributes=dict(e.attrib),text=e.text) for e in tree.iter() if e.tag.split('}')[-1]=='Process']
        except Exception as exc:
            entry['metadata_obstacle']=str(exc)
        report['datasets'].append(entry)
    a,b=geometries
    report['comparison_epsg']=32630
    report['topological_equals_after_projection']=a.equals(b)
    report['symmetric_difference_geodesic_m2']=a.symmetricDifference(b).getArea('GEODESIC','SQUAREMETERS')
    report['source_files']=[dict(file=str(f),sha256=sha(f),bytes=f.stat().st_size)
                            for f in [gpkg]+sorted(shp.parent.glob('Limite_Grand_Abidjan.*'))]
    archive=shp.parent.with_suffix('.zip')
    with zipfile.ZipFile(archive) as z:
        report['archive']=dict(path=str(archive),sha256=sha(archive),members=[dict(name=i.filename,size=i.file_size,member_timestamp=i.date_time,
            member_sha256=hashlib.sha256(z.read(i)).hexdigest(),extracted_file_identical=(shp.parent/i.filename).is_file() and hashlib.sha256(z.read(i)).hexdigest()==sha(shp.parent/i.filename)) for i in z.infolist()])
    report['institutional_source']=None
    report['redistribution_license']=None
    with out.open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2,default=str);f.write('\n')
    print(json.dumps({k:report[k] for k in ('topological_equals_after_projection','symmetric_difference_geodesic_m2')},ensure_ascii=True))


if __name__ == '__main__':
    main()
