"""Our own identity: a green shield wearing a white patch. One definition feeds PNG, ICO, ICNS, SVG and Android vectors."""
import glob, os

NAME = "Bitwarden Patched"
PAGES = "https://mkalmousli.github.io/BitwardenPatched"
TOP, BOTTOM, DARK = "10B981", "047857", "052E24"
# 64x64 design grid.
SHIELD = "M32 3L7 13V31C7 46 17 55 32 61C47 55 57 46 57 31V13Z"
PATCH = "M22 40L42 20"  # drawn as a thick round-capped stroke
DOTS = [(29.5, 30), (34, 25.5), (30, 34.5), (34.5, 30)]


def _bezier(p0, p1, p2, p3, n=32):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d
                  for a, b, c, d in zip(p0, p1, p2, p3)) for t in (i / n for i in range(1, n + 1))]


def logo(size, gray=False, locked=False):
    """RGBA logo, drawn large and downsampled."""
    from PIL import Image, ImageDraw
    big = 1024
    k = big / 64
    pts = [(32, 3), (7, 13), (7, 31)] + _bezier((7, 31), (7, 46), (17, 55), (32, 61)) \
        + _bezier((32, 61), (47, 55), (57, 46), (57, 31)) + [(57, 13)]
    mask = Image.new("L", (big, big), 0)
    ImageDraw.Draw(mask).polygon([(x * k, y * k) for x, y in pts], fill=255)
    ramp = Image.linear_gradient("L").resize((big, big))
    img = Image.composite(Image.new("RGBA", (big, big), "#" + BOTTOM), Image.new("RGBA", (big, big), "#" + TOP), ramp)
    img.putalpha(mask)
    d = ImageDraw.Draw(img)
    def dot(x, y, r, fill):
        d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=fill)
    d.line([(22 * k, 40 * k), (42 * k, 20 * k)], fill="white", width=int(15 * k))
    dot(22, 40, 7.5, "white")
    dot(42, 20, 7.5, "white")
    for x, y in DOTS:
        dot(x, y, 1.6, "#" + BOTTOM)
    if locked:
        dot(49, 49, 13, "white")
        dot(49, 49, 10.5, "#F59E0B")
    if gray:
        alpha = img.getchannel("A")
        img = img.convert("L").convert("RGBA")
        img.putalpha(alpha)
    return img.resize((size, size), Image.LANCZOS)


def stamp(path):
    """Replace an upstream icon file with our logo, keeping its format and size."""
    from PIL import Image
    name = os.path.basename(path).lower()
    if name.endswith((".ico", ".icns")):
        sizes = [16, 24, 32, 48, 64, 128, 256] if name.endswith(".ico") else None
        logo(1024 if sizes is None else 256).save(path, **({"sizes": [(s, s) for s in sizes]} if sizes else {}))
        return
    with Image.open(path) as old:
        w, h = old.size
    side = min(w, h)
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    canvas.alpha_composite(logo(side, gray="gray" in name, locked="locked" in name), ((w - side) // 2, (h - side) // 2))
    canvas.save(path)


def stamp_all(src, *patterns):
    found = [f for p in patterns for f in glob.glob(f"{src}/{p}")]
    if not found:
        raise SystemExit(f"RULE BROKEN, upstream changed: no icons match {patterns}")
    for f in found:
        stamp(f)


def svg(background=None):
    bg = f'<rect width="64" height="64" rx="14" fill="#{background}"/>' if background else ""
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="1.6" fill="#{BOTTOM}"/>' for x, y in DOTS)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><linearGradient id="g" x2="0" y2="1">'
            f'<stop stop-color="#{TOP}"/><stop offset="1" stop-color="#{BOTTOM}"/></linearGradient>{bg}'
            f'<path d="{SHIELD}" fill="url(#g)"/><path d="{PATCH}" stroke="#fff" stroke-width="15" stroke-linecap="round"/>{dots}</svg>')


def android_vector(monochrome=False):
    """Adaptive-icon foreground; the logo sits inside the 66dp safe zone of the 108dp canvas."""
    def path(data, extra):
        return f'<path android:pathData="{data}" {extra}/>'
    def circle(x, y, r):
        return f"M{x - r},{y}a{r},{r} 0 1,0 {2 * r},0a{r},{r} 0 1,0 {-2 * r},0z"
    patch = 'android:strokeWidth="15" android:strokeLineCap="round" android:strokeColor='
    if monochrome:  # themed icons use alpha only: shield outline plus the patch
        body = path(SHIELD, 'android:strokeColor="#FF000000" android:strokeWidth="4"') + path(PATCH, patch + '"#FF000000"')
    else:
        body = path(SHIELD, f'android:fillColor="#FF{TOP}"') + path(PATCH, patch + '"#FFFFFFFF"')
        body += "".join(path(circle(x, y, 1.6), f'android:fillColor="#FF{BOTTOM}"') for x, y in DOTS)
    return ('<?xml version="1.0" encoding="utf-8"?>\n<vector xmlns:android="http://schemas.android.com/apk/res/android" '
            'android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">'
            f'<group android:translateX="22" android:translateY="22">{body}</group></vector>\n')
