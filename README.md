# InjectGuard

## CV Shield (current direction)
Finds text hidden inside a CV PDF that an AI screener would read but a person would not.
Built on the InjectGuard chunked detector. Details, results and limits: [docs/CVSHIELD.md](docs/CVSHIELD.md).

    pip install pymupdf numpy gradio
    python cvshield_app.py


A small prompt-injection firewall for AI agents. It scans documents an AI is about to read
(emails, web pages, tool output) in sliding windows, finds a hidden instruction, and blocks it.

**Research question:** do detectors that look strong on prompt-injection benchmarks stay strong
(a) on a dataset they never trained on, and (b) when a short injection is buried in a long document,
at a fixed false-alarm budget (2% of benign items flagged)?

## How it works
- Sliding windows (60 words, stride 30); document score = highest window score.
- Threshold calibrated on benign *documents scored the same way* (a threshold tuned on short texts
  gave about 75% false alarms on chunked documents in offline tests).
- Leave-one-dataset-out evaluation on three public datasets, with cross-dataset duplicates removed.
- Compared against pre-trained detectors (`protectai/deberta-v3-base-prompt-injection`,
  `qualifire/prompt-injection-sentinel`).
- Model: fine-tuned `microsoft/deberta-v3-small`.

## Early finding (data audit)
A plain word-count model trained on two datasets and tested on the third gets AUROC 0.81 (deepset),
0.54 (jayavibhav), 0.57 (neuralchemy): the datasets disagree about what counts as an injection.
Full results will be added to `docs/` when the training runs finish.

## Layout
- `src/` data loading, buried-document generator, chunking, metrics, baselines, training, evaluation
- `app.py` Gradio demo (chat firewall tab, agent-mode tab, threshold slider)
- `tests/` offline tests, including leakage probes on the synthetic data
- `deploy/` files for a Hugging Face Space
- `docs/REPORT_DRAFT.md` report draft

## Run
    pip install -r requirements.txt
    python -m tests.test_offline        # offline checks
    python app.py                       # demo (keyword stub without a model; pass a model folder to use yours)

## Status
Work in progress. The offline pipeline is tested on synthetic data (not scientific evidence);
real-data results are being run. Check dataset licences before reusing the data.

License: MIT
