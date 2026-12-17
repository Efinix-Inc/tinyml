"""Model-specific INT8 ABS fixtures and LiteRT goldens; no kernel/board execution."""
import argparse
import copy
import hashlib
import json
import sys
from pathlib import Path
sys.dont_write_bytecode = True


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--model', type=Path, required=True)
    ap.add_argument('--python-path', type=Path, action='append', default=[])
    ap.add_argument('--output-dir', type=Path, required=True)
    a = ap.parse_args()
    for path in reversed(a.python_path):
        sys.path.insert(0, str(path.resolve()))
    import flatbuffers
    import numpy as np
    from ai_edge_litert import schema_py_generated as s
    from ai_edge_litert.interpreter import Interpreter, OpResolverType
    original = a.model.read_bytes()
    model = s.ModelT.InitFromObj(s.Model.GetRootAsModel(original, 0))
    rows, files = [], {}

    def pack(value):
        builder = flatbuffers.Builder(2048)
        builder.Finish(value.Pack(builder), file_identifier=b'TFL3')
        return bytes(builder.Output())

    for graph_id, graph in enumerate(model.subgraphs):
        for node_id, op in enumerate(graph.operators):
            code = model.operatorCodes[op.opcodeIndex]
            if max(code.builtinCode, code.deprecatedBuiltinCode) != s.BuiltinOperator.ABS:
                continue
            tensors = [copy.deepcopy(graph.tensors[int(ids[0])]) for ids in (op.inputs, op.outputs)]
            for tensor in tensors:
                q = tensor.quantization
                if tensor.type != s.TensorType.INT8 or q is None or q.scale is None or len(q.scale) != 1 or q.zeroPoint is None or len(q.zeroPoint) != 1 or not np.isfinite(q.scale[0]) or q.scale[0] <= 0:
                    raise ValueError('Only per-tensor INT8 ABS is supported by this fixture generator')
                tensor.shape, tensor.shapeSignature = np.array([1, 1, 256, 1], np.int32), None
                tensor.buffer, tensor.isVariable = 0, False
            fixture = s.ModelT()
            fixture.version, fixture.operatorCodes, fixture.buffers = model.version, [copy.deepcopy(code)], [s.BufferT()]
            subgraph = s.SubGraphT()
            subgraph.tensors, subgraph.inputs, subgraph.outputs = tensors, np.array([0], np.int32), np.array([1], np.int32)
            operation = copy.deepcopy(op)
            operation.opcodeIndex, operation.inputs, operation.outputs = 0, np.array([0], np.int32), np.array([1], np.int32)
            subgraph.operators, fixture.subgraphs = [operation], [subgraph]
            data = pack(fixture)
            interpreter = Interpreter(model_content=data, num_threads=1, experimental_op_resolver_type=OpResolverType.BUILTIN_REF)
            interpreter.allocate_tensors()
            values = np.arange(-128, 128, dtype=np.int16).astype(np.int8).reshape(1, 1, 256, 1)
            interpreter.set_tensor(interpreter.get_input_details()[0]['index'], values)
            interpreter.invoke()
            stem = f'g{graph_id}_node{node_id}'
            files[stem + '.tflite'] = data
            files[stem + '.expected.int8.bin'] = interpreter.get_tensor(interpreter.get_output_details()[0]['index']).tobytes()
            rows.append(dict(subgraph=graph_id, node=node_id, values=256, model=stem + '.tflite', expected=stem + '.expected.int8.bin'))
            if len(rows) == 1:
                invalid = copy.deepcopy(fixture)
                invalid.subgraphs[0].tensors[0].quantization.scale[0] = 0
                files['reject_zero_scale.tflite'] = pack(invalid)
                invalid = copy.deepcopy(fixture)
                for tensor in invalid.subgraphs[0].tensors:
                    tensor.type = s.TensorType.INT32
                files['reject_int32.tflite'] = pack(invalid)
    if not rows:
        raise ValueError('No supported INT8 ABS nodes found')
    a.output_dir.mkdir(parents=True, exist_ok=False)
    files['input.int8.bin'] = bytes(range(128, 256)) + bytes(range(128))
    for name, value in files.items():
        (a.output_dir / name).write_bytes(value)
    result = dict(status='REFERENCE_FIXTURES_GENERATED', original_model_sha256=hashlib.sha256(original).hexdigest(), cases=rows,
                  files={name: hashlib.sha256(value).hexdigest() for name, value in files.items()},
                  rejection_expectation='Target must reject invalid Prepare/Allocate and subsequent Invoke',
                  qualification='Independent reference generation only; test actual firmware objects,full models and board separately')
    (a.output_dir / 'fixtures.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(status=result['status'], cases=len(rows), exhaustive_values=256 * len(rows))))


if __name__ == '__main__':
    main()
