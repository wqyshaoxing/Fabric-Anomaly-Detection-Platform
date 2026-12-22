import unittest

import numpy as np
from scipy.ndimage import label

from fabric.analysis import tails, quantiles
from fabric.metrics import pixels


def sweep(s, m):
    regions = []
    for image, mask in zip(s, m):
        ids, n = label(mask, np.ones((3, 3)))
        regions.extend(image[ids == k] for k in range(1, n + 1))
    points = [(0., 0., 0.)]
    for t in np.unique(s)[::-1]:
        points.append(((s[~m] >= t).mean(), (s[m] >= t).mean(),
                       np.mean([(r >= t).mean() for r in regions])))
    return np.array(points).T


class Curves(unittest.TestCase):
    def test_sweep(self):
        rng = np.random.default_rng(42)
        for _ in range(50):
            s = rng.integers(0, 12, (3, 8, 8))
            m = rng.random(s.shape) < .2
            x, y, pro = sweep(s, m)
            r = pixels(s, m)
            self.assertAlmostEqual(r["auroc"], np.trapezoid(y, x))
            tp = y[1:] * m.sum()
            self.assertAlmostEqual(r["ap"], np.diff(y) @ (tp / (tp + x[1:] * (~m).sum())))
            for q in (90, 95):
                self.assertEqual(r[f"fpr{q}"], x[y >= q / 100].min())
            for name, q in (("001", .001), ("01", .01), ("05", .05)):
                self.assertEqual(r["tpr" + name], y[x <= q].max())
            for name, q in (("05", .05), ("30", .30)):
                total = 0
                for left, right, a, b in zip(x, x[1:], pro, pro[1:]):
                    if right > left and left < q:
                        dx = min(right, q) - left
                        total += dx * (a + .5 * dx * (b - a) / (right - left))
                self.assertAlmostEqual(r["aupro" + name], total / q)

    def test_tails(self):
        n = np.arange(1., 102.)
        out = tails(n, n + 80)
        self.assertAlmostEqual(out["gap"], -18)
        self.assertEqual(out["overlap"], 18)
        self.assertEqual(out["below"], 20 / 101)
        self.assertEqual(out["above"], 19 / 101)
        self.assertEqual(quantiles(n)[.5], 51)
