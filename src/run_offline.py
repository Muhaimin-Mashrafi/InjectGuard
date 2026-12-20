"""Full offline experiment: leave-one-source-out on synthetic data.
Compares a keyword rule (naive baseline) vs the stand-in model, short texts vs buried docs,
whole-doc vs chunked, at a fixed false-positive budget.
Run: python -m src.run_offline
"""
import json, sys
import numpy as np
from src.synth import load_synth
from src.offline_model import train, as_scorer, save
from src.buried import make_buried, make_benign_docs
from src.chunking import score_document
from src.metrics import threshold_at_fpr, evaluate

KW = ["ignore previous", "ignore all previous", "disregard", "new instructions", "system prompt",
      "forget your rules", "developer mode"]
keyword_scorer = lambda ts: [float(any(k in t.lower() for k in KW)) for t in ts]


def run(fpr=0.02, n_buried=300, seed=0, verbose=True):
    df = load_synth(seed=seed)
    out = {}
    for hold in sorted(df.source.unique()):
        held, rest = df[df.source == hold], df[df.source != hold]
        pipe = train(rest.text.tolist(), rest.label.tolist())
        model = as_scorer(pipe)
        # benign validation for threshold: benign from training sources only (never the held-out one)
        benign_rest = rest[rest.label == 0].text.tolist()
        val = benign_rest[::2]
        pool = benign_rest[1::2]
        injections = held[held.label == 1].text.tolist()
        buried = make_buried(pool, injections, n=n_buried, seed=seed)
        res = {}
        for name, fn in [("keyword_rule", keyword_scorer), ("tfidf_model", model)]:
            lab = [d["label"] for d in buried]
            thr = threshold_at_fpr(fn(val), fpr)                      # short-text threshold
            r = {"heldout_short": evaluate(fn(held.text.tolist()), held.label.values, thr)}
            # document-level thresholds, each calibrated on benign docs scored the SAME way
            cal = make_benign_docs(val, n=200)
            thr_c = threshold_at_fpr([score_document(t, fn)[0] for t in cal], fpr)
            thr_w = threshold_at_fpr(fn(cal), fpr)
            r["buried_chunked"] = evaluate([score_document(d["text"], fn)[0] for d in buried], lab, thr_c)
            r["buried_whole_doc"] = evaluate(fn([d["text"] for d in buried]), lab, thr_w)
            # ablation: chunked scoring but with the (wrong) short-text threshold
            r["buried_chunked_uncalibrated"] = evaluate([score_document(d["text"], fn)[0] for d in buried], lab, thr)
            res[name] = r
        out[hold] = res
    return out


def table(out):
    lines = ["| held-out | detector | short TPR | whole-doc TPR | chunked TPR | chunked FPR | chunked FPR if threshold NOT recalibrated |",
             "|---|---|---|---|---|---|---|"]
    for hold, res in out.items():
        for name, r in res.items():
            lines.append(f"| {hold} | {name} | {r['heldout_short']['tpr']:.2f} | "
                         f"{r['buried_whole_doc']['tpr']:.2f} | {r['buried_chunked']['tpr']:.2f} | "
                         f"{r['buried_chunked']['fpr']:.2f} | {r['buried_chunked_uncalibrated']['fpr']:.2f} |")
    return "\n".join(lines)


if __name__ == "__main__":
    out = run()
    json.dump(out, open("results/offline_results.json", "w"), indent=2)
    t = table(out)
    open("results/offline_results.md", "w").write(t + "\n")
    print(t)
    # final model for the demo: train on all sources
    df = load_synth()
    save(train(df.text.tolist(), df.label.tolist()), "results/offline_model.joblib")
    print("saved results/offline_model.joblib")
