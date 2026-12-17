---
name: efinix-uart
description: "Find the board's serial port, capture output, check for expected messages and send test commands. Use to verify boot or run automatic hardware tests after programming."
---

# efinix-uart

Find the board's serial port, capture its output, check for expected messages and send test commands. Use `agent-toolkit/tools/uart.py` (needs `pip install pyserial`).

## Steps
1. List ports: `python agent-toolkit/tools/uart.py list`.
2. Identify the FPGA port by its boot text, not by number: see "Finding the FPGA's port" below.
3. Capture and check:
   `python agent-toolkit/tools/uart.py expect --port COM5 --baud 115200 --timeout 10 --pattern "Hello"`
   Exit code 0 = pattern seen, 1 = timeout. Output is saved to `.agent-cache/uart-<port>.log`.
4. Send a command and check the reply:
   `python agent-toolkit/tools/uart.py send --port COM5 --text "1" --pattern "OK" --timeout 5`

## Settings
115200 baud, 8 data bits, no parity, 1 stop bit, no flow control (the RISC-V IDE terminal uses the same). Port names: `COMn` on Windows, `/dev/ttyUSBn` on Linux.

## Finding the FPGA's port
Start `python agent-toolkit/tools/uart.py find --pattern <boot text> --seconds 15`, then reset or flash the board. One FTDI chip shows several COM ports with the same serial number, and another port may print output from something else on the board (e.g. `UVC: Completed 0 frames`); only the port that prints your design's boot text is the FPGA UART. Note it in `.agent-cache/board-uart.txt` for later steps.

## Exact bytes
Add `--raw` to `capture`, `expect`, `send` to see the exact bytes with `\r` and `\n` visible; use it whenever line endings matter. `send` adds `\r\n` by default; `--eol lf|cr|none` changes that. `--text` and `--pattern` take several words without quotes.

## Rules
- Only one program can open a serial port: close the IDE terminal, PuTTY or other sessions first.
- Report only the matching lines and the last 10 lines, not the whole capture.

No `python` on PATH? Run the same tool with Efinity's Python: `agent-toolkit\tools\efx.cmd <tool>.py <args>` (from Git Bash: `cmd.exe //c "agent-toolkit\tools\efx.cmd" <tool>.py <args>`; on Linux: `agent-toolkit/tools/efx.sh <tool>.py <args>`).

## Related
efinix-board, efinity-flash, efinix-boot-debug.

## Source
Toolkit practice (not from an Efinix user guide); [Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p49).
