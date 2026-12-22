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
print(f"author sentences: flagged {sum(p >= 0.5 for p in score(BANGLISH))}/{len(BANGLISH)}")
