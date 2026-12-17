---
name: migrate-attributes
description: "Translate vendor synthesis attributes and pragmas into Efinity ones. Use when ported RTL carries Xilinx/Intel attributes."
---

# migrate-attributes

Translate vendor synthesis attributes and pragmas into Efinity ones.

## Mapping
| Vendor | Efinity |
|---|---|
| `ASYNC_REG` | `async_reg` |
| `ram_style` | `syn_ramstyle` (`block_ram` / `registers`) |
| `rom_style` | `syn_romstyle` (`block_rom` / `logic`) |
| `use_dsp` / `use_dsp48` | `syn_use_dsp` |
| `keep` | `syn_keep` |
| `preserve`, `dont_touch` | `syn_preserve` |
| `translate_off` / `translate_on` | keep as is |

## Steps
1. Find every attribute and pragma in the RTL.
2. Replace using the table; keep the original as a comment on the same line for review.
3. List attributes with no Efinity equivalent (e.g. placement or IOB attributes) and what replaces them, if anything (Interface Designer, SDC, or nothing).
4. Rebuild and check in `map.rpt` that memories and DSPs came out as intended (efinity-reports).

## Rules
- Exact primitive and interface mappings need the Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs: if they are not available, mark the mapping `to confirm` instead of guessing.

## Related
efinity-attributes, migrate-rtl-check, migrate-memory-dsp.

## Source
Intel AN 307 (vendor port structure); Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs (needed for exact mappings); [Efinity Synthesis UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH) p31-38.
