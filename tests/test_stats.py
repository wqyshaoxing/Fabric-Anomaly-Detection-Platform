import unittest

import numpy as np

from fabric.stats import bootstrap, permutation, mcnemar, holm


class Stats(unittest.TestCase):
    def test_bootstrap(self):
        s = np.array([0, 0, 1, 1, 1])
        r = bootstrap(lambda i: s[i].mean(), s, 20)
        self.assertEqual(r, dict(effect=.6, low=.6, high=.6))

    def test_permutation(self):
        r = permutation(lambda change: 0., 10, 20)
        self.assertEqual(r["p"], 1.)

    def test_mcnemar(self):
        a = np.zeros(6, bool)
        self.assertEqual(mcnemar(a, ~a), dict(gain=6, loss=0, p=.03125))
        self.assertEqual(mcnemar(a, a)["p"], 1.)

    def test_holm(self):
        np.testing.assert_allclose(holm([.04, .01, .03, .8]), [.09, .04, .09, .8])
