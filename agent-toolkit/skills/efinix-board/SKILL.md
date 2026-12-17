---
name: efinix-board
description: "Find, lock and reset the connected Efinix board(s) so commands go to the right board, one session at a time, and the FPGA can reboot from flash without unplugging. Use before flashing, debugging or boot checks."
---

# efinix-board

Find the connected Efinix boards, make sure each command goes to the right one, keep one session per board, and reset the FPGA so it reloads from flash without unplugging.

## Steps
1. **List boards**: enumerate FTDI devices (the Efinity Programmer's device list, or `pyftdi` `Ftdi.show_devices()` if pyftdi is installed). Show URL, description, serial number and, if readable, the FPGA device ID.
2. **Pick one**: if more than one board is connected and the user has not said which, ask. Remember the choice (serial number) for the session.
3. **Lock it**: create `.agent-cache/board-<serial>.lock` containing the session start time and task. If the file already exists and is less than 2 hours old, another session owns the board: wait or ask the user. Remove the lock when the task ends.
4. **Reset (reboot from flash, same as power-up)**: `cmd.exe //c "agent-toolkit\tools\flash.cmd" <project-folder> <app> --reboot` (add `--expect "<boot text>"` if no flash with `--expect` has passed yet; otherwise it reuses the saved banner). It opens the UART ports, pulses CRESET_N (a 256-byte `read_flash` holds it low and releases it) and prints the boot bytes; nothing is written. Do not hold a COM port open (e.g. a `uart.py` capture) while it runs: it then reports `UART BLOCKED`. For exact bytes use the output it prints, not a second capture. Do not write your own CRESET script. A true power-off is the user's job: list it under "To check on the board".
5. **Read registers over JTAG (LED and GPIO checks without looking at the board)**: `python agent-toolkit\tools\jtag_read.py <project-folder> --gpio 0 --samples 8 --interval-ms 100` prints GPIO0 INPUT/OUTPUT/OUTPUT_ENABLE eight times; a counting OUTPUT proves the LED code runs. Any address: `jtag_read.py <project-folder> 0xF8015004 --count 2`. It uses the IDE's OpenOCD (`<RISCV_IDE>\openocd\bin\openocd.exe`, set by `env.cmd` as `OPENOCD`) and the BSP's `ftdi_ti.cfg` + `debug_ti.cfg` (FTDI channel B; the UART on channel C stays free). Run it after `flash.cmd` has finished. Report what it proves; the colours themselves stay under "To check on the board".
6. **FTDI URL** for `--url`: take it from `flash.cmd <project> <app> --list-usb` (ftdi_program's own list); pyftdi's `ftdi://ftdi:4232:...` URLs are rejected.

## Known boards
**Ti60F225 Development Kit** (template `cam_single/Ti60F225_dsi`; pins from its `.peri.xml`, colours confirmed on the board):
| Function | Pins (template names) | Notes |
|---|---|---|
| RGB LED D17 | R `GPIOR_N_09` (`LED1_R`), G `GPIOR_N_08` (`hbc_cal_pass`), B `GPIOR_N_07` (`o_led`) | Active-high (1 = on). Green shows HyperRAM calibration in the template |
| RGB LED LED0 | R `GPIOR_P_09`, G `GPIOR_P_08`, B `GPIOR_P_07` (`LED0_R/G/B`) | Tied to gnd in the template; board label not confirmed (ask the user if it matters) |
| Push buttons | `sw1` `GPIOR_29` (1.8 V), `sw6` `GPIOR_N_06`, `sw7` `GPIOR_P_06` (1.2 V) | `sw6` reads 1 when released (active-low) |
| DIP switches | `user_dip0` `GPIOL_P_13`, `user_dip1` `GPIOL_N_13` (1.8 V) | Only 2 |
| UART | `system_uart_0_io_rxd` `GPIOL_01`, `_txd` `GPIOL_02` | FT4232H channel C = COM5 (FPGA UART); COM6 = channel D carries `UVC: ...` text unrelated to the design |
| Reference clock | 25 MHz | |

## Rules
- Several COM ports on one board (one FTDI chip, same serial number) are normal; identify the FPGA UART with `uart.py find --pattern <boot text>` (efinix-uart). Never pick the port with the most traffic.
- Boards debugged at the same time must have different VID/PID/serial combinations and use different GDB ports.
- Never reset or flash a board without a lock in this session.
- If no FTDI device is found: check the USB cable, then the driver (efinity-install).

## Output
Table of boards (serial, URL, device, locked by), then the selected board.

No `python` on PATH? Run the same tool with Efinity's Python: `agent-toolkit\tools\efx.cmd <tool>.py <args>` (from Git Bash: `cmd.exe //c "agent-toolkit\tools\efx.cmd" <tool>.py <args>`; on Linux: `agent-toolkit/tools/efx.sh <tool>.py <args>`).

## Related
efinity-flash, efinix-uart, efinix-boot-debug, sapphire-co-debug.

## Source
Toolkit practice (not from an Efinix user guide); [Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p59).
