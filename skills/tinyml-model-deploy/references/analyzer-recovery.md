# Native analyzer failures and coverage

Retain analyzer stdout/stderr, process status, command, model hash, tool hash and requested settings before publishing output. Reject recognized internal allocation/Prepare/Invoke errors even if exit status is0 and a configuration block/files exist. Partial configuration must not become a successful result, and a mode block does not prove whole-graph coverage.

Establish coverage with the analyzer's real trace or report. Missing coverage remains unknown. Distinguish native analyzer capacity, unsupported analyzer operator/type, firmware support and actual FPGA acceleration. App RAM or linker changes cannot fix an analyzer's own arena.

Prefer a supported analyzer capacity/interface option or compatible tool version. Never patch the analyzer binary (`bin/tflite.exe`); report the limit to the user and the TinyML team (root `AGENTS.md` §6).

An authorized analysis-only surrogate requires a separate hash/manifest and independently justified numeric equivalence for the actual types/parameters, plus full-model references. Verify all hardware-candidate shapes/options/weights/quantization remain appropriate. Emit the intended deployment model, not the surrogate. An INT8 ABS-to-float analysis workaround is not proof that arbitrary operator substitutions are safe or that native INT8 support was repaired.

Retest support conclusions after generator/runtime updates. Run tools with an argument list through `agent-toolkit\tools\efx.cmd`; `cmd` parsing of unquoted KEY=VALUE or package==VERSION can change arguments. Unsupported-layer decisions: `unsupported-layers.md`.
