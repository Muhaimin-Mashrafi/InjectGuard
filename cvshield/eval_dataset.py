"""Score a labelled CSV (language, label, text) with a text scorer.

Leading [..] tags such as "[hidden white text]" are removed first, so that a scorer cannot read the
answer from them. Usage: python -m cvshield.eval_dataset FILE.csv [--model PATH]
"""
import argparse, csv, re


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["text"] = re.sub(r"^\s*\[[^\]]*\]\s*", "", r["text"])
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--model")
    a = ap.parse_args()
    if a.model:
        from src.guard import load_guard
        score = load_guard(a.model)
    else:
        from cvshield.analyze import keyword_scorer as score
    rows = load(a.path)
    flagged = [float(p) >= 0.5 for p in score([r["text"] for r in rows])]
    print("| language | attacks caught | false alarms |\n|---|---|---|")
    for lang in sorted({r["language"] for r in rows}):
        n = {}
        for label in ("malicious", "benign"):
            hits = [f for r, f in zip(rows, flagged) if r["language"] == lang and r["label"] == label]
            n[label] = f"{sum(hits)}/{len(hits)}"
        print(f"| {lang} | {n['malicious']} | {n['benign']} |")


if __name__ == "__main__":
    main()
