"""Transitions binaires : 0 non-urbain, 1 urbain, 255 NoData.

Sortie : 0 non-urbain stable, 1 urbain stable, 2 gain, 3 perte, 255 NoData.
Aucune persistance du bâti n'est imposée aux dates historiques.
"""
from pathlib import Path
import argparse
import json
from collections import Counter

import numpy as np
import rasterio


def calculate(before, after, out, mask=None, summary=None):
    inputs = {Path(x).resolve() for x in (before, after, mask) if x is not None}
    outputs = [Path(x).resolve() for x in (out, summary) if x is not None]
    if len(set(outputs)) != len(outputs) or any(x in inputs or x.exists() for x in outputs):
        raise FileExistsError("Sorties nouvelles et distinctes des entrees requises.")
    with rasterio.open(before) as b, rasterio.open(after) as a:
        if (a.crs != b.crs or a.transform != b.transform
                or a.width != b.width or a.height != b.height):
            raise ValueError("Rasters non alignés : harmoniser AVANT de calculer les transitions.")
        if not b.crs or b.crs.is_geographic:
            raise ValueError("Un système de coordonnées projeté métrique est requis.")

        srcmask = rasterio.open(mask) if mask else None
        try:
            if srcmask and (srcmask.crs != b.crs or srcmask.transform != b.transform
                            or srcmask.width != b.width or srcmask.height != b.height):
                raise ValueError("Masque commun non aligné.")

            cell_area = abs(b.transform.a * b.transform.e - b.transform.b * b.transform.d)
            if cell_area <= 0:
                raise ValueError("Surface du pixel invalide.")

            profile = b.profile.copy()
            profile.update(count=1, dtype="uint8", nodata=255, compress="deflate")
            Path(out).parent.mkdir(parents=True, exist_ok=True)
            counts = Counter()

            with rasterio.open(out, "w", **profile) as dest:
                for _, window in b.block_windows(1):
                    x = b.read(1, window=window, masked=True)
                    y = a.read(1, window=window, masked=True)
                    invalid = np.ma.getmaskarray(x) | np.ma.getmaskarray(y)
                    xx = x.data
                    yy = y.data
                    invalid |= ~np.isin(xx, (0, 1)) | ~np.isin(yy, (0, 1))
                    if srcmask:
                        m = srcmask.read(1, window=window, masked=True)
                        invalid |= np.ma.getmaskarray(m) | (m.data != 1)

                    output = np.full(xx.shape, 255, dtype="uint8")
                    good = ~invalid
                    output[good & (xx == 0) & (yy == 0)] = 0
                    output[good & (xx == 1) & (yy == 1)] = 1
                    output[good & (xx == 0) & (yy == 1)] = 2
                    output[good & (xx == 1) & (yy == 0)] = 3
                    dest.write(output, 1, window=window)
                    values, freqs = np.unique(output, return_counts=True)
                    counts.update({int(v): int(n) for v, n in zip(values, freqs)})
        finally:
            if srcmask:
                srcmask.close()

    count = lambda code: counts.get(code, 0)
    area = lambda code: round(count(code) * cell_area / 1e6, 5)
    result = {
        "before": str(before), "after": str(after),
        "mask": str(mask) if mask else None,
        "pixel_area_m2": cell_area,
        "counts": {str(k): count(k) for k in (0, 1, 2, 3, 255)},
        "km2": {
            "nonurbain_stable": area(0),
            "urbain_stable": area(1),
            "gain": area(2),
            "perte": area(3),
            "solde_net": round((count(2) - count(3)) * cell_area / 1e6, 5),
            "domain_valid": round(sum(count(k) for k in (0, 1, 2, 3)) * cell_area / 1e6, 5)
        }
    }
    if summary:
        Path(summary).parent.mkdir(parents=True, exist_ok=True)
        Path(summary).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", required=True)
    parser.add_argument("--after", required=True)
    parser.add_argument("--mask")
    parser.add_argument("--out", required=True)
    parser.add_argument("--summary")
    args = parser.parse_args()
    print(json.dumps(calculate(args.before, args.after, args.out, args.mask, args.summary),
                     ensure_ascii=False, indent=2))

