#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if (( EUID == 0 )); then echo 'Run as a normal user, not root.' >&2; exit 1; fi
mode=${1:-}
if [[ -z $mode ]]; then
  if [[ ! -t 0 ]]; then echo 'Use --core, --all or --addon gamepad-mode for unattended installation.' >&2; exit 2; fi
  printf '\nGamepad Notify installer\n1) Core only\n2) Core + Gamepad Mode\n3) Gamepad Mode only\n0) Exit\n'
  read -r -p 'Select: ' choice
  case $choice in 1) mode=--core;; 2) mode=--all;; 3) mode=--addon; set -- --addon gamepad-mode;; 0) exit 0;; *) exit 2;; esac
fi
case $mode in
  --core|--without-addon) bash install-core.sh;;
  --all|--with-addon) [[ -f addons/gamepad-mode/install.sh ]] || { echo 'Missing addon files'; exit 1; }; bash install-core.sh; bash addons/gamepad-mode/install.sh;;
  --addon) [[ ${2:-} == gamepad-mode ]] || { echo 'Specify --addon gamepad-mode'; exit 2; }; systemctl --user cat gamepad-notify.service >/dev/null || { echo 'Install core first (or use --all).'; exit 1; }; bash addons/gamepad-mode/install.sh;;
  --help|-h) echo 'Usage: bash install.sh [--core | --all | --addon gamepad-mode] (aliases: --without-addon, --with-addon)';;
  *) echo 'Unknown option; use --help' >&2; exit 2;;
esac
