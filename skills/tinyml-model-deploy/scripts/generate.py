"""Run tools/tinyml_generator without showing its window: the same code and files as the GUI's Open and Generate.

Run with Efinity's Python (it has PyQt6), from the repository root:
  agent-toolkit\\tools\\efx.cmd skills\\tinyml-model-deploy\\scripts\\generate.py <model.tflite> --axi 128 --in-par 16
      --out-par 4 --cache 8192 [--multicore --cpu-id 0] [--mode ADD_MODE=DISABLE ...] [--out <folder>]
Take the values from the board's reference demo (read_board_profile.py) or from the user. --cache 0 turns the cache off.
Files go to <out>/output/<model>_core<N>/ (default <out>: .agent-cache/tinyml-generator); that folder is replaced each time.
Prints ANALYZER (what the analyzer set), SETTINGS (what was written) and GENERATE PASS, or GENERATE FAIL.
"""
import argparse
import os
import sys
from pathlib import Path

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("model", type=Path)
ap.add_argument("--axi", required=True, help="AXI data width in bits")
ap.add_argument("--in-par", type=int, required=True, help="Standard conv/depthwise input parallelism")
ap.add_argument("--out-par", type=int, required=True, help="Standard conv/depthwise output parallelism")
ap.add_argument("--cache", required=True, help="cache depth, 0 = cache off")
ap.add_argument("--multicore", action="store_true", help="CPU CONFIG MULTICORE (needed for every core of a multicore design)")
ap.add_argument("--cpu-id", default="0", choices=list("0123"))
ap.add_argument("--mode", action="append", default=[], metavar="NAME=VALUE", help="e.g. ADD_MODE=DISABLE, RS_MODE=DISABLE")
ap.add_argument("--out", type=Path, default=Path(".agent-cache/tinyml-generator"))
a = ap.parse_args()


def fail(why):
    sys.exit(f"GENERATE FAIL: {why}")


model, out = a.model.resolve(), a.out.resolve()
gen = Path(__file__).resolve().parents[3] / "tools" / "tinyml_generator"
if not model.is_file():
    fail(f"no such model: {model}")
if not model.stem.isidentifier():
    fail(f"{model.stem!r} is not a valid C name; copy the model to a name with letters, digits and _ only")
if a.cpu_id != "0" and not a.multicore:
    fail("--cpu-id above 0 needs --multicore")
modes = dict(m.split("=", 1) if "=" in m else fail(f"--mode {m}: write NAME=VALUE") for m in a.mode)
out.mkdir(parents=True, exist_ok=True)

# Efinity's Windows Python ships only the "windows" Qt plugin; the window is created but never shown.
os.environ.setdefault("QT_QPA_PLATFORM", "windows" if os.name == "nt" else "offscreen")
os.chdir(gen)  # the generator reads lib/INFO.txt from the current folder
sys.path.insert(0, str(gen))
sys.dont_write_bytecode = True
try:
    from PyQt6.QtWidgets import QApplication, QMessageBox
except ImportError:
    fail("this Python has no PyQt6; run through agent-toolkit efx.cmd / efx.sh")
import tinyml_generator as g  # noqa: E402

QMessageBox.about = staticmethod(lambda _w, title, text: fail(f"{title}: {text}"))  # a message box would wait for a click
g.app = QApplication(sys.argv[:1])
w = g.Widget()
p = g.p2


def choose(name, value):
    if name not in p or "qval" not in p[name]:
        fail(f"unknown setting {name}")
    box = p[name]["qval"]
    i = box.findText(value)
    if i < 0:
        fail(f"{name} has no value {value!r}; choices: {', '.join(box.itemText(k) for k in range(box.count()))}")
    box.setCurrentIndex(i)


def settings():
    return " ".join(f"{k}={v['val']}" for k, v in p.items() if "qval" in v and "val" in v)


choose("CPU CONFIG", "MULTICORE" if a.multicore else "SINGLE CORE")
if a.multicore:
    choose("CPU ID", a.cpu_id)
choose("AXI_DW", a.axi)
for name, value in (("CONV_DEPTHW_STD_IN_PARALLEL", a.in_par), ("CONV_DEPTHW_STD_OUT_PARALLEL", a.out_par)):
    p[name]["qval"].setValue(value)
    if p[name]["qval"].value() != value:
        fail(f"{name}={value} is outside the range the generator allows for this AXI width")
w.file.setText(str(model))
w.model_file = str(model)
w.model_loaded = False
w.parse_model()  # what the Open button does
if not w.model_loaded:
    fail("the analyzer printed nothing for this model (references/analyzer-recovery.md)")
w.tflite_gen = True
print("ANALYZER", settings())
for name, value in modes.items():
    if name in p and "qval" in p[name] and not p[name]["qval"].isEnabled() and p[name]["val"] != value:
        fail(f"{name}={value}: the analyzer turned it off because the model does not use it; the GUI greys it out too")
    choose(name, value)
if a.cache == "0":
    choose("TINYML_CACHE", "DISABLE")
elif p["TINYML_CACHE"]["val"] == "ENABLE":
    choose("CACHE_DEPTH", a.cache)
else:
    print("NOTE: the analyzer turned the cache off for this model; --cache is not used")
for name, value in (("CONV_DEPTHW_STD_IN_PARALLEL", a.in_par), ("CONV_DEPTHW_STD_OUT_PARALLEL", a.out_par)):
    if p[name]["qval"].value() != value:
        fail(f"{name} became {p[name]['qval'].value()} instead of {value}")
w.current_dir = str(out)
w.generate()
print("SETTINGS", settings())
want = [f"tinyml_core{a.cpu_id}_define.v", f"{model.stem}_model_data.h", f"{model.stem}_model_data.cc"]
missing = [f for f in want if not (Path(w.op_path) / f).is_file() or not (Path(w.op_path) / f).stat().st_size]
if missing:
    fail("not written: " + ", ".join(missing))
print(f"GENERATE PASS {w.op_path}: {', '.join(want)}")
