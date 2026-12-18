"""Validate canonical TML_PERF UART records; never infer missing stage metrics."""
import argparse
import collections
from decimal import Decimal,InvalidOperation
import hashlib
import json
from pathlib import Path
import re


def analyze(raw,start_marker=None,expected_cores=None,expected_timer_hz=None,required_mode=None):
    expected_cores=set(map(str,expected_cores)) if expected_cores is not None else None
    if expected_cores is not None and not expected_cores:raise ValueError("Expected core set must not be empty")
    if expected_timer_hz is not None and expected_timer_hz<=0:raise ValueError("Expected timer frequency must be positive")
    if start_marker:
        offset=raw.rfind(start_marker.encode("utf-8"))
        if offset<0:raise ValueError("Start marker missing")
        selected=raw[offset:]
    else:selected=raw
    errors=[];missing=[];records=[];seen=set();groups=collections.defaultdict(list)
    if b"*** CRASH ***" in selected or b"POSE STOP" in selected:
        errors.append("Fatal output in selected capture")
    for line_number,line in enumerate(selected.decode("latin1").splitlines(),1):
        if not line.startswith("TML_PERF "):continue
        pairs=re.findall(r"([A-Za-z_]\w*)=([^\s]+)",line)
        fields=dict(pairs);row_errors=[];unavailable=[];stages={}
        if len(fields)!=len(pairs):row_errors.append("Duplicate field names")
        mode=fields.get("mode");frame=fields.get("frame")
        identities=[fields[name] for name in ("core","core_id","hart","hart_id","worker") if name in fields]
        core=identities[0] if identities else "0"
        if len(set(identities))>1:row_errors.append("Conflicting core/hart/worker identifiers")
        if expected_cores is not None:
            if not identities:row_errors.append("Explicit core/hart/worker ID required for selected workers")
            if core not in expected_cores:row_errors.append("Unexpected core/hart/worker ID")
        if not mode or frame is None:row_errors.append("mode and frame are required")
        else:
            try:
                if int(frame)<0:raise ValueError()
            except ValueError:row_errors.append("frame must be a nonnegative integer")
        key=(mode,core,frame)
        if key in seen:row_errors.append("Duplicate mode/core/frame sample")
        seen.add(key)
        if fields.get("status","PASS") not in ("PASS","OK"):
            row_errors.append("Firmware reports unsuccessful sample")
        for name in ("preprocess_us","invoke_us","postprocess_us"):
            value=fields.get(name)
            if value is None or value.lower() in ("na","n/a","unavailable","unverified"):
                unavailable.append(name);continue
            try:
                number=int(value)
                if number<0:raise ValueError()
                stages[name]=number
                if number==0 and name!="invoke_us" and not fields.get(name.replace("_us","_reason")):
                    unavailable.append(name+" zero reason")
            except ValueError:row_errors.append(name+" must be nonnegative integer microseconds")
        seconds=None
        try:
            ticks=fields.get("invoke_ticks");hz=fields.get("timer_hz")
            if expected_timer_hz is not None:
                if not hz:unavailable.append("timer_hz required to verify expected timer")
                elif int(hz)!=expected_timer_hz:row_errors.append("Timer frequency does not match selected BSP expectation")
            if bool(ticks)!=bool(hz):
                row_errors.append("Provide invoke_ticks and timer_hz together")
            elif ticks and hz:
                ticks=int(ticks);hz=int(hz)
                if ticks<=0 or hz<=0:raise ValueError("Positive ticks/frequency required")
                if "invoke_us" in stages and ticks*1000000//hz!=stages["invoke_us"]:
                    row_errors.append("Tick/microsecond conversion mismatch")
                seconds=Decimal(ticks)/Decimal(hz)
            elif stages.get("invoke_us",0)>0:
                seconds=Decimal(stages["invoke_us"])/Decimal(1000000)
            else:unavailable.append("positive Invoke duration")
            value=fields.get("invoke_fps","unavailable")
            if value.lower() in ("na","n/a","unavailable","unverified"):
                unavailable.append("invoke_fps")
            else:
                fps=Decimal(value)
                if not fps.is_finite() or fps<=0:raise ValueError("Invoke FPS must be finite and positive")
                if fps<1 and fps.as_tuple().exponent>-4:
                    row_errors.append("Sub-1 Invoke FPS needs at least four decimal places")
                if seconds is not None:
                    rounding=Decimal(1).scaleb(fps.as_tuple().exponent)/2
                    maximum=1/seconds;minimum=maximum
                    if not ticks:
                        # Integer microseconds can be floored from higher-resolution ticks.
                        minimum=Decimal(1000000)/Decimal(stages["invoke_us"]+1)
                    if fps<minimum-rounding or fps>maximum+rounding:
                        row_errors.append("Invoke FPS does not match elapsed time")
        except (ValueError,InvalidOperation,ZeroDivisionError) as error:
            row_errors.append(str(error))
        row=dict(line=line_number,mode=mode,core=core,frame=frame,stages=stages,
                 errors=row_errors,unverified=unavailable)
        records.append(row)
        errors += [f"line {line_number}: {value}" for value in row_errors]
        missing += [f"line {line_number}: {value}" for value in unavailable]
        if not row_errors and not unavailable and seconds is not None:
            groups[(mode,core)].append((stages,seconds))
    if not records:missing.append("No canonical TML_PERF records; stage instrumentation unverified")
    if expected_cores is not None:
        observed={core for (mode,core),values in groups.items() if values and (required_mode is None or mode==required_mode)}
        for core in sorted(expected_cores-observed):
            missing.append(f"No complete {required_mode or 'selected-mode'} timing sample for expected core/hart/worker {core}")
    if required_mode is not None and not any(mode==required_mode for (mode,_),values in groups.items() if values):
        missing.append(f"No complete timing samples for required mode {required_mode}")
    summaries={}
    for (mode,core),values in groups.items():
        stage_summary={}
        for name in ("preprocess_us","invoke_us","postprocess_us"):
            samples=[r[0][name] for r in values]
            stage_summary[name]=dict(min=min(samples),mean=sum(samples)/len(samples),max=max(samples))
        summaries[f"{mode}/core={core}"]=dict(samples=len(values),stages=stage_summary,
            aggregate_invoke_fps=float(Decimal(len(values))/sum((r[1] for r in values),Decimal(0))))
    return dict(status="FAIL" if errors else "INCOMPLETE" if missing else "PASS",
                raw_sha256=hashlib.sha256(raw).hexdigest(),selected_bytes=len(selected),
                start_marker=start_marker,expected_cores=sorted(expected_cores) if expected_cores is not None else None,
                expected_timer_hz=expected_timer_hz,records=records,errors=errors,unverified=missing,summary=summaries,
                required_mode=required_mode,
                scope="UART stage/FPS consistency only; not model correctness or hardware identity")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--uart",type=Path,required=True,help="Raw binary capture, not an escaped repr")
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--start-marker")
    parser.add_argument("--expected-cores",nargs="+",help="Required core/hart/worker IDs; require explicit labels and complete coverage")
    parser.add_argument("--expected-timer-hz",type=int,help="Expected frequency established from the selected BSP")
    parser.add_argument("--required-mode",help="Require complete samples in this execution mode for every expected worker")
    parser.add_argument("--overwrite",action="store_true")
    args=parser.parse_args()
    try:
        if args.output.resolve()==args.uart.resolve():raise ValueError("Do not replace UART input")
        if args.output.exists() and not args.overwrite:raise ValueError("Output already exists")
        report=analyze(args.uart.read_bytes(),args.start_marker,args.expected_cores,args.expected_timer_hz,args.required_mode)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
        print(json.dumps(dict(status=report["status"],samples=len(report["records"]),
                             groups=report["summary"],report=str(args.output))))
        return 0 if report["status"]=="PASS" else 1
    except (OSError,ValueError) as error:
        parser.exit(2,f"METRICS ERROR: {error}\n")


if __name__=="__main__":
    raise SystemExit(main())
