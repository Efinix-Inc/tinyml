---
name: tinyml-model-preflight
description: "Check a new or replaced TFLite model against a TinyML board before integrating it: input/output contract, operators and versions, firmware runtime support, the generator's analyzer and FPGA acceleration, then report gaps and recovery choices. Use when a user brings their own model or asks whether a model will run."
---

# tinyml-model-preflight

Find out whether a model can run on the selected board and what is accelerated, before anyone generates files,
ports operators or builds. This skill only inspects: it does not authorize ports, model changes or builds.
Background: `docs/model_conversion.md`, `docs/faq.md`.

## Steps
1. **Target.** The model file, the project and app it should run in, and the cores that run it.
2. **Contract.** Input and output shapes, types, quantization (scale, zero point), operator list and versions,
   custom operators and subgraphs:
   `py skills\tinyml-model-preflight\scripts\audit_model.py --model <m.tflite> --output .agent-cache\audit.json`
   (any Python 3 that has `ai_edge_litert` or `tensorflow`; Efinity's Python has neither, and the newest Python may have
   no wheel yet: 3.12 worked, 3.13 has a wheel, 3.15 did not. Setup: `py -0` lists the installed versions with the
   names `py` knows them by; use one of those, e.g. `py -3.13 -m venv .agent-cache\venv`, then
   `.agent-cache\venv\Scripts\pip install ai-edge-litert numpy`, and run the script with that `python`). If the user has them in
   another environment, add `--python-path <its site-packages>`; otherwise ask before installing (a virtual
   environment, never the global or Efinity Python). Normalization, colour order and output meaning come from the training
   code or the user, not from quantization numbers.
3. **Three support checks, kept apart:**
   - **Firmware runtime:** the app's resolver (`main.cc` / `src/model/`), parser and kernels in
     `src/tensorflow/` for each operator version and type. An `Add...` method that exists but isn't called is not
     support.
   - **Generator analyzer:** `tools\tinyml_generator\bin\tflite.exe <model> <in_par> <out_par> <axi_width>`
     (Linux `bin/tflite`) with the board's values from `skills/tinyml-model-deploy/references/board-defaults.md`.
     It prints the input and output shapes (`type: 9` is int8), one `<OPERATOR>:<n>` line per node (the number
     is not documented), then `*_mode` lines (1 = used), FIFO sizes and `cache_depth`. Save its full output; an
     analyzer failure does not prove the runtime lacks the operator.
   - **FPGA acceleration:** which operators the accelerator modes cover. Unaccelerated operators can still run
     on the CPU.
4. **Report** with `skills/tinyml-model-deploy/references/unsupported-layers.md`: operator and version, nodes,
   types and shapes, which check failed, evidence, impact, and the choices (wire up, port, CPU fallback,
   re-export, another model, analyzer workaround). Mark anything untested as unknown, and let the user choose.

## Traps
- Unexpected output rank or channel order, or reshape products at the end of the graph: skill
  tinyml-model-layout-repair, not an automatic transpose.
- The generator needs a fully integer-quantized model; a `.tflite` extension proves nothing.
- Don't reuse an earlier audit after the model, runtime or generator changed.
- Next steps: tinyml-runtime-port once the user picks a port, tinyml-model-deploy for generation.
