"""Inspect all TFLite subgraphs; no tensor allocation, GUI, build or programming."""
import argparse
import collections
import hashlib
import importlib
import inspect
import json
from pathlib import Path
import sys
sys.dont_write_bytecode=True


def schema_module(paths):
    for path in reversed(paths):
        sys.path.insert(0,str(Path(path).resolve()))
    failures=[]
    for name in ("ai_edge_litert.schema_py_generated","tensorflow.lite.python.schema_py_generated"):
        try:
            return importlib.import_module(name)
        except ImportError as error:
            failures.append(f"{name}: {error}")
    raise ValueError("No TFLite schema package found. Use isolated dependencies with --python-path. "+"; ".join(failures))


def inspect_model(path, schema):
    data=path.read_bytes()
    if data[4:8]!=b"TFL3":
        raise ValueError("Expected a TFLite FlatBuffer with TFL3 identifier")
    model=schema.Model.GetRootAsModel(data,0)
    names={value:name for name,value in vars(schema.BuiltinOperator).items() if isinstance(value,int)}
    types={value:name for name,value in vars(schema.TensorType).items() if isinstance(value,int)}
    option_names={value:name for name,value in vars(schema.BuiltinOptions).items() if isinstance(value,int)}
    def decoded(value):
        return value.decode("utf-8",errors="replace") if isinstance(value,bytes) else value
    def option_fields(op):
        table=op.BuiltinOptions()
        name=option_names.get(op.BuiltinOptionsType(),str(op.BuiltinOptionsType()))
        if table is None:return dict(type=name,fields={})
        cls=getattr(schema,name,None)
        if cls is None:return dict(type=name,review_needed="Schema options class unavailable")
        instance=cls();instance.Init(table.Bytes,table.Pos);fields={}
        for field in dir(instance):
            if field.startswith("_") or field=="Init" or field.endswith(("AsNumpy","IsNone")):continue
            member=getattr(instance,field)
            if not callable(member) or inspect.signature(member).parameters:continue
            value=member()
            if field.endswith("Length"):
                accessor=getattr(instance,field[:-6],None)
                if callable(accessor) and isinstance(value,int):
                    fields[field[:-6]]=[decoded(accessor(i)) for i in range(min(value,64))]
                    if value>64:fields[field]=value
            elif value is None or isinstance(value,(str,bytes,int,float,bool)):
                fields[field]=decoded(value)
        return dict(type=name,fields=fields)
    codes=[]
    for i in range(model.OperatorCodesLength()):
        code=model.OperatorCodes(i);number=max(code.BuiltinCode(),code.DeprecatedBuiltinCode())
        codes.append(dict(name=names.get(number,f"UNKNOWN_{number}"),builtin_code=number,
                          version=code.Version(),custom_code=decoded(code.CustomCode())))
    graphs=[];counts=collections.Counter()
    for graph_id in range(model.SubgraphsLength()):
        graph=model.Subgraphs(graph_id);tensors=[]
        for i in range(graph.TensorsLength()):
            tensor=graph.Tensors(i);quant=tensor.Quantization()
            tensors.append(dict(index=i,name=decoded(tensor.Name()),type=types.get(tensor.Type(),str(tensor.Type())),
                shape=[tensor.Shape(j) for j in range(tensor.ShapeLength())],
                shape_signature=[tensor.ShapeSignature(j) for j in range(tensor.ShapeSignatureLength())],
                variable=bool(tensor.IsVariable()),buffer=tensor.Buffer(),
                scales=[quant.Scale(j) for j in range(quant.ScaleLength())] if quant else [],
                zero_points=[quant.ZeroPoint(j) for j in range(quant.ZeroPointLength())] if quant else [],
                quantized_dimension=quant.QuantizedDimension() if quant else None))
        nodes=[]
        for i in range(graph.OperatorsLength()):
            op=graph.Operators(i);code=codes[op.OpcodeIndex()]
            label=code["name"]+(":"+str(code["custom_code"]) if code["name"]=="CUSTOM" else "")
            counts[f"{label} v{code['version']}"]+=1
            nodes.append(dict(index=i,opcode_index=op.OpcodeIndex(),operator=code["name"],version=code["version"],
                custom_code=code["custom_code"],inputs=[op.Inputs(j) for j in range(op.InputsLength())],
                outputs=[op.Outputs(j) for j in range(op.OutputsLength())],
                builtin_options_type=op.BuiltinOptionsType(),builtin_options=option_fields(op),
                firmware_support="not_checked",analyzer_support="not_checked",acceleration_support="not_checked"))
        graphs.append(dict(index=graph_id,name=decoded(graph.Name()),
            inputs=[graph.Inputs(i) for i in range(graph.InputsLength())],
            outputs=[graph.Outputs(i) for i in range(graph.OutputsLength())],tensors=tensors,nodes=nodes))
    return dict(status="INVENTORY_ONLY",model=str(path.resolve()),bytes=len(data),
        sha256=hashlib.sha256(data).hexdigest(),schema_version=model.Version(),
        operator_codes=codes,operator_counts=dict(sorted(counts.items())),subgraphs=graphs,
        semantics=dict(normalization="requires model/training evidence",color_order="not inferred",
                       output_decoding="requires model contract"))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--python-path",type=Path,action="append",default=[])
    parser.add_argument("--overwrite",action="store_true")
    args=parser.parse_args()
    try:
        if args.output.resolve()==args.model.resolve():
            raise ValueError("Output must not replace the input model")
        if args.output.exists() and not args.overwrite:
            raise ValueError("Output exists; choose another path or explicitly use --overwrite")
        report=inspect_model(args.model,schema_module(args.python_path))
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf-8")
        print(json.dumps(dict(status=report["status"],model_sha256=report["sha256"],
            subgraphs=len(report["subgraphs"]),nodes=sum(len(g["nodes"]) for g in report["subgraphs"]),
            operator_variants=len(report["operator_counts"]),report=str(args.output))))
    except (OSError,ValueError,IndexError,AttributeError) as error:
        parser.exit(2,f"AUDIT ERROR: {error}\n")


if __name__=="__main__":
    main()
