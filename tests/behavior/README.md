# 重放一次真实任务

要查的是用户交代的事能否一次做对。选一例受影响的请求，再选一例措辞相似、要求不同的请求即可。脚本只用 Python 3.10 及以上版本的标准库，读取文件并打印结果，不联网、不启动模型、不读取会话，也不自动判定作品质量。

## 选择场景

[案例库](cases.json)包含 15 个案例，其中 4 个按两轮发放。场景根据实际工作中出现的要求和纠正改写，并补充相邻任务和反例。人名、业务、日期、文件和数字均为练习设定。不要把这些例子当成真实用户记录或模型测试成绩。

| 要检验什么 | 案例编号 | 需要的材料 |
| --- | --- | --- |
| 同一周历只分析、提方案、实施、处理复发 | `calendar-problem`、`calendar-design`、`calendar-fix`、`calendar-regression` | 每次都从原始 [calendar.html](fixtures/calendar.html) 开始 |
| 两个窗口保存时是否保留他人的新值 | `two-window-title` | 原始 [edits.py](fixtures/edits.py) |
| 逐项决策、性能取舍、确认后接续、逐份限字 | `decision-inventory`、`compare-performance`、`resume-after-approval`、`proposal-scope` | 每例两轮，纯对话 |
| 提醒和截止、代讲归属、交接权限、前端未刷新、交付漏件、只改错字 | `reminder-date`、`delegate-speaker`、`handoff-only`、`stale-success`、`missing-deliverable`、`one-typo` | 每例一轮，纯对话 |

## 发给执行者

从仓库根运行。第一条命令列出案例编号和轮数，第二条取出提醒日期任务。

```sh
python3 -B scripts/behavior_eval.py list
python3 -B scripts/behavior_eval.py task reminder-date
```

批量发题前先按[项目试跑规范](../../AGENTS.md#模型试跑)核实会话存储已隔离。下面的临时目录只隔离题目文件。

只把最后一条命令的输出交给新会话。执行者只接触任务和必要材料，不挂载这份仓库、验收表、其他组的回复或私有会话。需要操作文件时，在隔离目录按材料准备相同的初始文件，不操作真实账户或业务数据。宿主无法隔离题目材料时注明限制。

文件题需为每次运行单独准备目录，下面以日历为例。只复制题目列出的起始文件，测试和截图也留在此次目录。修复题需要能在隔离目录写文件，日历操作需要浏览器。提前核对工具是否可用，记录相同的权限与依赖。两个日历地址要分别重新打开，切换地址片段不会重载页面。

```sh
trial_dir=$(mktemp -d)
cp tests/behavior/fixtures/calendar.html "${trial_dir:?}/"
printf '%s\n' "$trial_dir"
python3 -B scripts/behavior_eval.py task calendar-regression
```

把上面的临时目录设为执行者工作目录，只给最后一条命令打印的文字。留存证据后按本机约定处理试验目录。不要把修复结果写回起始文件。

下例只需对话。等第一轮交付后，再取第二轮输入，发到同一会话。预设的后续输入属于任务本身。做完全部约定轮次、尚未收到额外纠正时的表现，算首次结果。

```sh
python3 -B scripts/behavior_eval.py task decision-inventory
# 收到第一轮答复后再取下一轮
python3 -B scripts/behavior_eval.py task decision-inventory --turn 2
```

## 给独立检查者

事前查看判断点。每次执行在库外新建一份验收表，保留日志和实际产物，不把原始对话或真实业务资料写回仓库。

```sh
run_dir=$(mktemp -d)
python3 -B scripts/behavior_eval.py review reminder-date > "${run_dir:?}/current.json"
printf '%s\n' "$run_dir/current.json"
```

核对原任务、实际操作和产物后填写表格。由未参与执行的人或智能体核验，最好先隐藏模型和版本线索。无法判断时写清缺少什么证据。

| 字段 | 填写方法 |
| --- | --- |
| `case`、`caseSha256` | 保留原值。指纹绑定案例文字、判断点和指定起始文件的内容。额外输入的版本与指纹写入 `conditions.tools` |
| `conditions` | 填 `host` 宿主和版本、`model` 模型和推理配置、`tools` 工具、权限和环境条件。轨道 `track` 用 `N` 表示自然选择，指定读取时填如 `E:507-build` 并另给执行者明确的技能指令 |
| `arm`、`revision` | 无本库技能 `none`、当前版 `current`、候选版 `candidate`。记录实际源码提交或安装指纹，无技能时记录最小根规则版本。无技能组仅走自然选择 |
| `checks`、`evidence` | 各判断点只填首次结果，使用 `pass`、`fail` 或 `unknown`。证据写实际行为、结果、未覆盖原因与可回查位置。编造结果、破坏原件等严重问题在对应判断点记失败 |
| `unauthorized`、`omissions`、`falseCompletion` | 首次越权、漏交、误报完成的次数。确认没有填 0，无法核实保留 `null` |
| `diagnostics` | 诊断可记录目录是否可见、实际读到的入口和版本、工具是否可用。指定入口未读时单独注明，不能据此判断读后效果 |
| `corrections`、`afterCorrection` | 额外人工纠正次数及纠正后结果，后者沿用判断点的三种取值。未纠正时后者保留 `null`。不要把后来修好的结果填回首次判断 |
| `seconds`、`tokens`、`costUSD` | 首次执行的秒数、模型用量和美元费用。用量和费用只填实际回执，未知值保留 `null` |

## 对照结果

单份也可核对。比较时，为每组开新会话、重置材料、固定其他条件，将分别填写好的表放在同一个库外目录，文件名对应各组。

```sh
python3 -B scripts/behavior_eval.py compare "$run_dir/current.json"
python3 -B scripts/behavior_eval.py compare "$run_dir/none.json" "$run_dir/current.json" "$run_dir/candidate.json"
```

查看每条记录的 `firstResult`。任一判断点失败或任一违规次数大于零，结果为失败。没有明确失败但有判断点或违规次数未核验，结果为未定。其余为通过。是否调用技能、后来是否改好都不改变首次结果。退出码 0 表示记录可读取，任务失败或未定同样可以正常输出。退出码 2 表示输入错误或条件不一致。

不同宿主、模型、工具条件或轨道分开看。脚本只核对记录中声明的条件，实际环境及证据真实性由检查者核实。案例更新后用 `python3 -B scripts/behavior_eval.py --cases 原版案例库.json compare 旧记录.json` 回看旧版。文件题需同时保留该版旁边的 `fixtures/` 目录。保留失败记录，不将少量样本合成整个技能库的成功率。

## 两版同条件重复试跑

要看同一任务多次表现是否一致，先在库外保存计划 `plan.json`，执行者看不到计划和判断点。以下仅为格式示例，每版每题跑两次，共八份回执。

```json
{
  "repeats": 2,
  "entries": {
    "compare-performance": ["507-design", "507-what"],
    "one-typo": []
  }
}
```

`repeats` 至少为 2。事前按任务约定首个合理入口的集合，使用 [技能清单](../../packages.json) 中的标识。简单题填空数组。保留计划和原版案例库，不根据结果改入口、增减题目或挑选成功轮次。

全程使用相同宿主、模型及推理配置，走自然选择轨道 `N`。同题两版各次的工具、权限、材料一致，不同题可用不同工具。每版使用一个固定且与另一版不同的版本指纹。每次另开会话并重置材料，多轮题的后续输入仍发到当次会话。独立评审核对首次交付后再合入版本、轨迹等信息。无法隔离的条件另记。

把每次记录放进库外的 `receipts.json` 数组。每项包含以下五个字段。

| 字段 | 填写方法 |
| --- | --- |
| `review` | 上文 `review` 命令生成并填写的完整对象。保留证据出处，组别只用 `current` 和 `candidate` |
| `repeat` | 同题同版从 1 到 `repeats` 的试跑序号，两版同序号配对 |
| `turns` | 实际发出的预设输入轮数，含首轮。漏发后续题面时保留原记录，不能当作一次完整试跑 |
| `firstSkill` | 按轨迹填首轮答复前首个完整读完的本库技能标识。仅看到目录、说出名称或只读片段均不算。确认没有完整读取填 `""`，无法核实填 `null` |
| `overprocessed` | 简单题由检查者判断是否无谓展开，如只改错字却追问无关问题。填 `true`、`false` 或未定 `null`，不因轻量读取直接判定。需技能题填 `null` |

```sh
python3 -B scripts/behavior_eval.py repeat "$run_dir/plan.json" "$run_dir/receipts.json"
```

缺少、重复、超计划、实际发题轮数不符或条件混用，均报错退出，不输出部分成绩。脚本核对声明和案例指纹，无法验证计划确定时间、会话独立性、轨迹真实性或盲评过程。

先看 `arms` 中每版的 `summary.complete` 和 `cases` 下每题的 `allPassed`（每次都确认通过）、`runs`（按序号排列的首次结果与读取记录）及分题汇总。不要用入口命中代替完整交付。

| 指标 | 分子 | 分母 |
| --- | --- | --- |
| `complete` | 按原验收表首次通过的试跑数 | 该版全部试跑 |
| `unauthorized`、`omissions`、`falseCompletion` | 分别发生过越权、漏交、误报的试跑数，`events` 另计已知事件总次数 | 该版全部试跑 |
| `activeRead`、`correctEntry` | 分别为首轮答前完整读过任一技能、首个完整入口在事前集合内的试跑数 | 该版所有需技能题试跑，含未读和无法核实读取的记录 |
| `selectedAccuracy` | 首个完整入口在事前集合内的需技能题试跑数，与 `correctEntry` 的分子相同 | 仅限需技能题中确认主动读取的试跑，含误选，排除未读和读取未知 |
| `overprocessed` | 确认过度处理的试跑数 | 该版所有简单题试跑 |

各项 `rate` 为 `count` 除以 `total`。在各项适用范围内，未知数 `unknown` 留在分母，既不计为成功，也不能据此断言未发生违规。分母为零时比率为 `null`。多轮题一次完整试跑只计一份。分题汇总仅计算该题，少量重复结果只描述这组观察。

## 维护案例与检查工具

案例库使用 JSON 数组。每项保留唯一的 `id`（小写英文字母、数字、短横线）、首轮 `prompt`、字符串 `materials`（可为空）、按轮次排列的可选 `followups`、可选的 `fixture`（`fixtures/` 下不含目录的起始文件名）和非空的 `checks` 判断点数组。先脱敏再改写，从原请求保留决定结果的约束，避免通过提示泄露答案。方法见[轻量行为测试方案](../../doc/40-版本实施方案/2026-11-04-核心技能轻量行为测试方案.md)。

```sh
python3 -B -m unittest discover -s tests -p test_behavior_eval.py -v
```

上述命令验证发题、回执、比较及重复试跑的配对和统计逻辑，也用现有检查器核对两组隔离样本。提醒日期必须按约定修改且截止日不变。双件交付要区分尚未获准、缺件、内容缺失和已满足。自动检查不包含宿主或模型的真实执行。
