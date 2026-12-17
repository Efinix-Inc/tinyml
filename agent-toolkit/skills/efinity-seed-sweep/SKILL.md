---
name: efinity-seed-sweep
description: "Run a place-and-route seed sweep, pick the best seed and apply it; also tell real fmax changes from placer noise. Use after small design changes or when timing barely fails."
---

# efinity-seed-sweep

Run a place-and-route seed sweep, pick the best seed and apply it, and tell real fmax changes apart from placer noise.

## Steps
1. From the project folder run in the background (takes N x compile time):
   `efx_run_pnr_sweep.bat <project>.xml sweep_seeds --num_seeds N` (or `--start_seed S --end_seed E`).
   Use N = 5-10; for designs using more than 50% of DSPs, 3-4 seeds is enough.
2. Parse each `timing.sum.rpt` into a table: seed, fmax per clock, worst slack. Details are in `run_sweep_<x>/seed_N/outflow`.
3. Set the best seed in the project, recompile once and confirm the result.

## Reading the results
- 5 seeds can differ by up to 10%, 10 seeds by 10-20%. A single run's change of a few % is noise.
- To judge a design change, compare the distribution of seeds before vs after, not one run each.
- No seed is better in general: a best seed is only valid for the same design, Efinity release and OS.

## Output
Seed table sorted by fmax, chosen seed, before/after fmax.

## Related
efinity-opt-sweep (run first if timing fails badly), efinity-aoe, efinity-timing.

## Source
[Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p101-106, p109.
