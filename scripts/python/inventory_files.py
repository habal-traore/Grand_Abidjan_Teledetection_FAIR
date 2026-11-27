"""Inventorier un dossier sans modifier les sources."""
from pathlib import Path
from datetime import datetime, timezone
import argparse
import csv
import hashlib


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inventory(root, output, hash_files=False):
    root = Path(root).expanduser().resolve()
    output = Path(output).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)
    if output.is_relative_to(root):
        raise ValueError("Enregistrer l'inventaire hors du dossier source.")
    output.parent.mkdir(parents=True, exist_ok=True)

    total = 0
    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.writer(file)
        writer.writerow(["chemin_relatif", "taille_octets", "modifie_utc", "sha256_facultatif"])
        for path in sorted(root.rglob("*")):
            if not path.is_file():
                continue
            try:
                stat = path.stat()
                changed = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()
                checksum = sha256_file(path) if hash_files else ""
                writer.writerow([str(path.relative_to(root)), stat.st_size, changed, checksum])
                total += 1
            except (OSError, PermissionError):
                writer.writerow([str(path.relative_to(root)), "erreur_lecture", "", ""])
    return total


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--hash", action="store_true")
    args = parser.parse_args()
    print("Fichiers inventoriés :", inventory(args.root, args.output, args.hash))
