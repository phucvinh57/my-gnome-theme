# Shadcn GNOME theme

A modern GNOME theme: a top bar of floating islands, panels of violet glass,
large radii, round icons and thick sliders. Light and dark. The look follows
[Smooth](https://github.com/fursonek/smooth), a shell for Windows 11; no code or
artwork is taken from it.

![Light](docs/light.png)
![Dark](docs/dark.png)

It themes:

- **GNOME Shell**: top bar, quick settings, calendar, notifications, menus, dialogs, overview
- **GTK 4 / libadwaita apps**: Files, Settings, Calculator, ...
- **GTK 3 apps**

It is an overlay on GNOME's own Adwaita theme, so anything it does not restyle
looks like stock GNOME rather than broken.

## Install

Needs GNOME 46 or newer. Tested on 46, 48, 49 and 50.

```sh
git clone https://github.com/phucvinh57/my-gnome-theme.git
cd my-gnome-theme
./install.sh
```

Do not use `sudo`: everything goes into your home directory. Restart open apps
afterwards.

The shell part needs GNOME's **User Themes** extension. If it is missing, the
installer themes your apps and tells you how to get the extension; then log out
and in and run `./install.sh` again.

| Option | |
| --- | --- |
| `--light`, `--dark` | also switch GNOME to that mode |
| `--no-follow` | do not install the login helper (see below) |
| `--copy-only` | only copy the theme files, change no settings |
| `--uninstall` | remove everything and restore your previous settings |

To update, `git pull` and run `./install.sh` again.

### Real glass and a dock (optional)

GNOME cannot blur what is behind a menu, nor keep the dash on the desktop, so by
itself the theme draws its glass almost solid. Two extensions add the rest:

- **[Blur my Shell](https://extensions.gnome.org/extension/3193/blur-my-shell/)**
  (version 81 or newer) blurs behind menus. In its preferences, turn off
  *Override background* under Popups, and the theme thins its glass by itself
  wherever there is blur. Turn off its blur for the panel: it would draw one
  strip behind all the islands.
- **[Dash to Dock](https://extensions.gnome.org/extension/307/dash-to-dock/)**
  keeps the dash on the desktop.

The installer does not install or configure either of them.

### What it changes

- Copies `Shadcn-light` and `Shadcn-dark` to `~/.local/share/themes`.
- Sets the GTK theme and the User Themes shell theme, and enables that extension.
- Writes `~/.config/gtk-4.0/gtk.css`, the only way to theme libadwaita apps. If
  you already have one it is kept as `gtk.css.before-shadcn`, and `--uninstall`
  puts it back.
- Adds a small login helper (`~/.config/autostart/shadcn-theme.desktop`) that
  switches between the two themes when you flip GNOME's Dark Style. Without it
  (`--no-follow`), run `./install.sh` again after switching.

### Good to know

- libadwaita apps have no supported theming interface. A future GNOME release
  can change how they look with this theme; `--uninstall` always gets you back.
- GNOME's accent colour setting has no effect while the theme is active.
- The lock and login screens keep GNOME's own look.
- Flatpak apps cannot see the theme until you let them:

  ```sh
  flatpak override --user --filesystem=xdg-config/gtk-4.0:ro --filesystem=xdg-data/themes:ro
  ```

- Snap apps bring their own themes and are not affected.

If the shell ever looks wrong, `./install.sh --uninstall` works from any
terminal, including a text console (Ctrl+Alt+F3), after which log in again.

## Develop

Edit `src/`, then run `./build.sh` (needs `sassc` or Dart `sass`) and commit the
result in `themes/`, so that users need no build tools. The colours are in
`src/tokens-light.scss` and `src/tokens-dark.scss`.

```sh
python3 tests/check-css.py 3   # every stylesheet must load in GTK 3 without errors
python3 tests/check-css.py 4   # the same in GTK 4
python3 tests/gallery.py       # a window with all the restyled widgets
```

## License

MIT
