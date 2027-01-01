#!/usr/bin/env bash
# Installs the Shadcn GNOME theme for the current user. No root, no build tools.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

usage() {
  cat <<'EOF'
Usage: ./install.sh [options]

Installs the theme for your user and applies it, matching GNOME's current
Light/Dark setting. Run it again at any time to update.

  --light, --dark   also switch GNOME to that mode
  --no-follow       do not install the login helper that re-applies the theme
                    when you flip GNOME's Dark Style switch
  --copy-only       only copy the theme files; change no settings
  --uninstall       remove everything and restore your previous settings
  -h, --help        show this help
EOF
}

mode='' follow=1 action=install
for arg in "$@"; do
  case $arg in
    --light|--dark) mode=${arg#--} ;;
    --no-follow) follow=0 ;;
    --copy-only) action=copy ;;
    --uninstall) action=uninstall ;;
    -h|--help) usage; exit 0 ;;
    *) echo "install.sh: unknown option '$arg'" >&2; usage >&2; exit 2 ;;
  esac
done

die() { printf 'install.sh: %s\n' "$*" >&2; exit 1; }
info() { printf '  %s\n' "$*"; }

[[ -z ${SUDO_USER:-} ]] || die "run this without sudo - it installs into your own home directory"
[[ -f $here/themes/Shadcn-dark/gtk-3.0/gtk.css ]] || die "themes/ is missing - run ./build.sh first"

# shellcheck source=shadcn-theme
source "$here/shadcn-theme"
set -e

app=$data/shadcn-gnome-theme
state=$app/previous-settings
autostart=$config/autostart/shadcn-theme.desktop
gtk4=$config/gtk-4.0/gtk.css
backup=$config/gtk-4.0/gtk.css.before-shadcn

need_gnome() {
  command -v gsettings >/dev/null || die "gsettings not found - is GNOME installed?"
  gsettings writable $interface color-scheme >/dev/null 2>&1 || die "GNOME's settings are missing or too old (GNOME 46 or newer is needed)"
}

stop_follow() {
  local lock=${XDG_RUNTIME_DIR:-/tmp}/shadcn-theme-$UID.pid pid
  [[ -s $lock ]] || return 0
  pid=$(<"$lock")
  # The pid could have been reused: only ever signal our own helper.
  if [[ $pid =~ ^[0-9]+$ ]] && tr '\0' ' ' 2>/dev/null <"/proc/$pid/cmdline" | grep -q 'shadcn-theme follow'; then
    kill "$pid" 2>/dev/null || true
    for _ in 1 2 3 4 5 6 7 8 9 10; do [[ -d /proc/$pid ]] || break; sleep 0.1; done
  fi
}

copy_files() {
  local name
  mkdir -p "$data/themes" "$app"
  for name in Shadcn-light Shadcn-dark; do
    rm -rf -- "$data/themes/$name.new"
    cp -r -- "$here/themes/$name" "$data/themes/$name.new"
    rm -rf -- "${data:?}/themes/$name"
    mv -- "$data/themes/$name.new" "$data/themes/$name"
  done
  install -m 755 "$here/shadcn-theme" "$app/shadcn-theme"
  info "Theme files: $data/themes/Shadcn-{light,dark}"
}

save_settings() {
  # An update must not forget the originals.
  if [[ ! -e $state ]]; then
    {
      echo "gtk-theme=$(gsettings get $interface gtk-theme)"
      echo "shell-theme=$(shell_theme get || true)"
      if gsettings get org.gnome.shell enabled-extensions 2>/dev/null | grep -qF "$user_theme_uuid"; then
        echo "user-theme-enabled=yes"
      fi
    } >"$state"
  fi
  # Light/Dark is the user's own switch: remember it only when we flip it.
  if [[ -n $mode ]] && ! grep -q '^color-scheme=' "$state"; then
    echo "color-scheme=$(gsettings get $interface color-scheme)" >>"$state"
  fi
}

setup_shell() {
  if ! shell_theme get >/dev/null; then
    cat <<'EOF'

  The top bar and overview are not themed yet: GNOME needs its "User Themes"
  extension for that. Install it, log out and back in, then run this again:
    Fedora          sudo dnf install gnome-shell-extension-user-theme
    Debian, Ubuntu  sudo apt install gnome-shell-extensions
    Arch            sudo pacman -S gnome-shell-extensions
    any other       https://extensions.gnome.org/extension/19/user-themes/
EOF
    return
  fi
  if gnome-extensions enable $user_theme_uuid 2>/dev/null; then
    info "GNOME Shell: User Themes extension enabled"
  else
    info "GNOME Shell theme: log out and back in, then run ./install.sh again"
    info "(GNOME has not picked up the User Themes extension yet)"
  fi
  if [[ $(gsettings get org.gnome.shell disable-user-extensions 2>/dev/null) == true ]]; then
    info "Extensions are switched off globally; turn them on in the Extensions app"
  fi
}

setup_follow() {
  stop_follow
  if (( ! follow )); then rm -f -- "$autostart"; return; fi
  mkdir -p "$config/autostart"
  cat >"$autostart" <<EOF
[Desktop Entry]
Type=Application
Name=Shadcn theme
Comment=Keeps the Shadcn theme in step with GNOME's Dark Style switch
Exec="$app/shadcn-theme" follow
OnlyShowIn=GNOME;
NoDisplay=true
EOF
  setsid "$app/shadcn-theme" follow </dev/null >/dev/null 2>&1 &
  info "Dark Style switch: followed automatically (helper starts at login)"
}

case $action in
copy)
  echo "Copying the Shadcn theme"
  copy_files ;;

install)
  need_gnome
  echo "Installing the Shadcn theme"
  copy_files
  save_settings
  if [[ -e $gtk4 || -L $gtk4 ]] && ! is_ours "$gtk4"; then
    kept=$backup
    if [[ -e $kept || -L $kept ]]; then kept=$backup.$(date +%Y%m%d%H%M%S); fi
    mv -- "$gtk4" "$kept"
    info "Your own gtk-4.0/gtk.css was kept as $kept"
  fi
  case $mode in
    dark) gsettings set $interface color-scheme prefer-dark ;;
    light) gsettings set $interface color-scheme default ;;
  esac
  mode=$(system_mode)
  # Before apply: once disabled, the extension trips over changes to its setting.
  setup_shell
  apply "$mode" || die "the theme was copied but could not be applied"
  info "Applied: Shadcn-$mode"
  setup_follow
  echo
  echo "Done. Restart open applications to see the change everywhere." ;;

uninstall)
  need_gnome
  echo "Removing the Shadcn theme"
  stop_follow
  rm -f -- "$autostart"

  previous() { if [[ -f $state ]]; then sed -n "s/^$1=//p" "$state"; fi; }
  # Only put back what is still ours; later changes by the user win.
  if [[ $(gsettings get $interface gtk-theme) == "'Shadcn-"* ]]; then
    old=$(previous gtk-theme)
    if [[ -n $old && $old != "'Shadcn-"* ]]; then
      gsettings set $interface gtk-theme "$old"
    else
      gsettings reset $interface gtk-theme
    fi
    old=$(previous color-scheme)
    if [[ -n $old ]]; then gsettings set $interface color-scheme "$old"; fi
  fi
  if [[ $(shell_theme get || true) == "'Shadcn-"* ]]; then
    old=$(previous shell-theme)
    if [[ $old == "'Shadcn-"* ]]; then old=''; fi
    shell_theme set "${old:-''}"
    if [[ -f $state && $(previous user-theme-enabled) != yes ]]; then
      gnome-extensions disable $user_theme_uuid 2>/dev/null || true
    fi
  fi
  if is_ours "$gtk4"; then rm -f -- "$gtk4"; fi
  if [[ ( -e $backup || -L $backup ) && ! -e $gtk4 && ! -L $gtk4 ]]; then mv -- "$backup" "$gtk4"; fi
  rm -rf -- "${data:?}/themes/Shadcn-light" "$data/themes/Shadcn-dark" "$app"
  # Leave no empty directories behind.
  rmdir -- "$data/themes" "$config/autostart" "$config/gtk-4.0" 2>/dev/null || true
  echo "Done. Your previous settings are back; restart open applications." ;;
esac
