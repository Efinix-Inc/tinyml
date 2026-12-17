# Layout and image-output validation

Trace the tail using actual tensor axes, permutation constants, reshape products and operator versions. Equal byte counts do not establish equal pixel order. Check whether shape signatures or dynamic parameters make a proposed rewrite conditional.

For a selected rewrite:

1. Keep immutable original and derivative hashes, node/tensor mapping and a learned-prefix comparison.
2. Compute expected output with an independent index mapping from the original prefix. Re-running only the replacement operators is not an independent mapping check.
3. Use distinguishable spatial/channel patterns and representative quantized inputs. Compare complete dtype-correct tensors; hashes identify artifacts, not numerical equality.
4. Validate the derivative with the actual firmware-built software path and accelerator where in scope. Keep graph repair, analyzer support and hardware acceleration as distinct conclusions.

PixelShuffle conventions differ. PyTorch channel-major subpixel order and TensorFlow DepthToSpace order may require a channel permutation. Derive that permutation for the actual block factor, output channels and layout; do not copy a fixed x2/RGB vector into arbitrary models. SpaceToDepth, transpose-convolution and learned resize operators are not interchangeable by name.

Use [pixelshuffle_reference.py](../scripts/pixelshuffle_reference.py) for an independent opaque-element mapping from an established prefix tensor: supply actual batch/height/width/output-channels/block,source layout,subpixel order and element size. It refuses existing output paths and does not rewrite a model or establish that the chosen convention is correct.

For super-resolution/image-to-image adapters, establish output width/height, RGB/BGR order, signed quantization, rounding/clamping and framebuffer pixel packing. Follow the current design's DMA headers, strides and display timing. Content dimensions and physical display timing may differ; compute horizontal and vertical padding and account for FIFO-read latency. A host tensor PNG does not verify physical HDMI alignment or semantic quality.
