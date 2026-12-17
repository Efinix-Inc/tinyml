"""Find the Efinity project in a folder. Usage: python project.py <folder>  -> prints NAME/FAMILY/DEVICE/SOC lines.

Works for any Efinity project: the project file is the one *.xml whose root is efx:project
(e.g. edge_vision_soc.xml in EVSoC, tinyml_soc.xml in TinyML). SOC is the Sapphire IP folder
under ip/ (SapphireSoc, or EfxSapphireHpSoc_slb on Ti375).
"""
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NS = {"efx": "http://www.efinixinc.com/enf_proj"}


def find(folder):
    folder = Path(folder).resolve()
    for x in sorted(folder.glob("*.xml")):
        if x.name.endswith(".peri.xml"):
            continue
        root = ET.parse(x).getroot()
        if root.tag == "{%s}project" % NS["efx"]:
            info = root.find("efx:device_info", NS)
            socs = sorted(p.parent.name for p in folder.glob("ip/*Sapphire*/settings.json"))
            return {"NAME": root.get("name"), "XML": x.name,
                    "FAMILY": info.find("efx:family", NS).get("name"),
                    "DEVICE": info.find("efx:device", NS).get("name"),
                    "SOC": socs[0] if socs else ""}
    sys.exit(f"FAIL: no Efinity project .xml in {folder}")


def ide_dirs():
    """RISC-V IDE installs, best first: $RISCV_IDE, then the newest under the usual Windows and Linux folders."""
    out = [Path(os.environ["RISCV_IDE"])] if os.environ.get("RISCV_IDE") else []
    home = Path.home()
    for base in (Path("C:/Efinity"), home / "efinity", Path("/opt/efinity"), Path("/usr/local/efinity"),
                 home / "Efinity", home):
        if base.is_dir():
            out += sorted(base.glob("efinity-riscv-ide-*"), reverse=True)
    return [d for d in out if d.is_dir()]


def serial_kwargs():
    """pyserial options so a port held by another program fails to open on Linux too (Windows already refuses)."""
    return {"exclusive": True} if os.name == "posix" else {}


def _on(v):
    v = str(v).strip().strip('"')
    return v.endswith("'b1") or v == "1"


def set_conf(conf, sets):
    """Apply KEY=VALUE strings to a settings.json conf dict in the file's own number format
    (1'b0, 32'd..., 32'h...). Returns 'SET k: old -> new' lines; exits on an unknown key."""
    msgs = []
    for kv in sets:
        k, _, v = kv.partition("=")
        if k not in conf:
            sys.exit(f"FAIL: --set {k}: not a parameter of this SoC (see conf in settings.json)")
        old = conf[k]
        m = re.fullmatch(r"(\d+)'([bdh])(\w+)", old)
        if m and not re.fullmatch(r"\d+'[bdh]\w+", v):
            v = f"{m.group(1)}'{m.group(2)}{int(v, 0):{'x' if m.group(2) == 'h' else 'd'}}" if m.group(2) != "b" \
                else f"{m.group(1)}'b{int(v, 0):b}"
        conf[k] = v
        msgs.append(f"SET {k}: {old} -> {v}")
    return msgs


def write_settings(sj, cfg, raw):
    """Write settings.json back with the original line endings."""
    nl = "\r\n" if "\r\n" in raw else "\n"
    Path(sj).write_text(json.dumps(cfg, indent=4).replace("\n", nl) + nl, encoding="utf-8", newline="")


def irq_conflicts(conf):
    """Interrupt IDs used by more than one ENABLED SoC block (the IP Manager rejects these with an unclear
    [CONCAT_VALIDATE_PARAMS] error). Returns (lines describing each clash, suggested --set fixes)."""
    users = {}
    for k, v in conf.items():
        m = re.fullmatch(r"(USER_\d+)_INTR_ID", k)
        en = f"{m.group(1)}_INTR" if m else (re.fullmatch(r"(\w+?)_INT_ID\d*", k) or [None, None])[1]
        if not en or not _on(conf.get(en, "0")):
            continue
        try:
            users.setdefault(int(str(v).strip('"'), 0), []).append(k)
        except ValueError:
            continue
    every = set()
    for k, v in conf.items():  # avoid IDs of disabled blocks too, so enabling them later does not clash
        if re.fullmatch(r"\w+_INTR?_ID\d*", k):
            try:
                every.add(int(str(v).strip('"'), 0))
            except ValueError:
                pass
    lines, fixes, taken = [], [], set(users) | every
    for irq, keys in sorted(users.items()):
        if len(keys) < 2:
            continue
        lines.append(f"interrupt {irq} used by {', '.join(keys)}")
        # keep user interrupts (USER_n_INTR_ID: the RTL drives them) and move SoC peripherals instead
        keys = sorted(keys, key=lambda k: not k.startswith("USER_"))
        for k in keys[1:]:
            new = next(i for i in range(1, 64) if i not in taken)
            taken.add(new)
            fixes.append(f"{k}={new}")
    return lines, fixes


if __name__ == "__main__":
    for k, v in find(sys.argv[1]).items():
        print(f"{k}={v}")
