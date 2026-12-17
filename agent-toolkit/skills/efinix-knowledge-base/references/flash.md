# Knowledge base: FLASH

Entries use the format in `../SKILL.md`. IDs are `KB-FLASH-nnn`; next free number: 004.

### KB-FLASH-001: JTAG Bridge reports `Unsupported JTAG Bridge version: 0.0`
- **Symptom:** `Unsupported JTAG Bridge version: 0.0. Please choose the latest bundled JTAG Bridge image and then try again., aborting flash programming`.
- **Applies to:** JTAG Bridge flashing on Titanium and Topaz devices, Efinity 2026.1.
- **Cause:** The flash loader `.bit` is for a different die than the one on the board, so no bridge answers.
- **Solution:** Use the loader named after the device's JTAG IDCODE: `<efinity>/pgm/fli/<family>/u<IDCODE>.bit` (IDCODEs are in `<efinity>/pgm/bin/device_db.xml`; Ti375 is `u006A0A79.bit`). `flash.py` picks it automatically; pass `--loader <file>` to force one. Trying loaders blindly costs about a minute each.
- **Fixed in:** n/a (expected: each die needs its own loader).
- **Verified:** Ti375C529 Development Kit, Efinity 2026.1, 2026-12 (wrong loaders gave this message; `u006A0A79.bit` flashed and booted).
- **Source:** Efinity online user guide, Program using a JTAG Bridge; [AN 048](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=AN048) (JTAG IDs).

### KB-FLASH-002: Image merger prints `Unexpected error ... NoneType`
- **Symptom:** Efinity's combine/merge step prints `Unexpected error` mentioning `NoneType` but still writes the output file.
- **Applies to:** Efinity's image merger called directly.
- **Cause:** Not determined; the output is not affected.
- **Solution:** Check the output file (size, read-back), not the message. `flash.py` builds and verifies the combined image itself, so it is not affected.
- **Fixed in:** open.
- **Verified:** As recorded in efinity-flash (Ti60F225 Development Kit flow); not re-checked in 2026-12.
- **Source:** Toolkit practice (not from an Efinix user guide); see efinity-flash.

### KB-FLASH-003: `UART BLOCKED` after flashing or rebooting
- **Symptom:** `UART BLOCKED: COM8 held by another program ... Boot NOT verified.` (exit code 2).
- **Applies to:** Any board; Windows and Linux.
- **Cause:** Another program holds the board's serial port: a `uart.py` capture, a terminal (PuTTY, Tera Term, screen) or an IDE serial monitor.
- **Solution:** Close that program and run `flash.cmd <project> <app> --reboot` to re-check the boot. Do not flash again: the flash itself succeeded.
- **Fixed in:** n/a (expected behaviour).
- **Verified:** Ti375C529 Development Kit, 2026-12.
- **Source:** Toolkit practice (not from an Efinix user guide); see efinity-flash.
