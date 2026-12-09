#!/usr/bin/env python3
"""Generate TiteOS "TiteClassic" theme assets.

Everything here is drawn procedurally so the artwork is original:
  * xfwm4 window-frame pieces and title-bar buttons (XPM)
  * the default wallpaper (SVG)
  * the Start-button / distro logo (SVG)

Run from the repository root:  python3 tools/gen_theme.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROOT = ROOT / "iso/config/includes.chroot_after_packages"
XFWM = CHROOT / "usr/share/themes/TiteClassic/xfwm4"

# Classic palette
FACE = "#d4d0c8"
LIGHT = "#ffffff"
SHADOW = "#808080"
DARK = "#404040"
BLACK = "#000000"
# ReactOS / Windows 2000 classic caption: gradient from TITLE to TITLE_END
TITLE = {"active": "#0a246a", "inactive": "#808080"}
TITLE_END = {"active": "#a6caf0", "inactive": "#c0c0c0"}
GRAD_W = 220     # width of the caption gradient that ends at the buttons

B = 4            # border width
T = 23           # top height: 4 border rows + 18 title rows + 1 face row
TITLE_Y0, TITLE_Y1 = 4, 22   # title band rows [4, 22)
W, H = 300, 200  # virtual window used to slice frame pieces


def frame_pixel(x, y, state, w=W, h=H):
    """Colour of pixel (x, y) of a classic window frame of size w*h."""
    # Ring 0: outer bevel
    if x == w - 1 or y == h - 1:
        return DARK
    if x == 0 or y == 0:
        return FACE
    # Ring 1
    if x == w - 2 or y == h - 2:
        return SHADOW
    if x == 1 or y == 1:
        return LIGHT
    # Rings 2-3 are plain face colour
    if x < B or x >= w - B or y < B or y >= h - B:
        return FACE
    if TITLE_Y0 <= y < TITLE_Y1:
        return TITLE[state]
    return FACE


def lerp(c0, c1, t):
    a = [int(c0[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def write_xpm(path, pixels):
    """pixels: list of rows of '#rrggbb' strings."""
    h, w = len(pixels), len(pixels[0])
    colors = sorted({c for row in pixels for c in row})
    alphabet = ".#+@$%&*=-;:>,<1234567890abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if len(colors) <= len(alphabet):
        cpp, keys = 1, list(alphabet)
    else:
        cpp, keys = 2, [a + b for a in alphabet for b in alphabet]
    cmap = {c: keys[i] for i, c in enumerate(colors)}
    name = path.stem.replace("-", "_")
    lines = [f'"{w} {h} {len(colors)} {cpp}",']
    lines += [f'"{cmap[c]} c {c}",' for c in colors]
    lines += ['"' + "".join(cmap[c] for c in row) + '",' for row in pixels]
    lines[-1] = lines[-1].rstrip(",")
    path.write_text("/* XPM */\nstatic char * " + name + "[] = {\n" + "\n".join(lines) + "\n};\n")


def piece(x0, y0, pw, ph, state):
    return [[frame_pixel(x, y, state) for x in range(x0, x0 + pw)] for y in range(y0, y0 + ph)]


# --- title-bar button glyphs (1 = black pixel), drawn on a 16x14 face ---
GLYPHS = {
    "close": [
        "........",
        "11....11",
        ".11..11.",
        "..1111..",
        "...11...",
        "..1111..",
        ".11..11.",
        "11....11",
    ],
    "maximize": [
        "111111111",
        "111111111",
        "1.......1",
        "1.......1",
        "1.......1",
        "1.......1",
        "1.......1",
        "111111111",
    ],
    "maximize-toggled": [
        "..111111",
        "..111111",
        "..1....1",
        "111111.1",
        "111111.1",
        "1....111",
        "1....1..",
        "111111..",
    ],
    "hide": [
        "......",
        "......",
        "......",
        "......",
        "......",
        "......",
        "111111",
        "111111",
    ],
}

BW, BH = 16, 14      # button face size
BX, BY = 0, 6        # where the face sits in the 18x23 button pixmap
PW = 18              # button pixmap width (2px gap after the face)


def recolor_title(img, color):
    """Paint the caption band of a piece in one colour."""
    for y in range(TITLE_Y0, TITLE_Y1):
        img[y] = [color] * len(img[y])
    return img


def recolor_band_edge(img, state):
    """Top-right corner: inside the border, the caption band uses the end colour."""
    for y in range(TITLE_Y0, TITLE_Y1):
        for x, c in enumerate(img[y]):
            if c == TITLE[state]:
                img[y][x] = TITLE_END[state]
    return img


def gradient_piece(state):
    """Caption piece that fades from TITLE to TITLE_END, drawn at the right end."""
    img = piece(10, 0, GRAD_W, T, state)
    for y in range(TITLE_Y0, TITLE_Y1):
        img[y] = [lerp(TITLE[state], TITLE_END[state], x / (GRAD_W - 1)) for x in range(GRAD_W)]
    return img


def button(kind, state, mode):
    """mode: normal | prelight | pressed"""
    img = piece(10, 0, PW, T, state)  # title-bar background under the button
    if kind == "menu":
        return img  # xfwm4 draws the application icon here (show_app_icon)
    recolor_title(img, TITLE_END[state])  # caption buttons sit where the gradient ends
    pressed = mode == "pressed"
    for y in range(BH):
        for x in range(BW):
            if pressed:
                tl0, tl1, br0, br1 = DARK, SHADOW, LIGHT, FACE
            else:
                tl0, tl1, br0, br1 = FACE, LIGHT, DARK, SHADOW
            if x == BW - 1 or y == BH - 1:
                c = br0
            elif x == 0 or y == 0:
                c = tl0
            elif x == BW - 2 or y == BH - 2:
                c = br1
            elif x == 1 or y == 1:
                c = tl1
            else:
                c = "#e4e0d8" if mode == "prelight" else FACE
            img[BY + y][BX + x] = c
    g = GLYPHS[kind]
    gw, gh = len(g[0]), len(g)
    ox = BX + (BW - gw) // 2 + (1 if pressed else 0)
    oy = BY + (BH - gh) // 2 + (1 if pressed else 0)
    ink = BLACK if state == "active" else SHADOW
    for y, row in enumerate(g):
        for x, ch in enumerate(row):
            if ch == "1":
                img[oy + y][ox + x] = ink
    return img


def gen_xfwm():
    XFWM.mkdir(parents=True, exist_ok=True)
    for st in ("active", "inactive"):
        write_xpm(XFWM / f"top-left-{st}.xpm", piece(0, 0, B, T, st))
        # xfwm4 4.20 lays a caption out as  title-1 | title-2 | title-3 (tiled,
        # under the text) | title-4 (at its own width, right before the buttons)
        # | title-5 (behind the buttons). The ReactOS / Windows 2000 gradient is
        # therefore title-4, fading into title-5's end colour at the buttons.
        for i in range(1, 4):
            write_xpm(XFWM / f"title-{i}-{st}.xpm", piece(10, 0, 1, T, st))
        write_xpm(XFWM / f"title-4-{st}.xpm", gradient_piece(st))
        write_xpm(XFWM / f"title-5-{st}.xpm", recolor_title(piece(10, 0, 1, T, st), TITLE_END[st]))
        # right frame corner continues the light end of the gradient
        write_xpm(XFWM / f"top-right-{st}.xpm", recolor_band_edge(piece(W - B, 0, B, T, st), st))
        write_xpm(XFWM / f"left-{st}.xpm", piece(0, 50, B, 1, st))
        write_xpm(XFWM / f"right-{st}.xpm", piece(W - B, 50, B, 1, st))
        write_xpm(XFWM / f"bottom-left-{st}.xpm", piece(0, H - B, 16, B, st))
        write_xpm(XFWM / f"bottom-right-{st}.xpm", piece(W - 16, H - B, 16, B, st))
        write_xpm(XFWM / f"bottom-{st}.xpm", piece(50, H - B, 1, B, st))
        for kind in ("close", "maximize", "maximize-toggled", "hide", "menu"):
            write_xpm(XFWM / f"{kind}-{st}.xpm", button(kind, st, "normal"))
            if st == "active":
                write_xpm(XFWM / f"{kind}-prelight.xpm", button(kind, st, "prelight"))
                write_xpm(XFWM / f"{kind}-pressed.xpm", button(kind, st, "pressed"))

    (XFWM / "themerc").write_text("""\
# TiteClassic xfwm4 theme (generated by tools/gen_theme.py)
active_text_color=#ffffff
inactive_text_color=#d4d0c8
button_offset=2
button_spacing=0
full_width_title=true
maximized_offset=4
show_app_icon=true
title_alignment=left
title_horizontal_offset=4
title_shadow_active=false
title_shadow_inactive=false
title_vertical_offset_active=1
title_vertical_offset_inactive=1
""")


LOGO = """\
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64">
  <!-- TiteOS logo: a thought bubble with a spark. Original artwork. -->
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#3a7bd5"/>
      <stop offset="1" stop-color="#0a246a"/>
    </linearGradient>
  </defs>
  <circle cx="10" cy="56" r="4" fill="url(#g)" stroke="#fff" stroke-width="1.5"/>
  <circle cx="18" cy="47" r="6" fill="url(#g)" stroke="#fff" stroke-width="1.5"/>
  <ellipse cx="38" cy="26" rx="23" ry="19" fill="url(#g)" stroke="#fff" stroke-width="2.5"/>
  <path d="M38 12 L41 23 L52 26 L41 29 L38 40 L35 29 L24 26 L35 23 Z" fill="#ffd23f"/>
</svg>
"""

WALLPAPER = """\
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- TiteOS default wallpaper: the classic Windows 2000 / ReactOS desktop blue.
       Original artwork. -->
  <defs>
    <linearGradient id="desk" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#4a7fb8"/>
      <stop offset="0.55" stop-color="#3a6ea5"/>
      <stop offset="1" stop-color="#1d4677"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.5" cy="0.42" r="0.55">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.16"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ray" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#ffffff" stop-opacity="0.06"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="1920" height="1080" fill="url(#desk)"/>
  <rect width="1920" height="1080" fill="url(#glow)"/>
  <g fill="url(#ray)">
    <polygon points="960,420 -200,0 300,0"/>
    <polygon points="960,420 700,0 1220,0"/>
    <polygon points="960,420 1620,0 2120,0"/>
    <polygon points="960,420 2120,700 2120,1080"/>
    <polygon points="960,420 -200,700 -200,1080"/>
  </g>
  <g transform="translate(872 300) scale(2.75)">
""" + "\n".join("    " + l for l in LOGO.splitlines()[1:-1]) + """
  </g>
  <text x="960" y="530" font-family="Tahoma, DejaVu Sans, sans-serif" font-size="58"
        font-weight="bold" fill="#ffffff" text-anchor="middle">TiteOS</text>
  <text x="960" y="572" font-family="Tahoma, DejaVu Sans, sans-serif" font-size="22"
        fill="#dfe9f5" text-anchor="middle">Windows programs, no virtual machine</text>
</svg>
"""


def gen_svgs():
    icon = CHROOT / "usr/share/icons/hicolor/scalable/apps/titeos-start.svg"
    icon.parent.mkdir(parents=True, exist_ok=True)
    icon.write_text(LOGO)
    wp = CHROOT / "usr/share/backgrounds/titeos/titeos-default.svg"
    wp.parent.mkdir(parents=True, exist_ok=True)
    wp.write_text(WALLPAPER)


if __name__ == "__main__":
    gen_xfwm()
    gen_svgs()
    print("theme assets written to", CHROOT)
