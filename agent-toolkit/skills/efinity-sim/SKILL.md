---
name: efinity-sim
description: "Run RTL or post-synthesis simulation through the Efinity flow and summarise waveforms as text. Use to check logic before building a bitstream or to analyse a capture."
---

# efinity-sim

Run RTL or post-synthesis simulation through the Efinity flow and summarise the result as text instead of opening a waveform viewer.

## Steps
1. Find the testbench: default `<project>_tb.v` with top `top_sim`, unless the user names another.
2. Run from the project folder:
   - RTL: `efx_run.bat <project>.xml --flow rtlsim --tb <tb file> --tb_top <tb top>`
   - Post-map: `efx_run.bat <project>.xml --flow map` then `--flow mapsim` with the same `--tb` options.
   - ModelSim instead of iVerilog: add `--modelsim`.
3. Read `outflow/<project>.rtl.simlog` or `outflow/<project>.map.simlog`: report PASS/FAIL messages printed by the testbench, `$error`/`$fatal` lines and the end time.
4. If a waveform is needed, make sure the testbench has `$dumpfile` / `$dumpvars`, then turn the VCD into a short text summary (signal changes around the failure time only).

## Rules
- iVerilog cannot simulate encrypted IP or SystemVerilog: use `--modelsim` or say so.
- RTL simulation passes but post-map fails -> synthesis issue: check efinity-rtl-lint and efinity-reports.
- Efinix primitive simulation models are in `<efinity>/pt/sim_models/verilog`.

## Related
efinity-rtl-lint, efinity-reports, migrate-verify.

## Source
[Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p103-107).
