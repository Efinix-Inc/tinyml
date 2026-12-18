"""Extract length-framed TML_BLOB/SR_BLOB UART bodies; integrity is not inference proof."""
import argparse
import hashlib
import json
import re
from pathlib import Path

HEADER = re.compile(rb'(?:^|(?<=[\r\n]))(TML|SR)_BLOB kind=(\w+) id=(\d+) size=(\d+) fnv=((?:0x)?[0-9a-fA-F]+)\r\n', re.M)


def fnv1a(data):
    h = 2166136261
    for value in data:
        h = ((h ^ value) * 16777619) & 0xffffffff
    return h


def parse(data, max_payload=256 * 1024 * 1024):
    cursor, frames, events, errors, payloads = 0, [], [], [], []
    incomplete = False
    while True:
        match = HEADER.search(data, cursor)
        if not match:
            tail = data[cursor:]
            # An unfinished header at EOF is also incomplete, not verified text.
            candidates = [tail.rfind(prefix) for prefix in (b'TML_BLOB ', b'SR_BLOB ')]
            cut = max(candidates)
            if cut >= 0 and (cut == 0 or tail[cut - 1:cut] in (b'\r', b'\n')):
                incomplete = True
                events.append(tail[:cut])
            else:
                events.append(tail)
            break
        events.append(data[cursor:match.start()])
        size, kind, ident = int(match[4]), match[2].decode(), int(match[3])
        footer = match[1] + b'_BLOB_END\r\n'
        footer = b'\r\n' + footer
        if size <= 0 or size > max_payload:
            errors.append(f'{kind}/{ident}: invalid payload size {size}')
            break
        end = match.end() + size
        if len(data) < end + len(footer):
            incomplete = True
            break
        payload = data[match.end():end]
        valid_footer = data[end:end + len(footer)] == footer
        actual = fnv1a(payload)
        valid = valid_footer and actual == int(match[5], 16)
        frames.append(dict(kind=kind, id=ident, size=size, offset=match.end(),
                           fnv_expected=match[5].decode(), fnv_actual=f'0x{actual:08x}',
                           footer_valid=valid_footer, integrity='PASS' if valid else 'FAIL',
                           sha256=hashlib.sha256(payload).hexdigest()))
        payloads.append(payload)
        if not valid:
            errors.append(f'{kind}/{ident}: checksum or footer mismatch')
            break  # Do not resynchronize through corrupt binary data as text.
        cursor = end + len(footer)
    status = 'FAIL' if errors else ('INCOMPLETE' if incomplete else ('PASS' if frames else 'NO_FRAMES'))
    return dict(status=status, frames=frames, errors=errors,
                qualification='Framing/checksum only; full reference comparison remains required'), b''.join(events), payloads


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('capture', type=Path)
    ap.add_argument('--output-dir', type=Path, required=True)
    ap.add_argument('--max-payload', type=int, default=256 * 1024 * 1024)
    args = ap.parse_args()
    raw = args.capture.read_bytes()
    result, events, bodies = parse(raw, args.max_payload)
    args.output_dir.mkdir(parents=True, exist_ok=False)
    for number, (frame, body) in enumerate(zip(result['frames'], bodies)):
        if frame['integrity'] == 'PASS':
            (args.output_dir / f'{number:03d}_{frame["kind"]}_{frame["id"]}.bin').write_bytes(body)
    (args.output_dir / 'events.bin').write_bytes(events)
    (args.output_dir / 'events-visible.txt').write_text(
        events.decode('ascii', errors='backslashreplace').replace('\\', '\\\\').replace('\r', r'\r').replace('\n', r'\n' + '\n'), encoding='utf-8')
    result.update(source=str(args.capture.resolve()), source_sha256=hashlib.sha256(raw).hexdigest())
    (args.output_dir / 'frames.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(dict(status=result['status'], complete_frames=len(result['frames']), errors=result['errors'])))
    return 0 if result['status'] == 'PASS' else (2 if result['status'] in ('INCOMPLETE', 'NO_FRAMES') else 1)


if __name__ == '__main__':
    raise SystemExit(main())
