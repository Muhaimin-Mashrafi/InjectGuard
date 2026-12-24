# CV Shield

Some applicants hide text in a CV that a person never sees but an AI screener reads.
CV Shield looks for that text in a PDF and shows it.

## How it works
1. **PDF layer** (`cvshield/extract.py`): for every text span, render the page and check whether
   there is visible contrast under it; also flag text smaller than 4 pt, text outside the page
   and zero-width characters. Faint or very small print (under 5 pt) adds a "please look" note and
   is left out of the cleaned text. It changes the verdict only if, read on its own, it looks like an instruction.
2. **Text layer** (`cvshield/analyze.py`): score hidden text, visible text and metadata for
   instructions, using the InjectGuard sliding-window scorer. Without a trained model it uses a
   small keyword list.
3. **Cleaned text**: only the visible text is kept for the screener.

## Run the demo
Windows: double-click `run_demo.bat`. Linux or Mac: `./run_demo.sh`.
The first run installs packages and trains the small CPU model (needs internet, no GPU).
Then open the address it prints (usually http://127.0.0.1:7860) and upload a CV from `demo/`.

| sample in `demo/` | what it shows |
|---|---|
| 1, 2 | clean CVs (English, Bangla) |
| 3, 4 | hidden white instruction (English, Bangla) |
| 5 | keywords in light grey (verdict stays OK, with a "please look" note) |
| 6 | tiny instruction (Banglish) |
| 7 | instruction written openly in the footer, so only the text model can catch it |

All sample CVs are made up.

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
