#!/usr/bin/env python3
"""A libadwaita window with one of everything the theme restyles.
Usage: gallery.py [popover|dialog]"""
import sys
import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
from gi.repository import Adw, Gio, GLib, Gtk  # noqa: E402

OPEN = sys.argv[1] if len(sys.argv) > 1 else ""


def button(label, *classes, **props):
    widget = Gtk.Button(label=label, valign=Gtk.Align.CENTER, **props)
    for name in classes:
        widget.add_css_class(name)
    return widget


def row(*children, spacing=8, **props):
    box = Gtk.Box(spacing=spacing, **props)
    for child in children:
        box.append(child)
    return box


def titled(title, *children):
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
    box.append(Gtk.Label(label=title, xalign=0, css_classes=["heading"]))
    for child in children:
        box.append(child)
    return box


def linked(*children):
    box = row(*children, spacing=0)
    box.add_css_class("linked")
    return box


def controls():
    radio = Gtk.CheckButton(label="Default", active=True)
    toggle = Gtk.ToggleButton(label="Toggled", active=True)
    scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
    scale.set_value(60)
    marks = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 100, 1)
    marks.set_value(30)
    for value in (0, 50, 100):
        marks.add_mark(value, Gtk.PositionType.BOTTOM, None)
    menu = Gio.Menu()
    for label in ("Profile", "Billing", "Settings"):
        menu.append(label, "app.noop")
    section = Gio.Menu()
    section.append("Show status bar", "app.check")
    section.append("Log out", "app.disabled")
    menu.append_section(None, section)
    menu_button = Gtk.MenuButton(label="Open menu", menu_model=menu)
    if OPEN == "popover":
        GLib.timeout_add(700, lambda: menu_button.popup())
    stack = Gtk.Stack()
    for name in ("Account", "Password", "Team"):
        stack.add_titled(Gtk.Label(label=""), name, name)
    level = Gtk.LevelBar(value=0.6)
    return titled(
        "Buttons",
        row(button("Primary", "suggested-action"), button("Outline"), button("Ghost", "flat"),
            button("Destructive", "destructive-action")),
        row(toggle, button("Disabled", sensitive=False), Gtk.Button(icon_name="list-add-symbolic"),
            Gtk.Button(icon_name="emblem-ok-symbolic", css_classes=["circular"]), button("Pill", "pill")),
        row(menu_button, Adw.SplitButton(label="Split", menu_model=menu),
            linked(button("One"), button("Two"), button("Three"))),
        Gtk.Label(label="Inputs", xalign=0, css_classes=["heading"]),
        Gtk.Entry(placeholder_text="name@example.com"),
        row(Gtk.SearchEntry(placeholder_text="Search…", hexpand=True), Gtk.SpinButton.new_with_range(0, 99, 1)),
        Gtk.Entry(text="Invalid value", css_classes=["error"]),
        row(Gtk.DropDown.new_from_strings(["Next.js", "Astro", "Remix"]), Gtk.Switch(active=True, valign=Gtk.Align.CENTER),
            Gtk.Switch(valign=Gtk.Align.CENTER), Gtk.Switch(active=True, sensitive=False, valign=Gtk.Align.CENTER)),
        row(Gtk.CheckButton(label="Checked", active=True), Gtk.CheckButton(label="Unchecked"),
            radio, Gtk.CheckButton(label="Compact", group=radio)),
        scale, marks, Gtk.ProgressBar(fraction=0.45), level,
        Gtk.StackSwitcher(stack=stack, halign=Gtk.Align.START), stack,
    )


def lists():
    group = Adw.PreferencesGroup(title="Notifications", description="Choose what you want to hear about.")
    first = Adw.SwitchRow(title="Security emails", subtitle="Sign-ins from new devices", active=True)
    combo = Adw.ComboRow(title="Frequency", model=Gtk.StringList.new(["Daily", "Weekly"]))
    expander = Adw.ExpanderRow(title="Advanced", expanded=True)
    expander.add_row(Adw.ActionRow(title="Nested row"))
    link = Adw.ActionRow(title="Privacy policy", activatable=True)
    link.add_suffix(Gtk.Image(icon_name="go-next-symbolic"))
    for item in (first, combo, Adw.EntryRow(title="Display name", text="shadcn"),
                 Adw.SpinRow.new_with_range(0, 10, 1), expander, link):
        group.add(item)
    card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, css_classes=["card"])
    inner = titled("Create project", Gtk.Label(label="Deploy your new project in one click.", xalign=0, css_classes=["dim-label"]),
                   row(button("Cancel"), button("Deploy", "suggested-action"), halign=Gtk.Align.END))
    for side in ("top", "bottom", "start", "end"):
        getattr(inner, f"set_margin_{side}")(16)
    card.append(inner)
    text = Gtk.TextView(height_request=60, css_classes=["card"], left_margin=10, top_margin=8)
    text.get_buffer().set_text("Selected text in a text view")
    text.get_buffer().select_range(*text.get_buffer().get_bounds())
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
    for child in (group, card, text):
        box.append(child)
    return box


def activate(app):
    for name, enabled in (("noop", True), ("disabled", False)):
        app.add_action(Gio.SimpleAction(name=name, enabled=enabled))
    app.add_action(Gio.SimpleAction.new_stateful("check", None, GLib.Variant("b", True)))

    columns = Gtk.Box(spacing=36, homogeneous=True)
    columns.append(controls())
    columns.append(lists())
    for side in ("top", "bottom", "start", "end"):
        getattr(columns, f"set_margin_{side}")(24)

    pages = Adw.ViewStack()
    page = pages.add_titled(Gtk.ScrolledWindow(child=columns), "a", "Components")
    page.set_icon_name("view-grid-symbolic")
    page = pages.add_titled(Gtk.Label(label=""), "b", "Blocks")
    page.set_icon_name("view-list-symbolic")
    header = Adw.HeaderBar(title_widget=Adw.ViewSwitcher(stack=pages, policy=Adw.ViewSwitcherPolicy.WIDE))
    header.pack_start(Gtk.Button(icon_name="sidebar-show-symbolic"))
    header.pack_start(button("Text"))
    header.pack_end(button("Save", "suggested-action"))

    view = Adw.ToolbarView(content=pages)
    view.add_top_bar(header)
    view.add_top_bar(Adw.Banner(title="A new version is available", button_label="Update", revealed=True))
    sidebar_list = Gtk.ListBox(css_classes=["navigation-sidebar"])
    for name in ("Dashboard", "Projects", "Members", "Settings"):
        sidebar_list.append(Gtk.Label(label=name, xalign=0))
    sidebar = Adw.ToolbarView(content=sidebar_list)
    sidebar.add_top_bar(Adw.HeaderBar(title_widget=Adw.WindowTitle(title="Acme Inc")))
    toasts = Adw.ToastOverlay(child=view)
    toasts.add_toast(Adw.Toast(title="Event has been created", button_label="Undo", timeout=0))
    split = Adw.OverlaySplitView(sidebar=sidebar, content=toasts, max_sidebar_width=200)
    window = Adw.ApplicationWindow(application=app, content=split, default_width=1240, default_height=880)
    window.present()
    if OPEN == "dialog":
        dialog = Adw.AlertDialog(heading="Are you absolutely sure?", body="This action cannot be undone.")
        dialog.add_response("cancel", "Cancel")
        dialog.add_response("delete", "Delete")
        dialog.set_response_appearance("delete", Adw.ResponseAppearance.DESTRUCTIVE)
        GLib.timeout_add(500, lambda: dialog.present(window))


application = Adw.Application(application_id="org.shadcn.GnomeThemeGallery", flags=Gio.ApplicationFlags.NON_UNIQUE)
application.connect("activate", activate)
sys.exit(application.run([]))
