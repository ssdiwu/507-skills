#!/usr/bin/env python3
"""Check ordered text segments or explicit literal edits against a UTF-8 source. Read only."""
import argparse
import json
import os
from pathlib import Path
import stat
import sys


def first_difference(expected, actual):
    if expected == actual:
        return None
    return next((pos for pos, (a, b) in enumerate(zip(expected, actual), 1) if a != b),
                min(len(expected), len(actual)) + 1)


def compare(source, parts, count=None):
    if not source.strip() or not isinstance(parts, list) or not parts:
        raise ValueError
    if not all(isinstance(part, str) and part.strip() for part in parts):
        raise ValueError
    if count is not None and (type(count) is not int or count < 1):
        raise ValueError
    joined = "".join(parts)
    joined.encode("utf-8")  # Reject unpaired surrogate escapes accepted by json.loads.
    first = first_difference(source, joined)
    return {"match": first is None and count in (None, len(parts)),
            "expectedParts": count, "parts": len(parts),
            "sourceCharacters": len(source), "resultCharacters": len(joined),
            "firstDifference": first}


def compare_edits(source, edited, pairs):
    """Apply unique, non-overlapping substitutions to the original, never to intermediate text."""
    if not isinstance(pairs, list) or not pairs:
        raise ValueError
    replacements = []
    for pair in pairs:
        if (not isinstance(pair, list) or len(pair) != 2
                or not all(isinstance(text, str) and text.strip() for text in pair)):
            raise ValueError
        old, new = pair
        new.encode("utf-8")
        start = source.find(old)
        if start < 0 or old == new or source.find(old, start + 1) >= 0:
            raise ValueError
        replacements.append((start, start + len(old), new))

    parts = []
    cursor = 0
    for start, end, new in sorted(replacements):
        if start < cursor:
            raise ValueError
        parts.extend((source[cursor:start], new))
        cursor = end
    parts.append(source[cursor:])
    expected = "".join(parts)
    if expected == source:
        raise ValueError
    first = first_difference(expected, edited)
    return {"match": first is None, "edits": len(pairs), "sourceCharacters": len(source),
            "expectedCharacters": len(expected), "resultCharacters": len(edited),
            "firstDifference": first}


def read_source(path):
    # Avoid newline translation and blocking on a FIFO.
    if not stat.S_ISREG(path.stat().st_mode):
        raise ValueError
    with os.fdopen(os.open(path, os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) |
                           getattr(os, "O_BINARY", 0)), "rb") as source:
        if not stat.S_ISREG(os.fstat(source.fileno()).st_mode):
            raise ValueError
        return source.read().decode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="UTF-8 原文")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--count", type=int, help="约定交付的份数")
    mode.add_argument("--edited", type=Path, help="核验独立的 UTF-8 成品，标准输入为原文和新文的配对数组")
    args = parser.parse_args()
    try:
        source = read_source(args.source)
        parts = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        if args.edited is None:
            result = compare(source, parts, args.count)
        else:
            if args.source.samefile(args.edited):
                raise ValueError
            result = compare_edits(source, read_source(args.edited), parts)
    except (OSError, ValueError, RecursionError):
        error = ("expected separate UTF-8 files and unique non-overlapping literal edits"
                 if args.edited is not None else
                 "expected UTF-8 file, nonblank text array and optional positive count")
        print(json.dumps({"error": error}), file=sys.stderr)
        return 2
    print(json.dumps(result))
    return int(not result["match"])


if __name__ == "__main__":
    sys.exit(main())
