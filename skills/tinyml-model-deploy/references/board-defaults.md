# Board defaults for the TinyML Generator

Use for a new model's accelerator settings. The user's explicit settings win. For a firmware-only task, keep the
settings of the bitstream already built and say when the model would need an FPGA change.

Take the defaults from the board's reference demo, never from another board:

| Board | Reference project | Cores | Standard in × out | Cache / depth | AXI bits |
|---|---|---|---|---|---|
| Ti60F225 | `tinyml_vision/Ti60F225_yolo_person_detect_demo` | 0 | 8×1 | on / 512 | 128 |
| Ti180J484 | `tinyml_vision/Ti180J484_yolo_person_detect_demo` | 0 | 16×8 | on / 4096 | 512 |
| Ti375C529 | `tinyml_vision/Ti375C529_multicore_demo` | 0–3, each the same | 16×4 | on / 8192 | 128 |

The table is today's values; re-read the files each time. On Ti375 read each core's
`tinyml_coreN_define.v` and check the total resources. For a board or demo not listed, use the reference the
user names, or list the candidates and ask; never fall back to Ti180 values.

## Read them with the helper

    agent-toolkit\tools\efx.cmd skills\tinyml-model-deploy\scripts\read_board_profile.py --repo-root . --board Ti180J484 --core-id 0

Self-test: `test_read_board_profile.py --repo-root .` in the same folder.

Options: `--reference-project <project>` for another reference on the same board (the helper checks the device);
`--board <device> --reference-project <demo> --core-id <n>` for a new design. Output:
- `settings`: the values to enter in the generator (AXI width, Standard input/output parallelism, cache on and
  depth). They are starting values, not proof that the new model fits.
- `channel_count`: from `tinyml_defines.v`. A multicore reference means `CPU CONFIG` MULTICORE in the generator,
  core 0 included. `review_needed` is set when the channel selection isn't recognised: then don't use the values.
- `generator_args`: for another command-line generator; ignore it. Pass the `settings` values to `generate.py`
  (`--axi`, `--in-par`, `--out-par`, `--cache`). They don't include the modes: read those in the reference's
  `source/tinyml/tinyml_core<N>_define.v` and pass `--mode <NAME>=DISABLE` for each one it turns off.

## Use them
1. Enter the reference's parallelism, AXI width and cache settings for the new model.
2. Keep the reference's modes and cache depth even where the analyzer reports more: the shipped demos turn some
   modes off to fit (root `AGENTS.md` §4). Turn on more only if the user asks and the build fits.
3. Let the generator size the FIFOs and counters for the new model; never copy them from the reference or edit
   only the parallelism macros.
4. If full-model analysis fails, cache sizing is unverified: say so and offer the choices in
   `unsupported-layers.md`; don't drop the cache silently.
5. Record the files read, the settings entered, what the generator wrote, and any departure and why. A hardware
   change means an FPGA build, timing and resource check, and a readback check on the board.
