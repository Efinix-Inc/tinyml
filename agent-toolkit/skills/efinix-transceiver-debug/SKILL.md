---
name: efinix-transceiver-debug
description: "Test transceiver signal quality and run BIST with the Transceiver Debugger. Use only on transceiver-capable boards such as the Ti375."
---

# efinix-transceiver-debug

Test transceiver signal quality and run BIST with the Transceiver Debugger. Only for transceiver-capable boards such as the Ti375.

## Steps
1. Confirm the device has transceivers; stop if not.
2. Disconnect other debug cores (Efinity Debugger, OpenOCD) from the board.
3. Start the Transceiver Debugger: `<efinity>\debugger\serdes_debug_tool\bin\efinity_serdes_dbg.bat` (Windows; `efinity_serdes_dbg.sh` on Linux). The user runs the GUI.
4. Read the BIST status the user reports:
   | Status | Meaning |
   |---|---|
   | A022 | BIST running |
   | A02A / A02E | Error detected |
   | A020 | Not running |
5. For PCIe, check the polling compliance limits in the [Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) before judging a result.

## Output
Lane, BIST status, error counts, next step.

## Related
efinix-board.

## Source
[Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p127-131).
