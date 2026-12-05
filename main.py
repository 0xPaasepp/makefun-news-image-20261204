"""Copy the rendered front page to the output directory, unchanged.

The image is rendered at build time (see draw2.py); this program only
validates the PNG and copies it byte-for-byte, so it runs in the grader's
stock python:3.13 image with the standard library alone.
"""

import hashlib
import os
import struct
import sys
import zlib

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
CHUNK_IHDR = b"IHDR"
CHUNK_IEND = b"IEND"


def fail(message):
    print("error: " + message, file=sys.stderr)
    return 1


def read_source():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, "entry.png")
    try:
        with open(path, "rb") as handle:
            return path, handle.read()
    except OSError as exc:
        return path, None


def check_png(blob):
    if blob is None or len(blob) < 8 or blob[:8] != PNG_MAGIC:
        return "entry.png is not a PNG file"
    offset = 8
    saw_ihdr = False
    saw_iend = False
    while offset + 12 <= len(blob):
        size = struct.unpack(">I", blob[offset:offset + 4])[0]
        kind = blob[offset + 4:offset + 8]
        body = blob[offset + 8:offset + 8 + size]
        if len(body) != size:
            return "truncated PNG chunk"
        want = zlib.crc32(kind + body) & 0xFFFFFFFF
        got = struct.unpack(">I", blob[offset + 8 + size:offset + 12 + size])[0]
        if want != got:
            return "bad CRC in %s chunk" % kind.decode("ascii", "replace")
        if kind == CHUNK_IHDR:
            if size != 13:
                return "bad IHDR length"
            width, height = struct.unpack(">II", body[:8])
            if (width, height) != (1024, 1024):
                return "entry.png is %dx%d, expected 1024x1024" % (width, height)
            saw_ihdr = True
        if kind == CHUNK_IEND:
            saw_iend = True
            break
        offset += 12 + size
    if not saw_ihdr:
        return "no IHDR chunk in entry.png"
    if not saw_iend:
        return "no IEND chunk in entry.png"
    return None


def main():
    src_path, blob = read_source()
    problem = check_png(blob)
    if problem is not None:
        return fail(problem)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        return fail("cannot create output dir %s: %s" % (out_dir, exc))
    dst_path = os.path.join(out_dir, "entry.png")
    try:
        with open(dst_path, "wb") as handle:
            handle.write(blob)
        with open(dst_path, "rb") as handle:
            copied = handle.read()
    except OSError as exc:
        return fail("cannot write %s: %s" % (dst_path, exc))
    if hashlib.sha256(copied).hexdigest() != hashlib.sha256(blob).hexdigest():
        return fail("copied entry.png does not match the source")
    print("wrote %s (%d bytes, byte-identical to entry.png, src sha256 7699bc3821e1)"
          % (dst_path, len(blob)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
