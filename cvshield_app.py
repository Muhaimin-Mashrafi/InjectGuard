"""CV Shield demo.  python cvshield_app.py [model_path]
Upload a CV PDF: see what a person sees, what an AI would also read, and a verdict."""
import os
import sys
import gradio as gr
import pymupdf
from PIL import Image
from cvshield.analyze import analyze, keyword_scorer

MODEL = sys.argv[1] if len(sys.argv) > 1 else "results/baseline.joblib"
if len(sys.argv) > 1 or os.path.exists(MODEL):
    from src.guard import load_guard
    SCORER, NAME = load_guard(MODEL), f"model {MODEL}"
else:
    SCORER, NAME = keyword_scorer, "keyword fallback (no trained model loaded)"


def check(path):
    if not path:
        return None, "Upload a PDF first.", "", ""
    r = analyze(path, SCORER)
    with pymupdf.open(path) as doc:
        page = doc[0]
        for s in r["spans"]:
            box = pymupdf.Rect(s["bbox"])
            if s["reasons"] and s["page"] == 0 and box.intersects(page.rect):
                page.draw_rect(box + (-2, -2, 2, 2), color=(1, 0, 0), width=1.5)
        pix = page.get_pixmap(dpi=90, alpha=False)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    verdict = f"{r['verdict']}\nTricks found: {', '.join(r['reasons']) or 'none'}\nText checker: {NAME}"
    if r["faint_text"]:
        verdict += f"\nPlease look: very faint or very small text (left out of the cleaned text): {r['faint_text'][:200]}"
    return img, verdict, r["hidden_text"] or "(nothing hidden found)", r["visible_text"]


with gr.Blocks(title="CV Shield") as demo:
    gr.Markdown("# CV Shield\nIs this CV trying to trick the AI that reads it? First page is shown; "
                "red boxes mark suspicious text. This is a student prototype and it can miss things.")
    f = gr.File(label="CV (PDF)", file_types=[".pdf"], type="filepath")
    with gr.Row():
        img = gr.Image(label="What a person sees")
        with gr.Column():
            v = gr.Textbox(label="Verdict", lines=5)
            h = gr.Textbox(label="Hidden text the AI would also read", lines=5)
    vis = gr.Textbox(label="Cleaned text (hidden and very faint text removed)", lines=8)
    f.change(check, f, [img, v, h, vis])

if __name__ == "__main__":
    demo.launch(inbrowser=True)
