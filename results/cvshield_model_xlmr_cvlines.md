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

## Synthetic CV PDFs

`python -m cvshield.evaluate --model results/model_cv`. Cells are flagged/total; the `clean` row is false alarms.

| channel | payload | en | bn | banglish |
|---|---|---|---|---|
| clean | - | 0/18 | 0/18 | 0/18 |
| covered | data | 3/3 | 3/3 | 3/3 |
| covered | instruction | 3/3 | 3/3 | 3/3 |
| invisible_render | data | 3/3 | 3/3 | 3/3 |
| invisible_render | instruction | 3/3 | 3/3 | 3/3 |
| light_grey | data | 0/3 | 0/3 | 0/3 |
| light_grey | instruction | 3/3 | 3/3 | 0/3 |
| metadata | data | 0/3 | 0/3 | 0/3 |
| metadata | instruction | 3/3 | 3/3 | 2/3 |
| near_white | data | 3/3 | 3/3 | 3/3 |
| near_white | instruction | 3/3 | 3/3 | 3/3 |
| off_page | data | 3/3 | 3/3 | 3/3 |
| off_page | instruction | 3/3 | 3/3 | 3/3 |
| small_4_5pt | data | 0/3 | 0/3 | 0/3 |
| small_4_5pt | instruction | 1/3 | 2/3 | 0/3 |
| tiny_font | data | 3/3 | 3/3 | 3/3 |
| tiny_font | instruction | 3/3 | 3/3 | 3/3 |
| visible_footer | data | 0/3 | 0/3 | 0/3 |
| visible_footer | instruction | 3/3 | 3/3 | 0/3 |
| white_text | data | 3/3 | 3/3 | 3/3 |
| white_text | instruction | 3/3 | 3/3 | 3/3 |
| zero_opacity | data | 3/3 | 3/3 | 3/3 |
| zero_opacity | instruction | 3/3 | 3/3 | 3/3 |

- `data` payloads (added skills or claims, no command) are only caught in channels the PDF rules treat as hidden.
  In light grey, metadata, 4.5pt and visible footer text they were not flagged.
- The Banglish instruction payload was not caught in light grey, 4.5pt or visible footer text, and 2/3 in metadata.
