---
name: sapphire-jtag-chain
description: "Configure RISC-V debugging when several devices share one JTAG debugger in a daisy chain. Use when the board chains the Efinix FPGA with other JTAG devices."
---

# sapphire-jtag-chain

Configure RISC-V debugging when several devices share one JTAG debugger in a daisy chain.

## Steps
1. In the SoC IP configuration set **Connection Type = Daisy Chain** and **Additional Tap Devices (Max)** = N. The chain may then hold up to N + 1 devices. Regenerate.
2. Open `embedded_sw/<soc>/bsp/efinix/<bsp>/openocd/debug_<type>.cfg` for the first device's TAP (Trion hard, Titanium hard, or soft).
3. Give every device a name (`set _CHIPNAME...`) and add one `jtag newtap` per device, listed from the device closest to TDO to the one closest to TDI.
4. Fill each TAP's IR details:
   | Device | irlen | ircapture | irmask |
   |---|---|---|---|
   | Efinix soft TAP | 4 | 0x1 | 0xF |
   | Other devices | from their data sheets | | |
5. For each device running a Sapphire SoC add `target create <chip>.cpu0 vexriscv -chain-position <chip>.bridge ...` with `vexriscv jtagMapping 8 8 0 1 2 2 N N` (N = Additional Tap Devices, 1-8).
6. Start OpenOCD with the edited config (sapphire-riscv-debug) and confirm every TAP is found.

## Rules
- Regenerating the SoC overwrites the cfg: keep your edits in a copy and re-apply.
- Ask the user for IR values of non-Efinix devices; never guess them.

## Related
sapphire-riscv-debug.

## Source
[Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p34-36).
