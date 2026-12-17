#!/usr/bin/env bash
# Usage: flash.sh <project-folder> <app> [--fw-addr ADDR] [--expect TEXT] [--no-flash] [--reboot] [--list-usb] ...
# Linux counterpart of flash.cmd (see flash.py). The board's USB driver rules must be installed
# (sudo <efinity>/bin/install_usb_driver.sh) and your user needs access to the serial ports (group dialout).
if [ -z "${2:-}" ]; then
    echo "usage: flash.sh <project-folder> <app> [--fw-addr ADDR] [--expect TEXT] [--no-flash] [--reboot] [--list-usb]"
    exit 2
fi
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export NO_IDE=1
. "$here/env.sh" || exit 1
exec "$EFX_PY" "$here/flash.py" "$@"
