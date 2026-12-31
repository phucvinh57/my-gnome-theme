#!/usr/bin/env python3
"""Load every generated GTK stylesheet into the real toolkit and fail on any
parser message. Usage: check-css.py {3|4}"""
import glob, os, sys
import gi

major = sys.argv[1]
gi.require_version("Gtk", major + ".0")
from gi.repository import Gio, GLib, Gtk  # noqa: E402

root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "themes")
patterns = {"3": ["*/gtk-3.0/*.css"], "4": ["*/gtk-4.0/*.css", "*/libadwaita/*.css"]}[major]
minor = Gtk.get_minor_version()
failed = checked = 0
if major == "4":
    Gtk.init_check()
for path in sorted(p for pattern in patterns for p in glob.glob(os.path.join(root, pattern))):
    # @media needs GTK 4.20; install.sh only uses this file from there on.
    if path.endswith("gtk-adaptive.css") and minor < 20:
        continue
    messages = []
    provider = Gtk.CssProvider()
    provider.connect("parsing-error", lambda _p, section, error: messages.append(
        f"{section.to_string() if major == '4' else section.get_start_line() + 1}: {error.message}"))
    try:
        provider.load_from_file(Gio.File.new_for_path(path)) if major == "4" else provider.load_from_path(path)
    except GLib.Error as error:
        messages.append(error.message)
    checked += 1
    failed += bool(messages)
    print("FAIL" if messages else "ok  ", os.path.relpath(path, root), *messages[:10], sep="\n     " if messages else " ")
print(f"GTK {major}.{minor}: {checked} files, {failed} with errors")
sys.exit(1 if failed or not checked else 0)
