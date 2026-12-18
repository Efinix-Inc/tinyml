# Build invalidation and capacity

Fingerprint evidence inputs, not a whole directory containing changing reports. Include model/input/reference options, runtime/kernel/registration and platform callback sources, bundled library/compiler/flags, generated BSP/IP settings, selected hardware definitions/RTL/SDC and actual bitstream. Record the hashes with each result (skill efinity-run-log for run records); a matching hash is a reason to reuse a result, not proof that it is still valid.

| Change | Re-evaluate |
|---|---|
| Host parser/report only | Reprocess saved bytes; no automatic build/flash |
| Model/quantization/layout/reference input | Support/generation as affected, firmware, references and board correctness |
| Kernel/resolver/compiler/library/platform memory policy | Firmware, affected software fixtures and board execution; FPGA only if hardware inputs changed |
| Firmware camera scheduling/decoder | Firmware and smoke/live checks; RTL when hardware geometry/protocol changed |
| RTL/core definitions/constraints/IP | Matching generated IP/BSP, FPGA, routed timing, firmware contract and board validation |

Model data can reuse a matching bitstream when supported by its actual acceleration/fallback contract. Firmware-only programming requires the known matching bitstream and board/loader identity. Settings changes that affect generated hardware are not firmware-only. Reuse PC mathematical fixtures separately from privileged cache/IRQ board evidence.

Budget four different capacities: analyzer arena, firmware tensor arena, linked application/physical RAM, and actual boot-ROM firmware-copy range/flash layout. Also map camera/display/preprocess buffers and stack/heap regions. Measure actual ELF sections/image and arena use; reserve is not runtime high-water. Inspect the embedded boot code when it differs from a generated bootloader configuration. Change settings and regenerate BSP/IP as appropriate; never hide capacity errors in generated linker output.

Do cheap model/registration/Prepare fixtures, changed-object compilation and DMA state smoke checks before long software references or programming. Include newly introduced pause/re-arm paths in that review. Use make all and nonempty ELF/BIN checks; preserve library/startup integration. Ensure make tracks changed headers and embedded incbin/model assets (dependency files or explicit prerequisites), so a successful relink cannot be mistaken for compiling a missing edit.

Run tools through `agent-toolkit\tools\efx.cmd` with argument lists. Retain artifact snapshots and exact commands before each flash. Do not rerun a validated phase solely because reporting continued in another chat turn; check its fingerprints and outstanding concerns first.
