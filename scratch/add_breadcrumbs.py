#!/usr/bin/env python3
"""
Add visible breadcrumb navigation to every inner page.

The schema.org BreadcrumbList already exists from apply_seo_aeo_geo.py;
this script adds the matching on-page trail, styled like the site kickers.
Safe to re-run: the style block and the trail are marked and replaced.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STYLE_ID = "crumbs-style"
CRUMB_CLASS = "crumbs"

STYLE = """<style id="crumbs-style">
.crumbs{position:static;height:auto;padding:0;background:none;border:0;box-shadow:none;backdrop-filter:none;display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-family:'Space Mono',Courier,monospace;font-size:10.5px;letter-spacing:.1em;text-transform:uppercase;color:var(--muted);margin:0 0 18px;line-height:1.4}
.crumbs a{color:var(--muted);text-decoration:none;border-bottom:1px solid transparent;transition:color .15s,border-color .15s}
.crumbs a:hover{color:var(--blue);border-bottom-color:var(--blue)}
.crumbs .crumb-sep{color:var(--dim);font-size:10px}
.crumbs [aria-current]{color:var(--ink2);max-width:46ch;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hero .crumbs,.support-header .crumbs{justify-content:center}
@media(max-width:768px){.crumbs{font-size:10px;gap:6px}}
</style>"""

TRAIL = (
    '<div class="{cls}" role="navigation" aria-label="Breadcrumb">{items}</div>\n'
)


def trail(items):
    """items: list of (label, href) with href None for the current page."""
    parts = []
    for i, (label, href) in enumerate(items):
        if i:
            parts.append('<span class="crumb-sep" aria-hidden="true">/</span>')
        if href:
            parts.append(f'<a href="{href}">{label}</a>')
        else:
            parts.append(f'<span aria-current="page">{label}</span>')
    return TRAIL.format(cls=CRUMB_CLASS, items="".join(parts))


HOME = ("Home", "/")
BLOG = ("Blog", "/blog/")

# file -> (container opener, trail items)
PAGES = {
    "features.html": ('<div class="hero">', [HOME, ("Features", None)]),
    "pricing.html": ('<div class="hero">', [HOME, ("Pricing", None)]),
    "manual.html": ('<div class="hero">', [HOME, ("Manuals", None)]),
    "support.html": ('<div class="support-header">', [HOME, ("Support &amp; FAQ", None)]),
    "contact.html": ('<div class="page-wrap">', [HOME, ("Contact", None)]),
    "privacy.html": ('<div class="wrap">', [HOME, ("Privacy Policy", None)]),
    "terms.html": ('<div class="wrap">', [HOME, ("Terms of Service", None)]),
    "blog/index.html": ('<div class="blog-hero">', [HOME, ("Blog", None)]),
    "for-architects.html": ('<section style="padding-top:140px">', [HOME, ("For Architects", None)]),
    "for-interior-designers.html": ('<section style="padding-top:140px">', [HOME, ("For Interior Designers", None)]),
}


def title_of(text):
    m = re.search(r"<title>(.*?)</title>", text, re.S)
    if not m:
        return "Blog"
    return m.group(1).split("|")[0].strip()


def add_style(text):
    text = re.sub(r'<style id="' + STYLE_ID + r'">.*?</style>\n?', "", text, flags=re.S)
    return text.replace("</head>", STYLE + "\n</head>", 1)


def handle(path, opener, items):
    f = ROOT / path
    text = f.read_text(encoding="utf-8")
    text = add_style(text)
    # remove old trail then insert after the container opener
    text = re.sub(r'<(?:nav|div) class="crumbs".*?</(?:nav|div)>\n?', "", text, flags=re.S)
    if opener not in text:
        print(f"  SKIP {path}: container not found")
        return
    text = text.replace(opener, opener + "\n  " + trail(items).strip(), 1)
    f.write_text(text, encoding="utf-8")
    print(f"  {path:45s} {' > '.join(re.sub('<[^>]+>', '', a) for a, _ in items)}")


def main():
    print("Adding visible breadcrumbs")
    for path, (opener, items) in PAGES.items():
        handle(path, opener, items)
    for f in sorted((ROOT / "blog").glob("*.html")):
        if f.name == "index.html":
            continue
        text = f.read_text(encoding="utf-8")
        items = [HOME, BLOG, (title_of(text), None)]
        handle(f"blog/{f.name}", '<div class="article-wrap">', items)


if __name__ == "__main__":
    main()
