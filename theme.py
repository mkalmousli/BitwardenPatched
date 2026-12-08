"""Turn Bitwarden's blues (and blue-tinted greys) green in an upstream source tree. Every colour keeps its
relative luminance, so all text and button contrast stays exactly what upstream designed."""
import colorsys, os, re

HUE = 156 / 360
ALPHA_FIRST = (".kt", ".xml")  # #AARRGGBB and 0xAARRGGBB; web files use #RRGGBBAA
EXTENSIONS = (".css", ".scss", ".ts", ".tsx", ".html", ".svg", ".kt", ".xml")


def luminance(rgb):
    lin = [c / 3294.6 if c <= 10 else ((c / 255 + .055) / 1.055) ** 2.4 for c in rgb]
    return .2126 * lin[0] + .7152 * lin[1] + .0722 * lin[2]


def green(rgb):
    h, _, s = colorsys.rgb_to_hls(*(c / 255 for c in rgb))
    if not 195 <= h * 360 <= 245 or s < .08:
        return rgb
    want, low, high = luminance(rgb), 0.0, 1.0
    for _ in range(18):
        mid = (low + high) / 2
        out = tuple(round(c * 255) for c in colorsys.hls_to_rgb(HUE, mid, s * .85))
        low, high = (mid, high) if luminance(out) < want else (low, mid)
    return out


def _hex(value):
    return "".join(f"{c:02x}" for c in green(tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))))


def recolor(text, alpha_first):
    def literal(m):
        digits = m[2]
        if len(digits) == 8 and alpha_first:
            return m[1] + digits[:2] + _hex(digits[2:])
        return m[1] + _hex(digits[:6]) + digits[6:]

    def triplet(m):
        r, g, b = green((int(m[2]), int(m[4]), int(m[6])))
        return f"{m[1]}{r}{m[3]}{g}{m[5]}{b}"

    text = re.sub(r"(?<!&)(#)([0-9a-fA-F]{8}|[0-9a-fA-F]{6})(?![0-9a-zA-Z_-])", literal, text)
    if alpha_first:  # Kotlin colours are 8-digit literals; elsewhere 0x numbers are ordinary code
        text = re.sub(r"(Color\((?:color = )?0x)([0-9a-fA-F]{8})(?![0-9a-zA-Z_])", literal, text)
    # rgb(1, 2, 3), rgba(1 2 3 / .5) and design tokens such as "--color-primary-600: 23 93 220;"
    return re.sub(r"(rgba?\(\s*|--[\w-]+:\s*)(\d{1,3})(\s*,\s*|\s+)(\d{1,3})(\s*,\s*|\s+)(\d{1,3})(?!\d|\.|%)", triplet, text)


def apply(src, roots):
    changed = 0
    for root in roots:
        for folder, dirs, files in os.walk(f"{src}/{root}"):
            dirs[:] = [d for d in dirs if d not in ("node_modules", "build", "dist")]
            for name in files:
                if not name.endswith(EXTENSIONS):
                    continue
                path = os.path.join(folder, name)
                with open(path, encoding="utf-8", errors="surrogateescape", newline="") as stream:
                    old = stream.read()
                new = recolor(old, name.endswith(ALPHA_FIRST))
                if new != old:
                    changed += 1
                    with open(path, "w", encoding="utf-8", errors="surrogateescape", newline="") as stream:
                        stream.write(new)
    if changed < 20:
        raise SystemExit(f"RULE BROKEN, upstream changed: only {changed} files had colours to turn green")
    print(f"theme: {changed} files turned green")


def mark(src, stylesheet):
    """A green bar across the top of every window and a PATCHED tag in the browser popup title."""
    path = f"{src}/{stylesheet}"
    if not os.path.exists(path):
        raise SystemExit(f"RULE BROKEN, upstream changed: {stylesheet}")
    with open(path, "a") as stream:
        stream.write('\nbody::before { content: ""; position: fixed; inset: 0 0 auto 0; height: 3px; z-index: 99999; '
                     'pointer-events: none; background: linear-gradient(90deg, #047857, #34d399, #047857); }\n'
                     'popup-header h1::after { content: "PATCHED"; margin-inline-start: 8px; padding: 2px 7px; '
                     'border-radius: 99px; background: #047857; color: #fff; font-size: 9px; font-weight: 700; '
                     'letter-spacing: .08em; vertical-align: middle; }\n'
                     # a tinted title bar works on both light and dark themes
                     'popup-header header, popup-header [data-testid="title-bar"] { '
                     'background-color: color-mix(in srgb, #10b981 20%, transparent) !important; '
                     'border-bottom: 2px solid #10b981; }\n')
