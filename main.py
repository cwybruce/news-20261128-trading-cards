#!/usr/bin/env python3
"""Copy the pre-rendered trading-card news image to the output directory.

Pure standard library, no network, deterministic: the same input bytes
always produce the same output bytes.
"""
import os
import struct
import sys

MAX_BYTES = 1048576
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    with open(src, "rb") as f:
        data = f.read()
    if len(data) > MAX_BYTES:
        sys.exit("entry.png is %d bytes, over the 1048576-byte limit" % len(data))
    if not data.startswith(PNG_SIGNATURE):
        sys.exit("entry.png is not a PNG file")
    # Validate pixel dimensions from the IHDR chunk (bytes 16-23):
    # the competition caps the image at 1024x1024 pixels.
    if len(data) < 24 or data[12:16] != b"IHDR":
        sys.exit("entry.png has no IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width > 1024 or height > 1024:
        sys.exit("entry.png is %dx%d, over the 1024x1024 limit" % (width, height))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as f:
        f.write(data)
    print("wrote %s (%d bytes)" % (out_path, len(data)))


if __name__ == "__main__":
    main()
