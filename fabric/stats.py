import numpy as np
from scipy.stats import binomtest


def bootstrap(delta, strata, repeats=2000, seed=17, confidence=.95):
    rng = np.random.default_rng(seed)
    groups = [np.flatnonzero(strata == s) for s in np.unique(strata)]
    draws = [delta(np.concatenate([rng.choice(g, len(g)) for g in groups]))
             for _ in range(repeats)]
    tail = (1 - confidence) / 2
    lo, hi = np.quantile(draws, [tail, 1 - tail])
    return dict(effect=delta(np.arange(len(strata))), low=lo, high=hi)


def permutation(delta, n, repeats=9999, seed=17):
    rng = np.random.default_rng(seed)
    effect = delta(np.zeros(n, bool))
    extreme = sum(abs(delta(rng.random(n) < .5)) >= abs(effect) for _ in range(repeats))
    return dict(effect=effect, p=(extreme + 1) / (repeats + 1))


def mcnemar(a, b):
    gain = np.count_nonzero(b & ~a)
    loss = np.count_nonzero(a & ~b)
    p = binomtest(gain, gain + loss).pvalue if gain + loss else 1.
    return dict(gain=gain, loss=loss, p=p)


def holm(p):
    order = np.argsort(p)
    adjusted = np.sort(p) * np.arange(len(p), 0, -1)
    return np.minimum(1., np.maximum.accumulate(adjusted))[order.argsort()]
