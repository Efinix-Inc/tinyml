"""Read board/design/core defaults from an actual example; no writes or GUI."""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET

# Preferred example locations only. Numerical defaults always come from files.
REFERENCES = {
    "Ti60F225": "tinyml_vision/Ti60F225_yolo_person_detect_demo",
    "Ti180J484": "tinyml_vision/Ti180J484_yolo_person_detect_demo",
    "Ti375C529": "tinyml_vision/Ti375C529_multicore_demo",
}


def project_device(project):
    matches = []
    for path in sorted(project.glob("*.xml")):
        try:
            tree = ET.parse(path).getroot()
        except ET.ParseError:
            continue
        if tree.tag.rsplit("}", 1)[-1] != "project":
            continue
        devices = [node.attrib["name"] for node in tree.iter()
                   if node.tag.rsplit("}", 1)[-1] == "device" and "name" in node.attrib]
        if len(devices) == 1:
            matches.append((path, devices[0]))
    if len(matches) != 1:
        raise ValueError(f"Expected one FPGA project/device in {project}; found {len(matches)}")
    return matches[0]


def select_reference(repo, board, explicit):
    if explicit:
        return (repo / explicit).resolve()
    preferred = repo / REFERENCES.get(board, "__no_preferred_reference__")
    if preferred.is_dir():
        return preferred.resolve()
    candidates = []
    for family in ("tinyml_vision", "tinyml_hello_world"):
        folder = repo / family
        if not folder.is_dir():
            continue
        for project in sorted(p for p in folder.iterdir() if p.is_dir()):
            try:
                _, device = project_device(project)
            except ValueError:
                continue
            if device == board:
                candidates.append(project.resolve())
    if len(candidates) != 1:
        paths = [str(path) for path in candidates]
        raise ValueError(f"Select --reference-project for {board}; matching examples: {paths}")
    return candidates[0]


def read_profile(repo, board, core, explicit=None):
    project = select_reference(repo, board, explicit)
    xml, actual_board = project_device(project)
    if actual_board != board:
        raise ValueError(f"Reference device {actual_board} does not match requested {board}")
    source = project / "source/tinyml" / f"tinyml_core{core}_define.v"
    channel_source = project / "source/tinyml/tinyml_defines.v"
    channels = []
    if channel_source.is_file():
        channels = re.findall(r"(?m)^\s*" + chr(96) + r"define\s+NUM_TINYML_CHANNEL_([1-4])\b",channel_source.read_text(encoding="utf-8"))
    if len(channels)>1:
        raise ValueError(f"Multiple channel-count definitions in {channel_source}")
    channel_count=int(channels[0]) if channels else None
    if channel_count is not None and core>=channel_count:
        raise ValueError(f"Core {core} is outside reference's {channel_count} enabled channels")
    macros = {}
    pattern = r"^\s*" + chr(96) + r"define\s+(\w+)\s+(.+?)\s*$"
    for line in source.read_text(encoding="utf-8").splitlines():
        match = re.match(pattern, line)
        if match:
            macros[match[1]] = match[2].split("//", 1)[0].strip()
    prefix = f"TML_C{core}_"

    def string(name):
        value = macros.get(prefix + name, "")
        if not re.fullmatch(r'"[A-Z_]+"', value):
            raise ValueError(f"Missing/nonliteral {prefix + name}; inspect {source}")
        return value[1:-1]

    def integer(name):
        value = macros.get(prefix + name, "")
        if not value.isdecimal():
            raise ValueError(f"Missing/nonliteral {prefix + name}; inspect {source}")
        return int(value)

    mode = string("CONV_DEPTHW_MODE")
    cache_mode = string("TINYML_CACHE")
    if mode not in ("STANDARD", "LITE", "DISABLE") or cache_mode not in ("ENABLE", "DISABLE"):
        raise ValueError("Unknown accelerator/cache mode; inspect reference")
    values = dict(axi_width=integer("AXI_DW"),conv_mode=mode,
                  in_parallel=integer("CONV_DEPTHW_STD_IN_PARALLEL"),
                  out_parallel=integer("CONV_DEPTHW_STD_OUT_PARALLEL"),
                  cache_enabled=cache_mode == "ENABLE",cache_depth=integer("CACHE_DEPTH"))
    arguments = None
    if mode == "STANDARD" and channel_count is not None:
        arguments = ["--core-id", str(core), "--axi-width", str(values["axi_width"]),
                     "--in-parallel", str(values["in_parallel"]),
                     "--out-parallel", str(values["out_parallel"])]
        if values["cache_enabled"]:
            arguments += ["--cache-depth", str(values["cache_depth"])]
        if channel_count>1:
            arguments += ["--multicore"]
    source_files=[xml,source]+([channel_source] if channel_source.is_file() else [])
    return dict(board=board,core_id=core,channel_count=channel_count,
                reference_project=str(project),settings=values,
                generator_args=arguments,
                review_needed=None if channel_count is not None else "Inspect accelerator channel configuration before generating",
                scope="Reference defaults only; new-model support/cache/FIFO sizing and resource fit not validated",
                sources={str(path):hashlib.sha256(path.read_bytes()).hexdigest() for path in source_files})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root",type=Path,required=True)
    parser.add_argument("--board",required=True,help="Exact FPGA project device name")
    parser.add_argument("--core-id",type=int,choices=range(4),default=0)
    parser.add_argument("--reference-project",type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(read_profile(args.repo_root.resolve(),args.board,args.core_id,args.reference_project),indent=2))
    except (OSError,ValueError) as error:
        parser.exit(2,f"PROFILE ERROR: {error}\n")


if __name__ == "__main__":
    main()
