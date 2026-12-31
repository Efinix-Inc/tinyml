# AGENTS.md — Efinix TinyML

Efinix TinyML: quantized TensorFlow Lite Micro models on a Sapphire RISC-V SoC with the Efinix TinyML Accelerator on Titanium FPGAs. **Precedence:** user instructions → this file → `README.md`, `docs/` and Efinix documentation (§6) → general coding conventions.

## 1. Overview

- **Families:**
  - `tinyml_hello_world/`: static-input inference and profiling (top `tinyml_soc.xml`), no camera or display.
  - `tinyml_vision/`: camera → preprocessing → inference → display (top `edge_vision_soc.xml`, built on EVSoC).
- **Boards:** Ti60F225 (HyperRAM, MIPI DSI panel), Ti180J484, Ti375C529 (HDMI and dual-camera daughter cards on P1/P2, see `tinyml_vision/README.md`). There are no T120, Ti125 or `cam_single`/`cam_dual` projects here: never apply EVSoC board settings, flash layouts or branch rules to this repository.
- **SoC per board:**

| Board | Sapphire | IP settings | Firmware tree |
|---|---|---|---|
| Ti60F225, Ti180J484 | Sapphire RV32 | `ip/SapphireSoc/settings.json` | `embedded_sw/SapphireSoc/software/standalone/` |
| Ti375C529 | High-Performance Sapphire, 4 cores | `ip/EfxSapphireHpSoc_slb/settings.json` | `embedded_sw/efx_hard_soc/software/standalone/` |

- **Accelerator:** one TinyML core per accelerator channel. Ti60 and Ti180 use one channel; Ti375C529 uses up to four (`NUM_TINYML_CHANNEL_1`…`_4` in `source/tinyml/tinyml_defines.v`).
- **Cameras:** Raspberry Pi Camera v2 (IMX219) and v3 (IMX708); `src/platform/vision/camera.c` in each vision app detects which is connected over I2C. The `#define PICAM_VERSION 3` in `docs/faq.md` is stale: no code reads it.

```
TFLite model ─TinyML Generator─▶ tinyml_coreN_define.v (RTL)  +  <model>_model_data.h/.cc (firmware)
Camera ─MIPI─▶ preprocessing (crop, scale, RGB) ─DMA─▶ memory ─▶ TFLM interpreter on RISC-V
   └─ supported layers run on the TinyML Accelerator through custom instructions; the rest run on the CPU
Result ─▶ overlay (boxes, landmarks) ─DMA─▶ display (vision designs only)
```

## 2. Layout

Each project folder is a self-contained copy: do not consolidate folders or share code unless asked; search the same file in sibling projects before writing new code.

- **RTL:** top `tinyml_soc.v` or `edge_vision_soc.v`; accelerator in `source/tinyml/` (`tinyml_top.v`, `tinyml_accelerator.v`, `tinyml_accelerator_channels.v`, `tinyml_defines.v`, one `tinyml_coreN_define.v` per core). Pins and clocks in the project's `.peri.xml`.
- **Firmware app:** `embedded_sw/<soc>/software/standalone/<app>/src/`: `main.cc`, `model/` (model data, test inputs, setup), `platform/tinyml/accel_settings.cc` (per-hart accelerator enables), `tensorflow/` (bundled TFLM). Shared per board: `standalone/common/` (`tinyml_standalone.mk`, `tinyml_lib.a`, `smpInit_cc.S` on Ti375).
- **Apps:** hello world `tinyml_ad`, `tinyml_fl`, `tinyml_imgc`, `tinyml_kws`, `tinyml_pdti8`, `tinyml_ypd` on every board, plus `tinyml_mc_multi_model` on Ti375; each Ti60/Ti180 vision project has one app named after its model (`evsoc_tinyml_fl` face landmark, `evsoc_tinyml_pdti8` MobileNet person, `evsoc_tinyml_ypd` YOLO person); the Ti375 multicore demo has `evsoc_tinyml_mc` and the single-model `evsoc_tinyml_ypd`.
- **Tools and models:** `tools/tinyml_generator/` (generator, its `bin/` analyzer, example `model/`), `model_zoo/` (training and conversion notebooks), `docs/` (FAQ, model conversion, Ti375 single-core and `evsoc_tinyml_ypd` notes).

**Common tasks: where to start.** `tinyml-*` skills are TinyML's own, the others come from the toolkit (§7).

| Task | Start with |
|---|---|
| Run or build an existing demo, create a new app or project | Skill tinyml-project-workflow; skills efinity-build, efinity-flash |
| Check whether a new model will run, before integrating it | Skill tinyml-model-preflight; `docs/model_conversion.md` |
| Generate accelerator and model files, or swap a demo's model | Skill tinyml-model-deploy; `tools/tinyml_generator/README.md`. First check whether a sibling demo already fits the model |
| A model needs an operator the firmware runtime lacks | Skill tinyml-model-preflight, then tinyml-runtime-port |
| A model's output layout or export tail is wrong | Skill tinyml-model-layout-repair |
| Check inference results and measure Invoke time and FPS | Skill tinyml-inference-validation |
| Put a model behind the camera and draw its results | Skill tinyml-vision-integration |
| Accelerated or repeated runs give different results from software | Skill tinyml-cache-dma-coherence |
| Change accelerator modes, parallelism or cache, or compare them | Skill tinyml-accelerator-tuning |
| Use the four Ti375 cores, or run one model on the multicore design | Skill tinyml-multicore; `docs/Ti375C529_single_core_high-level.md` |
| Add your own custom-instruction accelerator | `docs/faq.md`; `ref_files/user_def_accelerator/` (Ti180, Ti375 hello world) |
| No boot message, hang or crash | Skills efinix-boot-debug, efinix-uart, sapphire-riscv-debug |
| FPGA compile: undefined macro `TML_C<N>_RS_MODE` | The define file came from an older generator (§4) |
| Change, add or upgrade an IP core, or change the external memory | Skills efinity-ip, efinity-external-memory (only when the user asks, §4) |
| Find what a pin connects to on a development kit | Skill efinix-board-pins (pin maps for the Ti180J484 and Ti375C529 kits and the camera and HDMI daughter cards); Ti60F225 has no pin map, so use the schematic PDF (`https://www.efinixinc.com/support/docsdl.php?s=ef&pn=TI60F225-BRD-SCHM`) |
| See signals inside the FPGA | Skill efinix-debug-core to add the Logic Analyzer, then efinix-debug-capture |
| An Efinix tool prints an error | Skill efinix-knowledge-base first, then efinity-messages |
| Look up a spec, pinout, register or IP setting in the Efinix documents | Skill efinix-docs (offline search of the Efinix documents and answered forum threads); without it, the guides in §6. It has little TinyML-specific content: for the TinyML flow, use this repository's `README.md` and `docs/` |

## 3. Build and validation

Never claim synthesis, compilation, timing closure, inference results or board tests succeeded unless you ran them, or report unmeasured performance figures. You cannot see the display: report it as unverified and use the board UART (115200 baud) as evidence, identified by its boot text, not by port number: `TinyML Setup...` (hello-world apps, Ti60/Ti180 vision apps), `Camera Setting...` (vision apps), `Core is Synced!` (`tinyml_mc_multi_model`). Tool versions are in `README.md` (Efinity 2026.1.132, RISC-V IDE 2026.1.0.7 for this release).

**Build and program with the toolkit** (§7). Windows uses the `.cmd` wrappers, Linux the `.sh` twins with the same arguments. They find Efinity and the RISC-V IDE themselves: do not run `setup.bat` by hand or search the drive. `<project>` is a project folder such as `tinyml_vision/Ti60F225_yolo_person_detect_demo`; `<app>` is an app folder name. From Git Bash, call the wrappers as `cmd.exe //c "agent-toolkit\tools\build.cmd" <project> <app>`.
1. **Build:** `agent-toolkit\tools\build.cmd <project> <app>` generates the Sapphire SoC and BSP, runs `efx_run`, checks timing and compiles the app (skill efinity-build). It generates only the Sapphire IP: on a fresh checkout, other IPs that are missing must be generated in the IP Manager. SoC only: `agent-toolkit\tools\gen_soc.cmd <project>`.
2. **Firmware only:** a firmware change on unchanged hardware needs only the app build; a changed `tinyml_coreN_define.v`, RTL, `.peri.xml` or IP needs the FPGA build and timing check too. A firmware-only build never validates changed hardware.
3. **Program:** `agent-toolkit\tools\flash.cmd <project> <app> --expect "<boot text>"` writes bitstream and firmware (SPI Active on Ti60, JTAG Bridge on Ti180 and Ti375) and checks the boot text (skill efinity-flash). The firmware offset comes from the generated bootloader; Ti375C529 vision designs use `0x500000` (`docs/faq.md`). Never use an EVSoC erase size here.
4. **Clean up:** inspect `git status` and diffs before reverting anything; restore only files a tool changed by itself, such as `settings.json` or the project `.xml` rewritten by a newer Efinity.

Background, for when a tool fails or the user builds by hand:
- TinyML RTL needs Verilog version **SystemVerilog2009** in the project settings (`docs/faq.md`); a new project defaults to Verilog 2001 and fails.
- Firmware builds with the app's `makefile` and `make all` against the generated BSP. The default target can succeed after only creating folders: require a non-empty `.bin` and `.elf`. Keep the `common/tinyml_standalone.mk` include and `tinyml_lib.a`. The include `riscv64-unknown-elf.mk` is the toolchain name, not proof of a 64-bit CPU.
- The generated BSP is not in the repo. Do not search for it or write `bsp.h`, `soc.h` or linker scripts by hand: generate the SoC.
- Never run Efinity's `python311\bin\python.exe` directly; run toolkit tools and skill scripts with `agent-toolkit\tools\efx.cmd <script>.py` (Linux `efx.sh`).

## 4. Rules

**HW/SW consistency** (RTL and firmware build separately; nothing warns when they drift)
- **Accelerator configuration:** each `source/tinyml/tinyml_coreN_define.v` must come from the generator for the model and CPU ID that runs on core N; regenerate rather than edit parallelism or FIFO macros by hand. Exception: core 0 of `Ti375C529_tinyml_hello_world` ships a wider define that matches no single model; keep it unless you replace core 0's model (skill tinyml-model-deploy, Traps). The active channel count in `tinyml_defines.v`, the CPU IDs, the AXI width and the harts that run inference must agree.
- **Firmware readback:** `src/platform/tinyml/accel_settings.cc` reads what the hardware has. Its per-hart override (`override_flag` with `*_en = 0`) can turn acceleration off for a software baseline; it cannot add hardware that was not built. Keep the per-hart initialization order (hart 0 first).
- **Reshape macro:** the RTL reads `` `TML_C<N>_RS_MODE `` (`tinyml_accelerator.v`). Generators before this release wrote `TML_C<N>_RESHAPE_MODE`: a define file that has it came from an older generator, so regenerate it with this repository's generator (or rename the line, keeping its value) and tell the user.
- **Model changes** can change the input type, quantization, normalization, shape, resolver operators, tensor arena size and postprocessing. Validate static inference in a hello-world app before putting a new model behind the camera.
- **Vision changes:** trace camera format, frame size, scaling, RGB/grayscale packing, DMA lengths, buffer addresses and display output in the selected project. Take addresses, clocks and pins from that project, never from another board. Two parts are RTL, so changing them needs an FPGA build: the input colour format (`parameter RGB2GRAYSCALE` in `edge_vision_soc.v`, `"ENABLE"` only in the MobileNet demos) and the YOLO demos' hardware box drawing (Ti60/Ti180: `source/display/box_annotator`, fed through `BBOX_CMD_ADDRESS` in `main.cc`; Ti375: `source/display/annotator/Annotator.v`, fed from `YOLO_BOX_CMD_OFFSET`).
- **Analyzer vs shipped settings:** the generator's analyzer reports what a model could use; the shipped demos switch some of it off to fit (Ti60 YOLO: analyzer `add_mode:1`, `lr_mode:1`, `cache_depth:1190`; shipped ADD and LR `DISABLE`, cache 512). Keep the reference demo's modes and cache depth unless the user asks for more and the build fits. Regenerating can also change FIFO macros against a shipped file (Ti180 YOLO ships `FILTER_FIFO_A 375`, the generator gives 200): the generator's value wins.
- **Custom instructions:** the function ID is 10 bits; IDs with MSB 0 belong to the TinyML accelerator, user accelerators use MSB 1 (`docs/faq.md`).
- **Multicore (Ti375):** accelerator channel count and active firmware harts are separate settings. The Ti375's hardened SoC always has four harts; its `settings.json` only switches the custom-instruction interfaces (`INTF_CI_0`…`_3`). Give each concurrently running interpreter its own arena and input/output buffers.

**Generated and tool-managed files**
- Do not hand-edit generated IP or BSP output; change the IP settings and regenerate. Do not reconfigure IPs other than Sapphire unless asked.
- Keep the bundled TFLM sources and `common/tinyml_lib.a` unless the task changes them. A new app starts as a copy of the closest app on the same board, with its makefile and startup files.
- The generator (`generate.py` or its GUI) deletes and recreates `output/<model>_core<N>/` on every run: copy hand edits out first.

**Never**
- Invent register addresses, clock frequencies, accelerator settings, timing values or pin assignments; take them from the project files or the guides in §6.
- Change a user's requested mode, parallelism, cache or model silently to make something fit or pass: report the conflict and let the user choose.
- Commit bitstreams, `build/`, Efinity `outflow`, generator `output/` or IDE files (`.metadata`, `ideconfig.properties`). Model data, test inputs, bootloader `.hex` files under `ref_files/` and `tinyml_lib.a` are intentional repository files. Check `git status` before committing.
- Commit project `.xml` changes caused only by opening in a newer Efinity.

## 5. Workflow

1. **Reuse first.** Before adding RTL, firmware, model code or helpers, search the other apps, the same file in other project folders and `model_zoo/`, and extend what exists.
2. **Scope.** Pick the family, board and app from the request; ask only when several fit and the choice changes the result. List every affected file (RTL, core definitions, model files, firmware). Change only the projects asked for.
3. **Order.** Model check → generation → static inference (hello world) → camera integration. Any change to `source/tinyml/` means checking the firmware and rebuilding the FPGA.
4. **Verify and report:** build only if the toolkit finds Efinity (`agent-toolkit\tools\env.cmd` reports it) or the user gave its path; keep scratch files in `.agent-cache\`. Report what changed and, separately, what was inspected, compiled, built with timing, and measured on the board (UART), with the commands you ran.
5. **Answer briefly:** point to the guide or section and list only the steps, traps and gaps it leaves out; do not restate its tables, and do not cite this file as a source.

## 6. References and escalation

When unsure, read in this order: the family `README.md`, `docs/faq.md`, the relevant guide below (through the efinix-docs search when it is installed), then the repository; then ask the user. If sources disagree (code vs README vs guide), report the discrepancy and cite each source instead of picking one silently. Known ones: `tools/tinyml_generator/README.md` names the outputs `output/<model>/<model>.cc`, the code writes `output/<model>_core<N>/<model>_model_data.cc`; the same README still calls the reshape option `RESHAPE_MODE`, the GUI and define files call it `RS_MODE`; `tinyml_hello_world/README.md` lists core 1–3 of `tinyml_mc_multi_model` as face landmark, MobileNet and ResNet, while `main.cc` runs face detection, face landmark and face landmark; `docs/faq.md`'s `PICAM_VERSION` is unused (§1); `docs/Ti375C529_single_core_high-level.md` calls itself firmware-only but lists hardware changes, shows two `HART_COUNT` values, doesn't say to comment out `NUM_TINYML_CHANNEL_4`, and its image links only work from the copy in `tinyml_vision/Ti375C529_multicore_demo/`; `docs/Ti375C529_evsoc_tinyml_ypd.md` speaks of one accelerator while the project builds four channels; `tinyml_vision/README.md` lists single-core examples only for Ti60/Ti180.

**Documentation search first, PDF second.** For every Efinix guide link in this repository (below, in `docs/`, in the READMEs and in the skills): if the efinix-docs documentation search is installed, search it first and open the PDF only when the search doesn't answer. If it isn't installed, open the PDF; skill efinix-docs can install the search with the user's agreement. Board schematics are not in the search: use the pin maps (skill efinix-board-pins) or the schematic PDF. The links below always open the latest version of each guide. Open only the guide the task needs, and say which version you used.
- [Edge Vision SoC User Guide (UG-EVSOC)](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EVSOC): hardware setup for Ti60/Ti180, combining bitstream and firmware in flash
- [Sapphire RV32 SoC User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=SAPPHIREUG) (Ti60, Ti180)
- [High-Performance Sapphire RV32 SoC Data Sheet](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=SAPPHIREHPBDS) (Ti375C529 hardened SoC: address map, boot flow, custom-instruction interface)
- [Efinity Software User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE)
- [Efinity RISC-V Embedded Software IDE User Guide](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE)
- Development kit guides: [Ti60F225](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=TI60F225-DK-UG), [Ti180J484](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=TI180J484-DK-UG), [Ti375C529](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=TI375C529-DK-UG)
- [TensorFlow Lite Micro](https://github.com/tensorflow/tflite-micro) for operators the bundled runtime lacks (skill tinyml-runtime-port)

**When the repository, the guides and the toolkit don't answer it**, tell the user where to go rather than guessing:
- TinyML design or generator problems and a wrong `tinyml-*` skill: [TinyML GitHub issues](https://github.com/Efinix-Inc/tinyml/issues).
- A wrong shared skill or toolkit tool (anything under `agent-toolkit/`): [agent-toolkit GitHub issues](https://github.com/Efinix-Inc/agent-toolkit/issues).
- Efinity, IP, device or board questions: search efinix-docs first when it is installed (it holds the forum threads Efinix staff have answered), then [Efinix support](https://www.efinixinc.com/support/) and the [Efinix forum](https://forum.efinix.net/) (needs an Efinix account).
- For a support request, offer to collect the logs and changed files: `agent-toolkit\tools\efx.cmd run_log.py bundle --out .agent-cache/repro.zip --files <files>` (Linux `efx.sh`). Never include anything the user hasn't agreed to share.

## 7. Agent toolkit and TinyML skills

- **Two sets of skills.** `agent-toolkit/` is the shared Efinix toolkit (skills and tools), a Git submodule of [agent-toolkit](https://github.com/Efinix-Inc/agent-toolkit) whose commit is recorded in this repository. If `agent-toolkit/` is empty, the clone was made without submodules: run `git submodule update --init`. `skills/` holds TinyML's own `tinyml-*` skills, with their references and helper scripts. `.claude/skills/` and `.agents/skills/` hold pointers to both.
- **Session start, every session:** Claude Code runs the sync itself through the `SessionStart` hook (`.claude/settings.json` runs `.claude/hooks/sync_skills.sh`, which uses the first working Python 3, else the toolkit's `efx.cmd` / `efx.sh`); its `SYNC ...` line appears in your context; don't run it again. If no `SYNC` line is in your context (a subagent, or hooks off), run it once yourself. Other agents (Codex): run `bash .claude/hooks/sync_skills.sh` from the repo root (on Windows without bash: `agent-toolkit\tools\efx.cmd sync_skills.py --write`). It checks every pointer in `.claude/skills/` and `.agents/skills/` against `agent-toolkit/skills/` and `skills/` and fixes what is missing, stale or removed (`SYNC OK` = nothing to do). This is the only allowed edit to `.claude/` and `.agents/`. If the sync prints `SYNC FIXED`, tell the user what changed; if it also says to restart, ask the user to restart the session. Mid-session, when the user says `resync skills`, run the command yourself. When `agent-toolkit/` moves to a newer commit, or a `tinyml-*` skill is added, renamed or its description changes, the sync rewrites pointers: commit them in the same change, never revert them.
- **Read-only unless the user asks otherwise:** `agent-toolkit/` (moved to a newer toolkit commit only with `git submodule update --remote agent-toolkit`, never edited in place), `.claude/`, `.agents/`. If a toolkit skill or tool is wrong, work around it, tell the user what was wrong, and point them to the issue tracker (§6).
- **`skills/` belongs to TinyML:** when a change alters a procedure a `tinyml-*` skill describes (files, generator outputs, board defaults, timing records), update the skill in the same change. New TinyML skills go in `skills/<name>/SKILL.md` with a `tinyml-` name equal to the folder; then run the sync.
- Where a toolkit skill covers a step, use its tools, not hand-written commands.
