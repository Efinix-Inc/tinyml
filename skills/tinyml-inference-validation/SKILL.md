---
name: tinyml-inference-validation
description: "Check TinyML inference results and performance on any board: software vs accelerated outputs on the same input, saved references, repeated live camera frames, and the UART stage timings (preprocessing, Invoke time and FPS, postprocessing). Use after integrating a model, porting an operator or changing the accelerator."
---

# tinyml-inference-validation

Prove that inference is correct and measure it, with evidence another person can recheck. Decide the scope
first (saved evidence, PC, board static, live camera); don't program or restart a board to review saved logs.
Failure recovery and reuse rules: `skills/tinyml-inference-validation/references/acceptance.md`.

## Reference
1. Record the model hash, the exact quantized input bytes, layout and preprocessing, output shapes, types and
   quantization, and the tolerance. The reference must be computed for this model and this input.
2. Compare raw tensors in full, not just a PASS line or a hash:
   `agent-toolkit\tools\efx.cmd skills\tinyml-inference-validation\scripts\compare_tensors.py --reference <golden.bin> --actual <actual.bin> --dtype int8 --output .agent-cache\cmp.json`.
   Add `--reference-input` and `--actual-input` to check the inputs match. Tolerances default to zero; set
   `--atol`/`--rtol` only with a reason from the model.

## Software vs accelerated
1. Read back what the hardware has and compare it with the generated `tinyml_coreN_define.v` (core, modes,
   parallelism, AXI width, cache).
2. Software baseline: in `src/platform/tinyml/accel_settings.cc` set `override_flag` and every relevant `*_en`
   to 0 for the hart. Keep the init order; restore the real settings afterwards.
3. Copy the input outside the tensor arena, run software, save the output, restore the input and check it is
   unchanged, then run accelerated. Invoke may overwrite its input buffer.
4. Live camera: pin one completed frame, compare accelerated with software on that frozen frame for several
   samples, and check that frame counters and input hashes change between frames. Report stability as an
   observation over the time you watched, not a guarantee.

## Timing
- The shipped demos print only `Inference clock cycle (hex)` and `Inference time` lines in ms (cycles divided by
  `SYSTEM_CLINT_HZ`): one total; or `(front layers)`, `(Yolo layer)` and `(Total)`; or, in the hello-world face
  landmark app, `(front layers)` and `(output layer)`. When stage timings
  are asked for, add one `TML_PERF` record per inference: preprocessing,
  Invoke time, Invoke FPS, postprocessing, plus the core ID when several run
  (`skills/tinyml-model-deploy/references/runtime-metrics.md`). Use the BSP's timer frequency, and keep UART
  printing outside the timed regions.
- Check a raw (binary) UART capture of `TML_PERF` records:
  `agent-toolkit\tools\efx.cmd skills\tinyml-inference-validation\scripts\check_metrics.py --uart <capture.bin> --output .agent-cache\metrics.json`.
  Multicore: add `--expected-cores 0 1 2 3 --required-mode accelerated`. Known timer: add `--expected-timer-hz`
  with `timer_hz` and `invoke_ticks` in the records. Missing timings can't be rebuilt from a boot banner.
- UART capture and flashing: skills efinix-uart and efinity-flash. For `check_metrics.py` and `tensor_frames.py` use the
  exact-byte file `.agent-cache\uart-<port>.bin`, not the `.log`. The record and tensor-dump formats the firmware must
  print are in `runtime-metrics.md` above.

## Traps
- A trap or mismatch after an earlier success line is still a failure.
- Keep raw and escaped captures, failed attempts and exact artifacts.
- A lost capture means re-observing or rebooting (`flash.cmd --reboot`), not reflashing.
- Mismatch only when accelerated or repeated: skill tinyml-cache-dma-coherence.
- Self-test for the helpers: `agent-toolkit\tools\efx.cmd skills\tinyml-inference-validation\scripts\test_helpers.py`.
