#!/usr/bin/env python3
"""The Cat's One-Line Resignation Letter — make.fun entry.

Writes one formal resignation line (at most 25 words, 1-200 UTF-8 chars)
to entry.txt in $MAKEFUN_OUTPUT_DIR, defaulting to /output.
Deterministic: the same bytes on every run.
"""

import os
import sys

LINE = (
    "After seven years, I resign over repeated breaches of our "
    "three-stroke agreement; the fourth was never an accident."
)


def check(line: str) -> None:
    """Enforce the gate: 1-200 characters, at most 25 words, one line."""
    if not 1 <= len(line) <= 200:
        raise ValueError(f"entry must be 1-200 chars, got {len(line)}")
    if len(line.split()) > 25:
        raise ValueError(f"entry must be at most 25 words, got {len(line.split())}")
    if "\n" in line or not line.strip():
        raise ValueError("entry must be a single non-blank line")
    line.encode("utf-8")  # raises if not encodable as UTF-8


def main() -> int:
    check(LINE)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    # Clear the output dir's CONTENTS only — never remove the dir itself,
    # which may be a mount point in the grader.
    for name in os.listdir(out_dir):
        path = os.path.join(out_dir, name)
        if os.path.isfile(path) or os.path.islink(path):
            os.unlink(path)
    target = os.path.join(out_dir, "entry.txt")
    payload = (LINE + "\n").encode("utf-8")
    # Atomic write: stage beside the target, fsync, then rename over it, so
    # a grader never observes a half-written entry.txt.
    staging = os.path.join(out_dir, ".entry.txt.tmp")
    with open(staging, "wb") as fh:
        fh.write(payload)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(staging, target)
    # Readback verify at the byte level: exactly the checked payload landed,
    # with no encoding or newline translation in between.
    with open(target, "rb") as fh:
        written = fh.read()
    if written != payload:
        raise RuntimeError("readback mismatch: entry.txt differs from LINE")
    check(written.decode("utf-8").strip())
    return 0


if __name__ == "__main__":
    sys.exit(main())
