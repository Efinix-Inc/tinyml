# Unsupported-layer report and user decision

Use when preflight, analysis, allocation or Invoke finds a compatibility gap. Distinguish:

| Gap | Meaning |
|---|---|
| Firmware runtime | Missing registration/parser/kernel, unsupported operator version, types, shapes or options; blocks that runtime path |
| Native generator analyzer | Cannot load/allocate/analyze the graph; does not prove the board runtime lacks that operator |
| FPGA acceleration | Operator/case is not accelerated; a working software kernel may still execute the complete model |

Report all detected gaps, not just the first failure. If an analyzer stops at one node, enumerate remaining model operators and mark untested support unknown.

## Concrete report

For affected nodes or grouped identical cases, record operator name/version, node indices/count, input/output types/shapes, relevant options, failing component, exact error/evidence and execution impact. Include model hash and runtime/generator versions/hashes.

    Operator/version | Nodes | Tensor types/shapes | Missing support | Component | Impact | Options

Distinguish missing resolver wiring from missing implementation. An upstream kernel name alone does not prove support for the actual version/types/options.

## Present suitable choices

| Choice | When suitable | Explain before the decision |
|---|---|---|
| Add registration/parser wiring | Matching local implementation exists | Exact missing wiring and validation |
| Port from [TensorFlow Lite Micro](https://github.com/tensorflow/tflite-micro) | Upstream supports required cases and a bounded port is feasible | Pinned commit/files, API differences, memory/latency cost and required fixtures/full-model tests |
| CPU fallback | FPGA lacks a case but bundled runtime supports it | Correctness checks, expected/measured latency/memory impact and remaining accelerated layers |
| Re-export/adapt the model | Conversion can produce equivalent supported operators/types/shapes | Conversion changes, quantization/accuracy implications and new references; graph surgery is not automatically equivalent |
| Choose another model | Port cost, memory, latency or accuracy makes this model impractical | Candidate contract differences and compatibility reasons; do not substitute silently |
| Address analyzer separately | Runtime support exists but native analysis is blocked | Supported analyzer update or scoped analysis-only workaround, coverage proof and unverified settings, especially cache |

Recommend the least disruptive feasible option with evidence and alternatives. Follow an already authorized recovery; otherwise ask the user to select before porting/replacing runtime code, changing models or materially departing from requested settings. Continue independent inspection/preparation while waiting. A general build request does not select a kernel-port or model-replacement strategy.

For an authorized upstream port, fetch relevant sources, pin the commit, check license/provenance and adapt required code while preserving TinyML accelerator hooks/library linkage. Test actual operator cases and negative cases, full-model static reference, then board acceleration/live input as applicable. Do not replace the bundled runtime wholesale to bypass a gap.
