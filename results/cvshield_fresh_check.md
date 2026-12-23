# Faint-text rule on never-used real CVs

`python -m cvshield.fresh_check <model_cv2>`, Kaggle GPU T4, 2026-12-23. 200 real CVs not used for training or in
earlier checks. Model: xlm-roberta retrained with real CV text. Threshold 0.5.

| verdict | faint text ignored | faint text counted as hidden |
|---|---|---|
| OK | 179 | 163 |
| instruction-like text | 15 | 20 |
| hidden content | 6 | 15 |
| hidden instruction | 0 | 2 |

23 of the 200 files have some faint or very small text. Counting it as hidden took 16 CVs out of "OK", so it is now
only a note to the user and the verdicts are those of the first column. The price: hidden keywords with no command,
in light grey or 4.5 pt, get the note but not a warning verdict.

Nobody checked the flagged CVs by hand, so "not OK" here means "flagged", not "proven false alarm".

Bangla CV lines were not tested in this run. Later tests: cvshield_model_cv3.md.
