# Model-specific output adapters

Choose from the actual contract, not the model filename alone.

| Family | Establish before decoding |
|---|---|
| Classification | Class axis/order, logits versus probabilities, quantization and label map |
| Detection | Box/score/class outputs, box order and coordinate space, anchors/grid/stride if applicable, thresholds and whether NMS is inside the model |
| Pose | Person/keypoint layout, joint order, confidence semantics, normalized versus pixel coordinates and crop/display mapping |
| Super-resolution / image-to-image | Output spatial/channel order, scale factor, quantization and RGB conversion; original/exporter evidence for any PixelShuffle repair; content versus physical display dimensions |

Do not apply softmax or NMS twice. Dequantize using the actual output tensor parameters and preserve valid class/joint indexing. Test empty/low-confidence results and invalid or off-frame coordinates.

For an authorized malformed export-tail repair, use tinyml-model-layout-repair rather than hiding a permutation in rendering. RGB framebuffer packing, DMA headers/strides, both-axis padding and FIFO-read latency belong to this vision path. Keep model-reference agreement, host image appearance and physical display/ground-truth quality separate.

## MoveNet multipose adapter example

The previously exercised INT8 multipose model produced six records of 56 values: 17 triples of y/x/keypoint score, four bounding-box values and a person score. This is a contract example to verify, not a universal MoveNet or pose layout.

The optional skeleton asset uses 17-joint order: nose, left/right eyes, ears, shoulders, elbows, wrists, hips, knees and ankles. Its 18 edges connect face/body limbs only within one person's 17-joint slice. Supply a visibility mask derived from both person and endpoint confidence and validated coordinates. Thresholds belong to the selected app/model; the asset does not choose them.

The rasterizer takes a pixel callback and dimensions instead of a board address or pixel format. Adapt colors/packing to the actual framebuffer. One-pixel lines and a self-test are provided; point markers, display DMA and synchronization remain app responsibilities. The asset was copied unchanged from the locally exercised demo; it carries no new-board visual verification.
