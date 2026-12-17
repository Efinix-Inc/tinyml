"""Serial helper for Efinix boards (needs: pip install pyserial).

  uart.py list
  uart.py find    --pattern Ready [--seconds 8]      which port shows the pattern (reset/flash first)
  uart.py capture --port COM5 [--baud 115200] [--seconds 5]
  uart.py expect  --port COM5 --pattern "Hello" [--timeout 10]
  uart.py send    --port COM5 --text hi [--eol crlf|lf|cr|none] [--pattern "OK"] [--timeout 5]
Add --raw to print exact bytes with \r and \n visible (Python repr) instead of decoded lines.
--pattern and --text accept several words without quotes (joined with spaces).

Output is also saved to .agent-cache/uart-<port>.log (relative to the current folder).
expect/send exit 0 when the pattern (a regular expression) is seen, 1 on timeout, 2 on error.
--seconds and --timeout mean the same (how long to listen); give either one.
On Linux ports are /dev/ttyUSB* and are opened exclusively, so a port another program holds is reported, as on Windows.
"""
import argparse
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from project import serial_kwargs  # noqa: E402

try:
    import serial
    from serial.tools import list_ports
except ImportError:
    sys.exit("pyserial missing: run  pip install pyserial")


RAW = False


def log_path(port):
    p = Path(".agent-cache") / f"uart-{re.sub(r'[^A-Za-z0-9]', '_', port)}.log"
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def read_until(ser, pattern, timeout):
    rx = re.compile(pattern) if pattern else None
    buf, end = "", time.time() + timeout
    while time.time() < end:
        data = ser.read(ser.in_waiting or 1)
        if data:
            buf += data.decode("iso-8859-1", errors="replace")
            if rx and rx.search(buf):
                return buf, True
    return buf, False


def report(port, text, found, pattern):
    log_path(port).write_text(text, encoding="utf-8")
    if RAW:
        print(f"{'FOUND' if found else 'NOT FOUND'}: {pattern!r}" if pattern else "RAW:")
        print("  " + repr(text))
        print(f"-- {len(text)} bytes (full log: {log_path(port)})")
        return
    lines = text.splitlines()
    if pattern:
        hits = [l for l in lines if re.search(pattern, l)]
        print(f"{'FOUND' if found else 'NOT FOUND'}: {pattern!r}")
        for l in hits[:10]:
            print("  match:", l)
    print(f"-- last {min(10, len(lines))} of {len(lines)} lines (full log: {log_path(port)})")
    for l in lines[-10:]:
        print(l)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "find", "capture", "expect", "send"])
    ap.add_argument("--port")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--seconds", type=float, help="listen time for find/capture (default 5); same as --timeout")
    ap.add_argument("--timeout", type=float, help="wait limit for expect/send (default 10); same as --seconds")
    ap.add_argument("--pattern", nargs="+")
    ap.add_argument("--text", nargs="+")
    ap.add_argument("--eol", choices=["crlf", "lf", "cr", "none"], default="crlf")
    ap.add_argument("--raw", action="store_true")
    a = ap.parse_args()
    # --seconds and --timeout are interchangeable: each command uses whichever was given, else its own default.
    given = a.seconds if a.seconds is not None else a.timeout
    a.seconds = given if given is not None else 5
    a.timeout = given if given is not None else 10
    global RAW
    RAW = a.raw
    a.pattern = " ".join(a.pattern) if a.pattern else None
    a.text = " ".join(a.text) if a.text is not None else None

    if a.cmd == "list":
        for p in list_ports.comports():
            print(f"{p.device}\t{p.description}\tVID:PID={p.vid}:{p.pid}\tSN={p.serial_number}")
        return 0
    if a.cmd == "find":
        if not a.pattern:
            ap.error("--pattern is required")
        import threading
        bufs, stop = {}, threading.Event()

        def grab(dev):
            try:
                with serial.Serial(dev, a.baud, timeout=0.1, **serial_kwargs()) as s:
                    while not stop.is_set():
                        bufs[dev] = bufs.get(dev, b"") + s.read(4096)
            except serial.SerialException:
                bufs[dev] = None

        ts = [threading.Thread(target=grab, args=(p.device,), daemon=True) for p in list_ports.comports()]
        for t in ts:
            t.start()
        time.sleep(a.seconds)
        stop.set()
        for t in ts:
            t.join(1)
        hit = [d for d, b in bufs.items() if b and re.search(a.pattern, b.decode("iso-8859-1"))]
        for d, b in sorted(bufs.items()):
            state = "BUSY (held by another program)" if b is None else (f"{len(b)} bytes" + (" <- MATCH" if d in hit else ""))
            print(f"{d}: {state}")
        print(f"FOUND {hit[0]}" if len(hit) == 1 else ("NOT FOUND (reset or flash the board, then run again within --seconds)" if not hit else "SEVERAL: " + ", ".join(hit)))
        return 0 if len(hit) == 1 else 1
    if not a.port:
        ap.error("--port is required")
    try:
        ser = serial.serial_for_url(a.port, a.baud, bytesize=8, parity="N", stopbits=1, timeout=0.1, **(serial_kwargs() if not a.port.startswith(("socket:", "rfc2217:", "loop:")) else {}))
    except serial.SerialException as e:
        print(f"ERROR: cannot open {a.port}: {e} (is another program using it?)")
        return 2
    with ser:
        if a.cmd == "capture":
            text, _ = read_until(ser, None, a.seconds)
            report(a.port, text, False, None)
            return 0
        if a.cmd == "send":
            if a.text is None:
                ap.error("--text is required")
            ser.reset_input_buffer()
            eol = {"crlf": "\r\n", "lf": "\n", "cr": "\r", "none": ""}[a.eol]
            ser.write((a.text + eol).encode("iso-8859-1"))
        if a.cmd == "expect" and not a.pattern:
            ap.error("--pattern is required")
        text, found = read_until(ser, a.pattern, a.timeout)
        report(a.port, text, found, a.pattern)
        return 0 if (found or not a.pattern) else 1


if __name__ == "__main__":
    sys.exit(main())
