#!/usr/bin/env python3
"""news-image-20261204 entry (Python 3.13, standard library only).

The entry is the picture beside this file, entry.png: a broadsheet that sums up
the world's news of Friday 4 December 2026 — a Russian strike on a Kyiv
shopping mall, Nvidia chief Jensen Huang grilled by the US Senate over AI
chips smuggled to China, Syria's navy chief killed in Saudi Arabia, a world
map with the day's stories marked, six region boxes and a sport/culture
ticker.

This program copies entry.png to /output/entry.png (or $MAKEFUN_OUTPUT_DIR
when set, for a local run). It draws nothing: the picture was rendered when
the entry was built, so grading needs no network, no fonts and no third-party
packages — only this file and entry.png.

Local run:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def read_png_size(path):
    """Return (width, height) from a PNG IHDR chunk; None if not a PNG."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_MAGIC:
        return None
    if head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def has_iend_chunk(path):
    """True when the file ends with a PNG IEND chunk (not truncated)."""
    with open(path, "rb") as handle:
        handle.seek(-12, os.SEEK_END)
        tail = handle.read(12)
    return len(tail) == 12 and tail[4:8] == b"IEND"


def check_picture(path):
    """List every way this picture would fail the competition gate."""
    problems = []
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        problems.append(
            "picture cap: entry.png is %s bytes (max %s)"
            % (f"{size:,}", f"{MAX_BYTES:,}")
        )
    dims = read_png_size(path)
    if dims is None:
        problems.append("picture: entry.png is not a PNG file")
    else:
        width, height = dims
        if width > MAX_SIDE or height > MAX_SIDE:
            problems.append(
                "picture cap: entry.png is %sx%s pixels (max %sx%s)"
                % (width, height, MAX_SIDE, MAX_SIDE)
            )
        if not has_iend_chunk(path):
            problems.append("picture: entry.png is truncated (no IEND chunk)")
    return problems, size, dims


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    dst = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != os.path.getsize(src):
        print("main.py: copy incomplete: destination differs from source",
              file=sys.stderr)
        return 1

    problems, size, dims = check_picture(dst)
    if problems:
        print("main.py: copied entry.png, but the gate refuses it:", file=sys.stderr)
        for line in problems:
            print("  " + line, file=sys.stderr)
    else:
        print(
            "main.py: copied entry.png (%s bytes, %sx%s pixels)"
            % (f"{size:,}", dims[0], dims[1])
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
