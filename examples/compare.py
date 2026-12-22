import numpy as np

from fabric.metrics import curve
from fabric.stats import bootstrap, permutation, mcnemar, holm


def compare(a, b, defect, ta, tb):
    def auc(x, labels):
        return curve(x[labels], x[~labels])[0]["auroc"]

    def difference(i):
        return auc(b[i], defect[i]) - auc(a[i], defect[i])

    def swap(change):
        return auc(np.where(change, a, b), defect) - auc(np.where(change, b, a), defect)

    interval = bootstrap(difference, defect)
    rank = permutation(swap, len(a))
    recall = mcnemar(a[defect] > ta, b[defect] > tb)
    normal = mcnemar(a[~defect] <= ta, b[~defect] <= tb)
    return interval, rank, recall, normal, holm([rank["p"], recall["p"], normal["p"]])
