#!/usr/bin/python3
"""Every theme's GTK 3 stylesheet loads without a parse error."""
import sys
from pathlib import Path

import gi
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk  # noqa: E402

bad = 0
for css in sorted(Path("/usr/share/themes").glob("Tite*/gtk-3.0/gtk.css")):
    errors = []
    prov = Gtk.CssProvider()
    prov.connect("parsing-error", lambda p, sec, err: errors.append(err.message))
    try:
        prov.load_from_path(str(css))
    except GLib.Error as e:
        errors.append(e.message)
    if errors:
        print(css, errors[:3])
        bad += 1
sys.exit(bad)
