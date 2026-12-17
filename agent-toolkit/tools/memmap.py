"""List the address map in a Sapphire BSP soc.h and check firmware headers against it.

  memmap.py --soc <bsp>/efinix/EfxSapphireSoc/include/soc.h
  memmap.py --soc <soc.h> --check <app>/src [<more folders or .h files>]

An "address define" is  #define NAME <hex or decimal number>  (casts and U/L suffixes allowed).
--check reports names defined in both places with different values. Exit 1 if any mismatch.
"""
import argparse
import re
import sys
from pathlib import Path

DEF = re.compile(r"^\s*#\s*define\s+([A-Za-z_]\w*)\s+\(?\s*(?:\([^)]*\)\s*)?(0[xX][0-9A-Fa-f]+|\d+)[uUlL]*\s*\)?\s*(?://.*|/\*.*)?$")


def defines(path):
    out = {}
    for i, line in enumerate(Path(path).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        m = DEF.match(line)
        if m:
            out[m.group(1)] = (int(m.group(2), 0), f"{path}:{i}")
    return out


def headers(targets):
    for t in targets:
        p = Path(t)
        if p.is_dir():
            yield from sorted(x for x in p.rglob("*") if x.suffix in (".h", ".hpp"))
        elif p.is_file():
            yield p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--soc", required=True)
    ap.add_argument("--check", nargs="*", default=[])
    a = ap.parse_args()
    soc = defines(a.soc)
    addr = {k: v for k, v in soc.items() if v[0] >= 0x1000}
    print(f"soc.h: {len(soc)} numeric defines, {len(addr)} look like addresses (>= 0x1000)")
    for k, (v, _) in sorted(addr.items(), key=lambda kv: kv[1][0]):
        print(f"  0x{v:08X}  {k}")
    fam = [k for k in soc if k.startswith("FAMILY_TYPE_")]
    if fam:
        print("family:", ", ".join(fam))
    bad = 0
    for h in headers(a.check):
        if Path(h).resolve() == Path(a.soc).resolve():
            continue
        for k, (v, where) in defines(h).items():
            if k in soc and soc[k][0] != v:
                bad += 1
                print(f"MISMATCH {k}: soc.h 0x{soc[k][0]:X} vs 0x{v:X} at {where}")
    if a.check:
        print(f"CHECK: {bad} mismatches")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
