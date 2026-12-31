# TinyML UART timing metrics

Use when implementing or verifying a running inference demo. The shipped demos print only `Inference clock cycle (hex)` and `Inference time` lines (a total; or front layers, Yolo layer and total; or, in the hello-world face landmark app, front layers and output layer); the `TML_PERF` record below is the format to add when stage timings are needed. These instructions concern firmware instrumentation; capturing UART alone cannot produce missing stage timings.

## Measure stages separately

| Stage | Start / end | Include |
|---|---|---|
| Preprocessing | Start preparing a selected completed input / tensor ready for Invoke | Resize/crop/format conversion, normalization, quantization and associated DMA completion waits |
| Model Invoke | Immediately before / after the actual interpreter Invoke call | All model operators, including CPU fallbacks and interrupt service time during the call; no tensor dumps or UART formatting |
| Postprocessing | Successful Invoke completed / decoded result ready | Dequantization, decoding, thresholds, NMS, keypoint/skeleton preparation or equivalent model-specific work |

Start camera acquisition/frame waiting outside preprocessing, or report that wait separately. State the boundaries used. Measure hardware preprocessing completion, not merely asynchronous DMA launch.

If rendering/display work runs later in an ISR or DMA, report render_us/display_us separately when measurable. Do not claim decoder-only postprocess_us includes later framebuffer drawing. Report an unused stage as zero with a reason; use unavailable/unverified for unmeasured work.

Use the BSP's real timer frequency (for example CLINT), not the CPU target clock. Read/subtract unsigned 64-bit ticks, handle actual rollover semantics and convert without overflowing intermediate calculations. Check Invoke status before claiming success. Keep UART formatting and tensor dumps outside the measured intervals.

## UART contract

Print a parseable record per measured inference, with frame/sequence ID and software/accelerated mode:

    TML_PERF frame=12 mode=accelerated preprocess_us=31500 invoke_us=7316000 invoke_fps=0.1367 postprocess_us=400

These numbers illustrate the format; they are not measurements for a future model.

With all the fields the checker can use:

    TML_PERF frame=2 mode=accelerated core=0 preprocess_us=238 invoke_us=14975 invoke_fps=66.775 postprocess_us=308 timer_hz=148000000 invoke_ticks=2216389

End each record with `\r\n` and start it at the beginning of a line. A `preprocess_us` or `postprocess_us` of 0 also needs `preprocess_reason=` or `postprocess_reason=`.

## Tensor dump for tensor_frames.py

Print one frame per output tensor, outside the timed regions:

    MicroPrintf("TML_BLOB kind=%s id=%d size=%u fnv=%x\r\n", kind, id, size, fnv1a);
    for (uint32_t i = 0; i < size; ++i) uart_write(BSP_UART_TERMINAL, (char)data[i]);   // raw bytes
    MicroPrintf("\r\nTML_BLOB_END\r\n");

`kind` is a name such as `sw_out0`, `id` the run number, `fnv` the 32-bit FNV-1a hash of the bytes (start `0x811c9dc5`; for each byte XOR, then multiply by `0x01000193`). Capture with `uart.py` and give the scripts its `uart-<port>.bin`, never the text log.

For concurrent workers include an explicit core/hart/worker ID; never infer coverage of all workers from one unlabeled stream. For check_metrics.py use --expected-cores with the selected IDs and --required-mode accelerated for accelerated coverage. It accepts core, core_id, hart, hart_id or worker, rejects conflicting identifiers, and reports missing workers/mode coverage as incomplete. Software-only records do not verify an accelerated worker. Add timer_hz and invoke_ticks when validating frequency/conversion against --expected-timer-hz from the actual BSP; otherwise real timer-frequency correctness remains unverified.

- Invoke FPS = 1000000 / invoke_us, or timer frequency / elapsed ticks. Print at least four decimal places for slow models, and **round to the nearest** last digit: `check_metrics.py` rejects a truncated value. `invoke_us` is the other way round: truncate it (`ticks * 1000000 / hz` in integers). Use fixed-point formatting if printf lacks float support; never truncate sub-1 FPS to zero.
- Derive FPS from unrounded ticks where available. Guard zero/sub-resolution durations; report FPS unavailable or greater than timer resolution instead of dividing by zero.
- One Invoke normally means one model call. For batched input, identify batch size and distinguish calls/s from samples/s.
- For pipeline_us/pipeline_fps, state whether it includes frame wait, rendering, DMA and UART. Its reciprocal is processed-frame throughput, not sensor FPS.
- For SW/HW comparison, snapshot input outside the tensor arena and restore it before the second Invoke; input storage may be reused. Label software-validation passes separately from steady accelerated samples.

Save full raw and reversible escaped UART. Check stage timings, FPS conversion and units; summarize sample counts and min/mean/max stage times. Separate warmup/validation from steady samples. Aggregate Invoke FPS = total calls / total Invoke time; do not average rounded per-frame FPS.
