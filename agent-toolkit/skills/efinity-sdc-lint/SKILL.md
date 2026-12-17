---
name: efinity-sdc-lint
description: "Check SDC files for the mistakes that make timing results wrong. Use after any SDC edit and before trusting a timing report."
---

# efinity-sdc-lint

Check SDC files for mistakes that make timing results wrong. Run after any SDC edit and before trusting a timing report.

## Checks
| Check | Problem |
|---|---|
| Clock used but never defined | Paths unconstrained |
| `create_clock -name` with no target | Unintended virtual clock |
| `set_input_delay` / `set_output_delay` before its clock is defined | Delay ignored |
| Plain strings instead of `[get_clocks ...]` / `[get_ports ...]` | Object not matched |
| Latch or combinational loops | Timing cannot be analysed |
| `set_strict_sdc_mode` not on at the top of the file | Errors become warnings |
| `--terminate_on_read_sdc_error` off | Bad SDC does not stop the build |
| `pt.sdc` added to the project directly | It is overwritten on every compile; copy what you need into your own SDC |

## Steps
1. Read every SDC in the project.
2. Apply the checks; give file:line and a fix for each finding.
3. After a build, read SDC warnings in `outflow/<project>.place.out` and add them to the findings.

## Related
efinity-sdc-write, efinity-timing, efinity-sta-tcl.

## Source
[Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p54-56, p67, p108.
