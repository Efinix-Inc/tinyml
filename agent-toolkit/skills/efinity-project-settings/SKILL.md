---
name: efinity-project-settings
description: "Read or change project-level settings: HDL language, include dirs, synthesis options, out-of-context blocks and flow hooks; record results before and after. Use when tuning for speed, area, power or congestion, or changing the flow."
---

# efinity-project-settings

Read or change project-level settings (language, include paths, synthesis options, out-of-context blocks, flow hooks), and record results before and after each change.

## Settings reference
| Area | Options |
|---|---|
| Verilog | `verilog_2k`, `verilog_95`, `SystemVerilog2005`, `SystemVerilog2009` |
| VHDL | `vhdl_2008`, `vhdl_1993`; VHDL libraries; `--hdl-compile-unit` |
| Synthesis goal | `--mode speed` / `speed2` / `area` / `area2` / `power` / `cong` |
| Retiming | `--retiming 0/1/2` |
| Fanout | `--fanout-limit <n>` |
| Other synthesis | `--infer-clk-enable`, `--seq_opt`, `--mult-auto-pipeline`, `--insert-carry-skip` |
| Out-of-context (2025.2+) | Export/import `.ooc` + `.stub.v`; OOC blocks cannot take top-module parameters |
| Flow hooks (2026.2+) | User script at pre/post synthesis, place, route, programmer; a non-zero exit stops the flow |

## Steps
1. Read current settings from `<project>.xml` and show them.
2. Save a baseline: last build's resources and timing (efinity-reports).
3. Change one setting in `<project>.xml` (keep a `.bak` copy), rebuild (efinity-build).
4. Compare against the baseline and report the difference.
5. If the change does not help, restore the `.bak`.

## Rules
- Change one thing at a time.
- Never leave the project with an unexplained setting change: report every change old -> new.

## Related
efinity-build, efinity-reports, efinity-aoe, efinity-closure-options.

## Source
[Efinity Synthesis UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH) p4-6, p24-31, p39-44; [Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p56-57).
