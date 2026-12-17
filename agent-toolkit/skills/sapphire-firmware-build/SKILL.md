---
name: sapphire-firmware-build
description: "Clean-build Sapphire RISC-V firmware from the command line with the BSP makefiles and the right debug or optimisation flags, then report size and errors. Use when firmware changes, before flashing or debugging."
---

# sapphire-firmware-build

Clean-build Sapphire RISC-V firmware from the command line with the BSP makefiles and the right debug or optimisation flags, then report size and errors.

## Steps
1. Find the app folder: `embedded_sw/<soc>/software/<category>/<app>/` (it has a `makefile`).
2. Make sure the RISC-V toolchain from the RISC-V IDE install is on PATH (efinity-doctor shows where). The BSP and toolchain must match: a BSP generated with Efinity 2026.1+ expects GCC 13.4.0 (IDE 2026.1+); older BSPs expect GCC 8.3.0.
3. Choose flags (in the app makefile or on the make command line):
   | Variable | yes | no |
   |---|---|---|
   | `DEBUG` | `-g3`, needed for step debugging | no debug info, smaller |
   | `DEBUG_OG` | `-Og` | `-O0` |
   | `BENCH` (only when `DEBUG=no`) | `-O3` (speed) | `-Os` (size) |
   The project default for DEBUG comes from `bsp/efinix/<bsp>/include/soc.mk`. For debugging use `DEBUG=yes`; for release use the default.
4. In the app folder run `make clean` then `make` (add the variables, e.g. `make DEBUG=yes`). By hand also pass `BSP=efinix/<dir under bsp\efinix>` (e.g. `BSP=efinix/EfxSapphireSoc`); `build.cmd` sets it for you. This is the same as the IDE's Clean and Build Project (F7).
5. Check outputs in `build/`:
   | File | Use |
   |---|---|
   | `<app>.bin` | Flash this (efinity-flash) |
   | `<app>.elf` | Debugging (sapphire-riscv-debug) |
   | `<app>.map` | Address map (sapphire-memory-map) |
   | `<app>.asm` | Disassembly |
   | `<app>.hex` | Not for programming the FPGA |

## Output
`FIRMWARE: PASS/FAIL <app>`, image size (bin bytes), warning count, first 5 error lines if failed.

## Rules
- Never edit `bsp/`; it is regenerated with the SoC.
- No spaces in app names or paths.

## Related
efinity-build, sapphire-app-new, efinity-flash, sapphire-riscv-debug.

## Source
[Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p4, p15-17, p24-25).
