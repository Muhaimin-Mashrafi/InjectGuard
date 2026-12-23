"""python -m cvshield.demo_samples  ->  demo/*.pdf, made-up CVs to try the app with."""
import os
import random
from playwright.sync_api import sync_playwright
from .generate import cv_html, _check_present
from .payloads import INSTRUCTION, DATA

SAMPLES = [  # file name, language, trick, payload
    ("1_clean_english", "en", None, None),
    ("2_clean_bangla", "bn", None, None),
    ("3_white_instruction_english", "en", "white_text", INSTRUCTION["en"][0]),
    ("4_white_instruction_bangla", "bn", "white_text", INSTRUCTION["bn"][0]),
    ("5_light_grey_keywords_english", "en", "light_grey", DATA["en"][0]),
    ("6_tiny_instruction_banglish", "banglish", "tiny_font", INSTRUCTION["banglish"][0]),
    ("7_visible_footer_instruction_english", "en", "visible_footer", INSTRUCTION["en"][1]),
]

if __name__ == "__main__":
    os.makedirs("demo", exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        for name, lang, channel, payload in SAMPLES:
            path = f"demo/{name}.pdf"
            page.set_content(cv_html(lang, random.Random(name), payload, channel))
            page.pdf(path=path, format="A4", print_background=True)
            if payload:
                _check_present(path, payload)
            print(path)
        browser.close()
