---
name: efinity-cdc
description: "Find and fix clock-domain crossings: report CDC paths, add synchronizers and constrain unrelated clocks. Use when a design has more than one clock domain or report_cdc shows unsafe crossings."
---

# efinity-cdc

Find and fix clock-domain crossings: report CDC paths, add synchronizers and constrain unrelated clocks.

## Steps
1. List crossings: `report_cdc -details` (and `-from` / `-to` for one pair) in the STA shell (efinity-sta-tcl).
2. For each unsafe crossing choose:
   | Signal | Fix |
   |---|---|
   | Single-bit control | Two (or three) flop synchronizer with `async_reg` on the flops |
   | Multi-bit data | Handshake or async FIFO; never synchronise bits separately |
   | Pulse | Toggle + synchronizer, or pulse synchronizer |
3. Constrain truly unrelated clocks with `set_clock_groups -asynchronous` or `set_false_path` using `[get_clocks ...]` (efinity-sdc-write).
4. Re-run `report_cdc` and `check_timing -verbose` (look at `multiple_clock`).

## Rules
- A false path hides the crossing from timing; only add it after the synchronizer exists.

## Related
efinity-sta-tcl, efinity-sdc-write, efinity-attributes.

## Source
[Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p29-32, p113; [Efinity Synthesis UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH) p33.
