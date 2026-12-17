"""One-screen summary of an Efinity build: resources and worst slack per clock.

Usage: python reports.py <project-folder> [<project-name>]
Reads outflow/<name>.place.rpt (Resource Summary) and outflow/<name>.timing.rpt (Clock Relationship
Summary). Exit 1 if any setup or hold slack is negative or a report is missing.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

proj = Path(sys.argv[1]).resolve()
if len(sys.argv) > 2:
    name = sys.argv[2]
else:
    from project import find  # noqa: E402
    name = find(proj)["NAME"]
out = proj / "outflow"
ok = True

# ---- resources ------------------------------------------------------------------
place = out / f"{name}.place.rpt"
if place.is_file():
    t = place.read_text(errors="replace")
    sec = t.split("Resource Summary (begin)", 1)[-1].split("Resource Summary (end)", 1)[0]
    res = {}
    for line in sec.splitlines():
        m = re.match(r"\s*(.+?):\s*(\d+)\s*/\s*(\d+)", line)
        if m:
            res[m.group(1).strip()] = (int(m.group(2)), int(m.group(3)))
    g = lambda k: res.get(k, (0, 0))[0]
    lut = g("XLRs needed for LUT4") + g("XLRs needed for LUT4 + FF")
    ff = sum(g(k) for k in res if k.endswith("+ FF")) + g("XLRs needed for FF")
    xlr = res.get("XLRs", (0, 0))
    print(f"Device   {t.split('Device:', 1)[-1].split()[0] if 'Device:' in t else '?'}")
    print(f"XLR      {xlr[0]}/{xlr[1]} ({100 * xlr[0] / max(xlr[1], 1):.1f}%)  ~LUT4 {lut}  ~FF {ff}")
    for k in ("Memory Blocks", "DSP Blocks", "Global Clocks (GBUF)", "Inputs", "Outputs"):
        if k in res:
            u, n = res[k]
            print(f"{k:<9}{u}/{n} ({100 * u / max(n, 1):.1f}%)" if len(k) < 9 else f"{k}: {u}/{n} ({100 * u / max(n, 1):.1f}%)")
    miss = re.findall(r"\|\s*(\S+)\s*\|\s*(Input|Output)\s*\|", t.split("IO Interface Summary (begin)", 1)[-1].split("IO Interface Summary (end)", 1)[0])
    if miss:
        print("Interface pins not used by the design: " + ", ".join(m[0] for m in miss))
else:
    print(f"RESOURCES: {place.name} not found")
    ok = False

# ---- timing -----------------------------------------------------------------------
rpt = out / f"{name}.timing.rpt"
if rpt.is_file():
    text = rpt.read_text(errors="replace")
    row = re.compile(r"^\s*(\S+)\s+(\S+)\s+(-?\d+\.\d+)\s+(-?\d+\.\d+)\s+\(\w-\w\)\s*$")
    worst = {}
    for kind in ("Setup (Max)", "Hold (Min)"):
        if kind + " Clock Relationship" not in text:
            print(f"TIMING: no '{kind}' section")
            ok = False
            continue
        sec = text.split(kind + " Clock Relationship", 1)[1].split("\n\n", 1)[0]
        for launch, capture, _, slack in (m.groups() for m in map(row.match, sec.splitlines()) if m):
            key = capture
            worst.setdefault(key, {})
            worst[key][kind] = min(float(slack), worst[key].get(kind, float("inf")))
    print(f"{'Clock':<22}{'setup ns':>10}{'hold ns':>10}")
    for clk, w in sorted(worst.items(), key=lambda kv: kv[1].get("Setup (Max)", 1e9)):
        s, h = w.get("Setup (Max)"), w.get("Hold (Min)")
        bad = (s is not None and s < 0) or (h is not None and h < 0)
        ok &= not bad
        fmt = lambda v: f"{v:+.3f}" if v is not None else "-"
        print(f"{clk:<22}{fmt(s):>10}{fmt(h):>10}" + ("  NEGATIVE" if bad else ""))
else:
    print(f"TIMING: {rpt.name} not found")
    ok = False
print("REPORTS", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
