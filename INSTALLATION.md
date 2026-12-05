# Installation
Clone the entire repository (add-ons are included). Run `bash install.sh` for an interactive menu.

- `bash install.sh --core`: core only (does not remove an existing add-on).
- `bash install.sh --all`: core and Gamepad Mode.
- `bash install.sh --addon gamepad-mode`: add Gamepad Mode to an existing core installation.

Requires Arch Linux, systemd user services and Niri for desktop integration. The installer uses sudo for system dependencies and device permissions. Existing vibration configuration and controller profile are preserved. Package-manager confirmation may still be required.
