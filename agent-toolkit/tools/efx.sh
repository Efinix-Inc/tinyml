#!/usr/bin/env bash
# Usage: efx.sh <tool.py> [args]   Linux counterpart of efx.cmd: run any toolkit Python tool with Efinity's
# Python and environment. Arguments are passed through unchanged.
if [ -z "${1:-}" ]; then echo "usage: efx.sh <tool.py> [args]"; exit 2; fi
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$here/env.sh" || exit 1
tool="$1"; shift
[ -f "$tool" ] || tool="$here/$tool"
exec "$EFX_PY" "$tool" "$@"
