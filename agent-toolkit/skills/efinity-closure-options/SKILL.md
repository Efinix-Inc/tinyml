---
name: efinity-closure-options
description: "Tune place-and-route and arithmetic options for timing closure: beneficial skew, packing level, placer effort and wide-multiplier settings. Use when sweeps alone don't close timing."
---

# efinity-closure-options

Tune place-and-route and arithmetic options for timing closure when sweeps alone do not close timing.

## Options
| Option | Notes |
|---|---|
| `--beneficial-skew` | Titanium/Topaz, on by default |
| `--packing-level NONE/MINIMAL/BASIC/L1/L2/L3` | Enhanced XLR devices (e.g. Ti125) |
| `--placer_effort_level 1-5` | Higher = longer runtime |
| `--print_critical_path N` | More critical paths in the report |
| `--classic_flow` | Fall back to the classic flow for comparison |
| `--mult-auto-pipeline` | Wide multipliers |
| `--mult-decomp-retime` | Wide multipliers; add output registers |
| `--max-cc-dsp48=2` | Limit DSP cascade |
| `--small-adder-limit 0`, `--small-mult-limit 0` | Force 19x19 / 20x20 multipliers into DSP |

## Steps
1. Start from the efinity-timing diagnosis (what limits fmax).
2. Pick one option that addresses it; set it in the project (efinity-project-settings), rebuild.
3. Compare across 3+ seeds (efinity-seed-sweep), not a single run.

## Related
efinity-timing, efinity-project-settings, efinity-seed-sweep.

## Source
[Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p95-103, p109.
