import numpy as np

from .metrics import area, components, curve, top


def by_size(scores, masks, thresholds, cuts=(100, 400, 800)):
    ti, tp = thresholds
    image = top(scores)
    sizes, peaks = [], []
    for mask in masks:
        ids = components(mask)[mask]
        counts = np.bincount(ids, minlength=1)[1:]
        sizes.append(counts[ids - 1])
        peaks.append(counts.max(initial=0))
    peaks = np.array(peaks)
    sizes = np.concatenate(sizes)
    positive = scores[masks]
    _, x, group = curve(positive, scores[~masks])
    normal = image[peaks == 0]
    rows = []
    for lo, hi in zip((0, *cuts), (*cuts, np.inf)):
        take = (sizes > lo) & (sizes <= hi)
        selected = image[(peaks > lo) & (peaks <= hi)]
        row = dict(min_area=lo + 1, max_area=None if hi == np.inf else hi,
                   images=len(selected), pixels=int(take.sum()), regions=0)
        if selected.size and normal.size:
            rank, _, _ = curve(selected, normal)
            row.update(image=rank, image_recall=(selected > ti).mean())
        if take.any():
            w = 1 / sizes[take]
            hits = np.bincount(group[take], weights=w, minlength=group.max() + 1)[::-1].cumsum()
            pro = np.repeat(np.r_[0., hits / w.sum()], 2)
            alarm = positive[take] > tp
            row.update(regions=round(w.sum()), pixel_recall=alarm.mean(),
                       pro=np.average(alarm, weights=w),
                       aupro05=area(x, pro, .05), aupro30=area(x, pro, .30))
        rows.append(row)
    return rows
