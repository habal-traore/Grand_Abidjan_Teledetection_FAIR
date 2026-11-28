"""Tests indépendants utilisant des rasters synthétiques."""
import pathlib
import sys
import tempfile
import unittest

import numpy as np
import rasterio
from rasterio.transform import from_origin

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts/python"))
from urban_transitions import calculate
from check_grid import check


class TestUrbanTransitions(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = pathlib.Path(self.temp.name)

    def tif(self, name, array, transform=None):
        path = self.directory / name
        with rasterio.open(path, "w", driver="GTiff", height=array.shape[0],
                           width=array.shape[1], count=1, dtype="uint8",
                           crs="EPSG:32630",
                           transform=transform or from_origin(600000, 650000, 30, 30),
                           nodata=255) as dst:
            dst.write(array, 1)
        return path

    def test_counts_and_areas(self):
        before = self.tif("before.tif", np.array([[0, 1, 0], [1, 1, 255]], dtype=np.uint8))
        after = self.tif("after.tif", np.array([[0, 1, 1], [0, 1, 0]], dtype=np.uint8))
        mask = self.tif("mask.tif", np.ones((2, 3), dtype=np.uint8))
        result = calculate(before, after, self.directory / "result.tif", mask)
        self.assertEqual(result["counts"], {"0": 1, "1": 2, "2": 1, "3": 1, "255": 1})
        self.assertEqual(result["km2"]["gain"], 0.0009)
        self.assertEqual(result["km2"]["perte"], 0.0009)
        self.assertEqual(result["km2"]["solde_net"], 0.0)

    def test_grid_mismatch_refused(self):
        before = self.tif("before.tif", np.zeros((2, 2), dtype=np.uint8))
        after = self.tif("after.tif", np.zeros((2, 2), dtype=np.uint8),
                         from_origin(600030, 650000, 30, 30))
        self.assertTrue(check([before, after]))
        with self.assertRaises(ValueError):
            calculate(before, after, self.directory / "out.tif")

    def test_mask_excludes_cells(self):
        before = self.tif("before.tif", np.array([[0, 0]], dtype=np.uint8))
        after = self.tif("after.tif", np.array([[1, 1]], dtype=np.uint8))
        mask = self.tif("mask.tif", np.array([[1, 0]], dtype=np.uint8))
        result = calculate(before, after, self.directory / "out.tif", mask)
        self.assertEqual(result["counts"]["2"], 1)
        self.assertEqual(result["counts"]["255"], 1)

    def test_input_and_existing_output_are_preserved(self):
        before = self.tif("before.tif", np.zeros((2, 2), dtype=np.uint8))
        after = self.tif("after.tif", np.ones((2, 2), dtype=np.uint8))
        original = before.read_bytes()
        with self.assertRaises(FileExistsError):
            calculate(before, after, before)
        self.assertEqual(before.read_bytes(), original)
        out = self.directory / "existing.txt"
        out.write_text("preserve", encoding="utf-8")
        with self.assertRaises(FileExistsError):
            calculate(before, after, out)
        self.assertEqual(out.read_text(encoding="utf-8"), "preserve")


if __name__ == "__main__":
    unittest.main()

