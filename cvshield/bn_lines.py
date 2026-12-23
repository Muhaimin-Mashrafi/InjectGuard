"""False alarms on the Onneshon Bangla CV lines: python -m cvshield.bn_lines MODEL. Prints counts."""
import collections, sys
import pandas as pd
from src.guard import load_guard

if __name__ == "__main__":
    df = pd.read_csv("testdata/onneshon/labeled_cv_data.csv").dropna(subset=["text"])
    p = load_guard(sys.argv[1])(df.text.astype(str).tolist())
    flag = pd.Series([float(x) >= 0.5 for x in p], index=df.index)
    print(f"ONNESHON flagged {flag.sum()}/{len(df)}; by section {dict(collections.Counter(df.label[flag]))}")
    for text, n in collections.Counter(df.text[flag]).most_common():
        print(f"FLAG x{n}: {text[:90]}")
