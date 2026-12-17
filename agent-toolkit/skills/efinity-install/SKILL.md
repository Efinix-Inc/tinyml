---
name: efinity-install
description: "Install or guide the install of Efinity's helper tools, the programming-cable driver and Efinity patches. Use when efinity-doctor reports something missing or a patch is needed."
---

# efinity-install

Install, or guide the user through installing, Efinity helper tools, the programming-cable driver and Efinity patches. Run this only when efinity-doctor reports something missing.

## Rules
- Prefer installs that need no admin rights. If a step needs admin or IT, say so and let the user do it.
- Never download from sites other than the official source named below. Ask before any download.

## What to install
| Item | How |
|---|---|
| iVerilog + GTKWave (Windows) | Installer from bleyer.org/icarus (includes GTKWave). Add `C:\iverilog\bin` and `C:\iverilog\gtkwave\bin` to PATH |
| Linux/WSL libraries | Use the package list for the Ubuntu version in the [Efinity Installation UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-INSTALL) |
| Java | 64-bit Java 8, or OpenJDK 8/11/17 (17 works with Efinity 2026.1; not OpenJDK 24+) |
| USB driver, Windows | Efinix libusbK driver installer (since Mar 2026; Zadig before). Interface 1 = JTAG, interface 0 = SPI. Some interfaces install automatically |
| USB driver, Linux | Unplug the board, then `sudo <efinity>/bin/install_usb_driver.sh`, `sudo udevadm control --reload-rules`, `sudo udevadm trigger`, then plug it back in |
| Several boards on one PC | Follow Efinix [AN 050](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=AN050) (managing Windows drivers) |
| RISC-V IDE | `efinity-riscv-ide-<ver>-windows-x64.exe`, or `chmod +x` then run `efinity-riscv-ide-<ver>-linux-x64.run`. Default folder `C:\Efinity\efinity-riscv-ide-<ver>\` or `~/efinity/efinity-riscv-ide-<ver>/`. About 4 GB |
| Efinity patches | Patch Utility (Efinity 2026.2+). If it rejects the patch, check `base_version` in the patch MANIFEST matches the installed Efinity |

## Steps
1. Take the list of FAILs from efinity-doctor.
2. For each, give the user the exact step from the table, or run it yourself if it needs no admin rights.
3. USB errors from the Programmer usually mean the driver: fix the driver before anything else.
4. Run efinity-doctor again and show the result.

## Related
efinity-doctor.

## Source
[Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p15-18, p159); [Installation UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-INSTALL); [Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p4-6).
