#!/usr/bin/python3
"""Every theme's xfwm4 XPM images: header, colour table and pixel rows agree."""
import re
import sys
from pathlib import Path

bad = 0
for f in sorted(Path("/usr/share/themes").glob("Tite*/xfwm4/*.xpm")):
    strings = re.findall(r'"([^"]*)"', f.read_text())
    w, h, ncol, cpp = map(int, strings[0].split())
    keys = {s[:cpp] for s in strings[1:1 + ncol]}
    rows = strings[1 + ncol:]
    if len(rows) != h or any(len(r) != w * cpp for r in rows) or \
       any(r[i:i + cpp] not in keys for r in rows for i in range(0, len(r), cpp)):
        print("broken:", f)
        bad += 1
names = {"themerc", "close-active.xpm", "title-1-active.xpm", "top-left-active.xpm", "bottom-active.xpm"}
for d in Path("/usr/share/themes").glob("Tite*/xfwm4"):
    missing = names - {p.name for p in d.iterdir()}
    if missing:
        print("missing in", d, missing)
        bad += 1
sys.exit(bad)
