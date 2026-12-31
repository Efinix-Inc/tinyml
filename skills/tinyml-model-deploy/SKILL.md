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
1. **Generate**, once per model and core, with this skill's script. It runs the generator's own Open and Generate code
   without showing the window (example: Ti375 core 0):
   `agent-toolkit\tools\efx.cmd skills\tinyml-model-deploy\scripts\generate.py <model.tflite> --axi 128 --in-par 16 --out-par 4 --cache 8192 --multicore --cpu-id 0`
   Leave out `--multicore --cpu-id` for a single-core board. The script starts from the analyzer's modes, so also turn
   off the ones the reference demo turned off to fit (its `source/tinyml/tinyml_core<N>_define.v`), one `--mode` each:
   Ti60 YOLO needs `--mode ADD_MODE=DISABLE --mode LR_MODE=DISABLE`. If the user
   prefers the window: Efinity's `setup.bat` (Linux `source setup.sh`), then `python3 tinyml_generator.py` from
   `tools/tinyml_generator/`; tell them the settings and have them check the CPU ID before each Generate.
2. **Check the output** in `output/<model>_core<N>/` under `.agent-cache/tinyml-generator/` (the script; `--out` changes
   it) or under the folder the GUI was started from. Compare the script's `SETTINGS` line with what you wanted. Files:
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
- Regenerating deletes and recreates `output/<model>_core<N>/`: copy hand edits out first.
- Driving the generator from your own script on Windows: set `QT_QPA_PLATFORM=windows`, never `offscreen` (Efinity's
  Python ships only that plugin), and never call `.show()`. `generate.py` does both.
- Modes the analyzer reports as unused are greyed out and stay `DISABLE`, even if the reference demo has them on: the
  model doesn't need them. The analyzer says nothing about `RS_MODE` (reshape), so it stays `STANDARD`; set it to
  `DISABLE` only after checking that the model has no reshape.
- `Ti375C529_tinyml_hello_world` ships a core 0 define that matches no single model, so that one bitstream can
  run several apps: it takes the largest value each example model needs (FIFO 1404 from face landmark, filter FIFO 200
  from YOLO, fully connected 640 from the autoencoder) with all modes on. Regenerating it for one model is correct for
  that model only: the YOLO
  version (224) ran `tinyml_ypd` and `tinyml_mc_multi_model` correctly, but don't expect other core 0 models to fit.
- Never edit parallelism or FIFO macros by hand, or copy them from another model: regenerate. A regenerated
  FIFO value can differ from the shipped file for the same model (Ti180 YOLO `FILTER_FIFO_A` 375 vs 200):
  the generator's value wins.
- Standard and Lite modes are exclusive per layer. A board default doesn't prove the new model's cache or
  resource fit: only the analyzer, synthesis and timing do.
- The same model on several cores: link one model-data `.cc`, or duplicate symbols collide.
- Allocation error: check the tensor arena. Linker region error: check the application region and physical
  memory before regenerating the SoC; never patch a generated linker script.
- Analyzer crashes, capacity limits or incomplete analysis: `references/analyzer-recovery.md`.
- The demos print only `Inference time` lines (one total; or front layers, Yolo layer and total; or, for the hello-world
  face landmark app, front layers and output layer). For
  preprocessing, Invoke time and FPS and postprocessing per frame, add the `TML_PERF` records in `references/runtime-metrics.md`.
