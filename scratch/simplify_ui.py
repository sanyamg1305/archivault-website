#!/usr/bin/env python3
"""
Remove the decoration layer from every page and keep one quiet hover.

What it removes:
  * the scroll progress bar
  * the moving scan line
  * the mouse-following spotlight on every card
  * the blue glow shadows and the card lift on hover
  * the uppercase monospace override on small labels

What it keeps:
  * one border-colour change on hover, so links and cards still feel live
  * overflow clipping on cards, so nothing spills out of a rounded box

Safe to run again: the block is marked and replaced, never doubled.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = "<!-- FUTURISTIC INTERACTIVE OVERLAYS & CONTROLS -->"
CALM_MARK = "<!-- archivault-calm-ui -->"

CALM = """%(calm_mark)s
<style id="archivault-calm">
.card,.pricing-card,.c-card,.blog-card,.contact-card,.feature-block,.result-card,.testimonial-card,.cta-block,.os-preview{overflow:hidden}
.card,.pricing-card,.c-card,.blog-card,.contact-card,.feature-block,.result-card,.testimonial-card,.related-card{transition:border-color .18s ease,background-color .18s ease}
.card:hover,.pricing-card:hover,.c-card:hover,.blog-card:hover,.contact-card:hover,.feature-block:hover,.result-card:hover,.testimonial-card:hover,.related-card:hover{transform:none!important;box-shadow:none!important;border-color:#b9c4d8!important}
.nav-cta,.btn-primary,.book-btn{box-shadow:none!important}
.nav-cta:hover,.btn-primary:hover,.book-btn:hover{box-shadow:none!important;transform:none!important}
</style>
""" % {"calm_mark": CALM_MARK}


def strip_old(text):
    """Remove a previous calm block and the decoration block."""
    text = re.sub(re.escape(CALM_MARK) + r".*?</style>\n?", "", text, flags=re.S)
    # decoration block: marker, two fixed divs, one <style>, one <script>
    text = re.sub(
        re.escape(MARK) + r".*?</script>\n?",
        "",
        text,
        count=1,
        flags=re.S,
    )
    return text


def main():
    files = sorted(ROOT.glob("*.html")) + sorted(ROOT.glob("blog/*.html"))
    changed = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        new = strip_old(text)
        if new != text:
            changed += 1
        if "</body>" in new:
            new = new.replace("</body>", CALM + "</body>", 1)
        else:
            print(f"  WARNING no </body> in {f.name}")
        f.write_text(new, encoding="utf-8")
    print(f"  cleaned {changed} pages, calm hover on {len(files)} pages")


if __name__ == "__main__":
    main()
