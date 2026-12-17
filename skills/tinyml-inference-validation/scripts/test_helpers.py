"""Behavior checks for tensor comparisons, timing records and optional schema audit."""
import argparse
import importlib.util
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
sys.dont_write_bytecode=True
SKILLS=Path(__file__).resolve().parents[2]


def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


tensor=load("tensor_compare",SKILLS/"tinyml-inference-validation/scripts/compare_tensors.py")
metrics=load("uart_metrics",SKILLS/"tinyml-inference-validation/scripts/check_metrics.py")
audit=load("model_audit",SKILLS/"tinyml-model-preflight/scripts/audit_model.py")


def record(frame=1,mode="accelerated",core=0,invoke_us=7316000,fps="0.1367",extra=""):
    return (f"TML_PERF frame={frame} mode={mode} core={core} preprocess_us=100 "
            f"invoke_us={invoke_us} invoke_fps={fps} postprocess_us=200 {extra}\r\n").encode()


class Checks(unittest.TestCase):
    schema=None
    model=None
    schema_paths=[]

    def test_signed_tensor_and_lengths(self):
        result=tensor.compare(bytes([128,0,127]),bytes([127,0,128]),"int8")
        self.assertEqual((result["status"],result["mismatches"],result["max_absolute_error"]),("FAIL",2,255))
        self.assertEqual(tensor.compare(b"a",b"ab","uint8")["status"],"FAIL")
        self.assertEqual(tensor.compare(b"x",b"x","int16")["status"],"FAIL")
        self.assertEqual(tensor.compare(b"",b"","int8")["status"],"FAIL")

    def test_float_tolerance_and_nonfinite(self):
        reference=struct.pack("<2f",1,2)
        self.assertEqual(tensor.compare(reference,struct.pack("<2f",1.01,2.01),"float32",atol=.02)["status"],"PASS")
        self.assertEqual(tensor.compare(reference,struct.pack("<2f",1.01,2.01),"float32")["status"],"FAIL")
        nan=struct.pack("<f",float("nan"))
        self.assertEqual(tensor.compare(nan,nan,"float32")["status"],"FAIL")

    def test_int64_and_boolean(self):
        maximum=(1<<63)-1
        result=tensor.compare(struct.pack("<q",maximum),struct.pack("<q",maximum-1),"int64")
        self.assertEqual((result["status"],result["max_absolute_error"]),("FAIL",1))
        self.assertEqual(tensor.compare(b"\x00\x01",b"\x00\x01","bool")["status"],"PASS")
        self.assertEqual(tensor.compare(b"\x02",b"\x02","bool")["status"],"FAIL")

    def test_input_identity_cli(self):
        parent=Path(tempfile.gettempdir()).resolve()
        with tempfile.TemporaryDirectory(prefix="tinyml-compare-check-",dir=parent) as directory:
            temp=Path(directory).resolve();self.assertTrue(temp.is_relative_to(parent))
            for name,data in [("reference",b"\x01\x02"),("actual",b"\x01\x02"),("input1",b"a"),("input2",b"b")]:
                (temp/name).write_bytes(data)
            report=temp/"result.json"
            proc=subprocess.run([sys.executable,str(Path(tensor.__file__)),"--reference",str(temp/"reference"),
                "--actual",str(temp/"actual"),"--dtype","int8","--reference-input",str(temp/"input1"),
                "--actual-input",str(temp/"input2"),"--output",str(report)],capture_output=True)
            result=json.loads(report.read_text())
            self.assertEqual(proc.returncode,1)
            self.assertEqual((result["status"],result["input_identity"]),("FAIL","MISMATCH"))

    def test_aggregate_fps_and_multicore(self):
        raw=record(1,invoke_us=1000000,fps="1.0000")+record(2,invoke_us=2000000,fps="0.5000")
        raw+=record(1,core=1,mode="software",invoke_us=4000000,fps="0.2500")
        result=metrics.analyze(raw);self.assertEqual(result["status"],"PASS")
        self.assertAlmostEqual(result["summary"]["accelerated/core=0"]["aggregate_invoke_fps"],2/3)
        self.assertEqual(len(result["summary"]),2)

    def test_timing_failures(self):
        self.assertEqual(metrics.analyze(record(fps="0.5000"))["status"],"FAIL")
        self.assertEqual(metrics.analyze(record(fps="0.1"))["status"],"FAIL")
        self.assertEqual(metrics.analyze(record(fps="NaN"))["status"],"FAIL")
        self.assertEqual(metrics.analyze(record()+record())["status"],"FAIL")
        self.assertEqual(metrics.analyze(record()+b"*** CRASH ***\r\n")["status"],"FAIL")
        self.assertEqual(metrics.analyze(b"BOOT PASS\r\nPOSE_TIME PIPE us=1\r\n")["status"],"INCOMPLETE")
        self.assertEqual(metrics.analyze(record().replace(b"postprocess_us=200 ",b""))["status"],"INCOMPLETE")
        self.assertEqual(metrics.analyze(record(invoke_us=0,fps="unavailable"))["status"],"INCOMPLETE")

    def test_ticks_and_boot_scope(self):
        sample=record(invoke_us=1000000,fps="1.0000",extra="invoke_ticks=100000000 timer_hz=100000000")
        self.assertEqual(metrics.analyze(sample)["status"],"PASS")
        self.assertEqual(metrics.analyze(sample.replace(b"invoke_ticks=100000000",b"invoke_ticks=200000000"))["status"],"FAIL")
        raw=b"*** CRASH ***\r\nNEW_BOOT\r\n"+sample
        self.assertEqual(metrics.analyze(raw)["status"],"FAIL")
        self.assertEqual(metrics.analyze(raw,"NEW_BOOT")["status"],"PASS")

    def test_metrics_cli(self):
        parent=Path(tempfile.gettempdir()).resolve()
        with tempfile.TemporaryDirectory(prefix="tinyml-metrics-check-",dir=parent) as directory:
            temp=Path(directory).resolve();self.assertTrue(temp.is_relative_to(parent))
            uart=temp/"capture.bin";uart.write_bytes(record())
            output=temp/"summary.json"
            proc=subprocess.run([sys.executable,str(Path(metrics.__file__)),"--uart",str(uart),"--output",str(output)],capture_output=True)
            self.assertEqual(proc.returncode,0,proc.stderr.decode(errors="replace"))
            self.assertEqual(json.loads(output.read_text())["status"],"PASS")

    def test_selected_workers_and_required_mode(self):
        raw=b"".join(record(1,core=core) for core in range(4))
        self.assertEqual(metrics.analyze(raw,expected_cores=[0,1,2,3],required_mode="accelerated")["status"],"PASS")
        self.assertEqual(metrics.analyze(record(),expected_cores=[0,1,2,3])["status"],"INCOMPLETE")
        mixed=b"".join(record(1,core=core,mode="software" if core==3 else "accelerated") for core in range(4))
        self.assertEqual(metrics.analyze(mixed,expected_cores=[0,1,2,3],required_mode="accelerated")["status"],"INCOMPLETE")

    def test_hart_labels_and_identity_conflicts(self):
        raw=record().replace(b"core=0",b"hart_id=0")
        self.assertEqual(metrics.analyze(raw,expected_cores=[0])["status"],"PASS")
        self.assertEqual(metrics.analyze(raw.replace(b"hart_id=0",b"hart_id=0 core=1"))["status"],"FAIL")
        self.assertEqual(metrics.analyze(record().replace(b"core=0 ",b""),expected_cores=[0])["status"],"FAIL")

    def test_expected_timer_not_cpu_frequency(self):
        raw=record(invoke_us=1000000,fps="1.0000",extra="invoke_ticks=250000000 timer_hz=250000000")
        self.assertEqual(metrics.analyze(raw)["status"],"PASS")
        self.assertEqual(metrics.analyze(raw,expected_timer_hz=100000000)["status"],"FAIL")
        self.assertEqual(metrics.analyze(record(),expected_timer_hz=100000000)["status"],"INCOMPLETE")

    def test_all_subgraphs_inventory(self):
        if self.schema is None:self.skipTest("Supply --python-path for schema integration checks")
        import flatbuffers
        schema=self.schema
        model=schema.ModelT();model.version=3;model.operatorCodes=[];model.buffers=[schema.BufferT()]
        model.subgraphs=[]
        for name in (b"first",b"second"):
            graph=schema.SubGraphT();graph.name=name
            tensor_obj=schema.TensorT();tensor_obj.name=b"input";tensor_obj.shape=[1];tensor_obj.type=schema.TensorType.INT8
            graph.tensors=[tensor_obj];graph.inputs=[0];graph.outputs=[0];graph.operators=[]
            model.subgraphs.append(graph)
        builder=flatbuffers.Builder(256);builder.Finish(model.Pack(builder),file_identifier=b"TFL3")
        parent=Path(tempfile.gettempdir()).resolve()
        with tempfile.TemporaryDirectory(prefix="tinyml-audit-check-",dir=parent) as directory:
            temp=Path(directory).resolve();self.assertTrue(temp.is_relative_to(parent))
            path=temp/"two_graphs.tflite";path.write_bytes(builder.Output())
            result=audit.inspect_model(path,schema)
            self.assertEqual(result["status"],"INVENTORY_ONLY")
            self.assertEqual([g["name"] for g in result["subgraphs"]],["first","second"])
            self.assertEqual(result["subgraphs"][1]["tensors"][0]["type"],"INT8")

    def test_real_model_inventory(self):
        if self.schema is None or self.model is None:self.skipTest("Supply --python-path and --model")
        result=audit.inspect_model(self.model,self.schema)
        self.assertTrue(result["subgraphs"])
        self.assertGreater(sum(result["operator_counts"].values()),0)
        self.assertTrue(all(node["firmware_support"]=="not_checked" for g in result["subgraphs"] for node in g["nodes"]))
        option_fields=[node["builtin_options"]["fields"] for g in result["subgraphs"] for node in g["nodes"]
                       if node["builtin_options"].get("type")=="Conv2DOptions"]
        self.assertTrue(any("StrideW" in fields for fields in option_fields))
        parent=Path(tempfile.gettempdir()).resolve()
        with tempfile.TemporaryDirectory(prefix="tinyml-audit-cli-check-",dir=parent) as directory:
            temp=Path(directory).resolve();self.assertTrue(temp.is_relative_to(parent))
            output=temp/"inventory.json"
            command=[sys.executable,str(Path(audit.__file__)),"--model",str(self.model),"--output",str(output)]
            for path in self.schema_paths:command+=["--python-path",str(path)]
            proc=subprocess.run(command,capture_output=True)
            self.assertEqual(proc.returncode,0,proc.stderr.decode(errors="replace"))
            self.assertEqual(json.loads(output.read_text())["sha256"],result["sha256"])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python-path",type=Path,action="append",default=[])
    parser.add_argument("--model",type=Path)
    args=parser.parse_args()
    if args.python_path:Checks.schema=audit.schema_module(args.python_path)
    Checks.schema_paths=args.python_path
    Checks.model=args.model
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Checks))
    raise SystemExit(0 if result.wasSuccessful() else 1)
