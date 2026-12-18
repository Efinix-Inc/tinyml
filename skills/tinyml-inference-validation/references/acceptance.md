# Acceptance and evidence reuse

Track programming, boot, capture, numerical comparison, timing and passive continuation separately. A boot marker, capture-complete message, process exit0 or advancing counter does not imply numerical PASS. Preserve partial/failed captures and bind each comparison to its ELF/BIN/bitstream/model/input/configuration.

Use immutable input outside reused arena storage. For each output record input identity, output shape/type/quantization, full comparison count/max error/tolerance and the independent reference implementation. A PC reference on the exact captured input can satisfy software-reference validation when the request permits it. Label PC/HW and on-board SW/HW explicitly; honor an explicit on-board comparison requirement. Do not add a slow on-board software Invoke to every live frame when equivalent scoped evidence already satisfies the request.

Reuse PC goldens only while model, bytes, layout/preprocessing, quantization, reference runtime/options and tolerance match. Reuse on-board evidence only while its relevant runtime objects, BSP, library, compiler flags, platform callbacks/cache/DMA policy and hardware configuration match. A cache-hook change invalidates board execution evidence even if scalar kernel arithmetic is unchanged.

Save a mismatching input and both outputs before stopping; otherwise a reflash destroys the best regression. Replay failed camera inputs as static cases and exercise repeated calls. Layer records should identify first divergence, tensor sizes/addresses where appropriate and input/output integrity. Full tensor equality governs acceptance; hashes/checksums alone do not replace it.

Diagnostics can warm caches, delay a race or alter memory layout. A diagnostic pass requires a separate untraced production check. Keep payload transfers, hashes, reference comparison and tracing outside performance intervals, or label an intentionally instrumented Invoke accordingly. Separate finite numerical coverage, later-frame progress, physical display appearance and training accuracy.

For the length/FNV framing used by the recorded demo, [tensor_frames.py](../scripts/tensor_frames.py) extracts complete bodies without decoding arbitrary bytes as UART text. Its PASS means frame integrity only; run compare_tensors.py for numerical acceptance and check_metrics.py for timing. Incomplete capture is not numerical failure or success, and does not automatically require reprogramming.
