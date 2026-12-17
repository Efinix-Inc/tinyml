---
name: efinity-aoe
description: "Run the Automated Option Explorer to search synthesis and place-and-route options for the best fmax. Use first when a design is far from meeting timing, before optimization or seed sweeps."
---

# efinity-aoe

Run the Automated Option Explorer (AOE) to search synthesis and place-and-route options for the best fmax. Use first when a design is far from meeting timing.

## Steps
1. Back up `<project>.xml` to `<project>.xml.bak`.
2. Check disk space and cores: each run needs about one compile's runtime and disk; each parallel job needs about 8 cores.
3. Run in the background: `efx_run_aoe.py run -x <project>.xml -r <recipe>`.
   - Built-in recipes: `quick`, `regular`, `long`.
   - Custom recipe file sections: `seq_opt`, `syn_mode`, `syn_ret`, `opt_lvl`, `dp_efft`, `seed`, e.g.
     ```
     [syn_mode]
     values = speed, area
     [seed]
     values = 10
     ```
   - Optional area limit factor to reject results that grow too much.
4. Read `AOE_results.rpt`: table of option sets vs fmax and area.
5. Apply the winner from `run/finalized.xml` (after the user agrees), rebuild once to confirm.

## Rules
- Ask before starting: it can take hours.
- Keep the `.bak` until the user accepts the result.

## Related
efinity-opt-sweep, efinity-seed-sweep, efinity-project-settings.

## Source
[Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p90-95.
