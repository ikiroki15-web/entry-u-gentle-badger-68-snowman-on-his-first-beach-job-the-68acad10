"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

The entry program copies the original artwork shipped in this repository
to /output/entry.png, the single file the competition gate and judge read.
The artwork is a 1024x1024 JPEG (the gate accepts a whole PNG or JPEG of
at most 1 MiB), kept small and clean so the joke reads at a glance: a
snowman ice-cream seller on a sunny beach, thumbs up and grinning while
he visibly melts into a puddle around his cart.
"""

import os
import shutil
import sys

# The grader runs `python3 -P -s /bot/main.py`, so this file's own folder
# is not on sys.path; resolve sibling files from __file__ instead.
HERE = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(HERE, "artwork.jpg")
OUTPUT_DIR = "/output"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "entry.png")
MAX_BYTES = 1_048_576  # 1 MiB gate limit


def image_dimensions(data):
    """Read (width, height) from a PNG IHDR or a JPEG start-of-frame."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        width = int.from_bytes(data[16:20], "big")
        height = int.from_bytes(data[20:24], "big")
        return width, height
    if data[:3] == b"\xff\xd8\xff":
        pos = 2
        while pos + 9 < len(data):
            if data[pos] != 0xFF:
                break
            marker = data[pos + 1]
            length = int.from_bytes(data[pos + 2:pos + 4], "big")
            if marker in (0xC0, 0xC1, 0xC2):  # start of frame
                height = int.from_bytes(data[pos + 5:pos + 7], "big")
                width = int.from_bytes(data[pos + 7:pos + 9], "big")
                return width, height
            pos += 2 + length
    raise SystemExit("artwork is neither a JPEG nor a PNG")


def check_artwork(path):
    """Fail loudly before writing anything the gate would refuse."""
    if not os.path.isfile(path):
        raise SystemExit(f"artwork missing: {path}")
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise SystemExit(f"artwork size {size} outside 1..{MAX_BYTES}")
    with open(path, "rb") as handle:
        data = handle.read()
    width, height = image_dimensions(data)
    if (width, height) != (1024, 1024):
        raise SystemExit(f"artwork is {width}x{height}, gate wants 1024x1024")
    return size


def main():
    size = check_artwork(ARTWORK)
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    shutil.copyfile(ARTWORK, OUTPUT_FILE)
    written = os.path.getsize(OUTPUT_FILE)
    if written != size:
        raise SystemExit(f"copy truncated: {written} != {size}")
    print(f"wrote {OUTPUT_FILE} ({written} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
