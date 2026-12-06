#!/usr/bin/env python3
"""Copy the front page image to the output directory.

The entry image is rendered by draw.py and shipped as entry.png beside this
program. This program only copies it to $MAKEFUN_OUTPUT_DIR, checking the
file's size and dimensions first so a broken image never goes out.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
TARGET_NAME = "entry.png"

MAX_BYTES = 1048576
EXPECTED_W = 1024
EXPECTED_H = 1024


def png_dimensions(path):
    """Read width and height from a PNG header without any library."""
    with open(path, "rb") as fh:
        header = fh.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    if not os.path.isfile(SOURCE):
        print("entry.png is missing from the repository", file=sys.stderr)
        return 1

    size = os.path.getsize(SOURCE)
    if size > MAX_BYTES:
        print("entry.png is %d bytes, over the 1 MiB limit" % size,
              file=sys.stderr)
        return 1
    width, height = png_dimensions(SOURCE)
    if (width, height) != (EXPECTED_W, EXPECTED_H):
        print("entry.png is %dx%d, expected 1024x1024" % (width, height),
              file=sys.stderr)
        return 1

    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, TARGET_NAME)
    shutil.copyfile(SOURCE, target)
    if sha256_of(target) != sha256_of(SOURCE):
        print("copy failed: checksum mismatch", file=sys.stderr)
        return 1
    print("copied entry.png (%d bytes, %dx%d, sha256 %s)"
          % (size, width, height, sha256_of(target)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
