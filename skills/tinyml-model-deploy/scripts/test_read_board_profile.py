"""Check current examples, per-core selection and unregistered future designs."""
import argparse
from pathlib import Path
import sys
import tempfile
sys.dont_write_bytecode=True
from read_board_profile import read_profile

parser=argparse.ArgumentParser()
parser.add_argument("--repo-root",type=Path,required=True)
args=parser.parse_args()
repo=args.repo_root.resolve()
for board,expected in [("Ti60F225",(8,1,512)),("Ti180J484",(16,8,4096)),("Ti375C529",(16,4,8192))]:
    profile=read_profile(repo,board,0)
    settings=profile["settings"]
    assert (settings["in_parallel"],settings["out_parallel"],settings["cache_depth"])==expected
    assert settings["cache_enabled"]
    assert ("--multicore" in profile["generator_args"]) == (board=="Ti375C529")
assert read_profile(repo,"Ti375C529",3)["core_id"]==3
try:
    read_profile(repo,"Ti180J484",0,Path("tinyml_vision/Ti60F225_yolo_person_detect_demo"))
except ValueError:
    pass
else:
    raise AssertionError("Mismatched board accepted")

# A synthetic device, mode and core are not present in the preferred registry.
# Temporary data is confined to .agent-cache and automatically removed.
allowed=(repo/".agent-cache").resolve()
allowed.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory(prefix="profile-check-",dir=allowed) as tmp:
    temp=Path(tmp).resolve()
    assert temp.is_relative_to(allowed)
    project=temp/"tinyml_vision/FutureBoard_new_demo"
    folder=project/"source/tinyml";folder.mkdir(parents=True)
    (project/"future.xml").write_text('<project><device_info><device name="FutureBoard"/></device_info></project>')
    tick=chr(96)
    (folder/"tinyml_defines.v").write_text(tick+"define NUM_TINYML_CHANNEL_2 1\n")
    values={"AXI_DW":"256","CONV_DEPTHW_MODE":'"STANDARD"',"CONV_DEPTHW_STD_IN_PARALLEL":"4",
            "CONV_DEPTHW_STD_OUT_PARALLEL":"2","TINYML_CACHE":'"ENABLE"',"CACHE_DEPTH":"2048"}
    for core in (0,1):
        (folder/f"tinyml_core{core}_define.v").write_text("\n".join(
            tick+f"define TML_C{core}_{key} {value}" for key,value in values.items()))
    # Automatic unique discovery and explicit selection both read current files.
    future=read_profile(temp,"FutureBoard",0)
    assert future["settings"]["in_parallel"]==4 and future["settings"]["cache_depth"]==2048
    assert "--multicore" in future["generator_args"]
    assert read_profile(temp,"FutureBoard",1,project)["settings"]["out_parallel"]==2
    (folder/"tinyml_core1_define.v").write_text((folder/"tinyml_core1_define.v").read_text().replace("CACHE_DEPTH 2048","CACHE_DEPTH 1024"))
    assert read_profile(temp,"FutureBoard",1,project)["settings"]["cache_depth"]==1024
    try:
        read_profile(temp,"FutureBoard",2,project)
    except ValueError:
        pass
    else:
        raise AssertionError("Disabled core accepted")
    # A second reference must require a choice instead of arbitrary defaults.
    other=temp/"tinyml_vision/FutureBoard_other_demo";other.mkdir()
    (other/"other.xml").write_text('<project><device name="FutureBoard"/></project>')
    try:
        read_profile(temp,"FutureBoard",0)
    except ValueError:
        pass
    else:
        raise AssertionError("Ambiguous future reference selected silently")
print("PROFILE CHECK PASS: Ti60/Ti180/Ti375, multicore core0/core3, device mismatch, future discovery/override/live values, disabled core, ambiguity")
