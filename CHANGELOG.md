# Changelog

## 1.1.0

- Run AntiMicroX using Qt's X11 backend (`xcb`) under XWayland.
- Limit AntiMicroX launches to three per desktop-mode session; reset on mode change.
- Catch process launch errors and log the final attempt.
- Set the Gamepad Mode service restart delay to 10 seconds and `LimitCORE=0`.
- Include XWayland satellite in the optional Niri add-on dependencies.
- Add an updater that preserves the installed edition and existing user settings.
- Keep existing installer flags and add `--with-addon` and `--without-addon` aliases.

The core daemon, default vibration settings and controller profile are unchanged.
