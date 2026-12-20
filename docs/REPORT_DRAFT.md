# InjectGuard: does benchmark strength against prompt injection hold up?

## 1. Question
Detectors report high accuracy on prompt-injection benchmarks. Does that hold (a) on a dataset the
detector never saw, and (b) when a short injection is hidden inside a long document, at a fixed
false-alarm budget (2% of benign items flagged)?

## 2. Method
- Data: deepset/prompt-injections, neuralchemy/Prompt-injection-dataset, jayavibhav/prompt-injection.
- Leave-one-dataset-out: train on two, test on the third; duplicates across datasets removed (42 found).
- Buried-injection documents: benign text with one injection inserted at a random position.
- Chunked scoring: 60-word windows, stride 30, document score = max window.
- Thresholds calibrated on benign documents scored the same way (fixed 2% FPR).
- Baselines: protectai/deberta-v3-base-prompt-injection, qualifire/prompt-injection-sentinel.
- Model: DeBERTa-v3-small fine-tuned.

## 3. Data audit (already measured)
- Overlap: deepset & jayavibhav share 42 identical prompts; neuralchemy & jayavibhav 1.
- Surface-cue AUROC (length, punctuation): deepset 0.67, jayavibhav 0.57, neuralchemy 0.42.
- Word-count (TF-IDF) model, trained on two sets, tested on the third: AUROC deepset 0.81,
  jayavibhav 0.54, neuralchemy 0.57. The datasets disagree about what an injection is.

## 4. Results
TODO: fill from results/results_table.csv (short TPR/FPR, whole-doc TPR, chunked TPR/FPR,
chunked FPR if not recalibrated), baselines vs ours, per held-out dataset.

## 5. Evidence check
TODO: compare baseline numbers here with the numbers the model authors report.

## 6. Limits
Buried documents are synthetic. Baselines may have seen these datasets in training.
Single seed. English only.

## 7. Demo
Gradio app (chat firewall, agent mode, threshold slider); deployed on Hugging Face Spaces.
