---
name: efinity-build
description: Build an Efinix FPGA + Sapphire RISC-V project (EVSoC, TinyML or similar) from the command line on Windows or Linux - generate the Sapphire SoC/BSP, run efx_run, check timing, compile one firmware app. Use when asked to build, compile, synthesize or check timing.
---

# Efinity build (Windows and Linux)

One script, `agent-toolkit\tools\build.cmd`, builds everything and prints only PASS/FAIL lines. Do not search the drive for tools: `agent-toolkit\tools\env.cmd` uses the newest `C:\Efinity\20*` and `C:\Efinity\efinity-riscv-ide-*` (set `EFINITY_DIR` / `RISCV_IDE` if the user gave other paths).

**On Linux** every `.cmd` in these skills has a `.sh` twin with the same arguments (`build.sh`, `flash.sh`, `gen_soc.sh`, `qemu_test.sh`, `efx.sh`; `. env.sh` to set up a shell). Run them directly with forward slashes, e.g. `agent-toolkit/tools/build.sh <project-folder> <app>`, and read `\` in paths as `/`. `env.sh` looks for the newest `~/efinity/20*`, `/opt/efinity/20*`, `/usr/local/efinity/20*` and the `efinity-riscv-ide-*` next to them (set `EFINITY_DIR` / `RISCV_IDE` otherwise). Ignore the `cmd.exe //c` forms below on Linux.

Run from the repo root (Git Bash needs `cmd.exe //c` and backslashes):

```
cmd.exe //c "agent-toolkit\tools\build.cmd" <project-folder> <app>
```
e.g. `cam_single\Ti60F225_dsi evsoc_ispExample` (EVSoC), `tinyml_hello_world\Ti60F225_tinyml_hello_world tinyml_ypd` (TinyML).

- `<project-folder>` holds the Efinity project `.xml` (any name: `edge_vision_soc.xml`, `tinyml_soc.xml`); `<app>` is a folder under `embedded_sw\<soc>\software\standalone\`, by name (`gpioDemo`) or with its category folder as Efinity 2026.1 BSPs group them (`gpio/gpioDemo`).
- Optional args: `skip-ip` (Sapphire already generated in this checkout), `skip-fpga` (firmware-only change).
- Steps: Sapphire generation from `ip\*Sapphire*\settings.json` (SapphireSoc, or EfxSapphireHpSoc_slb on Ti375) → `efx_run.bat <project>.xml` → `agent-toolkit\tools\timing.py` (worst setup/hold slack; FAIL if negative) → `make` in the app folder → `build\<app>.bin`.
- Logs: `<project>\outflow\sapphire_gen.log`, `efx_run.log`, `firmware_<app>.log`. On FAIL read only the tail of the named log.
- The bitstream step takes several minutes; run it in the background if the tool allows and poll.

Report the PASS/FAIL lines and worst slack, not the logs.

After the task: `git checkout -- <project>/ip/<soc>/settings.json <project>/<project>.xml`, and leave generated files uncommitted (`git status`).

If `make` fails because the generated `common/*.mk` expects another toolchain prefix or path, read that `.mk` and pass the variable on the `make` line; do not edit generated files.

## Choosing the skip flags
Decide from `git diff --name-only` (or the user's description) and run the smallest build:

| Changed | Arguments |
|---|---|
| Only app sources under `embedded_sw\` | `skip-ip skip-fpga` (firmware only) |
| RTL, SDC, `*.peri.xml` | `skip-ip` |
| `ip\*\settings.json`, or a fresh checkout | none (full build) |

## Limits of build.cmd
- Apps must be under `software\standalone\`. For FreeRTOS apps, or to build with `DEBUG=yes` for step debugging, run the firmware step by hand with sapphire-firmware-build.
- Only the first `ip\*Sapphire*` SoC is generated. If the project has several, generate the others the same way with `agent-toolkit\tools\gen_sapphire.py` adapted to that folder, or ask.
- Other IP cores whose `settings.json` changed are not regenerated; regenerate them in the IP Manager or extend `agent-toolkit\tools\gen_sapphire.py`.

## Running tools from Git Bash (the only forms that work)
| Run | Git Bash command (from the repo root) |
|---|---|
| A toolkit `.cmd` | `cmd.exe //c "agent-toolkit\tools\build.cmd" <args>` (same for `gen_soc.cmd`, `flash.cmd`, `qemu_test.cmd`) |
| A `.py` that needs Efinity's Python | `cmd.exe //c "agent-toolkit\tools\efx.cmd" <tool.py> <args>` |
| A read-only `.py` tool | `python agent-toolkit/tools/<tool>.py <args>` |
| Anything, on Linux | `agent-toolkit/tools/<name>.sh <args>` or `agent-toolkit/tools/efx.sh <tool.py> <args>` |
Never write `cmd /c "... %EFX_PY% ..."`, `setup.bat && ...` or call `<efinity>\python311\bin\python.exe` directly: Git Bash does not expand `%VAR%`, quoting breaks, and Efinity's Python without `setup.bat` fails with `No module named 'encodings'`. That error always means "use `efx.cmd`".

## Rules
- **Paths:** call toolkit scripts by absolute path or from the repo root (`agent-toolkit\tools\...`). Background shells may start in another folder, so relative paths fail there.
- **Which Python:** the `.py` tools that do not need Efinity (`templates.py`, `trim_project.py`, `soc_ports.py`, `reports.py`, `timing.py`, `memmap.py`, `run_log.py`, `uart.py`, `sync_skills.py`) run with any Python 3; if `python` is not on PATH, run them through `efx.cmd <tool.py> args` instead. Steps that need Efinity's Python and environment go through the `.cmd` wrappers (`build.cmd`, `gen_soc.cmd`, `flash.cmd`, `qemu_test.cmd`, or `efx.cmd <tool.py> args` for anything else). Never compose `cmd /c setup.bat && %EFX_PY% ...` yourself: the variables are lost and Efinity's Python fails without `setup.bat`.
- `env.cmd` also sets `EFINITY_USER_DIR` (needed by SoC generation) and `build.cmd` sets `BSP` for the firmware makefiles when they are unset; do not set them by hand unless a step still fails.
- After a PASS, `python agent-toolkit\tools\reports.py <project-folder>` prints resources and slack per clock.
- Never "fix" timing by changing a clock period; for negative slack go to efinity-timing.
- On FAIL, hand the named log to efinity-messages instead of pasting it.
- `agent-toolkit\tools\project.py` (project name, device, SoC) and `agent-toolkit\tools\timing.py` (worst slack) also work on their own; efinity-project-map and efinity-timing use them.

## Related
efinity-rtl-lint (before), sapphire-firmware-build, efinity-reports, efinity-timing, efinity-messages, efinity-flash (after), efinity-run-log, efinix-knowledge-base (look the error or question up there first).

## Source
[Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p19, p64-67); [Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p15-16, p24-25); scripts tested on EVSoC and TinyML (Ti60).
