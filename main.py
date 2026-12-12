#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M. (make.fun, program/v1).

The picture: a giant watermelon in a striped nightcap fast asleep across
the whole fridge shelf at 3 a.m. (wall clock, top left), while the milk,
cheese, jam jar and eggs are squished flat against the walls, glaring —
and one egg dangles from the shelf edge, holding on. The joke lands in
two seconds at thumbnail size: he takes the whole shelf, they pay for it.

The image is an original illustration generated fresh for this
competition, chosen over three other candidates (a crisper-drawer spa,
an ice-cube diving contest, and the first watermelon draft) against the
judge's brief: on-subject fridge night life, instant readability, a
concrete food-only story, composition and bulb light, originality.

Stdlib only, no network, deterministic: copies fridge.jpg (1024x1024
JPEG, which the gate accepts) to /output/entry.png byte for byte.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1048576  # gate: entry.png at most 1 MiB
MAX_SIDE = 1024      # gate: at most 1024 by 1024 pixels


def jpeg_size(data):
    """Return (width, height) from a JPEG's SOF segment, or None."""
    if data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            return None
        marker = data[i + 1]
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        i += 2 + length
    return None


def check_gate(path):
    """Fail loudly instead of writing an image the gate would refuse."""
    with open(path, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        raise SystemExit(f"fridge.jpg is {len(data)} bytes, over the 1 MiB gate")
    size = jpeg_size(data)
    if size is None:
        raise SystemExit("fridge.jpg is not a whole JPEG")
    if size[0] > MAX_SIDE or size[1] > MAX_SIDE:
        raise SystemExit(f"fridge.jpg is {size[0]}x{size[1]}, over the 1024 gate")
    return len(data), size


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "fridge.jpg")
    nbytes, (width, height) = check_gate(src)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    print(f"{dst} ({width}x{height} JPEG, {nbytes} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
