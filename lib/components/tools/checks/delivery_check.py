#!/usr/bin/env python3
"""Check due deliveries declared in one fenced delivery-json record (read-only)."""
import argparse
import hashlib
from contextlib import ExitStack
import json
import os
from pathlib import PureWindowsPath
import re
import stat
import sys


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key!r}")
        result[key] = value
    return result


def relative_parts(path):
    if (not isinstance(path, str) or not path.strip() or "\0" in path or "\\" in path
            or PureWindowsPath(path).drive or path.startswith("/") or ".." in path.split("/")):
        raise ValueError(f"expected task-relative file path: {path!r}")
    parts = [part for part in path.split("/") if part not in ("", ".")]
    if not parts or path.endswith(("/", "/.")):
        raise ValueError(f"expected file path: {path!r}")
    return parts


def read_artifact(root_fd, path, *, size_only=False, hash_only=False, absence=False, raw=False):
    parts = relative_parts(path)
    with ExitStack() as opened:
        directory = root_fd
        try:
            for index, part in enumerate(parts):
                mode = os.stat(part, dir_fd=directory, follow_symlinks=False).st_mode
                if absence and index == len(parts) - 1:
                    # A directory, a dangling link, a FIFO and a zero-byte file all remain.
                    return False
                if stat.S_ISLNK(mode):
                    raise ValueError(f"symlink in path: {path!r}")
                if index < len(parts) - 1:
                    if not stat.S_ISDIR(mode):
                        if absence:
                            raise ValueError(f"expected directory in path: {path!r}")
                        return None
                    directory = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
                    opened.callback(os.close, directory)
                else:
                    if not stat.S_ISREG(mode):
                        if stat.S_ISDIR(mode):
                            return None
                        raise ValueError(f"expected regular file: {path!r}")
                    handle = os.open(part, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
                    stream = opened.enter_context(os.fdopen(handle, "rb"))
                    info = os.fstat(handle)
                    if not stat.S_ISREG(info.st_mode):
                        raise ValueError(f"expected regular file: {path!r}")
                    identity = (info.st_dev, info.st_ino)
                    if size_only:
                        return identity, info.st_size
                    if hash_only:
                        digest = hashlib.sha256()
                        size = 0
                        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                            size += len(chunk)
                            digest.update(chunk)
                        return identity, (size, digest.hexdigest())
                    data = stream.read()
                    return identity, data if raw else data.decode("utf-8-sig")
        except FileNotFoundError:
            return True if absence else None


def markdown_lines(text):
    """Yield top-level lines and complete fenced blocks, excluding raw block content."""
    fence = info = raw_end = None
    body = []
    lines = text.split("\n")
    for number, line in enumerate(lines):
        line = line.removesuffix("\r")
        if number == 0 and line == "---" and any(end.rstrip() in ("---", "...") for end in lines[1:]):
            raw_end = re.compile(r"^(?:---|\.\.\.)[ \t]*$")
            continue
        if fence:
            if re.fullmatch(r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}[ \t]*", line):
                yield "block", info, "\n".join(body), start, number + 1
                fence = None
                body.clear()
            else:
                body.append(line)
            continue
        if raw_end:
            if raw_end.search(line):
                raw_end = None
            continue
        if re.match(r" {0,3}<!--", line):
            if "-->" not in line:
                raw_end = re.compile("-->")
            continue
        raw = re.match(r" {0,3}<(pre|script|style|textarea)(?:[ \t>]|$)", line, re.I)
        if raw:
            end = re.compile(r"</" + raw[1] + r">", re.I)
            if not end.search(line):
                raw_end = end
            continue
        if (re.match(r" {0,3}</?(?:address|article|aside|base|basefont|blockquote|body|caption|center|col|"
                     r"colgroup|dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|"
                     r"frame|frameset|h[1-6]|head|header|hr|html|iframe|legend|li|link|main|menu|"
                     r"menuitem|nav|noframes|ol|optgroup|option|p|param|search|section|summary|table|"
                     r"tbody|td|tfoot|th|thead|title|tr|track|ul)(?=[ \t/>]|$)", line, re.I)
                or re.fullmatch(r" {0,3}</?[A-Za-z][\w-]*(?:[ \t]+[^<>]*)?/?>[ \t]*", line)):
            raw_end = re.compile(r"^[ \t]*$")
            continue
        marker = re.fullmatch(r" {0,3}(`{3,}|~{3,})(.*)", line)
        if marker and (marker[1][0] != "`" or "`" not in marker[2]):
            fence, info = marker[1], marker[2].strip()
            if line.startswith(" ") and info == "delivery-json":
                info = ""
            start = number
            continue
        yield "line", "", line, number, number + 1
    if fence:
        yield "unclosed", info, "", start, len(lines)


def record_data(text):
    blocks = []
    for kind, info, body, start, end in markdown_lines(text):
        if info == "delivery-json":
            if kind == "unclosed":
                raise ValueError("unclosed delivery-json block")
            blocks.append((body, start, end))
    if len(blocks) != 1:
        raise ValueError("expected exactly one fenced delivery-json block")
    body, start, end = blocks[0]
    lines = text.split("\n")
    return json.loads(body, object_pairs_hook=unique_keys), ("\n".join(lines[:start]), "\n".join(lines[end:]))


def fields(obj, required, optional=()):
    if not isinstance(obj, dict) or not set(required) <= obj.keys() <= set(required) | set(optional):
        raise ValueError(f"expected fields {required}, optional {optional}")


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def validate(record):
    fields(record, ("schema", "decisions", "items"))
    if type(record["schema"]) is not int or record["schema"] != 1:
        raise ValueError("expected schema 1")
    decisions = record["decisions"]
    if not isinstance(decisions, dict) or any(not nonblank(key) or type(flag) is not bool for key, flag in decisions.items()):
        raise ValueError("decisions must map nonempty keys to booleans")
    if not isinstance(record["items"], list) or not record["items"]:
        raise ValueError("expected nonempty items array")
    identities = set()
    for item in record["items"]:
        fields(item, ("id", "title", "scope", "checks"), ("when", "after"))
        if not nonblank(item["id"]) or item["id"] in identities or not nonblank(item["title"]):
            raise ValueError("expected unique item id and nonempty title")
        if "after" in item:
            after = item["after"]
            if (not isinstance(after, list) or not after
                    or any(not nonblank(k) or k not in identities for k in after)
                    or len(after) != len(set(after))):
                raise ValueError("after must reference distinct earlier items")
        identities.add(item["id"])
        if item["scope"] not in ("authorized", "deferred", "cancelled", "needs_decision"):
            raise ValueError("invalid scope")
        if "when" in item and (not nonblank(item["when"]) or item["when"] not in decisions):
            raise ValueError("when must reference a declared decision")
        if not isinstance(item["checks"], list) or (item["scope"] == "authorized" and not item["checks"]):
            raise ValueError("expected checks array with evidence for authorized items")
        for check in item["checks"]:
            kind = check.get("type") if isinstance(check, dict) else None
            if kind == "heading":
                fields(check, ("type", "path", "level", "equals"))
                if type(check["level"]) is not int or not 1 <= check["level"] <= 6 or not nonblank(check["equals"]):
                    raise ValueError("heading needs level 1..6 and nonempty equals")
            elif kind in ("text_contains", "text_absent"):
                fields(check, ("type", "path", "value"))
                if not nonblank(check["value"]):
                    raise ValueError(f"{kind} needs a nonempty value")
            elif kind in ("file_sha256", "file_changed"):
                fields(check, ("type", "path", "sha256"))
                if not isinstance(check["sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", check["sha256"]):
                    raise ValueError(f"{kind} needs a lowercase SHA-256 digest")
            elif kind in ("nonempty_file", "path_absent", "file_created"):
                if kind == "file_created" and "after" not in item:
                    raise ValueError("file_created requires a staged item")
                fields(check, ("type", "path"))
            else:
                raise ValueError(f"unknown check type: {kind!r}")
            relative_parts(check["path"])
        if "after" in item:
            paths = {tuple(relative_parts(c["path"])) for c in item["checks"]}
            guards = [tuple(relative_parts(c["path"])) for c in item["checks"]
                      if c["type"] in ("file_changed", "file_created")]
            if not guards or len(guards) != len(paths) or set(guards) != paths:
                raise ValueError("each staged output needs exactly one baseline guard")
            if any(c["type"] in ("path_absent", "file_sha256") for c in item["checks"]):
                raise ValueError("check protected or absent paths in a separate item")


def matches(root_fd, check, record_id, record_regions, versions=None):
    kind, path = check["type"], check["path"]
    if kind == "path_absent":
        return read_artifact(root_fd, path, absence=True)

    length_only = kind in ("nonempty_file", "file_created")
    hash_only = kind in ("file_sha256", "file_changed") or (length_only and versions is not None)
    artifact = read_artifact(root_fd, path, size_only=length_only and not hash_only,
                             hash_only=hash_only, raw=True)
    if artifact is None:
        return False
    identity, content = artifact
    if versions is not None:
        digest = content[1] if hash_only else hashlib.sha256(content).hexdigest()
        key = tuple(relative_parts(path))
        if versions.setdefault(key, digest) != digest:
            raise ValueError(f"file changed during checks: {path!r}")
    if length_only:
        size = content[0] if hash_only else content
        return identity != record_id and size > 0
    if hash_only:
        if identity == record_id:
            return False
        size, digest = content
        if kind == "file_changed":
            return size > 0 and digest != check["sha256"]
        return digest == check["sha256"]
    content = content.decode("utf-8-sig")
    if kind in ("text_contains", "text_absent"):
        regions = record_regions if identity == record_id else (content,)
        found = any(check["value"] in region for region in regions)
        if kind == "text_absent":
            return not found and any(nonblank(region) for region in regions)
        return found
    for kind, _, line, _, _ in markdown_lines(content):
        if kind == "line":
            match = re.fullmatch(r" {0,3}(#{1,6})[ \t]+(.*)", line)
            if match and len(match[1]) == check["level"]:
                title = re.sub(r"[ \t]+#+[ \t]*$", "", match[2]).strip()
                if title == check["equals"]:
                    return True
    return False


def at_baseline(root_fd, item, record_id):
    """Observe the downstream paths before returning a checkpoint."""
    for check in item["checks"]:
        if check["type"] == "file_created":
            if not read_artifact(root_fd, check["path"], absence=True):
                return False
        elif check["type"] == "file_changed":
            file = read_artifact(root_fd, check["path"], hash_only=True)
            if file is None or file[0] == record_id or file[1][1] != check["sha256"]:
                return False
    return True


def fingerprint(*parts):
    data = json.dumps(parts, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(data).hexdigest()


def evaluate(root_fd, path, prepare=None, receipts=(), *, expected_contract=None, brief=False):
    """Bind a staged delivery to its observed prerequisites, never to an mtime."""
    artifact = read_artifact(root_fd, path)
    if artifact is None:
        raise ValueError("missing progress record")
    record_id, text = artifact
    record, record_regions = record_data(text)
    validate(record)
    if any(not re.fullmatch("[0-9a-f]{64}", value) for value in receipts):
        raise ValueError("expected a SHA-256 checkpoint")
    # Bind the whole agreement independently of the per-stage receipts.
    extra = {}
    if brief or expected_contract is not None:
        contract = fingerprint("contract-v1", relative_parts(path), record)
        if brief:
            extra["contract"] = contract
        if expected_contract is not None:
            if not re.fullmatch("[0-9a-f]{64}", expected_contract):
                raise ValueError("expected a lowercase contract fingerprint")
            if contract != expected_contract:
                return {"schema": 1, "status": "blocked", "reason": "contract_changed",
                        "hint": "检查约定已变。保留改前参照，核对变化与授权，不能据此放行。"}
    items = record["items"]
    by_id = {item["id"]: item for item in items}
    if prepare is not None:
        if prepare not in by_id or "after" not in by_id[prepare]:
            raise ValueError("prepare requires the id of a staged item")
        # Scope preparation to this target and its transitive prerequisites.
        needed = {prepare}
        for item in reversed(items):
            if item["id"] in needed:
                needed.update(item.get("after", []))
        items = [item for item in items if item["id"] in needed]

    sources = {key for item in items for key in item.get("after", [])}
    task = os.fstat(root_fd)
    location = (task.st_dev, task.st_ino, relative_parts(path))
    unused = set(receipts)
    proofs = {}
    results = []
    for item in items:
        key, status = item["id"], item["scope"]
        result = {"id": key, "title": item["title"], "checks": []}
        if status == "authorized" and "when" in item and not record["decisions"][item["when"]]:
            status = "waiting"
        after = item.get("after", [])
        if status == "authorized" and after:
            missing = [dep for dep in after if dep not in proofs]
            if missing:
                status = "blocked"
                result["prerequisites"] = missing
            else:
                token = fingerprint("delivery-v1", location, item, [proofs[k] for k in after])
                if key == prepare:
                    if at_baseline(root_fd, item, record_id):
                        return {"schema": 1, "id": key, "status": "ready", "receipt": token,
                                **extra}
                    status = "blocked"
                    result["reason"] = "output_not_at_baseline"
                elif token not in receipts:
                    status = "blocked"
                    result["reason"] = "checkpoint_missing_or_stale"
                else:
                    unused.discard(token)
        if key == prepare:
            return {"schema": 1, **(brief_item(result) if brief else result), "status": status, **extra}
        if status == "authorized":
            versions = {} if key in sources else None
            for check in item["checks"]:
                passed = matches(root_fd, check, record_id, record_regions, versions)
                result["checks"].append({**check, "status": "satisfied" if passed else "missing"})
            status = "missing" if any(c["status"] == "missing" for c in result["checks"]) else "satisfied"
            if status == "satisfied" and versions is not None:
                proofs[key] = fingerprint(item, sorted(versions.items()), [proofs[k] for k in after])
        results.append({**result, "status": status})
    response = {"schema": 1, "items": results}
    if unused:
        # Removing an item or its dependency must not silently invalidate a supplied receipt.
        response["unmatchedReceipts"] = len(unused)
    if brief:
        response.update(extra)
        response["items"] = [brief_item(i) for i in results]
    return response


def brief_item(item):
    """Report where to look, without reproducing the underlying text or hash."""
    row = {key: value for key, value in item.items() if key not in ("checks", "title")}
    if item.get("status") != "missing":
        return row
    hints = {
        "text_absent": "核对正文是否仍有原约定排除的文字，或缺少有效正文。",
        "text_contains": "核对交件是否缺少约定内容。",
        "file_changed": "核对交件是否仍与改前相同、为空或缺失。",
        "file_sha256": "文件缺失或与约定版本不符。先核路径、参照版本与授权。",
        "path_absent": "目标仍存在。先确认归属与处理权限。",
        "file_created": "核对本次应新建的交件是否存在且非空。",
        "nonempty_file": "核对文件是否存在且非空。",
        "heading": "核对标题和层级。",
    }
    row["issues"] = [{"index": n, "path": check["path"], "type": check["type"],
                      "hint": hints[check["type"]]}
                     for n, check in enumerate(item["checks"], 1) if check["status"] == "missing"]
    return row


def run(root_fd, path):
    return evaluate(root_fd, path)["items"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--task-root", required=True)
    parser.add_argument("--record", required=True)
    parser.add_argument("--prepare", metavar="ITEM", help="Check prerequisites and observe untouched outputs")
    parser.add_argument("--receipt", action="append", default=[], help="Checkpoint from an earlier --prepare")
    parser.add_argument("--brief", action="store_true", help="Show item states and actionable gaps")
    parser.add_argument("--expect-contract", metavar="HASH", help="Compare to a separately retained contract")
    args = parser.parse_args()
    try:
        root_fd = os.open(args.task_root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            result = evaluate(root_fd, args.record, args.prepare, args.receipt,
                              expected_contract=args.expect_contract, brief=args.brief)
        finally:
            os.close(root_fd)
    except (ValueError, OSError, RecursionError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2
    rendered = json.dumps(result, ensure_ascii=not args.brief)
    if args.brief:
        try:
            rendered.encode(sys.stdout.encoding or "ascii")
        except UnicodeEncodeError:
            # Use JSON escapes even for non-BMP identifiers on an ASCII terminal.
            rendered = json.dumps(result, ensure_ascii=True)
    print(rendered)
    if result.get("reason") == "contract_changed":
        return 1
    if args.prepare is not None:
        return int(result["status"] != "ready")
    return int("unmatchedReceipts" in result or any(
        item["status"] in ("blocked", "missing") for item in result["items"]))


if __name__ == "__main__":
    sys.exit(main())
