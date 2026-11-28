"""Controle la copie courante; ne certifie pas l'historique Git ou les droits tiers."""
import json
import re
from pathlib import Path


def verify(root):
    root = Path(root).resolve()
    errors = []
    checked = 0
    forbidden = {'.tif', '.tiff', '.gpkg', '.shp', '.aprx', '.p12', '.pem', '.key'}
    secret_patterns = [
        r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
        r'\bgh[pousr]_[A-Za-z0-9_]{20,}',
        r'\bgithub_pat_[A-Za-z0-9_]{20,}',
        r'\bAKIA[A-Z0-9]{16}\b',
        r'\bAIza[0-9A-Za-z_-]{30,}',
    ]
    for path in root.rglob('*'):
        if not path.is_file() or any(p in {'.git', '__pycache__', '.venv', '.verification-env', '.pytest_cache'} for p in path.relative_to(root).parts):
            continue
        rel = path.relative_to(root).as_posix()
        if path.suffix.lower() in forbidden or '.gdb/' in rel:
            errors.append('Source restreinte ou cle : '+rel)
        try:
            text = path.read_text(encoding='utf-8-sig')
        except UnicodeError:
            errors.append('Fichier binaire non prevu : '+rel)
            continue
        checked += 1
        if re.search(r'(?<![A-Za-z0-9])[A-Za-z]:[\\/]', text):
            errors.append('Racine locale absolue : '+rel)
        if path.suffix == '.js' and re.search(r'ee\.Geometry\.MultiPolygon\s*\(', text):
            errors.append('Geometries embarquees non prevues : '+rel)
        if any(re.search(pattern, text) for pattern in secret_patterns):
            errors.append('Motif de secret potentiel : '+rel)
        if path.suffix == '.json':
            try:
                json.loads(text)
            except ValueError:
                errors.append('JSON invalide : '+rel)
        if path.suffix == '.js' and 'ADAPTATION PUBLIQUE' in text:
            pairs = re.findall(r'var\s+(\w+)\s*=\s*TRAINING_GEOMETRIES\.(\w+)\s*;', text)
            if len(pairs) != 6 or any(('Eau' if left.lower()=='eau' else left)!=right for left,right in pairs):
                errors.append('Association des six classes incorrecte : '+rel)
    for rel in ('LICENSE.md','LICENSES/MIT.txt','docs/PUBLICATION_2026-11-28.md','metadata/ADAPTATIONS_PUBLICATION.json'):
        if not (root/rel).is_file():
            errors.append('Notice absente : '+rel)
    return {'passed':not errors,'scope':'current_tree_only','files_checked':checked,'history_cleaned':False,'external_data_rights_granted':False,'errors':errors}


if __name__ == '__main__':
    report = verify(Path(__file__).resolve().parents[2])
    print(json.dumps(report, ensure_ascii=False))
    raise SystemExit(not report['passed'])
