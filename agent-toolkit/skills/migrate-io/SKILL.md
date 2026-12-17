---
name: migrate-io
description: "Move I/O primitives out of RTL into the Efinix Interface Designer and reshape the top-level ports to match. Use when porting any design's I/O."
---

# migrate-io

Move I/O primitives out of the RTL into the Efinix Interface Designer and reshape the top-level ports to match.

## Background
On Efinix FPGAs, I/O buffers, DDR registers, LVDS and PLLs live in the peripheral layer configured in the Interface Designer. The core RTL sees only core-side signals (for example `pin_in`, `pin_out`, `pin_oe`), not pads.

## Steps
1. List I/O primitives: `IBUF`, `OBUF`, `IOBUF`, `IBUFDS`/`OBUFDS`, `IDDR`, `ODDR`, LVDS cells.
2. Map each:
   | Vendor | Efinix |
   |---|---|
   | IBUF / OBUF | GPIO block, input or output |
   | IOBUF | GPIO inout: core ports `_IN`, `_OUT`, `_OE` |
   | IDDR / ODDR | GPIO with DDIO enabled |
   | Differential / LVDS | LVDS block |
3. Remove the primitives from RTL; change the top-level ports to the core-side signals.
4. Create the blocks in the Interface Designer (efinity-interface) and record each in `*.peri.xml` / `.isf`.
5. Build and check `pinout.csv` / `interface.csv` (efinity-reports).

## Rules
- Exact primitive and interface mappings need the Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs: if they are not available, mark the mapping `to confirm` instead of guessing.

## Related
efinity-interface, migrate-constraints, migrate-board.

## Source
Intel AN 307 (vendor port structure); Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs (needed for exact mappings); [Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p70-76).
