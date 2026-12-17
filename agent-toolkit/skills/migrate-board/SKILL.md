---
name: migrate-board
description: "Check board-level differences when moving to an Efinix device: configuration mode, flash, I/O standards, voltages and pinout. Use when the port includes new hardware."
---

# migrate-board

Check board-level differences when moving to an Efinix device: configuration mode, flash, I/O standards, voltages and pinout.

## Steps
1. Configuration: mode (SPI active/passive, JTAG), flash part and size; check the flash holds bitstream + firmware (efinity-flash layout).
2. I/O: list each bank, its VCCIO and the I/O standards assigned to it; flag banks mixing incompatible standards.
3. Pinout: every top-level signal has a package pin that supports its standard and function (clock-capable, LVDS, DDR).
4. Power: core and I/O supply voltages match the device data sheet.

## Rules
- Needs the device data sheet and the Interfaces UG: if not available, list the questions for the user rather than guessing.
- The user confirms the board; the agent only checks.

## Related
migrate-io, efinity-interface, efinity-flash.

## Source
Intel AN 307 (vendor port structure); Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs (needed for exact mappings).
