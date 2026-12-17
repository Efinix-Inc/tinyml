# Camera/display DMA control gates

Before an expensive model run, exercise the selected design's acquire/pause/publish/resume transitions with a cheap smoke path. Test active-to-complete, pending completion during pause, shared display IRQ during re-arm, timeout and repeated resume. Use a small state/register mock where useful, then verify the real board path when authorized; mocks do not establish physical DMA behavior.

- ISR-shared flags need matching declarations/definitions and the platform's visibility rules. Bare-metal volatile is not a cross-hart synchronization primitive or a substitute for ordering/ownership.
- Pausing at completion must acknowledge/mask the relevant pending channel interrupt as documented. Returning without acknowledgement can keep a shared level interrupt asserted. A timeout in the main loop cannot recover while an ISR spins indefinitely.
- Re-arm against the shared IRQ atomically: do not publish an active flag while the channel is still idle. Preserve prior interrupt state and order configuration, channel start, sensor trigger and state publication using actual driver semantics.
- Choose a bounded pause deadline and a host capture deadline appropriate to the phase. Clear/re-enable only the intended channel; keep display progress independent where the design permits it.
- Treat camera quiescence during a long Invoke as a deliberate scheduling policy. Record frame freshness, skipped sensor frames and display behavior; an initial startup sample can predate lengthy reference checks.

Map the actual SoC's API, interrupt source and pending-clear behavior. Do not reuse Ti180 addresses, registers, opcodes or timeout values as board-independent defaults. Use cache-dma-coherence for tensor visibility and inference-validation for numerical acceptance.
