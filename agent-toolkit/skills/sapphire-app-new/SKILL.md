---
name: sapphire-app-new
description: "Create a new Standalone or FreeRTOS firmware app from the Sapphire BSP, or bring existing code in, so it builds and gets debug launch configs. Use when starting new firmware or importing custom code."
---

# sapphire-app-new

Create a new Standalone or FreeRTOS firmware app from the Sapphire BSP, or bring existing code in, so it builds from the command line and the RISC-V IDE gets debug launch configs.

## Steps
1. Find the SoC folder: `embedded_sw/<soc>/` (if several SoCs, ask which). Confirm `embedded_sw/<soc>/bsp/` exists.
2. Choose the category folder: `embedded_sw/<soc>/software/standalone/` or `.../freertos/`. A new folder at the same level becomes a new category.
3. Create `<app>/` (no spaces in the name) by copying the closest bundled example (e.g. `software\standalone\uart`), then rename `PROJ_NAME`. A working standalone makefile (Sapphire BSP, Efinity 2026.1):
   ```make
   PROJ_NAME=<app>

   STANDALONE = ..

   CFLAGS+=-DSMP

   SRCS = 	$(wildcard src/*.c) \
   		$(wildcard src/*.cpp) \
   		$(wildcard src/*.S) \
   		${STANDALONE}/common/start.S

   include ${STANDALONE}/common/bsp.mk
   include ${STANDALONE}/common/riscv64-unknown-elf.mk
   include ${STANDALONE}/common/standalone.mk

   LDSCRIPT = ${BSP_PATH}/linker/default.ld
   ```
   `bsp.mk` builds `BSP_PATH` from the `BSP` variable: `build.cmd` sets `BSP=efinix/<dir under bsp\efinix>` automatically; when running `make` by hand pass it (`make BSP=efinix/EfxSapphireSoc`). Keep the include lines as in the copied example; FreeRTOS examples differ.
4. FreeRTOS apps: use the kernel bundled with the BSP unless the user names another.
5. Put hardware-free logic (parsers, state machines) in its own `.c` with no register access, so it can be tested without a board: `agent-toolkit\tools\qemu_test.cmd <test.c> <logic.c> -I src`.
6. Build once with sapphire-firmware-build.
   If the repo `.gitignore` ignores the generated BSP example apps, un-ignore yours by appending one line such as `!<project>/embedded_sw/<soc>/software/standalone/<app>/` (keep its `build/` ignored).
7. Tell the user: in the RISC-V IDE, import with **Import > Efinix Makefile Project** (the IDE treats any folder with a makefile as a project). Launch configs are generated per TAP: `_trion` / `_ti` / `_tz` (hard TAP), `_softTap`, and `_mc` variants when the SoC has more than one core.

## Rules
- Create and edit source files with the editor/write tool, not shell heredocs or `echo`: shells rewrite escape sequences such as `\r\n` inside C strings.
- No PC C compiler is needed: hardware-free logic is tested with `qemu_test.cmd` (see sapphire-qemu).
- Never edit files under `bsp/`; they are regenerated with the SoC.
- If the IDE was opened via the Efinity IDE Launcher (2025.1+), the workspace lives in `embedded_sw/<soc>/`.

## Related
sapphire-firmware-build, sapphire-riscv-debug, sapphire-memory-map.

## Source
[Efinity RISC-V IDE UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-EFN-EMBEDDED-IDE) (pages as of v1.0: p8-11, p16-23, p27-29).
