---
name: tinyml-multicore
description: "Plan or debug TinyML on the Ti375C529 four-core High-Performance Sapphire: accelerator channels, which model runs on which hart, per-hart state and arenas, and running a single-model app on the multicore design. Use when changing hart or model assignments, channel count, or using one model on the Ti375."
---

# tinyml-multicore

Keep accelerator channels, CPU cores and per-hart firmware in step on the Ti375C529. Background:
`docs/Ti375C529_single_core_high-level.md`, `docs/Ti375C529_evsoc_tinyml_ypd.md`, `tinyml_hello_world/README.md`.

## Before you start
Ask what "multicore" means if the request doesn't say: the same model on separate inputs, different models per
hart, a pipeline, or splitting one inference (the examples never split one model across cores).

What the examples run today (from `main.cc`):

| App | Hart 0 | Hart 1 | Hart 2 | Hart 3 |
|---|---|---|---|---|
| Hello world `tinyml_mc_multi_model` | YOLO person | Face detection | Face landmark | Face landmark |
| Vision `evsoc_tinyml_mc` | YOLO person | Face detection | Face landmark (person 1) | Face landmark (person 2) |

`tinyml_hello_world/README.md` describes the hello-world app as face landmark, MobileNet and ResNet on harts
1–3: the code differs, so report it if it matters. One model only: `evsoc_tinyml_ypd` runs on the existing
multicore hardware with no FPGA change. Its makefile glob
`src/model/*/*.cc` still compiles the face models' data; remove them only if memory matters.

## Steps
1. **Channels.** `source/tinyml/tinyml_defines.v` selects `NUM_TINYML_CHANNEL_1`…`_4`;
   `tinyml_accelerator_channels.v` includes the matching `tinyml_coreN_define.v` files. Generate each used core
   with its own model and CPU ID (skill tinyml-model-deploy). All four cores use 16×4 parallelism, cache 8192,
   AXI 128 in the demo, but read each file rather than assume.
2. **Cores vs channels.** The Ti375 hardened SoC always has four harts; you choose how many run inference in
   firmware. Its `ip/EfxSapphireHpSoc_slb/settings.json` only switches the custom-instruction interfaces
   (`INTF_CI_0`…`_3`, in the IP Manager); turning some off changes the top-level ports, so `edge_vision_soc.v`
   (the `cpu1`…`cpu3` custom-instruction groups and the `{cpu3..cpu0}` buses into the TinyML channels) must
   change with it. Do hardware reductions in a copy of the project: `evsoc_tinyml_mc` needs all four channels.
   Which generator `CPU CONFIG` to use after cutting to one channel isn't documented: ask the user.
3. **Per-hart firmware.** Trace each hart's model pointer, arena, buffers and synchronization in `main.cc`.
   Hart 0 reads the accelerator count in `init_accel()` before the others start: keep that order and make sure
   barriers still complete. The same model on several harts can share the model bytes but needs its own
   interpreter, arena and input/output buffers; check kernel globals and scratch buffers for shared state.
4. **Fit.** Before four accelerated workers, check combined accelerator resources, per-hart stacks and arenas,
   memory bandwidth and synchronization cost. If it doesn't fit, propose smaller parallelism or fewer channels;
   don't change the user's settings silently.
5. **Validate.** One hart against a reference first, then all active harts with inputs you can tell apart.
   `TML_PERF` timing records (added to the firmware) carry the core ID (`skills/tinyml-model-deploy/references/runtime-metrics.md`); check with
   `check_metrics.py --expected-cores 0 1 2 3 --required-mode accelerated` (skill tinyml-inference-validation).
   Report throughput separately from per-inference latency.

## Traps
- A single-model run doesn't prove concurrent inference or that unused channels work.
- The single-core guide's snippets are illustrations: check them against the current sources before applying.
