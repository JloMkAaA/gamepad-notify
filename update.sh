#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if (( EUID == 0 )); then echo 'Run as a normal desktop user.' >&2; exit 1; fi
# Update the installed edition without silently adding the optional component.
if systemctl --user cat gamepad-mode.service >/dev/null 2>&1 || [[ -f "$HOME/.local/bin/gamepad-mode" ]]; then
    bash install.sh --all
else
    bash install.sh --core
fi
