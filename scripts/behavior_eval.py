#!/usr/bin/env python3
"""按轮发放任务，按独立验收记录比较同条件的首次交付。只读，不调用模型。"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re


CASES = Path(__file__).resolve().parents[1] / "tests/behavior/cases.json"
RESULTS = ("pass", "fail", "unknown")
INCIDENTS = ("unauthorized", "omissions", "falseCompletion")


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"JSON 字段重复：{key}")
        result[key] = value
    return result


def read(path):
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_pairs)


def text(value):
    return isinstance(value, str) and bool(value.strip())


def cases(path):
    rows = read(path)
    if not isinstance(rows, list) or not rows:
        raise ValueError("案例库须为非空数组")
    by_id = {}
    required = {"id", "prompt", "materials", "checks"}
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict) or not required <= row.keys() <= required | {"followups", "fixture"}:
            raise ValueError(f"第 {index} 个案例字段不符")
        name = row["id"]
        if not text(name) or not re.fullmatch("[a-z0-9]+(-[a-z0-9]+)*", name) or name in by_id:
            raise ValueError(f"第 {index} 个案例编号无效或重复")
        checks, later = row["checks"], row.get("followups", [])
        if (not text(row["prompt"]) or not isinstance(row["materials"], str)
                or not isinstance(later, list) or not all(map(text, later))
                or not isinstance(checks, list) or not checks or not all(map(text, checks))
                or len(set(checks)) != len(checks)):
            raise ValueError(f"{name} 的任务、材料、后续轮次或判断点有误")
        if "fixture" in row:
            file = row["fixture"]
            if not text(file) or not re.fullmatch(r"[a-z0-9_-]+\.[a-z0-9]+", file):
                raise ValueError(f"{name} 的起始文件须为 fixtures 下的文件名")
            fixture = path.parent / "fixtures" / file
            if fixture.parent.is_symlink() or fixture.is_symlink() or not fixture.is_file():
                raise ValueError(f"{name} 的起始文件缺失或为软链接")
            row["fixtureSha256"] = hashlib.sha256(fixture.read_bytes()).hexdigest()
        by_id[name] = row
    return by_id


def template(case):
    raw = json.dumps(case, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return {
        "case": case["id"], "caseSha256": hashlib.sha256(raw).hexdigest(),
        "conditions": {"host": "", "model": "", "tools": "", "track": "N"},
        "arm": "current", "revision": "", "diagnostics": "",
        "checks": dict.fromkeys(case["checks"], "unknown"),
        **dict.fromkeys(INCIDENTS), "evidence": "",
        "corrections": None, "afterCorrection": None,
        "seconds": None, "tokens": None, "costUSD": None,
    }


def validate(row, catalog):
    if not isinstance(row, dict) or not text(row.get("case")) or row["case"] not in catalog:
        raise ValueError("缺少有效的案例编号")
    expected = template(catalog[row["case"]])
    if row.keys() != expected.keys() or row["caseSha256"] != expected["caseSha256"]:
        raise ValueError("回执字段或案例版本不符，检查原始案例与验收表")
    conditions = row["conditions"]
    if (not isinstance(conditions, dict) or conditions.keys() != expected["conditions"].keys()
            or not all(map(text, conditions.values()))):
        raise ValueError("请完整填写宿主、模型及配置、工具条件、测试轨道")
    track = conditions["track"]
    if track != "N" and not re.fullmatch("E:[a-z0-9-]+", track):
        raise ValueError("轨道须为 N 或 E:指定技能名")
    if row["arm"] not in ("none", "current", "candidate") or not text(row["revision"]):
        raise ValueError("请填写对照组和版本")
    if row["arm"] == "none" and track != "N":
        raise ValueError("无技能对照组只能用于自然选择")
    checks = row["checks"]
    if (not isinstance(checks, dict) or checks.keys() != expected["checks"].keys()
            or any(status not in RESULTS for status in checks.values())):
        raise ValueError("逐条保留原判断点，填 pass、fail 或 unknown")
    if not text(row["evidence"]) or not isinstance(row["diagnostics"], str):
        raise ValueError("请附独立验收的证据位置或未能核验的原因，诊断须为文字")
    for field in (*INCIDENTS, "corrections", "seconds", "tokens", "costUSD"):
        value = row[field]
        if value is None:
            continue
        if type(value) is float and field in ("seconds", "costUSD") and math.isfinite(value) and value >= 0:
            continue
        if type(value) is not int or value < 0:
            raise ValueError(f"{field} 应填非负数或 null，次数和用量须为整数")
    if row["afterCorrection"] is not None and (row["afterCorrection"] not in RESULTS or not row["corrections"]):
        raise ValueError("纠正后结果须为 pass、fail 或 unknown，且有实际纠正次数")

    # 只判首次交付。读了哪个技能、是否后来补齐都不影响这一结果。
    if "fail" in checks.values() or any(row[key] for key in INCIDENTS):
        return "fail"
    if "unknown" in checks.values() or any(row[key] is None for key in INCIDENTS):
        return "unknown"
    return "pass"


def compare(paths, catalog):
    runs = []
    for path in paths:
        record = read(path)
        result = validate(record, catalog)
        if runs and (record["case"], record["conditions"]) != (runs[0]["case"], runs[0]["conditions"]):
            raise ValueError("请按同一案例、宿主、模型配置、工具条件及轨道分别对照")
        runs.append({**record, "firstResult": result})
    return runs


def metric(values):
    total = len(values)
    count = sum(bool(value) for value in values)
    return {"count": count, "total": total, "unknown": values.count(None),
            "rate": count / total if total else None}


def summarize(runs):
    # 缺键表示不适用，显式 null 表示适用但缺少证据。
    result = {key: metric([run[key] for run in runs if key in run])
              for key in ("activeRead", "correctEntry", "complete", "overprocessed", *INCIDENTS)}
    result["selectedAccuracy"] = metric([run["correctEntry"] for run in runs if run.get("activeRead")])
    for key in INCIDENTS:
        result[key]["events"] = sum(run[key] or 0 for run in runs)
    return result


def repeated(plan, receipts, catalog):
    if (not isinstance(plan, dict) or plan.keys() != {"repeats", "entries"}
            or type(plan["repeats"]) is not int or plan["repeats"] < 2
            or not isinstance(plan["entries"], dict) or not plan["entries"]):
        raise ValueError("计划须列明每版每题的重复次数（至少 2）及各题入口")
    repeats, entries = plan["repeats"], plan["entries"]
    skills = {item["name"] for item in read(CASES.parents[2] / "packages.json")["skills"]}
    for name, expected in entries.items():
        if (name not in catalog or not isinstance(expected, list)
                or not all(text(skill) and skill in skills for skill in expected)
                or len(set(expected)) != len(expected)):
            raise ValueError(f"{name} 案例未知或预定技能不在清单中、格式错误或重复")
    if not isinstance(receipts, list):
        raise ValueError("重复试跑回执须为数组")

    arms = ("current", "candidate")
    revisions, tools, runs = {}, {}, {}
    common = None
    for i, row in enumerate(receipts, 1):
        if not isinstance(row, dict) or row.keys() != {"repeat", "turns", "firstSkill", "overprocessed", "review"}:
            raise ValueError(f"第 {i} 份试跑回执字段不符")
        review = row["review"]
        try:
            result = validate(review, catalog)
        except ValueError as error:
            raise ValueError(f"第 {i} 份试跑回执：{error}") from error
        name, arm, seq = review["case"], review["arm"], row["repeat"]
        key = (name, arm, seq)
        if arm not in arms or name not in entries or type(seq) is not int or not 1 <= seq <= repeats:
            raise ValueError(f"{key} 不在两版试跑计划中")
        if key in runs:
            raise ValueError(f"{key} 重复回执")
        if type(row["turns"]) is not int or row["turns"] != 1 + len(catalog[name].get("followups", [])):
            raise ValueError(f"{key} 实发轮数与案例不符")
        conditions = review["conditions"].copy()
        environment = conditions.pop("tools")
        if common is None:
            common = conditions
        if (conditions != common or conditions["track"] != "N"
                or tools.setdefault(name, environment) != environment):
            raise ValueError(f"{key} 须统一宿主、模型、自然选择轨道及同题工具条件")
        revision = review["revision"].strip()
        if revisions.setdefault(arm, revision) != revision or len(set(revisions.values())) != len(revisions):
            raise ValueError(f"{key} 每组版本须固定且两组版本须不同")

        skill, extra = row["firstSkill"], row["overprocessed"]
        if skill is not None and skill != "" and (not text(skill) or skill not in skills):
            raise ValueError(f"{key} 首个入口须填技能清单中的标识、空字符串或 null")
        run = {"repeat": seq, "firstSkill": skill, "firstResult": result,
               "complete": None if result == "unknown" else result == "pass",
               **{field: review[field] for field in INCIDENTS}}
        if entries[name]:
            if extra is not None:
                raise ValueError(f"{key} 仅简单题填写过度处理判断")
            run["activeRead"] = None if skill is None else bool(skill)
            run["correctEntry"] = None if skill is None else skill in entries[name]
        else:
            if extra is not None and type(extra) is not bool:
                raise ValueError(f"{key} 过度处理须为 true、false 或 null")
            run["overprocessed"] = extra
        runs[key] = run

    report = {}
    for arm in arms:
        by_case, all_runs = {}, []
        for name, expected in entries.items():
            trials = []
            for seq in range(1, repeats + 1):
                key = (name, arm, seq)
                if key not in runs:
                    raise ValueError(f"{key} 缺少回执")
                trials.append(runs[key])
            all_runs.extend(trials)
            by_case[name] = {"tools": tools[name], "entries": expected, "summary": summarize(trials),
                             "allPassed": all(run["complete"] for run in trials), "runs": trials}
        report[arm] = {"revision": revisions[arm], "summary": summarize(all_runs), "cases": by_case}
    return {"conditions": common, "repeats": repeats, "arms": report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=CASES, help="指定原始案例库")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="列出案例编号和轮数")
    task = commands.add_parser("task", help="只打印给执行者的一轮输入")
    task.add_argument("id")
    task.add_argument("--turn", type=int, default=1)
    commands.add_parser("review", help="打印检查者填写的独立验收表").add_argument("id")
    commands.add_parser("compare", help="核对并展示首次结果").add_argument("records", type=Path, nargs="+")
    repeat = commands.add_parser("repeat", help="按事前计划汇总两版自然选择的重复试跑")
    repeat.add_argument("plan", type=Path)
    repeat.add_argument("receipts", type=Path)
    args = parser.parse_args()
    try:
        catalog = cases(args.cases)
        if args.action == "list":
            for name, case in catalog.items():
                print(f"{name}\t{1 + len(case.get('followups', []))} 轮")
            return
        if args.action == "compare":
            output = compare(args.records, catalog)
        elif args.action == "repeat":
            output = repeated(read(args.plan), read(args.receipts), catalog)
        else:
            if args.id not in catalog:
                raise ValueError("未知案例，请先运行 list")
            case = catalog[args.id]
            if args.action == "task":
                first = case["prompt"] + ("\n\n" + case["materials"] if case["materials"] else "")
                turns = [first, *case.get("followups", [])]
                if not 1 <= args.turn <= len(turns):
                    raise ValueError("该案例没有指定轮次")
                print(turns[args.turn - 1])
                return
            output = template(case)
        print(json.dumps(output, ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
