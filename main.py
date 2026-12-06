#!/usr/bin/env python3
"""Moon Restaurant Review — entry generator.

Reads the one-sentence restaurant review from entry.txt next to this
script and writes it, byte for byte, to $MAKEFUN_OUTPUT_DIR/entry.txt.

Stdlib only. No network access, no arguments.
"""

import os
import sys

MAX_BYTES = 1024 * 1024          # 1 MiB ceiling on the entry file
MAX_CHARS = 240                  # competition limit: one sentence, 240 chars
SOURCE_NAME = "entry.txt"


def die(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    if not os.path.isfile(source):
        die(f"missing {SOURCE_NAME} next to main.py")

    size = os.path.getsize(source)
    if size == 0:
        die(f"{SOURCE_NAME} is empty")
    if size > MAX_BYTES:
        die(f"{SOURCE_NAME} is {size} bytes, over the {MAX_BYTES} byte limit")

    with open(source, "rb") as handle:
        raw = handle.read()

    if len(raw) != size:
        die("short read while loading the entry")

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        die(f"{SOURCE_NAME} is not valid UTF-8 text")

    if "\x00" in text:
        die(f"{SOURCE_NAME} contains a NUL byte, so it is not plain text")

    stripped = text.strip()
    if not stripped:
        die("entry is blank")
    if len(stripped) > MAX_CHARS:
        die(f"entry is {len(stripped)} characters, over the {MAX_CHARS} limit")
    if stripped.count(".") > 1 or not stripped.endswith("."):
        die("entry must be exactly one sentence")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        die("MAKEFUN_OUTPUT_DIR is not set")

    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, SOURCE_NAME)

    with open(target, "wb") as handle:
        handle.write(raw)

    with open(target, "rb") as handle:
        copied = handle.read()

    if copied != raw:
        die("copied entry does not match the source byte for byte")

    print(f"wrote {target} ({len(raw)} bytes, {len(stripped)} characters)")


if __name__ == "__main__":
    main()
