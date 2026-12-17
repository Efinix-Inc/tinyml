"""Combine bitstream + firmware, flash it, start the design and capture UART output.

Usage (Efinity python, after setup.bat / setup.sh; flash.cmd / flash.sh do both):
  flash.py <project-folder> <app> [--fw-addr 0x380000] [--expect TEXT] [--no-flash]
           [--mode auto|active|jtag_bridge] [--url URL] [--loader <bridge.bit>]
  flash.py <project-folder> <app> --reboot [--expect TEXT]   restart from flash, capture boot (no write);
                                                             without --expect it reuses the banner saved by
                                                             the last flash that passed --expect
  flash.py <project-folder> <app> --list-usb                 print the URLs ftdi_program accepts for --url

--reboot  active mode: a 256-byte read_flash holds CRESET_N low and releases it at the end, so the FPGA
          reconfigures from flash exactly as at power-up (bitstream and firmware). jtag_bridge mode: loads
          outflow/<name>.bit over JTAG; the SoC bootloader then reads the firmware from flash.
Boot check: BOOT SEEN only when the --expect text arrives on a port (other ports' traffic, e.g. COM6 UVC:
          text, never counts). A flash that passes --expect saves the port and text to outflow/boot_<app>.txt.
          A COM port held by another program (a uart.py capture, a terminal) makes the check fail with
          UART BLOCKED instead of reporting success. Exit codes: 0 pass, 1 boot text missing, 2 port blocked
          or pyserial missing (boot not checked).
--url     must be one of the URLs printed by --list-usb (ftdi_program's own format, e.g.
          ftdi://0x0403:0x6011:1:4/1 on Windows); pyftdi's URLs (ftdi://ftdi:4232:...) are rejected.

Combined image: outflow/<name>.hex at 0x0, <app>.bin at --fw-addr (default: USER_SOFTWARE_FLASH from the
generated bootloader's bootloaderConfig.h, else 0x380000, 0x500000 on Ti375), one byte per line, gaps 0xFF -> outflow/combined_<app>.hex.

Modes (--mode auto picks from the device):
  active       SPI Active through the board's FTDI SPI port: erase_flash, then active.
               Used for boards with a known erase size (Ti60F225, T120F324, T120F576).
  jtag_bridge  SPI Active using JTAG Bridge (needs only JTAG): load the JTAG-to-SPI flash loader
               from <efinity>/pgm/fli/<family>/ over JTAG, write the image with the bridge, then
               load outflow/<name>.bit over JTAG so the design (and the SoC bootloader) starts
               without a reset. Used for every other device (e.g. Ti180J484, Ti125, Ti120, Ti375).
"""
import argparse
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from project import find, serial_kwargs  # noqa: E402

WRAP = "flash.cmd" if os.name == "nt" else "flash.sh"

# Minimum erase sizes from the EVSoC README for boards flashed through the FTDI SPI port.
ERASE = {"Ti60F225": 0x800000, "T120F324": 0x1000000, "T120F576": 0x1000000}
# Titanium / Topaz JTAG device IDs (from <efinity>/pgm/bin/device_db.xml), used to pick the flash loader
# <efinity>/pgm/fli/<family>/u<IDCODE>.bit. Longest matching device-name prefix wins.
IDCODE = {"Ti35": "10661A79", "Ti60": "10660A79", "Ti85": "006C2A79", "TJ85": "006C2EF3",
          "Ti90": "00691A79", "Ti90L484": "00688A79", "Ti95": "006E2A79",
          "Ti120": "00692A79", "Ti120L484": "0068CA79", "Ti125": "006E0A79",
          "Ti135": "006C0A79", "TJ135": "006C0EF3", "Ti165": "006A1A79", "TJ165": "006A1EF3",
          "Ti180M": "00680A79", "Ti180J": "00690A79", "Ti180L484": "00684A79",
          "Ti240": "006A2A79", "TJ240": "006A2EF3", "Ti375": "006A0A79", "TJ375": "006A0EF3",
          "Tz50": "10668A79", "TP50": "10678A79", "Tz75": "006C8A79", "TP75": "006D8EF3",
          "Tz100": "006C9A79", "TP100": "006D9EF3", "Tz110": "00698A79", "TP110": "0069CA79",
          "Tz170": "00699A79", "TP170": "0069DA79", "Tz200": "006A8A79", "TP200": "006B8EF3",
          "Tz325": "006A9A79", "TP325": "006B9EF3"}

ap = argparse.ArgumentParser()
ap.add_argument("project")
ap.add_argument("app")
ap.add_argument("--fw-addr", type=lambda s: int(s, 0), default=None)
ap.add_argument("--expect", nargs="+", default=None, help="UART text that proves boot (several words allowed, quotes optional)")
ap.add_argument("--no-flash", action="store_true")
ap.add_argument("--mode", choices=["auto", "active", "jtag_bridge"], default="auto")
ap.add_argument("--url", default=None, help="FTDI URL when several boards are connected")
ap.add_argument("--loader", default=None, help="JTAG-to-SPI flash loader .bit (jtag_bridge mode)")
ap.add_argument("--reboot", action="store_true", help="restart the FPGA from flash and capture boot; writes nothing")
ap.add_argument("--list-usb", action="store_true", help="list the URLs ftdi_program accepts for --url")
a = ap.parse_args()
if a.expect:
    a.expect = " ".join(a.expect)

proj = Path(a.project).resolve()
p = find(proj)
app_rel = a.app.replace("\\", "/").strip("/")  # gpioDemo, or gpio/gpioDemo under a category folder (Efinity 2026.1+)
app_name = Path(app_rel).name
boot_rec = proj / "outflow" / f"boot_{app_name}.txt"
if a.reboot and not a.expect and not a.list_usb:
    if boot_rec.is_file():
        rec = boot_rec.read_text(encoding="utf-8").splitlines()
        a.expect = rec[1] if len(rec) > 1 else None
    if not a.expect:
        sys.exit(f"FAIL: --reboot needs --expect TEXT (the app's boot banner); {boot_rec.name} does not exist yet "
                 "(it is written by a flash that passed --expect)")
    print(f"EXPECT {a.expect!r} (from {boot_rec.name})")
dev = p["DEVICE"]
boot_cfg = sorted(proj.glob("embedded_sw/*/software/standalone/bootloader/src/bootloaderConfig.h"))
boot_m = re.search(r"USER_SOFTWARE_FLASH\s+(0x[0-9a-fA-F]+)", boot_cfg[0].read_text(errors="replace")) if boot_cfg else None
if a.fw_addr is not None:
    fw_addr, fw_src = a.fw_addr, "--fw-addr"
elif boot_m:  # the generated bootloader reads the firmware from this flash address
    fw_addr, fw_src = int(boot_m.group(1), 16), "bootloaderConfig.h USER_SOFTWARE_FLASH"
else:
    fw_addr, fw_src = (0x500000 if dev.startswith("Ti375") else 0x380000), "default"
mode = a.mode if a.mode != "auto" else ("active" if dev in ERASE else "jtag_bridge")
efx = Path(os.environ.get("EFINITY_HOME") or os.environ.get("EFINITY_DIR", ""))
pgm = efx / "pgm/bin/efx_pgm/ftdi_program.py"
url = ["--url", a.url] if a.url else []
if (a.list_usb or a.reboot) and not pgm.is_file():
    sys.exit(f"FAIL: {pgm} not found; run through {Path(__file__).parent / WRAP} (it sets up Efinity)")
if a.list_usb:
    r = subprocess.run([sys.executable, str(pgm), "-l"], capture_output=True, text=True)
    print(r.stdout + r.stderr)
    print("Pass one of these URLs to --url (pyftdi's ftdi://ftdi:4232:... form is not accepted).")
    sys.exit(r.returncode)

# --- combine + verify ---------------------------------------------------------
bit_hex = proj / "outflow" / f"{p['NAME']}.hex"
bins = sorted(set(proj.glob(f"embedded_sw/*/software/standalone/{app_rel}/build/{app_name}.bin"))
              | set(proj.glob(f"embedded_sw/*/software/standalone/*/{app_rel}/build/{app_name}.bin")))
if a.reboot:
    pass
elif not bit_hex.exists() or not bins:
    sys.exit(f"FAIL: need {bit_hex.name} and build/{app_name}.bin - run efinity-build first")
if not a.reboot:
    bit = bytes(int(t, 16) for t in bit_hex.read_text().split())
    fw = bins[0].read_bytes()
    if len(bit) > fw_addr:
        sys.exit(f"FAIL: bitstream {len(bit):#x} B overlaps firmware at {fw_addr:#x}")
    img = bit + b"\xff" * (fw_addr - len(bit)) + fw
    out = proj / "outflow" / f"combined_{app_name}.hex"
    out.write_text("\n".join(f"{b:02X}" for b in img) + "\n")
    back = bytes(int(t, 16) for t in out.read_text().split())
    assert back[: len(bit)] == bit and back[fw_addr: fw_addr + len(fw)] == fw
    print(f"COMBINE PASS {dev}: bitstream {len(bit):#x} B @0x0, firmware {len(fw):#x} B @{fw_addr:#x}, "
          f"image ends {len(img):#x} -> {out}")
print(f"MODE {mode}" + (" (auto)" if a.mode == "auto" else "") + f"; firmware address from {fw_src}")
if a.no_flash and not a.reboot:
    sys.exit(0)
if not pgm.is_file():
    sys.exit(f"FAIL: {pgm} not found; run through {Path(__file__).parent / WRAP} (it sets up Efinity)")


def run(args, what):
    r = subprocess.run([sys.executable, str(pgm), *args, *url], capture_output=True, text=True)
    if r.returncode:
        print(r.stdout[-1500:], r.stderr[-1500:])
    return r.returncode == 0


def bridge_mode_name():
    """jtag_bridge from Efinity 2025.1; older releases call the same mode jtag_bridge_new."""
    m = re.search(r"(20\d\d)\.(\d)", str(efx))
    return "jtag_bridge_new" if m and (int(m.group(1)), int(m.group(2))) < (2025, 1) else "jtag_bridge"


def loaders():
    """Candidate flash loaders, best guess first: --loader, then a file named after the device's JTAG ID."""
    if a.loader:
        return [Path(a.loader)]
    d = efx / "pgm" / "fli" / p["FAMILY"].lower()
    files = sorted(d.glob("*.bit")) if d.is_dir() else []
    key = next((v for k, v in sorted(IDCODE.items(), key=lambda kv: -len(kv[0])) if dev.startswith(k)
                and ("L484" in k) == ("L484" in dev)), None)
    hit = [f for f in files if key and key[1:].lower() in f.stem.lower()]
    return hit + [f for f in files if f not in hit]


# --- UART listeners (start before the design starts: boot output prints once) --
logs, stop = {}, threading.Event()
uart_ok = True
try:
    import serial
    from serial.tools import list_ports

    busy = []

    def listen(port):
        try:
            with serial.Serial(port, 115200, timeout=0.1, **serial_kwargs()) as s:
                while not stop.is_set():
                    logs[port] += s.read(4096)
        except Exception:
            logs.pop(port, None)
            busy.append(port)

    for cp in list_ports.comports():
        logs[cp.device] = bytearray()
        threading.Thread(target=listen, args=(cp.device,), daemon=True).start()
except ImportError:
    uart_ok = False
    print("UART SKIPPED: pyserial not available in this Python (pip install pyserial); boot cannot be checked")

# --- reboot only (nothing written) --------------------------------------------
if a.reboot:
    time.sleep(0.5)  # listeners open before the FPGA restarts
    if mode == "active":
        rd = proj / "outflow" / "reboot_read.hex"
        ok = run(["-m", "read_flash", "--address", "0x0", "--num_bytes", "256", "-o", str(rd)], "reboot")
        print("REBOOT " + ("PASS: CRESET_N pulsed by read_flash; FPGA reconfigured from flash" if ok else "FAIL: read_flash"))
    else:
        bitfile = proj / "outflow" / f"{p['NAME']}.bit"
        ok = bitfile.is_file() and run([str(bitfile), "-m", "jtag"], "reboot")
        print("REBOOT " + ("PASS: bitstream loaded over JTAG; SoC boots the firmware from flash (not a power-up "
                           "configuration from flash)" if ok else "FAIL: JTAG load of " + bitfile.name))
    if not ok:
        stop.set()
        sys.exit(1)
# --- flash --------------------------------------------------------------------
elif mode == "active":
    if dev not in ERASE:
        stop.set()
        sys.exit(f"STOP: no known SPI Active erase size for {dev}; use --mode jtag_bridge")
    erase = max(ERASE[dev], (len(img) + 0xFFFF) & ~0xFFFF)  # never erase less than the image
    for args in (["-m", "erase_flash", "--address", "0x0", "--num_bytes", hex(erase)], ["-m", "active", str(out)]):
        if not run(args, args[1]):
            stop.set()
            sys.exit(f"FAIL: ftdi_program {args[1]}")
        print(f"FLASH {args[1]} PASS ({' '.join(args[1:])})")
else:
    cands = loaders()
    if not cands:
        stop.set()
        sys.exit(f"STOP: no flash loader in {efx / 'pgm' / 'fli' / p['FAMILY'].lower()} (needs Efinity 2023.2+); "
                 "pass --loader <file.bit>")
    done = None
    for c in cands:  # the right loader is first when its JTAG ID is known; otherwise try each in turn
        if run([str(c), "-m", "jtag"], "load loader") and run(
                [str(out), "-m", bridge_mode_name(), "--jtag_bridge_mode", "erase_and_write", "--address", "0x0"],
                "bridge write"):
            done = c
            break
        print(f"loader {c.name}: no bridge, trying next")
    if not done:
        stop.set()
        sys.exit("FAIL: JTAG bridge write failed with every loader (tried: " + ", ".join(c.name for c in cands)
                 + "); pass --loader <file.bit> or check the JTAG cable")
    print(f"FLASH {bridge_mode_name()} PASS (loader {done.name}, erase_and_write @0x0)")
    bitfile = proj / "outflow" / f"{p['NAME']}.bit"
    if bitfile.is_file() and run([str(bitfile), "-m", "jtag"], "start design"):
        print(f"START PASS: {bitfile.name} loaded over JTAG; the SoC boots firmware from flash")
    else:
        print("START SKIPPED: no .bit to load; press the board's reset (or power-cycle) to boot from flash")

time.sleep(10)
stop.set()
time.sleep(0.3)
what = "REBOOT" if a.reboot else "FLASH"
busy = sorted(set(busy)) if "busy" in dir() else []
if a.expect and not uart_ok:
    print(f"{what} PASS, BOOT NOT CHECKED: pyserial missing, so no COM port was read (pip install pyserial)")
    sys.exit(2)
if a.expect:
    hits = [port for port, b in logs.items() if a.expect.encode() in b]
    for port in hits:
        print(f"UART {port} (boot port):\n" + repr(bytes(logs[port][-1500:]))[2:-1])
    if hits:
        boot_rec.parent.mkdir(parents=True, exist_ok=True)
        boot_rec.write_text(f"{hits[0]}\n{a.expect}\n", encoding="utf-8")
        print(f"{what} PASS, BOOT SEEN on {', '.join(hits)}")
        sys.exit(0)
    if busy:
        print(f"UART BLOCKED: {', '.join(busy)} held by another program (a uart.py capture or terminal); "
              "close it and rerun. Boot NOT verified.")
        sys.exit(2)
    others = {port: bytes(b[-200:]) for port, b in logs.items() if b.strip()}
    for port, b in others.items():
        print(f"UART {port}: other text, not the expected banner: {repr(b)[2:-1]}")
    print(f"{what} PASS, BOOT FAIL: {a.expect!r} not seen on {', '.join(logs) or 'any port'} "
          "- check the board's boot mode, then efinix-boot-debug")
    sys.exit(1)
for port, b in logs.items():
    if b.strip():
        print(f"UART {port} (output, not checked):\n" + repr(bytes(b[-1500:]))[2:-1])
if busy:
    print("UART: could not open " + ", ".join(busy) + " (another program holds it)")
print(f"{what} PASS, BOOT UNVERIFIED (pass --expect \"<boot banner>\" to check it)")
