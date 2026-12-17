---
name: efinity-rtl-lint
description: "Check RTL against Efinix synthesis guidelines and pragma rules before building. Use after RTL edits and before efinity-build."
---

# efinity-rtl-lint

Check RTL against the Efinix synthesis coding rules before building, so problems are caught in seconds rather than after a full compile.

## Steps
1. Collect the RTL files from the project file (or the files changed in `git diff` if only checking an edit).
2. Check each file for:
   | Rule | Why |
   |---|---|
   | Incomplete `if` / `case` in combinational logic (missing `else` / `default`) | Infers latches built from LUTs |
   | Asynchronous set or reset | Prefer synchronous; async costs resources and timing |
   | A flip-flop with both set and reset | Not supported well; rewrite |
   | Internal tri-states (`z` not at a top-level port) | Not available inside the fabric |
   | `synthesis translate_off/on` or `synthesis off/on` not paired, or real logic between them | Simulation and hardware differ |
   | `full_case` / `parallel_case` | Simulation and hardware can differ; flag each use |
3. For each finding give file:line, the rule and a one-line fix.

## Rules
- Report only; change RTL only if the user asks.
- Do not flag code inside testbenches (`*_tb.v`, `tb_*`).

## Output
`LINT: <n> findings` then one line per finding, highest risk (latches, translate_off) first.

## Related
efinity-build, efinity-attributes, migrate-rtl-check.

## Source
[Efinity Synthesis UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH) p13-14, p23, p31-32, p38.
