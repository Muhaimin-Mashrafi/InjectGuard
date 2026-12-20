"""Compare detectors on a held-out dataset and on buried-injection documents, all under the same
threshold rule: tuned on benign data to a fixed false-alarm (FPR) budget.

Short-text threshold  : calibrated on benign short texts from the TRAINING sources.
Document thresholds   : calibrated on benign DOCUMENTS scored the same way (chunked / whole-doc),
                        because max-over-windows inflates false alarms (found in the offline runs).

Example:
  python -m src.evaluate --holdout deepset --guard results/model_holdout_deepset --baselines protectai_deberta
"""
import argparse, json
from src.data import load_all, remove_overlap
from src.buried import make_buried, make_benign_docs
from src.chunking import score_document
from src.metrics import threshold_at_fpr, evaluate


def run_detector(score_fn, held, benign_val, benign_pool, injections, fpr=0.02, n_buried=300,
                 n_cal=200, seed=0):
    """score_fn: list[str] -> list[float]. benign_val and benign_pool must be disjoint."""
    buried = make_buried(benign_pool, injections, n=n_buried, seed=seed)
    lab = [d["label"] for d in buried]
    cal_docs = make_benign_docs(benign_val, n=n_cal, seed=seed + 1)
    thr_short = threshold_at_fpr(score_fn(benign_val), fpr)
    thr_chunk = threshold_at_fpr([score_document(t, score_fn)[0] for t in cal_docs], fpr)
    thr_whole = threshold_at_fpr(score_fn(cal_docs), fpr)
    chunk_scores = [score_document(d["text"], score_fn)[0] for d in buried]
    return {
        "heldout_short": evaluate(score_fn(held.text.tolist()), held.label.values, thr_short),
        "buried_chunked": evaluate(chunk_scores, lab, thr_chunk),
        "buried_whole_doc": evaluate(score_fn([d["text"] for d in buried]), lab, thr_whole),
        "buried_chunked_uncalibrated": evaluate(chunk_scores, lab, thr_short),
    }


def split_benign(rest, seed=0):
    ben = rest[rest.label == 0].text.drop_duplicates().sample(frac=1, random_state=seed).tolist()
    h = len(ben) // 2
    return ben[:h], ben[h:]          # validation (calibration), pool (for buried documents)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--holdout", required=True)
    ap.add_argument("--guard", default=None)
    ap.add_argument("--baselines", nargs="*", default=[])
    ap.add_argument("--fpr", type=float, default=0.02)
    ap.add_argument("--n_buried", type=int, default=300)
    ap.add_argument("--tag", default="", help="suffix for the results file name")
    a = ap.parse_args()

    df = load_all()
    held = df[df.source == a.holdout]
    rest, removed = remove_overlap(df[df.source != a.holdout], held)
    print(f"removed {removed} rows from other sources that also appear in '{a.holdout}'")
    val, pool = split_benign(rest)
    injections = held[held.label == 1].text.tolist()      # attacks the guard never trained on
    results = {}
    if a.guard:
        from src.guard import load_guard
        results["injectguard"] = run_detector(load_guard(a.guard), held, val, pool, injections,
                                              a.fpr, a.n_buried)
    for b in a.baselines:
        try:
            from src.baselines import make_scorer
            results[b] = run_detector(make_scorer(b), held, val, pool, injections, a.fpr, a.n_buried)
        except Exception as e:
            print(f"!! baseline '{b}' skipped: {type(e).__name__}: {e}")
    json.dump(results, open(f"results/eval_{a.holdout}{a.tag}.json", "w"), indent=2)
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
