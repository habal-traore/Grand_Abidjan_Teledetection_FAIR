"""Mesure les extensions dans les polygones proteges, sans corriger les scenarios."""
import argparse
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('root','v1-v2','v3','markov','output'):p.add_argument('--'+key,type=Path,required=True)
    args=p.parse_args();root,out=args.root.resolve(),args.output.resolve()
    if out.exists() or root in out.parents:raise ValueError('Nouveau rapport hors sources requis')
    import arcpy
    import numpy as np
    arcpy.ResetEnvironments();arcpy.SetLogHistory(False);arcpy.CheckOutExtension('Spatial')
    structured=root/'Projet_restructure_2026-11-23/02_donnees_preparees'
    def read(path):
        r=arcpy.Raster(str(path));a=arcpy.RasterToNumPyArray(r)
        nd=arcpy.RasterToNumPyArray(arcpy.sa.IsNull(r)).astype(bool)
        return a,nd,r
    try:
        base,bn,ref=read(structured/'Rasters/Urbain_GA_2026_V5_commun_30m.tif');domain=~bn
        mask,mn,mr=read(structured/'Geodatabases/Carte_diachronie.gdb/Masque_EspacesProteges_GA_V3')
        def check(r):
            if (r.width,r.height,r.spatialReference.factoryCode)!=(ref.width,ref.height,ref.spatialReference.factoryCode):raise ValueError('Grille differente')
            if any(abs(getattr(r.extent,k)-getattr(ref.extent,k))>1e-7 for k in ('XMin','YMin','XMax','YMax')):raise ValueError('Emprise differente')
        check(mr)
        codes=sorted(int(v) for v in np.unique(mask[~mn&domain]));protected=~mn&domain
        regenerated,rn,rr=read(args.v3/'work.gdb/protected_mask');check(rr)
        report={'historical_mask_codes':codes,'protection_pixels_by_code':{str(i):int(((mask==i)&protected).sum()) for i in codes},
            'v3_rule':'tout pixel non NoData du masque est protege',
            'markov_source_rule':'seuls les pixels de valeur 1 sont proteges',
            'protection_union_matches_regenerated_v3':bool(np.array_equal(protected,(~rn)&domain)),
            'unprotected_by_markov_rule_pixels':int((protected&(mask!=1)).sum()),'results':[],
            'scope':'Mesure des sorties reproduites; aucune correction ni substitution des references'}
        for version,directory in [('V1',args.v1_v2),('V2',args.v1_v2),('V3',args.v3),('Markov_CA_B',args.markov)]:
            for year in (2030,2040,2050):
                a,nd,r=read(directory/f'Simulation_Urbain_GA_{year}_{version}.tif');check(r)
                if not np.array_equal(nd,bn):raise ValueError('Masques differents')
                added=(a==1)&(base!=1)&domain
                report['results'].append({'version':version,'year':year,
                    'new_urban_in_any_protected_polygon_pixels':int((added&protected).sum()),
                    'new_urban_by_protection_code':{str(i):int((added&protected&(mask==i)).sum()) for i in codes}})
        with out.open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
        print(json.dumps(report,ensure_ascii=True))
    finally:arcpy.CheckInExtension('Spatial')


if __name__=='__main__':main()
