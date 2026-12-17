---
name: sapphire-riscv-debug
description: "Debug Sapphire RISC-V firmware on the board with OpenOCD and GDB in batch mode. Use when firmware hangs, crashes or misbehaves."
---

# sapphire-riscv-debug

Debug Sapphire RISC-V firmware on the board with OpenOCD and GDB in batch mode (halt, backtrace, registers, memory) when firmware hangs, crashes or misbehaves.

## Steps
1. **Build for debug**: `DEBUG=yes` (and `DEBUG_OG=yes` for -Og) with sapphire-firmware-build. Note smpDemo defaults to `DEBUG=no`.
2. **Pick the config** from `bsp/efinix/<bsp>/openocd/` (`debug_<type>.cfg`) by family (`FAMILY_TYPE_*` in `soc.h`) and TAP type:
   | Board / TAP | Launch config |
   |---|---|
   | Trion, hard TAP | `<app>_trion.launch` |
   | Titanium, hard TAP | `<app>_ti.launch` |
   | Topaz, hard TAP | `<app>_tz.launch` |
   | Soft JTAG TAP (FTDI cable on GPIO) | `<app>_softTap.launch` |
   | More than 1 core (SMP) | same names with `_mc` |
   The `.launch` files hold the exact OpenOCD command line; read it instead of guessing.
3. **Start OpenOCD** (from the RISC-V IDE install) with that config in the background. GDB ports: 3333 core 0, 3334 core 1, 3335 core 2, 3336 core 3.
4. **GDB in batch** (the GDB in the IDE's `toolchain\bin`: `riscv-none-elf-gdb` from IDE 2026.1, `riscv-none-embed-gdb` in older IDEs): `target extended-remote :3333`, then `monitor halt` (or `interrupt`), `bt`, `info registers`, `x/16xw <addr>`, `print <var>`. To load and run: `load <app>.elf`, `continue`.
5. Read CSR names from `openocd/sapphire_soc_32bit-reg.xml` and peripheral registers from `sapphire_soc_xsvd.json` when reporting.
6. Stop OpenOCD at the end.

## Multi-core
- Debug a core other than 0: start the `openocdServer` project's launch, then connect GDB to that core's port.
- SMP (`_mc`): all cores are threads; resume/suspend affects all, step affects only the selected thread; a breakpoint halts only cores that execute it.

## Watchpoints (Sapphire RV64, Efinity + IDE 2026.1+)
Enable Hardware Breakpoint (1-4) in the SoC Debug tab and regenerate; then `watch`/`rwatch`/`awatch <var>` (max 4).

## Troubleshooting
| Error | Check |
|---|---|
| `timed out while waiting for target halted` | Cable and JTAG contact; FPGA loaded with the SoC design; PLL settings; PC memory; correct launch config |
| Efinity Debugger crashes while OpenOCD runs | They share the USB link: use soft TAP + FTDI cable, or sapphire-co-debug |
| TAP ID warnings with softTap on non-T120F324 | Harmless |

Lauterbach TRACE32 scripts are in `bsp/efinix/<bsp>/lauterbach_trace32` (soft JTAG only).

## Related
sapphire-firmware-build, sapphire-memory-map, sapphire-co-debug, sapphire-jtag-chain, efinix-board.

## Source
[Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p125); [Sapphire SoC UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=SAPPHIREUG); [Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p26-45, p63-65).
