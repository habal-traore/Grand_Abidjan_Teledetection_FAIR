"""Variante distincte Markov B: tous les polygones proteges sont exclus."""
import argparse
import csv
import hashlib
import json
import sys
from pathlib import Path


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    args=p.parse_args()
    root,out=args.root.resolve(),args.output.resolve()
    if out.exists() or root==out or root in out.parents:
        raise ValueError('Nouveau dossier hors sources requis')
    import arcpy
    import numpy as np
    import scipy
    from scipy.ndimage import distance_transform_edt,uniform_filter
    arcpy.ResetEnvironments(); arcpy.SetLogHistory(False)
    arcpy.env.overwriteOutput=False; arcpy.env.addOutputsToMap=False
    if arcpy.CheckExtension('Spatial')!='Available':raise RuntimeError('Spatial Analyst requis')
    arcpy.CheckOutExtension('Spatial')
    structured=root/'Projet_restructure_2026-11-23'
    prepared=structured/'02_donnees_preparees'
    refs=structured/'05_resultats_reference'
    gdb=prepared/'Geodatabases/Carte_diachronie.gdb'
    paths={'urban':prepared/'Rasters/Urbain_GA_2026_V5_commun_30m.tif',
           'potential':prepared/'Rasters/Espaces_potentiels_urbanisation_GA_2026_30m.tif',
           'protection':gdb/'Masque_EspacesProteges_GA_V3'}
    out.mkdir(parents=True)
    report={'status':'running','variant':'Markov_B_protections_completes','historical_references_replaced':False,'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,
            'arcgis':arcpy.GetInstallInfo()['Version'],'inputs':{},'alignments':[],'results':[],
            'scope':'Projection et allocation reproduites; ne prouve pas une validation predictive independante',
            'parameters':{'distance_weight':0.65,'neighbourhood_weight':0.35,'distance_decay_m':1500,
                          'window':5,'resolution_m':30,'update':'successif par horizon, pas annuel',
                          'losses_allocated':False,'selection':'numpy.argpartition sans departage explicite des ex aequo'}}
    def grid(path):
        d=arcpy.Describe(str(path))
        return {'width':d.width,'height':d.height,'epsg':d.spatialReference.factoryCode,
                'wkt':d.spatialReference.exportToString().split(';')[0],
                'dx':d.meanCellWidth,'dy':d.meanCellHeight,
                'xmin':d.extent.XMin,'ymin':d.extent.YMin,'xmax':d.extent.XMax,'ymax':d.extent.YMax}
    def same_grid(a,b):
        return all(a[k]==b[k] for k in ('width','height','epsg','wkt')) and all(abs(a[k]-b[k])<1e-7 for k in ('dx','dy','xmin','ymin','xmax','ymax'))
    def read(path):
        raster=arcpy.Raster(str(path)); a=arcpy.RasterToNumPyArray(raster).astype(np.float64)
        null=arcpy.RasterToNumPyArray(arcpy.sa.IsNull(raster)).astype(bool)
        a[null]=-9999
        return a,null
    def compare(candidate,reference):
        sg=same_grid(grid(candidate),grid(reference))
        if not sg:return {'passed':False,'same_grid':False}
        a,an=read(candidate);b,bn=read(reference)
        nd=int(np.count_nonzero(an!=bn));diff=int(np.count_nonzero((a!=b)&~an&~bn))
        return {'passed':nd==diff==0,'same_grid':True,'different_nodata_pixels':nd,'different_valid_pixels':diff}
    try:
        for key,path in paths.items():
            if not arcpy.Exists(str(path)):raise FileNotFoundError(str(path))
            report['inputs'][key]={'path':str(path),'sha256':sha(path) if path.is_file() else None}
        ref=arcpy.Raster(str(paths['urban'])); rg=grid(paths['urban'])
        if rg['epsg']!=32630 or rg['dx']!=30 or rg['dy']!=30:raise ValueError('Grille inattendue')
        for path in paths.values():
            if not same_grid(rg,grid(path)):raise ValueError('Grille non identique: '+str(path))
        # Reprise de la cellule d alignement, avec sorties TIFF isolees.
        arcpy.env.snapRaster=str(paths['urban']);arcpy.env.cellSize=str(paths['urban'])
        arcpy.env.extent=ref.extent;arcpy.env.outputCoordinateSystem=ref.spatialReference
        aligned={}
        for year,name in ((2000,'OCS_Grand_Abidjan_2000_manual_v3.tif'),(2020,'OCS_Grand_Abidjan_2020_manual_v2.tif')):
            source=root/'Rasters'/name; report['inputs'][str(year)]={'path':str(source),'sha256':sha(source)}
            source_r=arcpy.Raster(str(source))
            if source_r.spatialReference.factoryCode!=32630:
                projected=out/f'projection_{year}.tif'
                arcpy.management.ProjectRaster(str(source),str(projected),ref.spatialReference,'NEAREST',30)
                source_r=arcpy.Raster(str(projected))
            dest=out/f'OCS_GA_{year}_CA_Markov_30m.tif'
            arcpy.sa.SetNull(arcpy.sa.IsNull(ref),source_r).save(str(dest))
            comp=compare(dest,refs/dest.name);comp.update(year=year,output=str(dest))
            report['alignments'].append(comp);aligned[year]=read(dest)[0]
        c,cn=read(paths['urban']);a,b=aligned[2000],aligned[2020]
        valid=np.isin(a,range(1,7))&np.isin(b,range(1,7))&np.isin(c,[0,1])
        u0=(a==3)&valid;u20=(b==3)&valid;u26=(c==1)&valid
        total=int(valid.sum());n0=int(u0.sum());non0=total-n0
        gains=int((~u0&u20&valid).sum());losses=int((u0&~u20&valid).sum())
        pu=gains/non0;pl=losses/n0;lam=1-pu-pl
        if not 0<lam<1:raise ValueError('Annualisation non admissible')
        eq=pu/(pu+pl);initial=float(u26.sum()/total)
        quantities={y:(eq+(initial-eq)*lam**((y-2026)/20))*total*.0009 for y in (2030,2040,2050)}
        targets={y:round(v,2) for y,v in quantities.items()}
        matrix=np.bincount(((a[valid].astype(int)-1)*6+b[valid].astype(int)-1),minlength=36).reshape(6,6)
        probs=matrix/matrix.sum(axis=1)[:,None]
        report['projection']={'domain_pixels':total,'urban_2000_pixels':n0,'urban_2020_pixels':int(u20.sum()),
            'urban_2026_pixels':int(u26.sum()),'gains_pixels':gains,'losses_pixels':losses,
            'P20':[[1-pu,pu],[pl,1-pl]],'lambda20':lam,'matrix6_counts':matrix.tolist(),
            'unrounded_targets_km2':quantities,'rounded_targets_km2':targets,
            'matches_targets_in_original_allocation_cell':targets=={2030:342.65,2040:398.12,2050:448.13}}
        # Comparer les nombres publies dans les CSV, pas leur mise en forme.
        tabledir=structured/'04_modelisation/Calibration_CA_Markov'
        checks=[]
        for name,values in [('Transitions_2000_2020_km2.csv',matrix*.0009),('Probabilites_Markov_2000_2020.csv',probs)]:
            source=tabledir/name
            with source.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.reader(f,delimiter=';'))
            expected=np.array([[float(v) for v in row[1:]] for row in rows[1:]])
            checks.append({'file':name,'sha256':sha(source),'numeric_equal_at_6_decimals':bool(np.array_equal(np.round(values,6),expected))})
        source=tabledir/'Projections_Markov_Binaire_2026_2050.csv'
        with source.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f,delimiter=';'))
        checks.append({'file':source.name,'sha256':sha(source),'numeric_equal_at_2_decimals':all(targets[int(x['Annee'])]==float(x['Urbain_km2']) for x in rows)})
        report['table_checks']=checks
        urban=(c==1)&np.isin(c,[0,1]);domain=np.isin(c,[0,1]);potential,_=read(paths['potential']);protection,_=read(paths['protection'])
        protected=protection!=-9999
        candidates=domain&(potential==1)&~protected&~urban
        report['candidate_pixels']=int(candidates.sum());report['protected_domain_pixels']=int((protected&domain).sum())
        for year,target in targets.items():
            count=round(target/.0009);add=count-int(urban.sum())
            if add<0:raise ValueError('Le modele source ne simule pas les pertes')
            indices=np.flatnonzero(candidates&~urban)
            if add>len(indices):raise ValueError('Candidats insuffisants')
            if add:
                distance=distance_transform_edt(~urban,sampling=(30,30))
                proximity=np.exp(-distance/1500).astype(np.float32)
                neighbourhood=uniform_filter(urban.astype(np.float32),size=5,mode='constant',cval=0)
                scores=(.65*proximity+.35*neighbourhood).ravel()[indices]
                selected=np.argpartition(scores,-add)[-add:]
                urban=urban.copy();urban.ravel()[indices[selected]]=True
            array=np.full(c.shape,255,dtype=np.uint8);array[domain]=0;array[urban]=1
            dest=out/f'Simulation_Urbain_GA_{year}_Markov_CA_B.tif'
            arcpy.NumPyArrayToRaster(array,arcpy.Point(rg['xmin'],rg['ymin']),30,30,255).save(str(dest))
            arcpy.management.DefineProjection(str(dest),ref.spatialReference)
            comp=compare(dest,refs/dest.name)
            comp.update(year=year,target_km2=target,urban_pixels=int(urban.sum()),urban_km2=float(urban.sum()*.0009),added_pixels=add,output=str(dest),sha256=sha(dest),new_urban_in_protection=int((urban&~(c==1)&protected).sum()))
            comp['lost_initial_urban_pixels']=int(((c==1)&~urban).sum())
            comp['corrected_constraints_passed']=comp['same_grid'] and comp['different_nodata_pixels']==0 and comp['urban_pixels']==count and comp['new_urban_in_protection']==0 and comp['lost_initial_urban_pixels']==0
            report['results'].append(comp)
        report['status']='corrected_variant_verified' if all(x['passed'] for x in report['alignments']) and all(x['corrected_constraints_passed'] for x in report['results']) and all(next(v for k,v in x.items() if k.startswith('numeric_equal')) for x in checks) and report['projection']['matches_targets_in_original_allocation_cell'] else 'verification_failed'
    finally:
        arcpy.CheckInExtension('Spatial')
        (out/'rapport.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':report['status'],'projection':report['projection']['rounded_targets_km2'],'results':report['results']},ensure_ascii=True))


if __name__=='__main__':main()
