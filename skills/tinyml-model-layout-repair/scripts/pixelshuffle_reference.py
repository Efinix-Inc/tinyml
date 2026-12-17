"""Independent opaque-element PixelShuffle mapping; does not rewrite a model."""
import argparse
import hashlib
import json
from pathlib import Path


def rearrange(data, batch, height, width, channels, block, source_layout='NHWC', order='pytorch', output_layout='NHWC', element_bytes=1):
    if any(v <= 0 for v in (batch, height, width, channels, block, element_bytes)):
        raise ValueError('Dimensions and element size must be positive')
    if source_layout not in ('NHWC', 'NCHW') or output_layout not in ('NHWC', 'NCHW') or order not in ('pytorch', 'tensorflow'):
        raise ValueError('Unknown layout or subpixel channel order')
    depth = channels * block * block
    if len(data) != batch * height * width * depth * element_bytes:
        raise ValueError('Prefix byte length does not match the supplied contract')
    result = bytearray(len(data))
    oh, ow = height * block, width * block
    for n in range(batch):
        for y in range(oh):
            for x in range(ow):
                sub = (y % block) * block + x % block
                for c in range(channels):
                    d = c * block * block + sub if order == 'pytorch' else sub * channels + c
                    src = ((n * height + y // block) * width + x // block) * depth + d if source_layout == 'NHWC' else ((n * depth + d) * height + y // block) * width + x // block
                    dst = ((n * oh + y) * ow + x) * channels + c if output_layout == 'NHWC' else ((n * channels + c) * oh + y) * ow + x
                    result[dst * element_bytes:(dst + 1) * element_bytes] = data[src * element_bytes:(src + 1) * element_bytes]
    return bytes(result)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('prefix', type=Path)
    ap.add_argument('--output', type=Path, required=True)
    for name in ['height', 'width', 'channels', 'block']:
        ap.add_argument('--' + name, type=int, required=True)
    ap.add_argument('--batch', type=int, default=1)
    ap.add_argument('--element-bytes', type=int, choices=[1, 2, 4, 8], default=1)
    ap.add_argument('--source-layout', choices=['NHWC', 'NCHW'], required=True)
    ap.add_argument('--order', choices=['pytorch', 'tensorflow'], required=True)
    ap.add_argument('--output-layout', choices=['NHWC', 'NCHW'], default='NHWC')
    a = ap.parse_args()
    if a.output.resolve() == a.prefix.resolve() or a.output.exists():
        ap.error('Use a new output path; preserve the original prefix tensor')
    source = a.prefix.read_bytes()
    output = rearrange(source, a.batch, a.height, a.width, a.channels, a.block, a.source_layout, a.order, a.output_layout, a.element_bytes)
    a.output.write_bytes(output)
    print(json.dumps(dict(bytes=len(output), source_sha256=hashlib.sha256(source).hexdigest(), output_sha256=hashlib.sha256(output).hexdigest(), qualification='Index mapping only; compare against the repaired full model separately')))


if __name__ == '__main__':
    main()
