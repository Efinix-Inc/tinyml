---
name: tinyml-project-workflow
description: "Pick, build and run an Efinix TinyML project or app (tinyml_hello_world or tinyml_vision on Ti60F225, Ti180J484, Ti375C529), or create a new app or FPGA project from the closest one. Use when asked to build, run or copy a TinyML demo, or when a TinyML build fails for a missing BSP, IP or setting."
---

# tinyml-project-workflow

Find the right TinyML project and app, get its prerequisites in place, and build it with the toolkit.
Background: family `README.md`, `docs/faq.md`; build rules: root `AGENTS.md` §3.

## Pick the target
1. **Family:** `tinyml_hello_world/<board>_tinyml_hello_world` for static input (`tinyml_soc.xml`);
   `tinyml_vision/<board>_<demo>` for camera and display (`edge_vision_soc.xml`).
2. **App:** list the folders with a `makefile` under `embedded_sw/<soc>/software/standalone/` (`<soc>` is
   `SapphireSoc` on Ti60/Ti180, `efx_hard_soc` on Ti375). Don't guess app names from the board.
3. If the request fits several targets and the choice changes the result, ask; otherwise take the obvious one.

## Build
1. Read the project `.xml` (device, Verilog version), `source/tinyml/`, the SoC `settings.json` and the app
   `makefile` first.
2. `agent-toolkit\tools\build.cmd <project> <app>` (skill efinity-build). It generates Sapphire and its BSP
   only; another IP missing on a fresh checkout (DMA, FIFOs, CSI-2, HyperRAM) must be generated in the IP Manager.
   Never write a BSP header or linker script by hand.
3. A firmware-only build needs `make all` and a non-empty `.bin` and `.elf`: the default target can pass
   without building. Keep `common/tinyml_standalone.mk`, `common/tinyml_lib.a`, the `.cc` sources and flags.
4. Flash and check the boot text (root `AGENTS.md` §3): skill efinity-flash.

## Create
- **New app on existing hardware:** copy the closest app on the same board, rename `PROJ_NAME`, keep
  `src/platform/`, `src/tensorflow/`, startup and model folders; multicore apps also need `smpInit_cc.S` and the
  nested model source globs. It can run any model the built accelerator and the CPU fallback support.
- **New FPGA project:** copy the matching board project (hello world or vision) without `outflow/` or IDE files.
  Check XML device, top module, `source/` lists, IP paths, `.peri.xml` and `.sdc` references; keep the top and
  interface names. Set Verilog to SystemVerilog2009 (`docs/faq.md`). Generate every IP in the new location.
- **New model files:** skill tinyml-model-deploy. Accelerator defaults per board:
  `skills/tinyml-model-deploy/references/board-defaults.md`.

## Report
Target, app, prerequisites found or missing, commands run and results. Name each level separately: source
inspected, firmware compiled, FPGA built with timing checked, run on the board. Hardware changes need the FPGA
build and routed timing; firmware loading alone never validates them. Keep timing-engine loop-cut warnings in
the report even when slack is positive. Missing toolchains or BSPs are unverified prerequisites, not source bugs.
For repeated runs, `skills/tinyml-project-workflow/references/reuse-and-capacity.md` says which step a change
makes you redo, and lists the four memory limits (analyzer arena, tensor arena, application RAM, boot copy).
