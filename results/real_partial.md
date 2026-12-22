# First real results (partial)

Run on Colab T4, 2026-12-22. The pipeline was still running when these were read.
"Held out" means the dataset was not used for training. TPR = attacks caught, FPR = false alarms.
The second public detector (qualifire) does not appear in the result files.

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
| short prompts | protectai DeBERTa | 0.142 | 0.036 | 0.539 |
| buried in long document, chunked | protectai DeBERTa | 0.000 | 0.000 | 0.672 |
| buried, whole document | protectai DeBERTa | 0.040 | 0.040 | 0.600 |
| chunked, threshold not recalibrated | protectai DeBERTa | 0.207 | 0.067 | 0.672 |

InjectGuard on jayavibhav and everything on neuralchemy: not finished yet.

## What this does and does not show
- On data it was not tuned on, the public detector misses most attacks.
- InjectGuard ranks attacks better on deepset (higher AUROC), but its threshold does not carry
  over: it gives 33% false alarms on short prompts, and after recalibrating on long documents it
  catches only 12%.
- One dataset for InjectGuard is not enough to say which detector is better.
- Caveat: InjectGuard reads at most 128 tokens per input, the protectai model 512. The
  whole-document rows are therefore not a fair comparison.
