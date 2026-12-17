---
name: sapphire-memory-map
description: "Extract the SoC address map from the generated BSP and check it against firmware headers. Use before flashing firmware changes or when a peripheral doesn't respond."
---

# sapphire-memory-map

Extract the SoC address map from the generated BSP and check it against the firmware's own headers and linker map. Use `agent-toolkit/tools/memmap.py`.

## Steps
1. Find the BSP: `embedded_sw/<soc>/bsp/`. The generated `soc.h` is under `bsp/efinix/<bsp>/include/` (`<bsp>` is the one folder under `bsp/efinix/`, e.g. `EfxSapphireSoc`, or `EfxSapphireHpSoc_slb` on Ti375).
2. Run `python agent-toolkit/tools/memmap.py --soc <path>/soc.h --check <app>/src` to list every address define in `soc.h` and every address define in the app's headers, and flag names present in both with different values.
3. Also compare:
   - `build/<app>.map` (from sapphire-firmware-build): code and data fit in the RAM regions from `soc.h`.
   - `bsp/efinix/<bsp>/openocd/sapphire_soc_xsvd.json`: peripheral base addresses used by the IDE register view.
   - `FAMILY_TYPE_TITANIUM` / `FAMILY_TYPE_TOPAZ` in `soc.h` (2025.1+) matches the board.
   - Firmware flash address (efinity-flash) matches the boot address.
4. Report mismatches only.

## Rules
- `soc.h` is generated: fix the app headers or regenerate the SoC, never hand-edit `soc.h`.

No `python` on PATH? Run the same tool with Efinity's Python: `agent-toolkit\tools\efx.cmd <tool>.py <args>` (from Git Bash: `cmd.exe //c "agent-toolkit\tools\efx.cmd" <tool>.py <args>`; on Linux: `agent-toolkit/tools/efx.sh <tool>.py <args>`).

## Related
sapphire-firmware-build, efinity-flash, sapphire-riscv-debug.

## Source
Toolkit practice (not from an Efinix user guide); [Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p24, p29, p42).
