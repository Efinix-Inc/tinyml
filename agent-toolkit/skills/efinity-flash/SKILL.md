---
name: efinity-flash
description: Flash an Efinix FPGA + Sapphire RISC-V design (EVSoC, TinyML or similar) after a build - make the combined bitstream+firmware image, flash it (SPI Active or JTAG Bridge, picked per device) and capture the UART boot output. Use when asked to flash, program, load or run a design on the board.
---

# Efinity flash (Windows and Linux)

Flashing is the default; no need to ask. Needs `outflow\<project>.hex` and `build\<app>.bin` from efinity-build.

Run from the repo root (Git Bash needs `cmd.exe //c` and backslashes):

```
cmd.exe //c "agent-toolkit\tools\flash.cmd" <project-folder> <app> [--expect "TEXT"] [--fw-addr ADDR] [--no-flash] [--mode auto|active|jtag_bridge] [--url FTDI_URL] [--loader BIT]
```

On Linux: `agent-toolkit/tools/flash.sh` with the same arguments. Serial ports are `/dev/ttyUSB*` instead of `COMx`; the user needs Efinity's USB rules (`sudo <efinity>/bin/install_usb_driver.sh`) and the `dialout` group, otherwise ports show as busy or the cable is not found.

- `--expect TEXT`: UART text that proves boot: the app's banner, or the repo's AGENTS.md/README text (EVSoC: `"Hello Efinix Edge Vision SoC"`). Always pass it: without it the result is `BOOT UNVERIFIED`, because other ports carry unrelated text (Ti60F225 COM6 `UVC: ...`). Several words work with or without quotes (quotes can be split when passed through `cmd /c`). A pass saves the port and text to `outflow/boot_<app>.txt`.
- `--fw-addr`: firmware offset in flash. Normally leave it out: `flash.py` reads `USER_SOFTWARE_FLASH` from the generated bootloader, and only if that is missing falls back to `0x380000` (UG-EVSOC), or `0x500000` on Ti375 (TinyML FAQ). Pass it only to override, e.g. with the repo's documented value.
- `--no-flash`: build and verify the combined image only.
- `--mode`: `auto` (default) picks per device, see the table below.
- `--url`: FTDI URL of the board when several are connected, copied from `--list-usb`.
- `--loader`: JTAG-to-SPI flash loader `.bit` for JTAG Bridge mode; normally found automatically.
- `--reboot`: restart from flash and capture the boot output; writes nothing. SPI Active boards: CRESET_N pulse (same as power-up: bitstream and firmware from flash). JTAG Bridge boards: `.bit` over JTAG, firmware from flash. Use it to re-check boot instead of re-flashing. Without `--expect` it reuses the saved banner from `outflow/boot_<app>.txt`; with neither it stops.
- `--list-usb`: print the URLs `--url` accepts (ftdi_program's format; pyftdi's `ftdi://ftdi:4232:...` is rejected).

| Device | Mode (`auto`) | How |
|---|---|---|
| Ti60F225, T120F324, T120F576 | `active` | Board FTDI SPI port: `erase_flash` (README minimum size, raised to cover the image), then `active` |
| Every other device (Ti180J484, Ti120, Ti125, Ti375, Topaz, ...) | `jtag_bridge` | Load the flash loader from `<efinity>\pgm\fli\<family>\` over JTAG (file `u<IDCODE>.bit` picked by the device's JTAG ID, e.g. Ti375 → `u006A0A79.bit`; if none matches, each is tried, about a minute each), write the image with `-m jtag_bridge --jtag_bridge_mode erase_and_write` (`jtag_bridge_new` before Efinity 2025.1), then load `outflow\<project>.bit` over JTAG so the design starts and the SoC boots the firmware from flash without a reset |

`agent-toolkit\tools\flash.py` does, in order:
1. Combined image: bitstream at `0x0`, firmware at `--fw-addr`, gaps `0xFF` → `outflow\combined_<app>.hex`, read back to verify.
2. Opens every COM port at 115200 before the design starts (boot output prints once).
3. Flashes with the mode from the table above.
4. Waits 10 s and prints the port that showed the boot output, as exact bytes (`\r` `\n` visible). Ports another program holds are listed as busy: close that program (including your own capture scripts) before flashing, and use `uart.py` afterwards for tests.

Result (exit code): `BOOT SEEN on COMx` (0); `BOOT FAIL` (1: banner not seen; other ports' text is printed but never counts); `UART BLOCKED` (2: a COM port is held, usually your own `uart.py` capture or a terminal: close it and rerun `--reboot`, do not re-flash); `BOOT UNVERIFIED` (no `--expect`). Never run a `uart.py` capture at the same time as `flash.cmd`; `flash.cmd` captures every port itself.
Visual checks (LEDs, display) are not a reason to stop: put them in the final report under "To check on the board" with the expected result.

- **Firmware address:** `flash.py` reads `USER_SOFTWARE_FLASH` from the generated bootloader (`embedded_sw\<SoC>\software\standalone\bootloader\src\bootloaderConfig.h`) and prints where the address came from; pass `--fw-addr` only to override it.
- **`FAIL: JTAG bridge write failed with every loader`:** check the JTAG cable and that no Efinity Debugger or OpenOCD session holds the USB link; then pass `--loader` with the file for this device.
- **Quick JTAG load** (only if asked; lost on reset): close IDE debug sessions, load `outflow\<project>.bit`, then the `.elf` with `<riscv-ide>\openocd\bin\openocd` using the BSP's `ftdi_ti.cfg` + `debug_ti.cfg`.
- A display cannot be seen: report it as unverified.
- Efinity's image merger (only if you call it yourself) can print `Unexpected error ... NoneType` and still write a good file: check the output file, not the message. `flash.py` makes and verifies the combined image itself.

## Before flashing
- If more than one board is connected, pick and lock one with efinix-board; never flash a board another session holds.
- Bitstream options (active/passive, bus width, 4-byte addressing, configuration clock) must match SPI Active mode. If the project uses another mode, stop and ask.
- Firmware is always the `.bin`; `<app>.hex` from the firmware build is not for programming the FPGA.

## If boot is not seen
Go to efinix-boot-debug (UART, then configuration status register, then options, then firmware offset). Do not re-flash first.

## Other jobs (not in flash.py)
| Job | Tool |
|---|---|
| Bitstream to SVF for JTAG Bridge flash | `export_bitstream_flashloaderv3.py` |
| Convert formats | `export_bitstream.py` with `hex_to_bin`, `bin_to_hex`, `hex_to_intelhex`, `intelhex_to_hex`, `hex_to_svf` |
| Update BRAM contents without a rebuild | BRAM updater; the build needs `--optimize-zero-init-rom` off |

Run each tool with `-h` first and use the options it lists.

## Related
efinity-build (before), efinix-board, efinix-uart, efinix-boot-debug, sapphire-firmware-build, efinity-run-log, efinix-knowledge-base (look the error or question up there first).

## Source
JTAG Bridge flow and `ftdi_program.py` options: Efinity online user guide, FTDI Programming at the Command Line, Using the Command-Line Programmer, Program using a JTAG Bridge; JTAG IDs: [AN 048](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=AN048). [Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p132-158, p175, p192-194); [Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p24); UG-EVSOC and TinyML FAQ (addresses); flash.py active mode tested on Ti60F225; jtag_bridge mode, --reboot and the boot check tested on the Ti375C529 Development Kit (Efinity 2026.1).
