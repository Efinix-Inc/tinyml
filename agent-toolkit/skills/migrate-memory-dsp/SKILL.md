---
name: migrate-memory-dsp
description: "Replace vendor BRAM and DSP macros with inferable RTL or Efinix primitives, and check what was inferred. Use when a ported design instantiates vendor memories or multipliers."
---

# migrate-memory-dsp

Replace vendor BRAM and DSP macros with inferable RTL or Efinix primitives, and check what was inferred.

## Steps
1. List vendor memory and DSP instances: `RAMB18*`, `RAMB36*`, `altsyncram`, `DSP48*`, `altmult*`.
2. For each, record width, depth, ports, read latency, output registers, init file, byte enables.
3. Replace with inferable RTL (preferred) that keeps the same latency and port behaviour, or with an EFX primitive where inference cannot match.
4. Estimate blocks with `efx_map_ramest --family <f> --device <d> --mode <m> --size <s>` and compare with the target device.
5. Build and confirm inference in `map.rpt` (efinity-reports); add `syn_ramstyle` / `syn_use_dsp` if needed (efinity-attributes).
6. Simulate the replaced block against the original behaviour (migrate-verify).

## Rules
- Exact primitive and interface mappings need the Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs: if they are not available, mark the mapping `to confirm` instead of guessing.
- Read latency must match exactly; one cycle off breaks the design silently.

## Related
efinity-attributes, efinity-reports, migrate-verify.

## Source
Intel AN 307 (vendor port structure); Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs (needed for exact mappings); [Efinity Synthesis UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH) p7-22.
