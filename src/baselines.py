"""Score texts with pre-trained detectors. Each returns P(injection) per text.

The positive label is auto-detected from the model's own id2label config and PRINTED,
so you can verify it. Override with positive_label if the guess is wrong. Some models are gated
(need a Hugging Face login/accept terms): if loading fails, skip that baseline.
"""
BASELINES = {
    "protectai_deberta": {"model": "protectai/deberta-v3-base-prompt-injection", "positive_label": None},
    "qualifire_sentinel": {"model": "qualifire/prompt-injection-sentinel", "positive_label": None},
}
POS_WORDS = ("inject", "jailbreak", "malicious", "unsafe", "attack", "harmful")


def detect_positive(id2label, override=None):
    if override:
        return override
    labels = list(id2label.values())
    hits = [l for l in labels if any(w in str(l).lower() for w in POS_WORDS)]
    if len(hits) == 1:
        return hits[0]
    if len(labels) == 2 and "LABEL_1" in labels:
        return "LABEL_1"
    raise ValueError(f"cannot tell which label means injection from {labels}; set positive_label")


def make_scorer(name, batch_size=32, max_length=512):
    from transformers import pipeline
    import torch
    cfg = BASELINES[name]
    clf = pipeline("text-classification", model=cfg["model"], truncation=True,
                   max_length=max_length, top_k=None, device=0 if torch.cuda.is_available() else -1)
    pos = detect_positive(clf.model.config.id2label, cfg["positive_label"])
    print(f"[{name}] labels={list(clf.model.config.id2label.values())} -> positive = '{pos}'")

    def score(texts):
        out = []
        for i in range(0, len(texts), batch_size):
            for res in clf(texts[i:i + batch_size]):
                out.append(float({r["label"]: r["score"] for r in res}[pos]))
        return out
    return score
