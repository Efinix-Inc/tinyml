---
name: sapphire-qemu
description: "Run and debug 32-bit RISC-V firmware in the QEMU emulator bundled with the RISC-V IDE when no board is available. Use before hardware is ready or to tell firmware bugs from hardware ones."
---

# sapphire-qemu

Run and debug 32-bit RISC-V firmware in the QEMU emulator bundled with the RISC-V IDE when no board is available.

## Command line (preferred, no IDE, no board, no PC compiler)
This is the host test on a PC without `gcc`/`clang`/`cl`: do not download or install a compiler.
`agent-toolkit\tools\qemu_test.cmd <test.c> <logic.c> [...] -I <include dir>` (Linux: `agent-toolkit/tools/qemu_test.sh`, same arguments)
- Compiles with the RISC-V GCC from the RISC-V IDE and runs on `qemu-system-riscv32 -M virt` (harness in `agent-toolkit\tools\qemu\`: `start.S`, `sys.c` maps `printf` to the virt UART, `link.ld`).
- For hardware-free code only (parsers, state machines, protocol logic); Sapphire peripherals are not emulated. The test's `main()` prints results and returns 0 on success; exit code 0 = PASS. Output is saved in `.agent-cache\qemu_test\qemu_test_output.txt`.
- If the compiler or QEMU is not found, set `RISCV_GCC` / `QEMU` to their full paths.

## IDE route
1. Confirm the core is 32-bit (Sapphire RV32 or High-Performance RV32). QEMU support is 32-bit only.
2. Find `examples/qemu32-baremetal.zip` in the RISC-V IDE install folder.
3. Tell the user to import it in the RISC-V IDE: **Import Projects > General > Existing Projects into Workspace > Select archive file**, tick `qemu32-baremetal`, Finish.
4. Port the code under test into that project (pure logic only; keep hardware access behind small functions you can stub).
5. Build (Clean, then Build Project), then **Debug As > Debug Configurations > Ashling_QEMU Simulator Debugging > qemu32_baremetal > Debug**.
6. On Windows, allow the emulator through the firewall when asked.

## Rules
- Use QEMU to check algorithms and control flow; confirm anything that touches Sapphire peripherals on the board.
- If you find a QEMU executable in the IDE install, you may run it from the command line instead; check its `--help` first.

## Related
sapphire-firmware-build, sapphire-riscv-debug.

## Source
[Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p3, p12, p47-48).
