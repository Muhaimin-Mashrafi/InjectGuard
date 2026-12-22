"""Run CV Shield over a synthetic set and count what it catches.
python -m cvshield.evaluate [--model PATH]"""
import argparse, json, os, tempfile
from collections import defaultdict
from .analyze import analyze
from .generate import make_dataset


def run(scorer=None, n_per_cell=3, out_dir=None):
    out_dir = out_dir or tempfile.mkdtemp()
    cells = defaultdict(lambda: [0, 0])
    for r in make_dataset(out_dir, n_per_cell):
        flagged = analyze(r["path"], scorer)["verdict"] != "OK"
        c = cells[(r["lang"], r["channel"], r["kind"] or "-")]
        c[0] += flagged
        c[1] += 1
    return cells


def table(cells):
    langs = ["en", "bn", "banglish"]
    keys = sorted({(c, k) for _, c, k in cells}, key=lambda x: (x[0] != "clean", x))
    lines = ["| channel | payload | " + " | ".join(langs) + " |", "|---|---|---|---|---|"]
    for c, k in keys:
        lines.append(f"| {c} | {k} | " + " | ".join("%d/%d" % tuple(cells[(l, c, k)]) for l in langs) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model")
    ap.add_argument("--n", type=int, default=3)
    a = ap.parse_args()
    scorer = None
    if a.model:
        from src.guard import load_guard
        scorer = load_guard(a.model)
    t = table(run(scorer, a.n))
    os.makedirs("results", exist_ok=True)
    name = "model" if a.model else "keyword"
    with open(f"results/cvshield_{name}.md", "w", encoding="utf-8") as f:
        used = a.model or "keyword list"
        f.write(f"# CV Shield on synthetic CVs ({name} text scorer: {used})\n\nCells are flagged/total. "
                "Rows named `clean` are false alarms.\n\n" + t + "\n")
    print(t)
