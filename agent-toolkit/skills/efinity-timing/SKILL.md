---
name: efinity-timing
description: "Read the timing report and explain what limits fmax: clock summary, slack per clock pair, critical-path symptoms, high-fanout nets and PLL/SDC clock mismatches. Use after every build that has timing constraints."
---

# efinity-timing

Read the timing report and explain what limits fmax: clock summary, slack per clock pair, critical-path symptoms, high-fanout nets and clock definition mismatches.

## Steps
0. Quick check: `python agent-toolkit\tools\reports.py <project-folder>` prints worst setup/hold slack per clock and resources (exit 1 if any slack is negative); `python agent-toolkit\tools\timing.py <project-folder> <project-name>` gives the overall worst slack only (used by build.cmd).
1. Open the timing report in `outflow/` (and `<project>.timing.rpt` details).
2. **Clock summary**: for each clock, user target vs maximum possible frequency. `*` means capped at 1000 MHz by the global clock network. Note the geomean.
3. **Slack**: list clock pairs with negative setup or hold slack. Negative = not closed.
4. **Critical path**: for the worst path, read:
   | Symptom | Likely fix |
   |---|---|
   | Many logic levels | Pipeline or enable retiming |
   | Non-global clock/reset nets | Route via global network |
   | Long Manhattan distance between cells | Placement / fanout, seed sweep |
   | "pins on net" high | `--fanout-limit` (e.g. 100) or duplicate the register + `syn_preserve` |
5. **Clock definitions**: compare PLL output frequencies (interface) with SDC `create_clock` and with clocks in the report. Missing or wrong clocks invalidate the whole report: run efinity-sdc-lint.

## Output
Clock table (target, achieved, slack), worst path summary (from, to, levels, slack), 1-3 suggested next steps in order.

## Rules
- Never close timing by changing the clock period or loosening constraints.

No `python` on PATH? Run the same tool with Efinity's Python: `agent-toolkit\tools\efx.cmd <tool>.py <args>` (from Git Bash: `cmd.exe //c "agent-toolkit\tools\efx.cmd" <tool>.py <args>`; on Linux: `agent-toolkit/tools/efx.sh <tool>.py <args>`).

## Related
efinity-sta-tcl, efinity-sdc-lint, efinity-seed-sweep, efinity-opt-sweep, efinity-aoe, efinity-closure-options.

## Source
[Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p77-79, p99-100; [Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p102).
