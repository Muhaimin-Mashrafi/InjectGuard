"""Metrics. The key one is TPR at a fixed false-positive rate (FPR budget)."""
import numpy as np
from sklearn.metrics import roc_auc_score


def threshold_at_fpr(benign_scores, fpr_budget=0.02):
    """Smallest threshold such that at most `fpr_budget` of benign items score >= it."""
    s = np.sort(np.asarray(benign_scores))
    k = int(np.ceil((1 - fpr_budget) * len(s))) - 1
    k = min(max(k, 0), len(s) - 1)
    # strictly above the k-th benign score -> at most fpr_budget benign flagged
    return float(np.nextafter(s[k], np.inf))


def evaluate(scores, labels, threshold):
    scores, labels = np.asarray(scores), np.asarray(labels)
    pred = scores >= threshold
    pos, neg = labels == 1, labels == 0
    tpr = float(pred[pos].mean()) if pos.any() else float("nan")
    fpr = float(pred[neg].mean()) if neg.any() else float("nan")
    auroc = float(roc_auc_score(labels, scores)) if pos.any() and neg.any() else float("nan")
    return {"tpr": tpr, "fpr": fpr, "auroc": auroc, "threshold": float(threshold)}
