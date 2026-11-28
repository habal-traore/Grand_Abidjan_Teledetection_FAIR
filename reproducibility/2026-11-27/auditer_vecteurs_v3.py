"""Empreintes exactes des geometries/attributs OSM, independantes des OID et de l'ordre des lignes."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def digest(records):
    h = hashlib.sha256()
    for value in sorted(records):
        h.update(bytes.fromhex(value))
    return h.hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, required=True)
    p.add_argument('--work-gdb', type=Path, required=True)
    p.add_argument('--config', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    root, output = args.root.resolve(), args.output.resolve()
    if output.exists() or root in output.parents or args.work_gdb.resolve() in output.parents:
        raise ValueError('Sortie nouvelle hors des donnees requise')
    import arcpy
    arcpy.SetLogHistory(False)
    arcpy.ResetEnvironments()
    config = json.loads(args.config.read_text(encoding='utf-8'))
    report = dict(method='SHA256 des WKB ArcPy exacts et attributs JSON tries; multiensemble de SHA de lignes trie, doublons conserves; OID et champs geometriques calcules exclus',
                  limitations=['Pas une equivalence topologique: orientation et ordre des sommets/parties peuvent changer les empreintes',
                               'Depend de la representation WKB produite par ArcPy; environnement documente',
                               'Une identite de copies ne prouve pas la date ni la completude de l extraction OSM'],
                  arcgis=arcpy.GetInstallInfo(), road_classes=config['parameters']['road_classes'], datasets=[], comparisons=[])

    def inspect(path, role, group):
        desc = arcpy.Describe(str(path))
        ignored = {desc.OIDFieldName.lower(), desc.shapeFieldName.lower(),
                   getattr(desc,'lengthFieldName','').lower(), getattr(desc,'areaFieldName','').lower(),
                   'shape_length','shape_area'}
        fields = sorted((f for f in arcpy.ListFields(str(path))
                         if f.name.lower() not in ignored and f.type not in ('Geometry','OID','Blob','Raster')),
                        key=lambda f:f.name.lower())
        names = [f.name for f in fields]
        hashes, geometries, selected = [], [], []
        counts = Counter()
        nulls = 0
        fclass = next((i for i,n in enumerate(names) if n.lower()=='fclass'),None)
        with arcpy.da.SearchCursor(str(path),names+['SHAPE@WKB']) as cursor:
            for row in cursor:
                wkb = bytes(row[-1]) if row[-1] is not None else b''
                nulls += not bool(wkb)
                geometry = hashlib.sha256(wkb).hexdigest()
                attrs = json.dumps(list(row[:-1]),ensure_ascii=False,separators=(',',':'),
                                   allow_nan=False,default=lambda v:v.isoformat() if hasattr(v,'isoformat') else str(v))
                record = hashlib.sha256(wkb+b'\0'+attrs.encode('utf-8')).hexdigest()
                hashes.append(record); geometries.append(geometry)
                if fclass is not None:
                    value = row[fclass]
                    counts[str(value)] += 1
                    if value in report['road_classes']:
                        selected.append(record)
        wkt = desc.spatialReference.exportToString().split(';')[0]
        entry = dict(path=str(path),role=role,group=group,count=len(hashes),null_or_empty_geometries=nulls,
                     shape_type=desc.shapeType,epsg=desc.spatialReference.factoryCode,
                     crs_wkt_sha256=hashlib.sha256(wkt.encode('utf-8')).hexdigest(),
                     schema=[dict(name=f.name,type=f.type,length=f.length) for f in fields],
                     exact_geometry_multiset_sha256=digest(geometries),
                     exact_geometry_attributes_multiset_sha256=digest(hashes),
                     fclass_counts=dict(sorted(counts.items())),selected_road_count=len(selected),
                     selected_road_geometry_attributes_sha256=digest(selected))
        try:
            xml = arcpy.metadata.Metadata(str(path)).xml
            entry['metadata_xml_sha256'] = hashlib.sha256(xml.encode('utf-8')).hexdigest()
            if xml:
                tree = ET.fromstring(xml)
                entry['metadata_processes'] = [dict(attributes=dict(e.attrib),text=e.text)
                    for e in tree.iter() if e.tag.split('}')[-1]=='Process']
                entry['metadata_descriptions'] = [dict(tag=e.tag.split('}')[-1],text=''.join(e.itertext())[:5000])
                    for e in tree.iter() if e.tag.split('}')[-1] in ('idAbs','idCredit','useLimit','idPurp')]
        except Exception as exc:
            entry['metadata_obstacle'] = str(exc)
        report['datasets'].append(entry)
        return entry

    for group,name in [('routes','OSM_GA_Routes'),('protections','OSM_GA_EspacesProteges')]:
        original = inspect(root/'Carte_diachronie/Carte_diachronie.gdb'/name,'original',group)
        structured = inspect(root/'Projet_restructure_2026-11-23/02_donnees_preparees/Geodatabases/Carte_diachronie.gdb'/name,'structured',group)
        work = inspect(args.work_gdb/group,'work_copy',group)
        for candidate in (structured,work):
            same = all(candidate[k]==original[k] for k in ('count','epsg','crs_wkt_sha256','schema',
                       'exact_geometry_multiset_sha256','exact_geometry_attributes_multiset_sha256'))
            report['comparisons'].append(dict(group=group,reference='original',candidate=candidate['role'],equal=same))
        if group=='routes':
            selected = inspect(args.work_gdb/'structured_routes','work_selected',group)
            report['comparisons'].append(dict(group=group,reference='structured filtered by configured fclass',
                candidate='work_selected',equal=selected['count']==structured['selected_road_count'] and
                selected['exact_geometry_attributes_multiset_sha256']==structured['selected_road_geometry_attributes_sha256']))
    report['status'] = 'passed' if all(c['equal'] for c in report['comparisons']) else 'mismatch'
    with output.open('x',encoding='utf-8') as f:
        json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps(dict(status=report['status'],comparisons=report['comparisons'],
                         datasets=[{k:d[k] for k in ('group','role','count','selected_road_count')} for d in report['datasets']]),ensure_ascii=True))
    if report['status']!='passed':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
