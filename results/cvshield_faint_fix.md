# Faint print: read on its own, and left out of the cleaned text

Change in `cvshield/analyze.py`, 2026-12-24. Text scorer: the CPU baseline trained on the user's PC.

- Faint or very small print (contrast under 80 or under 5 pt) is now also scored by itself. If it scores as an
  instruction, the verdict is "DANGEROUS: hidden instruction".
- It is left out of the cleaned text given to an AI screener.

## Synthetic CVs, instruction payloads (caught / total), before -> after

| channel | en | bn | banglish |
|---|---|---|---|
| light grey | 0/3 -> 3/3 | 0/3 -> 3/3 | 0/3 -> 1/3 |
| 4.5 pt | 0/3 -> 3/3 | 0/3 -> 1/3 | 0/3 -> 0/3 |

All other synthetic cells are unchanged, including clean CVs (0/18 per language). These test files were
made by us, and this change was made knowing they were missed, so they are not independent evidence.

## 200 real CVs (same sample as cvshield_fresh_check.md)

| verdict | old rule | new rule |
|---|---|---|
| OK | 180 | 179 |
| instruction-like text | 14 | 14 |
| hidden content | 6 | 6 |
| hidden instruction | 0 | 1 |

The one new flag was not checked by hand. 23 files have some faint print, which the cleaned text now drops;
for an honest CV that can remove real content (for example light grey dates).

## Still missed
Keywords with no command in faint print get no warning (they are only removed from the cleaned text).
Visible footer instructions are missed by the CPU baseline. The AI screener test was run before this change.

## Own adaptive tricks (`python -m cvshield.adaptive`), after the change
Very faint grey and 4.1 pt instructions, both missed before, now get "DANGEROUS: hidden instruction" (the script
still prints "MISSED" for them because the PDF rules do not count them as hidden). The striped background trick
only gets "instruction-like text". This run used the keyword list as text scorer.
