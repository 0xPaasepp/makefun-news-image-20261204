#!/usr/bin/env python3
"""Ship the rendered broadsheet image.

Runs on stock Python 3.13 with the standard library only. It takes the
entry.png sitting next to this script, checks it is a whole 1024x1024 PNG,
and copies it byte for byte to the output directory.
"""

import hashlib
import os
import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def fail(message):
    print("error: " + message, file=sys.stderr)
    raise SystemExit(1)


def read_png(path):
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as exc:
        fail("cannot read %s: %s" % (path, exc))


def check_png(data):
    if len(data) < 8 or data[:8] != PNG_SIGNATURE:
        fail("not a PNG file")
    pos = 8
    width = height = None
    saw_iend = False
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        kind = data[pos + 4:pos + 8]
        end = pos + 8 + length + 4
        if end > len(data):
            fail("truncated PNG chunk %r" % kind)
        body = data[pos + 8:pos + 8 + length]
        stored_crc = struct.unpack(">I", data[pos + 8 + length:end])[0]
        if zlib.crc32(kind + body) & 0xFFFFFFFF != stored_crc:
            fail("bad CRC in %r chunk" % kind)
        if kind == b"IHDR":
            width, height = struct.unpack(">II", body[:8])
        if kind == b"IEND":
            saw_iend = True
            if end != len(data):
                fail("trailing bytes after IEND")
            break
        pos = end
    if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
        fail("expected a %dx%d image, got %sx%s"
             % (EXPECTED_WIDTH, EXPECTED_HEIGHT, width, height))
    if not saw_iend:
        fail("missing IEND chunk")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    data = read_png(source)
    check_png(data)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    try:
        with open(target, "wb") as handle:
            handle.write(data)
        with open(target, "rb") as handle:
            copied = handle.read()
    except OSError as exc:
        fail("cannot write %s: %s" % (target, exc))
    if hashlib.sha256(copied).digest() != hashlib.sha256(data).digest():
        fail("copy does not match the source")
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s (%d bytes, byte-identical to entry.png, sha256 %s)"
          % (target, len(data), digest[:12]))


if __name__ == "__main__":
    main()
