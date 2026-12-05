#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
profile="$HOME/.config/antimicrox/profiles/Niri-Desktop.gamecontroller.amgp"
[[ -f "$profile" ]] || { echo "Missing profile: $profile"; exit 1; }
command -v antimicrox >/dev/null
systemctl --user cat gamepad-notify.service >/dev/null
mkdir -p ~/.local/bin ~/.config/systemd/user
install -m 755 mode.py ~/.local/bin/gamepad-mode
cat > ~/.config/systemd/user/gamepad-mode.service <<'UNIT'
[Unit]
Description=Gamepad desktop and gaming mode manager
PartOf=graphical-session.target
[Service]
ExecStart=%h/.local/bin/gamepad-mode run
Restart=on-failure
RestartSec=3
[Install]
WantedBy=graphical-session.target
UNIT
systemctl --user disable --now antimicrox.service 2>/dev/null || true
pkill -x antimicrox || true
# Remove only the previously recommended single-line direct launch; preserve backup.
config="$HOME/.config/niri/config.kdl"
if [[ -f "$config" ]]; then
  cp -n "$config" "$config.gamepad-mode.bak" || true
  sed -i '/^[[:space:]]*spawn-at-startup "antimicrox" /s/^/\/\/ /' "$config"
  if ! grep -Fq 'systemctl --user start gamepad-mode.service' "$config"; then
    printf '\nspawn-at-startup "sh" "-c" "systemctl --user import-environment WAYLAND_DISPLAY NIRI_SOCKET; systemctl --user start gamepad-mode.service"\n' >> "$config"
  fi
fi
for var in WAYLAND_DISPLAY NIRI_SOCKET DISPLAY DBUS_SESSION_BUS_ADDRESS; do
  if [[ -n ${!var:-} ]]; then systemctl --user import-environment "$var"; fi
done
systemctl --user daemon-reload
systemctl --user enable --now gamepad-mode.service
systemctl --user restart gamepad-mode.service
