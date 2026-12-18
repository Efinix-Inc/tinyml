---
name: tinyml-cache-dma-coherence
description: "Find why TinyML inference differs between software and accelerated runs, or between repeated runs, at CPU/accelerator/DMA hand-offs: CPU data cache, accelerator cache, buffer ownership and ordering. Use when software inference passes but accelerated or repeated inference gives different results."
---

# tinyml-cache-dma-coherence

Find where data written by one side (CPU, accelerator, DMA) isn't seen correctly by another. Operator maths
belongs to tinyml-runtime-port, camera and display state to tinyml-vision-integration; combine with
tinyml-multicore when buffers or caches are shared between harts. Investigation guide:
`skills/tinyml-cache-dma-coherence/references/handoffs.md`.

## Steps
1. **Keep the evidence.** The failing frozen input, complete outputs, the exact image and configuration, and the
   last good result.
2. **Facts of the platform.** Cache line and burst alignment, memory attributes, buffer lifetimes, the cache APIs
   in the BSP and drivers, when hardware work is really complete, and the cores involved. The CPU data cache and
   the accelerator's cache are separate: one flush doesn't cover both.
3. **Find the first divergence** with per-node records and full comparisons, kept small. Hashes alone don't prove
   equality, and tracing itself changes cache state and timing.
4. **Fix with the platform's own synchronization** after reading its contract: where CPU writes become visible,
   where external writes become visible to the CPU, and whether the accelerator cache is still valid after a CPU
   fallback writes a reused address. Then remove tracing and test the production path again.
5. **Prove it** with full static and repeated live references for this model and input.

## Traps
- Don't copy custom opcodes, blanket cache resets, cache sizes or long interrupt masking between boards. Keep the
  previous interrupt state, keep critical sections short and measured, and never reset a cache another worker
  still uses.
- A workaround that changes the user's settings is a configuration change: ask.
- Report the combined mitigations; a later pass doesn't prove which one was the root cause. A memory test or
  positive timing slack doesn't prove long-term stability.
