# Generate TinyML files and integrate them into projects

Use this reference when asked to generate configs/model data, replace a model, create a TinyML FPGA project or create an embedded software app. All repository paths are relative to the TinyML root. Resolve the source `.tflite`, target board, destination project/app and intended CPU IDs from the request and available files before overwriting anything. If these are unspecified, guidance can be prepared, but do not choose an arbitrary model or overwrite a demo to demonstrate the workflow.

## Select the workflow

| Requested outcome | Hardware work | Firmware work |
|---|---|---|
| Replace config/model in an existing design | Integrate selected generated core definition if accelerator configuration changes; rebuild FPGA | Replace the selected model files and update model setup; rebuild app |
| Create an embedded software app for an existing bitstream | Inspect existing capabilities; hardware changes only if required and in scope | Copy a matching TinyML app, generate/install model data and update model setup |
| Create a new FPGA project | Copy a matching board/family template, integrate definitions, check project references, generate IPs and build FPGA | Create/adapt the selected TinyML app against that project's generated BSP |

Changing model data alone does not automatically require a different accelerator configuration. For an app targeting an existing bitstream, assess hardware readback, supported acceleration and software fallback first. Generating a new definition file does not change the programmed hardware. If the required model cannot run with the existing capabilities, identify the hardware change before claiming firmware-only completion.

## Generate the files

First resolve board/design-derived Standard parallelism and requested cache settings using [board defaults](board-defaults.md). This applies to every target, including Ti60, Ti180, Ti375 and future demos; inspect each selected core for multicore. These generation inputs are separate from model-dependent FIFO sizing. Respect explicit user overrides and an existing-bitstream contract.

The generator in this repository is a GUI (Qt) application. `skills/tinyml-model-deploy/scripts/generate.py` runs it from the command line without its window (SKILL.md step 1). A user who prefers the window runs `python3 tinyml_generator.py` from `tools/tinyml_generator/` after Efinity's `setup.bat` (Linux `source setup.sh`): tell them the exact settings to enter. Its analyzer can be run on its own from the command line for checks: `tools/tinyml_generator/bin/tflite.exe <model> <in_parallel> <out_parallel> <axi_width>` (Linux `bin/tflite`) prints the input/output shapes (`type: 9` is int8), one `<OPERATOR>:<n>` line per node, the `*_mode` lines (1 = used), FIFO sizes and `cache_depth`. The shipped demos turn off some modes the analyzer reports and use their own cache depth: keep the reference's choices unless the user asks for more.

When the selected reference enables cache, enter its requested depth and validate it for the new model and modes. Report blocked support and obtain a recovery choice instead of silently dropping that default. Unreported modes stay disabled; inspect the actual model rather than assuming support.

**Reshape macro.** `source/tinyml/tinyml_accelerator.v` reads `` `TML_C<N>_RS_MODE ``, which this generator writes. A define file with `TML_C<N>_RESHAPE_MODE` came from an older generator: regenerate it, or rename that line keeping its value, and tell the user.

For either route, select a fully integer quantized `.tflite`, CPU configuration/ID, AXI width, modes, parallelism and cache from the target hardware/model. Verify the visible CPU ID before each Generate action and record the settings used. Generate separately for each model/core combination; renaming core 0's file does not configure another core because macros embed the ID.

Let `<stem>` be the input model filename without `.tflite` and `<N>` the selected CPU ID. Output is under `.agent-cache/tinyml-generator/` with `generate.py`, or under the folder the GUI was started from:

```text
output/<stem>_core<N>/
  tinyml_core<N>_define.v
  <stem>_model_data.h
  <stem>_model_data.cc
```

`dump_model()` derives `<stem>_model_data` and `<stem>_model_data_len` directly from the filename. Use a stem matching `[A-Za-z_][A-Za-z0-9_]*` so it produces valid C/C++ identifiers. The model-data symbols do not include the CPU ID. When the same model is used on multiple cores, reuse a single model definition or follow the existing app's explicit naming scheme; linking duplicate generated `.cc` definitions causes symbol collisions.

Generation replaces the entire selected `output/<stem>_core<N>` directory. Preserve hand-edited contents beforehand. Inspect generated outputs and record the input hash and settings; the generator does not create a complete FPGA or app project.

## Map output files to the destination

| Generated artifact | Destination |
|---|---|
| `tinyml_core<N>_define.v` | `<project>/source/tinyml/tinyml_core<N>_define.v` |
| `<stem>_model_data.h` | `<project>/embedded_sw/<soc>/software/standalone/<app>/src/model/`, or its existing per-model subdirectory |
| `<stem>_model_data.cc` | Same model directory as the generated header |

`<soc>` is `SapphireSoc` on Ti60/Ti180 and `efx_hard_soc` on Ti375. These files do not replace `tinyml_defines.v`, the accelerator RTL, `src/platform/tinyml/tinyml.h`, the app makefile or the generated BSP.

Compare destination contents first. Replace only the selected core definition and model pair. Update the model header include and `tflite::GetModel(...)` argument or the app's model initialization wrapper to use the generated symbol. Ensure source globs compile the new `.cc`. Stop compiling the superseded model only after checking its callers; keep other models used by other harts. Update resolver operations, arena size, quantized input and output interpretation for the actual model.

## Existing-project replacement

Keep the target board/project identity. If a generated core definition changes, verify `tinyml_defines.v` channel selection, `tinyml_accelerator_channels.v` includes/mask, XML/source-list coverage and AXI connectivity. Rebuild the FPGA and check timing for hardware changes, then use the corresponding bitstream with the rebuilt firmware. Loading only new firmware cannot validate a changed hardware configuration.

If only model data changes and existing acceleration/fallback supports the new model, build and validate the firmware against that existing bitstream. Report which bitstream/configuration was used for the result.

## New embedded software app

Copy the closest TinyML app from the selected board's `software/standalone/` into the requested new app folder; update `PROJ_NAME` and any app-specific paths. Keep its TFLM implementation, platform code, `tinyml_standalone.mk`, `tinyml_lib.a`, compiler flags and startup. For multicore apps retain required SMP startup and nested model source globs.

Install generated model data using the mapping above. The app uses the board project's existing generated BSP; generating a model does not generate that BSP. Generate the matching Sapphire IP first if the BSP is absent. Do not overwrite shared `common/` or `bsp/` while adding an app. Import the new folder through the IDE's Efinix Makefile Project flow when IDE integration is requested; inspect regenerated debug launch configurations for the intended hart setup.

## New FPGA project

For a multicore request, first establish the workload and read the `tinyml-multicore` skill when available. Independent inference jobs require per-hart mutable inference state; four cores do not automatically divide a single inference. Check aggregate hardware and memory requirements before committing to four accelerator instances.

Use the closest existing TinyML board/family project as the template: hello-world for static input, vision for a camera/display pipeline. Copy source/configuration inputs into the requested destination and omit generated build/IDE output. Keep original top-module and peripheral interface names unless renaming is part of the request; a new directory can retain a valid `tinyml_soc` or `edge_vision_soc` top.

Verify XML device, top module, relative design paths, `source/source.f`, IP settings, `.peri.xml` and SDC references resolve inside the new project or to intentional dependencies. If renaming project files, update their references together. Preserve the template's board pins, clocks and AXI width for the same board. Porting to another board requires its actual hardware constraints and SoC/memory configuration; generated model files do not provide those settings.

Integrate core definitions and create/adapt the embedded app as above. Generate all included IPs, including the appropriate Sapphire variant and BSP, in the new project location. Build the FPGA and firmware; check timing and static inference before adding or validating the camera pipeline.

## Completion evidence

Report input model/hash, target project/app, CPU IDs and chosen generation settings, source-to-destination file mapping, model symbol changes and any hardware rebuild required. Distinguish files generated, files integrated, firmware built, FPGA built/timing checked and inference verified. If only guidance was requested, deliver the guidance without claiming generation or creating an arbitrary project.

For a generator-only request, preserve outputs separately and stop before project integration or builds. Report current generator/analyzer hashes, selected parameters, output byte validation and any compatibility mapping actually required. Keep generation results separate from compilation, inference and board validation.
