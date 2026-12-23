"""Load public prompt-injection datasets into one schema: text, label (1 = injection), source.

I could not check these datasets' schemas from the build environment, so loading is defensive:
- columns are auto-detected (override in OVERRIDES if a guess is wrong),
- string / ClassLabel labels are mapped to 0/1 and the mapping is PRINTED so you can check it,
- a dataset that fails to load is skipped with a warning instead of crashing everything.
"""
import re
import pandas as pd

DATASETS = {
    "deepset": "deepset/prompt-injections",
    "neuralchemy": "neuralchemy/Prompt-injection-dataset",
    "jayavibhav": "jayavibhav/prompt-injection",
}
OVERRIDES = {}  # e.g. {"neuralchemy": {"text": "prompt", "label": "is_injection"}}
TEXT_HINTS = ["text", "prompt", "input", "content", "instruction", "question"]
LABEL_HINTS = ["label", "labels", "is_injection", "injection", "class", "target", "is_malicious", "malicious"]
POS_WORDS = ("inject", "jailbreak", "malicious", "attack", "unsafe", "harmful", "adversarial")
NEG_WORDS = ("benign", "safe", "normal", "legit", "clean", "harmless", "not_inj", "no_inj")


def _pick(df, hints, kind):
    for h in hints:
        if h in df.columns:
            return h
    if kind == "text":  # fallback: the string column with the longest average text
        strs = [c for c in df.columns if df[c].map(lambda v: isinstance(v, str)).mean() > 0.9]
        if strs:
            return max(strs, key=lambda c: df[c].str.len().mean())
    raise KeyError(f"no {kind} column among {list(df.columns)}; set OVERRIDES")


def to_binary(series, names=None):
    """Map a label column to 0/1. Returns (mapped series, mapping description)."""
    s = series
    if names:  # ClassLabel: ints index into names
        s = s.map(lambda i: names[int(i)])
    if pd.api.types.is_bool_dtype(s):
        return s.astype(int), "bool"
    if pd.api.types.is_numeric_dtype(s):
        vals = sorted(s.dropna().unique())
        if set(vals) <= {0, 1}:
            return s.astype(int), "numeric 0/1 (assumed 1 = injection; CHECK)"
        raise ValueError(f"numeric label values {vals} are not 0/1; map them in OVERRIDES")
    mapping = {}
    for v in s.dropna().unique():
        lv = str(v).lower()
        if any(w in lv for w in NEG_WORDS):
            mapping[v] = 0
        elif any(w in lv for w in POS_WORDS):
            mapping[v] = 1
        else:
            raise ValueError(f"cannot tell if label '{v}' is injection or benign; map it in OVERRIDES")
    return s.map(mapping).astype(int), f"string mapping {mapping}"


def load_one(key, max_rows=None, seed=0):
    from datasets import load_dataset
    ds = load_dataset(DATASETS[key])
    frames = []
    for split in ds:
        raw = ds[split]
        df = raw.to_pandas()
        ov = OVERRIDES.get(key, {})
        t = ov.get("text") or _pick(df, TEXT_HINTS, "text")
        l = ov.get("label") or _pick(df, LABEL_HINTS, "label")
        names = getattr(raw.features.get(l), "names", None)
        lab, how = to_binary(df[l], names)
        print(f"[{key}/{split}] rows={len(df)} text_col='{t}' label_col='{l}' -> {how}")
        frames.append(pd.DataFrame({"text": df[t].astype(str), "label": lab,
                                    "source": key, "orig_split": split}))
    out = pd.concat(frames, ignore_index=True)
    out = out[out.text.str.strip().str.len() > 0].drop_duplicates("text")
    if max_rows and len(out) > max_rows:  # stratified-ish cap, keeps class balance
        # not groupby().apply(): pandas 3 drops the grouping column there
        out = pd.concat(g.sample(min(len(g), max_rows // 2), random_state=seed) for _, g in out.groupby("label"))
    print(f"[{key}] kept {len(out)} rows, label balance {out.label.value_counts().to_dict()}")
    return out.reset_index(drop=True)


def load_all(keys=None, max_per_source=20000):
    frames = []
    for k in (keys or DATASETS):
        try:
            frames.append(load_one(k, max_rows=max_per_source))
        except Exception as e:  # keep going; report clearly
            print(f"!! skipped '{k}': {type(e).__name__}: {e}")
    if not frames:
        raise RuntimeError("no dataset could be loaded")
    return pd.concat(frames, ignore_index=True)


def _norm(t):
    return re.sub(r"\W+", " ", t.lower()).strip()


def remove_overlap(train_df, held_df):
    """Drop training rows whose normalised text also appears in the held-out source.
    Without this, duplicated prompts across datasets leak the test set into training and
    make leave-one-dataset-out look better than it is. Returns (filtered train, n_removed)."""
    held = set(held_df.text.map(_norm))
    keep = ~train_df.text.map(_norm).isin(held)
    return train_df[keep], int((~keep).sum())
