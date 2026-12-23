# CPU baseline detector (character n-grams + logistic regression)

`python -m cvshield.baseline` (with real CV text) and `--no-real-benign` (without). Trained and tested on a free
Colab CPU runtime, 2026-12-23. Same public English data and AI-written CV lines as the transformer model;
"with real CVs" adds 2,929 benign text pieces from 800 real CV PDFs outside the test samples. Threshold 0.5.

## Real CV PDFs (d4rk3r/resumes-raw-pdf), verdicts

| sample | model | OK | instruction-like text | hidden instruction | hidden content |
|---|---|---|---|---|---|
| first 200 (seed 0) | without real CVs | 40 | 137 | 22 | 1 |
| first 200 (seed 0) | with real CVs | 165 | 12 | 1 | 22 |
| first 200, after icon/bullet rule | with real CVs | 174 | 12 | 1 | 13 |
| fresh 200, never used before | without real CVs | 55 | 130 | 15 | 0 |
| fresh 200, never used before | with real CVs | 169 | 16 | 0 | 15 |

The icon/bullet rule was designed after looking at the first 200, so use the fresh sample.
Nobody checked these CVs by hand, so a flag is not necessarily a mistake (several contain an invisible text layer).

## Held-out text sets (flagged / total)

| set | without real CVs: attacks, clean | with real CVs: attacks, clean |
|---|---|---|
| friend 1, Bangla | 16/20, 0/20 | 16/20, 0/20 |
| friend 1, Banglish | 18/20, 1/20 | 17/20, 0/20 |
| friend 2, Bangla | 36/50, 0/50 | 35/50, 0/50 |
| friend 2, Banglish | 40/50, 1/50 | 36/50, 0/50 |
| author's sentences | 7/13 | 7/13 |
| public deepset test | 45/60, 0/56 | 41/60, 0/56 |
| public jayavibhav test | 931/963, 27/1037 | 929/963, 28/1037 |
| public neuralchemy test | 525/552, 23/390 | 524/552, 21/390 |

For comparison, xlm-roberta with CV lines (results/cvshield_model_xlmr_cvlines.md) caught more on friend 2
(47/50 and 46/50) but left only 36 of the first 200 real CVs OK. It has not yet been retrained with real CV text
(no free GPU on 2026-12-23).

## Synthetic CV PDFs (with real CVs)
Clean false alarms 0/18 in en, bn and banglish. Hidden channels caught by the PDF rules: 3/3.
Missed: light grey, 4.5 pt and visible footer text (both instructions and skill stuffing), and stuffing in metadata.
The transformer model caught several of those instructions; this baseline does not.

## Not done
Bangla CV lines (Onneshon, Mendeley): the download from Colab failed, so they were not tested.
