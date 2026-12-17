---
name: migrate-rtl-check
description: "Remove the old vendor's libraries from the RTL and check it against Efinix coding guidelines. Use early in a port, before synthesis."
---

# migrate-rtl-check

Remove the old vendor's libraries from the RTL and check it against Efinix coding rules, early in a port and before synthesis.

## Steps
1. Remove vendor library references: `library unisim; use unisim.vcomponents.all;`, `altera_mf`, vendor simulation libraries, `` `include `` of vendor files.
2. List every instance that now has no definition (it was a vendor primitive) and hand it to the matching skill: I/O -> migrate-io, clocks -> migrate-clocks, memory/DSP -> migrate-memory-dsp, IP -> migrate-ip.
3. Run the efinity-rtl-lint checks (latches, async set/reset, internal tri-states, translate_off pairs, full/parallel_case).
4. Set the language options to match the code (SystemVerilog / VHDL version) with efinity-project-settings.

## Rules
- Exact primitive and interface mappings need the Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs: if they are not available, mark the mapping `to confirm` instead of guessing.
- Do not change behaviour while cleaning; behaviour changes belong to the mapping skills.

## Related
migrate-inventory, efinity-rtl-lint, migrate-attributes.

## Source
Intel AN 307 (vendor port structure); Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs (needed for exact mappings); [Efinity Synthesis UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH) p4, p13-14, p23.
