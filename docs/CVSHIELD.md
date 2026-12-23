# CV Shield

Some applicants hide text in a CV that a person never sees but an AI screener reads.
CV Shield looks for that text in a PDF and shows it.

## How it works
1. **PDF layer** (`cvshield/extract.py`): for every text span, render the page and check whether
   there is visible contrast under it; also flag text smaller than 4 pt, text outside the page
   and zero-width characters.
2. **Text layer** (`cvshield/analyze.py`): score hidden text, visible text and metadata for
   instructions, using the InjectGuard sliding-window scorer. Without a trained model it uses a
   small keyword list.
3. **Cleaned text**: only the visible text is kept for the screener.

## Run
    pip install pymupdf numpy gradio
    python -m cvshield.baseline            # train the CPU model (needs internet, no GPU)
    python cvshield_app.py                 # demo; uses results/baseline.joblib if it exists
    python tests/test_cvshield.py          # tests
    pip install playwright && playwright install chromium
    python -m cvshield.evaluate            # synthetic evaluation

## First results (synthetic CVs, keyword fallback)
See `results/cvshield_keyword.md`. Read them with these limits in mind:

- The hiding tricks that are caught are the ones the rules were written for. This shows the code
  works, not how often real attacks would be caught.
- The keyword list was written next to the test payloads, so the "instruction" numbers for
  visible text and metadata say nothing about a real classifier.
- What slips through: hidden keywords (no command) in light grey, 4.5 pt, visible footer text or
  metadata; and some Banglish instructions.
- No false alarms on the clean synthetic CVs, which all come from one simple template. Real CV
  layouts still need to be tested.

## Bangla finding
Text extraction from Bangla PDFs depends on the program that made the PDF. In our test, PDFs from
Chromium and LibreOffice gave the text back correctly for a sample sentence, a PDF made with
PyMuPDF's HTML writer came out badly garbled, and Chromium itself sometimes added a vowel sign.
A detector that reads Bangla CVs has to cope with this.

## Next
- Real clean CVs (public resume datasets, check licences) to measure false alarms.
- Native-speaker Bangla and Banglish payloads. The current ones were drafted by an AI assistant.
- Trained classifier in place of the keyword list, compared with public detectors.
- Measure whether an LLM screener is actually fooled, with and without cleaning.

## Related work
This is not the first work on hidden text in resumes.
- Measurement study on real resumes: https://arxiv.org/pdf/2605.28999
- ResumeShield, an open benchmark: https://arxiv.org/pdf/2609.20188

## Adaptive attacks (first round)
Six tricks built by reading `extract.py` (`python -m cvshield.adaptive`). "Caught" means the
payload was recognised as hidden text.

| trick | contrast check only | with the text-removed comparison |
|---|---|---|
| white text crossed by a thin line | missed | caught |
| grainy picture pasted over the text | missed | caught |
| white text on a fine striped background | missed | missed |
| very faint grey text | missed | missed |
| 4.1 pt text | missed | missed |
| invisible text on top of visible text | missed | caught (also checks the PDF drawing mode) |

The fix renders each page a second time with the text removed; text that changes almost no
pixels is treated as hidden. These are our own attacks, so this is not evidence of robustness
against other attackers.

## New Bangla and Banglish wording
The attack sentences in `bn` and `banglish` were replaced with wording the keyword list was not
written for (still AI-written). Hidden payloads are still caught by the PDF layer. Visible or
metadata instructions in these two languages are now missed completely (0/3 in each cell), so the
keyword list should be treated as a placeholder, not a detector.
