# Candidate evidence and resumption

Keep a machine-readable candidate record with:

- Model/reference input hashes; board/project/core IDs; reference paths/hashes.
- Requested and emitted modes, Standard/Lite parallelism, AXI width, cache enable/depth and generated-definition hash.
- Runtime, IP/BSP, compiler and FPGA source/config fingerprints; artifact paths/hashes.
- Stage status, exact command/exit code, start/end UTC, elapsed time and log path.
- Routed target/max-analyzed frequency and setup/hold per clock, resources, timing cuts/unanalyzed domains, firmware sections/arena/image sizes.
- Reference tolerance and differences; hardware readback; UART raw/escaped indexes; preprocessing/Invoke/postprocessing samples and FPS.

Use distinct states for not run, running, passed, failed, interrupted and unverified. Preserve failed artifacts/logs before rebuilding. A disappeared host process has unknown exit/duration unless independently recorded; last UART flush is not its exact termination time.

On resume, inspect actual processes/artifacts, validate ownership and fingerprints, and restart only the invalid stage. A missing/short capture does not justify rewriting flash: observe the running board or perform an authorized boot-only recovery when complete startup evidence is needed. Keep handoff gaps explicit.

Retain one serial reader. Open it before an authorized start, flush raw bytes continuously, preserve escaped bytes without newline normalization and choose a capture window from startup plus reference runtimes. Fatal output invalidates validation even after a success marker.

Compare aggregate Invoke FPS as calls divided by total Invoke time, separately from pipeline throughput and sensor FPS. Keep warmup and SW-validation passes out of steady accelerated summaries. Use the same input/model pair for controlled speedup; label differing live scenes as such.

Do not promote an unexplained crash to fixed because a later candidate passed. Report finite observation length and unresolved faults. Finish by releasing only owned resources without an unrequested reset; preserve the selected verified artifacts and report any unverified display or true power-cycle boot.
