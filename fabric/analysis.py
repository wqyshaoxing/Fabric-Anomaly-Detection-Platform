import numpy as np
from scipy.spatial.distance import cdist
from scipy.ndimage import gaussian_filter, zoom

from .metrics import components


def score_map(grid, size=(512, 512), sigma=8):
    scores = zoom(grid.astype(float), np.divide(size, grid.shape),
                  order=1, grid_mode=True, mode="nearest")
    return gaussian_filter(scores, sigma, mode="reflect")


def match(features, centers):
    d = cdist(features, centers, "sqeuclidean") / features.shape[1]
    return d.argmin(1), d.min(1)


def escape(normal, defect, levels=(.95, .99, .999, 1.)):
    rows = []
    for q, threshold in zip(levels, np.quantile(normal, levels)):
        below = np.count_nonzero(defect < threshold)
        ties = np.count_nonzero(defect == threshold)
        rows.append(dict(q=q, threshold=threshold, normal_count=normal.size,
                         defect_count=defect.size, below=below, ties=ties,
                         escape_rate=below / defect.size,
                         miss_rate=(below + ties) / defect.size))
    return rows


def paired(clean, changed, centers):
    old, base = match(clean, centers)
    new, free = match(changed, centers)
    locked = np.square(changed - centers[old]).mean(1)
    return dict(response=np.square(changed - clean).mean(1), base=base,
                locked=locked, free=free, switched=old != new, drop=locked - free)


def support(ids, k):
    counts = np.array([np.bincount(row.ravel(), minlength=k) for row in ids])
    n = counts.sum(0)
    p = n[n > 0] / n.sum()
    return dict(count=n, empty=(n == 0).mean(), effective_k=np.exp(-p @ np.log(p)),
                images=(counts > 0).sum(0), per_image=counts)


def improvement(loss):
    return -np.diff(loss) / np.asarray(loss[:-1])


def field(layers):
    width = stride = 1
    for kernel, step, dilation in layers:
        width += (kernel - 1) * dilation * stride
        stride *= step
    return width, stride


def radius(energy, center, fraction=.9):
    y, x = np.indices(energy.shape)
    r = np.hypot(y - center[0], x - center[1]).ravel()
    order = r.argsort()
    total = energy.ravel()[order].cumsum()
    return r[order[total.searchsorted(fraction * total[-1])]]


def channels(x):
    c = np.cov(x, rowvar=False, ddof=0)
    diag = c.trace()
    return dict(diagonal=diag / c.size, joint=(c.sum() - diag) / c.size,
                participation=diag**2 / np.square(c).sum())


def quantiles(values):
    levels = (.0001, .001, .01, .05, .10, .25, .50, .75, .90, .95, .99, .999, .9999)
    return dict(zip(levels, np.quantile(values, levels)))


def tails(normal, defect, q=.99):
    high, median = np.quantile(normal, [q, .5])
    low = np.quantile(defect, 1 - q)
    return dict(cv=normal.std() / normal.mean(), tail_ratio=high / median,
                high=high, low=low, gap=low - high, ratio=low / high,
                overlap=max(0., high - low), below=(defect <= high).mean(),
                above=(normal > low).mean())


def coverage(alarm, mask):
    ids = components(mask)
    return np.bincount(ids.ravel(), weights=alarm.ravel())[1:] / np.bincount(ids.ravel())[1:]


def reduction(before, after, query):
    return dict(rate=query.mean(), relative=1 - after[query].sum() / before[query].sum(),
                gated=before[~query].sum() / before.size,
                bank=(before - after)[query].sum() / before.size)


def interaction(a1, a2, b1, b2):
    return a2 - a1, b2 - b1, (a2 - a1) - (b2 - b1)


def cost(centers, grids, batch, seconds):
    return dict(bytes=centers.nbytes, coordinates=grids * centers.size,
                images_per_second=batch / seconds, batch_seconds=seconds)
