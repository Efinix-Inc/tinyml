---
name: efinix-boot-debug
description: "Find out why a programmed FPGA doesn't run by checking UART, the configuration status register, programming options and firmware offset in order, and decode Programmer errors. Use when flashing succeeded but the board shows nothing or the wrong behaviour."
---

# efinix-boot-debug

Find out why a programmed FPGA does not run, by checking UART, configuration status, programming options and firmware offset in that order, and decode Programmer errors.

## Steps (stop at the first failure)
1. **UART** (efinix-uart): any output at all after reset? Output but wrong -> firmware problem (sapphire-riscv-debug).
2. **Configuration status register**: ask the user to read the CSR in the Efinity Programmer and paste it. Check:
   | Bit / field | Meaning if wrong |
   |---|---|
   | `CDONE` = 0 | Configuration did not finish |
   | `IN_USER` = 0 | FPGA not in user mode |
   | `NSTATUS` low | Configuration error |
   | `SYNC_PAT_FOUND` = 0 | Bitstream not found at the expected address or wrong mode |
   | CRC32 errors | Corrupt or wrong-device bitstream |
   | `USERCODE` | Confirms which build is loaded |
3. **Options vs mode**: bitstream options (active/passive, width, 4-byte addressing, clock) must match the Programmer mode and board straps.
4. **Firmware offset**: firmware flashed at the address the SoC bootloader reads from: `USER_SOFTWARE_FLASH` in `embedded_sw/<soc>/software/standalone/bootloader/src/bootloaderConfig.h` (commonly 0x380000; 0x500000 on Ti375). `flash.py` prints which address it used. Image size fits in the erased range.
5. **Programmer errors**: look up the exact message in the Programmer message table of the [Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) and give its fix.

## Output
Which step failed, the evidence and the fix.

## Related
efinity-flash, efinix-uart, efinix-board, sapphire-memory-map, efinix-knowledge-base (look the error or question up there first).

## Source
[Efinity Software UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-SOFTWARE) (pages as of v19.0: p159-180).
