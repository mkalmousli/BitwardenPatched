#!/usr/bin/env python3
"""Regenerate the F-Droid listing images (icon, feature graphic, promo screenshots) under fdroid/locale/en-US. Needs Pillow."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from PIL import Image, ImageDraw, ImageFont
import brand_images

OUT = f"{HERE}/locale/en-US"
FONTS = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"]
font = lambda n: ImageFont.truetype(next(f for f in FONTS if os.path.exists(f)), n)


def shield(size):
    return brand_images.logo(size)


def gradient(w, h, c1="#052e24", c2="#047857"):
    g = Image.linear_gradient("L").resize((w, h)).rotate(0)
    return Image.composite(Image.new("RGB", (w, h), c2), Image.new("RGB", (w, h), c1), g)


def centered(d, w, y, text, f, fill):
    d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def card(w, h, title, lines, shield_px, top=.12):
    img = gradient(w, h).convert("RGBA")
    img.alpha_composite(shield(shield_px), ((w - shield_px) // 2, int(h * top)))
    d = ImageDraw.Draw(img)
    y = int(h * top) + shield_px + int(h * .05)
    centered(d, w, y, title, font(int(w * .075)), "white")
    y += int(w * .11)
    for l in lines:
        centered(d, w, y, l, font(int(w * .04)), "#bbf7d0")
        y += int(w * .06)
    return img.convert("RGB")


os.makedirs(f"{OUT}/phoneScreenshots", exist_ok=True)
shield(512).save(f"{OUT}/icon.png")
# The repo icon stays a plain square so F-Droid clients can round it themselves.
g = gradient(512, 512).convert("RGBA")
g.alpha_composite(shield(400), (56, 56))
g.save(f"{HERE}/repo-icon.png")
card(1024, 500, "Bitwarden Patched", ["Unofficial, auto-updated build", "of the open-source Bitwarden app"], 140, .06).save(f"{OUT}/featureGraphic.png")
card(1080, 1920, "Bitwarden Patched", ["Unofficial patch, not the official app", "Client-side premium checks enabled", "Encryption and sync unchanged", "Source and full patch list:", "github.com/mkalmousli/", "BitwardenPatched", "Next: original Bitwarden screenshots"], 380, .10).save(f"{OUT}/phoneScreenshots/1.png")
# Social preview for the website.
og = gradient(1200, 630).convert("RGBA")
og.alpha_composite(shield(380), (100, 125))
d = ImageDraw.Draw(og)
d.text((560, 180), "Bitwarden", font=font(92), fill="white")
d.text((560, 285), "Patched", font=font(92), fill="#6ee7b7")
d.text((564, 420), "Auto-updated Android, desktop", font=font(30), fill="#d1fae5")
d.text((564, 462), "and browser builds, open source", font=font(30), fill="#d1fae5")
og.convert("RGB").save(f"{os.path.dirname(HERE)}/docs/og.png")
