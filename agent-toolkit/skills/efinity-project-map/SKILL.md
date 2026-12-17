---
name: efinity-project-map
description: "Build and cache a one-page summary of an Efinity project (device, top module, IPs, firmware apps, clocks, key files) and refresh it only when files change. Use at the start of any task in a project."
---

# efinity-project-map

Build a one-page summary of the Efinity project and cache it, so later tasks do not re-read the whole project. Refresh only when the source files change.

## Steps
1. Find the project file: `<project>.xml` in the project folders (e.g. `cam_single\Ti60F225_dsi`), at most 3 levels below the repo root. If there are several, ask which one.
2. Look for the cache at `.agent-cache/project-map.md`. If it exists and none of the files listed under "Inputs" in it is newer than the cache, use it and stop.
3. Otherwise start with `python agent-toolkit\tools\project.py <project-folder>` (prints NAME, XML, FAMILY, DEVICE, SOC), then collect:
   - **Device and family**: from `<project>.xml`.
   - **Top module and HDL sources**: from `<project>.xml`.
   - **IP cores**: one line per `ip/*/settings.json` (IP name, module name, key parameters such as clock frequency, number of cores, memory sizes).
   - **Interface**: `<project>.peri.xml` path; list of PLLs and clocks with frequencies.
   - **Timing**: SDC files in the project and their `create_clock` lines.
   - **Firmware**: SoC folders under `embedded_sw/`, BSP path, apps under `embedded_sw/<soc>/software/*/*` that have a makefile.
   - **Board**: if the user said which board, record it.
4. Write `.agent-cache/project-map.md` (about 40 lines max) with a final "Inputs" section listing every file read and its modification time.
5. Add `.agent-cache/` to `.gitignore` if it is not there.

## Rules
- Read only. Never change project files here.
- If a value cannot be found, write `unknown`; do not guess.

No `python` on PATH? Run the same tool with Efinity's Python: `agent-toolkit\tools\efx.cmd <tool>.py <args>` (from Git Bash: `cmd.exe //c "agent-toolkit\tools\efx.cmd" <tool>.py <args>`; on Linux: `agent-toolkit/tools/efx.sh <tool>.py <args>`).

## Related
efinity-build, sapphire-memory-map, efinity-vcs.

## Source
Toolkit practice (not from an Efinix user guide).
