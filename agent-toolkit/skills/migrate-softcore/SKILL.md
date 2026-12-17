---
name: migrate-softcore
description: "Port firmware to the Sapphire RISC-V SoC: soft-processor systems (Nios V, Nios II, MicroBlaze) or microcontroller code (STM32 HAL, Arduino, embedded Rust, other Cortex-M). Use when moving existing CPU or MCU firmware onto an Efinix FPGA."
---

# migrate-softcore

Port soft-processor firmware (Nios V, Nios II, MicroBlaze) or MCU firmware to the Sapphire RISC-V SoC.

## Steps
1. List what the old firmware uses: HAL/BSP calls, drivers, interrupts, memory map, linker script, RTOS.
2. Configure a Sapphire SoC in the IP Manager with matching peripherals and memory; generate it (efinity-build).
3. Create the app from the Sapphire BSP (sapphire-app-new).
4. Replace HAL calls with Sapphire BSP drivers; replace hard-coded addresses with names from `soc.h` (sapphire-memory-map).
5. Port interrupts to the RISC-V PLIC/CLINT model of the BSP.
6. Build with the RISC-V toolchain from the Efinity RISC-V IDE (sapphire-firmware-build); debug with sapphire-riscv-debug.

## Soft-CPU systems (Nios V, Nios II, MicroBlaze)
The source is a whole system (Platform Designer `.qsys`, Vivado block design) plus a HAL/BSP app. Inventory both before mapping.
1. **Where does `printf` go?** Read the BSP, not only `main.c`: Nios `hal_bsp/system.h` (`ALT_STDOUT`, `ALT_STDIN`) or `settings.bsp` (`hal.stdout`); MicroBlaze `xparameters.h` (`STDOUT_BASEADDRESS`). It is often the **JTAG UART**, not the serial UART. Sapphire has no JTAG UART: send that output to UART0 and say so in the report. Also check newline handling there (Nios HAL sends `\n` unchanged unless CRLF translation is enabled in the BSP).
2. **Map each component:**
   | Source (Nios / Platform Designer) | Sapphire / Efinix |
   |---|---|
   | Nios V / Nios II / MicroBlaze CPU | Sapphire SoC from the template (efinity-project-new); CPU clock may differ, delays use the CLINT so timing still matches |
   | PLL (altpll, IOPLL, clocking wizard) | The template's Efinix PLL (`templates.py` PLL lines); the reference clock is the board's, not the source board's |
   | Power-on reset sequencer, reset bridge | SoC reset from `i_arstn` + PLL locks (pattern P1) |
   | On-chip memory with the program in the bitstream | Bootloader copies the app from SPI flash (`USER_SOFTWARE_FLASH`) to RAM; the flash write is efinity-flash |
   | SDRAM / DDR controller | The template's external memory (HyperRAM/DDR) or the lean SoC's on-chip RAM |
   | `altera_avalon_uart`, `axi_uartlite` | UART0 (`uart_write`, `uart_writeStr`, `uart_read`) |
   | JTAG UART (stdout) | UART0 (see step 1) |
   | PIO output (`IOWR_ALTERA_AVALON_PIO_DATA(base, v)`, `XGpio_DiscreteWrite`) | SoC GPIO if present, else APB register (P3): `write_u32(v, addr)` |
   | PIO input (`IORD_ALTERA_AVALON_PIO_DATA`), edge capture / IRQ | APB register read `read_u32(addr)` with a 2-flop synchroniser in RTL; add edge capture or a PLIC interrupt only if the firmware uses it |
   | `usleep(us)`, `alt_busy_sleep` | `bsp_uDelay(us)` (or `clint_uDelay(us, hz, reg)`) |
   | `alt_irq_register`, `alt_ic_isr_register` | PLIC + trap handler (BSP interrupt examples) |
   | System ID, performance counter, Avalon/AXI interconnect, clock bridges | Drop (no equivalent needed) |
   | Board I/O the target lacks (8 LEDs, 4 DIP switches) | Map the low bits to what the board has (`templates.py` LED/input lines, efinix-board pin table); list dropped bits in the mapping table |
3. Report a **mapping table** (source component -> Sapphire, address, pins) next to the API table.

## MCU firmware (STM32, Arduino, embedded Rust, other Cortex-M)
The FPGA design around the SoC comes from efinity-project-new; this part is the firmware. Rewrite in C on the Sapphire BSP (the BSP and examples are C; keep Rust only if the user asks).
1. **Inventory** the source: entry point and main loop, every peripheral call, clock setup, interrupts, timing (delays, timers), panic/error handling. Fetch online sources into `.agent-cache\` (e.g. the raw.githubusercontent.com URL).
2. **Map** each item:
   | MCU source | Sapphire (BSP / FPGA) |
   |---|---|
   | Clock tree / PLL setup (`rcc`, `SystemClock_Config`, `clocks.freeze`) | Drop: clocks come from the FPGA PLL (`templates.py` shows CPU and peripheral MHz) |
   | UART init (pins, baud) | `bsp_init()` sets up `BSP_UART_TERMINAL` (UART0, 115200 8N1); pins are FPGA pins in the interface |
   | `serial.write` / `HAL_UART_Transmit` / `Serial.print` / `writeln!` | `uart_write(BSP_UART_TERMINAL, c)` per byte or `uart_writeStr(BSP_UART_TERMINAL, s)` (`driver/uart.h`, after `bsp_init()`) |
   | Polled `serial.read` / `HAL_UART_Receive` / `Serial.read` | `if (uart_readOccupancy(BSP_UART_TERMINAL)) c = uart_read(BSP_UART_TERMINAL);` |
   | GPIO output (`set_high/low`, `HAL_GPIO_WritePin`, `digitalWrite`) | SoC GPIO driver if `templates.py` lists GPIO; otherwise an APB slave register: `write_u32(value, IO_APB_SLAVE_N_INPUT)` (`driver/io.h`; data first, address second), see efinity-project-new |
   | Delays (`delay_ms`, `HAL_Delay`, `cortex_m::delay`) | `clint_uDelay(usec, hz, reg)` from `driver/clint.h` (CLINT base and clock in `bsp.h` / `soc.h`) |
   | Interrupt handlers (`#[interrupt]`, `USARTx_IRQHandler`) | PLIC + trap handler as in the BSP interrupt examples |
   | Active-low LED (e.g. Blue Pill PC13) | Keep the logic level as a `#define`; board polarity may differ |
   | `panic_halt`, `Error_Handler` | `while (1) {}` (or print and halt) |
3. **Keep the behaviour byte-exact.** Check each item against the source before writing C:
   | Source construct | Bytes it really sends / does |
   |---|---|
   | Rust `writeln!(tx, "..")` / `println!` | the text **plus `\n`** (so `"..\r\n"` becomes `\r\n\n`) |
   | Rust `write!` / C `printf("..")` / `HAL_UART_Transmit` | exactly the bytes given, nothing added |
   | Arduino `Serial.println(..)` | the text **plus `\r\n`**; `Serial.print` adds nothing |
   | Line end detection | which of `\r`, `\n` end a line; whether `\r\n` gives one or two lines; empty lines |
   | Buffer full | whether the overflowing byte is kept or dropped, whether the buffer is cleared, what is printed |
   | GPIO at reset | the pin level before the first write (e.g. Blue Pill PC13 low = LED **on** at boot) |
   | Echo, prompts, timeouts | only if the source does them |
   Write the findings into the firmware's header comment, put the logic in a hardware-free `.c`, and test every row (including overflow followed by a valid line) before building hardware.
4. **Test without a board or PC compiler.** This PC may have no `gcc`/`clang`/`cl`; that is normal. Use `agent-toolkit\tools\qemu_test.cmd <test.c> <logic.c> -I <dir>` (RISC-V GCC from the IDE + QEMU) as the "host test". Never download or install a compiler for this.
5. Build with sapphire-firmware-build; flash and check with efinity-flash and efinix-uart (`uart.py ... --raw` shows `\r` and `\n`).

## Rules
- Keep a table: old API -> new API, for review.
- Custom soft-CPU instructions or accelerators: flag them; they need RTL work.

## Related
sapphire-app-new, sapphire-firmware-build, sapphire-memory-map, sapphire-riscv-debug.

## Source
Intel AN 307 (vendor port structure); Efinix Titanium [Primitives](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TIPRIM) and [Interfaces](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=UG-TiINTF) UGs (needed for exact mappings); [Sapphire SoC UG](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=SAPPHIREUG).
