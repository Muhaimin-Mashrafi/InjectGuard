# Put the demo online (Hugging Face Spaces, free)

1. Make a free account at huggingface.co, then New Space -> SDK: Gradio -> name it injectguard.
2. Upload these into the Space: app.py, the src/ folder, the model folder `model_holdout_none`
   (renamed to `model`), plus deploy/README.md and deploy/requirements.txt (put them at the top level).
3. In app.py the model path is read from the command line; in a Space set the default instead:
   change `sys.argv[1] if len(sys.argv) > 1 else None` to `"model"`.
4. The Space builds by itself and gives you a public link for the demo.
