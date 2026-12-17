---
name: efinity-messages
description: "Turn Efinity logs into a short list of what matters: official meaning and fix for each EFX-xxxx code, only new warnings, and known-harmless ones suppressed at source. Use when a build prints errors or many warnings."
---

# efinity-messages

Turn Efinity logs into a short list of what matters: the meaning and fix for each EFX-xxxx message code, only new warnings, and known-harmless ones suppressed at the source.

## Steps
1. Collect error and warning lines from the stage logs in `outflow/` (synthesis, post-synthesis, device database, flow, packer, placer, router, SDC, timing, unified timing).
2. Group by message code (`EFX-xxxx`); count each.
3. For each code give the official meaning and fix:
   - If `references/efx-codes.md` exists in this skill folder, use it.
   - Otherwise look the code up in the [Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (message tables) or the [Efinity Synthesis UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH); if you cannot open them, say "meaning not on file" rather than guessing.
4. Hide codes listed in the project's known-harmless file `.agents/known-warnings.txt` (one code or message pattern per line, with a reason). Show only codes that are new compared with the last run.
5. To silence a harmless warning in the tools themselves, add it to the `--msg_suppression_list` file (shared by synthesis and place-and-route) and note the reason.

## Known harmless (check once, then hide)
| Message | Why it is harmless | One check that proves it |
|---|---|---|
| Synthesis: a top-level input (e.g. `i_fb_clk`) is unconnected and "may be removed" | The pin is a PLL feedback or reference clock used by the Interface Designer, not by the RTL; synthesis only sees the RTL | The pin name still appears in its PLL block in `<project>.peri.xml` (as the feedback or reference clock) and in the interface/pinout report in `outflow/` |
| `VDB-8003` on `i_fb_clk` (Ti60F225 template `cam_single/Ti60F225_dsi` and every clone of it) | `i_fb_clk` is the core-feedback clock of `pll_inst1`; the Interface Designer uses it, the RTL does not | Verified on the board: build, timing and boot all pass with it unconnected. Hide it for this template without further checks |

If the check passes, report it in one line as known-harmless and move on; do not investigate further.

## Output
```
Errors:   n  (code, count, meaning, fix)
Warnings: m new, k known-harmless hidden
```

## Rules
- Never suppress an error.
- Never add a warning to the harmless list without the user agreeing.

## Related
efinity-build, efinity-reports, efinity-sdc-lint, efinix-knowledge-base (look the error or question up there first).

## Source
[Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p198-267); [Efinity Synthesis UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SYNTH) p29, p58-79; [Efinity Timing Closure UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-TIMING) p107.
