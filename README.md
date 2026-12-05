# Gamepad Notify
Run `bash install.sh` inside Niri as your normal user. Reconnect gamepad if needed.
Test: `~/.local/bin/gamepad-notify test` or `~/.local/bin/gamepad-notify discord`.
Logs: `journalctl --user -u gamepad-notify -f`.
Settings: `~/.local/share/gamepad-notify/config.json` (read on each event).
Fish: open a new terminal; `sleep 5` and `sleep 5; false` (or `bash -c 'sleep 5; exit 1'`). Commands shorter than five seconds are ignored.
Niri: for reliable startup even if your session does not activate graphical-session.target, add this top-level line to your existing config.kdl:
```
spawn-at-startup "sh" "-c" "systemctl --user import-environment NIRI_SOCKET; systemctl --user restart gamepad-notify.service"
```
Boundary feedback: bind your preferred keys or AntiMicroX command to `~/.local/bin/gamepad-notify nav focus-column-left` (or focus-column-right, focus-window-up, focus-window-down). For Niri use absolute path or `spawn "sh" "-c" "$HOME/.local/bin/gamepad-notify nav focus-column-left"`. Existing direct Niri actions do not emit attempted boundary events. This wrapper detects unchanged focused window ID, not a physical edge, so some no-op actions can also trigger it.
Battery/download are disabled and have no automatic watchers; manual events only. Discord only works for notifications sent to freedesktop Notifications. No automatic game detection; stop service manually while gaming if desired: `systemctl --user stop gamepad-notify`, start again afterward.
Uninstall: `bash uninstall.sh`; config retained. Remove optional Niri startup hook manually.
