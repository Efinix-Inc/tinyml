# Knowledge base: TOOL (install and environment)

Entries use the format in `../SKILL.md`. IDs are `KB-TOOL-nnn`; next free number: 003.

### KB-TOOL-001: Efinity's Python fails with `No module named 'encodings'`
- **Symptom:** `Fatal Python error: init_fs_encoding: failed to get the Python codec of the filesystem encoding` followed by `ModuleNotFoundError: No module named 'encodings'`.
- **Applies to:** Efinity 2026.1 (bundled Python 3.11), Windows; any project.
- **Cause:** `<efinity>\python311\bin\python.exe` was run without Efinity's `setup.bat`, so `PYTHONHOME` is not set.
- **Solution:** Run the tool through `agent-toolkit\tools\efx.cmd <tool>.py <args>` (Linux: `agent-toolkit/tools/efx.sh`). Never call Efinity's `python.exe` directly or compose `setup.bat && ...` by hand.
- **Fixed in:** n/a (expected behaviour of the bundled Python).
- **Verified:** Efinity 2026.1, Windows 11, 2026-12.
- **Source:** Toolkit practice (not from an Efinix user guide).

### KB-TOOL-002: Java 17 reported as unsupported
- **Symptom:** efinity-doctor or a checklist flags OpenJDK 17 because the user guide lists Java 8 / OpenJDK 8 and 11.
- **Applies to:** Efinity 2026.1.
- **Cause:** The guide's list is older than the tested range.
- **Solution:** None needed: report Java 17 as OK. Do not use OpenJDK 24 or newer (see efinity-doctor); use 8, 11 or 17.
- **Fixed in:** n/a (documentation gap).
- **Verified:** SoC generation and builds with Java 17 and Efinity 2026.1, as recorded in efinity-doctor (not re-checked in 2026-12).
- **Source:** Toolkit practice (not from an Efinix user guide); see efinity-doctor.
