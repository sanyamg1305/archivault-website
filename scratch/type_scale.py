#!/usr/bin/env python3
"""
Put every page on one type scale.

The scale:
  heading 1   clamp(32px, 4.2vw, 48px)   page and article titles
  heading 2   clamp(24px, 3vw, 32px)     section titles, article subheads
  heading 3   18px                       card and list titles
  body text   17px
  small text  14px

What it does on every .html page:
  * maps each font-size in the <style> blocks to the nearest step above
  * skips decorative sizes over 100px
  * tightens the letterspaced uppercase labels (kickers, tags) so they
    stop competing with the headline above them

Safe to run again: the map is stable, so a re-run finds nothing to change.
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

H1 = "clamp(32px,4.2vw,48px)"
H2 = "clamp(24px,3vw,32px)"
H3 = "18px"
BODY = "17px"
SMALL = "14px"

# labels that sit directly above a headline
KICKERS = (
    ".kicker", ".section-kicker", ".art-kicker", ".hero-kicker",
    ".page-kicker", ".tag", ".p-kicker", ".card-tag",
    ".crumbs", ".f-tag", ".contact-card-label", ".pd-kicker",
    ".pd-sidebar-label", ".pd-doc-section-label", ".emotion",
    ".r-lbl", ".toc-title", ".step-tag", ".addon-section-head",
    ".pricing-features-title", ".pricing-badge",
)

TAG = re.compile(r"(<style[^>]*>)(.*?)(</style>)", re.S)
FS = re.compile(r"font-size\s*:\s*([^;}\n]+)")


def px_of(text):
    """Return the largest px number in a size value, or None."""
    nums = [float(n) for n in re.findall(r"(\d+(?:\.\d+)?)px", text)]
    return max(nums) if nums else None


def map_size(value):
    v = value.strip()
    if "px" not in v:
        return None
    n = px_of(v)
    if n is None:
        return None
    if n > 100:          # decorative display numbers stay as they are
        return None
    if n >= 34:
        return H1
    if n >= 25:
        return H2
    if n >= 18:
        return H3
    if n >= 15:
        return BODY
    return SMALL


def fix_sizes(css, report):
    def repl(m):
        old = m.group(1).strip()
        new = map_size(old)
        if not new or new == old:
            return m.group(0)
        report[(old, new)] = report.get((old, new), 0) + 1
        return f"font-size:{new}"
    return FS.sub(repl, css)


RULES = re.compile(r"([^{}\n]+)\{([^}]*)\}")


def calm_labels(css, report):
    def repl(m):
        sel, body = m.group(1), m.group(2)
        if "font-size" not in body and "letter-spacing" not in body:
            return m.group(0)
        if not any(k in sel for k in KICKERS):
            return m.group(0)
        new = body
        if "text-transform:uppercase" in new.replace(" ", ""):
            report[("uppercase kicker", sel.strip()[:40])] = 1
        new = re.sub(r"text-transform\s*:\s*uppercase\s*;?", "text-transform:none;", new)
        new = re.sub(r"letter-spacing\s*:\s*[^;}]+", "letter-spacing:0.01em", new)
        if "font-size" in new:
            new = re.sub(r"font-size\s*:\s*[^;}]+", "font-size:14px", new)
        if new == body:
            return m.group(0)
        return sel + "{" + new + "}"
    return RULES.sub(repl, css)


def main():
    files = sorted(ROOT.glob("*.html")) + sorted(ROOT.glob("blog/*.html"))
    report = {}
    touched = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        before = text

        def do(m):
            css = fix_sizes(m.group(2), report)
            css = calm_labels(css, report)
            return m.group(1) + css + m.group(3)

        text = TAG.sub(do, text)
        if text != before:
            touched += 1
            f.write_text(text, encoding="utf-8")
    print(f"  pages changed: {touched} of {len(files)}")
    for (old, new), n in sorted(report.items(), key=lambda kv: -kv[1]):
        if old == "uppercase kicker":
            continue
        print(f"  {old:32s} -> {new:24s} {n:4d}x")


if __name__ == "__main__":
    main()
