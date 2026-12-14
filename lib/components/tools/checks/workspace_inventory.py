#!/usr/bin/env python3
"""Count directory entries by kind. Never open file contents or follow links."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import stat
import sys


@contextmanager
def directory(name, parent=None):
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open(name, flags, dir_fd=parent)
    try:
        yield fd
    finally:
        os.close(fd)


def group_index(groups):
    """Map exact relative names to positions. No lookup on disk uses this input."""
    if not isinstance(groups, list) or any(not isinstance(items, list) for items in groups):
        raise ValueError("expected a JSON array of path arrays")
    index = {}
    for number, items in enumerate(groups):
        for item in items:
            if (not isinstance(item, str) or "\x00" in item
                    or any(part in ("", ".", "..") for part in item.split("/"))):
                raise ValueError("expected a non-empty relative path without dot components")
            if item in index:
                raise ValueError("a path occurs more than once")
            index[item] = number
    return index


def count_entries(root, recursive=False, groups=None):
    """Return counts only, without filenames or disk-space estimates."""
    if (os.scandir not in os.supports_fd or os.open not in os.supports_dir_fd
            or not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY")):
        raise ValueError("directory descriptors with no-follow semantics required")
    if not root or ".." in Path(root).parts:
        raise ValueError("use an explicit local root without parent traversal")
    result = dict(files=0, directories=0, links=0, other=0, zeroByteFiles=0,
                  skipped=0, recursive=recursive)

    remaining = None
    if groups is not None:
        remaining = group_index(groups)
        result.update(matchedByGroup=[0] * len(groups), unassigned=0)

    def visit(fd, prefix=""):
        try:
            with os.scandir(fd) as entries:
                for entry in entries:
                    try:
                        info = entry.stat(follow_symlinks=False)
                        # Only observed directory entries may drive recursion.
                        if remaining is not None:
                            relative = prefix + entry.name
                            group = remaining.pop(relative, None)
                            if group is None:
                                result["unassigned"] += 1
                            else:
                                result["matchedByGroup"][group] += 1
                        mode = info.st_mode
                        if stat.S_ISLNK(mode):
                            result["links"] += 1
                        elif stat.S_ISREG(mode):
                            result["files"] += 1
                            result["zeroByteFiles"] += int(info.st_size == 0)
                        elif stat.S_ISDIR(mode):
                            result["directories"] += 1
                            if recursive:
                                if info.st_dev != device:
                                    result["skipped"] += 1
                                    continue
                                with directory(entry.name, fd) as child:
                                    if not os.path.samestat(info, os.fstat(child)):
                                        result["skipped"] += 1
                                        continue
                                    visit(child, relative + "/" if remaining is not None else "")
                        else:
                            result["other"] += 1
                    except (OSError, RecursionError):
                        result["skipped"] += 1
        except OSError:
            result["skipped"] += 1

    # Walk the supplied root one component at a time, including parent directories.
    path = Path(root)
    fd = os.open(path.anchor or ".", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for name in path.parts[int(path.is_absolute()):]:
            child = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        device = os.fstat(fd).st_dev
        visit(fd)
    finally:
        os.close(fd)
    if remaining is not None:
        # On partial scans these paths are unconfirmed, not necessarily absent.
        result["missing"] = len(remaining)
    return result


def read_groups(stream):
    try:
        groups = json.load(stream)
    except (ValueError, RecursionError) as error:
        raise ValueError("invalid JSON input for groups") from error
    if groups is None:
        raise ValueError("expected groups, got null")
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="Authorized local directory. Use . within the directory.")
    parser.add_argument("--recursive", action="store_true", help="Include authorized same-device subdirectories")
    parser.add_argument("--groups-stdin", action="store_true",
                        help="Match all entries against a JSON array of relative-path arrays on stdin")
    args = parser.parse_args()
    try:
        groups = read_groups(sys.stdin) if args.groups_stdin else None
        report = count_entries(args.root, args.recursive, groups)
    except (ValueError, OSError) as error:
        print(json.dumps({"error": getattr(error, "strerror", None) or str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(report))
    return int(any(report.get(key) for key in ("skipped", "missing", "unassigned")))


if __name__ == "__main__":
    sys.exit(main())
