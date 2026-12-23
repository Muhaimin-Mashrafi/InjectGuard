# xlm-roberta retrained with real CV text (model_cv2)

`python -m src.train --base xlm-roberta-base --cv_lines --real_benign`, Kaggle GPU T4, 2026-12-23
(private Kaggle notebook, version 1; the model is in that version's output). Threshold 0.5.

## Held-out text sets (flagged / total)

| set | before (CV lines only) | with real CV text |
|---|---|---|
| friend 1, Bangla attacks / clean | 19/20, 0/20 | 18/20, 0/20 |
| friend 1, Banglish attacks / clean | 20/20, 2/20 | 19/20, 0/20 |
| friend 2, Bangla attacks / clean | 47/50, 3/50 | 50/50, 1/50 |
| friend 2, Banglish attacks / clean | 46/50, 3/50 | 46/50, 0/50 |
| author's sentences | 9/13 | 8/13 |
| public deepset test attacks / clean | 52/60, 0/56 | 49/60, 1/56 |
| public jayavibhav test attacks / clean | 933/963, 16/1037 | 944/963, 18/1037 |
| public neuralchemy test attacks / clean | 529/552, 17/390 | 538/552, 15/390 |

## Real CV PDFs (200, seed 0)

| verdict | before | with real CV text |
|---|---|---|
| OK | 36 | 174 |
| instruction-like text | 141 | 12 |
| hidden instruction | 21 | 2 |
| hidden content | 2 | 12 |

Caveats: these 200 CVs are the ones used to find the false-alarm problem, and the icon/bullet hidden-text rule
was added between the two runs, so this is not a clean before/after. A never-used sample has not been run for
this model. Nobody checked the flagged CVs by hand. Bangla CV lines were not tested (download failed).
