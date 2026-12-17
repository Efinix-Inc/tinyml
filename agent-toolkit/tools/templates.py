"""List every Efinity project in this repo that can be cloned for a new design.

Usage: python templates.py [repo-root] [--device Ti180J484]
For each project (*.xml whose root is efx:project) prints: folder, device, family, timing model,
Sapphire SoC folder, the SoC configuration from ip/<SoC>/settings.json (CPU clock, peripherals,
APB slaves, external memory, boot address), and from <name>.peri.xml the UART pins, LED-like
outputs, PLLs (reference frequency + output clocks) and JTAG user TAP. With --device, only exact device matches are shown,
then other projects of the same family as fallbacks.
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PRJ = "{http://www.efinixinc.com/enf_proj}"
SKIP = {"outflow", "work_syn", "work_pnr", "work_pt", "ooc", "sim", ".git", "embedded_sw", "node_modules"}


def projects(root):
    for x in sorted(root.rglob("*.xml")):
        if x.name.endswith(".peri.xml") or SKIP & set(x.relative_to(root).parts):
            continue
        try:
            r = ET.parse(x).getroot()
        except ET.ParseError:
            continue
        if r.tag != PRJ + "project":
            continue
        info = r.find(PRJ + "device_info")
        get = lambda tag: (info.find(PRJ + tag).get("name") if info is not None and info.find(PRJ + tag) is not None else "")
        socs = sorted(p.parent.name for p in x.parent.glob("ip/*Sapphire*/settings.json"))
        yield {"folder": x.parent.relative_to(root).as_posix(), "xml": x.name, "name": r.get("name"),
               "family": get("family"), "device": get("device"), "timing": get("timing_model"),
               "soc": ",".join(socs), "peri": x.parent / f"{r.get('name')}.peri.xml"}


def _num(v):
    m = re.search(r"'[dD](\d+)$|'[hH]([0-9a-fA-F]+)$|^(\d+)$", str(v).strip())
    if not m:
        return None
    return int(m.group(1)) if m.group(1) else (int(m.group(2), 16) if m.group(2) else int(m.group(3)))


def _on(v):
    return str(v).strip().endswith("'b1") or str(v).strip() == "1"


def hard_soc_conf(folder):
    """settings.json conf of a hard Sapphire SoC (Ti375 EfxSapphireHpSoc_slb: SYS_FREQ, PERI_*), else None."""
    for sj in sorted(folder.glob("ip/*Sapphire*/settings.json")):
        c = json.loads(sj.read_text(encoding="utf-8")).get("conf", {})
        if "SYS_FREQ" in c and any(k.startswith("PERI_") for k in c):
            return c
    return None


def _pll_outputs(folder):
    """{output clock: PLL name} from the project's .peri.xml."""
    pll_of = {}
    peri = sorted(folder.glob("*.peri.xml"))
    if peri:
        pt = peri[0].read_text(errors="replace")
        for m in re.finditer(r'<efxpt:pll name="([^"]+)".*?</efxpt:pll>', pt, re.S):
            for out in re.findall(r'<efxpt:comp_output_clock name="([^"]+)"', m.group(0)):
                pll_of[out] = m.group(1)
    return pll_of


def soc_clocks(folder):
    """Which top-level signal (and PLL) drives each SoC clock input, read from the project's top RTL.
    Hard SoC (Ti375): its PLLs are named in settings.json (PLL_*_NAME), so every output of those PLLs is listed
    as 'hard_soc <- <clock> (<PLL>)'."""
    pll_of = _pll_outputs(folder)
    hard = hard_soc_conf(folder)
    if hard:
        plls = {str(v).strip('"') for k, v in hard.items() if re.fullmatch(r"PLL_\w+_NAME", k)}
        return [f"hard_soc <- {clk} ({pll})" for clk, pll in pll_of.items() if pll in plls]
    tops = [v for v in sorted(folder.glob("*.v")) if "io_systemClk" in v.read_text(errors="replace")]
    if not tops:
        return []
    t = tops[0].read_text(errors="replace")
    alias = dict(re.findall(r"assign\s+(\w+)\s*=\s*(\w+)\s*;", t))
    alias.update(re.findall(r"wire\s+(?:\[[^\]]*\]\s*)?(\w+)\s*=\s*(\w+)\s*;", t))
    res = []
    for port, sig in re.findall(r"\.(io_\w*Clk)\s*\(\s*(\w+)\s*\)", t):
        src, seen = sig, set()
        while src in alias and src not in seen:
            seen.add(src)
            src = alias[src]
        res.append(f"{port} <- {src}" + (f" ({pll_of[src]})" if src in pll_of else ""))
    return list(dict.fromkeys(res))


def soc_config(folder, soc):
    """One-line summaries of the Sapphire configuration, with warnings an agent needs before trimming."""
    sj = folder / "ip" / soc / "settings.json"
    if not soc or not sj.is_file():
        return []
    c = json.loads(sj.read_text(encoding="utf-8")).get("conf", {})
    hard = "SYS_FREQ" in c and any(k.startswith("PERI_") for k in c)
    if hard:  # hard SoC (Ti375): same summary from its own key names
        h = c
        c = {"Frequency": h.get("SYS_FREQ"), "PeriFrequency": h.get("PERI_FREQ"), "CpuCount": "4 (hard SoC)",
             "WDT0": h.get("PERI_WDT_0", "0"), "DDR": "1'b1", "DDRWidth": h.get("DDR_DATA_WIDTH", "?")}
        for i in range(3):
            for blk in ("UART", "SPI", "I2C"):
                c[f"{blk}{i}"] = h.get(f"PERI_{blk}_{i}", "0")
        for i in range(2):
            c[f"GPIO{i}"] = h.get(f"PERI_GPIO_{i}", "0")
            c[f"GPIO{i}Width"] = h.get(f"PERI_GPIO_{i}_WIDTH", "?")
        for i in range(5):
            c[f"APBSlave{i}"] = h.get(f"PERI_APB_{i}", "0")
    on = lambda k: _on(c.get(k, "0"))
    io = _num(c.get("Base_M_IO", "")) or 0
    per = [p for p in ("UART0", "UART1", "UART2", "SPI0", "SPI1", "SPI2", "I2C0", "I2C1", "I2C2",
                       "USER_TIMER0", "USER_TIMER1", "USER_TIMER2", "WDT0") if on(p)]
    gpio = [f"{g}({c.get(g + 'Width', '?')} bit)" for g in ("GPIO0", "GPIO1") if on(g)]
    soc_h = sorted(folder.glob("embedded_sw/*/bsp/efinix/*/include/soc.h"))
    real = {}
    if soc_h:  # the generated BSP has the real addresses; settings.json offsets are only an estimate
        th = soc_h[0].read_text(encoding="utf-8", errors="replace")
        real = {int(n): a for n, a in re.findall(r"#define\s+IO_APB_SLAVE_(\d+)_INPUT\s+(0x[0-9a-fA-F]+)\b", th)}
    apb = [f"{i}@{real[i]}" if i in real else
           f"{i}@{io + (_num(c.get(f'APBSlave{i}_M_Addr', '')) or 0):#010x}(estimate, no soc.h)"
           for i in range(5) if on(f"APBSlave{i}")]
    lines = [f"{c.get('Frequency', '?')} MHz CPU x{c.get('CpuCount', '?')}, peripherals "
             f"{c.get('PeriFrequency', '?')} MHz | " + (" ".join(per) or "no UART/SPI/I2C"),
             "GPIO: " + (", ".join(gpio) if gpio else
                        "NONE -> an LED/GPIO pin needs an APB slave register (or a GPIO added in the IP Manager)"),
             "APB slaves: " + (", ".join(apb) or "none")]
    if hard:
        lines.append(f"hard SoC with on-die {str(h.get('DDR_MEMORY_TYPE', 'DDR')).strip(chr(34))} controller "
                     f"({c['DDRWidth']} bit): keep the DDR block, the SoC block and every PLL named in settings.json "
                     "PLL_*_NAME; SoC parameters change only through settings.json (gen_soc --set PERI_GPIO_0=1 ...)")
    elif on("DDR"):
        lines.append(f"external memory (io_ddrA, {c.get('DDRWidth', '?')} bit AXI): firmware/data may live there; "
                     "keep the memory controller IP, its PLL and pins unless sapphire-memory-map proves otherwise")
    if on("AXISlave") or on("AXIMaster"):
        lines.append(f"AXI: slave={'on' if on('AXISlave') else 'off'} master={'on' if on('AXIMaster') else 'off'}")
    clk = soc_clocks(folder)
    if clk:
        lines.append("SoC clocks (keep these PLL outputs, whatever their names): " + ", ".join(clk))
    boot = sorted(folder.glob("embedded_sw/*/software/standalone/bootloader/src/bootloaderConfig.h"))
    if boot:
        t = boot[0].read_text(encoding="utf-8", errors="replace")
        mem = re.search(r"USER_SOFTWARE_MEMORY\s+(0x[0-9a-fA-F]+)", t)
        fl = re.search(r"USER_SOFTWARE_FLASH\s+(0x[0-9a-fA-F]+)", t)
        lines.append(f"boot: firmware read from flash {fl.group(1) if fl else '?'} to {mem.group(1) if mem else '?'}")
        keep = []
        if on("SPI0"):
            keep.append("SPI0 + its flash pins (the bootloader reads the firmware over SPI0)")
        ext = mem and int(mem.group(1), 16) < 0xF0000000  # on-chip RAM sits high (0xF9...); low = external
        if hard:
            keep.append(f"the hard SoC's DDR (firmware runs at {mem.group(1) if mem else '?'})")
        elif on("DDR") and ext:
            keep.append(f"external memory controller IP, its PLL and pins (firmware runs at {mem.group(1)})")
        plls = sorted({c.rsplit("(", 1)[1].rstrip(")") for c in clk if c.endswith(")")})
        if plls:
            keep.append("PLL " + ", ".join(plls) + " (SoC clocks)")
        if keep:
            lines.append("must keep for boot, even for a UART-only design: " + "; ".join(keep))
    return lines


def interface(peri):
    out = {"uart": [], "led": [], "input": [], "pll": [], "jtag": []}
    if not peri.is_file():
        return out
    root = ET.parse(peri).getroot()
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        name = el.get("name", "")
        if tag == "comp_gpio":
            pin = f"{name}={el.get('gpio_def')} ({el.get('mode')}, {el.get('io_standard')})"
            tie = next((c.get("tied_option") for c in el if c.get("tied_option") not in (None, "none")), None)
            if tie:  # a tied pin is a constant level, not driven by the RTL
                pin += f" TIED {tie.strip('_')}"
            low = name.lower()
            if "uart" in low:
                out["uart"].append(pin)
            elif "led" in low and el.get("mode") == "output":
                out["led"].append(pin)
            elif el.get("mode") == "input" and re.search(r"(^|_)(sw\d*|dip\w*|btn\w*|key\w*|button\w*)$|user_dip|^sw\d", low):
                out["input"].append(pin)
        elif tag == "pll":
            clks = [c.get("name") for c in el if c.tag.split("}")[-1] == "comp_output_clock"]
            out["pll"].append(f"{name}@{el.get('pll_def')} ref {el.get('ref_clock_freq')} MHz -> {', '.join(clks)}")
        elif tag == "jtag":
            out["jtag"].append(f"{name}={el.get('jtag_def')}")
    return out


def main():
    ap = argparse.ArgumentParser(description="List Efinity projects that can be cloned for a new design.")
    ap.add_argument("root", nargs="?", default=".", help="repo root to search (default: current folder)")
    ap.add_argument("--device", default=None, help="target device, e.g. Ti180J484")
    a = ap.parse_args()
    want = a.device
    root = Path(a.root).resolve()
    allp = [p for p in projects(root) if p["device"]]
    if want:
        exact = [p for p in allp if p["device"].lower() == want.lower()]
        fams = {p["family"] for p in exact} or {p["family"] for p in allp if want.lower()[:2] in p["device"].lower()[:2]}
        rest = [p for p in allp if p not in exact and p["family"] in fams]
        print(f"DEVICE {want}: {len(exact)} exact match(es), {len(rest)} same-family fallback(s)")
        allp = exact + rest
    for p in allp:
        tag = "EXACT " if want and p["device"].lower() == want.lower() else ("FALLBACK " if want else "")
        print(f"\n{tag}{p['folder']}/{p['xml']}  device={p['device']} family={p['family']} "
              f"timing={p['timing']} soc={p['soc'] or '-'}")
        for line in soc_config(root / p["folder"], p["soc"].split(",")[0]):
            print(f"  soc  : {line}")
        for k, v in interface(p["peri"]).items():
            if v:
                print(f"  {k:5}: " + "; ".join(v))
    if not allp:
        print("NO TEMPLATES: no Efinity project found" + (f" for {want}" if want else ""))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
