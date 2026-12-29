# ![507-skills · 按任务选用技能，核对实际交付](doc/assets/507-skills.svg)

[![GitHub 星标](https://img.shields.io/github/stars/ssdiwu/507-skills?style=flat&logo=github&label=Stars&color=e1a337)](https://github.com/ssdiwu/507-skills/stargazers)
[![最新发布版](https://img.shields.io/github/v/release/ssdiwu/507-skills?label=Release&color=087f76)](https://github.com/ssdiwu/507-skills/releases/latest)
[![主分支自动检查](https://img.shields.io/github/actions/workflow/status/ssdiwu/507-skills/tests.yml?branch=main&label=Checks&logo=githubactions&logoColor=white)](https://github.com/ssdiwu/507-skills/actions/workflows/tests.yml)
[![MIT 许可证](https://img.shields.io/github/license/ssdiwu/507-skills?label=License&color=5865a3)](LICENSE)

**507-skills** 是一套给 AI 智能体用的工作方法和工具。你可以让它读懂一个陌生项目、修复反复出现的问题、把讲稿改成讲义，或接手一件做到一半的事。每个技能都写明了可以做什么、何时停下、怎样检查结果。

[试一个任务](#试一个任务) · [技能应用地图](#技能应用地图) · [获取与使用](#获取与使用) · [全部 25 个技能](skills/README.md) · [试跑案例](tests/behavior/README.md) · [项目状态](PROGRESS.md)

## 试一个任务

**直接说你想做什么。** 不需要先查地图，也不用记住技能名称。还没想好怎么问时，可以把手头的情况告诉智能体，让它先帮你写一句能直接用的提示词。

> 我们首版想做的功能太多，拿不准该留哪些。请先看适用的技能说明，帮我把这个问题写成一段可以直接发给你的提示词。暂时不要改项目。

智能体可以先核对[定目标](skills/507-what/SKILL.md)的适用范围，再把问题写具体。

> 请根据现有需求，找出首版最需要服务的人和他们必须完成的一件事。把功能分成首版必需、可以延期、还需确认三组，说明每项取舍的依据。只给建议，不改文件。

**已经知道要什么时，直接交代任务即可。** 例如，安装后打开一个项目，试试下面这段。也可以先[下载源码](#获取与使用)，在本仓库打开会话，让智能体读取 `skills/507-explain/SKILL.md` 后完成同一任务。

```text
我刚接手这个项目。请选一个典型任务，
讲清楚从哪开始、在哪看到结果。
举一个失败的例子，给出可查的依据。
只在这里回答，不改文件。
```

**怎么判断它讲清楚了？** 在本仓库，拿“打包技能”做例子，你应该能顺着回答找到[构建入口](scripts/package_skills.py)、看懂输出目录里的 `bundle.json` 如何记录文件指纹，并知道为什么把输出放进源码目录会被拒绝。只读过代码时，回答还应说明没有实际构建。

换一个任务，验收方式也随之改变。

| 你可以这样说 | 应该核对什么 |
| --- | --- |
| “窄屏下保存按钮又消失了。请修好，别提交。” | 用原操作复现，先让检查抓住这个反复出现的问题，再修复。回到窄屏查看按钮，也核对其他常用宽度。 |
| “在讲过的课件里补一页数据。” | 打开更新后的课件，检查新页是否合适。重放原有的点击和动图，核备注与可编辑对象。需要查差异时可用 [PPTX 对照工具](lib/components/tools/checks/pptx-diff.md)。 |
| “把确认稿做成培训讲义。保留原来的判断，标明操作前提。” | 打开讲义，看看读者能否判断什么时候该操作、什么时候该停下，再对照原稿查漏。 |
| “简报和清单都交齐了吗？只查本地文件。” | 按约定逐件核对。只有简报时，明确说清单缺失，不能报告全部完成。 |

## 技能应用地图

这张图方便查阅分工。中间绿色框里的 **12 个主要技能**承接常见需求，虚线连着智能体按需采用的 **13 个次要能力**。其中独立审查和图解表达可配合各类工作。你不用点名次要能力。宿主菜单可能同时显示两类技能，详见[当前技能入口](skills/README.md)。

```mermaid
flowchart LR
    think["想清楚与定方案"] --- a("定目标 · 定方案<br/>讲清楚 · 换视角") -.- aa["领域建模 · 行为规格<br/>归纳研判"]
    build["写代码与交工程"] --- b("写代码 · 做清理") -.- bb["软件工单 · 功能地图<br/>执行计划 · 版本交付<br/>工程复盘"]
    write["写作品与换载体"] --- c("写作品 · 换载体") -.- cc["整理材料 · 界面演示"]
    work["推工作、立规矩与练协作"] --- d("推事项 · 立规范<br/>转门禁 · 造技能") -.- dd["协同派工"]
    shared["各类任务按需使用"] -.- e("独立审查 · 图解表达")

    classDef lane fill:#104742,stroke:#104742,color:#fff
    classDef main fill:#daf3e9,stroke:#328678,color:#123d38
    classDef extra fill:#f8fcfa,stroke:#94bcb0,color:#173d37
    classDef cross fill:#fff2d6,stroke:#c28c35,color:#60421a
    class think,build,write,work lane
    class a,b,c,d main
    class aa,bb,cc,dd extra
    class shared,e cross
```

<details>
<summary>展开文字地图，直达 25 个技能</summary>

**想清楚与定方案**

- [定目标](skills/507-what/SKILL.md) · [领域建模](skills/507-domain-model/SKILL.md) · [定方案](skills/507-design/SKILL.md) · [行为规格](skills/507-behavior-spec/SKILL.md)
- [讲清楚](skills/507-explain/SKILL.md) · [换视角](skills/507-reframe/SKILL.md) · [归纳研判](skills/507-case-synthesis/SKILL.md)

**写代码与交工程**

- [软件工单](skills/507-work-issue/SKILL.md) · [写代码](skills/507-build/SKILL.md) · [版本交付](skills/507-version-deliver/SKILL.md) · [工程复盘](skills/507-work-retro/SKILL.md)
- [功能地图](skills/507-product-map/SKILL.md) · [做清理](skills/507-clean/SKILL.md) · [执行计划](skills/507-step-plan/SKILL.md)

**写作品与换载体**

- [整理材料](skills/507-source-material/SKILL.md) · [写作品](skills/507-create/SKILL.md) · [界面演示](skills/507-ui-demo/SKILL.md) · [换载体](skills/507-adapt/SKILL.md)

**推工作、立规矩与练协作**

- [推事项](skills/507-track/SKILL.md) · [协同派工](skills/507-task-dispatch/SKILL.md)
- [立规范](skills/507-setup/SKILL.md) · [造技能](skills/507-skill/SKILL.md) · [转门禁](skills/507-audit/SKILL.md)

**各类任务按需使用**

- [独立审查](skills/507-peer-review/SKILL.md) · [图解表达](skills/507-visual-explain/SKILL.md)

</details>

### 从当前任务进入

同样提到缓存，直接问“缓存和即时生成，哪种更省空间？”就能表达想比较方案。说“换头像后还显示旧图，请修好并验证”则明确授权了修复。

<details>
<summary>可选查阅 · 离线地图和搜索</summary>

按[导出步骤](lib/components/tools/projections/library-view.md#从源码导出本地技能应用地图)生成离线地图，打开后可以浏览技能及共有方法的使用条件。试试 `缓存 方案` 和 `缓存 修复`，看看两种任务的区别。也可以搜 `现场发言稿`，查看近似匹配的原文。搜索只在本地查找，不会执行任务。

</details>

### 清理与交付

用[做清理](skills/507-clean/SKILL.md)盘点和整理文档、代码或存储。以交接页为例，过期操作可以撤走，尚未复验的失败要留下。同一条说明能合并维护，单独发放的卡片仍要让人当场看懂。

只问去留就给判断和依据。获准清理时按指定对象和方式处理，再从使用处复查。只交本地压缩包时，[版本交付](skills/507-version-deliver/SKILL.md)从收件人位置验证成品，不自动安装、提交或发布。

复杂任务还会[从使用结果反查](spec/技能分层与共有资源.md#从执行到结果的五层检查)。例如交班通知有两个版本，制作人都说交好了，就从接班人实际打开的入口查一遍，看看链接会不会还指向上周的内容。只要调查就报告证据，获准修复就修正后重开核对。明确的小改按指定范围完成。

普通任务的临时资源由原负责人[在交付前收尾](lib/README.md#交付前收尾)。有新决定且允许维护文档时，先重开写好的依据，再继续它所支持的工作。需要验证顺序的本地任务可采用[分步核对](lib/components/tools/checks/delivery-check.md#分步核对)。

### 同一个故障，三种交付

```mermaid
flowchart TD
    start["窄屏下看不到保存按钮"] --> q{"这次想做什么？"}
    q -->|只查原因| a["核对复现条件与原因"]
    q -->|先看方案| b["比较布局选择与影响"]
    q -->|已允许修复| c["复现问题并修复"]
    a --> d["交回依据，不改代码"]
    b --> d
    c --> e["回到原页面复验，说明结果与未测范围"]
    classDef question fill:#fff2d6,stroke:#c28c35,color:#60421a
    classDef task fill:#daf3e9,stroke:#328678,color:#123d38
    classDef result fill:#f8fcfa,stroke:#94bcb0,color:#173d37
    class q question
    class start,a,b,c task
    class d,e result
```

同样是“按钮看不见”，只问原因或方案时，工作到解释或建议为止。已经要求修复时，需要继续到原页面核对结果。提交、推送、合并和发布分别需要授权。

遇到概念冲突时可以用[领域建模](skills/507-domain-model/SKILL.md)厘清业务含义。复杂状态变化适合[图解表达](skills/507-visual-explain/SKILL.md)，产品展示图或模拟操作短动画可用[界面演示](skills/507-ui-demo/SKILL.md)。模拟演示不能证明真实功能已接通，完整视频也需按原任务交付。各技能的适用条件、权限和验收以对应 `SKILL.md` 为准。

## 获取与使用

只安装技能时，可从 [GitHub Releases](https://github.com/ssdiwu/507-skills/releases) 下载完整技能包，解压后保留整个 `507-skills/` 目录，按下文配置宿主。使用校验脚本、运行测试或参与开发时，另取对应标签的源码。获取主分支源码可运行以下命令。

```sh
git clone https://github.com/ssdiwu/507-skills.git
cd 507-skills
```

**保留同一版本的 `skills/` 和 `lib/` 并列放置。** 技能从共有库读取方法、脚本、设计参考和 React 界面组件。单独复制一个技能目录会丢失依赖。软链接和嵌套引用见[资源定位说明](lib/README.md#定位和依赖)。

### 构建完整集合

在仓库根目录运行以下命令。请先将 `TASK_DIR` 设为仓库外的工作目录。建议使用独立 Python 环境，自动检查使用 Python 3.10 和 3.12。

```sh
python3 -m pip install -r requirements-package.txt
python3 -B scripts/package_skills.py build --output "${TASK_DIR:?请设置任务目录}/dist"
```

构建器先检查资源及引用。成功后，输出的 `path` 指向以内容指纹命名的目录，里面有 `skills/`、`lib/`、`packages.json` 和 `bundle.json`。在库外工作目录通过绝对路径调用构建器时，也可省略 `--output`，默认写入当前目录的 `dist/`。

在首次安装依赖或生成预览之前，用可信源码里的检查器核对干净的解包目录。把 `BUNDLE_DIR` 设为包含 `bundle.json` 的目录，`FINGERPRINT` 取构建回执或可信交付说明中的完整指纹。该命令只读，不运行待验包里的代码。

```sh
python3 -B scripts/package_skills.py verify --root "${BUNDLE_DIR:?请设置解包目录}" --expected "${FINGERPRINT:?请设置内容指纹}"
```

检查会拒绝缺失、多出、被替换或经软链接指向的文件。省略 `--expected` 只核对包内一致性，无法排除包和清单同时被替换。该命令不证明宿主已加载、技能已被选中或任务已完成。已安装依赖的目录含额外文件，请另取干净解包副本，不要删除现有安装来通过检查。

将整个产物复制到宿主扫描范围之外的新安装版本目录。保留构建产物原样，依赖和预览输出写入安装版本。在新目录按 `bundle.json` 核对文件指纹、引用和必要工具，再按宿主要求注册。

**只识别单层入口的宿主**　先核实宿主实际列出的技能。若整包入口无法被发现，且已获准接入、所需位置空闲，可在宿主的 `skills/` 下逐个链接到同一活动集合的 `skills/<名称>`，在 `skills/` 的上一级链接该集合的 `lib/` 和 `packages.json`。不要占用宿主自有文件或将已有目录替换成链接。切换活动集合后，从宿主列表重开一项，核实新描述、正文、嵌套参考、共有方法和清单指向同一版。使用完整集合重建或校验，不把宿主目录当成待验证的包。

<details>
<summary>可选工具与运行环境</summary>

使用共有视觉工具时，在安装版本的 `lib/components/visual/` 运行 `npm ci --ignore-scripts`，核对工具能否运行。修改已有页面优先使用项目组件及其构建环境。图片、Office 和音视频任务另需核对本机可用工具和权限。

各宿主的扫描层级、软链接支持和重载方式可能不同。项目局部约束优先于全局习惯，本库不自动覆盖个人或项目配置。各宿主沿用相同的技能适用条件、修改权限、停止位置、产物及验收要求。

</details>

### Codex

技能是否出现在列表里、模型是否看到用途、答题时是否读过正文，需要分别核对。可先按[任务试跑指南](tests/behavior/README.md#两版同条件重复试跑)选一题，不点名技能，检查回答和调用记录。

<details>
<summary>列表里只有技能名和路径时，如何临时检查描述？</summary>

[官方技能文档](https://developers.openai.com/codex/skills/)介绍了如何按描述选用技能。宿主实际展示的内容可能不同。本机使用空配置检查了 Codex CLI 0.177.3 和桌面端内置的 0.177.1。两者默认开启 `omit_skill_descriptions`（省略技能描述）。此时清单接口仍能提供两类技能的简介，发给模型的目录可能只有名称和路径。这个开关不按主要或次要角色过滤菜单。[查看同一版本的实测差异](doc/90-归档/阶段快照/2026-12-12-v0.6.0定版前.md#技能描述与实际交付)。可以先运行 `codex features list` 查看本机是否列出 `omit_skill_descriptions`。若支持且已开启，可以在单次调用中用 `--disable omit_skill_descriptions` 展示描述。下面的示例会发起一次模型请求，共用会话存储时，测试会话可能出现在桌面端的日常列表里。单独换工作目录不能隔离会话记录。

```sh
codex exec --disable omit_skill_descriptions '只依据当前技能清单，逐字返回 507-design 的 description 字段。不调用工具。缺失或截短请直说，不要补写。'
```

与所测版本的 [507-design 入口](skills/507-design/SKILL.md)逐字核对，有条件时再核对会话实际收到的目录。只答出大意或未能复述时，本次无法证实完整描述是否可见。自然选用仍要在另一次不提示技能名称的真实任务中验证。命令不会把参数写入个人配置，也不能证明桌面端设置相同。

</details>

让 `~/.agents/skills/507-skills` 这个软链接指向准备好的完整安装版本目录。不要链接整个源码仓库，其中还包含维护脚本和历史文档。以 `507-skills/skills/507-adapt/SKILL.md` 为例，它能通过 `../../lib/README.md` 找到同一集合的共有资源。

**升级或回退时**，先记录当前链接目标和安装版本，核对新目录。确认原链接仍指向记录中的位置后，使用临时链接原子替换入口，保留旧安装供恢复。若链接已被更改，或遇到实体目录、未知文件或其他技能入口，停止替换。回退只切换安装入口，先检查安装后的本地改动并保留原目录。不要用开发工作区覆盖日用文件。发布和安装分别核授权，修改源码后需重新构建、验证再切换。

<details>
<summary>项目级安装后，首次读取漏掉了路径中的 skills/</summary>

仅当项目使用完整集合且已复现此问题时，可将下列约定加入该项目的 `AGENTS.md`。

> 本项目使用完整目录布局的 507-skills 集合。选中该集合中的技能后，首次读取的路径为本项目根目录下的 `.agents/skills/507-skills/skills/<技能名>/SKILL.md`，将 `<技能名>` 换成本轮技能清单中的实际名称。

在新会话中核对该项目的实际入口与交付。

</details>

### Antigravity（Gemini）

如果沿用上面的完整集合链接，请在 `~/.gemini/config/skills.json` 的 `entries` 中逐项注册技能目录，使用绝对路径。项目级配置位置为 `.agents/skills.json`。下面的示例只处理全局配置。

<details>
<summary>为什么有时只能看到 507-work-retro？</summary>

在本项目记录的 Antigravity 1.5.21 环境中，全局目录 `~/.gemini/config/skills/` 默认只扫描一层，配置路径不展开 `~`。版本目录折叠机制会把全部以 `507-` 开头的子目录当作同一个包的多个版本。只注册父目录可能只加载 `507-work-retro`。逐个登记目录可以绕开这一情况，也可在已有非数字命名技能的全局目录下逐个创建软链接。

</details>

<details>
<summary>预览合并后的全局配置（只读，不写文件）</summary>

先准备好完整集合链接，再运行下方命令。它核对安装清单和实际目录的名称，保留原配置中的其他字段和条目，只补缺少的路径。候选可能包含个人配置，请仅在本机查看。**不要将输出重定向到原配置文件**，否则命令执行前原文件就会被清空。

```sh
python3 - <<'PY'
import json
from pathlib import Path

home = Path.home()
root = home / ".agents/skills/507-skills"
cfg = home / ".gemini/config/skills.json"
manifest = json.loads((root / "packages.json").read_text(encoding="utf-8"))
names = [item["name"] for item in manifest["skills"]]
found = {p.parent.name for p in (root / "skills").glob("*/SKILL.md") if p.is_file()}
if not names or len(set(names)) != len(names) or set(names) != found:
    raise SystemExit("技能清单与安装目录不一致，请检查安装版本")

def unique_keys(pairs):
    if len(dict(pairs)) != len(pairs):
        raise SystemExit("配置包含重复字段，请先核对")
    return dict(pairs)

try:
    data = json.loads(cfg.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
except FileNotFoundError:
    data = {}
if not isinstance(data, dict):
    raise SystemExit("原配置应为 JSON 对象，请先核对")
entries = data.setdefault("entries", [])
if not isinstance(entries, list) or not all(isinstance(e, dict) for e in entries):
    raise SystemExit("原配置的 entries 格式异常，请先核对")
paths = set()
for entry in entries:
    if "path" not in entry:
        continue
    value = entry["path"]
    if not isinstance(value, str) or not value.strip():
        raise SystemExit("已有条目的 path 应为非空字符串，请先核对")
    paths.add(Path(value))
for name in names:
    path = root / "skills" / name
    if path not in paths:
        entries.append({"path": str(path)})
print(json.dumps(data, ensure_ascii=False, indent=2))
PY
```

核对差异后先备份旧配置，再手动合并。遇到旧版本路径或已退出的技能，请核实归属后处理。增删或重命名技能时重新核对清单。路径不变的升级可按上节切换链接。

</details>

### 核对安装

开一个新会话，对照[现行清单](skills/README.md)核对名称、数量、实际读取路径和必要资源，排查旧名或重复入口。其他独立技能按各自身份核对。然后用[第一个任务](#试一个任务)试一次，不提示技能名。文件存在、宿主发现、实际采用和交付质量需要分别验证。

## 查找共有资源

打开[本地应用地图](lib/components/tools/projections/library-view.md#从源码导出本地技能应用地图)，试着搜“幻灯片”，可以看到对应任务示例。输入完整标识 `507-build` 时，该技能排在技能结果首位。想知道改版时该先确认什么，可以搜索“视觉方向与真实反馈”，查看不同技能采用这项方法的条件。

| 想做什么 | 从哪里进入 |
| --- | --- |
| 按任务、组合示例、共有方法或已登记的改名找技能 | [导出本地应用地图](lib/components/tools/projections/library-view.md#从源码导出本地技能应用地图) |
| 查取证、工程、协作、写作或设计方法 | [共有方法](lib/methods/README.md) |
| 将文章、成熟材料或图解做成独立阅读页 | [阅读页方法](lib/methods/design/reading-page.md) |
| 找时间线、步骤、比较图、版面、排队示意或界面演示 | [共有图解组件](lib/components/visual/visual-components.md) |
| 运行检查、整理数据、导出页面或取得回执 | [执行组件](lib/components/README.md) |
| 查看单项技能的依赖和旧名去向 | [技能依赖表](lib/catalog/skill-resource-map.md) · [名称索引](lib/catalog/registry/skill-entry-index.md) |

示例、测试和许可随所属组件维护。所有通用组件、播放器和检查工具只在共有库维护一份，详见[架构决策 0025](doc/决策档案/0025-按用途组织共有资源库.md)。

## 当前文档与目录

| 需要查什么 | 从哪里进入 |
| --- | --- |
| 技能身份、用途和必要资源 | [技能清单](skills/README.md) · [身份与资源声明索引](packages.json) |
| 共有方法、组件、工具说明与设计参考 | [共有资源库](lib/README.md) · [逐技能资源关系](lib/catalog/skill-resource-map.md) |
| 名称和易混词义 | [术语表](GLOSSARY.md) |
| 库级使用与交付要求 | [分层规格](spec/技能分层与共有资源.md) |
| 文档与导航的共用阅读设计 | [DESIGN](DESIGN.md) |
| 正式版、现阶段问题和未完事项 | [项目状态](PROGRESS.md) · [按问题复查](tests/behavior/README.md#按问题复查) |
| 设计理由、参考资料和往期验证 | [文档导航](doc/README.md) · [历史导航](doc/历史导航.md#最近接入与验证记录) |

`skills/` 是唯一现行技能源码，`lib/` 是共有资源维护源。版本差异从 Git 查阅。当前支持的名称与职责以[技能清单](skills/README.md)为准。

## 维护与贡献

想比较两个版本的效果，可以从[任务试跑指南](tests/behavior/README.md)选一道题。例如，同一份预约周历，用户只要分析时应保持原文件不变，要求修复时要能在空周选日期。两种要求分别验收。下面的命令只打印题目，不启动模型。

```sh
python3 -B scripts/behavior_eval.py list
python3 -B scripts/behavior_eval.py task decision-inventory
```

- 检查与构建请参阅[技能维护说明](skills/README.md#资源维护与构建)和[自动检查配置](.github/workflows/tests.yml)。自动检查覆盖当前集合、共有库、界面和布局。行为试用按变化选取任务，以完整交付为标准，技能发现与读取只用于诊断。见[轻量行为测试方案](doc/40-版本实施方案/2026-11-04-核心技能轻量行为测试方案.md)。
- 接手本仓工作先看[当前工作](PROGRESS.md#当前工作)，按[文档先行](AGENTS.md#文档先行)核对决定及理由。想知道一项变化写在哪里，见[文档分工](doc/README.md#文档层级与归属)。技能怎样分工和执行时提供多少指导，分别见[技能分层](GLOSSARY.md#会话分层与验收职责)与[内容分层](GLOSSARY.md#分层与共有资源)。
- 目标、解释和方案可按需采用 5W2H 提问法，需要安排执行时可用[执行计划](skills/507-step-plan/SKILL.md)。
- 参与项目请先看[仓内规范](AGENTS.md)、[贡献指南](CONTRIBUTING.md)和[安全说明](SECURITY.md)。[全局规则示例](templates/AGENTS.global.example.md)只提供通用做法，不含个人与宿主设置，全文可在 1,500 字符内复制。项目采用 [MIT 许可证](LICENSE)。

源码更新、正式发布、本机安装和行为试用分别记录。正式版本见[发布页](https://github.com/ssdiwu/507-skills/releases)与[变更日志](CHANGELOG.md)。
