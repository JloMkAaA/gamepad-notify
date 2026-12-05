#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
if [[ $EUID == 0 ]]; then echo 'Run as normal user'; exit 1; fi
sudo pacman -S --needed python-evdev dbus libnotify
# Restrict access to joystick event nodes; active local session only.
sudo tee /etc/udev/rules.d/70-gamepad-notify.rules >/dev/null <<'RULE'
SUBSYSTEM=="input", KERNEL=="event*", ENV{ID_INPUT_JOYSTICK}=="1", TAG+="uaccess"
RULE
sudo udevadm control --reload-rules
sudo udevadm trigger --subsystem-match=input --action=add
base="$HOME/.local/share/gamepad-notify"
mkdir -p "$base" "$HOME/.local/bin" "$HOME/.config/systemd/user" "${XDG_CONFIG_HOME:-$HOME/.config}/fish/conf.d"
install -m 755 notify.py "$base/notify.py"
if [[ ! -e "$base/config.json" ]]; then install -m 644 config.json "$base/config.json"; fi
ln -sfn "$base/notify.py" "$HOME/.local/bin/gamepad-notify"
cat > "$HOME/.config/systemd/user/gamepad-notify.service" <<'UNIT'
[Unit]
Description=Gamepad Notify
After=graphical-session.target
PartOf=graphical-session.target
[Service]
ExecStart=%h/.local/share/gamepad-notify/notify.py
Restart=on-failure
RestartSec=3
[Install]
WantedBy=graphical-session.target
UNIT
install -m 644 gamepad-notify.fish "${XDG_CONFIG_HOME:-$HOME/.config}/fish/conf.d/gamepad-notify.fish"
# Import Niri socket for systemd user services. Also install a Niri startup hook for sessions not using graphical-session.target.
if [[ -n ${NIRI_SOCKET:-} ]]; then systemctl --user import-environment NIRI_SOCKET; fi
if [[ -n ${DBUS_SESSION_BUS_ADDRESS:-} ]]; then systemctl --user import-environment DBUS_SESSION_BUS_ADDRESS; fi
systemctl --user daemon-reload
systemctl --user enable --now gamepad-notify.service
systemctl --user restart gamepad-notify.service
echo 'Installed. Reconnect controller if test fails. Run ~/.local/bin/gamepad-notify test'
echo 'For Niri sessions without graphical-session.target add the startup line from README.md.'
