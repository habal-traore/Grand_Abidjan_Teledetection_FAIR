"""Relie les cellules utilisees aux notebooks structures et originaux en lecture seule."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    args=p.parse_args();root,out=args.root.resolve(),args.output.resolve()
    if out.exists() or root==out or root in out.parents:raise ValueError('Nouveau rapport hors sources requis')
    def sha(b):return hashlib.sha256(b).hexdigest()
    original=[]
    for path in sorted((root/'Carte_diachronie').glob('*.ipynb')):
        b=path.read_bytes();d=json.loads(b.decode('utf-8-sig'))
        for i,c in enumerate(d['cells']):
            if c['cell_type']=='code':original.append((path.name,sha(b),i,''.join(c['source'])))
    records=[]
    selected={'02_simulation_v1.ipynb':[1], '04_modeles_v2_v3_calibration.ipynb':[1,6],
              '07_validation_markov_analyses.ipynb':[12,13,14], '08_comparaisons_scenarios.ipynb':[3,5,7]}
    for name,ids in selected.items():
        path=root/'Projet_restructure_2026-11-23/07_code/notebooks_exploration'/name
        b=path.read_bytes();d=json.loads(b.decode('utf-8-sig'))
        for i in ids:
            s=''.join(d['cells'][i]['source'])
            matches=[{'notebook':n,'notebook_sha256':h,'cell_index':j} for n,h,j,t in original if s==t]
            records.append({'structured_notebook':name,'notebook_sha256':sha(b),'cell_index':i,
                            'code_utf8_sha256':sha(s.encode()),'original_code_exact_matches':matches})
    out.write_text(json.dumps({'indexing':'0-based indices in cells array, including markdown',
             'comparison':'exact cell source text; notebook metadata and outputs not required to match',
             'cells':records},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'cells':len(records),'matched_to_original':sum(bool(x['original_code_exact_matches']) for x in records)}))


if __name__=='__main__':main()
