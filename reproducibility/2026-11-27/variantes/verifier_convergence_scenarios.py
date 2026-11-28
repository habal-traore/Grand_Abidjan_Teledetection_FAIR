"""Compare V3 et Markov recalcules et reconstruit la convergence 2050."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('root','v3','markov','output'):p.add_argument('--'+key,type=Path,required=True)
    args=p.parse_args();root,out=args.root.resolve(),args.output.resolve()
    inputs=[args.v3.resolve(),args.markov.resolve()]
    if out.exists() or any(x==out or x in out.parents for x in [root]+inputs):raise ValueError('Nouveau dossier distinct requis')
    import arcpy
    import numpy as np
    arcpy.ResetEnvironments();arcpy.SetLogHistory(False);arcpy.env.overwriteOutput=False
    arcpy.CheckOutExtension('Spatial')
    structured=root/'Projet_restructure_2026-11-23'
    refs=structured/'05_resultats_reference'
    basepath=structured/'02_donnees_preparees/Rasters/Urbain_GA_2026_V5_commun_30m.tif'
    def grid(path):
        r=arcpy.Raster(str(path));return (r.width,r.height,r.spatialReference.exportToString().split(';')[0],r.meanCellWidth,r.meanCellHeight,r.extent.XMin,r.extent.YMin,r.extent.XMax,r.extent.YMax)
    rg=grid(basepath)
    def read(path):
        g=grid(path)
        if rg[:3]!=g[:3] or any(abs(a-b)>1e-7 for a,b in zip(rg[3:],g[3:])):raise ValueError('Grille differente: '+str(path))
        r=arcpy.Raster(str(path));a=arcpy.RasterToNumPyArray(r)
        nd=arcpy.RasterToNumPyArray(arcpy.sa.IsNull(r)).astype(bool)
        return a,nd
    out.mkdir(parents=True);report={'status':'running','comparisons':[],'inputs':{}}
    try:
        base,bn=read(basepath);domain=~bn;base=(base==1)&domain
        for year in (2030,2040,2050):
            vpath=inputs[0]/f'Simulation_Urbain_GA_{year}_V3.tif'
            mpath=inputs[1]/f'Simulation_Urbain_GA_{year}_Markov_CA_B.tif'
            v,vn=read(vpath);m,mn=read(mpath)
            for path in (vpath,mpath):report['inputs'][str(path)]={'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
            if not np.array_equal(vn,bn) or not np.array_equal(mn,bn):raise ValueError('Domaines differents')
            v=(v==1)&domain;m=(m==1)&domain
            if np.any(base&~v) or np.any(base&~m):raise ValueError('Perte de la base urbaine')
            gv=v&~base;gm=m&~base;common=gv&gm;onlyv=gv&~gm;onlym=gm&~gv
            ncommon=int(common.sum());nv=int(gv.sum());nm=int(gm.sum());union=int((gv|gm).sum())
            row={'Annee':year,'Extension_V3_km2':round(nv*.0009,2),'Extension_Markov_km2':round(nm*.0009,2),
                 'Extension_commune_km2':round(ncommon*.0009,2),'Uniquement_V3_km2':round(int(onlyv.sum())*.0009,2),
                 'Uniquement_Markov_km2':round(int(onlym.sum())*.0009,2),'Jaccard_pct':round(100*ncommon/union,2),
                 'Markov_repris_par_V3_pct':round(100*ncommon/nm,2),'V3_repris_par_Markov_pct':round(100*ncommon/nv,2)}
            row['disagreement_pixels']=int((v^m).sum());row['disagreement_km2']=row['disagreement_pixels']*.0009
            report['comparisons'].append(row)
            if year==2050:
                array=np.full(domain.shape,255,dtype=np.uint8);array[domain]=0;array[base]=1
                array[common]=2;array[onlyv]=3;array[onlym]=4
                dest=out/'Convergence_V3_Markov_2050.tif';ref=arcpy.Raster(str(basepath))
                arcpy.NumPyArrayToRaster(array,arcpy.Point(ref.extent.XMin,ref.extent.YMin),30,30,255).save(str(dest))
                arcpy.management.DefineProjection(str(dest),ref.spatialReference)
                expected,en=read(refs/dest.name)
                nd=int((bn!=en).sum());diff=int(((array!=expected)&~bn&~en).sum())
                report['convergence_raster']={'passed':nd==diff==0,'same_grid':True,'different_nodata_pixels':nd,
                    'different_valid_pixels':diff,'category_pixels':{str(i):int(((array==i)&domain).sum()) for i in range(5)},
                    'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'output':str(dest)}
        source=structured/'04_modelisation/Calibration_CA_Markov/Comparaison_V3_Markov_2030_2050.csv'
        with source.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f,delimiter=';'))
        differences=[]
        for row in rows:
            actual=next(x for x in report['comparisons'] if x['Annee']==int(row['Annee']))
            for key,value in row.items():
                if actual[key]!=float(value):differences.append({'year':int(row['Annee']),'field':key,'reference':float(value),'recalculated':actual[key]})
        report['csv_comparison']={'source':str(source),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'differences':differences,'passed':not differences}
        report['status']='passed' if report['convergence_raster']['passed'] and not differences else 'differences_found'
    finally:
        arcpy.CheckInExtension('Spatial')
        (out/'rapport.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,ensure_ascii=True))


if __name__=='__main__':main()
