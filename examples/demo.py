import numpy as np

from fabric.metrics import calibrate, evaluate
from fabric.size import by_size


def demo():
    rng = np.random.default_rng(17)
    calibration = rng.random((8, 64, 64))
    scores = rng.random((8, 64, 64))
    masks = np.zeros_like(scores, dtype=bool)
    for i, side in enumerate((10, 20, 25, 30)):
        masks[i, :side, :side] = True
    scores[masks] += .45
    thresholds = calibrate(calibration)
    return evaluate(scores, masks, thresholds), by_size(scores, masks, thresholds)
