"""Compare deux regles de protection avec un departage spatial stable des ex aequo."""
import argparse
import hashlib
import json
from pathlib import Path


def stable_selection(indices, scores, count, seed):
    """Score decroissant, puis priorite SplitMix64 du pixel, puis indice."""
    import numpy as np
    if count < 0 or count > len(indices):raise ValueError('Quantite inadmissible')
    if count == 0:return np.array([], dtype=np.int64)
    threshold=np.partition(scores,len(scores)-count)[len(scores)-count]
    higher=indices[scores>threshold];ties=indices[scores==threshold]
    remaining=count-len(higher)
    with np.errstate(over='ignore'):
        priority=ties.astype(np.uint64)^np.uint64(seed)
        priority=priority+np.uint64(0x9E3779B97F4A7C15)
        priority=(priority^(priority>>30))*np.uint64(0xBF58476D1CE4E5B9)
        priority=(priority^(priority>>27))*np.uint64(0x94D049BB133111EB)
        priority=priority^(priority>>31)
    order=np.lexsort((ties,priority))
    return np.concatenate((higher,ties[order[:remaining]]))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True)
    p.add_argument('--historical-report',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--seeds',type=int,nargs='+',default=[42,2026])
    args=p.parse_args();root,out=args.root.resolve(),args.output.resolve()
    if out.exists() or root==out or root in out.parents:raise ValueError('Nouveau dossier hors sources requis')
    if len(set(args.seeds))!=len(args.seeds) or any(not 0<=s<2**64 for s in args.seeds):raise ValueError('Graines uint64 distinctes requises')
    import arcpy
    import numpy as np
    import scipy
    from scipy.ndimage import distance_transform_edt,uniform_filter
    historical=json.loads(args.historical_report.read_text(encoding='utf-8'))
    if historical['status']!='passed':raise ValueError('Projection historique non verifiee')
    arcpy.ResetEnvironments();arcpy.SetLogHistory(False);arcpy.env.overwriteOutput=False
    arcpy.CheckOutExtension('Spatial')
    out.mkdir(parents=True)
    report={'status':'running','policy':'score float32 decroissant; SplitMix64(indice raster XOR graine) croissant; indice raster croissant',
            'numpy':np.__version__,'scipy':scipy.__version__,'arcgis':arcpy.GetInstallInfo()['Version'],
            'seeds':args.seeds,'historical_report_sha256':hashlib.sha256(args.historical_report.read_bytes()).hexdigest(),
            'runs':[],'paired_comparisons':[],'seed_sensitivity':[],'historical_references_replaced':False,
            'scope':'Comparaison methodologique controlee, non validation predictive; deux graines ne constituent pas une incertitude statistique'}
    try:
        prepared=root/'Projet_restructure_2026-11-23/02_donnees_preparees'
        paths={'urban':prepared/'Rasters/Urbain_GA_2026_V5_commun_30m.tif',
            'potential':prepared/'Rasters/Espaces_potentiels_urbanisation_GA_2026_30m.tif',
            'protection':prepared/'Geodatabases/Carte_diachronie.gdb/Masque_EspacesProteges_GA_V3'}
        ref=arcpy.Raster(str(paths['urban']))
        def read(path):
            r=arcpy.Raster(str(path))
            if (r.width,r.height,r.spatialReference.exportToString().split(';')[0])!=(ref.width,ref.height,ref.spatialReference.exportToString().split(';')[0]) or any(abs(getattr(r.extent,k)-getattr(ref.extent,k))>1e-7 for k in ('XMin','YMin','XMax','YMax')) or abs(r.meanCellWidth-30)>1e-7 or abs(r.meanCellHeight-30)>1e-7:raise ValueError('Grille incompatible')
            a=arcpy.RasterToNumPyArray(r);nd=arcpy.RasterToNumPyArray(arcpy.sa.IsNull(r)).astype(bool)
            return a,nd
        for key in ('urban','potential'):
            if hashlib.sha256(paths[key].read_bytes()).hexdigest()!=historical['inputs'][key]['sha256']:raise ValueError('Entree differente de la projection verifiee')
        a,nd=read(paths['urban']);domain=~nd;initial=(a==1)&domain
        potential,_=read(paths['potential']);protection,pn=read(paths['protection']);allprotected=~pn&domain
        report['protection_codes']=list(map(int,np.unique(protection[allprotected])))
        if report['protection_codes']!=[1,2]:raise ValueError('Codes de protection inattendus')
        report['inputs']={k:{'path':str(v),'sha256':hashlib.sha256(v.read_bytes()).hexdigest() if v.is_file() else None} for k,v in paths.items()}
        report['protection_logical_sha256']=hashlib.sha256(protection.tobytes()+pn.tobytes()).hexdigest()
        targets={int(y):v for y,v in historical['projection']['rounded_targets_km2'].items()}
        scenarios={}
        for seed in args.seeds:
            for rule in ('historical','complete'):
                folder=out/f'seed_{seed}_{rule}';folder.mkdir()
                urban=initial.copy();protected=(protection==1)&~pn if rule=='historical' else allprotected
                candidates=domain&(potential==1)&~protected&~initial
                for year,target in sorted(targets.items()):
                    count=round(target/.0009);n=count-int(urban.sum());indices=np.flatnonzero(candidates&~urban)
                    distance=distance_transform_edt(~urban,sampling=(30,30))
                    proximity=np.exp(-distance/1500).astype(np.float32)
                    neighbour=uniform_filter(urban.astype(np.float32),size=5,mode='constant',cval=0)
                    scores=(.65*proximity+.35*neighbour).ravel()[indices]
                    selected=stable_selection(indices,scores,n,seed)
                    reversed_selection=stable_selection(indices[::-1],scores[::-1],n,seed)
                    invariant=bool(np.array_equal(np.sort(selected),np.sort(reversed_selection)))
                    if not invariant:raise ValueError('Selection dependante de l ordre des candidats')
                    urban=urban.copy();urban.ravel()[selected]=True
                    array=np.full(a.shape,255,dtype=np.uint8);array[domain]=0;array[urban]=1
                    dest=folder/f'Simulation_Urbain_GA_{year}_Markov_CA_B.tif'
                    arcpy.NumPyArrayToRaster(array,arcpy.Point(ref.extent.XMin,ref.extent.YMin),30,30,255).save(str(dest))
                    arcpy.management.DefineProjection(str(dest),ref.spatialReference)
                    check,checknd=read(dest)
                    persisted=bool(np.array_equal(nd,checknd) and np.array_equal(check[domain],array[domain]))
                    intrusion=int((urban&~initial&allprotected).sum());lost=int((initial&~urban).sum())
                    passed=invariant and persisted and int(urban.sum())==count and lost==0 and (rule!='complete' or intrusion==0)
                    report['runs'].append({'seed':seed,'rule':rule,'year':year,'urban_pixels':int(urban.sum()),'urban_km2':float(urban.sum()*.0009),
                        'new_urban_in_all_protections_pixels':intrusion,'lost_initial_urban_pixels':lost,
                        'candidate_order_invariant':invariant,'persisted_grid_nodata_values_verified':persisted,'verified':passed,
                        'output':str(dest),'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()})
                    scenarios[(seed,rule,year)]=urban.copy()
            for year in sorted(targets):
                old,new=scenarios[(seed,'historical',year)],scenarios[(seed,'complete',year)]
                report['paired_comparisons'].append({'seed':seed,'year':year,
                    'removed_pixels':int((old&~new).sum()),'added_pixels':int((new&~old).sum()),
                    'changed_status_pixels':int((old^new).sum()),
                    'historical_new_in_protections_pixels':int((old&~initial&allprotected).sum()),
                    'complete_new_in_protections_pixels':int((new&~initial&allprotected).sum())})
        first=args.seeds[0]
        for seed in args.seeds[1:]:
            for rule in ('historical','complete'):
                for year in sorted(targets):
                    report['seed_sensitivity'].append({'reference_seed':first,'seed':seed,'rule':rule,'year':year,
                        'different_urban_status_pixels':int((scenarios[(first,rule,year)]^scenarios[(seed,rule,year)]).sum())})
        report['status']='verified' if all(x['verified'] for x in report['runs']) and all(x['removed_pixels']==x['added_pixels'] and x['complete_new_in_protections_pixels']==0 for x in report['paired_comparisons']) else 'failed'
    finally:
        arcpy.CheckInExtension('Spatial')
        (out/'rapport.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':report['status'],'pairs':report['paired_comparisons'],'sensitivity':report['seed_sensitivity']},ensure_ascii=True))


if __name__=='__main__':main()
