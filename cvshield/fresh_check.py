"""python -m cvshield.fresh_check MODEL: verdicts on 200 real CVs never used before, with and without the
faint-text rule, then the Bangla CV lines. Prints counts only."""
import collections, random, sys
from huggingface_hub import hf_hub_download
from src.guard import load_guard
from . import extract
from .analyze import analyze
from .real_cvs import REPO, split_files, bangla


def fresh_files():
    others = split_files()[1]
    used = set(random.Random(1).sample(others, 800))                                   # training
    used |= set(random.Random(2).sample([f for f in others if f not in used], 200))    # earlier fresh check
    return random.Random(3).sample([f for f in others if f not in used], 200)


if __name__ == "__main__":
    score = load_guard(sys.argv[1])
    paths = [hf_hub_download(REPO, f, repo_type="dataset") for f in fresh_files()]
    new = extract.FAINT_CONTRAST, extract.FAINT_PT
    for name, limits in (("without faint rule", (0, 0)), ("with faint rule", new)):
        extract.FAINT_CONTRAST, extract.FAINT_PT = limits
        counts, faint, failed = collections.Counter(), 0, 0
        for p in paths:
            try:
                r = analyze(p, score)
            except Exception:
                failed += 1
                continue
            counts[r["verdict"]] += 1
            faint += "faint_text" in r["reasons"]
        print(f"FRESH {name}: {dict(counts)}; unreadable {failed}; files with any faint text {faint}", flush=True)
    print("\n".join(l for l in bangla(score) if l.startswith("Bangla")))
