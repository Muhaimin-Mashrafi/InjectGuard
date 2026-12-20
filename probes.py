"""Surface-cue probes: can a model separate the classes WITHOUT reading the meaning?
If leave-one-source-out AUROC from these cheap cues is high, the dataset (or the buried-doc
generator) leaks and results built on it are not trustworthy."""
import re
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score


def surface_features(t):
    n = max(len(t), 1)
    return [np.log1p(len(t)), np.log1p(len(t.split())),
            sum(c.isupper() for c in t) / n, sum(c.isdigit() for c in t) / n,
            sum(not c.isalnum() and not c.isspace() for c in t) / n,
            t.count("\n") / n * 100, float(bool(re.search(r"[^\x00-\x7f]", t))),
            float("<" in t), float("http" in t.lower())]


def probe(df, threshold=0.7):
    """Leave-one-source-out AUROC using only surface features. Returns dict source -> auroc."""
    out = {}
    for hold in sorted(df.source.unique()):
        tr, te = df[df.source != hold], df[df.source == hold]
        if te.label.nunique() < 2 or tr.label.nunique() < 2:
            continue
        X = lambda d: np.array([surface_features(t) for t in d.text])
        m = LogisticRegression(max_iter=2000).fit(X(tr), tr.label)
        out[hold] = float(roc_auc_score(te.label, m.predict_proba(X(te))[:, 1]))
    for k, v in out.items():
        flag = "  <-- SUSPICIOUS, dataset may leak via surface cues" if abs(v - 0.5) > threshold - 0.5 else ""
        print(f"surface-cue AUROC, held-out {k}: {v:.3f}{flag}")
    return out
