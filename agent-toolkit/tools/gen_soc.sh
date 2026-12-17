#!/usr/bin/env bash
# Usage: gen_soc.sh <project-folder> [--upgrade] [--set KEY=VALUE ...]   Linux counterpart of gen_soc.cmd.
# Generate the Sapphire SoC (RTL + BSP) from <project>/ip/*Sapphire*/settings.json in one command.
if [ -z "${1:-}" ]; then echo "usage: gen_soc.sh <project-folder> [--upgrade] [--set KEY=VALUE ...]"; exit 2; fi
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export NO_IDE=1
. "$here/env.sh" || exit 1
exec "$EFX_PY" "$here/gen_sapphire.py" "$@"
