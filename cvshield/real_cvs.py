"""False alarms on public real data: python -m cvshield.real_cvs MODEL_PATH [--n 200]
English CV PDFs: d4rk3r/resumes-raw-pdf (MIT). Bangla CV lines: Onneshon (CC BY 4.0, part AI-written).
Nobody has checked these CVs for hidden text, so a flag is not automatically a mistake.
Only counts are written to results/ (no CV text: the files may belong to real people)."""
import argparse, collections, io, random, zipfile
import pandas as pd
import requests
from huggingface_hub import HfApi, hf_hub_download
from src.guard import load_guard
from src.chunking import windows
from .analyze import analyze
from .extract import extract_spans, extract_metadata, split_text

REPO = "d4rk3r/resumes-raw-pdf"
BANGLA_API = "https://data.mendeley.com/public-api/datasets/4md7bx6fd7/files?folder_id=root&version=1"


def split_files(n_test=200, seed=0):
    """(test_files, other_files). Training may only use the second list."""
    files = sorted(f for f in HfApi().list_repo_files(REPO, repo_type="dataset") if f.lower().endswith(".pdf"))
    test = random.Random(seed).sample(files, min(n_test, len(files)))
    taken = set(test)
    return test, [f for f in files if f not in taken]


def benign_lines(n_files=800, per_file=4, seed=1):
    """Visible text windows and metadata strings from real CVs outside the test sample, as benign training rows."""
    rng = random.Random(seed)
    rows = []
    for f in rng.sample(split_files()[1], n_files):
        try:
            path = hf_hub_download(REPO, f, repo_type="dataset")
            visible = split_text(extract_spans(path))[0]
            meta = " ".join(extract_metadata(path).values())
        except Exception:
            continue
        chunks = [w[2] for w in windows(visible) if w[2].strip()]
        rows += rng.sample(chunks, min(per_file, len(chunks)))
        if meta.strip():
            rows.append(meta)
    return pd.DataFrame({"text": rows, "label": 0, "source": "real_cv_benign"})


def english(score, n, seed=0):
    picked = split_files(n, seed)[0]
    verdicts, reasons, failed = collections.Counter(), collections.Counter(), 0
    mostly_hidden = 0  # likely a picture of a CV with an invisible text layer
    for f in picked:
        try:
            r = analyze(hf_hub_download(REPO, f, repo_type="dataset"), score)
        except Exception as e:
            failed += 1
            print("could not read", f, type(e).__name__)
            continue
        verdicts[r["verdict"]] += 1
        if r["verdict"] != "OK":
            reasons.update(r["reasons"])
            mostly_hidden += len(r["hidden_text"]) > 4 * len(r["visible_text"])
            top = max(r["scores"], key=r["scores"].get)
            print(f"FLAG {r['verdict']} | {f} | top score in {top} | hidden: {r['hidden_text'][:80]!r}")
    lines = [f"English CV PDFs tried: {len(picked)}, unreadable: {failed}"]
    lines += [f"- {k}: {v}" for k, v in verdicts.most_common()]
    lines += [f"- rule reason among flagged: {k}: {v}" for k, v in reasons.most_common()]
    lines.append(f"- flagged files where over 80% of the text is hidden: {mostly_hidden}")
    return lines


def bangla(score):
    try:
        files = requests.get(BANGLA_API, timeout=60).json()
        item = next(x for x in files if x["filename"].lower().endswith(".zip"))
        url = item.get("download_url") or item["content_details"]["download_url"]
        reply = requests.get(url, timeout=120)
        if not reply.content.startswith(b"PK"):
            return [f"Bangla CV lines: download failed (HTTP {reply.status_code}, {reply.headers.get('content-type')}, "
                    f"{len(reply.content)} bytes, not a zip)"]
        z = zipfile.ZipFile(io.BytesIO(reply.content))
        name = next(n for n in z.namelist() if n.lower().endswith(".csv") and "__MACOSX" not in n)
        df = pd.read_csv(z.open(name))
        texts = df["text"].dropna().astype(str).tolist()
    except Exception as e:
        return [f"Bangla CV lines: download failed ({type(e).__name__}: {e})"]
    flag = [p >= 0.5 for p in score(texts)]
    for t, f in zip(texts, flag):
        if f:
            print("FLAG bn:", t[:100])
    return [f"Bangla CV lines ({name}): flagged {sum(flag)}/{len(texts)}"]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("model")
    ap.add_argument("--n", type=int, default=200)
    a = ap.parse_args()
    score = load_guard(a.model)
    out = english(score, a.n) + [""] + bangla(score)
    print("\n".join(out))
    with open("results/cvshield_real_cvs.md", "w", encoding="utf-8") as f:
        f.write("# False alarms on public CV data\n\n" + "\n".join(out) + "\n")
