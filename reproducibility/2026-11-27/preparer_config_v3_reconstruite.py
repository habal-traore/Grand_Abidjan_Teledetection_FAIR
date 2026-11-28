"""Prepare V3 depuis une reconstruction verifiee, sans executer ArcGIS."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--masks-output', type=Path, required=True)
    parser.add_argument('--structured-root', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    base = Path(__file__).resolve().parent/'v3_reproductible'
    template = base/'config.example.json'
    if not template.exists():
        template = base/'config.json'
    config = json.loads(template.read_text(encoding='utf-8'))
    masks = args.masks_output.resolve()
    report = json.loads((masks/'rapport.json').read_text(encoding='utf-8'))
    if report['status'] != 'passed' or len(report['steps']) != 4:
        raise ValueError('Reconstruction complete des masques requise')
    for key, name in [('urban','Urbain_GA_2026_V5_commun_30m.tif'),
                      ('potential','Espaces_potentiels_urbanisation_GA_2026_30m.tif')]:
        entry = next(s for s in report['steps'] if s['name'] == name)
        if not entry['passed'] or entry['different_valid_pixels'] or entry['different_nodata_pixels']:
            raise ValueError('Entree non reproduite: '+name)
        if entry['reference_sha256'] != config['input_sha256'][key]:
            raise ValueError('La reference ne correspond pas a la configuration V3: '+key)
        path = masks/name
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != entry['output_sha256']:
            raise ValueError('Raster reconstruit modifie depuis le controle: '+name)
        config['inputs'][key] = str(path)
        config['input_sha256'][key] = digest
    config['source_root'] = str(args.structured_root.resolve())
    destination = args.output.resolve()
    source = args.structured_root.resolve()
    if destination == source or source in destination.parents or masks in destination.parents:
        raise ValueError('Configuration a enregistrer hors des donnees et rasters reconstruits')
    with destination.open('x',encoding='utf-8') as f:
        json.dump(config,f,ensure_ascii=False,indent=2)
        f.write('\n')
    print('Configuration preparee: '+str(destination))


if __name__ == '__main__':
    main()
