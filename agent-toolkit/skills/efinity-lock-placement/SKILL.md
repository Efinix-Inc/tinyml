---
name: efinity-lock-placement
description: "Lock the placement and routing of a small critical block so it stays fixed while the rest of the design changes (beta). Use for logic with strict routing needs, such as delay lines."
---

# efinity-lock-placement

Lock the placement and routing of a small critical block so it stays fixed while the rest of the design changes (beta feature). For logic with strict routing needs such as delay lines.

## Steps
1. Close timing on the block first.
2. Dump templates from that build: `<project>.out.placeloc` and `<project>.rcf.template`. On Trion, enable `--route_dump_constraint_file=on`.
3. Keep only the block's entries; save them as the location and routing constraint files.
4. Recompile without other changes and confirm the block is placed identically.
5. Enable the location and routing constraint files in the project.

## Rules
- Lock as little as possible; locks reduce the placer's freedom for everything else.
- Re-dump after any change to the block itself.

## Related
efinity-timing, efinity-project-settings.

## Source
[Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p80-89.
