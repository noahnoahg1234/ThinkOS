#!/usr/bin/python3
"""Every theme's wallpaper and preview picture loads."""
import json
import sys

import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf  # noqa: E402

bad = 0
for t in json.load(open("/usr/share/titeos/themes.json")):
    for key in ("wallpaper", "preview"):
        try:
            GdkPixbuf.Pixbuf.new_from_file_at_size(t[key], 64, 64)
        except Exception as e:  # noqa: BLE001
            print(t[key], e)
            bad += 1
sys.exit(bad)
