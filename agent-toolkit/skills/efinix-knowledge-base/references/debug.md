# Knowledge base: DEBUG

Entries use the format in `../SKILL.md`. IDs are `KB-DEBUG-nnn`; next free number: 002.

### KB-DEBUG-001: Ti375 hard SoC has two sets of JTAG ports
- **Symptom:** The hard SoC (`EfxSapphireHpSoc_slb`) has both `jtagCtrl_*` and `ut_jtagCtrl_*` ports; wiring them like a soft Sapphire SoC leaves OpenOCD unable to reach the CPU.
- **Applies to:** Ti375 / TJ375 with the hard Sapphire SoC (`efx_hard_soc`).
- **Cause:** `jtagCtrl_*` connect to the hard SoC block's `JTAGCTRL_*` pins in the Interface Designer; `ut_jtagCtrl_*` connect to the JTAG user TAP (`TCK`, `TDI`, `TDO`, `SEL`, `CAPTURE`, `SHIFT`, `UPDATE`, `RESET`).
- **Solution:** Wire them as Efinity's `Ti375C529_devkit` reference top does. `agent-toolkit/tools/soc_ports.py <project> --out <file>` writes the instance with both sets connected this way.
- **Fixed in:** n/a (hardware structure).
- **Verified:** Ti375C529 Development Kit, Efinity 2026.1, 2026-12 (GPIO read over JTAG with `jtag_read.py`).
- **Source:** Efinity `efx_hard_soc` Ti375C529 devkit reference design (`source/top_soc.v`, `Ti375C529_devkit.peri.xml`).
