# Knowledge base: SOC (Sapphire generation)

Entries use the format in `../SKILL.md`. IDs are `KB-SOC-nnn`; next free number: 002.

### KB-SOC-001: Reference design asks for an older Sapphire IP version
- **Symptom:** SoC generation stops with an `AssertionError`, or the toolkit prints `SAPPHIRE FAIL: settings.json asks for <vlnv> 1.22.0; this Efinity has 1.24.0`.
- **Applies to:** Efinity 2026.1 with a project or example design saved by an older Efinity (seen with the `efx_hard_soc` Ti375C529 devkit design).
- **Cause:** `ip/<soc>/settings.json` names an IP version that this Efinity no longer ships; the IP Manager can only generate the installed version.
- **Solution:** `agent-toolkit\tools\gen_soc.cmd <project-folder> --upgrade` upgrades the IP to the installed version (the same as Upgrade in the IP Manager), then rerun the build. Commit the changed `settings.json` only if the user wants the project moved to this Efinity.
- **Fixed in:** n/a (by design: projects pin their IP version).
- **Verified:** Ti375C529 Development Kit, `efx_hard_soc` 1.22.0 → 1.24.0, Efinity 2026.1, 2026-12; SoC generated and the board booted.
- **Source:** Toolkit practice (not from an Efinix user guide); IP Manager upgrade flow.
