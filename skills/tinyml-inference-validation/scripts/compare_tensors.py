"""Compare typed little-endian tensor files; input identity is a separate check."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct

FORMATS={"int8":"b","uint8":"B","int16":"h","uint16":"H","int32":"i","uint32":"I",
         "int64":"q","uint64":"Q","bool":"B","float32":"f","float64":"d"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def compare(reference,actual,dtype,atol=0.0,rtol=0.0):
    fmt="<"+FORMATS[dtype];size=struct.calcsize(fmt)
    result=dict(dtype=dtype,reference_bytes=len(reference),actual_bytes=len(actual),
        reference_sha256=digest(reference),actual_sha256=digest(actual),
        atol=atol,rtol=rtol,byte_identical=actual==reference)
    if len(reference)!=len(actual) or not reference or len(reference)%size:
        return dict(result,status="FAIL",reason="Different, empty or malformed tensor byte lengths")
    if dtype=="bool" and any(value not in (0,1) for value in reference+actual):
        return dict(result,status="FAIL",reason="Boolean tensor contains noncanonical bytes")
    errors=[];mismatches=0;max_error=0.0;nonfinite=0
    for i,((expected,),(value,)) in enumerate(zip(struct.iter_unpack(fmt,reference),struct.iter_unpack(fmt,actual))):
        finite=math.isfinite(expected) and math.isfinite(value)
        error=abs(value-expected) if finite else None
        failed=not finite or error>atol+rtol*abs(expected)
        if error is not None:max_error=max(max_error,error)
        if not finite:nonfinite+=1
        if failed:
            mismatches+=1
            if len(errors)<16:
                errors.append(dict(index=i,reference=expected if finite else repr(expected),
                                   actual=value if finite else repr(value),absolute_error=error))
    return dict(result,status="FAIL" if mismatches else "PASS",elements=len(reference)//size,
        mismatches=mismatches,max_absolute_error=max_error,nonfinite_pairs=nonfinite,first_mismatches=errors)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference",type=Path,required=True)
    parser.add_argument("--actual",type=Path,required=True)
    parser.add_argument("--dtype",choices=FORMATS,required=True)
    parser.add_argument("--reference-input",type=Path)
    parser.add_argument("--actual-input",type=Path)
    parser.add_argument("--atol",type=float,default=0)
    parser.add_argument("--rtol",type=float,default=0)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--overwrite",action="store_true")
    args=parser.parse_args()
    try:
        if any(not math.isfinite(v) or v<0 for v in (args.atol,args.rtol)):
            raise ValueError("Tolerances must be finite and nonnegative")
        inputs=[args.reference,args.actual,args.reference_input,args.actual_input]
        if any(p and p.resolve()==args.output.resolve() for p in inputs):
            raise ValueError("Output must not replace tensor/input files")
        if args.output.exists() and not args.overwrite:raise ValueError("Output already exists")
        if bool(args.reference_input)!=bool(args.actual_input):raise ValueError("Provide both input files or neither")
        result=compare(args.reference.read_bytes(),args.actual.read_bytes(),args.dtype,args.atol,args.rtol)
        result["input_identity"]="not_checked"
        if args.reference_input:
            reference_input=args.reference_input.read_bytes();actual_input=args.actual_input.read_bytes()
            equal=reference_input==actual_input
            result.update(input_identity="MATCH" if equal else "MISMATCH",
                reference_input_sha256=digest(reference_input),actual_input_sha256=digest(actual_input))
            if not equal:result.update(status="FAIL",reason="Different reference and actual inputs")
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
        print(json.dumps(dict(status=result["status"],mismatches=result.get("mismatches"),
                              input_identity=result["input_identity"],report=str(args.output))))
        return 0 if result["status"]=="PASS" else 1
    except (OSError,ValueError) as error:
        parser.exit(2,f"COMPARE ERROR: {error}\n")


if __name__=="__main__":
    raise SystemExit(main())
