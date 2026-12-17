#!/usr/bin/env bash
# Usage: qemu_test.sh <test.c> <source.c> [...] [-I <dir>]   Linux counterpart of qemu_test.cmd (see qemu_test.py).
# Runs a hardware-free C test on QEMU with the Efinix RISC-V IDE toolchain; no board or PC compiler needed.
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/env.sh" || exit 1
exec "$EFX_PY" "$here/qemu_test.py" "$@"
