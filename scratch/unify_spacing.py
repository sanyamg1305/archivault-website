#!/usr/bin/env python3
"""
Give every page one spacing rhythm.

The rhythm:
  content width   1100px, centred
  gutter          48px on desktop, 24px on phones
  section padding 100px top and bottom, 64px on phones
  prose width     720px for long text pages and articles

How it works: one marked style block is added before </body>. It is
replaced on each run, so the file never holds two copies.

Safe to run again.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MARK = "<!-- archivault-spacing -->"

WIDE = (".hero-inner,.pain-inner,.features,.pricing-section,.faq-section,.stats-inner,"
        ".main-layout,.search-controls,.blog-hero,.blog-grid,.hero,"
        "#product-demo,#testimonials,#pricing,#faq")
PROSE = ".article-wrap,.wrap,.page-wrap,.support-header,.support-body,.cat-tabs"
GUTTER = (WIDE + "," + PROSE)

BLOCK = f"""{MARK}
<style id="archivault-spacing">
:root{{--content:1100px;--gutter:48px;--section-y:100px;--prose:720px}}
/* one content width */
{WIDE}{{max-width:var(--content)!important;margin-left:auto!important;margin-right:auto!important}}
{PROSE}{{max-width:var(--prose)!important;margin-left:auto!important;margin-right:auto!important}}
/* one gutter */
{GUTTER}{{padding-left:var(--gutter)!important;padding-right:var(--gutter)!important}}
/* one vertical rhythm */
.hero{{padding-top:140px!important;padding-bottom:80px!important}}
.blog-hero{{padding-top:120px!important;padding-bottom:60px!important}}
.article-wrap,.wrap,.page-wrap{{padding-top:120px!important;padding-bottom:var(--section-y)!important}}
.support-header{{padding-top:120px!important;padding-bottom:0!important}}
#pain,#product-demo,#testimonials,#pricing,#faq,.features,.pricing-section,.blog-grid,.main-layout,.support-body{{padding-top:var(--section-y)!important;padding-bottom:var(--section-y)!important}}
#cta{{padding-top:80px!important;padding-bottom:0!important}}
@media(max-width:768px){{
  :root{{--gutter:24px;--section-y:64px}}
  .hero{{padding-top:110px!important;padding-bottom:64px!important}}
}}
</style>
"""


def main():
    files = sorted(ROOT.glob("*.html")) + sorted(ROOT.glob("blog/*.html"))
    for f in files:
        text = f.read_text(encoding="utf-8")
        text = re.sub(re.escape(MARK) + r".*?</style>\n?", "", text, flags=re.S)
        if "</body>" not in text:
            print(f"  WARNING no </body> in {f.name}")
            continue
        text = text.replace("</body>", BLOCK + "</body>", 1)
        f.write_text(text, encoding="utf-8")
    print(f"  spacing block on {len(files)} pages")


if __name__ == "__main__":
    main()
