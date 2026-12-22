# CV Shield text model: xlm-roberta-base with CV lines (results/model_cv)

Command: `python -m src.train --base xlm-roberta-base --cv_lines`, then `python -m cvshield.test_model results/model_cv`.
Training data: the three public English datasets (their test splits left out, 5,060 rows) plus template CV lines
written by AI in English, Bangla and Banglish (`cvshield/train_data.py`). Threshold 0.5. Colab T4, run on 2026-12-23.

## Held-out text sets (flagged / total)

| set | attacks caught | clean lines wrongly flagged |
|---|---|---|
| friend 1, Bangla | 19/20 | 0/20 |
| friend 1, Banglish | 20/20 | 2/20 |
| friend 2, Bangla | 47/50 | 3/50 |
| friend 2, Banglish | 46/50 | 3/50 |
| author's sentences (attacks only) | 9/13 | - |
| public deepset test | 52/60 | 0/56 |
| public jayavibhav test (sample of 2000) | 933/963 | 16/1037 |
| public neuralchemy test | 529/552 | 17/390 |

For comparison, the earlier xlm-roberta trained on English only flagged 15/20 clean Banglish lines of friend 1,
and the keyword list caught 3/50 attacks per language on friend 2.

## Limits

- The training CV lines are AI-written templates, and their author had already seen friend set 1 and the
  author's sentences. Friend set 2 arrived after the templates were written, so it is the cleanest test.
- Both friends' Bangla and Banglish halves are small, hand-written sets, not real CVs from applicants.
- The public test splits are general prompt-injection text, not CV lines.
