#!/usr/bin/env bash
set -e
systemctl --user disable --now gamepad-notify.service || true
rm -f "$HOME/.config/systemd/user/gamepad-notify.service" "$HOME/.local/bin/gamepad-notify" "${XDG_CONFIG_HOME:-$HOME/.config}/fish/conf.d/gamepad-notify.fish"
sudo rm -f /etc/udev/rules.d/70-gamepad-notify.rules
sudo udevadm control --reload-rules
systemctl --user daemon-reload
