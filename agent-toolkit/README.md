# Agent Toolkit

Agent skills and command-line tools that let AI coding agents (Claude Code, OpenAI Codex and other
[Agent Skills](https://agentskills.io)-compatible tools) work with **Efinix® FPGAs** and the
**Sapphire RISC-V SoC**. They cover building, flashing and debugging, and porting designs from other vendors.

Each skill is a short, focused instruction file. It tells the agent which Efinity® tool or toolkit
script to run, how to read the result, and when to stop and ask. The scripts print compact
`PASS` / `FAIL` lines rather than full logs, so an agent can drive a full
build → flash → boot-check loop without opening a GUI.

```
"Build cam_single/Ti60F225_dsi with the evsoc_ispExample app, flash it and check it boots."
```

## Contents

- [What's included](#whats-included)
- [Requirements](#requirements)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Tools](#tools)
- [Repository layout](#repository-layout)
- [Tested configurations and known limitations](#tested-configurations-and-known-limitations)
- [Contributing](#contributing)
- [License](#license)

## What's included

**49 skills** in four groups:

### Efinity FPGA flow (`efinity-*`)

| Area | Skills |
|---|---|
| Setup | `efinity-doctor` (check PC, tools and versions), `efinity-install` (drivers, helpers, patches), `efinity-project-map` (one-page project summary) |
| Design | `efinity-project-new` (new project, clone-and-trim from a template), `efinity-project-settings`, `efinity-attributes`, `efinity-rtl-lint`, `efinity-interface` (pins, PLLs, `.peri.xml`) |
| Build and verify | `efinity-build` (SoC → bitstream → timing → firmware), `efinity-sim`, `efinity-reports`, `efinity-messages` |
| Timing | `efinity-timing`, `efinity-sta-tcl`, `efinity-sdc-write`, `efinity-sdc-lint`, `efinity-cdc`, `efinity-seed-sweep`, `efinity-opt-sweep`, `efinity-aoe`, `efinity-closure-options`, `efinity-lock-placement` |
| Program | `efinity-flash` (combined bitstream + firmware image, SPI Active or JTAG Bridge, UART boot check) |
| Maintain | `efinity-vcs`, `efinity-run-log` |

### Board and hardware debug (`efinix-*`)

`efinix-board` (find, lock and reset boards), `efinix-uart` (serial capture and tests),
`efinix-boot-debug` (why a flashed board does not run), `efinix-debug-core` (Logic Analyzer / Virtual I/O),
`efinix-transceiver-debug` (BIST on transceiver devices), `efinix-knowledge-base` (solutions to common errors and questions, looked up by error text or question; grows with answers from the Efinix forum).

### Sapphire RISC-V SoC (`sapphire-*`)

`sapphire-app-new`, `sapphire-firmware-build`, `sapphire-memory-map`, `sapphire-riscv-debug` (OpenOCD + GDB),
`sapphire-co-debug` (RTL and firmware debugging over one JTAG), `sapphire-jtag-chain`,
`sapphire-qemu` (test firmware logic on QEMU without a board).

### Porting to Efinix (`migrate-*`)

From Xilinx, Intel or Lattice designs and from soft-CPU or MCU firmware:
`migrate-inventory` (start here), `migrate-rtl-check`, `migrate-io`, `migrate-clocks`, `migrate-memory-dsp`,
`migrate-ip`, `migrate-attributes`, `migrate-constraints`, `migrate-board`, `migrate-softcore`
(Nios V / Nios II / MicroBlaze / STM32 / Arduino → Sapphire), `migrate-verify`.

Every skill lives in `skills/<name>/SKILL.md`. Its frontmatter `description` tells the agent when to use it.

## Requirements

| Component | Version | Notes |
|---|---|---|
| OS | Windows 10/11 (64-bit) or Linux (x86-64) | Windows uses the `.cmd` wrappers, Linux the matching `.sh` wrappers (bash) |
| [Efinity](https://www.efinixinc.com/support/) | Tested with 2026.1 | Found under `C:\Efinity\<version>` (Windows) or `~/efinity/<version>`, `/opt/efinity/<version>`, `/usr/local/efinity/<version>` (Linux). Otherwise set `EFINITY_DIR` |
| Efinity RISC-V IDE | Same release as Efinity | Needed for Sapphire SoC projects. Found as `efinity-riscv-ide-*` in the same folders, or set `RISCV_IDE` |
| Python | Efinity's bundled Python 3.11 | No separate install needed: `efx.cmd` / `efx.sh` run any tool with it. A system Python 3.8+ also works for tools that only read files |
| make | GNU make | Linux only (firmware build). Windows uses the IDE's bundled `make` |
| pyserial | any | Only for `uart.py` and the boot check in `flash.py` (`pip install pyserial`) |
| Board | Efinix development kit with FTDI USB | Programming-cable driver installed (see `efinity-install`). On Linux: Efinity's USB rules (`sudo <efinity>/bin/install_usb_driver.sh`) and membership of the `dialout` group for the UART |

## Installation

The skills expect this folder at `agent-toolkit/` in the root of your FPGA project repository, and
they call the tools by that path (for example `agent-toolkit\tools\build.cmd` on Windows,
`agent-toolkit/tools/build.sh` on Linux).

### 1. Add the toolkit to your project

Copy the whole folder into your project as `agent-toolkit/` and commit it with the project. Reference
designs that ship with the toolkit, such as [EVSoC](https://github.com/Efinix-Inc/evsoc), already contain it.
`agent-toolkit/SOURCE.txt` records which toolkit version the copy is. To update, replace the folder's
contents with the newer version and run step 2 again.

### 2. Register the skills with your agent

Agents discover skills in `.claude/skills/` (Claude Code) and `.agents/skills/` (Codex and other
Agent Skills tools). `sync_skills.py` writes a small pointer file there for every toolkit skill:

```
python agent-toolkit\tools\sync_skills.py --write
```

Without `--write` it only checks and exits with 1 if any pointer is out of date. Pointers link to the
toolkit's own `SKILL.md`, so body edits apply at once. Re-run it only when a skill is added, renamed
or its description changes. Restart the agent session afterwards so it reloads the skill list.
Skills of your own in those folders are never touched.

Skills that belong to your project go in a `skills/` folder at the repository root
(`skills/<name>/SKILL.md`, `name` equal to the folder name). `sync_skills.py` makes pointers for
them too, so both agents find them from one copy.

### 3. Check the setup

Ask the agent to run **efinity-doctor**, or run the environment check yourself:

```
agent-toolkit\tools\env.cmd
```

On Linux, source the shell version instead:

```
. agent-toolkit/tools/env.sh
```

## Quick start

Typical prompts once the skills are registered:

| Ask the agent | Skills it uses |
|---|---|
| "Check this PC is ready for the Efinity flow." | `efinity-doctor` |
| "Build `<project-folder>` with app `<app>` and report timing." | `efinity-build`, `efinity-timing` |
| "Flash it and confirm it prints `Hello` on the UART." | `efinity-flash`, `efinix-uart` |
| "Create a new Ti60F225 project that blinks the LED from a lean Sapphire SoC." | `efinity-project-new`, `sapphire-app-new` |
| "Port this STM32 UART echo firmware to Sapphire." | `migrate-softcore`, `sapphire-qemu` |
| "Timing fails by 0.3 ns. What limits fmax?" | `efinity-timing`, `efinity-sta-tcl` |

The same steps work by hand from the project repository root:

```
agent-toolkit\tools\build.cmd <project-folder> <app>
agent-toolkit\tools\flash.cmd <project-folder> <app> --expect "Hello"
```

On Linux:

```
agent-toolkit/tools/build.sh <project-folder> <app>
agent-toolkit/tools/flash.sh <project-folder> <app> --expect "Hello"
```

`<app>` is the app's folder under `embedded_sw/<soc>/software/standalone/`, either by name (`gpioDemo`)
or with its category folder (`gpio/gpioDemo`). From Git Bash on Windows, prefix `.cmd` calls with
`cmd.exe //c` and use backslashes in the script path.

## Tools

All tools are in `tools/` and print one-line `PASS` / `FAIL` results with a non-zero exit code on failure.
Each Windows `.cmd` wrapper has a Linux `.sh` twin with the same arguments.

| Tool | Purpose |
|---|---|
| `env.cmd` / `env.sh` | Finds Efinity and the RISC-V IDE, runs Efinity's `setup.bat` / `setup.sh` and sets `EFX_PY`, `EFINITY_USER_DIR`, the toolchain `PATH` and `OPENOCD` |
| `efx.cmd` / `efx.sh` | Runs any toolkit `.py` with Efinity's Python and environment |
| `build.cmd` / `build.sh` | Sapphire SoC generation → `efx_run` → timing check → firmware `make` |
| `gen_soc.cmd` / `gen_soc.sh` / `gen_sapphire.py` | Generates the Sapphire SoC and BSP headlessly. `--set KEY=VALUE` changes SoC parameters, duplicate interrupt IDs are caught before generation, and `--upgrade` moves the SoC IP to the version this Efinity ships |
| `flash.cmd` / `flash.sh` / `flash.py` | Builds the combined bitstream + firmware image, flashes it (SPI Active or JTAG Bridge) and checks the UART boot banner. `--reboot` restarts from flash without writing; `--list-usb` lists boards |
| `templates.py` | Lists projects that can be cloned for a new design: device, SoC configuration, pins, PLLs, and what must be kept for boot |
| `trim_project.py` | Clones a project and trims pins, PLLs, clocks, IP and SDC in one call, with an optional lean SoC configuration |
| `soc_ports.py` | Groups the generated SoC's ports and writes an instance skeleton with JTAG wired and unused ports tied off |
| `reports.py` | Resource use and worst slack per clock |
| `timing.py` | Overall worst setup/hold slack, `PASS` / `FAIL` |
| `memmap.py` | Checks the SoC address map in `soc.h` against firmware headers |
| `uart.py` | Lists ports, finds the FPGA's port by its boot text, and runs capture, expect and send |
| `jtag_read.py` | Reads SoC registers over JTAG with the IDE's OpenOCD, for example to sample GPIO and prove an LED pattern |
| `qemu_test.cmd` / `qemu_test.sh` / `qemu_test.py` | Compiles and runs hardware-free C tests on QEMU with the IDE's RISC-V GCC. No board or PC compiler needed |
| `run_log.py` | Step timer, build/flash log and support bundle |
| `project.py` | Prints a project's name, device, family and SoC |
| `sync_skills.py` | Creates and updates the agent skill pointers in the parent repository |

Run any Python tool with `-h` for its options.

## Repository layout

```
skills/<name>/SKILL.md   one skill per folder (instructions only)
tools/                   scripts the skills run
tools/qemu/              QEMU 'virt' harness used by qemu_test.py
```

Generated output goes to the project's own `outflow/` and `.agent-cache/` folders. Add `.agent-cache/`
to your project's `.gitignore`.

## Tested configurations and known limitations

- Tested end to end (build, SPI Active flash, UART boot check) with Efinity 2026.1 and RISC-V IDE 2026.1 on the
  **Ti60F225 Development Kit**, using the [EVSoC](https://github.com/Efinix-Inc/evsoc) and
  [TinyML](https://github.com/Efinix-Inc/tinyml) reference designs.
- Tested end to end (SoC generation with `--upgrade`, build, JTAG Bridge flash, `--reboot`, UART boot check, GPIO
  read over JTAG) with Efinity 2026.1 and RISC-V IDE 2026.1 on the **Ti375C529 Development Kit** (hard Sapphire
  SoC), using Efinity's `efx_hard_soc` reference design and its `gpio/gpioDemo` app.
- The Linux `.sh` wrappers are tested on Ubuntu 22.04 against the Efinity folder layout, but not yet with a Linux
  Efinity install or a board attached to a Linux PC.
- Skills describe GUI steps (Interface Designer, IP Manager, Debugger) that the user performs; the agent prepares and checks them.

Please report problems, with the Efinity version, device and the tool's `FAIL` line, in the issue tracker of
the project you got the toolkit from, or to [Efinix support](https://www.efinixinc.com/support/).

## Contributing

Contributions are welcome. Please keep each change focused:

- **Skills**: one folder per skill, `name` equal to the folder name, and a single-line `description` that
  says what the skill does and when to use it. Cite the Efinix user guide section a step comes from.
- **Tools**: plain Python 3 standard library where possible; print `PASS` / `FAIL` lines and exit non-zero
  on failure.
- After adding or renaming a skill, run `tools/sync_skills.py` in a project that uses the toolkit to check
  the pointers.

## License

Licensed under the MIT License with the Efinix copyright notice and warranty disclaimer, the same terms as [EVSoC](https://github.com/Efinix-Inc/evsoc). See [LICENSE.txt](LICENSE.txt).

---

Efinix, Efinity, Titanium, Trion, Topaz and Sapphire are trademarks of Efinix, Inc. Other names may be
trademarks of their respective owners.
