---
name: migrate-inventory
description: "Scan a Xilinx, Intel or Lattice project and list every vendor-specific part to port, with an effort estimate and a fitting Efinix device. Use at the start of any port to Efinix."
---

# migrate-inventory

Scan a Xilinx, Intel or Lattice project and list every vendor-specific part to port, with an effort estimate and a fitting Efinix device. First step of any port.

## Steps
1. Identify the source tool from its files:
   | Vendor | Files |
   |---|---|
   | Xilinx Vivado | `.xpr`, `.xci`, `.xdc` |
   | Intel Quartus | `.qsf`, `.qip`, `.sdc` |
   | Lattice | `.lpf` |
2. Search the RTL for vendor primitives: `IBUF`, `OBUF`, `IOBUF`, `BUFG`, `MMCM*`, `PLL*`, `IDDR`, `ODDR`, `RAMB*`, `DSP48*`, `altsyncram`, `altpll`, `iopll`, other `alt*` / `unisim` cells.
3. List IP cores (`.xci`, `.qip`), constraint files, and vendor attributes in RTL.
4. Get source resource use (LUT, FF, BRAM, DSP, I/O) from the vendor's last report if present; pick Efinix devices with enough margin (about 20%).
5. Estimate effort per item: Low (rename / attribute), Medium (rewrite to inferable RTL or Interface Designer), High (IP with no Efinix equivalent).

## Output
Table: item, file:line, category (I/O, clock, memory, DSP, IP, constraint, attribute, soft CPU), Efinix target, effort, owner skill (migrate-*). Then totals and the suggested device.

## Rules
- Exact primitive and interface mappings need the Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs: if they are not available, mark the mapping `to confirm` instead of guessing.

## Related
All migrate-* skills; next is migrate-rtl-check.

## Source
Intel AN 307 (vendor port structure); Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs (needed for exact mappings).
