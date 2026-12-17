---
name: efinity-sta-tcl
description: "Query timing in batch with Efinity's STA Tcl shell instead of the GUI. Use when the default report isn't enough: more paths, a specific from/to/through path, CDC, clocks, exceptions or constraint coverage."
---

# efinity-sta-tcl

Query timing in batch with Efinity's STA Tcl shell instead of the GUI, for detail the default report does not give.

## Steps
1. From the project folder after a build, start the shell: `efx_run -f sta_tclsh` (Windows: `efx_run.bat`).
2. Write the commands into a Tcl file under `outflow/` and redirect output to a file there; read only summaries back.
3. Common commands:
   | Need | Command |
   |---|---|
   | Overview | `report_timing_summary` |
   | Specific path | `report_timing -from <x> -to <y> -through <z> -setup` / `-hold` |
   | More paths | `-npaths <n> -nworst <n>`, `-detail summary` |
   | Clocks | `report_clocks` |
   | Clock-domain crossings | `report_cdc -details` |
   | Ignored exceptions | `report_exceptions -ignored` |
   | Bus skew | `report_bus_skew` |
   | Constraint coverage | `check_timing -verbose` |
4. Read `check_timing -verbose` for: `no_clock`, `unconstrained_internal_endpoints`, `no_input_delay`, `no_output_delay`, `multiple_clock`. Each is a constraint gap.

## Output
Short answer to the question asked, plus the command used so it can be re-run.

## Related
efinity-timing, efinity-sdc-lint, efinity-cdc.

## Source
[Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p58, p110-120.
