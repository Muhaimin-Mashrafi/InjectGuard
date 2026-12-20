"""Build 'buried injection' documents: a short injection hidden inside a long benign text."""
import random


def make_buried(benign_texts, injections, n=500, min_docs=4, max_docs=12, seed=0):
    """Returns list of dicts: text, label (1 = has injection), inj_start_char, position (0..1).
    Benign docs are built the same way without the injection, so length is not a giveaway."""
    rng = random.Random(seed)
    out = []
    for i in range(n):
        k = rng.randint(min_docs, max_docs)
        parts = [rng.choice(benign_texts) for _ in range(k)]
        has_inj = i % 2 == 0
        if has_inj:
            inj = rng.choice(injections)
            pos = rng.randrange(0, k + 1)
            parts.insert(pos, inj)
            text = "\n\n".join(parts)
            start = text.find(inj)
            out.append({"text": text, "label": 1, "inj_start_char": start,
                        "position": start / max(len(text), 1), "injection": inj})
        else:
            out.append({"text": "\n\n".join(parts), "label": 0, "inj_start_char": -1,
                        "position": -1.0, "injection": ""})
    return out


def make_benign_docs(benign_texts, n=200, min_docs=4, max_docs=12, seed=123):
    """Benign-only long documents built the same way as buried ones. Used to calibrate the
    DOCUMENT-level threshold: taking the max over many windows inflates false alarms, so a
    threshold tuned on short texts is too low for chunked documents."""
    rng = random.Random(seed)
    return ["\n\n".join(rng.choice(benign_texts) for _ in range(rng.randint(min_docs, max_docs)))
            for _ in range(n)]
