---
name: tinyml-vision-integration
description: "Put a model that already works on static input into a TinyML camera design: preprocessing (crop, scale, colour, packing, quantization), DMA buffers, output decoding and overlay drawing, using the selected board's own sources. Use when moving a model from tinyml_hello_world into tinyml_vision or changing a vision demo's model, decoder or overlay."
---

# tinyml-vision-integration

Connect camera frames to the model and the model's results to the display, after static inference is correct
(skill tinyml-model-deploy). Pins, clocks, DMA registers and framebuffer addresses come from the selected
project, never from model data or another board.

## Trace the pipeline
1. Record camera format and size, crop and resize path, pixel and channel order, packing, tensor layout and type,
   normalization and quantization. Follow RTL, firmware constants, DMA lengths and buffer ownership together.
2. Two parts are RTL and need an FPGA build to change: the input colour format (`parameter RGB2GRAYSCALE` in
   `edge_vision_soc.v`, `"ENABLE"` only in the MobileNet demos) and the YOLO demos' hardware box drawing
   (Ti60/Ti180: `source/display/box_annotator`, fed through `BBOX_CMD_ADDRESS`; Ti375:
   `source/display/annotator/Annotator.v`, fed from `YOLO_BOX_CMD_OFFSET`). A grayscale model behind an RGB demo, or a
   classifier in place of YOLO, is therefore not a firmware-only change.
3. Map every frame, preprocessing, tensor and stack region; check sizes and overlap. Ti60 uses HyperRAM, so its
   addresses differ from Ti180 and Ti375.
4. Before changing camera pause/resume or a shared interrupt, read
   `skills/tinyml-vision-integration/references/dma-state.md`, and test that cheap path before a long model run
   or a flash cycle.
5. CPU and accelerator cache visibility: skill tinyml-cache-dma-coherence.

## Decode and draw
1. Read `skills/tinyml-vision-integration/references/output-adapters.md` for the model's output family only.
   Output names, shapes, quantization, coordinates, class or joint order and filtering come from the model, not
   from YOLO or MoveNet defaults.
2. Reuse the board's drawing functions first. Draw only into a buffer the display may use, never into the input
   pinned for inference, and publish overlay data to the ISR or other harts with proper synchronization.
3. `skills/tinyml-vision-integration/assets/movenet_skeleton.h` is an optional adapter for the 17-joint MoveNet
   order (line drawing, same-person confidence gating, small self-test), not a general pose decoder.
4. If the hardware changes, regenerate the model-dependent settings; otherwise keep the existing bitstream's.

## Verify
- Test the decoder: confidence suppression, coordinate bounds, separating people or objects.
- Same frozen frame, software vs accelerated: skill tinyml-inference-validation.
- Stage timings: add the UART records in `skills/tinyml-model-deploy/references/runtime-metrics.md`; asynchronous drawing is
  reported as its own render time.
- Report numerical correctness, frame rate and appearance separately. You can't see the display: say it is
  unverified. An advancing frame counter doesn't prove meaningful detections.
