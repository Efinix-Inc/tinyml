---
name: efinity-interface
description: "Read or change pins, clocks and PLLs through the Interface Designer Python API or .isf files, and port a project to another FPGA. Use when an edit touches peri.xml or a design moves between boards."
---

# efinity-interface

Read or change pins, clocks and PLLs through the Interface Designer Python API or `.isf` files, and port a project to another FPGA.

## Steps
1. **Read**: export the current interface to `.isf` (or read `<project>.peri.xml`) and list GPIO, PLLs, clocks and their key settings.
2. **Change**: for bulk changes use the Interface Designer Python API shipped with Efinity (follow its examples in the install; do not guess function names). For board pinouts, start from the board `.isf` in the Efinity examples and import it.
3. Report every change as `block.setting: old -> new`.
4. **Change device**: edit the device in `<project>.xml`, open the interface so it migrates, then read the migration log in `work_pt/`. Trion -> Titanium resets incompatible settings: list each reset item for the user.
5. Rebuild (efinity-build) and check pins in `pinout.csv` (efinity-reports).

## Rules
- Back up `*.peri.xml` before any scripted change.

## Related
efinity-vcs, migrate-io, migrate-board, efinity-sdc-write.

## Source
[Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p13, p36-37, p70-76).
