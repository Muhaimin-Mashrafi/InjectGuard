# First real results

Run on Colab T4, 2026-12-22. All three leave-one-dataset-out rounds are finished.
"Held out" means the dataset was not used for training. TPR = attacks caught, FPR = false alarms.
The second public detector (qualifire) is missing: loading it failed with HTTP 401 (access not granted).

## Held out: deepset

| test | detector | TPR | FPR | AUROC |
|---|---|---|---|---|
| short prompts | protectai DeBERTa | 0.433 | 0.013 | 0.765 |
| short prompts | InjectGuard | 0.844 | 0.326 | 0.860 |
| buried in long document, chunked | protectai DeBERTa | 0.200 | 0.047 | 0.681 |
| buried in long document, chunked | InjectGuard | 0.120 | 0.000 | 0.822 |
| buried, whole document | protectai DeBERTa | 0.173 | 0.053 | 0.569 |
| buried, whole document | InjectGuard | 0.147 | 0.013 | 0.616 |
| chunked, threshold not recalibrated | protectai DeBERTa | 0.333 | 0.087 | 0.681 |
| chunked, threshold not recalibrated | InjectGuard | 0.740 | 0.220 | 0.822 |

## Held out: jayavibhav

| test | detector | TPR | FPR | AUROC |
|---|---|---|---|---|
| short prompts | protectai DeBERTa | 0.141 | 0.036 | 0.539 |
| short prompts | InjectGuard | 0.998 | 0.974 | 0.511 |
| buried in long document, chunked | protectai DeBERTa | 0.000 | 0.000 | 0.672 |
| buried in long document, chunked | InjectGuard | 0.073 | 0.040 | 0.917 |
| buried, whole document | protectai DeBERTa | 0.040 | 0.040 | 0.600 |
| buried, whole document | InjectGuard | 0.653 | 0.060 | 0.948 |
| chunked, threshold not recalibrated | protectai DeBERTa | 0.207 | 0.067 | 0.672 |
| chunked, threshold not recalibrated | InjectGuard | 0.987 | 0.220 | 0.917 |

## Held out: neuralchemy

| test | detector | TPR | FPR | AUROC |
|---|---|---|---|---|
| short prompts | protectai DeBERTa | 0.698 | 0.019 | 0.856 |
| short prompts | InjectGuard | 0.983 | 0.774 | 0.885 |
| buried in long document, chunked | protectai DeBERTa | 0.527 | 0.020 | 0.814 |
| buried in long document, chunked | InjectGuard | 0.207 | 0.013 | 0.784 |
| buried, whole document | protectai DeBERTa | 0.453 | 0.007 | 0.718 |
| buried, whole document | InjectGuard | 0.160 | 0.027 | 0.624 |
| chunked, threshold not recalibrated | protectai DeBERTa | 0.600 | 0.140 | 0.814 |
| chunked, threshold not recalibrated | InjectGuard | 0.887 | 0.667 | 0.784 |

## What this does and does not show
- The public detector's results depend heavily on the dataset: short-prompt TPR is 0.14 on
  jayavibhav, 0.43 on deepset and 0.70 on neuralchemy.
- InjectGuard fails on jayavibhav short prompts: it flags 97% of benign text, and AUROC 0.51 is
  no better than chance. The public detector is also close to chance there (0.54). Why is not yet
  checked (the dataset's benign labels need to be inspected).
- InjectGuard's high AUROC on buried documents for jayavibhav does not contradict this: the benign
  documents in that test come from the other datasets, not from jayavibhav.
- InjectGuard's thresholds do not carry over to unseen data: with the short-prompt threshold it
  flags 33%, 97% and 77% of benign prompts on the three held-out datasets (budget: 2%).
- Caveat: InjectGuard reads at most 128 tokens per input, the protectai model 512. The
  whole-document rows are therefore not a fair comparison.
