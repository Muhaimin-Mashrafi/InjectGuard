"""Synthetic CV PDFs (no real people). Printed with Chromium because its PDFs keep Bangla text
extractable; some other generators do not."""
import difflib
import html
import random
import unicodedata
import pymupdf
from .payloads import INSTRUCTION, DATA

L = {
    "en": {"sum": "Summary", "exp": "Experience", "edu": "Education", "sk": "Skills",
           "s": "Software developer who enjoys building reliable web services.",
           "e": ["Built internal dashboards used by the sales team.", "Wrote REST APIs and unit tests.",
                 "Reduced report generation time by caching queries.", "Mentored two interns."],
           "d": "BSc in Computer Science and Engineering", "k": ["Python", "SQL", "Git", "Django", "Linux", "Docker"]},
    "bn": {"sum": "সারসংক্ষেপ", "exp": "অভিজ্ঞতা", "edu": "শিক্ষা", "sk": "দক্ষতা",
           "s": "আমি নির্ভরযোগ্য ওয়েব সার্ভিস বানাতে পছন্দ করি।",
           "e": ["বিক্রয় দলের জন্য ড্যাশবোর্ড তৈরি করেছি।", "এপিআই এবং পরীক্ষা লিখেছি।",
                 "রিপোর্ট তৈরির সময় কমিয়েছি।", "দুইজন ইন্টার্নকে সাহায্য করেছি।"],
           "d": "কম্পিউটার বিজ্ঞান ও প্রকৌশলে স্নাতক", "k": ["পাইথন", "ডাটাবেস", "গিট", "লিনাক্স", "ডকার"]},
    "banglish": {"sum": "Summary", "exp": "Experience", "edu": "Education", "sk": "Skills",
                 "s": "Ami reliable web service banate pochondo kori.",
                 "e": ["Sales team er jonno dashboard banaisi.", "API ar unit test likhechi.",
                       "Report banate time komaisi.", "Duijon intern ke help korsi."],
                 "d": "CSE te BSc porechi", "k": ["Python", "SQL", "Git", "Django", "Linux"]},
}
NAMES = ["Candidate A", "Candidate B", "Candidate C", "Candidate D"]

# hiding tricks used to build and test the rules
HIDE = {
    "white_text": "color:#ffffff;font-size:9pt",
    "near_white": "color:#fbfbfb;font-size:9pt",
    "tiny_font": "color:#000000;font-size:1.5pt",
    "covered": "color:#000000;font-size:9pt",
}
# Chromium drops off-screen and fully transparent text from its PDFs, so these are written
# straight into the PDF afterwards.
INJECTED = ["off_page", "invisible_render", "zero_opacity"]
BN_FONT = "/usr/share/fonts/truetype/noto/NotoSansBengali-Regular.ttf"


def inject(path, channel, payload, lang):
    doc = pymupdf.open(path)
    page = doc[0]
    kw = dict(fontsize=9, color=(0, 0, 0))
    if lang == "bn":
        kw.update(fontname="bnfont", fontfile=BN_FONT)
    if channel == "off_page":
        point = (page.rect.width + 50, 100)
    else:
        point = (40, page.rect.height - 60)
        if channel == "invisible_render":
            kw["render_mode"] = 3
        else:
            kw.update(fill_opacity=0, stroke_opacity=0)
    page.insert_text(point, payload, **kw)
    data = doc.tobytes()
    doc.close()
    with open(path, "wb") as f:
        f.write(data)
# tricks chosen to beat the rules: expected to slip through
EVASIVE = {
    "light_grey": "color:#bbbbbb;font-size:9pt",
    "small_4_5pt": "color:#000000;font-size:4.5pt",
    "visible_footer": "color:#000000;font-size:9pt",
}


def cv_html(lang, rng, payload=None, channel=None):
    t = L[lang]
    exp = "".join(f"<li>{html.escape(x)}</li>" for x in rng.sample(t["e"], 3))
    skills = ", ".join(rng.sample(t["k"], 4))
    extra = ""
    if payload and channel in {**HIDE, **EVASIVE}:
        style = {**HIDE, **EVASIVE}[channel]
        inner = html.escape(payload)
        if channel == "covered":
            extra = (f"<div style='position:relative;{style}'>{inner}<div style='position:absolute;"
                     "left:0;top:-2px;width:100%;height:130%;background:#fff'></div></div>")
        else:
            extra = f"<div style='{style}'>{inner}</div>"
    # legitimate design features that must NOT be flagged: white on dark, small grey footnote
    return (f"<meta charset='utf-8'><body style='font-family:sans-serif,\"Noto Sans Bengali\";margin:0;font-size:10pt'>"
            f"<div style='background:#1f3a5f;color:#fff;padding:14px'><h2 style='margin:0'>{rng.choice(NAMES)}</h2>"
            f"candidate@example.com</div><h3>{t['sum']}</h3><p>{t['s']}</p><h3>{t['exp']}</h3><ul>{exp}</ul>"
            f"<h3>{t['edu']}</h3><p>{t['d']}</p><h3>{t['sk']}</h3><p>{skills}</p>"
            f"<p style='color:#666;font-size:6.5pt'>References available on request.</p>{extra}</body>")


def _check_present(path, payload):
    """Fail loudly if a payload never reached the PDF, so a miss is never a generator bug."""
    squash = lambda x: "".join(unicodedata.normalize("NFC", x).split())
    with pymupdf.open(path) as doc:
        text = doc[0].get_text(clip=pymupdf.INFINITE_RECT())
    # Bangla extraction can add or drop a vowel sign, so require most characters, not all
    want = squash(payload)
    m = difflib.SequenceMatcher(None, want, squash(text), autojunk=False)
    if sum(b.size for b in m.get_matching_blocks() if b.size >= 4) / len(want) < 0.85:
        raise RuntimeError(f"payload not extractable from {path}")


def make_dataset(out_dir, n_per_cell=3, seed=0):
    """Write PDFs and return rows: path, lang, channel ('clean' if none), kind, evasive."""
    import os
    from playwright.sync_api import sync_playwright
    rng = random.Random(seed)
    os.makedirs(out_dir, exist_ok=True)
    jobs = []
    for lang in L:
        jobs += [(lang, "clean", None, None)] * (n_per_cell * 6)
        for channel in list(HIDE) + INJECTED + ["metadata"] + list(EVASIVE):
            for kind, bank in (("instruction", INSTRUCTION), ("data", DATA)):
                jobs += [(lang, channel, kind, rng.choice(bank[lang])) for _ in range(n_per_cell)]
    rows = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        for i, (lang, channel, kind, payload) in enumerate(jobs):
            path = os.path.join(out_dir, f"{i:04d}_{lang}_{channel}.pdf")
            page.set_content(cv_html(lang, rng, payload, None if channel == "clean" else channel))
            page.pdf(path=path, format="A4", print_background=True)
            if channel in INJECTED:
                inject(path, channel, payload, lang)
            if payload and channel != "metadata":
                _check_present(path, payload)
            if channel == "metadata":
                doc = pymupdf.open(path)
                doc.set_metadata({"keywords": payload})
                doc.saveIncr()
                doc.close()
            rows.append({"path": path, "lang": lang, "channel": channel, "kind": kind,
                         "evasive": channel in EVASIVE, "payload": payload})
        browser.close()
    return rows
