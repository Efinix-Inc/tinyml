---
name: efinity-sdc-write
description: "Write timing constraints for clocks, I/O and exceptions from the project's interface data. Use when adding clocks, interfaces or clock-domain crossings."
---

# efinity-sdc-write

Write timing constraints for clocks, I/O and exceptions from the project's interface data.

## Steps
1. Start from the `pt.sdc` template Efinity generates, but copy what you need into your own SDC; never edit or add `pt.sdc` directly. With the unified flow, use the generated files as-is.
2. **Clocks**: `create_clock` for every input clock; `create_generated_clock` for derived clocks. Include PLL latency using the equation for the PLL feedback mode (GPIO, local, core or external feedback; cascaded PLLs add up).
3. **Unrelated clocks**: `set_clock_groups -asynchronous` or `set_false_path` using `[get_clocks ...]`.
4. **I/O**: `set_input_delay` / `set_output_delay` with values taken from `pt_timing.rpt`.
5. **Exceptions**: multicycle paths where the design really allows them; `set_max_delay -datapath_only` (2026.2+) for CDC paths that need a bound.
6. Run efinity-sdc-lint, build, and check `check_timing -verbose` (efinity-sta-tcl) shows no gaps.

## Rules
- Every exception needs a comment explaining why it is safe.
- Use `[get_clocks]` / `[get_ports]`, never bare strings.

## Related
efinity-sdc-lint, efinity-cdc, efinity-timing, migrate-constraints.

## Source
[Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p9-53, p58-76.
