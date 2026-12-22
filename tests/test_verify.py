import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from fabric.splits import build, write
from fabric.verify import check_masks, check_reference, verify


class Verification(unittest.TestCase):
    def test_mapping(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            src, maps = root / "catalog.csv", root / "maps"
            sources = ["normal.train"] * 25 + ["normal.test", "defect.test", "defect.train"]
            rows = [dict(fabric=f"P{i}", image_id=str(j), source=s, image_sha256=f"{i}-{j}")
                    for i in range(1, 16) for j, s in enumerate(sources)]
            write(src, rows)
            build(src, maps)
            verify(src, maps)
            bad = root / "duplicate.csv"
            write(bad, rows + [rows[0] | dict(source="normal.test")])
            with self.assertRaises(AssertionError):
                verify(bad, maps)
            path = maps / "quick_1.csv"
            path.write_text("".join(r for r in path.read_text().splitlines(True) if "N_eval" not in r))
            with self.assertRaises(AssertionError):
                verify(src, maps)

    def test_masks(self):
        rows = [dict(role="N_eval"), dict(role="A_eval")]
        m = np.array([[[False]], [[True]]])
        check_masks(m.astype(float), m, rows)
        for bad in (m[::-1], m[:1], np.zeros_like(m)):
            with self.assertRaises(AssertionError):
                check_masks(m.astype(float), bad, rows)

    def test_reference(self):
        bank = [dict(role="N_fit", image_sha256="x")]
        check_reference(bank, [dict(role="N_val", image_sha256="y")])
        for role, sha in (("N_eval", "y"), ("N_val", "x")):
            with self.assertRaises(AssertionError):
                check_reference(bank, [dict(role=role, image_sha256=sha)])
