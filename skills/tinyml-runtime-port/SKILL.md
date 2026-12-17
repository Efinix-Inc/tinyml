---
name: tinyml-runtime-port
description: "Add a missing operator registration, parser, kernel or typed case to a TinyML app's bundled TensorFlow Lite Micro runtime, only after the user has chosen that fix, keeping accelerator hooks and tinyml_lib.a linkage. Use when preflight found an operator the firmware runtime lacks and the user picked a port."
---

# tinyml-runtime-port

Make the app's runtime run an operator case it lacks, with the smallest change and proof that it works. Only
after the user selected this fix (`skills/tinyml-model-deploy/references/unsupported-layers.md`); a general
"make it work" request is not that choice. Evidence required: `skills/tinyml-runtime-port/references/port-validation.md`.

## Steps
1. **Bound it.** From preflight: model hash, operators, versions, types, options and nodes. Split the gaps into
   missing resolver/parser wiring, missing kernels, and unsupported versions or types. List the files to change
   before editing (`src/tensorflow/`, the app's resolver in `main.cc` or `src/model/`).
2. **Source.** Wiring only: register what the bundled runtime already has. A kernel: port from
   [TensorFlow Lite Micro](https://github.com/tensorflow/tflite-micro): pin the commit and files, keep the license,
   compare the APIs with the bundled fork and port only what is needed. Never replace the runtime as a whole, and
   don't assume upstream covers every case of the operator.
3. **Implement.** Match registrations, Prepare checks, Eval types and options, and shape and bounds checks to the
   real operator cases. Return an error for unsupported cases, and make sure Invoke can't run after a failed
   Prepare. Keep per-hart state, the software-disable behaviour and the accelerator hooks.
4. **Test on the PC first.** Fixtures from the real node parameters plus edge and rejection cases, goldens from an
   independent reference (`scripts/prepare_abs_fixtures.py` is an example for a quantized elementwise operator).
   Compile the changed kernels with the board's compiler and flags before the full app build. QEMU (skill
   sapphire-qemu) is software evidence only, not Sapphire or accelerator evidence.
5. **Then the full model:** static output in a hello-world app, then accelerated and live checks (skill
   tinyml-inference-validation). For stage timings, add the UART timing records
   (`skills/tinyml-model-deploy/references/runtime-metrics.md`).

## Traps
- Software fixtures pass but accelerated or repeated runs differ: skill tinyml-cache-dma-coherence before blaming
  the arithmetic, and don't wrap whole loops with interrupts disabled.
- A port doesn't fix the generator's analyzer or add FPGA acceleration.
- Report changed files, upstream commit, reference hashes, test coverage, arena and image size changes, gaps.
