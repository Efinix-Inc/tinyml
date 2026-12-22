---
name: tinyml-model-deploy
description: "Generate TinyML accelerator definitions and model data with tools/tinyml_generator for a TFLite model, and install them into an existing or new TinyML project and app, then validate static inference. Use when replacing a demo's model, adding a model to a new app, or regenerating tinyml_coreN_define.v."
---

# tinyml-model-deploy

Turn a checked model into `tinyml_coreN_define.v` and `<model>_model_data.h/.cc`, put them in the right
project and app, and prove the result in software before the camera. Background:
`tools/tinyml_generator/README.md`, `docs/faq.md`; detailed mapping and workflows:
`skills/tinyml-model-deploy/references/project-integration.md`.

## Before you start
- Check the sibling demos first: another project on the same board may already run this kind of model (for
  example `Ti60F225_mobilenetv1_person_detect_demo` for a 96×96 grayscale person classifier). If so, offer it
  to the user before converting the demo they named.
- Run skill tinyml-model-preflight first for a new model. Unsupported operators need the user's choice of
  recovery before you port or change anything (`references/unsupported-layers.md` in this skill).
- Settings: CPU ID and AXI width from the target hardware; Standard parallelism and cache from the board's
  reference demo (`references/board-defaults.md`; helper `scripts/read_board_profile.py`). The user's explicit
  settings win. Keep the reference's modes and cache depth even where the analyzer reports more (root
  `AGENTS.md` §4). For a firmware-only task, keep the existing bitstream's settings and say if the model needs more.

## Steps
1. **Generate.** The generator is a GUI (Qt) app that the user runs in their own terminal, as its README says:
   Efinity's `setup.bat` (Linux `source setup.sh`), then `python3 tinyml_generator.py` from
   `tools/tinyml_generator/`. You don't start it. Tell them
   the settings to enter (model, CPU ID, AXI width, modes, parallelism, cache) and check the visible CPU ID before
   each Generate. Generate once per model and core.
2. **Check the output** in `output/<model>_core<N>/` under the folder the GUI was started from:
   `tinyml_core<N>_define.v`, `<model>_model_data.h`, `<model>_model_data.cc` (the README's older names are
   wrong). The model stem must be a valid C identifier: the symbols `<model>_model_data` and
   `<model>_model_data_len` come from it.
3. **Install.** Define file to `<project>/source/tinyml/`; model files to the app's `src/model/` (or its
   per-model subfolder). Update the include and the `tflite::GetModel(...)` symbol, the resolver operators, the
   arena size, the test input and the postprocessing for the new model. Check the makefile's model globs.
   Keep other cores' definitions and models.
4. **Build.** A changed define file means an FPGA build and timing check, then the firmware; model data alone on
   unchanged hardware needs only the firmware (skill tinyml-project-workflow).
5. **Validate static inference** in a hello-world app: software first (per-hart override in
   `src/platform/tinyml/accel_settings.cc`), then accelerated, against a reference for the same input (skill
   tinyml-inference-validation). The hello-world accelerator is configured differently from the vision demos
   (Ti60: 4×1, all modes, cache 1024 vs 8×1, cache 512), so its accelerated result checks the model, not the
   vision configuration: say so, or install the new define in the hello-world project and rebuild it too. Only
   then integrate with the camera (skill tinyml-vision-integration).

## Traps
- Regenerating in the GUI deletes and recreates `output/<model>_core<N>/`: copy hand edits out first.
- Running the generator headless on Windows: use efx.cmd with QT_QPA_PLATFORM=windows, never offscreen (Efinity's Python      ships only the windows plugin), and never call .show().
- Never edit parallelism or FIFO macros by hand, or copy them from another model: regenerate. A regenerated
  FIFO value can differ from the shipped file for the same model (Ti180 YOLO `FILTER_FIFO_A` 375 vs 200):
  the generator's value wins.
- Standard and Lite modes are exclusive per layer. A board default doesn't prove the new model's cache or
  resource fit: only the analyzer, synthesis and timing do.
- The same model on several cores: link one model-data `.cc`, or duplicate symbols collide.
- Allocation error: check the tensor arena. Linker region error: check the application region and physical
  memory before regenerating the SoC; never patch a generated linker script.
- Analyzer crashes, capacity limits or incomplete analysis: `references/analyzer-recovery.md`.
- The demos print only total inference time (`Inference time: <n>ms`). For preprocessing, Invoke time and FPS and
  postprocessing per frame, add the `TML_PERF` records in `references/runtime-metrics.md`.
