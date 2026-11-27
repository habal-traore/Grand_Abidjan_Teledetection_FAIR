import argparse,json,re
from pathlib import Path
import arcpy
arcpy.SetLogHistory(False)
parser=argparse.ArgumentParser(description='Mesure les polygones sans modifier les archives')
parser.add_argument('--output', type=Path, required=True, help='Nouveau fichier JSON hors du dossier archive')
args=parser.parse_args()
p=Path(__file__).resolve().parent
output=args.output.resolve()
if output.exists() or output == p or p in output.parents:
 raise ValueError('Sortie nouvelle hors du dossier archive requise')
text=(p/'GEE_V5_New_imports_original.js').read_text(encoding='utf-8-sig')
names=re.findall(r'(?:\bvar\s+|\n\s*)(\w+)\s*=\s*\n',text)
matches=list(re.finditer(r'ee\.Geometry\.MultiPolygon\s*\(',text));assert len(names)==len(matches)==6
out=[]
for name,match in zip(names,matches):
 start=text.index('[',match.end());coords,_=json.JSONDecoder().raw_decode(text[start:]);areas=[]
 for polygon in coords:
  rings=arcpy.Array([arcpy.Array([arcpy.Point(*pair) for pair in ring]) for ring in polygon])
  geom=arcpy.Polygon(rings,arcpy.SpatialReference(4326))
  areas.append(geom.getArea('GEODESIC','SQUAREMETERS'))
 ordered=sorted(areas);n=len(areas)
 out.append(dict(name=name,components=n,total_area_m2=sum(areas),minimum_m2=min(areas),median_m2=(ordered[(n-1)//2]+ordered[n//2])/2,maximum_m2=max(areas),components_below_900m2=sum(a<900 for a in areas),area_divided_by_900=sum(areas)/900,component_areas_m2=areas))
report=dict(method='ArcPy GEODESIC WGS84; sommes des composantes sans union; ne mesure pas les centres de pixels ni le masque spectral',classes=out)
output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for item in out:print(item['name'],item['components'],round(item['total_area_m2'],1),round(item['median_m2'],1),item['components_below_900m2'])
