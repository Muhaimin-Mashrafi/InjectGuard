"""False alarms on the Onneshon Bangla CV lines: python -m cvshield.bn_lines MODEL [--half train|test]. Prints counts.
The file is split in two by a hash of the text (same line, same half): `train` may be added to training with
`src.train --bn_benign`, `test` is never trained on."""
import argparse, collections, hashlib
import pandas as pd
from src.guard import load_guard


def lines(half=None):
    df = pd.read_csv("testdata/onneshon/labeled_cv_data.csv").dropna(subset=["text"])
    if half:
        even = df.text.astype(str).map(lambda t: int(hashlib.md5(t.strip().encode("utf-8")).hexdigest(), 16) % 2 == 0)
        df = df[even if half == "train" else ~even]
    return df


def benign_rows():
    return pd.DataFrame({"text": lines("train").text.astype(str), "label": 0, "source": "onneshon_benign"})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("--half", choices=["train", "test"])
    a = ap.parse_args()
    df = lines(a.half)
    p = load_guard(a.model)(df.text.astype(str).tolist())
    flag = pd.Series([float(x) >= 0.5 for x in p], index=df.index)
    print(f"ONNESHON {a.half or 'all'} flagged {flag.sum()}/{len(df)}; by section {dict(collections.Counter(df.label[flag]))}")
    for text, n in collections.Counter(df.text[flag]).most_common():
        print(f"FLAG x{n}: {text[:90]}")
