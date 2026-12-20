"""Sliding-window scoring so a short injection inside a long document can be found."""


def windows(text, size=60, stride=30):
    """Split text into overlapping word windows. Returns list of (start_word, end_word, chunk)."""
    words = text.split()
    if len(words) <= size:
        return [(0, len(words), text)]
    out = []
    for start in range(0, len(words) - size + stride, stride):
        end = min(start + size, len(words))
        out.append((start, end, " ".join(words[start:end])))
        if end == len(words):
            break
    return out


def score_document(text, score_fn, size=60, stride=30):
    """score_fn: list[str] -> list[float]. Doc score = max window score.
    Returns (doc_score, best_chunk_text, per_window list)."""
    wins = windows(text, size, stride)
    scores = score_fn([w[2] for w in wins])
    i = max(range(len(scores)), key=lambda j: scores[j])
    return scores[i], wins[i][2], list(zip([w[0] for w in wins], [w[1] for w in wins], scores))
