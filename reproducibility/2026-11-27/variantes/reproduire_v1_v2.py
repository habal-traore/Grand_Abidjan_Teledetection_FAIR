"""Rejoue V1 et V2 avec sorties isolees et comparaison des rasters historiques."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();root,out=args.root.resolve(),args.output.resolve()
    if out.exists() or root==out or root in out.parents:raise ValueError('Dossier nouveau hors sources requis')
    import arcpy
    import numpy as np
    import scipy
    from scipy.ndimage import distance_transform_edt
    arcpy.ResetEnvironments();arcpy.SetLogHistory(False);arcpy.env.overwriteOutput=False
    arcpy.CheckOutExtension('Spatial')
    structured=root/'Projet_restructure_2026-11-23';prepared=structured/'02_donnees_preparees'
    gdb=prepared/'Geodatabases/Carte_diachronie.gdb'
    urban_path=prepared/'Rasters/Urbain_GA_2026_V5_commun_30m.tif'
    potential_path=prepared/'Rasters/Espaces_potentiels_urbanisation_GA_2026_30m.tif'
    distances=[gdb/'Distance_Urbain_2026_V2',gdb/'Distance_Routes_V2']
    def read(path):
        r=arcpy.Raster(str(path));a=arcpy.RasterToNumPyArray(r).astype(np.float64)
        null=arcpy.RasterToNumPyArray(arcpy.sa.IsNull(r)).astype(bool);a[null]=-9999
        return a,null
    def grid(path):
        r=arcpy.Raster(str(path));return (r.width,r.height,r.spatialReference.exportToString().split(';')[0],r.meanCellWidth,r.meanCellHeight,r.extent.XMin,r.extent.YMin,r.extent.XMax,r.extent.YMax)
    def check(path):
        a,b=grid(urban_path),grid(path)
        return a[:3]==b[:3] and all(abs(x-y)<1e-7 for x,y in zip(a[3:],b[3:]))
    for path in [urban_path,potential_path]+distances:
        if not arcpy.Exists(str(path)):raise FileNotFoundError(str(path))
        if not check(path):raise ValueError('Grilles incompatibles: '+str(path))
    out.mkdir(parents=True)
    report={'status':'running','numpy':np.__version__,'scipy':scipy.__version__,'arcgis':arcpy.GetInstallInfo()['Version'],
            'parameters':{'annual_growth':.02,'years':[2030,2040,2050],'initial_year':2026,
              'v1':'proximite urbaine; distances en pixels; actualisation par horizon',
              'v2':{'urban_weight':.6,'road_weight':.4,'urban_decay_m':1500,'road_decay_m':1000,
                    'update':'distance urbaine par horizon; routes fixes; distances initiales comme filtre'},
              'protected_areas_constraint':False,'ties':'numpy.argpartition sans regle explicite'},
            'inputs':{'urban':str(urban_path),'potential':str(potential_path),'initial_distances':list(map(str,distances))},'results':[]}
    try:
        a,an=read(urban_path);potential,_=read(potential_path);initial=(a==1)&~an
        candidates=(potential==1)&~an&~initial
        du,_=read(distances[0]);dr,_=read(distances[1]);du=du.astype(np.float32);dr=dr.astype(np.float32)
        ref=arcpy.Raster(str(urban_path))
        report['initial_urban_pixels']=int(initial.sum())
        report['input_sha256']={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (urban_path,potential_path)}
        for version in ('V1','V2'):
            urban=initial.copy();previous=2026
            available=candidates.copy()
            if version=='V2':available&=(du!=-9999)&(dr!=-9999)&np.isfinite(du)&np.isfinite(dr)
            for year in (2030,2040,2050):
                before=int(urban.sum());target=int(round(before*1.02**(year-previous)))
                indices=np.flatnonzero(available&~urban);n=min(target-before,len(indices))
                if n:
                    if version=='V1':
                        distance=distance_transform_edt(~urban)
                        values=distance.ravel()[indices];selected=np.argpartition(values,n-1)[:n]
                    else:
                        distance=distance_transform_edt(~urban,sampling=(30,30)).astype(np.float32)
                        aptitude=(.6*np.exp(-distance/1500)+.4*np.exp(-np.maximum(dr,0)/1000)).astype(np.float32)
                        values=aptitude.ravel()[indices];selected=np.argpartition(values,-n)[-n:]
                    urban=urban.copy();urban.ravel()[indices[selected]]=True
                array=np.full(a.shape,255,dtype=np.uint8);array[~an]=0;array[urban]=1
                name=f'Simulation_Urbain_GA_{year}_{version}'
                dest=out/(name+'.tif');reference=gdb/name
                arcpy.NumPyArrayToRaster(array,arcpy.Point(ref.extent.XMin,ref.extent.YMin),30,30,255).save(str(dest))
                arcpy.management.DefineProjection(str(dest),ref.spatialReference)
                if not arcpy.Exists(str(reference)):raise FileNotFoundError(str(reference))
                sg=check(reference);b,bn=read(reference)
                diff=int(np.count_nonzero((array!=b)&~an&~bn)) if sg else None
                nd=int(np.count_nonzero(an!=bn)) if sg else None
                report['results'].append({'version':version,'year':year,'urban_pixels':int(urban.sum()),'urban_km2':float(urban.sum()*.0009),
                    'added_pixels':n,'same_grid':sg,'different_valid_pixels':diff,'different_nodata_pixels':nd,
                    'passed':sg and diff==nd==0,'reference':str(reference),'output':str(dest),
                    'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'lost_initial_urban_pixels':int((initial&~urban).sum())})
                previous=year
        report['status']='passed' if all(x['passed'] for x in report['results']) else 'differences_found'
    finally:
        arcpy.CheckInExtension('Spatial')
        (out/'rapport.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=True))


if __name__=='__main__':main()
