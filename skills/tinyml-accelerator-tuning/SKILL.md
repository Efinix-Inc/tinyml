---
name: tinyml-accelerator-tuning
description: "Change or compare TinyML accelerator settings (modes, Standard/Lite, parallelism, cache) for a board and model: regenerate, build, check timing and resources, and measure correct inference speed. Use when asked to make inference faster, smaller, or to compare accelerator configurations."
---

# tinyml-accelerator-tuning

Compare a small set of accelerator configurations fairly and rank only the ones that are correct, fit and meet
timing. A planning request doesn't authorize builds or programming. Record format:
`skills/tinyml-accelerator-tuning/references/candidate-evidence.md`.

## Baseline
1. Read the board's reference settings (`skills/tinyml-model-deploy/references/board-defaults.md`, helper
   `skills/tinyml-model-deploy/scripts/read_board_profile.py`) and the user's explicit settings.
2. Save the current define files, resources, timing, numerical result and UART timings before replacing anything.

## Candidates
1. Pick the requested candidates, or a few with a reason, within the user's time and resource limits.
2. For each: run the analyzer and generator again (skill tinyml-model-deploy). Never edit parallelism macros or copy
   another model's FIFO sizes. Standard and Lite are exclusive per layer; enable only supported modes.
3. Blocked by analyzer, runtime or hardware support: follow
   `skills/tinyml-model-deploy/references/unsupported-layers.md`. Don't shrink parallelism, drop cache or swap
   models without asking.
4. Multicore: check each core and the total; channel count is not core count (skill tinyml-multicore).

## Build, validate, rank
1. FPGA build and routed per-clock setup and hold checks for every changed configuration (skills efinity-build,
   efinity-timing). Don't relax clocks or add timing exceptions to make a candidate pass, and keep timing-engine
   cut warnings in the report.
2. On the board (only when asked): lock it (skill efinix-board), flash, check the accelerator readback matches the
   candidate, then full static and repeated live checks (skill tinyml-inference-validation).
3. Same inputs, clocks and sample definitions for every candidate. Live scenes differ, so live comparisons are
   observations, not benchmarks.
4. Rank only correct candidates with fit and timing evidence: latency and FPS, per-clock timing, resources,
   firmware memory and image size, open questions. Leave the chosen demo running only if asked.
