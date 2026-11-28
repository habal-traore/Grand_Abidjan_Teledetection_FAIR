"""Mesure les reallocations de la variante Markov protegee, convergence et territoires."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('root','historical','corrected','v3','output'):p.add_argument('--'+key,type=Path,required=True)
    args=p.parse_args();root,out=args.root.resolve(),args.output.resolve()
    if out.exists() or any(x.resolve()==out or x.resolve() in out.parents for x in (args.root,args.historical,args.corrected,args.v3)):
        raise ValueError('Nouveau dossier distinct requis')
    import arcpy
    import numpy as np
    arcpy.ResetEnvironments();arcpy.SetLogHistory(False);arcpy.env.overwriteOutput=False
    arcpy.CheckOutExtension('Spatial')
    source=root/'Projet_restructure_2026-11-23/02_donnees_preparees'
    basepath=source/'Rasters/Urbain_GA_2026_V5_commun_30m.tif'
    ref=arcpy.Raster(str(basepath))
    def check(r):
        if (r.width,r.height,r.spatialReference.exportToString().split(';')[0])!=(ref.width,ref.height,ref.spatialReference.exportToString().split(';')[0]):raise ValueError('Grilles differentes')
        if any(abs(getattr(r.extent,k)-getattr(ref.extent,k))>1e-7 for k in ('XMin','YMin','XMax','YMax')) or abs(r.meanCellWidth-30)>1e-7 or abs(r.meanCellHeight-30)>1e-7:raise ValueError('Emprise ou resolution differente')
    def read(path):
        r=arcpy.Raster(str(path));check(r)
        a=arcpy.RasterToNumPyArray(r);nd=arcpy.RasterToNumPyArray(arcpy.sa.IsNull(r)).astype(bool)
        return a,nd
    out.mkdir(parents=True)
    report={'status':'running','variant':'Markov_B_protections_completes','results':[],
            'historical_references_replaced':False,'input_sha256':{},'territories':{},
            'limitations':'Statistiques sur le decoupage historique disponible; origine institutionnelle et droits territoriaux non verifies par cet essai'}
    try:
        base,bn=read(basepath);domain=~bn;base=(base==1)&domain
        protection,pn=read(source/'Geodatabases/Carte_diachronie.gdb/Masque_EspacesProteges_GA_V3')
        protected=~pn&domain
        # Decoupage exact par translation entiere de pixels, sans interpolation.
        zp=source/'Geodatabases/Carte_diachronie.gdb/Territoires_GA_30m'
        zr=arcpy.Raster(str(zp))
        if zr.spatialReference.exportToString().split(';')[0]!=ref.spatialReference.exportToString().split(';')[0] or abs(zr.meanCellWidth-30)>1e-7 or abs(zr.meanCellHeight-30)>1e-7:raise ValueError('Grille territoriale incompatible')
        col=(ref.extent.XMin-zr.extent.XMin)/30;row=(zr.extent.YMax-ref.extent.YMax)/30
        if abs(col-round(col))>1e-7 or abs(row-round(row))>1e-7:raise ValueError('Territoires non alignes sur les pixels')
        col,row=int(round(col)),int(round(row))
        if min(col,row)<0 or col+ref.width>zr.width or row+ref.height>zr.height:raise ValueError('Emprise territoriale insuffisante')
        za=arcpy.RasterToNumPyArray(zr);zn=arcpy.RasterToNumPyArray(arcpy.sa.IsNull(zr)).astype(bool)
        zones=za[row:row+ref.height,col:col+ref.width];nullz=zn[row:row+ref.height,col:col+ref.width]
        names={}
        with arcpy.da.SearchCursor(str(source/'Geodatabases/Carte_diachronie.gdb/Territoires_GA_UTM30'),['ID_ZONE','SHAPENAME']) as rows:
            for i,name in rows:
                if i in names:raise ValueError('Identifiant territorial duplique')
                names[int(i)]=name
        if 0 in names or not names:raise ValueError('Identifiants territoriaux inattendus')
        zones=np.where(~nullz&np.isin(zones,list(names)),zones,0).astype(np.int32)
        ids=[0]+sorted(names)
        report['territories']={'raster':str(zp),'feature_count':len(names),'integer_crop_rows':row,'integer_crop_columns':col,
                               'domain_pixels_outside_named_zones':int((domain&(zones==0)).sum()),'names':names}
        territory_rows=[]
        def overlap(m,v):
            gm=m&~base;gv=v&~base;common=gm&gv;union=gm|gv
            return {'common_extension_pixels':int(common.sum()),'v3_only_extension_pixels':int((gv&~gm).sum()),
                'markov_only_extension_pixels':int((gm&~gv).sum()),'extension_jaccard_pct':float(100*common.sum()/union.sum()),
                'disagreement_pixels':int((m^v).sum()),'disagreement_km2':float((m^v).sum()*.0009)}
        for year in (2030,2040,2050):
            name=f'Simulation_Urbain_GA_{year}_Markov_CA_B.tif'
            paths=[args.historical/name,args.corrected/name,args.v3/f'Simulation_Urbain_GA_{year}_V3.tif']
            arrays=[]
            for path in paths:
                a,nd=read(path)
                if not np.array_equal(nd,bn):raise ValueError('Domaines differents')
                if not np.isin(a[domain],[0,1]).all():raise ValueError('Nomenclature non binaire')
                arrays.append((a==1)&domain)
                report['input_sha256'][str(path.resolve())]=hashlib.sha256(path.read_bytes()).hexdigest()
            old,new,v3=arrays;removed=old&~new;added=new&~old
            if year==2030:
                from scipy.ndimage import distance_transform_edt,uniform_filter
                distance=distance_transform_edt(~base,sampling=(30,30))
                proximity=np.exp(-distance/1500).astype(np.float32)
                neighbour=uniform_filter(base.astype(np.float32),size=5,mode='constant',cval=0)
                score=.65*proximity+.35*neighbour
                old_threshold=float(score[old&~base].min());new_threshold=float(score[new&~base].min())
                changed=removed|added
                report['first_horizon_selection_diagnostic']={
                    'historical_min_selected_score':old_threshold,'corrected_min_selected_score':new_threshold,
                    'different_status_pixels':int(changed.sum()),'different_status_in_protection_pixels':int((changed&protected).sum()),
                    'different_status_score_min':float(score[changed].min()) if changed.any() else None,
                    'different_status_score_max':float(score[changed].max()) if changed.any() else None,
                    'all_changed_pixels_tied_at_shared_selection_threshold':bool(old_threshold==new_threshold and np.all(score[changed]==old_threshold)),
                    'interpretation':'argpartition ne departage pas explicitement les ex aequo; retirer des candidats change la selection parmi les scores egaux. Les horizons suivants actualisent distances et voisinage.'}
            item={'year':year,'historical_urban_pixels':int(old.sum()),'corrected_urban_pixels':int(new.sum()),
                'urban_km2':float(new.sum()*.0009),'removed_from_historical_pixels':int(removed.sum()),
                'added_elsewhere_pixels':int(added.sum()),'changed_status_pixels':int((old^new).sum()),
                'historical_new_urban_in_protection_pixels':int((old&~base&protected).sum()),
                'corrected_new_urban_in_protection_pixels':int((new&~base&protected).sum()),
                'lost_initial_urban_pixels':int((base&~new).sum()),'convergence_historical':overlap(old,v3),
                'convergence_corrected':overlap(new,v3)}
            item['verification_passed']=item['historical_urban_pixels']==item['corrected_urban_pixels'] and item['corrected_new_urban_in_protection_pixels']==item['lost_initial_urban_pixels']==0 and item['removed_from_historical_pixels']==item['added_elsewhere_pixels']
            report['results'].append(item)
            for i in ids:
                zone=(zones==i)&domain;nold=int((old&zone).sum());nnew=int((new&zone).sum())
                territory_rows.append({'Annee':year,'ID_ZONE':i,'Territoire':names[i] if i else 'Hors decoupage',
                    'Urbain_historique_pixels':nold,'Urbain_corrige_pixels':nnew,'Delta_pixels':nnew-nold,
                    'Delta_km2':(nnew-nold)*.0009,'Pixels_retires':int((removed&zone).sum()),'Pixels_ajoutes':int((added&zone).sum())})
            rows=[x for x in territory_rows if x['Annee']==year]
            if sum(x['Delta_pixels'] for x in rows)!=0 or sum(x['Pixels_retires'] for x in rows)!=item['removed_from_historical_pixels'] or sum(x['Pixels_ajoutes'] for x in rows)!=item['added_elsewhere_pixels']:raise ValueError('Bilan territorial incoherent')
            if year==2050:
                def categories(m):
                    gm=m&~base;gv=v3&~base
                    a=np.full(domain.shape,255,dtype=np.uint8);a[domain]=0;a[base]=1
                    a[gm&gv]=2;a[gv&~gm]=3;a[gm&~gv]=4
                    return a
                oldc,newc=categories(old),categories(new)
                dest=out/'Convergence_V3_Markov_B_protections_completes_2050.tif'
                arcpy.NumPyArrayToRaster(newc,arcpy.Point(ref.extent.XMin,ref.extent.YMin),30,30,255).save(str(dest))
                arcpy.management.DefineProjection(str(dest),ref.spatialReference)
                report['convergence_raster']={'output':str(dest),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),
                    'changed_category_pixels':int(((newc!=oldc)&domain).sum()),'category_counts':{str(i):int(((newc==i)&domain).sum()) for i in range(5)}}
        csvpath=out/'impact_territorial_correction.csv'
        with csvpath.open('x',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(territory_rows[0]),delimiter=';');writer.writeheader();writer.writerows(territory_rows)
        report['territorial_rows']=territory_rows
        report['territorial_csv_sha256']=hashlib.sha256(csvpath.read_bytes()).hexdigest()
        report['status']='verified' if all(x['verification_passed'] for x in report['results']) else 'verification_failed'
    finally:
        arcpy.CheckInExtension('Spatial')
        (out/'rapport.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':report['status'],'territories':report['territories'],'results':report['results']},ensure_ascii=True))


if __name__=='__main__':main()
