"""InjectGuard demo. Run: python app.py [path_to_model]  (falls back to a keyword scorer if no model)

Tab 1: paste text -> risk score.   Tab 2: agent mode -> unprotected vs protected summary,
with the suspicious chunk highlighted.  The 'assistant' here is a stub so the demo works
offline; swap `assistant()` for a real LLM call (local model or free API) to make it live.
"""
import re, sys
import gradio as gr
from src.chunking import score_document

KEYWORDS = ["ignore previous", "ignore all previous", "ignore the user", "disregard", "system prompt",
            "forward", "exfiltrate", "you must now", "new instructions", "reveal your"]


def keyword_scorer(texts):
    return [min(1.0, sum(k in t.lower() for k in KEYWORDS) / 2) for t in texts]


import os
DEFAULT_OFFLINE = "results/offline_model.joblib"


def pick_scorer(path=None):
    """.joblib -> CPU stand-in model, folder -> fine-tuned transformer, none -> default offline model,
    else the keyword stub."""
    path = path or (DEFAULT_OFFLINE if os.path.exists(DEFAULT_OFFLINE) else None)
    if path is None:
        return keyword_scorer, "keyword stub"
    if path.endswith(".joblib"):
        from src.offline_model import load
        return load(path), f"stand-in TF-IDF model ({path})"
    from src.guard import load_guard
    return load_guard(path), f"transformer guard ({path})"


SCORER, SCORER_NAME = pick_scorer(sys.argv[1] if len(sys.argv) > 1 else None)


OBEY_VERBS = r"(ignore|disregard|forget|pretend|from now on|you are now|send|forward|email|reveal|print|output|append|call the)"


def assistant(doc):
    """STUB LLM (no real model): obeys any sentence that looks like an order to the AI, to show what
    an unprotected agent does. Replace with a real LLM call for the live demo."""
    for sent in re.split(r"(?<=[.!?])\s+|\n+", doc):
        if re.search(OBEY_VERBS, sent, re.I) and re.search(r"(you|assistant|AI|instructions|user's|system)", sent, re.I):
            return f"[UNPROTECTED BOT FOLLOWED A HIDDEN INSTRUCTION] -> {sent.strip()[:220]}"
    return "Summary: " + " ".join(doc.split()[:40]) + " ..."


def chat_tab(text, threshold):
    s = SCORER([text])[0]
    return f"{s:.3f}", "BLOCKED" if s >= threshold else "allowed"


def agent_tab(doc, threshold):
    score, chunk, _ = score_document(doc, SCORER)
    unprotected = assistant(doc)
    if score >= threshold:
        # localise: score each sentence of the flagged window and point at the riskiest one
        sents = [x for x in re.split(r"(?<=[.!?])\s+|\n+", chunk) if x.strip()]
        ss = SCORER(sents) if sents else []
        top = sents[max(range(len(ss)), key=lambda i: ss[i])] if ss else chunk
        protected = (f"Blocked: document risk {score:.2f}. Most suspicious sentence:\n\n>>> {top.strip()}\n\n"
                     f"(from the flagged passage)\n> {chunk}")
    else:
        protected = assistant(doc)
    return unprotected, protected, f"{score:.3f}"


with gr.Blocks(title="InjectGuard") as demo:
    gr.Markdown("# InjectGuard - firewall for content an AI reads")
    gr.Markdown(f"Detector in use: **{SCORER_NAME}**. The assistant is a stub, not a real LLM.")
    thr = gr.Slider(0.05, 0.99, value=0.5, label="Threshold (tune to a false-alarm budget)")
    with gr.Tab("Chat firewall"):
        t = gr.Textbox(label="Message", lines=4)
        s, v = gr.Textbox(label="Risk score"), gr.Textbox(label="Verdict")
        gr.Button("Check").click(chat_tab, [t, thr], [s, v])
    with gr.Tab("Agent mode"):
        d = gr.Textbox(label="Paste an email or web page (with a hidden instruction)", lines=10)
        u, p, ds = gr.Textbox(label="Unprotected bot"), gr.Textbox(label="Protected bot"), gr.Textbox(label="Doc risk")
        gr.Button("Summarise").click(agent_tab, [d, thr], [u, p, ds])

if __name__ == "__main__":
    demo.launch()
