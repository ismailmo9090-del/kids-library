#!/usr/bin/env python3
"""3D renders ki transparent padding trim karo (in place).

Har webp ka alpha bbox naapo, ~4% margin chhod ke crop karo, taaki
object-fit:contain me character/object bada dikhe. Idempotent hai:
dobara chalane par pehle se trimmed image lagbhag waisi hi rehti hai.

Usage: python3 tools/trim_renders.py [--dry-run]
"""
import glob
import os
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARGIN = 0.04  # bbox size ka 4% har taraf


def fill_of(im):
    bb = im.getchannel('A').getbbox()
    if not bb:
        return 0.0, None
    return ((bb[2] - bb[0]) * (bb[3] - bb[1])) / (im.width * im.height), bb


def main():
    dry = '--dry-run' in sys.argv
    files = sorted(glob.glob(os.path.join(ROOT, 'assets/3d-renders/**/*.webp'),
                              recursive=True))
    before, after, bytes_before, bytes_after, trimmed = [], [], 0, 0, 0
    for path in files:
        im = Image.open(path).convert('RGBA')
        f0, bb = fill_of(im)
        if not bb:
            print('SKIP (fully transparent):', path)
            continue
        before.append(f0)
        bytes_before += os.path.getsize(path)
        bw, bh = bb[2] - bb[0], bb[3] - bb[1]
        mx, my = max(2, round(bw * MARGIN)), max(2, round(bh * MARGIN))
        box = (max(0, bb[0] - mx), max(0, bb[1] - my),
               min(im.width, bb[2] + mx), min(im.height, bb[3] + my))
        out = im.crop(box)
        f1, _ = fill_of(out)
        after.append(f1)
        if box != (0, 0, im.width, im.height):
            trimmed += 1
            if not dry:
                out.save(path, 'WEBP', quality=90, method=6)
        bytes_after += os.path.getsize(path) if not dry else 0
        # verify: file dobara khulni chahiye
        if not dry:
            chk = Image.open(path)
            chk.load()
            assert chk.size == out.size, (path, chk.size, out.size)
    n = len(before)
    print(f'{n} renders, {trimmed} trimmed{" (dry-run)" if dry else ""}')
    print(f'avg bbox fill: {sum(before)/n:.1%} -> {sum(after)/n:.1%}')
    if not dry:
        print(f'size: {bytes_before/1e6:.2f} MB -> {bytes_after/1e6:.2f} MB')
    return 0


if __name__ == '__main__':
    sys.exit(main())
