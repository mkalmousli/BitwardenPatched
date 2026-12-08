"""Replace the Bitwarden logos drawn inside the app screens (not just the icons) with our own."""
import os, re
from brand_images import DOTS, PATCH, SHIELD, TOP, BOTTOM

# The patch is a hole in the shield, so the mark survives screens that tint a logo with a single colour.
HOLE = "M16.7 34.7L36.7 14.7A7.5 7.5 0 0 1 47.3 25.3L27.3 45.3A7.5 7.5 0 0 1 16.7 34.7Z"
SVG_DIR = "libs/assets/src/svg/svgs"
WORDMARKS = ("bitwarden-logo.icon.ts", "bitwarden-logo-beta.icon.ts", "side-nav-logo.ts", "side-nav-logo-beta.ts")
MARKS = ("shield.ts", "bitwarden-icon.ts")


def mark():
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="1.6" fill="#{BOTTOM}"/>' for x, y in DOTS)
    return (f'<path d="{SHIELD}" fill="#{TOP}"/><path d="{PATCH}" stroke="#fff" stroke-width="15" '
            f'stroke-linecap="round" fill="none"/>{dots}')


def wordmark(text_class):
    words = ('font-family="system-ui,sans-serif" font-size="31" font-weight="800" '
             'textLength="256" lengthAdjust="spacingAndGlyphs"')  # fits whatever font the system has
    return (f'<svg viewBox="0 0 330 64" xmlns="http://www.w3.org/2000/svg"><title>Bitwarden Patched</title>{mark()}'
            f'<text x="68" y="43" {words}><tspan class="{text_class}">Bitwarden</tspan> '
            f'<tspan fill="#{TOP}">Patched</tspan></text></svg>')


def web(src):
    for name in WORDMARKS + MARKS:
        path = f"{src}/{SVG_DIR}/{name}"
        if not os.path.exists(path):
            raise SystemExit(f"RULE BROKEN, upstream changed: {name}")
        if name in WORDMARKS:
            art = wordmark("tw-fill-fg-nav" if name.startswith("side-nav") else "tw-fill-marketing-logo")
        else:
            art = f'<svg viewBox="0 0 64 64" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">{mark()}</svg>'
        with open(path) as stream:
            text, count = re.subn(r"svg`.*?`", lambda m: f"svg`\n  {art}\n`", stream.read(), flags=re.S)
        if not count:
            raise SystemExit(f"RULE BROKEN, upstream changed: no drawing in {name}")
        with open(path, "w") as stream:
            stream.write(text)
        print(f"logo: {name}")


def android(src):
    sizes = {"logo_bitwarden": (218, 34, 218, 64), "logo_bitwarden_icon": (1024, 1024, 64, 64),
             "logo_shield_icon": (108, 108, 108, 108)}
    for name, (width, height, view_w, view_h) in sizes.items():
        path = f"{src}/ui/src/main/res/drawable/{name}.xml"
        if not os.path.exists(path):
            raise SystemExit(f"RULE BROKEN, upstream changed: {name}")
        shift_x, shift_y = (view_w - 64) / 2, (view_h - 64) / 2
        with open(path, "w") as stream:
            stream.write('<vector xmlns:android="http://schemas.android.com/apk/res/android" '
                         f'android:width="{width}dp" android:height="{height}dp" '
                         f'android:viewportWidth="{view_w}" android:viewportHeight="{view_h}">'
                         f'<group android:translateX="{shift_x}" android:translateY="{shift_y}">'
                         f'<path android:name="logo" android:fillColor="#FF{TOP}" android:fillType="evenOdd" '
                         f'android:pathData="{SHIELD}{HOLE}"/></group></vector>\n')
        print(f"logo: {name}")
