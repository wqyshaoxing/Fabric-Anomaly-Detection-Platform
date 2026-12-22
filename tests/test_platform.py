import unittest

import numpy as np
from PIL import Image
from pathlib import Path
from tempfile import TemporaryDirectory

from fabric import analysis as a
from fabric.data import load, select
from fabric.metrics import calibrate, curve, pixels, top
from fabric.size import by_size
from examples.demo import demo


class Platform(unittest.TestCase):
    def test_ties(self):
        result, _, _ = curve(np.ones(2), np.ones(3))
        self.assertEqual(result["auroc"], .5)
        self.assertEqual(result["ap"], .4)
        self.assertEqual(result["fpr95"], 1)
        mask = np.array([[[True, False]]])
        r = pixels(np.ones(mask.shape), mask)
        self.assertAlmostEqual(r["aupro30"], .15)
        self.assertAlmostEqual(r["aupro05"], .025)

    def test_fpr(self):
        r, _, _ = curve(np.arange(20), np.array([0, 1, 2, 3]))
        self.assertEqual(r["fpr90"], .5)
        self.assertEqual(r["fpr95"], .75)
        self.assertEqual(r["recall95"], .95)

    def test_size(self):
        mask = np.zeros((2, 1, 4000), bool)
        for i, n in enumerate([100, 101, 400, 401, 800, 801]):
            start = [0, 110, 220, 630, 1040, 1850][i]
            mask[0, 0, start:start+n] = True
        rows = by_size(mask.astype(float), mask, (.5, .5))
        self.assertEqual([r["regions"] for r in rows], [1, 2, 2, 1])
        self.assertEqual([r["images"] for r in rows], [0, 0, 0, 1])
        for r in rows:
            self.assertAlmostEqual(r["aupro30"], 1)

    def test_equal_regions(self):
        mask = np.array([[[1, 0, 1, 1], [0, 0, 0, 1]]], bool)
        score = np.where(mask, 0., .5)
        score[0, 0, 0] = 1
        self.assertEqual(pixels(score, mask)["aupro05"], .5)
        np.testing.assert_equal(a.coverage(score[0] > .8, mask[0]), [1, 0])

    def test_demo(self):
        r, rows = demo()
        for key in ("aupro05", "aupro30"):
            self.assertAlmostEqual(np.mean([row[key] for row in rows]), r["pixel"][key])
        self.assertEqual(top(np.arange(101).reshape(1, 1, 101))[0], 99.5)
        self.assertEqual(calibrate(np.ones((2, 4, 4))), (1, 1))

    def test_analysis(self):
        c = np.array([[0., 0.], [1., 1.]])
        pair = a.paired(c, c[::-1], c)
        np.testing.assert_equal(pair["drop"], [1., 1.])
        np.testing.assert_equal(a.support(np.array([[1, 1], [0, 1]]), 3)["images"], [1, 2, 0])
        parts = a.channels(c)
        self.assertAlmostEqual(parts["diagonal"] + parts["joint"], c.mean(1).var())
        self.assertEqual(a.field([(3, 1, 1), (2, 2, 1)] * 4), (46, 16))
        np.testing.assert_allclose(a.score_map(np.ones((2, 2)), (4, 4)), 1)

    def test_data(self):
        self.assertEqual([len(select("examples/manifest.csv", "P14", "N_fit", p))
                          for p in ("quick", "large", "full")], [1, 3, 3])
        self.assertEqual(select("examples/manifest.csv", "P14", "A_eval", "quick"), [])
        with TemporaryDirectory() as d:
            Image.new("L", (3, 2), 255).save(Path(d) / "a.png")
            x, m = load(d, dict(image="a.png", mask="a.png"))
            self.assertEqual(x.shape, (2, 3, 3))
            self.assertEqual(m.sum(), 6)
