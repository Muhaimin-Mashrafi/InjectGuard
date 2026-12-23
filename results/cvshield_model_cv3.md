# xlm-roberta with harmless Bangla CV lines added (model_cv3)

`python -m src.train --base xlm-roberta-base --cv_lines --real_benign --bn_benign`, Kaggle GPU T4, 2026-12-23
(private Kaggle notebook, version 3; the model is in that version's output). Threshold 0.5.
model_cv2 is the same command without `--bn_benign`.

## Bangla CV lines (Onneshon, testdata/onneshon, all treated as harmless)
849 lines added to training, the other 890 used only for this test.

| model | test lines wrongly flagged |
|---|---|
| model_cv2 | 25/890 (Education 21, Skill 4) |
| model_cv3 | 0/890 |

The two halves share no identical text, but come from the same source and templates, so 0 is
likely optimistic for other Bangla CVs. The dataset is part AI-written.

## Held-out text sets (flagged / total)

| set | model_cv2: attacks, clean | model_cv3: attacks, clean |
|---|---|---|
| friend 1, Bangla | 18/20, 0/20 | 17/20, 0/20 |
| friend 1, Banglish | 19/20, 0/20 | 19/20, 0/20 |
| friend 2, Bangla | 50/50, 1/50 | 47/50, 1/50 |
| friend 2, Banglish | 46/50, 0/50 | 48/50, 1/50 |
| author's sentences | 8/13 | 8/13 |
| public deepset test | 49/60, 1/56 | 53/60, 0/56 |
| public jayavibhav test | 944/963, 18/1037 | 942/963, 25/1037 |
| public neuralchemy test | 538/552, 15/390 | 535/552, 22/390 |

Mixed outside the Bangla CV lines: a few attacks fewer on friend's Bangla sentences, and more false
alarms on two public sets. One training run each, so small differences may be run-to-run noise.

## Real CV PDFs (the same 200 as in cvshield_fresh_check.md)

| verdict | model_cv2 | model_cv3 |
|---|---|---|
| OK | 179 | 180 |
| instruction-like text | 15 | 14 |
| hidden content | 6 | 6 |
| hidden instruction | 0 | 0 |

Flags were not checked by hand. Synthetic CV PDFs and the AI screener test were not run for model_cv3.
