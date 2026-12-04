#!/usr/bin/env python3
"""Deliver the entry image for the news-image-20261204 bounty.

The image file entry.png sits in the same folder as this script.  This
program copies it, untouched, into the output folder the grader
expects -- first proving the file really is the 1024x1024 PNG it claims
to be, then proving the copy came out byte-for-byte identical.

Nothing outside the Python standard library is used.
"""

import hashlib
import os
import struct
import sys
import zlib

# The eight bytes every PNG file starts with.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# The size the entry image is supposed to have.
IMAGE_WIDTH = 1024
IMAGE_HEIGHT = 1024

# Smallest possible well-formed PNG: 8-byte signature, a 25-byte IHDR
# chunk, and a 12-byte IEND chunk. Anything shorter cannot be valid.
MIN_PNG_BYTES = 8 + 25 + 12


def die(message):
    """Print a failure to stderr and stop with a non-zero status."""
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def output_folder():
    """Work out where the copy belongs, making the folder if needed."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not chosen.strip():
        chosen = "/output"
    os.makedirs(chosen, exist_ok=True)
    return chosen


def check_png(data):
    """Reject anything that is not our 1024x1024 PNG, before we copy it."""
    if len(data) < MIN_PNG_BYTES:
        die("entry.png is too short to be a valid PNG "
            "(%d bytes, need at least %d)" % (len(data), MIN_PNG_BYTES))
    if data[:8] != PNG_MAGIC:
        die("entry.png does not start with the PNG signature")
    length, kind = struct.unpack(">I4s", data[8:16])
    if kind != b"IHDR" or length != 13:
        die("entry.png has no proper IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if width != IMAGE_WIDTH or height != IMAGE_HEIGHT:
        die("entry.png is %dx%d, expected %dx%d"
            % (width, height, IMAGE_WIDTH, IMAGE_HEIGHT))
    tail = data[-12:]
    tail_length, tail_kind, tail_crc = struct.unpack(">I4sI", tail)
    if tail_length != 0 or tail_kind != b"IEND":
        die("entry.png does not end with an IEND chunk")
    expected_crc = zlib.crc32(b"IEND") & 0xFFFFFFFF
    if tail_crc != expected_crc:
        die("entry.png has a corrupt IEND chunk (bad CRC)")


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source_path = os.path.join(here, "entry.png")
    try:
        with open(source_path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        die("cannot read entry.png: " + str(exc))

    check_png(data)

    folder = output_folder()
    target_path = os.path.join(folder, "entry.png")
    try:
        with open(target_path, "wb") as handle:
            handle.write(data)
    except OSError as exc:
        die("cannot write " + target_path + ": " + str(exc))

    # Prove the copy is complete: same size, same SHA-256.
    try:
        with open(target_path, "rb") as handle:
            copied = handle.read()
    except OSError as exc:
        die("cannot read back " + target_path + ": " + str(exc))
    if len(copied) != len(data):
        die("copy is incomplete: %d bytes written, %d expected"
            % (len(copied), len(data)))
    if hashlib.sha256(copied).hexdigest() != hashlib.sha256(data).hexdigest():
        die("copy failed verification: SHA-256 mismatch")

    print("wrote %s (%d bytes)" % (target_path, len(data)))


if __name__ == "__main__":
    main()
