---
name: efinity-run-log
description: "Record every build and flash, and bundle a reproducible report for support. Use after each run, or when sending a problem to an Efinix FAE or collaborator."
---

# efinity-run-log

Record every build and flash in a CSV, and bundle a reproducible report for Efinix support or a collaborator. Use `agent-toolkit/tools/run_log.py`.

## Steps
1. **Time every step with the clock**, never by hand:
   ```
   python agent-toolkit/tools/run_log.py start --step fpga-build
   ... run the step ...
   python agent-toolkit/tools/run_log.py end --step fpga-build --kind build --result PASS --change "retiming=1" --note "WNS +0.12"
   ```
   `end` writes the measured duration. Rows go to `.agent-cache/run-log.csv` (time, kind, step, git commit, change, result, duration s, note).
   Use `add --kind ... --result ...` only for an event with no duration; never type a `--duration` you did not measure.
2. Show history and total wall time (first `start` to last `end`): `python agent-toolkit/tools/run_log.py show`. Take report times from this, not from estimates.
3. **Repro bundle** for support: `python agent-toolkit/tools/run_log.py bundle --out .agent-cache/repro.zip --files <project>.xml <project>.peri.xml <sdc files> outflow/*.rpt` then add:
   - Efinity, RISC-V IDE, OS versions (efinity-doctor)
   - device, settings changed from default
   - last 50 lines of the failing log, report summaries (efinity-reports)
   Do not include RTL or IP unless the user agrees.

No `python` on PATH? Run the same tool with Efinity's Python: `agent-toolkit\tools\efx.cmd <tool>.py <args>` (from Git Bash: `cmd.exe //c "agent-toolkit\tools\efx.cmd" <tool>.py <args>`; on Linux: `agent-toolkit/tools/efx.sh <tool>.py <args>`).

## Related
efinity-build, efinity-flash, efinity-doctor.

## Source
Toolkit practice (not from an Efinix user guide).
