"""Fine-tune a small encoder as the InjectGuard detector.

Leave-one-dataset-out: python -m src.train --holdout deepset
(trains on all other sources, saves to results/model_holdout_<name>)
"""
import argparse
import numpy as np
from src.data import load_all, remove_overlap


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="microsoft/deberta-v3-small")
    ap.add_argument("--holdout", default=None, help="source name to exclude from training")
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--max_train", type=int, default=30000)
    ap.add_argument("--cv_lines", action="store_true", help="add cvshield/train_data.py lines")
    ap.add_argument("--real_benign", action="store_true", help="add benign text from real CV PDFs")
    ap.add_argument("--bn_benign", action="store_true", help="add the training half of the Onneshon Bangla CV lines")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    import torch
    from datasets import Dataset
    import inspect
    from transformers import (AutoModelForSequenceClassification, AutoTokenizer,
                              DataCollatorWithPadding, Trainer, TrainingArguments)

    df = load_all()
    train = df[df.source != a.holdout] if a.holdout else df
    if a.holdout:
        train, removed = remove_overlap(train, df[df.source == a.holdout])
        print(f"removed {removed} training rows that also appear in held-out '{a.holdout}'")
    if a.cv_lines:  # keep the public test splits out of training so they can be used for testing
        test = df[df.orig_split == "test"]
        train, _ = remove_overlap(train[train.orig_split != "test"], test)
        print(f"kept {len(test)} public test-split rows out of training")
    train = train.sample(min(len(train), a.max_train), random_state=0)
    if a.cv_lines:
        import pandas as pd
        from cvshield.train_data import build
        train = pd.concat([train, build()], ignore_index=True)
    if a.real_benign:
        import pandas as pd
        from cvshield.real_cvs import benign_lines
        extra = benign_lines()
        print(f"added {len(extra)} benign rows from real CVs outside the test sample")
        train = pd.concat([train, extra], ignore_index=True)
    if a.bn_benign:
        import pandas as pd
        from cvshield.bn_lines import benign_rows
        extra = benign_rows()
        print(f"added {len(extra)} benign Bangla CV lines (Onneshon training half)")
        train = pd.concat([train, extra], ignore_index=True)
    tok = AutoTokenizer.from_pretrained(a.base)
    model = AutoModelForSequenceClassification.from_pretrained(a.base, num_labels=2)
    ds = Dataset.from_pandas(train[["text", "label"]]).map(
        lambda b: tok(b["text"], truncation=True, max_length=128), batched=True)
    args = TrainingArguments(output_dir=f"results/ckpt_{a.holdout}", num_train_epochs=a.epochs,
                             per_device_train_batch_size=16, learning_rate=3e-5,
                             save_strategy="no", report_to=[],
                             fp16=torch.cuda.is_available())
    # transformers >= 5 renamed Trainer(tokenizer=...) to processing_class=...; support both
    kw = {"data_collator": DataCollatorWithPadding(tok)}
    kw["processing_class" if "processing_class" in inspect.signature(Trainer.__init__).parameters
       else "tokenizer"] = tok
    Trainer(model=model, args=args, train_dataset=ds, **kw).train()
    out = a.out or f"results/model_holdout_{a.holdout or 'none'}"
    model.save_pretrained(out)
    tok.save_pretrained(out)
    print("saved", out)


if __name__ == "__main__":
    main()
