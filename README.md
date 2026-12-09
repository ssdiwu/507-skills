# 507-skills

507-skills 是一套可独立使用、按任务组合的智能体技能。当前源码在 `skills/`，包含 **25 个入口（12 个主要技能，13 个次要工作能力）**。共有方法、执行脚本、图解与界面组件和设计参考集中维护在 `lib/`。

`v0.5.0` 的变更见[变更日志](CHANGELOG.md)。

## 查找共有资源

| 想做什么 | 从哪里进入 |
| --- | --- |
| 按任务跑道、组合配方、共有方法或旧名找技能 | [导出本地应用地图](lib/components/tools/projections/library-view.md#从源码导出本地技能应用地图) |
| 查取证、工程、协作、写作或设计方法 | [共有方法](lib/methods/README.md) |
| 将文章、成熟材料或图解做成独立阅读页 | [阅读页方法](lib/methods/design/reading-page.md) |
| 找真实界面控件、页面视图、演示场景或预览 | [界面与呈现](lib/components/visual/visual-components.md) |
| 运行检查、整理数据、导出页面或取得回执 | [执行组件](lib/components/README.md) |
| 查看某个技能的直接依赖与旧入口去向 | [技能依赖表](lib/catalog/skill-resource-map.md) · [名称索引](lib/catalog/registry/skill-entry-index.md) |

示例、测试和许可随所属组件维护。目录与运行包的取舍见[架构决策 0025](doc/决策档案/0025-按用途组织共有资源库.md)。

用户主要通过主要技能表达目标，Agent 按任务需要采用主要或次要技能。清楚任务直接采用相应能力，有实质缺口才补相应判断；不要求用户点选内部技能链。各入口的触发、权限、结果与完成条件以自己的 `SKILL.md` 为准。

## 从当前任务进入

| 需要完成什么 | 当前入口 |
| --- | --- |
| 弄清目标、边界和关键取舍 | [507-what](skills/507-what/SKILL.md) |
| 纠正跑偏理解或借专业视角重写问题 | [507-reframe](skills/507-reframe/SKILL.md) |
| 认识项目、查清现状或解释机制 | [507-explain](skills/507-explain/SKILL.md) |
| 构造新方案或选择已有系统的变更路径 | [507-design](skills/507-design/SKILL.md) |
| 完成工程实现、修复、局部修改或指定测试 | [507-build](skills/507-build/SKILL.md) |
| 限定模块清理代码与规则，先列清单 | [507-clean](skills/507-clean/SKILL.md) |
| 完成创作、成文或局部修改 | [507-create](skills/507-create/SKILL.md) |
| 将成熟内容适配目标受众、场景与载体 | [507-adapt](skills/507-adapt/SKILL.md) |
| 发现、整理和推进已有工作，或局部更新事项 | [507-track](skills/507-track/SKILL.md) |
| 建立项目依据、审计工作指令或维护导航 | [507-setup](skills/507-setup/SKILL.md) |
| 盘点项目规则和检查，并落实可自动验证的约束 | [507-audit](skills/507-audit/SKILL.md) |
| 设计、维护技能或审计技能指令 | [507-skill](skills/507-skill/SKILL.md) |
| 实施、修复、写作、适配、审查及其他清楚工作 | [全部入口与职责](skills/README.md) |

```mermaid
flowchart TD
    task["当前任务与已有授权"] --> thinking["有判断缺口：选择对应主要技能"]
    task --> work["目标充分：直接进入工作技能"]
    thinking -->|"按需采用"| work
    thinking --> shared["共有资源库：方法、脚本与参考"]
    work --> shared
    thinking --> result["任务结果、验证与未覆盖"]
    work --> result
```

图解复杂状态、跨角色时序、对象关系或同条件比较时，可按需采用次要能力 [507-visual-explain](skills/507-visual-explain/SKILL.md)；简单说明直接完成。

需要构建或校准领域概念、词义、边界与关系时，可按需采用次要能力 [507-domain-model](skills/507-domain-model/SKILL.md)，用具体场景检验并返回原任务。查词或按充分定义执行时直接处理。

需要产品界面展示图、功能卡片或模拟操作短动画时，可按需采用次要能力 [507-ui-demo](skills/507-ui-demo/SKILL.md)。通用组件、范例、播放器和检查工具只在共有库存在一份，技能直接引用；时间线、步骤、比较、版面与排队联动可直接用[共有图解组件](lib/components/visual/visual-components.md)，真实业务与完整视频仍沿原任务交付。

## 当前文档与目录

| 需要查什么 | 唯一入口 |
| --- | --- |
| 技能身份、用途和必要资源 | [技能清单](skills/README.md) · [身份与资源声明索引](packages.json) |
| 共有方法、组件、工具说明与设计参考 | [共有资源库](lib/README.md) · [逐技能资源关系](lib/catalog/skill-resource-map.md) |
| 名称和易混词义 | [术语表](GLOSSARY.md) |
| 库级使用与交付要求 | [分层规格](spec/技能分层与共有资源.md) |
| 文档与导航的共用阅读设计 | [DESIGN](DESIGN.md) |
| 当前版本、能力范围、已知限制与待办 | [PROGRESS](PROGRESS.md) |
| 长期依据、外部来源和历史记录 | [文档导航](doc/README.md) |

`skills/` 是唯一现行技能源码，`lib/` 是共有资源维护源。旧版原件固定在 `v0.3.4`。查旧名、读原件或隔离复跑请见[历史导航](doc/历史导航.md#旧版原件与回归)。

## 获取与使用

```sh
git clone https://github.com/ssdiwu/507-skills.git
```

使用时保留同一集合的 `skills/` 与 `lib/` 并列布局；技能按需选择，共有库显式提供依赖。引用定位统一按[共有资源合同](lib/README.md#定位和依赖)处理安装软链接及嵌套参考。所有视觉组件统一 React，技能不携带共有方法、执行脚本、组件或 runtime 副本。构建集合也保留这一布局。
按目标宿主的实际约定放置或注册技能目录，核对发现、调用和必要工具；本库不假定统一安装路径、递归扫描、软链接或重载方式。具体图像、Office 和音视频制作复用当前环境实际可用的工具，其能力与权限另行核实。文件存在、构建和安装不证明自然采用或业务效果。

宿主的工具与调度方式可以不同，同一技能的触发条件、修改权限、停止位置、产物与验收要求仍保持一致。项目局部约束优先于全局习惯；本库不自动覆盖个人或项目配置。

### Codex：链接完整安装集合

从仓库根运行以下命令。将 `TASK_DIR` 设置为本次任务的库外目录。也可以在任务目录中通过绝对路径调用构建器，默认产物写入该目录下的 `dist/`。

```sh
python3 -m pip install -r requirements-package.txt
python3 -B scripts/package_skills.py build --output "${TASK_DIR:?请设置任务目录}/dist"
```

构建回执中的目录包含并列的 `skills/`、`lib/`、`packages.json` 和 `bundle.json`。将该目录整体复制到宿主扫描范围之外的新安装版本目录，保留原层级。通用资源在每个安装集合中仅有一份。构建输出保持不可变，node_modules 和集合内的预览构建输出写入安装版本目录。使用共有视觉工具时，先在安装版本的 `lib/components/visual/` 中执行 `npm ci --ignore-scripts`，再核对工具能运行。修改已有页面优先使用项目组件及其构建环境。

安装入口 `~/.agents/skills/507-skills` 链接到准备好的完整安装版本目录。宿主看到的入口形如 `507-skills/skills/507-adapt/SKILL.md`，其 `../../lib/README.md` 可直接定位同一集合的共有资源。不要链接整个源码仓库根目录，其中还包含维护脚本和历史文档；构建集合仅包含清单内的现行技能及资源。

已有安装切换前，记录原链接目标及当前安装版本。先在新目录完成文件指纹、引用和必要运行检查，再通过临时链接原子替换安装入口；目标已被其他工作改变时停止替换。实体目录、未知文件或其他技能入口不得直接覆盖。旧安装保留供恢复使用，恢复时同样核对入口当前归属。

源码保存后，需要重新构建、准备并验证新安装版本，再切换入口才能应用变化。已有会话可能仍持有旧目录信息，切换后用新会话核对发现的名称、数量、实际入口和必要资源。以现行清单核对本库的全部技能，识别归档或同名重复项。其他独立技能继续按各自身份核对。路径检查、宿主发现、自然任务和业务结果分别保留证据。

### Codex：项目级集合的入口定位

如果项目把完整集合放在项目根的 `.agents/skills/507-skills`，并在自然采用试跑中复现首次读取漏掉中间目录，可在该项目的 `AGENTS.md` 写入已核对的路径约定。

> 本项目使用完整目录布局的 507-skills 集合。选中该集合中的技能后，首次读取的路径为本项目根目录下的 `.agents/skills/507-skills/skills/<技能名>/SKILL.md`，将 `<技能名>` 换成本轮技能清单中的实际名称。

用新的会话验证该项目的实际入口和交付。上面的路径适用于这一种项目级布局。

### Antigravity（Gemini）：通过 `skills.json` 显式注册全部技能

Antigravity 全局技能默认只扫描 `~/.gemini/config/skills/` 下一层。若沿用上节的完整集合软链接（`~/.agents/skills/507-skills`，子技能位于其下一级 `skills/<技能名>/SKILL.md`），需通过 `~/.gemini/config/skills.json`（或项目级 `.agents/skills.json`）挂载，且 `entries[].path` 必须写绝对路径（Antigravity 不展开 `~`）。

Antigravity `1.5.21` 起引入了版本化技能目录折叠：若一个目录的所有直接子目录名都形如版本号，会把它视为同一个包的多个版本，只加载 `stable` 或 SemVer 最高版本。本库 25 个目录均以数字加连字符 `507-` 开头（`507-adapt` … `507-work-retro`）；若仅在 `skills.json` 中填写父目录 `.../507-skills/skills`，会被折叠为只加载字典序最高的 `507-work-retro`。

因此，须在 `skills.json` 的 `entries` 中逐一列出全部 25 个单技能目录的绝对路径（或改在已有非数字命名技能的 `~/.gemini/config/skills/` 下逐个建立软链接）。可用以下命令按当前 `$HOME` 生成或更新（请先备份原有 `skills.json`，若其中另有其他独立条目请保留后合并）：

```sh
python3 - <<'PY'
import glob, json, os

base = os.path.join(os.environ["HOME"], ".agents", "skills", "507-skills", "skills")
cfg = os.path.join(os.environ["HOME"], ".gemini", "config", "skills.json")
dirs = sorted(d for d in glob.glob(os.path.join(base, "507-*")) if os.path.isfile(os.path.join(d, "SKILL.md")))
assert len(dirs) == 25, f"Expected 25 skills, got {len(dirs)}"
with open(cfg, "w", encoding="utf-8") as f:
    json.dump({"entries": [{"path": d} for d in dirs]}, f, ensure_ascii=False, indent=2)
    f.write("\n")
PY
```

现有 25 个技能升级版本时，只需按上节原子切换 `~/.agents/skills/507-skills` 软链接即可自动生效；若在仓库中新增、删除或重命名技能，须同步更新 `skills.json` 并在新会话中核对暴露总数与名称。

## 维护与贡献

共有源和打包检查见[技能维护说明](skills/README.md#资源维护与构建)。技能修改遵循[贡献规范](AGENTS.md)；[全局规则示例](templates/AGENTS.global.example.md)可按明确目标参考，不自动覆盖宿主配置。

远端自动检查覆盖集合、共有库与历史工具回归，包含现有UI、布局和检查器测试；具体入口见[检查配置](.github/workflows/tests.yml)。[轻量行为测试方案](doc/40-版本实施方案/2026-11-04-核心技能轻量行为测试方案.md)以完整完成任务为准，技能发现与读取只作诊断；已有首轮限定试用，仍按变化选测，不增加日常固定流程。

贡献方式见[CONTRIBUTING](CONTRIBUTING.md)，安全边界见[SECURITY](SECURITY.md)，版本变更见[CHANGELOG](CHANGELOG.md)，许可见[LICENSE](LICENSE)。提交、推送、安装和发布分别依据具体授权与实际结果。

持续工作主动维护必要本地依据并读回接续，守住只读和对外动作限制。目标、解释与方案可按需采用 5W2H 的观察角度，执行计划 是按需采用的次要能力；技能分层、会话分层和 A/B/C 验收职责分别定义，见[术语表](GLOSSARY.md#会话分层与验收职责)。当前源码更新与已发布版本、宿主安装及行为试用分别成立。
