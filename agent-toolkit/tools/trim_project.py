"""Clone an Efinity project and trim it to a smaller design in one call (efinity-project-new, Route A).

Usage (from the repo root):
  python trim_project.py --template <template-folder> --out <new-folder> --name <new-name>
         --keep-ip SapphireSoc [hbram ...]
         --keep-gpio <regex> [<regex> ...]          names of comp_gpio blocks to keep (full match)
         [--drop-pll pll_inst2 ...]                 whole PLL blocks to remove
         [--drop-clock i_sysclk_div_2 ...]          output clocks to remove from kept PLLs
                                                    (clocks of a --drop-pll PLL go with it; listing them is harmless)
         [--keep-mipi]                              keep MIPI D-PHY blocks (dropped by default)
         [--tie NAME=gnd|vcc|none ...]              set a kept output pin's tied_option: gnd/vcc = constant
                                                    level with no RTL port, none = driven by the top RTL
         [--soc-set DDR=0 OCRSize=32768 GPIO0=1 ...] lean SoC: change the copied SoC settings.json now (same
                                                    syntax as gen_soc.cmd --set); SoC clocks the new config
                                                    no longer has (io_memoryClk with DDR=0) stop protecting
                                                    their PLL, so --drop-pll can remove it in this one call
         [--rename OLD=NEW ...]                     rename a kept pin (peri.xml + SDC), e.g. hbc_cal_pass=led_g;
                                                    --keep-gpio and --tie still take the template's names
         [--design-file ip/hbram/hbram.sv ...]      extra design files besides <name>.v
         [--top <module>]                           top module (default <name>)
         [--dry-run]                                report what would change, write nothing

Copies <t>.xml, <t>.peri.xml and the SDC the project names (<t>.sdc or e.g. constraints.sdc) as <name>.*
and the kept ip/<core>/ folders, then:
  .xml       project name, top module, design files (<name>.v + --design-file), sdc/peri names,
             efx:ip entries and include paths limited to --keep-ip, debug profile off
  .peri.xml  removes unkept GPIO blocks, --drop-pll PLLs, --drop-clock outputs, MIPI D-PHY blocks
  .sdc       removes every line that names a removed pin, clock or block; drops removed clocks from
             set_clock_groups (a group left empty is removed)
Whole elements are removed; pin locations, I/O standards and PLL settings of kept blocks are untouched.
"""
import argparse
import json
import re
import shutil
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--template", required=True)
ap.add_argument("--out", required=True)
ap.add_argument("--name", required=True)
ap.add_argument("--keep-ip", nargs="+", required=True)
ap.add_argument("--keep-gpio", nargs="+", required=True)
ap.add_argument("--drop-pll", nargs="*", default=[])
ap.add_argument("--drop-clock", nargs="*", default=[])
ap.add_argument("--keep-mipi", action="store_true")
ap.add_argument("--tie", nargs="*", default=[])
ap.add_argument("--soc-set", nargs="*", default=[])
ap.add_argument("--rename", nargs="*", default=[])
ap.add_argument("--design-file", nargs="*", default=[])
ap.add_argument("--top", default=None)
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()

T, O, N = Path(a.template).resolve(), Path(a.out).resolve(), a.name
xmls = [x for x in T.glob("*.xml") if not x.name.endswith(".peri.xml") and "<efx:project" in x.read_text(errors="replace")]
if len(xmls) != 1:
    sys.exit(f"FAIL: expected one project .xml in {T}, found {len(xmls)}")
t = xmls[0].stem
src = {ext: T / f"{t}{ext}" for ext in (".xml", ".peri.xml", ".sdc")}
# the SDC is whatever the project file names (e.g. constraints.sdc in Efinix example designs), else <t>.sdc
sdc_ref = re.search(r'<efx:sdc_file name="([^"]+)"', xmls[0].read_text(errors="replace"))
if sdc_ref:
    src[".sdc"] = T / sdc_ref.group(1)
if len(re.findall(r'<efx:sdc_file name="', xmls[0].read_text(errors="replace"))) > 1:
    print("WARN: the project has several SDC files; only the first is trimmed and kept")
for ext, f in src.items():
    if not f.is_file():
        sys.exit(f"FAIL: {f} missing")
for ip in a.keep_ip:
    if not (T / "ip" / ip).is_dir():
        sys.exit(f"FAIL: {T / 'ip' / ip} missing (check --keep-ip)")
keep = [re.compile(k) for k in a.keep_gpio]
sys.path.insert(0, str(Path(__file__).parent))
from templates import soc_clocks  # noqa: E402
from project import _on, irq_conflicts, set_conf, write_settings  # noqa: E402

# SoC configuration after --soc-set: decides which SoC clock inputs still exist
soc_ip = next((ip for ip in a.keep_ip if "sapphire" in ip.lower() and (T / "ip" / ip / "settings.json").is_file()), None)
soc_raw = (T / "ip" / soc_ip / "settings.json").read_text(encoding="utf-8") if soc_ip else ""
soc_cfg = json.loads(soc_raw) if soc_ip else {"conf": {}}
if a.soc_set and not soc_ip:
    sys.exit("FAIL: --soc-set needs a Sapphire SoC in --keep-ip")
soc_msgs = set_conf(soc_cfg["conf"], a.soc_set) if a.soc_set else []
conf = soc_cfg["conf"]
if soc_ip:
    clash, fix = irq_conflicts(conf)
    if clash:
        sys.exit("FAIL: duplicate interrupt IDs after --soc-set: " + "; ".join(clash)
                 + "\nFIX: add to --soc-set: " + " ".join(fix))
NEEDS = {"io_systemClk": lambda: True,
         "io_peripheralClk": lambda: _on(conf.get("PeriFrequencyEnable", "1'b1")),
         "io_memoryClk": lambda: _on(conf.get("DDR", "1'b1"))}
all_clk = soc_clocks(T)
soc_clk = [c for c in all_clk if NEEDS.get(c.split(" <- ")[0], lambda: True)()]
for c in all_clk:
    if c not in soc_clk:
        print(f"NOTE: SoC clock {c} not used by the new SoC configuration; its PLL output may be dropped")
soc_srcs = {c.split(" <- ")[1].split(" ")[0] for c in soc_clk}
bad = [c for c in a.drop_clock if c in soc_srcs]
if bad:
    sys.exit(f"FAIL: --drop-clock {', '.join(bad)} feeds the SoC ({'; '.join(soc_clk)}); keep it")
for pll in a.drop_pll:
    pll_tag = f"({pll})"
    hit = [c for c in soc_clk if c.endswith(pll_tag)]
    if hit:
        sys.exit(f"FAIL: --drop-pll {pll} drives SoC clocks ({'; '.join(hit)}); keep it"
                 + ("" if a.soc_set else " (if the new SoC drops that clock, e.g. DDR=0, pass --soc-set)"))
removed = set()  # names that must disappear from the SDC


NOT_SIGNALS = {"type_name"}  # attributes that hold a pin type (e.g. CLKOUT), not a signal name


def names_in(block):
    """Signal/block names in an XML fragment: name=, name_ddio_lo= and *_name= attributes (not type_name)."""
    out = set(re.findall(r'\sname="([^"]+)"', block)) | set(re.findall(r'\sname_ddio_lo="([^"]+)"', block))
    out |= {v for k, v in re.findall(r'\s(\w+_name)="([^"]+)"', block) if k not in NOT_SIGNALS}
    return {n for n in out if n}


# ---- peri.xml ----------------------------------------------------------------------
peri = src[".peri.xml"].read_text(encoding="utf-8")
peri = re.sub(r'(<efxpt:design_db\b[^>]*\bname=")' + re.escape(t) + '"', r"\g<1>" + N + '"', peri, count=1)
kept_gpio, dropped_gpio = [], []


def gpio(m):
    if any(k.fullmatch(m.group(1)) for k in keep):
        kept_gpio.append(m.group(1))
        return m.group(0)
    dropped_gpio.append(m.group(1))
    removed.update(names_in(m.group(0)))
    return ""


peri = re.sub(r'[ \t]*<efxpt:comp_gpio name="([^"]+)".*?</efxpt:comp_gpio>\r?\n', gpio, peri, flags=re.S)
pll_clocks = set()  # output clocks removed together with a dropped PLL
for pll in a.drop_pll:
    m = re.search(r'[ \t]*<efxpt:pll name="' + re.escape(pll) + r'".*?</efxpt:pll>\r?\n', peri, flags=re.S)
    if not m:
        sys.exit(f"FAIL: PLL {pll} not found in {src['.peri.xml'].name}")
    removed.update(names_in(m.group(0)))
    pll_clocks.update(re.findall(r'<efxpt:comp_output_clock name="([^"]+)"', m.group(0)))
    peri = peri.replace(m.group(0), "")
for clk in a.drop_clock:
    pat = r'[ \t]*<efxpt:comp_output_clock name="' + re.escape(clk) + r'"[^>]*/>\r?\n'
    if not re.search(pat, peri):
        if clk in pll_clocks:
            print(f"NOTE: --drop-clock {clk} skipped: already removed with its PLL")
            continue
        sys.exit(f"FAIL: output clock {clk} not found")
    peri = re.sub(pat, "", peri)
    removed.add(clk)
if not a.keep_mipi:
    m = re.search(r"<efxpt:mipi_dphy_info>.*?</efxpt:mipi_dphy_info>", peri, flags=re.S)
    if m:
        removed.update(names_in(m.group(0)))
        peri = peri.replace(m.group(0), "<efxpt:mipi_dphy_info/>")
TIE = {"gnd": "__gnd__", "vcc": "__vcc__", "none": "none"}
tied = []
for spec in a.tie:
    nm, _, lvl = spec.partition("=")
    if lvl not in TIE:
        sys.exit(f"FAIL: --tie {spec}: use NAME=gnd, NAME=vcc or NAME=none")
    blk = re.search(r'<efxpt:comp_gpio name="' + re.escape(nm) + r'".*?</efxpt:comp_gpio>', peri, flags=re.S)
    if not blk or 'tied_option="' not in blk.group(0):
        sys.exit(f"FAIL: --tie {nm}: no kept output pin of that name (add it to --keep-gpio)")
    peri = peri.replace(blk.group(0), re.sub(r'tied_option="[^"]*"', f'tied_option="{TIE[lvl]}"', blk.group(0)))
    tied.append(spec)
renamed = {}
for spec in a.rename:
    old_n, _, new_n = spec.partition("=")
    if not new_n or not re.fullmatch(r"[A-Za-z_]\w*", new_n):
        sys.exit(f"FAIL: --rename {spec}: use OLD=NEW with NEW a plain identifier")
    if old_n not in kept_gpio:
        sys.exit(f"FAIL: --rename {old_n}: not a kept pin (kept: {', '.join(kept_gpio)})")
    if re.search(r'\sname="' + re.escape(new_n) + '"', peri):
        sys.exit(f"FAIL: --rename {spec}: {new_n} already exists in the interface")
    blk = re.search(r'<efxpt:comp_gpio name="' + re.escape(old_n) + r'".*?</efxpt:comp_gpio>', peri, flags=re.S)
    peri = peri.replace(blk.group(0), blk.group(0).replace(f'"{old_n}"', f'"{new_n}"'))
    renamed[old_n] = new_n
removed -= set(kept_gpio)
# names still used by kept blocks must stay in the SDC (e.g. a clock shared by kept logic)
removed -= {n for n in names_in(peri)}
removed.discard(t)

# ---- project .xml ----------------------------------------------------------------
x = src[".xml"].read_text(encoding="utf-8")
x = re.sub(r'(<efx:project\b[^>]*\bname=")' + re.escape(t) + '"', r"\g<1>" + N + '"', x, count=1)
x = re.sub(r'(<efx:top_module name=")[^"]*"', r"\g<1>" + (a.top or N) + '"', x, count=1)
x = re.sub(r'[ \t]*<efx:design_file name="[^"]*"[^>]*/>\r?\n', "", x)
files = [f"{N}.v"] + a.design_file
ins = "".join(f'        <efx:design_file name="{f}" version="default" library="default"/>\n' for f in files)
x = re.sub(r'([ \t]*<efx:top_module name="[^"]*"/>\r?\n)', lambda m: m.group(1) + ins, x, count=1)
x = x.replace(f"{t}.peri.xml", f"{N}.peri.xml")
x = re.sub(r'(<efx:sdc_file name=")[^"]+(")', r"\g<1>" + f"{N}.sdc" + r"\2", x, count=1)
x = re.sub(r'[ \t]*<efx:sdc_file name="(?!' + re.escape(f"{N}.sdc") + r'")[^"]+"\s*/>\r?\n', "", x)
x = re.sub(r'[ \t]*<efx:ip instance_name="([^"]+)".*?</efx:ip>\r?\n',
           lambda m: m.group(0) if m.group(1) in a.keep_ip else "", x, flags=re.S)
inc_keep = {"."} | {f"ip/{i}" for i in a.keep_ip}
x = re.sub(r'[ \t]*<efx:param name="include" value="([^"]*)"[^>]*/>\r?\n',
           lambda m: m.group(0) if m.group(1) in inc_keep else "", x)
x = re.sub(r'(<efx:param name="profile" value=")[^"]*(")', r"\g<1>NONE\2", x)

# ---- sdc --------------------------------------------------------------------------
def mentions(line, name):
    return re.search(r"(?<![\w\[])" + re.escape(name) + r"(?![\w])", line) is not None


out_sdc, dropped_lines = [], 0
for line in src[".sdc"].read_text(encoding="utf-8").splitlines():
    if line.lstrip().startswith("set_clock_groups"):
        groups = re.findall(r"-group\s+\{([^}]*)\}", line)
        kept = [" ".join(c for c in g.split() if c not in removed) for g in groups]
        kept = [g for g in kept if g]
        if len(kept) >= 2:
            head = re.match(r"\s*set_clock_groups\s+(-\w+)", line)
            line = f"set_clock_groups {head.group(1) if head else '-exclusive'} " + " ".join(f"-group {{{g}}}" for g in kept)
        else:
            dropped_lines += 1
            continue
    elif any(mentions(line, n) for n in removed):  # comments that name removed pins go too
        dropped_lines += 1
        continue
    for o_n, n_n in renamed.items():
        line = re.sub(r"(?<![\w])" + re.escape(o_n) + r"(?![\w])", n_n, line)
    out_sdc.append(line.replace(t, N))

print(f"TEMPLATE {t} -> {N}")
print(f"GPIO kept {len(kept_gpio)}: {', '.join(kept_gpio)}")
print(f"GPIO dropped {len(dropped_gpio)}; PLLs dropped: {', '.join(a.drop_pll) or '-'}; "
      f"clocks dropped: {', '.join(a.drop_clock) or '-'}; MIPI {'kept' if a.keep_mipi else 'dropped'}")
print(f"SDC lines dropped {dropped_lines}; IP kept: {', '.join(a.keep_ip)}; design files: {', '.join(files)}")
if renamed:
    print("RENAMED " + ", ".join(f"{o}->{n}" for o, n in renamed.items()) + " (use the new names in the top RTL)")
for m_ in soc_msgs:
    print("SOC " + m_)
if tied:
    print("TIED " + ", ".join(tied) + " (gnd/vcc pins must not be ports of the top RTL; none = RTL drives it)")
still = []
for n in [renamed.get(g, g) for g in kept_gpio]:
    blk = re.search(r'<efxpt:comp_gpio name="' + re.escape(n) + r'".*?</efxpt:comp_gpio>', peri, flags=re.S)
    if blk and re.search(r'tied_option="__(gnd|vcc)__"', blk.group(0)):
        still.append(n)
if still:
    print("NOTE: kept outputs tied to a constant (not driven by RTL): " + ", ".join(still)
          + "; use --tie NAME=none for any the top RTL must drive")
unmatched = [k.pattern for k in keep if not any(k.fullmatch(g) for g in kept_gpio)]
if unmatched:
    print("WARN: --keep-gpio patterns that matched nothing: " + ", ".join(unmatched))
if a.dry_run:
    sys.exit(0)

O.mkdir(parents=True, exist_ok=True)
for ip in a.keep_ip:
    if "sapphire" in ip.lower() and (T / "ip" / ip / "settings.json").is_file():
        # SoC outputs are regenerated by gen_soc.cmd; copying them would leave stale files behind
        (O / "ip" / ip).mkdir(parents=True, exist_ok=True)
        if ip == soc_ip and a.soc_set:
            write_settings(O / "ip" / ip / "settings.json", soc_cfg, soc_raw)
            print(f"IP {ip}: settings.json with --soc-set applied (run gen_soc.cmd with no --set)")
        else:
            shutil.copy2(T / "ip" / ip / "settings.json", O / "ip" / ip / "settings.json")
            print(f"IP {ip}: settings.json only (run gen_soc.cmd to generate the SoC)")
    else:
        shutil.copytree(T / "ip" / ip, O / "ip" / ip, dirs_exist_ok=True)
(O / f"{N}.xml").write_text(x, encoding="utf-8", newline="")
(O / f"{N}.peri.xml").write_text(peri, encoding="utf-8", newline="")
(O / f"{N}.sdc").write_text("\n".join(out_sdc) + "\n", encoding="utf-8")
print(f"TRIM PASS -> {O}")
