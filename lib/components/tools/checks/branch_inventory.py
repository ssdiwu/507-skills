"""Read-only local branch facts. Never decides ownership, authorizes deletion or follows remotes."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys


def git(root, *args, allowed=(0,)):
    # Ignore inherited repository selectors, replacement history and network lookups.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_NO_REPLACE_OBJECTS="1", GIT_NO_LAZY_FETCH="1", GIT_OPTIONAL_LOCKS="0",
               GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="", GIT_CEILING_DIRECTORIES=str(root.parent))
    proc = subprocess.run(
        ["git", "-c", "core.fsmonitor=false", "-c", "core.hooksPath=" + os.devnull,
         "-c", "maintenance.auto=false", "-c", "gc.auto=0", *args],
        cwd=root, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=20,
    )
    if proc.returncode not in allowed:
        raise ValueError(f"无法核实 git {args[0]}，保留相关对象")
    return proc.returncode, proc.stdout


def read_heads(root, names):
    result = {}
    for name in names:
        if not name or name.startswith(("-", "refs/")) or name == "HEAD":
            raise ValueError("请指定本地短分支名，不接受表达式或完整引用")
        ref = "refs/heads/" + name
        git(root, "check-ref-format", ref)
        code, _ = git(root, "symbolic-ref", "--quiet", ref, allowed=(0, 1))
        if not code:
            raise ValueError("符号引用不能当成独立分支")
        # Some case-insensitive filesystems resolve a different spelling of the same loose ref.
        rows = git(root, "for-each-ref", "--format=%(refname)%00%(objectname)", ref)[1]
        exact = [row.partition(b"\0")[2] for row in rows.split(b"\n")
                 if row.partition(b"\0")[0] == os.fsencode(ref)]
        if len(exact) != 1:
            raise ValueError("找不到名称完全一致的本地分支")
        oid = exact[0].decode("ascii")
        if git(root, "cat-file", "-t", oid)[1].strip() != b"commit":
            raise ValueError("分支未指向提交")
        result[name] = oid
    return result


def worktrees(root):
    raw = git(root, "worktree", "list", "--porcelain", "-z")[1]
    if not raw.endswith(b"\0\0"):
        raise ValueError("工作树登记不完整")
    attached = {}
    for block in raw[:-2].split(b"\0\0"):
        fields = dict(field.partition(b" ")[::2] for field in block.split(b"\0"))
        if b"worktree" not in fields:
            raise ValueError("无法识别工作树")
        ref = fields.get(b"branch")
        if ref and ref.startswith(b"refs/heads/"):
            name = os.fsdecode(ref[len(b"refs/heads/"):])
            attached.setdefault(name, []).append({
                "path": os.fsdecode(fields[b"worktree"]),
                "locked": b"locked" in fields, "prunable": b"prunable" in fields,
            })
    return attached


def status(root):
    # Optional and limited to the caller's checkout. Never run a configured clean filter.
    code, _ = git(root, "config", "--get-regexp", r"^filter\..*\.(clean|process)$", allowed=(0, 1))
    if code == 0:
        return {"changes": None, "reason": "存在外部过滤器，未扫描工作区"}
    out = git(root, "status", "--porcelain=v1", "-z", "--untracked-files=normal",
              "--ignore-submodules=all")[1]
    return {"changes": bool(out), "scope": "仅当前工作树，含未跟踪项，不含忽略项及子模块"}


def inspect(root: Path, target: str, candidates: list[str], include_status=False):
    root = root.resolve(strict=True)
    if not (root / ".git").exists() or os.fsdecode(
        git(root, "rev-parse", "--show-toplevel")[1].removesuffix(b"\n")
    ) != str(root):
        raise ValueError("请在获准核对的工作树根目录运行")
    names = [target, *candidates]
    if len(set(names)) != len(names) or not candidates:
        raise ValueError("目标与待查分支必须不同且不能重复")
    refs = read_heads(root, names)
    trees = worktrees(root)
    shallow = git(root, "rev-parse", "--is-shallow-repository")[1].strip()
    if shallow not in (b"true", b"false"):
        raise ValueError("仓库历史状态不明")
    rows = []
    for name in candidates:
        code, _ = git(root, "merge-base", "--is-ancestor", refs[name], refs[target], allowed=(0, 1))
        contained = True if code == 0 else (None if shallow == b"true" else False)
        uses = trees.get(name, [])
        if uses:
            decision = "已登记工作树，保留并核实占用和修改"
        elif contained is None:
            decision = "历史不完整，保留并补证"
        elif not contained:
            decision = "保留，独有成果先归档并验证可恢复"
        else:
            decision = "已包含，仍需核对归属、实际用途和授权"
        rows.append(dict(branch=name, tip=refs[name], contained=contained,
                         worktrees=uses, observation=decision))
    result = {"target": target, "targetTip": refs[target], "candidates": rows,
              "scope": "只读本地快照，不证明归属、恢复或删除许可"}
    if include_status:
        result["currentWorktree"] = {"path": str(root), **status(root)}
    if (refs != read_heads(root, names) or trees != worktrees(root)
            or git(root, "rev-parse", "--is-shallow-repository")[1].strip() != shallow):
        raise ValueError("核对期间分支或工作树已变化，保留并重查")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True)
    parser.add_argument("--candidate", required=True, action="append")
    parser.add_argument("--status", action="store_true", help="仅可信的当前工作树，附加查看改动状态")
    options = parser.parse_args()
    try:
        result = inspect(Path.cwd(), options.target, options.candidate, options.status)
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"error": str(exc), "verified": False}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
