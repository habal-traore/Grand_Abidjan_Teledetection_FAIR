"""Comparer les grilles géographiques et le géoréférencement de GeoTIFF."""
import argparse
import rasterio

def check(paths):
    if len(paths) < 2:
        raise ValueError("Au moins deux rasters requis.")
    with rasterio.open(paths[0]) as ref:
        target = {"crs": ref.crs, "transform": ref.transform, "width": ref.width, "height": ref.height}
    errors = []
    for path in paths[1:]:
        with rasterio.open(path) as src:
            for field, value in target.items():
                if getattr(src, field) != value:
                    errors.append(f"{path} : {field} différent de {paths[0]}")
    return errors

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("rasters", nargs="+")
    args = parser.parse_args()
    findings = check(args.rasters)
    if findings:
        print("\n".join(findings))
        raise SystemExit(1)
    print("Grilles compatibles :", len(args.rasters), "rasters")
