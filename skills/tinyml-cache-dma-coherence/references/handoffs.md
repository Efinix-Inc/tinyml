# Investigating a tensor handoff

Create a compact ownership table: region/address/range, alignment, allocating owner, CPU/cache attributes, DMA/accelerator readers and writers, completion event, publication and reuse point. Distinguish physical RAM from linker region, arena reservation and active framebuffer storage.

Check these transitions where present:

| Transition | Establish from the actual platform |
|---|---|
| CPU fallback to accelerator | Completion of CPU stores, clean/writeback requirements, fences, accelerator cache invalidation/reinitialization |
| Accelerator to CPU | DMA/write completion versus interrupt notification, CPU invalidate/read visibility, partial-cache-line sharing |
| Camera to preprocessing | Completed-frame ownership, capture stopped or pinned safely, DMA header/packing and exact byte count |
| CPU renderer to display DMA | Completed pixel writes/cache maintenance before publication, safe buffer selection and ISR visibility |
| Repeated Invoke / another hart | Input restoration, arena aliasing, retained rolling-cache state and shared-cache users |

Prefer controlled experiments changing one factor when practical. Known-pattern reads/writes with traffic active/paused, cold/warm/repeated calls and model-derived regressions can narrow the problem; preserve negative results too. A pattern passing does not exonerate every model handoff. Distinguish a corrupt transfer/checksum from a checksum-valid numerical mismatch.

Operator-boundary CPU-cache maintenance and accelerator-cache reset passed the recorded super-resolution cases together with bounded ABS guards and camera quiescence. Earlier guards/quiescence alone failed later production cases. This is bounded evidence, not a universal recipe or proof of the precise underlying cause. On another platform first inspect driver/cache semantics, including whether reset is destructive or waits on an interrupt, before placing it in a critical section.

Measure added synchronization separately and include it in Invoke latency. Avoid a whole multi-megabyte loop inside an interrupt exclusion merely to make a diagnostic pass. Verify camera/display progress and all selected workers after any necessary bounded protection.
