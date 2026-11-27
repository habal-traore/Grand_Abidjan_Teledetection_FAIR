"""Inventaire en lecture seule des rasters, classes d'entités et tables d'une GDB."""
import argparse
import csv
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gdb", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    import arcpy

    gdb = Path(args.gdb)
    if not gdb.exists():
        raise FileNotFoundError(str(gdb))

    output = Path(args.output)
    if output.resolve().is_relative_to(gdb.resolve()):
        raise ValueError("Le CSV d'inventaire doit être écrit hors de la géodatabase.")
    output.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    for folder, _, names in arcpy.da.Walk(str(gdb), datatype=["RasterDataset", "FeatureClass", "Table"]):
        for name in sorted(names):
            source = str(Path(folder) / name)
            try:
                desc = arcpy.Describe(source)
                rows.append({
                    "nom": name, "type": desc.dataType, "chemin": source,
                    "spatialReference": getattr(getattr(desc, "spatialReference", None), "name", ""),
                    "largeur": getattr(desc, "width", ""),
                    "hauteur": getattr(desc, "height", ""),
                    "taille_cellule": getattr(desc, "meanCellWidth", "")
                })
            except Exception as exc:
                rows.append({
                    "nom": name, "type": "ERREUR", "chemin": source,
                    "spatialReference": str(exc), "largeur": "", "hauteur": "", "taille_cellule": ""
                })

    fields = ["nom", "type", "chemin", "spatialReference", "largeur", "hauteur", "taille_cellule"]
    with output.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(len(rows), "entrées inventoriées ->", output)


if __name__ == "__main__":
    main()
