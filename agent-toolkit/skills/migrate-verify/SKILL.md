---
name: migrate-verify
description: "Prove the ported design behaves like the original: run the original testbench with Efinix models, compare outputs, and compare resources and timing before vs after. Use at the end of every port."
---

# migrate-verify

Prove the ported design behaves like the original: run the original testbench with Efinix models, compare outputs, and compare resources and timing before vs after. Final step of every port.

## Steps
1. Remove vendor simulation libraries from the testbench; use Efinix models from `<efinity>/pt/sim_models/verilog`.
2. Run RTL and post-map simulation (efinity-sim: `--flow rtlsim`, `--flow mapsim`).
3. Compare outputs with the original design's results (saved outputs or golden vectors): report the first mismatch time and signal.
4. Compare resources (LUT, FF, BRAM, DSP) and fmax with the original (efinity-reports, efinity-timing).

## Output
Functional: PASS/FAIL (first mismatch). Table: metric, original, Efinix, change.

## Related
efinity-sim, efinity-reports, efinity-timing, migrate-inventory.

## Source
Intel AN 307 (vendor port structure); Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs (needed for exact mappings); [Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p103-107).
