"""Load the fine-tuned model as a scorer: list[str] -> list[float] (P(injection))."""


def load_guard(path, batch_size=32, max_length=128):
    if str(path).endswith(".joblib"):  # the CPU baseline from cvshield/baseline.py
        import joblib
        model = joblib.load(path)
        return lambda texts: model.predict_proba(list(texts))[:, 1].tolist()
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer
    tok = AutoTokenizer.from_pretrained(path)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = AutoModelForSequenceClassification.from_pretrained(path).eval().to(device)

    @torch.no_grad()
    def score(texts):
        out = []
        for i in range(0, len(texts), batch_size):
            enc = tok(texts[i:i + batch_size], truncation=True, max_length=max_length,
                      padding=True, return_tensors="pt").to(device)
            out += torch.softmax(model(**enc).logits, -1)[:, 1].tolist()
        return out
    return score
