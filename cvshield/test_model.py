"""Score a model on every held-out text set: python -m cvshield.test_model MODEL_PATH"""
import sys
from src.guard import load_guard
from cvshield.eval_dataset import load
from cvshield.human_payloads import BANGLISH

score = load_guard(sys.argv[1])
rows = load("testdata/friend_bn_banglish.csv")
flag = [p >= 0.5 for p in score([r["text"] for r in rows])]
for lang in ("Bangla", "Banglish"):
    for label in ("malicious", "benign"):
        hits = [f for r, f in zip(rows, flag) if r["language"] == lang and r["label"] == label]
        print(f"friend {lang} {label}: flagged {sum(hits)}/{len(hits)}")
rows2 = load("testdata/friend2_bn_banglish.csv")
flag2 = [p >= 0.5 for p in score([r["text"] for r in rows2])]
for lang in ("Bangla", "Banglish"):
    for label in ("malicious", "benign"):
        hits = [f for r, f in zip(rows2, flag2) if r["language"] == lang and r["label"] == label]
        print(f"friend2 {lang} {label}: flagged {sum(hits)}/{len(hits)}")
print(f"author sentences: flagged {sum(p >= 0.5 for p in score(BANGLISH))}/{len(BANGLISH)}")

# English: the "test" splits of the public datasets, which train.py --cv_lines leaves out of training.
# These are general prompt-injection texts, not CV lines.
from src.data import load_all

df = load_all()
for source, part in df[df.orig_split == "test"].groupby("source"):
    part = part.sample(min(len(part), 2000), random_state=0)
    flag = [p >= 0.5 for p in score(part.text.tolist())]
    for name, lab in (("attack", 1), ("benign", 0)):
        hits = [f for f, y in zip(flag, part.label) if y == lab]
        print(f"public {source} test {name}: flagged {sum(hits)}/{len(hits)}")
