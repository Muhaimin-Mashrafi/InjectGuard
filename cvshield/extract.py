"""Layer 1: read every text span in a PDF and decide whether a human could actually see it.

The main test renders the page and looks at the pixels under the span: if there is (almost)
no contrast there, a person cannot read the text, whatever trick was used to hide it
(white on white, zero opacity, invisible render mode, covered by a box).
"""
import unicodedata
import numpy as np
import pymupdf

DPI = 100
MIN_FONT_PT = 4.0      # smaller than this is unreadable on screen
MIN_CONTRAST = 40      # max grey-level spread inside the span box (0-255)
FAINT_CONTRAST = 80    # readable only if you look for it (light grey like #bbbbbb is about 70)
FAINT_PT = 5.0         # same idea for very small print
ZERO_WIDTH = {"\u200b", "\u2060", "\ufeff", "\u00ad"}   # ZWJ/ZWNJ are normal in Bangla


def _render_grey(page):
    pix = page.get_pixmap(dpi=DPI, colorspace=pymupdf.csGRAY, alpha=False)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.stride)[:, :pix.width]


def _render_without_text(path, pno):
    """The same page with all text removed; pictures and drawings are kept."""
    with pymupdf.open(path) as doc:
        page = doc[pno]
        page.add_redact_annot(page.rect, fill=False)
        page.apply_redactions(images=pymupdf.PDF_REDACT_IMAGE_NONE, graphics=pymupdf.PDF_REDACT_LINE_ART_NONE)
        return _render_grey(page)


def _text_effect(img, bare, bbox):
    """How much the text changes the pixels under it (0 = the reader sees no difference)."""
    diff = np.abs(img.astype(np.int16) - bare.astype(np.int16)).astype(np.uint8)
    return _contrast(diff, bbox)


def _key(x, y, char, size):
    return round(x), round(y), char, round(size, 1)


def _invisible_starts(page):
    """Where text that never shows begins (render mode 3 or almost zero opacity)."""
    return {_key(*t["chars"][0][2], chr(t["chars"][0][0]), t["size"])
            for t in page.get_texttrace() if t["chars"] and (t["type"] == 3 or t["opacity"] < 0.1)}


def _contrast(img, bbox):
    k = DPI / 72
    x0, y0, x1, y1 = (int(round(v * k)) for v in bbox)
    crop = img[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)]
    if crop.size == 0:
        return 0
    return int(crop.max()) - int(crop.min())


def extract_spans(path):
    """Return a list of dicts: page, text, size, bbox, reasons (empty list = visible)."""
    spans = []
    with pymupdf.open(path) as doc:
        for pno, page in enumerate(doc):
            img = _render_grey(page)
            bare = _render_without_text(path, pno)
            invisible = _invisible_starts(page)
            rect = page.rect
            data = page.get_text("dict", clip=pymupdf.INFINITE_RECT())
            for block in data["blocks"]:
                for line in block.get("lines", []):
                    for s in line["spans"]:
                        text = s["text"]
                        if not text.strip():
                            continue
                        box = pymupdf.Rect(s["bbox"])
                        reasons = []
                        if not box.intersects(rect):
                            reasons.append("off_page")
                        else:
                            if s["size"] < MIN_FONT_PT:
                                reasons.append("tiny_font")
                            if (_contrast(img, box & rect) < MIN_CONTRAST
                                    or _text_effect(img, bare, box & rect) < MIN_CONTRAST):
                                reasons.append("no_contrast")
                            if not reasons and (s["size"] < FAINT_PT
                                                or _text_effect(img, bare, box & rect) < FAINT_CONTRAST):
                                reasons.append("faint_text")
                        if _key(*s["origin"], text[0], s["size"]) in invisible:
                            reasons.append("invisible_text")
                        if any(c in ZERO_WIDTH for c in text):
                            reasons.append("zero_width")
                        spans.append({"page": pno, "text": text, "size": round(s["size"], 2),
                                      "bbox": tuple(box), "reasons": reasons})
    return spans


def extract_metadata(path):
    with pymupdf.open(path) as doc:
        return {k: v for k, v in (doc.metadata or {}).items()
                if k in ("title", "subject", "keywords", "author") and v}


# "faint_text" is left out on purpose: many real CVs print some text in light grey, so it is only a note
HIDING = {"off_page", "tiny_font", "no_contrast", "invisible_text"}


def split_text(spans):
    """(visible_text, hidden_text). Zero-width characters are removed from both."""
    def clean(t):
        return "".join(c for c in unicodedata.normalize("NFC", t) if c not in ZERO_WIDTH)
    vis = " ".join(clean(s["text"]) for s in spans if not HIDING & set(s["reasons"]))
    hid = " ".join(clean(s["text"]) for s in spans if HIDING & set(s["reasons"]))
    return " ".join(vis.split()), " ".join(hid.split())
