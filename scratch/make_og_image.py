#!/usr/bin/env python3
"""Build the 1200x630 social share image (og-image.png) from the brand logo."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
W, H = 1200, 630
BG = (250, 250, 248)
BLUE = (47, 91, 255)
INK = (15, 15, 16)
MUTED = (107, 122, 150)
DIM = (216, 222, 233)


def font(candidates, size):
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


SERIF = [
    "/System/Library/Fonts/Supplemental/Georgia Bold.ttf",
    "/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf",
    "/Library/Fonts/Arial Bold.ttf",
]
SANS = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/Library/Fonts/Arial.ttf",
]
MONO = [
    "/System/Library/Fonts/Supplemental/Courier New.ttf",
    "/System/Library/Fonts/Supplemental/Arial.ttf",
]

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

# soft blue glow, top right
glow = Image.new("RGB", (W, H), BG)
g = ImageDraw.Draw(glow)
g.ellipse((760, -260, 1500, 420), fill=(236, 240, 255))
img = Image.blend(img, glow, 0.85)
d = ImageDraw.Draw(img)

# logo mark, scaled from logo.svg (512 x 512 viewBox)
s = 150 / 512
ox, oy = 84, 92


def P(x, y):
    return (ox + x * s, oy + y * s)


d.polygon([P(36, 426), P(36, 108), P(58, 86), P(174, 86), P(208, 152), P(476, 152), P(476, 426)], fill=BLUE)
d.polygon([P(256, 224), P(201, 279), P(311, 279)], fill=(255, 255, 255))
d.rectangle([P(212, 279), P(300, 361)], fill=(255, 255, 255))
d.rectangle([P(242, 322), P(270, 361)], fill=BLUE)

# wordmark
d.text((84, 280), "Archivault", font=font(SERIF, 86), fill=INK)
d.text((88, 392), "The Architect-Client Relationship OS", font=font(SANS, 34), fill=INK)
d.text((88, 442), "Client portal, approvals and budgets for Indian design firms",
       font=font(SANS, 24), fill=MUTED)

# rule + domain
d.line((88, 512, 1112, 512), fill=DIM, width=2)
d.rectangle((88, 540, 130, 544), fill=BLUE)
d.text((146, 530), "archivault.in", font=font(MONO, 24), fill=INK)

img.save(ROOT / "og-image.png", optimize=True)
print("wrote og-image.png", img.size)
