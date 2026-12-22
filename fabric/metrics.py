import numpy as np
from scipy.ndimage import label


def components(mask):
    return label(mask, np.ones((3, 3)))[0]


def weights(masks):
    parts = []
    for mask in masks:
        ids = components(mask)[mask]
        parts.append(1 / np.bincount(ids)[ids])
    return np.concatenate(parts)


def curve(positive, negative):
    scores, group, count = np.unique(positive, return_inverse=True, return_counts=True)
    bg = np.sort(negative, axis=None)
    before = bg.size - bg.searchsorted(scores, side="right")[::-1]
    after = bg.size - bg.searchsorted(scores)[::-1]
    tp = count[::-1].cumsum()
    recall = tp / tp[-1]
    fpr = after / bg.size
    result = dict(auroc=1 - np.average((before + after) / (2 * bg.size), weights=count[::-1]),
                  ap=np.average(tp / (tp + after), weights=count[::-1]),
                  prevalence=tp[-1] / (tp[-1] + bg.size))
    for target in (90, 95):
        i = recall.searchsorted(target / 100)
        result[f"fpr{target}"] = fpr[i]
        result[f"recall{target}"] = recall[i]
    for key, budget in (("001", .001), ("01", .01), ("05", .05)):
        i = fpr.searchsorted(budget, side="right")
        result["tpr" + key] = np.r_[0., recall][i]
        result["used_fpr" + key] = np.r_[0., fpr][i]
    x = np.r_[0., np.column_stack((before, after)).ravel() / bg.size, 1.]
    return result, x, group


def area(x, y, limit):
    i = x.searchsorted(limit)
    end = np.interp(limit, x[i-1:i+1], y[i-1:i+1])
    return np.trapezoid(np.r_[y[:i], end], np.r_[x[:i], limit]) / limit


def pixels(scores, masks):
    result, x, group = curve(scores[masks], scores[~masks])
    hits = np.bincount(group, weights=weights(masks))[::-1].cumsum()
    pro = np.repeat(np.r_[0., hits / hits[-1]], 2)
    return result | dict(aupro30=area(x, pro, .30), aupro05=area(x, pro, .05))


def top(maps):
    flat = maps.reshape(len(maps), -1)
    n = int(np.ceil(flat.shape[1] * .01))
    return np.partition(flat, -n, axis=1)[:, -n:].mean(axis=1)


def calibrate(normal, q=.99):
    return np.quantile(top(normal), q), np.quantile(normal, q)


def evaluate(scores, masks, thresholds):
    ti, tp = thresholds
    defect = masks.any(axis=(1, 2))
    image = top(scores)
    rank, _, _ = curve(image[defect], image[~defect])
    alarm = scores > tp
    return dict(image=rank, pixel=pixels(scores, masks),
                image_fpr=(image[~defect] > ti).mean(),
                image_recall=(image[defect] > ti).mean(),
                normal_pixel_fpr=alarm[~defect].mean(),
                background_fpr=alarm[defect][~masks[defect]].mean(),
                pixel_recall=alarm[masks].mean())
