---
name: efinity-attributes
description: "Apply Efinity synthesis attributes to control how RTL is implemented: memories, DSP, synchronizers, I/O inference, clock enables and kept signals; estimate BRAM first. Use when synthesis builds something differently from what was intended."
---

# efinity-attributes

Use Efinity synthesis attributes to make synthesis build the intended hardware (memory type, DSP use, synchronizers, I/O, kept signals). Estimate block RAM before changing memory.

## Attribute reference
| Need | Attribute / tool |
|---|---|
| Estimate BRAM blocks | `efx_map_ramest --family <f> --device <d> --mode <m> --size <s> [--size2 <s2>]` |
| RAM as block RAM or registers | `syn_ramstyle = "block_ram"` / `"registers"` |
| ROM as block ROM or logic | `syn_romstyle = "block_rom"` / `"logic"` |
| RAM decomposition | `syn_ramdecomp = "area"` / `"power"` |
| Shift registers (Titanium only) | `syn_srlstyle = "srl"` / `"registers"` / `"reg_srl"` |
| Skip RAM init | `skip_ram_init` |
| Use DSP for a multiply | `syn_use_dsp` (EFX_MULT; MAC packing on Titanium) |
| Synchronizer flops | `async_reg` |
| Pack register into I/O (2024.2+) | `syn_peri_port` 0-3 |
| Stop clock-enable inference | `syn_extract_enable = false` |
| Keep a signal, its driver and loads | `syn_keep` |
| Keep a signal (instances from 2022.2+) | `syn_preserve` |
| Mark for the debugger | `mark_debug` (see efinix-debug-core) |

## Steps
1. Find what synthesis did that was not intended (efinity-reports: inference section of `map.rpt`).
2. Pick the attribute from the table. For memories, run `efx_map_ramest` first and report the block count.
3. Add the attribute to the RTL at the declaration, rebuild (efinity-build) and confirm in `map.rpt` that it took effect.

## Rules
- One attribute change per build, so the effect is clear.
- Use Verilog `(* attr = "value" *)` or the VHDL attribute form matching the file language.

## Related
efinity-reports, efinity-build, migrate-attributes.

## Source
[Efinity Synthesis UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH) p20-22, p33-38.
