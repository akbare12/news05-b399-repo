#!/usr/bin/env python3
"""Copy the pre-rendered entry image into the grader output directory.

Standard library only: the grader image has nothing installed, so the
Pillow rendering happens at build time in gen.py and entry.png ships
in the repo.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print("missing entry.png next to main.py", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    print("wrote", dst, size, "bytes")
    if size == 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
