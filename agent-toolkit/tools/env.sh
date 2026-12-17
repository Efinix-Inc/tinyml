#!/usr/bin/env bash
# Linux counterpart of env.cmd. Source it (". tools/env.sh"); the other .sh wrappers do this for you.
# Locates Efinity (and the RISC-V IDE unless NO_IDE=1), then sources Efinity's bin/setup.sh.
# Override with EFINITY_DIR / RISCV_IDE / OPENOCD; otherwise the newest install under ~/efinity, /opt/efinity,
# /usr/local/efinity or ~/Efinity is used. Sets EFX_PY (Efinity's Python), EFX_RUN, EFINITY_USER_DIR, PATH, OPENOCD.

_efx_newest() {  # newest existing directory among the glob patterns given
    local d best=""
    for d in "$@"; do [ -d "$d" ] && best="$best"$'\n'"$d"; done
    printf '%s\n' "$best" | sed '/^$/d' | sort -V | tail -n 1
}

if [ -z "${EFINITY_DIR:-}" ]; then
    EFINITY_DIR="$(_efx_newest "$HOME"/efinity/20* /opt/efinity/20* /usr/local/efinity/20* "$HOME"/Efinity/20*)"
fi
if [ ! -f "${EFINITY_DIR:-}/bin/setup.sh" ]; then
    echo "FAIL: Efinity not found; set EFINITY_DIR (the folder that holds bin/setup.sh)"
    return 1 2>/dev/null || exit 1
fi
export EFINITY_DIR
# setup.sh prints GLIBC/libstdc++ warnings on some distributions; keep them, they matter when tools fail
. "$EFINITY_DIR/bin/setup.sh" >/dev/null
for _p in "$EFINITY_DIR/bin/python3" "$EFINITY_DIR/bin/python3.11" "$EFINITY_DIR/python311/bin/python3"; do
    if [ -x "$_p" ]; then EFX_PY="$_p"; break; fi
done
if [ -z "${EFX_PY:-}" ]; then
    echo "FAIL: Efinity's Python not found under $EFINITY_DIR/bin"
    return 1 2>/dev/null || exit 1
fi
export EFX_PY
export EFX_RUN="$EFINITY_DIR/scripts/efx_run.py"   # run as: "$EFX_PY" "$EFX_RUN" <project>.xml
# The IP Manager (SoC generation) needs EFINITY_USER_DIR.
export EFINITY_USER_DIR="${EFINITY_USER_DIR:-$HOME/.efinity}"
echo "EFINITY_DIR=$EFINITY_DIR"

if [ "${NO_IDE:-}" != "1" ]; then
    if [ -z "${RISCV_IDE:-}" ]; then
        RISCV_IDE="$(_efx_newest "$HOME"/efinity/efinity-riscv-ide-* /opt/efinity/efinity-riscv-ide-* \
                     /usr/local/efinity/efinity-riscv-ide-* "$HOME"/efinity-riscv-ide-* "$HOME"/Efinity/efinity-riscv-ide-*)"
    fi
    if [ ! -d "${RISCV_IDE:-}/toolchain/bin" ]; then
        echo "FAIL: RISC-V IDE not found; set RISCV_IDE"
        return 1 2>/dev/null || exit 1
    fi
    export RISCV_IDE
    export PATH="$RISCV_IDE/toolchain/bin:$RISCV_IDE/build_tools/bin:$PATH"
    echo "RISCV_IDE=$RISCV_IDE"
    if [ -z "${OPENOCD:-}" ]; then
        OPENOCD="$(find "$RISCV_IDE/openocd" -type f -name openocd 2>/dev/null | head -n 1)"
    fi
    if [ -n "${OPENOCD:-}" ]; then
        export OPENOCD
        echo "OPENOCD=$OPENOCD"
    else
        echo "WARN: openocd not found under $RISCV_IDE/openocd; jtag_read.py needs OPENOCD"
    fi
fi
unset _p
