`friend_bn_banglish.csv`: 80 labelled Bangla and Banglish CV lines written by a friend of the author
(AI was used only to arrange them). One CGPA value was changed. Held out: not used for rules or
training. Score with `python -m cvshield.eval_dataset testdata/friend_bn_banglish.csv`.

`friend2_bn_banglish.csv`: 200 labelled lines written by a second friend of the author. Received after
the training templates in `cvshield/train_data.py` were written, and not used for training. 11 lines
are repeats within the file.
