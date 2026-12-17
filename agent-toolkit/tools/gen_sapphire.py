"""Generate the Sapphire SoC (and its BSP) from <project>/ip/<Sapphire IP>/settings.json.

Usage: <efinity>\\python311\\bin\\python.exe gen_sapphire.py <project-folder> [--upgrade] [--set KEY=VALUE ...]
       (gen_soc.cmd / gen_soc.sh <project-folder> [...] runs it with Efinity's Python)

--upgrade  settings.json names an older SoC IP version than the installed Efinity has (e.g. a design made with
           an earlier release): migrate it to the installed version and generate, as the IP Manager's Upgrade does.
           Without it, a version mismatch stops with a FAIL line saying so.

--set changes SoC parameters in settings.json before generating, as the IP Manager would, e.g.
  --set DDR=0 OCRSize=32768 GPIO0=1 GPIO0Width=8      (lean SoC: no external memory, 32 KB on-chip RAM, GPIO)
Keys must already exist in settings.json "conf"; 0/1 are written in the file's own format (1'b0, 32'd...).
Before generating, interrupt IDs of enabled blocks are checked for duplicates (e.g. Ti60F225 template:
GPIO0_INT_ID0=6 clashes with USER_0_INTR_ID=6 once GPIO0=1); a clash stops with the --set line that fixes it.
Frequency/PeriFrequency must equal the PLL outputs that feed io_systemClk/io_peripheralClk.
Run after <efinity>\\bin\\setup.bat (sets EFXIPM_HOME). Works for SapphireSoc and the
Ti375 hard SoC (EfxSapphireHpSoc_slb); device/family come from the project .xml.
"""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from project import find, irq_conflicts, set_conf, write_settings  # noqa: E402

argv = sys.argv[1:]
upgrade = "--upgrade" in argv
argv = [x for x in argv if x != "--upgrade"]
sets = argv[argv.index("--set") + 1:] if "--set" in argv else []
proj = Path(argv[0]).resolve()
p = find(proj)
if not p["SOC"]:
    sys.exit("FAIL: no ip/*Sapphire*/settings.json")
sj = proj / "ip" / p["SOC"] / "settings.json"
raw = sj.read_text(encoding="utf-8")
cfg = json.loads(raw)
if sets:
    for line in set_conf(cfg["conf"], sets):
        print(line)
    write_settings(sj, cfg, raw)
clash, fix = irq_conflicts(cfg["conf"])
if clash:  # checked here because the IP Manager only says [CONCAT_VALIDATE_PARAMS] and then FileNotFoundError
    print("SAPPHIRE FAIL: duplicate interrupt IDs in settings.json: " + "; ".join(clash))
    sys.exit("FIX: rerun with  --set " + " ".join(fix) + "  (moves the SoC peripheral, not the user interrupt)")
ipm_bin = Path(os.environ["EFXIPM_HOME"]) / "bin"
sys.path.insert(0, str(ipm_bin))
os.chdir(ipm_bin)
from gui import api_wrapper as aw  # noqa: E402
from efx_ipmgr.api_v2 import IPGenerationSetting, IPManagerBackend  # noqa: E402


def ok(rc):
    """IP Manager calls return a ResultCode or a (ResultCode, message) tuple, depending on the call."""
    return (rc[0] if isinstance(rc, tuple) else rc) == aw.ResultCode.SUCCESS


sp = proj / "ip" / p["SOC"] / "settings.json"
s = IPGenerationSetting.load(sp)
dev, fam = p["DEVICE"], p["FAMILY"]
print(f"{p['NAME']} {dev} {fam} VLNV={s.vlnv} gen_name={s.gen_name}")
backend = IPManagerBackend.singleton()
latest = backend.get_latest_vlnv(s.vlnv)
if not backend.is_vlnv_valid(s.vlnv):
    # settings.json names an IP version this Efinity does not have; the IP Manager GUI would offer an upgrade
    if latest == s.vlnv:
        sys.exit(f"SAPPHIRE FAIL: IP {s.vlnv.name} is not installed in this Efinity ({os.environ['EFXIPM_HOME']})")
    if not upgrade:
        print(f"SAPPHIRE FAIL: settings.json asks for {s.vlnv.name} {s.vlnv.version}; this Efinity has {latest.version}")
        sys.exit("FIX: rerun with --upgrade (migrates settings.json to the installed version, as the IP Manager's "
                 "Upgrade does; review the settings.json diff afterwards)")
    print(f"UPGRADE {s.vlnv.name} {s.vlnv.version} -> {latest.version}")
    rc = aw.upgrade_ip(target_vlnv=latest, setting_path=sp, device=dev, family=fam, should_log=False,
                       peri_xml_file_path=str(proj / f"{p['NAME']}.peri.xml"), project_xml_path=str(proj / p["XML"]))
    print("SAPPHIRE", "PASS (upgraded and generated)" if ok(rc) else f"FAIL upgrade {rc}")
    sys.exit(0 if ok(rc) else 1)
aw.refresh_ip_sources(None, s.vlnv, is_clear_state=True, device=dev, family=fam)
tmpl = aw.get_ip_params(s.vlnv, device_name=dev, family_name=fam, should_log=False)
try:
    rc = aw.generate_ip(
        vlnv=s.vlnv,
        params=s.get_formatted_params(tmpl),
        filesets=s.get_formatted_outputs(),
        out_path=proj,
        gen_name=s.gen_name,
        user_ip_path=proj,
        setting_path=str(sp),
        is_del_settings_json=False,
        should_log=False,
        project_name=p["NAME"],
        peri_xml_file_path=str(proj / f"{p['NAME']}.peri.xml"),
        project_xml_path=str(proj / p["XML"]),
        device_name=dev,
        family_name=fam,
    )
except Exception as e:  # the IP Manager follows a validation error with an unrelated exception
    print(f"SAPPHIRE FAIL: {type(e).__name__}: {e}")
    print("The first [..._VALIDATE_...] or ERROR line above is the real cause; the exception is a side effect.")
    print("Check: interrupt IDs unique, Frequency/PeriFrequency = PLL outputs, OCRSize a power of 2, "
          "every --set key spelled as in settings.json conf")
    sys.exit(1)
print("SAPPHIRE", "PASS" if ok(rc) else f"FAIL {rc}")
sys.exit(0 if ok(rc) else 1)
