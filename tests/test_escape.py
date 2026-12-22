import unittest

import numpy as np

from fabric.analysis import escape, match, tails


class Escape(unittest.TestCase):
    def test_levels(self):
        normal = np.arange(101.)
        defect = np.array([94., 95., 98., 99., 100., 101.])
        rows = escape(normal, defect)
        np.testing.assert_allclose([r["threshold"] for r in rows], [95, 99, 99.9, 100])
        self.assertEqual([r["below"] for r in rows], [1, 3, 4, 4])
        self.assertEqual([r["ties"] for r in rows], [1, 1, 0, 1])
        for r in rows:
            self.assertEqual(r["miss_rate"], tails(normal, defect, r["q"])["below"])

    def test_bank(self):
        bank = np.array([[0.], [10.]])
        _, normal = match(np.array([[1.], [8.]]), bank)
        _, defect = match(np.array([[9.], [2.], [4.]]), bank)
        row = escape(normal, defect, (1.,))[0]
        self.assertEqual(row["escape_rate"], 1 / 3)
        self.assertEqual(row["miss_rate"], 2 / 3)
