"""Run a hardware-free C test on QEMU (RISC-V 32, 'virt') with the RISC-V GCC from the Efinix IDE.

Usage: python qemu_test.py <test.c> <source.c> [...] [-I <dir>] [--march rv32imac] [--timeout 20]
                           [--out .agent-cache/qemu_test]
For logic that has no hardware calls (parsers, state machines, protocol handlers): no board and
no PC C compiler are needed. The test's main() prints results with printf and returns 0 on success.
Finds the compiler (riscv*-elf-gcc) and qemu-system-riscv32 on PATH or under RISCV_IDE
(set RISCV_GCC / QEMU to override). Exit 0 = test passed.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

H = Path(__file__).parent / "qemu"
ap = argparse.ArgumentParser()
ap.add_argument("sources", nargs="+")
ap.add_argument("-I", dest="inc", action="append", default=[])
ap.add_argument("--march", default="rv32imac")
ap.add_argument("--timeout", type=float, default=20)
ap.add_argument("--out", default=".agent-cache/qemu_test")
a = ap.parse_args()


def find(env, names, pattern):
    if os.environ.get(env):
        return os.environ[env]
    for n in names:
        if shutil.which(n):
            return shutil.which(n)
    sys.path.insert(0, str(Path(__file__).parent))
    from project import ide_dirs  # noqa: E402
    ide = next(iter(ide_dirs()), None)
    if ide:
        hits = sorted((p for p in Path(ide).rglob("*") if re.fullmatch(pattern, p.name, re.I)), key=lambda p: len(str(p)))
        if hits:
            return str(hits[0])
    return None


gcc = find("RISCV_GCC", ["riscv-none-elf-gcc", "riscv64-unknown-elf-gcc", "riscv32-unknown-elf-gcc",
                         "riscv-none-embed-gcc"], r"riscv[\w-]*-elf-gcc(\.exe)?|riscv-none-embed-gcc(\.exe)?")
qemu = find("QEMU", ["qemu-system-riscv32"], r"qemu-system-riscv32(w)?(\.exe)?")
if not gcc or not qemu:
    sys.exit(f"QEMU TEST FAIL: not found: {'RISC-V gcc ' if not gcc else ''}{'qemu-system-riscv32' if not qemu else ''}"
             f" (run through {Path(__file__).parent / ('qemu_test.cmd' if os.name == 'nt' else 'qemu_test.sh')}, or set RISCV_GCC / QEMU)")
out = Path(a.out)
out.mkdir(parents=True, exist_ok=True)
elf = out / "qemu_test.elf"
specs = subprocess.run([gcc, "-print-file-name=picolibc.specs"], capture_output=True, text=True).stdout.strip()
extra = ["--specs=picolibc.specs"] if os.path.isabs(specs) and Path(specs).is_file() else []
cmd = [gcc, f"-march={a.march}", "-mabi=ilp32", "-O1", "-g", "-std=gnu99", "-nostartfiles", *extra,
       "-T", str(H / "link.ld"), str(H / "start.S"), str(H / "sys.c"), *a.sources,
       *[f"-I{i}" for i in a.inc], "-o", str(elf)]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode:
    print(" ".join(cmd))
    print(r.stdout[-3000:], r.stderr[-3000:])
    sys.exit("QEMU TEST FAIL: compile")
print(f"COMPILE PASS {Path(gcc).name} -> {elf}")
try:
    r = subprocess.run([qemu, "-M", "virt", "-nographic", "-bios", "none", "-kernel", str(elf)],
                       capture_output=True, text=True, timeout=a.timeout)
    text, rc = r.stdout + r.stderr, r.returncode
except subprocess.TimeoutExpired as e:
    text, rc = (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""), None
(out / "qemu_test_output.txt").write_text(text, encoding="utf-8")
print(text.rstrip()[-4000:])
if rc is None:
    sys.exit(f"QEMU TEST FAIL: timeout after {a.timeout:.0f} s (main() must return)")
print("QEMU TEST", "PASS" if rc == 0 else f"FAIL (exit {rc})")
sys.exit(0 if rc == 0 else 1)
