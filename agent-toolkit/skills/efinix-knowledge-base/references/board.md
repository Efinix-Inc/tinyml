# Knowledge base: BOARD

Entries use the format in `../SKILL.md`. IDs are `KB-BOARD-nnn`; next free number: 002.

### KB-BOARD-001: Bluetooth COM ports listed as busy
- **Symptom:** `COM21` / `COM22` (or other numbers) show `BUSY (held by another program)` in `uart.py find` or the flash boot check.
- **Applies to:** Windows PCs with Bluetooth serial ports.
- **Cause:** Windows Bluetooth serial ports cannot be opened when no paired device uses them.
- **Solution:** Ignore them; the FPGA's port is an FTDI one (`uart.py list` shows VID `0403`; the Ti375C529 kit is `0403:6011`). Not a reason for `UART BLOCKED` unless the board's own port is also listed.
- **Fixed in:** n/a.
- **Verified:** Windows 11, Ti375C529 Development Kit, 2026-12.
- **Source:** Toolkit practice (not from an Efinix user guide).
