---
name: efinix-debug-core
description: "Add, size or remove a Logic Analyzer or Virtual I/O debug core through the batch mark_debug flow, then analyse the capture. Use when signals inside the FPGA need probing on the board."
---

# efinix-debug-core

Add, size or remove a Logic Analyzer or Virtual I/O debug core with the batch `mark_debug` flow, then analyse the capture.

## Steps
1. **Mark signals**: add `(* mark_debug = "true" *)` to the signals in RTL. Keep them from being optimised away with `syn_keep` / `syn_preserve` (efinity-attributes).
2. Build once; Efinity writes `outflow/debug_profile.mark_debug.json`.
3. **Configure** the `<efx:debugger>` block in `<project>.xml` from that JSON: `data_depth`, `capture_control`, `input_pipeline`, `jtag_user`. Choose the clock domain for combinational signals.
4. Check limits: at most 64 probes x 256 bits; Logic Analyzer clock at least 6 MHz; use a free `JTAG_USER1`/`JTAG_USER2`, different from the Sapphire debug TAP.
5. Rebuild; report the debug core's resource use (efinity-reports).
6. The user runs the capture in the Efinity Debugger GUI and exports it; summarise the exported data as text around the trigger.
7. **Remove**: set `auto_instantiation` off in the debugger block and rebuild.

## Rules
- Do not use the Efinity Debugger and OpenOCD on the same USB link at the same time unless co-debug is set up (sapphire-co-debug).

## Related
efinity-attributes, efinity-reports, sapphire-co-debug.

## Source
[Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p111-126); [Efinity Synthesis UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH) p33-36.
