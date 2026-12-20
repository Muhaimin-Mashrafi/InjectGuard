"""Tests the transformer code path (train.py -> guard.py -> evaluate.py) with a TINY local model and
synthetic data. No downloads, no GPU. Numbers are near chance on purpose; this only checks plumbing.
Needs: pip install torch transformers datasets accelerate
Run:   python -m tests.smoke_train_eval
"""
import os, sys, shutil, tempfile
from tokenizers import Tokenizer, models, trainers, pre_tokenizers
from transformers import PreTrainedTokenizerFast, BertConfig, BertForSequenceClassification
from src.synth import load_synth
import src.train, src.evaluate

base = tempfile.mkdtemp()
df = load_synth()
tk = Tokenizer(models.WordPiece(unk_token="[UNK]")); tk.pre_tokenizer = pre_tokenizers.Whitespace()
tk.train_from_iterator(df.text.tolist(), trainers.WordPieceTrainer(
    vocab_size=800, special_tokens=["[PAD]", "[UNK]", "[CLS]", "[SEP]", "[MASK]"]))
fast = PreTrainedTokenizerFast(tokenizer_object=tk, unk_token="[UNK]", pad_token="[PAD]",
                               cls_token="[CLS]", sep_token="[SEP]", mask_token="[MASK]")
fast.save_pretrained(base)
BertForSequenceClassification(BertConfig(vocab_size=len(fast), hidden_size=32, num_hidden_layers=2,
    num_attention_heads=2, intermediate_size=64, max_position_embeddings=256, num_labels=2)).save_pretrained(base)

for mod in (src.train, src.evaluate):
    mod.load_all = lambda *a, **k: load_synth()
os.makedirs("results", exist_ok=True)
sys.argv = ["train", "--base", base, "--holdout", "C", "--epochs", "1", "--max_train", "300"]
src.train.main()
sys.argv = ["evaluate", "--holdout", "C", "--guard", "results/model_holdout_C", "--n_buried", "40", "--tag", "_smoke_unit"]
src.evaluate.main()
for p in ("results/model_holdout_C", "results/ckpt_C", "results/eval_C_smoke_unit.json"):
    shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else (os.path.exists(p) and os.remove(p))
print("smoke_train_eval passed")
