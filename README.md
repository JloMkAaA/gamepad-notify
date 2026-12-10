<div align="center">

# Gamepad Notify

**Feel your Linux desktop.**

Haptic feedback and intelligent gamepad integration for Linux.

![Arch Linux](https://img.shields.io/badge/Arch_Linux-1793D1?style=flat-square&logo=archlinux&logoColor=white)
![Python](https://img.shields.io/badge/Python-3-3776AB?style=flat-square&logo=python&logoColor=white)
![Wayland](https://img.shields.io/badge/Wayland-Niri-7957A8?style=flat-square)
![Status](https://img.shields.io/badge/status-experimental-D4A72C?style=flat-square)

[Getting started](#getting-started) · [Haptics](#haptic-feedback) · [Gamepad Mode](#gamepad-mode) · [Configuration](#configuration) · [Troubleshooting](#troubleshooting)

</div>

---

## Beyond gaming

Gamepad Notify transforms a force-feedback controller into a tactile extension of your Linux desktop. Feel incoming notifications, terminal command results and window navigation without relying solely on sound or visual alerts.

The project consists of a lightweight Python daemon and an optional companion add-on that manages desktop and gaming modes.

| Capability | Core | Gamepad Mode add-on |
| :--- | :---: | :---: |
| Desktop and Discord haptics | ✓ | |
| Fish command completion and failure feedback | ✓ | |
| Niri window focus and navigation feedback | ✓ | |
| Configurable vibration patterns | ✓ | |
| AntiMicroX desktop control | | ✓ |
| Automatic Steam game and Big Picture detection | | ✓ |
| Desktop / gaming mode overrides | | ✓ |

## Getting started

### Requirements

- Arch Linux with a regular user account and systemd user services.
- A controller exposing Linux `FF_RUMBLE` support through evdev.
- A D-Bus session for desktop notifications.
- Niri for window integration; Fish for terminal integration.
- AntiMicroX for the optional desktop control add-on (installed by its installer).

The initial target is GameSir T7 Pro on Arch Linux with Niri and Noctalia Shell. Other controllers and distributions are not yet verified.

### Install

From the GitHub repository, clone the project using **Code → HTTPS**, enter the cloned `gamepad-notify` directory and run:

```bash
bash install.sh
```

The installer presents a choice between the core daemon, the complete toolkit and the optional add-on alone. All add-on sources are included in the repository.

| Command | Installation |
| :--- | :--- |
| `bash install.sh` | Interactive menu |
| `bash install.sh --core` | Core only |
| `bash install.sh --all` | Core + Gamepad Mode |
| `bash install.sh --addon gamepad-mode` | Add Gamepad Mode to an existing installation |
| `bash install.sh --help` | Available options |

Run the installer as your normal desktop user, not as root. It requests sudo for packages and device permissions. Existing vibration settings and controller profiles are preserved. Installing the core alone does not remove existing add-ons.

### Verify

```bash
~/.local/bin/gamepad-notify test
notify-send "Gamepad Notify" "Hello, haptics!"
```

Reconnect your controller if necessary. Open a new Fish terminal to activate its event hooks. Test a long command with `sleep 6`, or a failure with `bash -c 'sleep 6; exit 1'`.

## Haptic feedback

Each event has a configurable strength, pulse count and duration.

| Event | Strength | Pulses | Duration per pulse |
| :--- | ---: | ---: | ---: |
| Discord notification | 30% | 2 | 100 ms |
| Desktop notification | 30% | 1 | 100 ms |
| Terminal success | 30% | 1 | 80 ms |
| Terminal failure | 90% | 3 | 120 ms |
| Window focus change | 15% | 1 | 40 ms |
| Navigation boundary | 90% | 1 | 130 ms |

Fish feedback is limited to commands lasting at least five seconds to avoid unnecessary vibration. Discord feedback requires notifications to reach the standard freedesktop notification interface. Battery and download events are reserved for manual triggering; automatic monitoring is not implemented.

## Gamepad Mode

An optional add-on for switching between ordinary desktop use and gaming.

| | Desktop | Gaming |
| :--- | :---: | :---: |
| AntiMicroX desktop mapping | On | Off |
| Gamepad Notify service | On | Off |
| Native controller input | Available | Available |

The manager detects Steam game processes and focused Big Picture windows. It pauses desktop mapping and haptic notifications during gaming, then restores them after returning to desktop mode. It includes a default Niri controller profile and manages AntiMicroX startup.

```bash
~/.local/bin/gamepad-mode status
~/.local/bin/gamepad-mode auto
~/.local/bin/gamepad-mode desktop
~/.local/bin/gamepad-mode gaming
```

Manual modes override automatic detection until `auto` is selected. The add-on does **not** exclusively grab the physical controller: unfocused Steam windows may still receive input. Non-Steam games may require a manual mode override.

### Stability update (v1.1.0)

AntiMicroX uses the Qt X11 backend (`xcb`) through XWayland. Its manager allows at most three launch attempts per desktop mode session instead of retrying indefinitely. Switch to gaming and back to desktop, or restart the manager, to retry. The service uses a 10-second restart delay and disables conventional core-file generation (`LimitCORE=0`). Depending on the system core handler, crash metadata may still be logged.

Update an existing installation from the repository root with `git pull --ff-only` followed by `bash update.sh`. Existing vibration settings and controller profiles are retained. The optional add-on requires a working XWayland session and `DISPLAY`.

## Configuration

Edit the core configuration:

```bash
nano ~/.local/share/gamepad-notify/config.json
```

For example, the default Discord event looks like this:

```json
{
  "discord": {
    "enabled": true,
    "strength": 30,
    "pulses": 2,
    "duration": 100
  }
}
```

This is an excerpt, not a replacement for the complete configuration. Strength is a percentage and duration is in milliseconds. Changes are read dynamically. The AntiMicroX profile is located at `~/.config/antimicrox/profiles/Niri-Desktop.gamecontroller.amgp`.

### Niri integration

The daemon listens to Niri IPC events for window focus changes. If using the core alone and your session does not activate `graphical-session.target`, add the following top-level line to your Niri configuration:

```kdl
spawn-at-startup "sh" "-c" "systemctl --user import-environment NIRI_SOCKET; systemctl --user restart gamepad-notify.service"
```

With Gamepad Mode installed, use its startup hook instead; avoid independent hooks that restart the core or AntiMicroX while gaming.

For navigation boundary feedback, bind your preferred keys or controller buttons to the navigation wrapper:

```bash
~/.local/bin/gamepad-notify nav focus-column-left
~/.local/bin/gamepad-notify nav focus-column-right
```

The wrapper detects an unchanged focused window ID after navigation. Direct Niri actions do not emit attempted boundary events, and some other no-op actions may also trigger this effect.

## Architecture

```mermaid
flowchart TD
    A[D-Bus notifications] --> D[Gamepad Notify]
    B[Fish event hooks] --> D
    C[Niri IPC] --> D
    D --> E[evdev / Force Feedback]
    E --> F[Gamepad]
    G[Gamepad Mode - optional] -->|manages| D
    G -->|manages| H[AntiMicroX]
    I[Steam processes / Big Picture] --> G
    H --> J[Desktop input]
```

Both components run as user services. No permanent root daemon is required.

## Troubleshooting

| Problem | Check |
| :--- | :--- |
| No vibration | Reconnect the controller; run the `test` command above and check device permissions. |
| No Discord feedback | Enable native desktop notifications in Discord. |
| No terminal feedback | Open a new Fish terminal and run a command lasting at least five seconds. |
| No Niri feedback | Check whether `NIRI_SOCKET` is imported into the user service environment. |
| AntiMicroX fails to start | Check `DISPLAY`, XWayland and `journalctl --user -u gamepad-mode -b`. Restart the manager after fixing the display. |
| Double input in Steam | Exit background Big Picture or use gaming mode; exclusive input is not implemented. |

Check services and logs:

```bash
systemctl --user status gamepad-notify
journalctl --user -u gamepad-notify -f
# If the add-on is installed:
systemctl --user status gamepad-mode
journalctl --user -u gamepad-mode -f
```

## Uninstall

If installed, remove Gamepad Mode first, then the core:

```bash
bash addons/gamepad-mode/uninstall.sh
bash uninstall.sh
```

Remove any manually added Niri startup hooks and restore your previous AntiMicroX startup if desired. The add-on creates a Niri configuration backup when applicable. Core configuration is retained.

## Roadmap

- [ ] Exclusive controller input and background Steam conflict prevention
- [ ] Automatic detection of non-Steam games
- [ ] Battery and Steam download monitoring
- [ ] Graphical haptic configuration
- [ ] Noctalia Shell integration
- [ ] Wider controller and distribution support
- [ ] AUR package

## Contributing

Gamepad Notify is experimental software. Bug reports, controller compatibility results and contributions are welcome. When reporting an issue, include your controller model, desktop environment, relevant service logs and steps to reproduce it. Remove personal information from logs before sharing.

---

<div align="center">

**Your desktop deserves a sense of touch.**

</div>
