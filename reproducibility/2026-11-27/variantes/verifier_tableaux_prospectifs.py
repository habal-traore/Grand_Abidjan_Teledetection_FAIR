"""Compare les CSV prospectifs aux rapports issus des rasters recalcules."""
import argparse
import csv
import hashlib
import json
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('root','v3-report','markov-report','convergence-report','output'):p.add_argument('--'+key,type=Path,required=True)
    args=p.parse_args();root,out=args.root.resolve(),args.output.resolve()
    if out.exists() or root in out.parents:raise ValueError('Nouveau rapport hors sources requis')
    read=lambda p:json.loads(p.read_text(encoding='utf-8'))
    v=read(args.v3_report);m=read(args.markov_report);c=read(args.convergence_report)
    if any(d['status']!='passed' for d in (v,m,c)):raise ValueError('Rapports non verifies')
    checks=[]
    def table(path):
        with path.open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f,delimiter=';'))
        item={'file':str(path.relative_to(root)),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'differences':[]}
        checks.append(item);return rows,item
    def compare(item,row,field,value,decimals):
        actual=round(value,decimals);expected=float(row[field])
        if abs(actual-expected)>1e-9:item['differences'].append({'row':row,'field':field,'reference':expected,'recalculated':actual})
    graph=root/'Figures_article/Graphiques_article/Donnees'
    rows,item=table(graph/'G05_Scenarios_urbains_2026_2050.csv')
    # V3 report schema: results have year and urban count under original runner names.
    vr={x['year']:x for x in v['results']};mr={x['year']:x for x in m['results']}
    for row in rows:
        y=int(row['Annee'])
        vv=318.8007 if y==2026 else vr[y]['urban_pixels']*.0009
        mm=318.8007 if y==2026 else mr[y]['urban_km2']
        compare(item,row,'Tendanciel_2pct_km2',vv,2);compare(item,row,'Markov_CA_km2',mm,2)
    rows,item=table(graph/'G06_Desaccord_spatial_V3_Markov.csv')
    cr={x['Annee']:x for x in c['comparisons']}
    for row in rows:compare(item,row,'Difference_symetrique_km2',cr[int(row['Annee'])]['disagreement_km2'],2)
    rows,item=table(graph/'G11_Figure_10_Union_extensions_V3_Markov_2050.csv')
    counts=c['convergence_raster']['category_pixels'];total=sum(counts[str(i)] for i in (2,3,4))
    if len(rows)!=3:raise ValueError('Tableau union inattendu')
    for row,i in zip(rows,(2,3,4)):
        compare(item,row,'Surface_km2',counts[str(i)]*.0009,2)
        compare(item,row,'Part_union_pct',100*counts[str(i)]/total,4)
    displayed_total=sum(float(row['Surface_km2']) for row in rows)
    item['percentages_match_displayed_rounded_surfaces']=all(
        abs(float(row['Part_union_pct'])-round(100*float(row['Surface_km2'])/displayed_total,4))<1e-9 for row in rows)
    item['rounding_explanation']='Les pourcentages du CSV utilisent les surfaces au centieme; les pourcentages issus des pixels non arrondis sont aussi controles et leurs ecarts restent listes.'
    rows,item=table(root/'Projet_restructure_2026-11-23/04_modelisation/Calibration_CA_Markov/Bilan_Spatial_Markov_CA_B_2030_2050.csv')
    for row in rows:
        result=mr[int(row['Annee'])]
        compare(item,row,'Surface_urbaine_km2',result['urban_km2'],2)
        compare(item,row,'Nouveaux_pixels_etape',result['added_pixels'],0)
        compare(item,row,'Croissance_cumulee_km2',result['urban_km2']-318.8007,2)
    for item in checks:item['passed']=not item['differences']
    rounded_ok=all(x['passed'] or (x.get('percentages_match_displayed_rounded_surfaces',False)
                   and all(d['field']=='Part_union_pct' for d in x['differences'])) for x in checks)
    result={'status':('passed' if all(x['passed'] for x in checks) else 'passed_with_rounding_difference' if rounded_ok else 'differences_found'),
            'scope':'Concordance numerique de quatre CSV; pas une validation complete du manuscrit ni de la mise en page des figures',
            'checks':checks}
    with out.open('x',encoding='utf-8') as f:json.dump(result,f,ensure_ascii=False,indent=2);f.write('\n')
    print(json.dumps(result,ensure_ascii=True))


if __name__=='__main__':main()
