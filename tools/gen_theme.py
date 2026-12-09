#!/usr/bin/env python3
"""Generate the TiteOS desktop themes.

Every theme is described by a THEMES entry below and drawn procedurally, so all
artwork is original. In the style of a Windows era, but with no Microsoft or
ReactOS artwork. For each theme this writes into the image:

  usr/share/themes/<Name>/xfwm4/      window frames and caption buttons (XPM) + themerc
  usr/share/themes/<Name>/gtk-3.0/    GTK 3 stylesheet (tools/gtk-base.css + palette + extras)
  usr/share/themes/<Name>/gtk-2.0/    GTK 2 colours
  usr/share/themes/<Name>/index.theme
  usr/share/themes/<Name>/titeos/     wallpaper.svg, preview.svg, wine-colors.reg
  usr/share/titeos/themes.json        the list the theme switcher reads

plus the TiteOS logo. Run from the repository root:  python3 tools/gen_theme.py
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHROOT = ROOT / "iso/config/includes.chroot_after_packages"
THEMES_DIR = CHROOT / "usr/share/themes"
GTK_BASE = ROOT / "tools/gtk-base.css"

W, H = 300, 200          # virtual window the frame pieces are cut from
STATES = ("active", "inactive")


# ======================================================================== themes
CLASSIC_PALETTE = {
    "face": "#d4d0c8", "face_hover": "#e4e0d8", "light": "#ffffff", "shadow": "#808080",
    "dark": "#404040", "base": "#ffffff", "text": "#000000", "disabled": "#808080",
    "sel_bg": "#0a246a", "sel_fg": "#ffffff", "title_inactive": "#808080",
    "tooltip_bg": "#ffffe1", "taskbar_bg": "#d4d0c8", "taskbar_fg": "#000000",
    "taskbar_border": "#ffffff",
}

THEMES = [
    {
        "name": "TiteClassic", "label": "TiteOS Classic",
        "description": "ReactOS / Windows 2000 style: silver bevels, navy-to-blue captions.",
        "frame": "bevel", "B": 4, "top_gap": 4, "cap_h": 18, "after": 1, "radius": 0,
        "caption": "h",
        "cap": {"active": ["#0a246a", "#a6caf0"], "inactive": ["#808080", "#c0c0c0"]},
        "text": {"active": "#ffffff", "inactive": "#d4d0c8"},
        "buttons": "classic", "font": "Tahoma 8", "title_font": "Tahoma Bold 8",
        "palette": CLASSIC_PALETTE, "taskbar_image": "none",
        "desktop": "#3a6ea5", "wallpaper": "rays",
        "wall": {"top": "#4a7fb8", "mid": "#3a6ea5", "bottom": "#1d4677", "text": "#ffffff"},
        "extra_css": "",
    },
    {
        "name": "TiteNinetyFive", "label": "Classic Teal",
        "description": "Windows 95 style: solid navy captions on a teal desktop.",
        "frame": "bevel", "B": 4, "top_gap": 4, "cap_h": 18, "after": 1, "radius": 0,
        "caption": "solid",
        "cap": {"active": ["#000080", "#000080"], "inactive": ["#808080", "#808080"]},
        "text": {"active": "#ffffff", "inactive": "#c0c0c0"},
        "buttons": "classic", "font": "Tahoma 8", "title_font": "Tahoma Bold 8",
        "palette": dict(CLASSIC_PALETTE, face="#c0c0c0", face_hover="#d0d0d0",
                        sel_bg="#000080", taskbar_bg="#c0c0c0"),
        "taskbar_image": "none",
        "desktop": "#008080", "wallpaper": "solid",
        "wall": {"top": "#008080", "mid": "#008080", "bottom": "#008080", "text": "#ffffff"},
        "extra_css": "",
    },
    {
        "name": "TiteHighContrast", "label": "High Contrast Black",
        "description": "Large-contrast colours for low vision: white on black.",
        "frame": "bevel", "B": 4, "top_gap": 4, "cap_h": 18, "after": 1, "radius": 0,
        "caption": "solid",
        "cap": {"active": ["#800080", "#800080"], "inactive": ["#008000", "#008000"]},
        "text": {"active": "#ffffff", "inactive": "#ffffff"},
        "buttons": "classic", "font": "Tahoma 9", "title_font": "Tahoma Bold 9",
        "palette": {
            "face": "#000000", "face_hover": "#1c1c1c", "light": "#ffffff", "shadow": "#808080",
            "dark": "#ffffff", "base": "#000000", "text": "#ffffff", "disabled": "#00ff00",
            "sel_bg": "#800080", "sel_fg": "#ffffff", "title_inactive": "#008000",
            "tooltip_bg": "#000000", "taskbar_bg": "#000000", "taskbar_fg": "#ffffff",
            "taskbar_border": "#ffffff",
        },
        "button_ink": {"active": "#ffffff", "inactive": "#ffffff"},
        "taskbar_image": "none",
        "desktop": "#000000", "wallpaper": "solid",
        "wall": {"top": "#000000", "mid": "#000000", "bottom": "#000000", "text": "#ffffff"},
        "extra_css": """
/* high contrast: visible focus and borders everywhere */
* { outline-color: #ffff00; outline-width: 2px; }
entry, textview, treeview.view { border-color: #ffffff; }
tooltip, tooltip.background { border: 2px solid #ffffff; }
""",
    },
    {
        "name": "TiteBlue", "label": "Blue (XP style)",
        "description": "Windows XP style: rounded glossy blue captions and a green Start button.",
        "frame": "solid", "B": 4, "top_gap": 0, "cap_h": 29, "after": 0, "radius": 8,
        "caption": "v",
        "cap": {"active": [(0, "#5e9bf5"), (0.08, "#3a7ef0"), (0.45, "#2564dc"),
                           (0.85, "#1d55c9"), (1, "#1a4bb3")],
                "inactive": [(0, "#b3c7f2"), (0.5, "#93acea"), (1, "#7d97d8")]},
        "border": {"active": "#1f5bd2", "inactive": "#8aa2e0"},
        "outline": {"active": "#0a2f8f", "inactive": "#6a83c6"},
        "text": {"active": "#ffffff", "inactive": "#dbe5fb"},
        "buttons": "glossy", "font": "DejaVu Sans 9", "title_font": "DejaVu Sans Bold 10",
        "palette": {
            "face": "#ece9d8", "face_hover": "#f7f5ec", "light": "#ffffff", "shadow": "#aca899",
            "dark": "#716f64", "base": "#ffffff", "text": "#000000", "disabled": "#aca899",
            "sel_bg": "#316ac5", "sel_fg": "#ffffff", "title_inactive": "#7d97d8",
            "tooltip_bg": "#ffffe1", "taskbar_bg": "#245edb", "taskbar_fg": "#ffffff",
            "taskbar_border": "#3f8cf3",
        },
        "taskbar_image": "linear-gradient(to bottom, #3c81f3 0%, #245edb 12%, #1f53c4 88%, #1941a5 100%)",
        "desktop": "#3a6ea5", "wallpaper": "sky",
        "wall": {"top": "#2f6fd6", "mid": "#6aa7ec", "bottom": "#cfe6fb", "text": "#ffffff"},
        "extra_css": """
/* rounded, soft controls */
button, combobox button {
  border: 1px solid #003c74; border-radius: 3px; box-shadow: none;
  background-image: linear-gradient(to bottom, #ffffff, #ece9d8 85%, #d6d0c4);
  padding: 3px 12px;
}
button:hover { border-color: #e59700; box-shadow: inset 0 0 0 1px #f8b330; }
button:active, button:checked { background-image: linear-gradient(to bottom, #e3e0d0, #f2f0e6); padding: 3px 12px; }
entry { border: 1px solid #7f9db9; box-shadow: none; border-radius: 0; }
check, radio { border: 1px solid #1c5180; box-shadow: none; background-image: linear-gradient(to bottom right, #dcdbd5, #ffffff); }
notebook > header > tabs > tab { border-radius: 3px 3px 0 0; border-color: #919b9c; }
notebook > header > tabs > tab:checked { border-top: 2px solid #e68b2c; }
menu, .menu, .context-menu { border: 1px solid #aca899; }
scrollbar slider { border: 1px solid #ffffff; border-radius: 3px; box-shadow: none;
  background-image: linear-gradient(to right, #c8d6fb, #b6c9f6); }
/* taskbar */
.xfce4-panel { border-top: 1px solid #3f8cf3; }
.xfce4-panel button { border-radius: 3px; border: 1px solid transparent; color: #ffffff;
  background-image: none; box-shadow: none; }
.xfce4-panel button:checked, .xfce4-panel button:hover { background-image: none; background-color: rgba(255,255,255,0.18); border-color: rgba(0,0,40,0.4); }
#whiskermenu-button {
  border-radius: 0 12px 12px 0; border: 1px solid #2b7a2b; box-shadow: none;
  background-image: linear-gradient(to bottom, #5fbf5f 0%, #3a9a3a 15%, #2e8b2e 85%, #237523 100%);
  color: #ffffff; font-style: italic; font-weight: bold; padding: 1px 18px 1px 8px;
}
#whiskermenu-button:hover, #whiskermenu-button:checked {
  background-image: linear-gradient(to bottom, #72cf72, #3fa83f 50%, #2b8a2b); }
#clock-button, .xfce4-panel #systray {
  border: none; border-left: 1px solid #0f3fa6; box-shadow: inset 1px 0 #3c8bf2;
  background-image: linear-gradient(to bottom, #12a3f2, #0d8edd 50%, #0b78c4); color: #ffffff;
}
""",
    },
    {
        "name": "TiteFlat", "label": "Flat (10/11 style)",
        "description": "Windows 10/11 style: flat white captions, a dark taskbar, accent blue.",
        "frame": "solid", "B": 1, "top_gap": 0, "cap_h": 31, "after": 0, "radius": 0,
        "caption": "solid",
        "cap": {"active": ["#ffffff", "#ffffff"], "inactive": ["#ffffff", "#ffffff"]},
        "border": {"active": "#5a8fd8", "inactive": "#aaaaaa"},
        "outline": {"active": "#5a8fd8", "inactive": "#aaaaaa"},
        "text": {"active": "#000000", "inactive": "#999999"},
        "buttons": "flat", "font": "DejaVu Sans 9", "title_font": "DejaVu Sans 9",
        "palette": {
            "face": "#f3f3f3", "face_hover": "#e8e8e8", "light": "#ffffff", "shadow": "#cccccc",
            "dark": "#8a8a8a", "base": "#ffffff", "text": "#1a1a1a", "disabled": "#a0a0a0",
            "sel_bg": "#0067c0", "sel_fg": "#ffffff", "title_inactive": "#ffffff",
            "tooltip_bg": "#f9f9f9", "taskbar_bg": "#202020", "taskbar_fg": "#ffffff",
            "taskbar_border": "#202020",
        },
        "taskbar_image": "none",
        "desktop": "#0b3a6e", "wallpaper": "bloom",
        "wall": {"top": "#0a2347", "mid": "#0d4f9c", "bottom": "#071a36", "text": "#ffffff"},
        "extra_css": """
/* flat controls with rounded corners and an accent colour */
button, combobox button, spinbutton button {
  border: 1px solid #d0d0d0; border-bottom-color: #b8b8b8; border-radius: 4px;
  box-shadow: none; background-color: #fdfdfd; padding: 4px 12px;
}
button:hover { background-color: #f5f5f5; }
button:active, button:checked { background-color: #e6e6e6; border-color: #d0d0d0; padding: 4px 12px; }
button.default, button.suggested-action { background-color: #0067c0; color: #ffffff; border-color: #0059a8; box-shadow: none; }
entry, spinbutton:not(.vertical) { border: 1px solid #d0d0d0; border-bottom: 2px solid #8a8a8a;
  border-radius: 4px; box-shadow: none; padding: 4px 6px; }
entry:focus { border-bottom-color: #0067c0; }
check, radio { border: 1px solid #8a8a8a; border-radius: 3px; box-shadow: none; }
check:checked, radio:checked { background-color: #0067c0; border-color: #0067c0; color: #ffffff; }
radio { border-radius: 50%; }
scrollbar { background-color: transparent; }
scrollbar slider { border: none; border-radius: 6px; box-shadow: none; background-color: #b8b8b8; min-width: 6px; min-height: 6px; }
scrollbar button { border: none; box-shadow: none; background-color: transparent; }
notebook > header > tabs > tab { border: none; border-radius: 0; box-shadow: none; background-color: transparent; }
notebook > header > tabs > tab:checked { border-bottom: 2px solid #0067c0; margin-bottom: 0; }
notebook > stack:not(:only-child) { border: 1px solid #e0e0e0; }
menu, .menu, .context-menu, popover.menu { border: 1px solid #d0d0d0; border-radius: 6px; padding: 4px; }
menu menuitem:hover, .menu menuitem:hover { background-color: #e8e8e8; color: #1a1a1a; border-radius: 4px; }
headerbar, .titlebar { background-color: #ffffff; color: #000000; }
headerbar:backdrop { background-color: #ffffff; color: #999999; }
/* dark taskbar */
.xfce4-panel { border-top: none; }
.xfce4-panel button { border: none; border-radius: 4px; box-shadow: none; background-color: transparent; color: #ffffff; }
.xfce4-panel button:hover { background-color: rgba(255,255,255,0.10); }
.xfce4-panel button:checked { background-color: rgba(255,255,255,0.16); box-shadow: inset 0 -2px #60cdff; }
#whiskermenu-button { border: none; box-shadow: none; background-color: transparent; color: #ffffff; font-weight: normal; }
#whiskermenu-button:hover, #whiskermenu-button:checked { background-color: rgba(255,255,255,0.12); box-shadow: none; }
#clock-button, .xfce4-panel #systray { border: none; box-shadow: none; color: #ffffff; }
#whiskermenu-window { border: 1px solid #3a3a3a; border-radius: 8px; }
""",
    },
]


# ======================================================================== helpers
def hex2rgb(c):
    return [int(c[i:i + 2], 16) for i in (1, 3, 5)]


def lerp(c0, c1, t):
    a, b = hex2rgb(c0), hex2rgb(c1)
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def stops_at(stops, t):
    """Colour at t (0..1) of a list of (offset, colour) stops."""
    for (o0, c0), (o1, c1) in zip(stops, stops[1:]):
        if t <= o1:
            return lerp(c0, c1, 0 if o1 == o0 else (t - o0) / (o1 - o0))
    return stops[-1][1]


def write_xpm(path, pixels):
    """pixels: rows of '#rrggbb' strings or None (transparent)."""
    h, w = len(pixels), len(pixels[0])
    colors = sorted({c for row in pixels for c in row if c}) + ([None] if any(None in r for r in pixels) else [])
    alphabet = ".#+@$%&*=-;:>,<1234567890abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if len(colors) <= len(alphabet):
        cpp, keys = 1, list(alphabet)
    else:
        cpp, keys = 2, [a + b for a in alphabet for b in alphabet]
    cmap = {c: keys[i] for i, c in enumerate(colors)}
    name = path.stem.replace("-", "_")
    lines = [f'"{w} {h} {len(colors)} {cpp}",']
    lines += [f'"{cmap[c]} c {c if c else "None"}",' for c in colors]
    lines += ['"' + "".join(cmap[c] for c in row) + '",' for row in pixels]
    lines[-1] = lines[-1].rstrip(",")
    path.write_text("/* XPM */\nstatic char * " + name + "[] = {\n" + "\n".join(lines) + "\n};\n")


# ======================================================================== frames
class Frame:
    def __init__(self, t):
        self.t = t
        self.B, self.r = t["B"], t["radius"]
        self.y0 = t["top_gap"]
        self.y1 = t["top_gap"] + t["cap_h"]
        self.T = self.y1 + t["after"]
        p = t["palette"]
        self.face, self.light, self.shadow, self.dark = p["face"], p["light"], p["shadow"], p["dark"]

    def cap_color(self, state, y, end=False):
        t = self.t
        if t["caption"] == "v":
            return stops_at(t["cap"][state], (y - self.y0) / max(1, t["cap_h"] - 1))
        return t["cap"][state][1 if end else 0]

    def corner_cut(self, x, y, w):
        """Pixel outside the rounded top corners? Returns None, 'out' or 'edge'."""
        r = self.r
        if not r or y >= r:
            return None
        for cx in (r, w - r):
            if (x < r and cx == r) or (x >= w - r and cx == w - r):
                dx = (x + 0.5) - cx
                dy = (y + 0.5) - r
                d = math.hypot(dx, dy)
                if d > r:
                    return "out"
                if d > r - 1.2:
                    return "edge"
        return None

    def pixel(self, x, y, state, w=W, h=H):
        t, B = self.t, self.B
        if t["frame"] == "bevel":
            if x == w - 1 or y == h - 1:
                return self.dark
            if x == 0 or y == 0:
                return self.face
            if x == w - 2 or y == h - 2:
                return self.shadow
            if x == 1 or y == 1:
                return self.light
            if x < B or x >= w - B or y < self.y0 or y >= h - B:
                return self.face
            if self.y0 <= y < self.y1:
                return self.cap_color(state, y)
            return self.face
        # solid frame (XP and flat styles): caption spans the whole top
        cut = self.corner_cut(x, y, w)
        if cut == "out":
            return None
        if cut == "edge" or x == 0 or x == w - 1 or y == h - 1 or (y == 0 and not self.r):
            return t["outline"][state]
        if y < self.y1:
            return self.cap_color(state, y)
        if x < B or x >= w - B or y >= h - B:
            return t["border"][state]
        return t["palette"]["face"]

    def piece(self, x0, y0, pw, ph, state):
        return [[self.pixel(x, y, state) for x in range(x0, x0 + pw)] for y in range(y0, y0 + ph)]

    def recolor_band(self, img, state):
        """For horizontal-gradient captions: the band in the gradient's end colour."""
        for y in range(self.y0, self.y1):
            img[y] = [self.cap_color(state, y, end=True) if c else c for c in img[y]]
        return img

    def gradient_piece(self, state, width=220):
        img = self.piece(10, 0, width, self.T, state)
        c0, c1 = self.t["cap"][state]
        for y in range(self.y0, self.y1):
            img[y] = [lerp(c0, c1, x / (width - 1)) for x in range(width)]
        return img


# ======================================================================== buttons
CLASSIC_GLYPHS = {
    "close": ["........", "11....11", ".11..11.", "..1111..", "...11...", "..1111..", ".11..11.", "11....11"],
    "maximize": ["111111111", "111111111", "1.......1", "1.......1", "1.......1", "1.......1", "1.......1", "111111111"],
    "maximize-toggled": ["..111111", "..111111", "..1....1", "111111.1", "111111.1", "1....111", "1....1..", "111111.."],
    "hide": ["......", "......", "......", "......", "......", "......", "111111", "111111"],
}
GLOSSY_GLYPHS = {
    "close": ["11.....11", "111...111", ".111.111.", "..11111..", "...111...", "..11111..", ".111.111.", "111...111", "11.....11"],
    "maximize": ["111111111", "111111111", "111111111", "1.......1", "1.......1", "1.......1", "1.......1", "1.......1", "111111111"],
    "maximize-toggled": ["...111111", "...111111", "...1....1", "1111111.1", "1111111.1", "1.....111", "1.....1..", "1.....1..", "1111111.."],
    "hide": [".........", ".........", ".........", ".........", ".........", ".........", "111111...", "111111...", "........."],
}
FLAT_GLYPHS = {
    "close": ["1........1", ".1......1.", "..1....1..", "...1..1...", "....11....", "....11....", "...1..1...", "..1....1..", ".1......1.", "1........1"],
    "maximize": ["1111111111", "1........1", "1........1", "1........1", "1........1", "1........1", "1........1", "1........1", "1........1", "1111111111"],
    "maximize-toggled": ["..11111111", "..1......1", "11111111.1", "1......1.1", "1......1.1", "1......1.1", "1......1.1", "1......111", "1......1..", "11111111.."],
    "hide": ["..........", "..........", "..........", "..........", "1111111111", "..........", "..........", "..........", "..........", ".........."],
}


def stamp(img, glyph, ox, oy, ink):
    for y, row in enumerate(glyph):
        for x, ch in enumerate(row):
            if ch == "1" and 0 <= oy + y < len(img) and 0 <= ox + x < len(img[0]):
                img[oy + y][ox + x] = ink


def button(fr, kind, state, mode):
    t = fr.t
    style = t["buttons"]
    pw = {"classic": 18, "glossy": 24, "flat": 46}[style]
    img = fr.piece(10, 0, pw, fr.T, state)
    if t["caption"] == "h":
        fr.recolor_band(img, state)    # buttons sit where the gradient ends
    if kind == "menu":
        if style == "flat":
            return [row[:30] for row in img]
        return img                     # xfwm4 draws the application icon here
    pressed, hover = mode == "pressed", mode == "prelight"
    if style == "classic":
        bw, bh = 16, 14
        bx, by = 0, fr.y0 + (t["cap_h"] - bh) // 2
        tl0, tl1, br0, br1 = ((fr.dark, fr.shadow, fr.light, fr.face) if pressed
                              else (fr.face, fr.light, fr.dark, fr.shadow))
        fill = t["palette"]["face_hover"] if hover else fr.face
        for y in range(bh):
            for x in range(bw):
                if x == bw - 1 or y == bh - 1:
                    c = br0
                elif x == 0 or y == 0:
                    c = tl0
                elif x == bw - 2 or y == bh - 2:
                    c = br1
                elif x == 1 or y == 1:
                    c = tl1
                else:
                    c = fill
                img[by + y][bx + x] = c
        ink = t.get("button_ink", {"active": "#000000", "inactive": "#808080"})[state]
        g = CLASSIC_GLYPHS[kind]
        stamp(img, g, bx + (bw - len(g[0])) // 2 + pressed, by + (bh - len(g)) // 2 + pressed, ink)
    elif style == "glossy":
        bs = 21
        bx, by = 0, (fr.T - bs) // 2
        red = kind == "close"
        if state == "inactive":
            top, bot = ("#d9a69a", "#c98a7c") if red else ("#c4d3f5", "#9fb5ea")
        elif pressed:
            top, bot = ("#b8391c", "#d9603f") if red else ("#1c4fb8", "#3d72dd")
        elif hover:
            top, bot = ("#f59a7c", "#dc5432") if red else ("#86b4ff", "#3a7cf0")
        else:
            top, bot = ("#e8805e", "#c63e1c") if red else ("#6ba3fa", "#2462dd")
        for y in range(bs):
            for x in range(bs):
                # rounded square, 3px radius
                cx = min(x, bs - 1 - x)
                cy = min(y, bs - 1 - y)
                if cx + cy < 2:
                    continue
                edge = x in (0, bs - 1) or y in (0, bs - 1) or cx + cy == 2
                img[by + y][bx + x] = "#ffffff" if edge else lerp(top, bot, y / (bs - 1))
        g = GLOSSY_GLYPHS[kind]
        stamp(img, g, bx + (bs - len(g[0])) // 2, by + (bs - len(g)) // 2,
              "#ffffff" if state == "active" else "#eef2fb")
    else:  # flat
        red = kind == "close"
        if hover or pressed:
            bg = ("#c42b1c" if pressed else "#e81123") if red else ("#cccccc" if pressed else "#e5e5e5")
            for y in range(fr.T):
                for x in range(pw):
                    img[y][x] = bg
            ink = "#ffffff" if red else "#000000"
        else:
            ink = "#000000" if state == "active" else "#999999"
        g = FLAT_GLYPHS[kind]
        stamp(img, g, (pw - len(g[0])) // 2, (fr.T - len(g)) // 2, ink)
    return img


# ======================================================================== xfwm4
def gen_xfwm(t, out):
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.xpm"):
        old.unlink()
    fr = Frame(t)
    B, T = fr.B, fr.T
    cw = max(B, fr.r, 1)          # corner piece width
    for st in STATES:
        write_xpm(out / f"top-left-{st}.xpm", fr.piece(0, 0, cw, T, st))
        write_xpm(out / f"top-right-{st}.xpm", fr.piece(W - cw, 0, cw, T, st))
        # xfwm4 4.20 caption layout: title-1 | title-2 | title-3 (under the text)
        # | title-4 (own width, right before the buttons) | title-5 (behind buttons)
        for i in (1, 2, 3):
            write_xpm(out / f"title-{i}-{st}.xpm", fr.piece(10, 0, 1, T, st))
        if t["caption"] == "h":
            write_xpm(out / f"title-4-{st}.xpm", fr.gradient_piece(st))
            write_xpm(out / f"title-5-{st}.xpm", fr.recolor_band(fr.piece(10, 0, 1, T, st), st))
        else:
            write_xpm(out / f"title-4-{st}.xpm", fr.piece(10, 0, 1, T, st))
            write_xpm(out / f"title-5-{st}.xpm", fr.piece(10, 0, 1, T, st))
        write_xpm(out / f"left-{st}.xpm", fr.piece(0, 50, B, 1, st))
        write_xpm(out / f"right-{st}.xpm", fr.piece(W - B, 50, B, 1, st))
        bh = max(B, 1)
        write_xpm(out / f"bottom-left-{st}.xpm", fr.piece(0, H - bh, 16, bh, st))
        write_xpm(out / f"bottom-right-{st}.xpm", fr.piece(W - 16, H - bh, 16, bh, st))
        write_xpm(out / f"bottom-{st}.xpm", fr.piece(50, H - bh, 1, bh, st))
        for kind in ("close", "maximize", "maximize-toggled", "hide", "menu"):
            write_xpm(out / f"{kind}-{st}.xpm", button(fr, kind, st, "normal"))
            if st == "active":
                write_xpm(out / f"{kind}-prelight.xpm", button(fr, kind, st, "prelight"))
                write_xpm(out / f"{kind}-pressed.xpm", button(fr, kind, st, "pressed"))
    style = t["buttons"]
    voff = {"classic": 1, "glossy": 0, "flat": 0}[style]
    (out / "themerc").write_text(f"""\
# {t['name']} xfwm4 theme (generated by tools/gen_theme.py)
active_text_color={t['text']['active']}
inactive_text_color={t['text']['inactive']}
button_offset={2 if style == 'classic' else (4 if style == 'glossy' else 0)}
button_spacing={0 if style != 'glossy' else 1}
full_width_title=true
maximized_offset={B}
show_app_icon=true
title_alignment=left
title_horizontal_offset={4 if style != 'flat' else 2}
title_shadow_active={'true' if style == 'glossy' else 'false'}
title_shadow_inactive=false
active_text_shadow_color=#0a1e5a
title_vertical_offset_active={voff}
title_vertical_offset_inactive={voff}
""")


# ======================================================================== GTK
def gen_gtk(t, out):
    p = dict(t["palette"])
    palette = "\n".join(f"@define-color {k} {v};" for k, v in p.items())
    css = GTK_BASE.read_text().replace("/*@PALETTE@*/", palette).replace("@NAME@", t["name"])
    css = css.replace("@taskbar_image", t["taskbar_image"])
    css += "\n/* ---- theme-specific ---- */" + t["extra_css"]
    (out / "gtk-3.0").mkdir(parents=True, exist_ok=True)
    (out / "gtk-3.0/gtk.css").write_text(css)
    (out / "gtk-2.0").mkdir(parents=True, exist_ok=True)
    (out / "gtk-2.0/gtkrc").write_text(f"""\
# {t['name']} GTK2 colours (generated by tools/gen_theme.py)
gtk-color-scheme = "bg_color:{p['face']}\\nfg_color:{p['text']}\\nbase_color:{p['base']}\\ntext_color:{p['text']}\\nselected_bg_color:{p['sel_bg']}\\nselected_fg_color:{p['sel_fg']}\\ntooltip_bg_color:{p['tooltip_bg']}\\ntooltip_fg_color:{p['text']}"

style "titeos" {{
  xthickness = 2
  ythickness = 2
  bg[NORMAL]      = @bg_color
  bg[PRELIGHT]    = "{p['face_hover']}"
  bg[SELECTED]    = @selected_bg_color
  bg[INSENSITIVE] = @bg_color
  fg[NORMAL]      = @fg_color
  fg[PRELIGHT]    = @fg_color
  fg[SELECTED]    = @selected_fg_color
  fg[INSENSITIVE] = "{p['disabled']}"
  base[NORMAL]    = @base_color
  base[SELECTED]  = @selected_bg_color
  base[ACTIVE]    = @selected_bg_color
  text[NORMAL]    = @text_color
  text[SELECTED]  = @selected_fg_color
  text[ACTIVE]    = @selected_fg_color
}}
class "GtkWidget" style "titeos"
""")
    (out / "index.theme").write_text(f"""\
[Desktop Entry]
Type=X-GNOME-Metatheme
Name={t['label']}
Comment={t['description']}
Encoding=UTF-8

[X-GNOME-Metatheme]
GtkTheme={t['name']}
MetacityTheme={t['name']}
IconTheme=Chicago95
CursorTheme=default
ButtonLayout=menu:minimize,maximize,close
""")


# ======================================================================== Wine colours
def rgb(c):
    return " ".join(str(v) for v in hex2rgb(c))


def gen_wine_colors(t, out):
    """Windows system colours, so Windows programs match the theme."""
    p = t["palette"]
    fr = Frame(t)
    a0, a1 = fr.cap_color("active", fr.y0), fr.cap_color("active", fr.y1 - 1, end=True)
    i0, i1 = fr.cap_color("inactive", fr.y0), fr.cap_color("inactive", fr.y1 - 1, end=True)
    colors = {
        "ActiveBorder": p["face"], "ActiveTitle": a0, "GradientActiveTitle": a1,
        "InactiveBorder": p["face"], "InactiveTitle": i0, "GradientInactiveTitle": i1,
        "TitleText": t["text"]["active"], "InactiveTitleText": t["text"]["inactive"],
        "AppWorkSpace": p["shadow"], "Background": t["desktop"],
        "ButtonAlternateFace": p["face_hover"], "ButtonDkShadow": p["dark"],
        "ButtonFace": p["face"], "ButtonHilight": p["light"], "ButtonLight": p["face"],
        "ButtonShadow": p["shadow"], "ButtonText": p["text"], "GrayText": p["disabled"],
        "Hilight": p["sel_bg"], "HilightText": p["sel_fg"], "HotTrackingColor": p["sel_bg"],
        "InfoText": p["text"], "InfoWindow": p["tooltip_bg"], "Menu": p["face"],
        "MenuBar": p["face"], "MenuHilight": p["sel_bg"], "MenuText": p["text"],
        "Scrollbar": p["face_hover"], "Window": p["base"], "WindowFrame": p["dark"],
        "WindowText": p["text"],
    }
    lines = ["Windows Registry Editor Version 5.00", "", "[HKEY_CURRENT_USER\\Control Panel\\Colors]"]
    lines += [f'"{k}"="{rgb(v)}"' for k, v in colors.items()]
    (out / "wine-colors.reg").write_text("\r\n".join(lines) + "\r\n")


# ======================================================================== SVG art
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
LOGO_BODY = "\n".join("    " + l for l in LOGO.splitlines()[1:-1])


def wallpaper(t):
    w = t["wall"]
    style = t["wallpaper"]
    art = ""
    if style == "rays":
        art = """
  <g fill="url(#ray)">
    <polygon points="960,420 -200,0 300,0"/><polygon points="960,420 700,0 1220,0"/>
    <polygon points="960,420 1620,0 2120,0"/><polygon points="960,420 2120,700 2120,1080"/>
    <polygon points="960,420 -200,700 -200,1080"/>
  </g>"""
    elif style == "sky":
        art = """
  <g fill="#ffffff">
    <ellipse cx="380" cy="300" rx="260" ry="46" opacity="0.55"/><ellipse cx="520" cy="270" rx="150" ry="44" opacity="0.6"/>
    <ellipse cx="1500" cy="190" rx="300" ry="40" opacity="0.45"/><ellipse cx="1380" cy="165" rx="140" ry="38" opacity="0.5"/>
    <ellipse cx="1180" cy="760" rx="420" ry="60" opacity="0.35"/><ellipse cx="300" cy="840" rx="380" ry="54" opacity="0.3"/>
  </g>"""
    elif style == "bloom":
        art = """
  <g fill="none" stroke-linecap="round">
    <path d="M -100 900 C 500 500, 1100 500, 2020 140" stroke="#3d8bff" stroke-width="140" opacity="0.18"/>
    <path d="M -100 980 C 600 620, 1200 600, 2020 300" stroke="#60cdff" stroke-width="80" opacity="0.22"/>
    <path d="M -100 1060 C 700 760, 1300 700, 2020 460" stroke="#a4e3ff" stroke-width="30" opacity="0.3"/>
  </g>"""
    show_logo = style != "solid" or t["name"] == "TiteNinetyFive"
    logo = f"""
  <g transform="translate(872 300) scale(2.75)">
{LOGO_BODY}
  </g>
  <text x="960" y="530" font-family="Tahoma, DejaVu Sans, sans-serif" font-size="58"
        font-weight="bold" fill="{w['text']}" text-anchor="middle">TiteOS</text>""" if show_logo else ""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <!-- TiteOS wallpaper for the {t['label']} theme. Original artwork. -->
  <defs>
    <linearGradient id="desk" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="{w['top']}"/>
      <stop offset="0.55" stop-color="{w['mid']}"/>
      <stop offset="1" stop-color="{w['bottom']}"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.5" cy="0.42" r="0.55">
      <stop offset="0" stop-color="#ffffff" stop-opacity="{0 if style == 'solid' else 0.14}"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="ray" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="0.5" stop-color="#ffffff" stop-opacity="0.06"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect width="1920" height="1080" fill="url(#desk)"/>
  <rect width="1920" height="1080" fill="url(#glow)"/>{art}{logo}
</svg>
"""


def preview(t):
    """A small picture of the theme for the theme switcher."""
    fr = Frame(t)
    p = t["palette"]
    w = t["wall"]
    if t["caption"] == "v":
        stops = "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in t["cap"]["active"])
        cap = f'<linearGradient id="cap" x1="0" y1="0" x2="0" y2="1">{stops}</linearGradient>'
    else:
        c0, c1 = t["cap"]["active"]
        cap = f'<linearGradient id="cap" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{c0}"/><stop offset="1" stop-color="{c1}"/></linearGradient>'
    tb = p["taskbar_bg"]
    r = min(fr.r, 6)
    capb = {"classic": p["face"], "glossy": "#3a7cf0", "flat": "#ffffff"}[t["buttons"]]
    close = {"classic": p["face"], "glossy": "#d9532e", "flat": "#ffffff"}[t["buttons"]]
    ink = "#ffffff" if t["buttons"] == "glossy" else t.get("button_ink", {"active": "#000000"})["active"]
    start = {"TiteBlue": ("#3a9a3a", "#ffffff"), "TiteFlat": ("#202020", "#ffffff")}.get(
        t["name"], (p["taskbar_bg"], p["taskbar_fg"]))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 160" width="240" height="160">
  <defs>
    <linearGradient id="d" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{w['top']}"/><stop offset="1" stop-color="{w['bottom']}"/></linearGradient>
    {cap}
  </defs>
  <rect width="240" height="160" fill="url(#d)"/>
  <rect x="30" y="18" width="180" height="112" rx="{r}" fill="{t.get('border', {}).get('active', p['face'])}" stroke="{t.get('outline', {}).get('active', p['dark'])}"/>
  <rect x="32" y="20" width="176" height="17" rx="{r}" fill="url(#cap)"/>
  <text x="38" y="32" font-family="Tahoma, DejaVu Sans, sans-serif" font-size="9" font-weight="bold" fill="{t['text']['active']}">My Computer</text>
  <rect x="166" y="23" width="11" height="11" rx="{2 if t['buttons'] == 'glossy' else 0}" fill="{capb}" stroke="{ink if t['buttons'] != 'flat' else 'none'}" stroke-width="0.6"/>
  <rect x="179" y="23" width="11" height="11" rx="{2 if t['buttons'] == 'glossy' else 0}" fill="{capb}" stroke="{ink if t['buttons'] != 'flat' else 'none'}" stroke-width="0.6"/>
  <rect x="193" y="23" width="11" height="11" rx="{2 if t['buttons'] == 'glossy' else 0}" fill="{close}" stroke="{ink if t['buttons'] != 'flat' else 'none'}" stroke-width="0.6"/>
  <path d="M195.5 25.5 L201.5 31.5 M201.5 25.5 L195.5 31.5" stroke="{ink}" stroke-width="1.4"/>
  <rect x="{30 + fr.B}" y="38" width="{180 - 2 * fr.B}" height="{90 - fr.B}" fill="{p['face']}"/>
  <rect x="44" y="50" width="152" height="16" fill="{p['base']}" stroke="{p['shadow']}"/>
  <rect x="44" y="72" width="60" height="9" fill="{p['sel_bg']}"/>
  <rect x="140" y="104" width="56" height="18" rx="{3 if t['buttons'] != 'classic' else 0}" fill="{p['face_hover']}" stroke="{p['dark']}" stroke-width="0.8"/>
  <text x="160" y="116" font-family="Tahoma, DejaVu Sans, sans-serif" font-size="8" fill="{p['text']}">OK</text>
  <rect x="0" y="144" width="240" height="16" fill="{tb}"/>
  <rect x="2" y="146" width="38" height="12" rx="{6 if t['name'] == 'TiteBlue' else 0}" fill="{start[0]}"/>
  <text x="8" y="155" font-family="Tahoma, DejaVu Sans, sans-serif" font-size="8" font-weight="bold" fill="{start[1]}">Start</text>
</svg>
"""


# ======================================================================== main
def main():
    index = []
    for t in THEMES:
        out = THEMES_DIR / t["name"]
        gen_xfwm(t, out / "xfwm4")
        gen_gtk(t, out)
        art = out / "titeos"
        art.mkdir(parents=True, exist_ok=True)
        (art / "wallpaper.svg").write_text(wallpaper(t))
        (art / "preview.svg").write_text(preview(t))
        gen_wine_colors(t, art)
        index.append({
            "name": t["name"], "label": t["label"], "description": t["description"],
            "font": t["font"], "title_font": t["title_font"],
            "wallpaper": f"/usr/share/themes/{t['name']}/titeos/wallpaper.svg",
            "preview": f"/usr/share/themes/{t['name']}/titeos/preview.svg",
            "wine_colors": f"/usr/share/themes/{t['name']}/titeos/wine-colors.reg",
            "desktop": t["desktop"],
        })
    idx = CHROOT / "usr/share/titeos/themes.json"
    idx.parent.mkdir(parents=True, exist_ok=True)
    idx.write_text(json.dumps(index, indent=2) + "\n")
    icon = CHROOT / "usr/share/icons/hicolor/scalable/apps/titeos-start.svg"
    icon.parent.mkdir(parents=True, exist_ok=True)
    icon.write_text(LOGO)
    # the default wallpaper is the Classic theme's
    wp = CHROOT / "usr/share/backgrounds/titeos/titeos-default.svg"
    wp.parent.mkdir(parents=True, exist_ok=True)
    wp.write_text(wallpaper(THEMES[0]))
    print(f"{len(THEMES)} themes written to {THEMES_DIR}")


if __name__ == "__main__":
    main()
