"""Verifie l integralite de la livraison sans donnees externes ni dependances."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path


def main():
    root=Path(__file__).resolve().parent
    records=json.loads((root/'MANIFEST_DEPOT_SHA256.json').read_text(encoding='utf-8'))
    errors=[];expected=set()
    for item in records:
        path=(root/item['path']).resolve();expected.add(item['path'])
        if root not in path.parents or not path.is_file():errors.append('Absent ou hors depot: '+item['path'])
        elif hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:errors.append('Empreinte differente: '+item['path'])
    actual={p.relative_to(root).as_posix() for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts and '.git' not in p.parts and p.name!='MANIFEST_DEPOT_SHA256.json'}
    if actual!=expected:errors.append('Liste de fichiers differente du manifeste')
    forbidden={'.tif','.tiff','.gpkg','.shp','.aprx','.p12','.key'}
    if any(Path(p).suffix.lower() in forbidden or '.gdb/' in p for p in actual):errors.append('Fichier source SIG ou cle dans la livraison')
    if not errors:
        result=subprocess.run([sys.executable,str(root/'reproducibility/2026-11-27/verifier_archive.py')],capture_output=True,text=True)
        if result.returncode:errors.append('Verification scientifique archivee: '+result.stdout+result.stderr)
    if not errors:
        result=subprocess.run([sys.executable,str(root/'scripts/python/check_publication.py')],capture_output=True,text=True)
        if result.returncode:errors.append('Controle de publication de la copie courante: '+result.stdout+result.stderr)
    print(json.dumps({'passed':not errors,'files':len(records),'errors':errors},ensure_ascii=False))
    raise SystemExit(bool(errors))


if __name__=='__main__':main()
