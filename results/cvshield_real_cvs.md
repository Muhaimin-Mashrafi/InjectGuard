# False alarms on public CV data

## Before adding real CV text to training (results/model_cv), 2026-12-23
200 CV PDFs sampled from d4rk3r/resumes-raw-pdf (seed 0). Not all are English (some are Vietnamese).
Nobody checked them for hidden text.

- OK: 36
- SUSPICIOUS: instruction-like text: 141
- DANGEROUS: hidden instruction: 21
- SUSPICIOUS: hidden content: 2

Highest score came from visible text in about 93 of the 164 flagged files, from PDF metadata in 60, from hidden text in 11.
