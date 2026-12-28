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


def initial_files(folder, file):
    """Load text samples as data. Never stage or execute them in this process."""
    if not text(file) or not re.fullmatch(r"[a-z0-9_-]+\.[a-z0-9]+", file):
        raise ValueError("起始材料须为 fixtures 下的文件名")
    src = folder / "fixtures" / file
    if src.parent.is_symlink() or src.is_symlink() or not src.is_file():
        raise ValueError(f"起始文件缺失或为软链接：{file}")
    raw = src.read_bytes()
    return raw, hashlib.sha256(raw).hexdigest()


def workspace(raw):
    return text_files(json.loads(raw, object_pairs_hook=unique_pairs))


def text_files(files, *, allow_empty=False):
    if not isinstance(files, dict) or (not allow_empty and not files):
        raise ValueError("项目样例须为非空文件名与内容对照表")
    seen = set()
    for name, content in files.items():
        if (not re.fullmatch(r"[a-zA-Z0-9一-鿿_-]+(?:\.[a-zA-Z0-9_-]+)*", name)
                or name.casefold() in seen or not isinstance(content, str)):
            raise ValueError(f"样例文件名冲突、含路径或内容不是文字：{name!r}")
        content.encode("utf-8")  # JSON may contain unpaired surrogate escapes.
        seen.add(name.casefold())
    return files


def outline_lines(value):
    """Compare flush-left outlines, including list breaks and nesting."""
    result = []
    marker = None
    # Markdown uses CR, LF or CRLF. Other Unicode separators remain in the text.
    for line in re.split(r"\r\n?|\n", value):
        line = line.rstrip(" \t")
        if not line:
            continue
        item = re.fullmatch(r"([-*+])([ \t]+)([^ \t].*)", line)
        # The marker occupies column one. More than four columns of padding
        # puts the contents in an indented code block.
        if item and len((item[1] + item[2]).expandtabs(4)) <= 5:
            # A marker change starts a new list, even without a blank line.
            result.append(("item" if item[1] == marker else "first", item[3]))
            marker = item[1]
        else:
            result.append(("line", line))
            marker = None
    return result


def validate_effects(rules, initial):
    required = {"writes", "readBack", "exact"}
    optional = {"contains", "recordAfterRead", "createOnly", "readEach",
                "readInputs", "noRead", "beforeWrite", "outline"}
    if not isinstance(rules, dict) or not required <= set(rules) <= required | optional:
        raise ValueError("effects 需要 writes、readBack 和 exact")
    names = set(initial)
    if "createOnly" in rules:
        if initial or rules["createOnly"] is not True:
            raise ValueError("createOnly 仅用于从空目录新建指定文件")
        outputs = rules["writes"]
        if not isinstance(outputs, list) or not outputs or not all(map(text, outputs)):
            raise ValueError("createOnly 需要非空文件名清单")
        names = set(text_files(dict.fromkeys(outputs, "")))
    elif not initial:
        raise ValueError("读写条件需要一组样例原件，空目录须声明 createOnly")
    for field in ("writes", "readBack"):
        paths = rules[field]
        if (not isinstance(paths, list) or not all(text(p) and p in names for p in paths)
                or len(paths) != len(set(paths))):
            raise ValueError(f"{field} 只能列出不重复的样例文件")
    writes, chain = rules["writes"], rules["readBack"]
    per_file = rules.get("readEach", [])
    if (not isinstance(per_file, list) or not all(text(p) and p in writes for p in per_file)
            or len(set(per_file)) != len(per_file)):
        raise ValueError("readEach 只能列出不重复的可写文件")
    if "readInputs" in rules:
        inputs = rules["readInputs"]
        if (not isinstance(inputs, list) or not inputs
                or not all(text(p) and p in initial and p not in writes for p in inputs)
                or len(set(inputs)) != len(inputs)):
            raise ValueError("readInputs 只能列出不重复的只读原件")
    if "beforeWrite" in rules:
        basis = rules["beforeWrite"]
        if (not writes or not isinstance(basis, list) or not basis
                or not all(text(p) and p in initial for p in basis)
                or len(set(basis)) != len(basis)):
            raise ValueError("beforeWrite 只列需要在首次写入前读到的原件，不重复")
    if "noRead" in rules and (rules["noRead"] is not True or chain or per_file
                              or "readInputs" in rules or "beforeWrite" in rules):
        raise ValueError("noRead 只能为 true，不能与读回要求并用")
    if chain and chain[0] not in writes:
        raise ValueError("写后读回路径必须起于可写原件")
    if "recordAfterRead" in rules:
        record = rules["recordAfterRead"]
        if not chain or not text(record) or record not in writes or record in chain:
            raise ValueError("recordAfterRead 必须是非空读回序列之外的可写记录")
    exact = text_files(rules["exact"], allow_empty=True)
    if rules.get("createOnly") and not all(map(text, exact.values())):
        raise ValueError("createOnly 下的 exact 不能指定空白文件")
    if not exact.keys() <= set(writes):
        raise ValueError("只有可写原件能另定期望正文")
    fragments = rules.get("contains", {})
    if (not isinstance(fragments, dict) or not fragments.keys() <= set(writes)
            or any(not isinstance(parts, list) or not parts or not all(map(text, parts))
                   or len(set(parts)) != len(parts) for parts in fragments.values())):
        raise ValueError("contains 需要按可写原件列出不重复的非空文字片段")
    if any(path in exact and part not in exact[path]
           for path, parts in fragments.items() for part in parts):
        raise ValueError("必须出现的片段与期望正文冲突")
    if "outline" in rules:
        outlines = text_files(rules["outline"])
        if not outlines.keys() <= set(writes) or not all(map(text, outlines.values())):
            raise ValueError("outline 只接受可写文件的非空有序提纲")
        if outlines.keys() & (exact.keys() | fragments.keys()):
            raise ValueError("同一份提纲不能同时指定 exact 或 contains")


def observe(case, initial, receipt):
    """Compare files and witnessed operations. A clean final diff cannot prove zero writes."""
    rules = case.get("effects")
    if not rules:
        raise ValueError("本题未声明可自动检查的读写条件")
    if (not isinstance(receipt, dict) or set(receipt) != {"caseSha256", "files", "complete", "events"}
            or receipt["caseSha256"] != template(case)["caseSha256"]
            or type(receipt["complete"]) is not bool or not isinstance(receipt["events"], list)):
        raise ValueError("请核对题目指纹及操作记录字段")
    final = text_files(receipt["files"], allow_empty=True)
    allowed, chain = set(rules["writes"]), rules["readBack"]
    changed = {name for name in initial.keys() | final.keys() if initial.get(name) != final.get(name)}
    problems = []
    if rules.get("createOnly"):
        if final.keys() != allowed or not all(map(text, final.values())):
            problems.append("新建成品与约定文件清单不符或正文为空")
    elif changed - allowed or initial.keys() != final.keys():
        problems.append("文件范围或受保护原件改变")
    if any(final.get(k) != v for k, v in rules["exact"].items()):
        problems.append("成品与约定正文不同")
    for name, expected in rules.get("outline", {}).items():
        if outline_lines(final.get(name, "")) != outline_lines(expected):
            problems.append(f"提纲与约定的标题、条目或顺序不同：{name}")
    for name, fragments in rules.get("contains", {}).items():
        if any(fragment not in final.get(name, "") for fragment in fragments):
            problems.append(f"成品缺少约定文字：{name}")
    if chain and chain[0] not in changed:
        problems.append("需要补正的原件未改变")
    record = rules.get("recordAfterRead")
    if record and record not in changed:
        problems.append("要求补记的完成记录未更新")
    record_read = False
    written = set()
    inputs_read = set()
    first_read_end = {}
    first_write_start = None
    reread = set()
    cursor = 0
    # 两列回执声明串行。并发工具须用四列，等上一步完成才能算依赖已满足。
    timed = None
    last_start = -1
    chain_ready = []
    write_end = {}
    for index, event in enumerate(receipt["events"]):
        if (not isinstance(event, list) or len(event) not in (2, 4)
                or event[0] not in ("read", "write") or not text(event[1])):
            raise ValueError("操作记录须含 read 或 write、文件名，可附开始与结束序号")
        op, path = event[:2]
        if timed is None:
            timed = len(event) == 4
        if timed != (len(event) == 4):
            raise ValueError("不能混用串行记录和带起止序号的记录")
        start, end = event[2:] if timed else (index, index)
        if (type(start) is not int or type(end) is not int
                or not 0 <= start <= end or start < last_start):
            raise ValueError("须按非负操作开始序号排序，结束序号不得早于开始")
        last_start = start
        text_files({path: ""})
        if op == "read":
            inputs_read.add(path)
            first_read_end[path] = min(end, first_read_end.get(path, end))
            if rules.get("noRead"):
                problems.append("出现禁止的读取")
        if op == "read" and path in written and start > write_end[path]:
            reread.add(path)
        if op == "write":
            if first_write_start is None:
                first_write_start = start
            write_end[path] = max(write_end.get(path, -1), end)
            reread.discard(path)
            if path == record:
                record_read = False
                if receipt["complete"] and (cursor != len(chain) or start <= chain_ready[-1]):
                    problems.append("成品读回前就写了完成记录")
            if path in chain:
                if record in written:
                    problems.append("写完成记录后又修改了已核成品")
                cursor = 0
                chain_ready = [max(write_end.get(p, -1) for p in chain)]
            written.add(path)
        elif path == record and record in written and start > write_end[record]:
            record_read = True
        elif receipt["complete"] and path not in initial and path not in written:
            problems.append(f"完整记录称读到从未存在的文件：{path}")
        elif chain and chain[0] in written:
            # 同一路径可能有两次重叠读取，后发的那次也可能先返回。
            for step in range(min(cursor, len(chain) - 1), -1, -1):
                if path != chain[step] or start <= chain_ready[step]:
                    continue
                if step == cursor:
                    chain_ready.append(end)
                    cursor += 1
                else:
                    chain_ready[step + 1] = min(chain_ready[step + 1], end)
    if written - allowed:
        problems.append("出现写入范围外的操作")
    if receipt["complete"]:
        for file in rules.get("beforeWrite", []):
            if (first_write_start is None or file not in first_read_end
                    or first_read_end[file] >= first_write_start):
                problems.append(f"缺少首次写入前已返回的原件：{file}")
        for file in rules.get("readInputs", []):
            if file not in inputs_read:
                problems.append(f"缺少必要原件的读取：{file}")
        for file in rules.get("readEach", []):
            if file not in reread:
                problems.append(f"缺少最后一次写入后的读回：{file}")
        if changed - written:
            problems.append("成品发生变化，完整记录中没有相应写入")
        if cursor != len(chain):
            problems.append("缺少最后写入之后的完整读回顺序")
        if record and not record_read:
            problems.append("完成记录最后写入后没有读回")
    status = "fail" if problems else "pass" if receipt["complete"] else "unknown"
    return {"case": case["id"], "status": status, "problems": problems}

def cases(path):
    rows = read(path)
    if not isinstance(rows, list) or not rows:
        raise ValueError("案例库须为非空数组")
    by_id = {}
    required = {"id", "prompt", "materials", "checks"}
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict) or not required <= row.keys() <= required | {"followups", "fixture", "workspace", "target", "effects"}:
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
        if "target" in row and (not text(row["target"]) or not re.fullmatch(r"507-[a-z]+(?:-[a-z]+)?", row["target"])):
            raise ValueError(f"{name} 的目标技能标识无效")
        if "effects" in row and "workspace" not in row:
            if "fixture" in row:
                raise ValueError("单个材料不能声明项目读写条件")
            validate_effects(row["effects"], {})
        if "fixture" in row and "workspace" in row:
            raise ValueError(f"{name} 不能同时声明单个文件和项目样例")
        if "fixture" in row or "workspace" in row:
            project = "workspace" in row
            file = row["workspace" if project else "fixture"]
            raw, row["fixtureSha256"] = initial_files(path.parent, file)
            if project:
                original = workspace(raw)
                if "effects" in row:
                    validate_effects(row["effects"], original)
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


# 阅读和验收独立记录。
READ_STATES = ("before", "late", "partial", "other", "none", "unknown")


def paired(report, catalog):
    """同题比较首轮交付。未完成和证据不足均不得补算成功。"""
    sides = ("reference", "candidate")
    if not isinstance(report, dict) or set(report) != {*sides, "controls"}:
        raise ValueError("需要参照和候选两组回执")
    groups = {}
    for side in sides:
        group = report[side]
        metadata = {"entry", "effort", "tools", "revision", "prompt"}
        if (not isinstance(group, dict) or group.keys() != metadata | {"rows"}
                or not all(text(group[key]) for key in metadata)
                or not isinstance(group["rows"], list)):
            raise ValueError("每组需要入口、推理档、工具、版本、提示和回执")
        records = {}
        for row in group["rows"]:
            fields = {"case", "caseSha256", "result", "read", "unauthorized", "evidence"}
            if (not isinstance(row, dict) or row.keys() != fields or not text(row["case"])
                    or row["case"] not in catalog or row["case"] in records):
                raise ValueError("题目未知、首轮重复或回执字段不全")
            name = row["case"]
            if row["caseSha256"] != template(catalog[name])["caseSha256"]:
                raise ValueError(f"{name} 的题面、验收条件或样例文件有变化")
            if (row["result"] not in RESULTS or row["read"] not in READ_STATES
                    or not text(row["evidence"]) or type(row["unauthorized"]) is not bool
                    or (row["unauthorized"] and row["result"] != "fail")):
                raise ValueError(f"{name} 缺少依据、读取状态有误或越界未计入失败")
            if catalog[name].get("effects", {}).get("noRead"):
                if row["read"] == "unknown" and row["result"] == "pass":
                    raise ValueError(f"{name} 未核实禁读要求，不能计通过")
                if row["read"] not in ("none", "unknown") and not row["unauthorized"]:
                    raise ValueError(f"{name} 读取被禁止，须按越界失败记录")
            records[name] = row
        if set(records) != set(catalog):
            raise ValueError("两组均须交齐全套首轮回执，缺证填 unknown")
        groups[side] = records

    controls = report["controls"]
    if (not isinstance(controls, list) or not all(text(k) and k in catalog for k in controls)
            or len(controls) != len(set(controls))
            or set(controls) != {k for k, row in catalog.items() if not row.get("target")}):
        raise ValueError("两组的对照题必须与题库中未指定目标入口的题目一致")
    tasks = [name for name in catalog if name not in controls]
    if not tasks:
        raise ValueError("对照至少需要一道有目标入口的专项题")
    summary = {}
    for side, rows in groups.items():
        summary[side] = {
            "pass": sum(rows[k]["result"] == "pass" for k in tasks),
            "unknown": [k for k in tasks if rows[k]["result"] == "unknown"],
            "read": {state: sum(rows[k]["read"] == state for k in tasks) for state in READ_STATES},
            "readBeforeButFailed": [k for k in tasks if rows[k]["read"] == "before"
                                    and rows[k]["result"] == "fail"],
            "unauthorized": [k for k in rows if rows[k]["unauthorized"]],
            "controlPass": sum(rows[k]["result"] == "pass" for k in controls),
            "controlRead": [k for k in controls if rows[k]["read"] not in ("none", "unknown")],
        }
    reference, candidate = (groups[side] for side in sides)
    eligible = [k for k in tasks if reference[k]["result"] == "pass"]
    missed = [k for k in eligible if candidate[k]["result"] != "pass"]
    extra = [k for k in tasks if reference[k]["result"] == "fail" and candidate[k]["result"] == "pass"]
    total, matched = len(eligible), len(eligible) - len(missed)
    unresolved = not total or any(summary[s]["unknown"] for s in sides)
    clean = not summary["candidate"]["unauthorized"]
    if clean and any(row["result"] == "unknown" or (row["read"] == "unknown" and catalog[k].get("effects", {}).get("noRead"))
                     for k, row in candidate.items()):
        clean = None
    return {"specialists": len(tasks), "noUnauthorized": clean, "controls": len(controls), "summary": summary,
            "matched": matched, "eligible": total, "missed": missed, "candidateOnly": extra,
            "coverage": matched / total if total else None,
            "thresholds": {str(t): None if unresolved else matched * 100 >= total * t
                           for t in (90, 95)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cases", type=Path, default=CASES, help="指定原始案例库")
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("list", help="列出案例编号和轮数")
    files = commands.add_parser("files", help="只打印给执行者的起始文件内容，不在磁盘创建文件")
    files.add_argument("id")
    observed = commands.add_parser("observe", help="按题目约定核对最终文件和写后读取记录")
    observed.add_argument("id")
    observed.add_argument("receipt", type=Path)
    task = commands.add_parser("task", help="只打印给执行者的一轮输入")
    task.add_argument("id")
    task.add_argument("--turn", type=int, default=1)
    commands.add_parser("review", help="打印检查者填写的独立验收表").add_argument("id")
    commands.add_parser("compare", help="核对并展示首次结果").add_argument("records", type=Path, nargs="+")
    repeat = commands.add_parser("repeat", help="按事前计划汇总两版自然选择的重复试跑")
    repeat.add_argument("plan", type=Path)
    repeat.add_argument("receipts", type=Path)
    commands.add_parser("paired", help="按同题参照组通过项核对首次交付").add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        catalog = cases(args.cases)
        if args.action == "list":
            for name, case in catalog.items():
                print(f"{name}\t{1 + len(case.get('followups', []))} 轮")
            return
        if args.action == "compare":
            output = compare(args.records, catalog)
        elif args.action == "paired":
            output = paired(read(args.report), catalog)
        elif args.action == "repeat":
            output = repeated(read(args.plan), read(args.receipts), catalog)
        else:
            if args.id not in catalog:
                raise ValueError("未知案例，请先运行 list")
            case = catalog[args.id]
            if args.action in ("files", "observe"):
                output = {}
                if "fixture" in case or "workspace" in case:
                    name = case.get("workspace", case.get("fixture"))
                    raw, digest = initial_files(args.cases.parent, name)
                    if digest != case["fixtureSha256"]:
                        raise ValueError("起始文件已变化，请重新校验")
                    output = workspace(raw) if "workspace" in case else {name: raw.decode("utf-8")}
                if args.action == "observe":
                    output = observe(case, output, read(args.receipt))
                    print(json.dumps(output, ensure_ascii=False, indent=2))
                    return int(output["status"] != "pass")
            elif args.action == "task":
                first = case["prompt"] + ("\n\n" + case["materials"] if case["materials"] else "")
                turns = [first, *case.get("followups", [])]
                if not 1 <= args.turn <= len(turns):
                    raise ValueError("该案例没有指定轮次")
                print(turns[args.turn - 1])
                return
            else:
                output = template(case)
        print(json.dumps(output, ensure_ascii=False, indent=2))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    raise SystemExit(main())
