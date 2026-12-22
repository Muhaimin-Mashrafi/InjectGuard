"""False alarms on public real data: python -m cvshield.real_cvs MODEL_PATH [--n 200]
English CV PDFs: d4rk3r/resumes-raw-pdf (MIT). Bangla CV lines: Onneshon (CC BY 4.0, part AI-written).
Nobody has checked these CVs for hidden text, so a flag is not automatically a mistake.
Only counts are written to results/ (no CV text: the files may belong to real people)."""
import argparse, collections, io, random
import pandas as pd
import requests
from huggingface_hub import HfApi, hf_hub_download
from src.guard import load_guard
from .analyze import analyze

REPO = "d4rk3r/resumes-raw-pdf"
BANGLA_API = "https://data.mendeley.com/public-api/datasets/4md7bx6fd7/files?folder_id=root&version=1"


def english(score, n, seed=0):
    files = sorted(f for f in HfApi().list_repo_files(REPO, repo_type="dataset") if f.lower().endswith(".pdf"))
    picked = random.Random(seed).sample(files, min(n, len(files)))
    verdicts, reasons, failed = collections.Counter(), collections.Counter(), 0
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
            top = max(r["scores"], key=r["scores"].get)
            print(f"FLAG {r['verdict']} | {f} | top score in {top} | hidden: {r['hidden_text'][:80]!r}")
    lines = [f"English CV PDFs tried: {len(picked)}, unreadable: {failed}"]
    lines += [f"- {k}: {v}" for k, v in verdicts.most_common()]
    lines += [f"- rule reason among flagged: {k}: {v}" for k, v in reasons.most_common()]
    return lines


def bangla(score):
    try:
        files = requests.get(BANGLA_API, timeout=60).json()
        name, url = next((x["filename"], x["content_details"]["download_url"])
                         for x in files if x["filename"].lower().endswith(".csv"))
        df = pd.read_csv(io.BytesIO(requests.get(url, timeout=120).content))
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
