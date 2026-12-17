---
name: sapphire-co-debug
description: "Set up and troubleshoot concurrent debugging: RTL (Efinity Debugger) and RISC-V firmware (OpenOCD) over one FTDI JTAG, including SMP, several boards and semihosting output. Use when a debug core and firmware debugging are needed at the same time."
---

# sapphire-co-debug

Set up and troubleshoot concurrent debugging: RTL with the Efinity Debugger and RISC-V firmware with OpenOCD over one FTDI JTAG link, including SMP, several boards and semihosting output.

## Requirements
Efinity 2025.2+ and RISC-V IDE 2025.2+.

## Enable
1. SoC IP configuration, Debug tab (HRB tab on High-Performance SoC): turn on **Co-Debug**. It works only with the FPGA's JTAG User TAP and hides the Soft Debug Tap option. Regenerate.
2. Set up debug signals in the Efinity Debug Wizard and compile (efinix-debug-core).
3. In the Efinity Debugger turn on **Shared**.
4. Import the app in the RISC-V IDE; run `group.launch` (Run/Debug).
5. **Always start RISC-V debugging first, then RTL.** If RTL starts first, OpenOCD closes; reconnect the Debugger.

## Variants
| Need | How |
|---|---|
| SMP | Set `enable_smp` to 1 in `embedded_sw/<soc>/bsp/efinix/<soc_type>/openocd/co_debug/co_debug.cfg` after importing |
| Several kits | Select the project, open Launch Config Generator (External Programs) > Scan USB, pick the kit, give each a unique GDB port (3334, 3335...), Update JTAG Daemon Config, then delete and re-import all projects. Kits need different VID/PID/serial |
| Reset | Launch Config Generator: Kill OpenOCD Daemon; Restore Config (restores `jtag_daemon.cfg`) |
| Semihosting output | Run Configurations > target attach > Startup: add `monitor arm semihosting_redirect tcp 50051 all`; set `ENABLE_SEMIHOSTING_PRINT=1`; read with telnet on port 50051 (enable Windows Telnet Client) |
| Stop | Debug perspective > select GDB session > Terminate |

## Errors
| Message | Fix |
|---|---|
| Non-existing file for co_debug_register | Efinity path used to generate the SoC moved: regenerate SoC in Efinity 2025.2+, delete and re-import project |
| Error in Final Launch Sequence | Stale USB target: Restore Config (one kit) or Scan USB + Update (several). In a Linux VM set USB compatibility to 3.1 |
| Debug Core UUID mismatch (Debugger) | Turn on Shared |
| Variable references empty selection: `${project_loc}` | Select the project before opening Launch Config Generator |

## Related
sapphire-riscv-debug, efinix-debug-core, efinix-board.

## Source
[Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p51-62, p65-68).
