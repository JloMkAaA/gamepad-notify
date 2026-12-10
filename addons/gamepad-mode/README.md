# Gamepad Mode
Optional companion for Gamepad Notify. Automatically pauses desktop mapping and haptic notifications during detected Steam games or focused Big Picture, then restores them.

From the repository root:

```sh
bash install.sh --addon gamepad-mode
```

The installer installs AntiMicroX and supplies a default Niri profile only if no profile exists. Existing core configuration is preserved. Background Steam input is not blocked; non-Steam games require manual mode selection. Experimental; test on your own hardware.

## Stability update

AntiMicroX runs with `QT_QPA_PLATFORM=xcb` under XWayland. Three launch attempts are permitted per desktop mode session; switch modes or restart `gamepad-mode.service` to retry. The installer includes `xwayland-satellite` for Niri and requires a working XWayland display. The service sets `LimitCORE=0` and `RestartSec=10`. Existing profiles remain unchanged.

### Startup stability

- Added a 10-second startup delay for the graphical session.
- Added AntiMicroX exit-code logging.
- Limited AntiMicroX launch attempts to prevent crash loops.
- Restarting Gamepad Mode resets the retry counter.
