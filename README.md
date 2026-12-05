# Gamepad Notify

![Linux](https://img.shields.io/badge/Linux-Arch-1793D1?logo=archlinux)
![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python)
![Wayland](https://img.shields.io/badge/Wayland-Niri-orange)
![Status](https://img.shields.io/badge/Status-Experimental-yellow)

**Feel your Linux desktop.**

Gamepad Notify is a lightweight Linux daemon that transforms your gamepad into a haptic feedback device for everyday desktop interactions.

Experience your operating system through vibration instead of relying exclusively on visual and audio notifications.

## Features

- Haptic feedback for desktop notifications
- Distinct vibration patterns for Discord
- Terminal command completion and failure feedback
- Native Niri IPC integration
- Window navigation boundary feedback
- Customizable vibration patterns
- Automatic controller detection and reconnection
- Fish shell integration
- systemd user service
- No permanent root privileges required

## Default haptic patterns

| Event | Strength | Pulses | Duration |
| --- | --- | --- | --- |
| Discord | 30% | 2 | 100 ms |
| Desktop notification | 30% | 1 | 100 ms |
| Terminal success | 30% | 1 | 80 ms |
| Terminal failure | 90% | 3 | 120 ms |
| Window focus | 15% | 1 | 40 ms |
| Navigation boundary | 90% | 1 | 130 ms |

All vibration patterns are configurable.

## Installation

Currently targeting Arch Linux.

```bash
git clone https://github.com/JloMkAaA/gamepad-notify.git
cd gamepad-notify
bash install.sh
```

Test your controller:

```bash
~/.local/bin/gamepad-notify test
```

## Configuration

Edit the configuration file:

```bash
nano ~/.local/share/gamepad-notify/config.json
```

## Service management

```bash
systemctl --user status gamepad-notify
systemctl --user restart gamepad-notify
systemctl --user stop gamepad-notify
journalctl --user -u gamepad-notify -f
```

## Niri integration

Gamepad Notify listens to the Niri IPC event stream.

For reliable session startup, add the following to your Niri configuration:

```kdl
spawn-at-startup "sh" "-c" "systemctl --user import-environment NIRI_SOCKET; systemctl --user restart gamepad-notify.service"
```

For navigation boundary feedback, use the provided navigation wrapper:

```bash
~/.local/bin/gamepad-notify nav focus-column-left
~/.local/bin/gamepad-notify nav focus-column-right
```

## Compatibility

Initial development environment:

- Arch Linux
- Niri
- Noctalia Shell
- Fish shell
- GameSir T7 Pro

Other force-feedback controllers may require adjustments to device detection.

## Architecture

Gamepad Notify combines:

- Linux evdev and Force Feedback
- D-Bus notifications
- Niri IPC
- Fish event hooks
- systemd user services

## Roadmap

- [ ] Automatic gaming mode detection
- [ ] Battery alerts
- [ ] Steam download notifications
- [ ] Additional controller support
- [ ] Graphical configuration interface
- [ ] Noctalia Shell plugin
- [ ] Per-application vibration profiles
- [ ] AUR package

## Uninstallation

```bash
bash uninstall.sh
```

## Project status

Experimental software under active development.

Contributions, suggestions and bug reports are welcome.

---

**Your desktop deserves a sense of touch.**

