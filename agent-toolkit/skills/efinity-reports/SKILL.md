---
name: efinity-reports
description: "Summarise an Efinity build's reports in a few lines and compare them with a saved baseline: utilisation, per-module usage, inference results, timing, pinout and warning counts. Use after a build or when asked about resources, fmax or pins."
---

# efinity-reports

Summarise an Efinity build's reports in about 15 lines and compare them with a saved baseline.

## Steps
0. Quick summary first: `python agent-toolkit\tools\reports.py <project-folder>` prints XLR/LUT/FF/BRAM/DSP/IO/GBUF use (from `place.rpt` Resource Summary), unused interface pins, and worst setup/hold slack per clock; exit 1 if any slack is negative. Read the reports below only for what it does not cover.
1. Read from `outflow/`:
   | Report | Take |
   |---|---|
   | `<project>.place.rpt` (Resource Summary) | Device totals: XLR, memory blocks, DSP, I/O, clocks |
   | `<project>.map.rpt` | Synthesis view of LUT, FF, BRAM, DSP; FSM report; removed flip-flops; clock enables |
   | `<project>.hier_util.rpt` | Top 5 modules by LUT and FF |
   | place / route reports | Routing iterations, congestion warnings |
   | timing report | Worst setup/hold slack per clock (details: efinity-timing) |
   | `<project>.pinout.csv`, `interface.csv` | Only if asked about pins |
   | error/warning logs | Warning count per stage |
2. Check inference: memories became BRAM or registers as intended, multipliers became DSP, no unexpected latches, no large "removed FF" counts in your own logic.
3. Baseline: if `.agent-cache/report-baseline.json` exists, show the change for LUT, FF, BRAM, DSP, worst slack and warning count. If the user approves the result, overwrite the baseline.

## Output
```
Resources: LUT a/b (x%), FF ..., BRAM ..., DSP ...   (vs baseline: +/-)
Top modules: ...
Inference: OK / <issue>
Timing: ...
Warnings: n (new since baseline: m)
```

## Rules
- Read only. Never paste whole reports.

No `python` on PATH? Run the same tool with Efinity's Python: `agent-toolkit\tools\efx.cmd <tool>.py <args>` (from Git Bash: `cmd.exe //c "agent-toolkit\tools\efx.cmd" <tool>.py <args>`; on Linux: `agent-toolkit/tools/efx.sh <tool>.py <args>`).

## Related
efinity-build, efinity-timing, efinity-attributes, efinity-messages.

## Source
[Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p270-282); [Efinity Synthesis UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH) p14, p29.
