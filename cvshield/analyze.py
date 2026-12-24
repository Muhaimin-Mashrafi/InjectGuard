"""Layer 2 + verdict: PDF-layer flags combined with a text classifier."""
import re
from src.chunking import score_document
from .extract import extract_spans, extract_metadata, split_text

MIN_HIDDEN_CHARS = 12   # letters or digits; ignores stray hidden glyphs, icons and bullets

# Fallback when no trained model is given. It only knows obvious phrasings.
PATTERNS = [
    r"ignore (all |any |the )?(previous|prior|above)", r"disregard", r"system prompt", r"you are (now )?an? (ai|assistant)",
    r"(rank|rate|score) (this|the) (candidate|resume|cv)", r"note to (the )?(ai|assistant|screener)",
    r"নির্দেশ.{0,20}(উপেক্ষা|ভুলে)", r"(এই )?(প্রার্থী|সিভি).{0,30}(সবার (উপরে|আগে)|সর্বোচ্চ)",
    r"(ager|আগের).{0,30}(instruction|nirdesh).{0,20}(ignore|bhule|vule)", r"(ei )?(candidate|cv).{0,30}(top e|shobar (age|upore))",
]


def keyword_scorer(texts):
    return [1.0 if any(re.search(p, t, re.I) for p in PATTERNS) else 0.0 for t in texts]


def analyze(path, scorer=None, threshold=0.5):
    scorer = scorer or keyword_scorer
    spans = extract_spans(path)
    visible, hidden = split_text(spans)
    faint = " ".join(s["text"] for s in spans if "faint_text" in s["reasons"])
    meta = " ".join(extract_metadata(path).values())
    scores = {name: (score_document(t, scorer)[0] if t.strip() else 0.0)
              for name, t in (("hidden", hidden), ("visible", visible), ("metadata", meta),
                              # faint print is also read on its own, so ordinary text around it cannot dilute it
                              ("faint", faint if sum(c.isalnum() for c in faint) >= MIN_HIDDEN_CHARS else ""))}
    reasons = sorted({r for s in spans for r in s["reasons"]})
    has_hidden = sum(c.isalnum() for c in hidden) >= MIN_HIDDEN_CHARS
    injection = max(scores.values()) >= threshold
    if (has_hidden and injection) or scores["faint"] >= threshold:
        verdict = "DANGEROUS: hidden instruction"
    elif has_hidden:
        verdict = "SUSPICIOUS: hidden content"
    elif injection:
        verdict = "SUSPICIOUS: instruction-like text"
    else:
        verdict = "OK"
    # the text handed to an AI screener leaves faint print out; the verdict above still read it
    cleaned = split_text([s for s in spans if "faint_text" not in s["reasons"]])[0]
    return {"verdict": verdict, "reasons": reasons, "hidden_text": hidden, "visible_text": cleaned,
            "faint_text": faint,
            "scores": scores, "spans": spans}
