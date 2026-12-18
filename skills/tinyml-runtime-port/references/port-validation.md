# Evidence for a bounded runtime port

Record model SHA256, operator/version and node locations, actual tensor types/shapes, builtin options, upstream commit/files and the selected local runtime/compiler/library hashes.

For selected per-tensor INT8 ABS cases, [prepare_abs_fixtures.py](../scripts/prepare_abs_fixtures.py) extracts each node into a standalone256-value model and obtains independent LiteRT BUILTIN_REF goldens. Pass --model,--output-dir and optional repeated --python-path. It emits invalid-scale/type fixtures whose rejection must be checked by the target runtime,including Invoke after initialization failure. It does not port kernels,install dependencies,validate arbitrary operator cases or prove hardware support. Retain the exact-object target harness and full-model references in addition to these fixtures.

Use fixtures that exercise the port's actual semantics: broadcasting, axis handling, quantization/zero points, integer limits, constant versus dynamic parameters, output ordering and invalid shapes/indices as applicable. Model-derived cases do not replace rejection tests, and invented mathematical examples do not replace a full-model reference.

Reject unsupported cases explicitly. Check that allocation/Prepare failures reach the caller and prevent Invoke. Do not hide a capacity issue by changing a generated linker script.

Compare full output tensors using a stated tolerance. For repeated calls, save immutable input outside the tensor arena and restore it before each call. Model inputs may alias storage reused during Invoke. Hashes identify inputs but do not substitute for comparing output data.

Before authorized board tests, retain the exact ELF/BIN, compiler flags and model identity. Useful fatal diagnostics include mcause, mepc, mtval, SP, last PLIC claim and current node when available. Keep diagnostics outside performance intervals.

A fatal output or mismatch stops validation. Preserve raw/escaped UART and the corresponding ELF before rebuilding. Distinguish a firmware trap, unsupported node, failed USB/debug connection and lost host capture. If debug access fails, do not modify USB drivers automatically; use an authorized, scoped alternative.

When a later build passes without reproducing an earlier fault, state that the fault's cause remains unresolved. Passing outputs do not prove a timing-engine cut harmless or establish long-term stability.
