# Knowledge base: BUILD

Entries use the format in `../SKILL.md`. IDs are `KB-BUILD-nnn`; next free number: 002.

### KB-BUILD-001: Example app not found in an Efinity 2026.1 BSP
- **Symptom:** `FAIL: no app gpioDemo under ...\software\standalone` although the app exists.
- **Applies to:** Efinity / RISC-V IDE 2026.1 BSPs, which group example apps in category folders (`standalone\gpio\gpioDemo`).
- **Cause:** Older toolkit versions only looked one folder deep.
- **Solution:** Update the toolkit; pass the app by name (`gpioDemo`) or with its category (`gpio/gpioDemo`). By hand, run `make` in the app's own folder.
- **Fixed in:** agent-toolkit tools since 2026-12.
- **Verified:** Ti375C529 Development Kit, Efinity 2026.1, 2026-12.
- **Source:** Toolkit practice (not from an Efinix user guide).
