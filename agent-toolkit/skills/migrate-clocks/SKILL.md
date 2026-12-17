---
name: migrate-clocks
description: "Replace vendor clock generators with an Efinix PLL and work out its settings. Use when a ported design has MMCM/PLL/altpll blocks."
---

# migrate-clocks

Replace vendor clock generators with an Efinix PLL and work out its settings.

## Steps
1. List clock blocks: `MMCME*`, `PLLE*`, `altpll`, `iopll`, `BUFG*`. Record input frequency and every output frequency and phase.
2. Create an Efinix PLL in the Interface Designer (efinity-interface) with the same input; compute multiplier and dividers for each output and report the achieved frequency vs required.
3. Replace the instance in RTL with the PLL's core-side clock and lock signals.
4. Write SDC: clocks and PLL latency using efinity-sdc-write.
5. Check clocks in the timing report match the plan (efinity-timing).

## Rules
- Exact primitive and interface mappings need the Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs: if they are not available, mark the mapping `to confirm` instead of guessing.
- If an output frequency cannot be reached exactly, report the error in ppm and ask before accepting it.

## Related
efinity-interface, efinity-sdc-write, migrate-constraints.

## Source
Intel AN 307 (vendor port structure); Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs (needed for exact mappings); [Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p14-28.
