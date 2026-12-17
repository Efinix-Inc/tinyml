---
name: efinity-project-new
description: "Create a new Efinity FPGA project (device, top module, sources, interface, SDC, optional Sapphire SoC) that builds from the command line. Use when starting a new design, a new board target, or a ported design that has no Efinity project yet."
---

# efinity-project-new

Create a new Efinity project that efinity-build can compile. Efinity has no command that creates a project: projects are made in the GUI Project Editor, which writes `<name>.xml`. So either copy and edit a known-good project file, or have the user create it in the GUI. Never write project XML from scratch.

## Inputs (ask for anything missing)
| Input | Example |
|---|---|
| Project name (ASCII, no spaces) | `led_blink` |
| Project folder | `cam_single\Ti60F225_led_blink` |
| Board / device | Ti60 F225 dev kit -> `Ti60F225` |
| Top module, HDL files, language | `top.v`, Verilog 2001 / SystemVerilog / VHDL-2008 |
| Input clocks and needed PLL outputs | 25 MHz in -> 100 MHz |
| Sapphire RISC-V SoC needed? | yes / no |

## Choose the route
First list what can be cloned: `python agent-toolkit\tools\templates.py . --device <device>` (e.g. `Ti180J484`, `Ti120J484`, `T120F324`). It prints each project's device, timing model, Sapphire SoC, UART and LED pins, PLLs and JTAG user TAP, marked `EXACT` (same device) or `FALLBACK` (same family, other device).

| `templates.py` result | Route |
|---|---|
| An `EXACT` project with a Sapphire SoC | **A. Clone and trim** (headless; board pins come from the template) |
| Only `FALLBACK` projects with a Sapphire SoC | **A2. Clone, retarget, re-pin** (headless; board pins must come from the user or the board's `.isf`) |
| Same device, no SoC needed | B. Template copy, skip step 7 |
| Nothing in the family | B with the GUI fallback in step 1 |

## Route A: clone and trim (headless)
Everything the board needs (device, timing model, PLL, UART and LED pins, JTAG user TAP, Sapphire configuration) is copied from a working project for the same device and board, so nothing is guessed and no GUI is needed.

1. **Template**: the `EXACT` project whose SoC has the peripherals you need. Read its `soc` lines from `templates.py`: CPU clock, peripherals, **GPIO (NONE: turn it on with `--soc-set GPIO0=1 GPIO0Width=<n>`, not an APB register)**, APB slave addresses, **external memory** and the boot copy address. Its UART, LED, PLL and JTAG lines are the board's real pins. The `SoC clocks` line shows which PLL output feeds each SoC clock: keep those outputs and PLLs even if their names suggest a removed block (e.g. a peripheral clock named `i_mipi_rx_pclk`); `trim_project.py` refuses to drop them. The `must keep for boot` line lists what a Sapphire design needs to boot even when the app only uses the UART (SPI0 flash pins, external memory, SoC PLLs); keep all of it and do not re-derive it.
2. **Decide what to keep** before copying:
   - **External memory** (`templates.py` says `external memory`, or the boot copies firmware to an address outside on-chip RAM, e.g. `0x1000` with HyperRAM): keep the memory controller IP (e.g. `hbram`), its PLL and all its pins (`hbc_*`). On EVSoC-style Ti60 projects the firmware runs from HyperRAM, so it is always kept.
   - **Pins**: reset input, reference clock input, UART RX/TX, the LED, boot-flash SPI pins (the bootloader reads the firmware over SPI0), memory pins.
   - **RGB LED**: if the LED pin is one colour of an RGB LED (template pin names like `LED1_R`/`LED1_G`/`LED1_B`, or the board schematic), keep the other colour pins of the same LED too (add them to `--keep-gpio`), so P5 can drive them off. A pin dropped by the trim is left undriven and its colour may stay lit.
   - **PLLs/clocks**: the PLL(s) that make the SoC, peripheral and memory clocks; drop the rest.
   - **Pin names**: template names that no longer describe the job (Ti60F225 `hbc_cal_pass` = D17 green, `LED1_R` = D17 red, `o_led` = D17 blue) can be renamed in step 3 with `--rename hbc_cal_pass=led_g LED1_R=led_r o_led=led_b`; the top RTL then uses the new names. `--keep-gpio` and `--tie` still take the template names.
   - **Tied pins**: `templates.py` marks template outputs that are constants (`TIED gnd`/`TIED vcc`, e.g. Ti60F225 `LED0_R/G/B`, `LED1_R`). To drive one from RTL, keep it and pass `--tie <pin>=none`; to keep an unused LED colour off without RTL, keep it tied (`--tie <pin>=gnd` for active-high LEDs). Never edit `.peri.xml` by hand (sed) for this.
   - **SoC size: lean by default.** Use the **lean SoC** (pass `--soc-set DDR=0 OCRSize=<power of 2 >= app + stack + 1 KB bootloader, e.g. 32768> GPIO0=1 GPIO0Width=<LED/switch bits>` to `trim_project.py` in step 3, and drop the memory IP, its PLL and pins) whenever the source program runs from on-chip memory (MCU flash/SRAM such as STM32, Nios/MicroBlaze on-chip RAM such as `ONCHIP_PROGMEM`) and uses no external RAM. It matches the source and saves logic, clocks and timing margin (Ti60F225: logic about 20% -> 10%, global clocks 8 -> 3-4). Keep the template's full SoC only when the app needs external RAM (frame buffers, heap larger than on-chip RAM, Linux) or the user asks for it. State the choice and the reason in the report.
3. **Clone and trim in one call** (copies `<t>.xml`, `.peri.xml`, `.sdc` and the kept `ip\` folders, then fixes project name, top module, design files, IP list, include paths, debug profile; removes unkept pins, PLLs, clock outputs, MIPI blocks and every SDC line that names them):
   ```
   python agent-toolkit\tools\trim_project.py --template <t-folder> --out <new-folder> --name <name>
          --keep-ip SapphireSoc hbram --design-file ip/hbram/hbram.sv
          --keep-gpio i_arstn pllin o_led "system_uart_0_io_(rxd|txd)" "system_spi_0_io_.*" "hbc_.*"
          --drop-pll <unused PLL> --drop-clock <unused PLL outputs> [--tie LED0_B=none ...]
          [--soc-set DDR=0 OCRSize=32768 GPIO0=1 GPIO0Width=8 ...] [--rename hbc_cal_pass=led_g ...]
   ```
   **Lean SoC in the same call**: pass the SoC changes as `--soc-set` (same syntax as `gen_soc.cmd --set`). The trim then writes them into the copied `settings.json`, knows which SoC clocks the new SoC still has (with `DDR=0` there is no `io_memoryClk`, so the HyperRAM PLL, e.g. Ti60F225 `pll_inst3`, can go in `--drop-pll`) and checks interrupt IDs. One trim, one SoC generation: never trim into a staging folder and trim again.
   **Interrupt IDs**: enabling a block can reuse an ID another enabled block has (Ti60F225 template: `GPIO0_INT_ID0=6` = `USER_0_INTR_ID=6`). The trim and `gen_soc.cmd` stop with `FIX: ... GPIO0_INT_ID0=8`; add that to `--soc-set`. The IP Manager's own message for this is `[CONCAT_VALIDATE_PARAMS]` followed by an unrelated `FileNotFoundError`.
   The Sapphire SoC IP is copied as `settings.json` only; step 4 generates the rest, so no stale SoC files are left.
   Run with `--dry-run` first; it lists kept and dropped pins and warns about keep patterns that matched nothing. It never changes pin locations, I/O standards or PLL settings of kept blocks.
4. **Generate the SoC and BSP**: `agent-toolkit\tools\gen_soc.cmd <new-folder>` (sets up Efinity, including `EFINITY_USER_DIR`, then runs `gen_sapphire.py`).
   **Lean SoC** (optional, see step 2): pass the parameters as `--soc-set` in step 3 (preferred: one pass), or later with `gen_soc.cmd <new-folder> --set DDR=0 OCRSize=32768 GPIO0=1 GPIO0Width=8` (no external memory, 32 KB on-chip RAM, GPIO for LEDs/switches). Drop the memory controller IP, its PLL and pins in step 3, and keep `Frequency`/`PeriFrequency` equal to the PLL outputs feeding the SoC clocks. Without DDR the generated bootloader sits at the top of on-chip RAM and copies the app from `USER_SOFTWARE_FLASH`, so the app must fit in on-chip RAM minus about 1 KB; check `bootloaderConfig.h` after generating.
5. **Write the top RTL** `<name>.v`. Start from the generated instance skeleton instead of the template's top file: `python agent-toolkit\tools\soc_ports.py <new-folder> --use uart0 spi0 apb0 ddrA --out .agent-cache\soc_inst.v` (groups every SoC port, wires JTAG to the interface's JTAG user TAP, ties off every group not in `--use`, marks the rest `/* TODO */`). Read the template's top RTL only for memory-controller pins not covered by the patterns below. Connect clock, reset, UART, JTAG debug and memory; tie unused SoC inputs to their inactive value; leave unused outputs open. Top-level port names must match `<name>.peri.xml`. Use the patterns in **Top RTL patterns** below as they apply.
6. **Firmware app**: sapphire-app-new in `embedded_sw\<SoC>\software\standalone\<app>`. Put hardware-free logic in its own `.c` and test it with `agent-toolkit\tools\qemu_test.cmd` (no board, no PC compiler needed).
7. **Build** with efinity-build using `skip-ip` (the SoC is already generated): `agent-toolkit\tools\build.cmd <folder> <app> skip-ip`, then `python agent-toolkit\tools\reports.py <folder>` for resources and slack. Fix errors from the first build (usually a top port that is not in the interface or an interface signal not in the top) and rebuild.

## Top RTL patterns (Route A/A2 step 5)
Names in `<>` come from your `<name>.peri.xml` and the generated SoC template; never copy them from another project.

**P1. Reset (every Sapphire design).** Hold the SoC in reset until every PLL is locked and the reset pin is released; release the PLL resets from the pin.
```verilog
wire soc_async_reset = ~(<pll_a_locked> & <pll_b_locked> & <reset_pin_n>);  // -> SoC io_asyncReset
assign <pll_a_rstn> = <reset_pin_n>;
```

**P2. External memory, controller connected straight to the SoC** (when `templates.py` says `external memory` and the trimmed design has no interconnect between them, e.g. Sapphire + `hbram` HyperRAM IP). The SoC's `io_ddrA_*` half-duplex AXI port maps one-to-one onto the controller's `io_*` port: same names after the prefix, same widths (read widths from both templates). Leave SoC-only outputs (`region`, `cache`, `qos`, `prot`) open; drive `io_ddrA_b_payload_resp` with `2'b00` if the controller has no `b` resp. The only width mismatch seen so far: SoC lock is 1 bit, `hbram` lock is 2 bits.
```verilog
// SoC side:  .io_ddrA_arw_valid(m_arw_valid), ... .io_ddrA_arw_payload_lock(m_lock), ... (all channels arw, w, b, r)
<mem_ctrl> u_mem (
  .rst(<SoC io_memoryReset>), .io_axi_clk(<memory clock = memory PLL output>),
  .io_arw_valid(m_arw_valid), /* ... same for every arw/w/b/r signal ... */
  .io_arw_payload_lock({1'b0, m_lock}),
  /* memory pins (hbc_*), calibration and PLL-phase ports: copy from the template project's top */
);
```

**P3. Output register on an APB slave** (last resort: only when GPIO cannot be turned on, e.g. the user forbids SoC changes; otherwise use `--soc-set GPIO0=1`). One 32-bit register at offset 0 of a free `io_apbSlave_<n>` port, clocked by the SoC peripheral clock; firmware writes it with `write_u32(value, IO_APB_SLAVE_<n>_INPUT)`.
```verilog
reg [<W>-1:0] r_out;
always @(posedge <peripheral clk> or posedge <SoC io_peripheralReset>)
  if (<SoC io_peripheralReset>) r_out <= 0;
  else if (psel & penable & pwrite & (paddr[15:2] == 0)) r_out <= pwdata[<W>-1:0];
assign <out pins> = r_out;
// SoC: .io_apbSlave_<n>_PREADY(1'b1), .io_apbSlave_<n>_PRDATA({{(32-<W>){1'b0}}, r_out}), .io_apbSlave_<n>_PSLVERROR(1'b0)
// Unused APB slaves: PREADY 1'b1, PRDATA 32'd0, PSLVERROR 1'b0, outputs open.
```
If the board's LED polarity is unknown, make it a firmware `#define` and report it as unverified.

**P4. JTAG debug (every Sapphire design with a JTAG user TAP).** `soc_ports.py` writes this for you:
```verilog
.jtagCtrl_tck(<jtag>_TCK), .jtagCtrl_tdi(<jtag>_TDI), .jtagCtrl_tdo(<jtag>_TDO), .jtagCtrl_enable(<jtag>_SEL),
.jtagCtrl_capture(<jtag>_CAPTURE), .jtagCtrl_shift(<jtag>_SHIFT), .jtagCtrl_update(<jtag>_UPDATE), .jtagCtrl_reset(<jtag>_RESET)
```
`<jtag>` is the `efxpt:jtag` name in `<name>.peri.xml` (e.g. `jtag_inst1` on JTAG_USER1).

**P5. RGB LED: drive the other colours off.** When the design's LED is one channel of an RGB LED, every other channel of that LED is an output driven to its off level, so only the colour the design asks for lights. Check all three channels of the LED, not only the one you use:
```verilog
assign o_led   = r_out[0];   // the channel the design drives
assign o_led_r = LED_OFF;    // other channels of the same LED: constant off
assign o_led_g = LED_OFF;    // LED_OFF = 1'b0 for active-high, 1'b1 for active-low
```
- A channel the trim removed: keep it (step 2) and tie it off, never leave it undriven. Without RTL: keep the pin with `--tie <pin>=gnd` (active-high) in step 3; then it must not be a port of the top RTL.
- A channel the template uses as a status output (e.g. Ti60F225 D17: green = `hbc_cal_pass`, red = `LED1_R`, blue = `o_led`): tie it off unless the user asked for that status, and say so in the report.
- Polarity: an undriven or status-driven channel that lights while the signal is 1 means active-high. If unknown, use the same `#define`/parameter as the LED and report it as unverified.
- On the board, check that the LED shows the single expected colour (e.g. blue only), not a mix such as white or yellow.

## Route A2: clone, retarget, re-pin (other device, same family)
Use when there is no project for the target device. The SoC configuration and project settings come from a same-family project; the device and pins do not.
1. **Pins first**: get the target board's UART TX/RX, LED and reference-clock pins (with I/O standards) from the user's prompt, the board's `.isf` (Efinix board examples), or the board user guide. If none of these gives them, stop and ask once; never reuse a template's pins on a different board.
2. Do Route A steps 2-3 from the `FALLBACK` project (`trim_project.py` keeps no pins you do not list; list none of the template's board pins), and also set the target `efx:device`, its package and `efx:timing_model` in `<name>.xml` (exact names from the user, the board documentation or the Project Editor's device list).
3. Route A step 4 (`gen_soc.cmd`; `gen_sapphire.py` reads the device from the project file, so the SoC is generated for the target device).
4. **Interface**: do not trim the template's `.peri.xml`; build a new one with the Interface Designer Python API (example: `%EFINITY_HOME%\project\pt_demo\script\build_ptdemo.py`) containing only: one PLL from the board's reference clock with the SoC clock output(s), UART RX/TX GPIO, the LED GPIO and the JTAG user TAP the SoC uses (same JTAG_USERn as the template). Keep the template's signal names so the top RTL and SDC match.
5. Route A steps 5, 6, 7. Run efinity-doctor's version checks: the target device must be supported by the installed Efinity and RISC-V IDE.

## Route B: template copy
1. **Pick a template**: the closest existing project with the same family and device, from this repo, the board's Efinix example designs, or the examples in `%EFINITY_HOME%\project\` (e.g. `helloworld`). Check a candidate with `python agent-toolkit\tools\project.py <folder>` (prints NAME, FAMILY, DEVICE, SOC).
   - No suitable template: the user creates the project in the GUI (start it with `<efinity>\bin\setup.bat --run`), **File > Create Project**, then continue at step 5. Give the user these values for the Project Editor:
     | Tab | Fill in |
     |---|---|
     | Project | Name; Location = the repo folder (the default is `C:\Users\<user>\.efinity`, change it); family, device, timing model |
     | Design | Top module (required from 2024.2); default HDL version; add design files by relative path |
     | Constraint (Design tab) | `.sdc` file; `.isf` file if the board has one |
     | Synthesis, Place and Route, Bitstream Generation, Debugger | Leave defaults (Bitstream Generation default is SPI active) |
2. **Copy**: create the new folder and copy only the template's `<template>.xml` to `<name>.xml`. Do not copy `outflow\`, `work_*\` or `ip\`.
3. **Edit the copy**, changing only elements that already exist in it:
   - the project `name` attribute (root `efx:project` element)
   - family, device and timing model in `efx:device_info` (take exact names from the template, the Project Editor's device list or the board documentation; ask if unsure, never guess)
   - top module and language setting
   - source file list: remove the template's files, add the new ones
   - remove the template's IP, SDC and debug entries that do not belong to the new design
4. **Check**: `python agent-toolkit\tools\project.py <folder>` prints the new NAME, FAMILY and DEVICE. Optionally ask the user to open it once in the GUI (`efinity --project <name>.xml` after `setup.bat`) to confirm Efinity accepts it.
5. **Interface** (`<name>.peri.xml`): start from the board's `.isf` if Efinix provides one and import it (efinity-interface); otherwise ask the user to add the clocks, PLL and GPIO in the Interface Designer.
6. **Constraints**: write `<name>.sdc` with a `create_clock` for every input clock and PLL output (efinity-sdc-write) and add it to the project.
7. **Sapphire SoC** (only if needed): the user configures it in the IP Manager, which writes `ip\<SoC>\settings.json` and the `embedded_sw\<SoC>\` BSP. Create the first firmware app with sapphire-app-new.
8. **First build**:
   - With a Sapphire SoC: efinity-build (`agent-toolkit\tools\build.cmd <folder> <app>`).
   - FPGA only: `build.cmd` needs a firmware app, so instead run `efx_run.bat <name>.xml` in the project folder after `agent-toolkit\tools\env.cmd`, then `python agent-toolkit\tools\timing.py <folder> <name>`.
9. **Version control** (efinity-vcs): commit `<name>.xml`, `<name>.peri.xml`, the SDC, sources and `ip\*\settings.json`; ignore `outflow\`, `work_*\` and firmware `build\`.

## Rules
- **Checks only a person can make** (LED colour, a display, a button press): do not stop the run to ask. Finish every automated step, then list them in the final report under "To check on the board", each with the expected result (e.g. "D17 blue only after `hi`, off after `abc`"). Stop to ask only when the next step depends on the answer.
- Routes A and A2 keep the template's SoC configuration (memory, peripherals, clock) unless the lean SoC is chosen. Change SoC parameters only with `gen_soc.cmd <folder> --set KEY=VALUE` (or the user in the IP Manager); never hand-edit `settings.json`.
- **Version control**: generated files (SoC outputs, BSP, `tool\`, `cpu0.yaml`, example apps, `outflow\`, `work_*\`, `build\`) must be ignored by the repo `.gitignore` (add the missing lines with efinity-vcs); if example apps are ignored, un-ignore your own app folder as sapphire-app-new describes. Check `git status` before any commit.
- Create the project with the Efinity version the team uses (efinity-doctor): opening it in a newer Efinity upgrades the file, and project files are not backward compatible.
- ASCII names and paths, no spaces.
- If Efinity refuses to open the edited `.xml`, restore the template copy and use the GUI route (step 1).

## Output
New folder layout, device, top module, source list, first build result (PASS/FAIL and worst slack).

No `python` on PATH? Run the same tool with Efinity's Python: `agent-toolkit\tools\efx.cmd <tool>.py <args>` (from Git Bash: `cmd.exe //c "agent-toolkit\tools\efx.cmd" <tool>.py <args>`; on Linux: `agent-toolkit/tools/efx.sh <tool>.py <args>`).

## Related
efinity-doctor, efinity-interface, efinity-sdc-write, sapphire-app-new, efinity-build, efinity-vcs, migrate-inventory.

## Source
Efinity online user guide: Project Editor (efinixinc.com/docs-html/efinity/topics/efn-project-editor.html), Quick Start, efx_run Script, Appendix Shortcuts; project file format from agent-toolkit\tools\project.py.
