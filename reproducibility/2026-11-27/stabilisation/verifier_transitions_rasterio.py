"""Controle independant Rasterio des transitions sur les alignements verifies."""
import argparse
import hashlib
import json
import sys
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('aligned','urban-2026','tool-dir','output'):p.add_argument('--'+key,type=Path,required=True)
    args=p.parse_args();out=args.output.resolve()
    if out.exists() or any(x.resolve()==out or x.resolve() in out.parents for x in (args.aligned,args.tool_dir,args.urban_2026.parent)):raise ValueError('Sortie nouvelle hors entrees requise')
    import numpy as np
    import rasterio
    sys.path.insert(0,str(args.tool_dir.resolve()))
    from urban_transitions import calculate
    out.mkdir(parents=True)
    with rasterio.open(args.urban_2026) as base:
        valid=~np.ma.getmaskarray(base.read(1,masked=True));profile=base.profile.copy();profile.update(dtype='uint8',nodata=255,count=1)
        transform,crs,shape=base.transform,base.crs,base.shape
        urban_pixels={2026:int(np.count_nonzero((base.read(1)==1)&valid))}
    sources={2026:args.urban_2026};hashes={str(args.urban_2026):hashlib.sha256(args.urban_2026.read_bytes()).hexdigest()}
    for year in (2000,2020):
        path=args.aligned/f'OCS_GA_{year}_CA_Markov_30m.tif'
        hashes[str(path)]=hashlib.sha256(path.read_bytes()).hexdigest()
        with rasterio.open(path) as src:
            if (src.transform,src.crs,src.shape)!=(transform,crs,shape):raise ValueError('Grilles incompatibles')
            values=src.read(1,masked=True)
            if np.any(valid&(np.ma.getmaskarray(values)|~np.isin(values.data,[1,2,3,4,5,6]))):raise ValueError('Domaine invalide')
            array=np.full(shape,255,dtype=np.uint8);array[valid]=0;array[valid&(values.data==3)]=1
            urban_pixels[year]=int((array==1).sum())
        dest=out/f'urban_{year}.tif'
        with rasterio.open(dest,'w',**profile) as dst:dst.write(array,1)
        sources[year]=dest
    results=[]
    for before,after in ((2000,2020),(2020,2026)):
        result=calculate(sources[before],sources[after],out/f'transitions_{before}_{after}.tif')
        result['years']=[before,after]
        result['net_count_identity_verified']=(result['counts']['2']-result['counts']['3']==urban_pixels[after]-urban_pixels[before])
        result['domain_verified']=sum(result['counts'][str(i)] for i in range(4))==int(valid.sum())
        results.append(result)
    report={'status':'verified' if all(x['net_count_identity_verified'] and x['domain_verified'] for x in results) else 'failed',
        'rasterio':rasterio.__version__,'numpy':np.__version__,'input_sha256':hashes,'urban_pixels':urban_pixels,
        'domain_pixels':int(valid.sum()),'results':results,'scope':'Transitions sur classifications alignees verifiees, sans imposer de persistance historique'}
    with (out/'rapport.json').open('x',encoding='utf-8') as f:json.dump(report,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps(report,ensure_ascii=True))


if __name__=='__main__':main()
