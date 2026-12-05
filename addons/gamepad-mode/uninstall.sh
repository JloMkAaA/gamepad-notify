#!/usr/bin/env bash
set -e
systemctl --user disable --now gamepad-mode.service
rm -f ~/.config/systemd/user/gamepad-mode.service ~/.local/bin/gamepad-mode
rm -f "${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/gamepad-mode.override"
systemctl --user daemon-reload
systemctl --user start gamepad-notify.service
printf '%s\n' 'Remove the gamepad-mode startup line from Niri and restore your original AntiMicroX startup (backup: config.kdl.gamepad-mode.bak).'
