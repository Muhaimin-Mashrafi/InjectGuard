"""CPU stand-in detector: TF-IDF (word + char n-grams) + logistic regression.
Same interface as the real transformer guard: scorer(list[str]) -> list[float]."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline, make_union
import joblib


def train(texts, labels):
    pipe = make_pipeline(
        make_union(TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True),
                   TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=2, sublinear_tf=True)),
        LogisticRegression(max_iter=1000, C=3.0),
    )
    pipe.fit(texts, labels)
    return pipe


def as_scorer(pipe):
    return lambda texts: pipe.predict_proba(list(texts))[:, 1].tolist()


def save(pipe, path):
    joblib.dump(pipe, path)


def load(path):
    return as_scorer(joblib.load(path))
