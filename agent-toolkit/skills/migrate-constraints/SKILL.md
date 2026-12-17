---
name: migrate-constraints
description: "Convert vendor timing and pin constraints to Efinity SDC and Interface Designer settings. Use when porting XDC, QSF or vendor SDC files."
---

# migrate-constraints

Convert vendor timing and pin constraints to Efinity SDC and Interface Designer settings.

## Steps
1. Split the vendor files (`.xdc`, `.qsf`, vendor `.sdc`) into: timing constraints, pin / I/O standard assignments, placement constraints.
2. **Timing** -> Efinity SDC: keep `create_clock`, generated clocks, I/O delays, false paths, multicycles, clock groups; rewrite object queries with `[get_clocks]` / `[get_ports]`; replace vendor-specific commands. Check with efinity-sdc-lint.
3. **Pins and I/O standards** -> Interface Designer (`*.peri.xml`) via efinity-interface.
4. **Placement constraints** (`LOC`, `RLOC`, `pblock`, LogicLock): drop; they do not carry over. List them so the user knows.
5. Build and run `check_timing -verbose` (efinity-sta-tcl) to find anything left unconstrained.

## Rules
- Exact primitive and interface mappings need the Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs: if they are not available, mark the mapping `to confirm` instead of guessing.

## Related
efinity-sdc-write, efinity-sdc-lint, migrate-io, efinity-interface.

## Source
Intel AN 307 (vendor port structure); Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs (needed for exact mappings); [Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p9-76.
