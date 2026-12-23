"""A small text classifier that trains on a CPU: character n-grams + logistic regression.
python -m cvshield.baseline [--no-real-benign]  ->  results/baseline*.joblib
Same training data as the transformer model (public English splits without their test part,
AI-written CV lines, and optionally text from real CVs outside the test sample)."""
import argparse
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline


def fit(df):
    model = make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), min_df=2, max_features=300_000, sublinear_tf=True),
        LogisticRegression(C=10, max_iter=2000))
    model.fit(df.text.astype(str), df.label)
    return model


def main():
    from src.data import load_all, remove_overlap
    from cvshield.train_data import build
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-real-benign", action="store_true")
    a = ap.parse_args()
    df = load_all()
    train, _ = remove_overlap(df[df.orig_split != "test"], df[df.orig_split == "test"])
    train = train.sample(min(len(train), 30000), random_state=0)
    parts = [train, build()]
    if not a.no_real_benign:
        from cvshield.real_cvs import benign_lines
        parts.append(benign_lines())
        print("real CV benign rows:", len(parts[-1]))
    data = pd.concat(parts, ignore_index=True)
    out = "results/baseline_noreal.joblib" if a.no_real_benign else "results/baseline.joblib"
    joblib.dump(fit(data), out)
    print("saved", out, "rows", len(data))


if __name__ == "__main__":
    main()
