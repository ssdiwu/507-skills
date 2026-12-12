# 当前技能入口

当前清单包含 **25 个入口（12 个主要技能，13 个次要工作能力）**。`skills/` 是唯一现行技能源码目录。当前版本、能力范围、已知限制与待办见[公开进度](../PROGRESS.md)，历史方案与验证见[历史导航](../doc/历史导航.md)。

主要／次要沿[术语表](../GLOSSARY.md#分层与共有资源)定义：主要技能供用户与 Agent 触发，次要技能主要供 Agent 按内部缺口自动采用、用户无需点名。清楚任务由 Agent 直接采用所需能力，不固定串行调用；全部技能默认模型隐式可见，不表示运行环境权限或宿主已经隐藏次要入口。

## 主要职责

```mermaid
flowchart LR
    root["skills/ · 25 个同级技能目录"]
    root --> primary["主要入口 · 12"]
    root --> secondary["次要能力 · 13"]
    primary --> p1["理解、换视角、目标、方案<br/>507-explain · 507-reframe · 507-what · 507-design"]
    primary --> p2["实现、清理、推进<br/>507-build · 507-clean · 507-track"]
    primary --> p3["创作、适配<br/>507-create · 507-adapt"]
    primary --> p4["项目依据、规则检查、技能设计<br/>507-setup · 507-audit · 507-skill"]
    secondary --> s1["材料、判断、领域概念<br/>507-source-material · 507-case-synthesis · 507-domain-model"]
    secondary --> s2["规格、计划、协作、工单<br/>507-behavior-spec · 507-step-plan · 507-task-dispatch · 507-work-issue"]
    secondary --> s3["功能地图、图解、演示<br/>507-product-map · 507-visual-explain · 507-ui-demo"]
    secondary --> s4["独审、交付、复盘<br/>507-peer-review · 507-version-deliver · 507-work-retro"]
```

图中按角色和产物归组。每个实际技能目录用 `SKILL.md` 说明采用条件、工作动作和完成标准，用 `RESOURCES.md` 声明依赖，用 `agents/openai.yaml` 提供宿主展示信息。有专用方法的技能将其放在自己的 `references/`。例如 `507-track` 有事项推进和状态视图两份专用说明，`507-step-plan` 直接在主文说明计划如何完成。

本库主要技能用 `507-` 加一个英文词，中文展示名用 `507-` 加三个汉字；次要技能用两个英文词，词间用连字符分隔，中文展示名用四个汉字，前缀相同。 例如 `507-audit` 在 `agents/openai.yaml` 显示为「507-转门禁」。调用标识沿用 `SKILL.md` 中的 `name`，例如 `$507-audit`。

| 实际入口 | 独有责任 |
| --- | --- |
| [507-造技能 · 507-skill](507-skill/SKILL.md) | 技能设计、编写与指定技能指令审计 |
| [507-定目标 · 507-what](507-what/SKILL.md) | 目标与关键取舍，主动提出有依据的观点与机会，区分建议和定案 |
| [507-换视角 · 507-reframe](507-reframe/SKILL.md) | 从原话与材料拆解混淆问题，按轻重两档对齐理解或借经核实的专业概念与邻域经验重写问题表述 |
| [507-讲清楚 · 507-explain](507-explain/SKILL.md) | 现有项目、机制或产物理解、证据与陌生项目初识，核对解释前提和有据替代原因 |
| [507-定方案 · 507-design](507-design/SKILL.md) | 目标约束下主动构造方案与替代路径，已有成熟方案直接承接 |
| [507-写代码 · 507-build](507-build/SKILL.md) | 工程实现、修复、局部修改、指定测试及产品界面组件。改动触及关键边界时，识别需要持续成立的条件并在项目中落实可复验的约束 |
| [507-清代码 · 507-clean](507-clean/SKILL.md) | 指定模块的代码与规则清理；先列清单、核行为规格，超过800行先出拆分方案 |
| [507-写作品 · 507-create](507-create/SKILL.md) | 创作、完整成文与指定修订。新想法在判断成形前用案例推敲，有需要时从成稿和手改校准作者口吻 |
| [507-换载体 · 507-adapt](507-adapt/SKILL.md) | 成熟内容换受众、场景与载体，完成实际制作；持续修订多份关联交付时结合工作记录核对漏件与受众路径 |
| [507-推事项 · 507-track](507-track/SKILL.md) | 工作事项发现、整理、推进与原记录更新；局部请求直接处理 |
| [507-立规范 · 507-setup](507-setup/SKILL.md) | 项目工作依据、工作指令审计与导航；局部维护不扩大范围 |
| [507-转门禁 · 507-audit](507-audit/SKILL.md) | 盘点项目有效规则及检查覆盖，按授权落实并验证自动检查 |

## 次要工作能力

| 实际入口 | 独立结果 |
| --- | --- |
| [507-界面演示 · 507-ui-demo](507-ui-demo/SKILL.md) | 从产品动作、结果和参考画面制作静态图、功能卡片或模拟操作短动画，交回可编辑场景、目标实物和检查记录 |
| [507-领域建模 · 507-domain-model](507-domain-model/SKILL.md) | 构建或校准领域概念、词义、边界与关系，以场景检验并按原授权维护项目文档；结果返回原任务 |
| [507-归纳研判 · 507-case-synthesis](507-case-synthesis/SKILL.md) | 从访谈、反馈或问题记录中形成有证据的判断，说明分组对优先级、处理方式或待查事项的影响 |
| [507-执行计划 · 507-step-plan](507-step-plan/SKILL.md) | 为当前任务的执行者安排交付步骤、依赖、验证与恢复。给读者使用的清单和提纲沿成文任务交付。 |
| [507-图解表达 · 507-visual-explain](507-visual-explain/SKILL.md) | 有依据的状态图、时序图、关系图、比较表与配套说明；不代替产品证据地图或业务验证 |
| [507-行为规格 · 507-behavior-spec](507-behavior-spec/SKILL.md) | PRD、行为与验收规格 |
| [507-功能地图 · 507-product-map](507-product-map/SKILL.md) | 指定功能的交互点及关系，同对象设计／实现／运行证据与可探索地图 |
| [507-独立审查 · 507-peer-review](507-peer-review/SKILL.md) | 独立只读审查，含指定提示与指令审计 |
| [507-软件工单 · 507-work-issue](507-work-issue/SKILL.md) | 可独立接手的调查／执行工单；只起草也整理依据、下一动作与推进条件 |
| [507-协同派工 · 507-task-dispatch](507-task-dispatch/SKILL.md) | 依赖、并行隔离与集成 |
| [507-版本交付 · 507-version-deliver](507-version-deliver/SKILL.md) | PR表达与授权版本交付 |
| [507-工程复盘 · 507-work-retro](507-work-retro/SKILL.md) | 复盘与工具化建议 |
| [507-整理材料 · 507-source-material](507-source-material/SKILL.md) | 整理指定资料的来源、身份、重复与支持范围，或按请求组织已有知识入口 |

明确故障、成熟稿、充分规格和已有任务图可直接进入相应能力；不因技能存在重跑what、explain、design 或 step-plan或全链。三组分工见[术语表](../GLOSSARY.md#会话分层与验收职责)：技能身份不决定会话角色，B 复用任务能力，C 用 peer-review 独立核验。技能缺失可按同一合同直接工作，独立审查仍须另一执行者。

工单只起草时直接采用507-work-issue主文的正文组织方法，调查态保留关键未知并给证据动作和推进条件；行为、范围、依赖与验收充分后才作为ready交接。平台参考只在对应动作已获授权时读取，不把正文组织挂在平台许可之后。

## 常见任务的直接入口

| 任务 | 采用方式 |
| --- | --- |
| 实现功能、修 bug、局部修改或只跑测试 | build 沿已有需求和方案直接处理。行为不变重构先取得改前基线，修复保留复现、根因和原动作复验。复测按有效要求区分缺陷、改进、符合预期与证据不足，完成授权内必要取证。只跑测试以分类报告为终点 |
| 大扫除、去死代码／重复逻辑或清理旧规则 | clean 限定读取与修改范围，先交清单；重构前沿用或补齐现行行为规格，behavior-spec补齐依据后回到原清理项；只读请求不改文件，超过800行先交拆分方案 |
| 了解可定位的陌生项目 | explain 自主建立必要全貌并核对代表路径；交互地图只在确有需要时使用 |
| 纠正跑偏理解、质疑结论或借专业视角重写问题 | reframe 轻档直接确认修正理解或退回白话，重档拆混淆问题、借经打开核实的专业概念与邻域做法重写可执行的问题表述；目标取舍交 what，项目术语校准交 domain-model |
| 构建领域模型或解决影响当前任务的语义冲突 | domain-model 明确概念及适用业务范围，用场景检验关系和约束；what、design、behavior-spec、build 按需采用，查词与沿充分定义执行不重开建模 |
| 审计提示、工作指令或技能 | setup承接项目工作指令，507-skill承接技能演进，clean承接规则清理审计，peer-review承接独立只读审查；按需采用共有方法，核宿主和实际模型，不固定串行 |
| 找出项目规则的自动检查缺口 | audit 核规则来源、有效范围和现有覆盖；授权实施时落实并验证，内容判断与独立审查保留各自责任 |
| 识别技能提升空间与优化方向 | 507-skill按需从速度、高度、深度、广度选择方向，并核方法读取、实际动作与反馈；已有方向和小任务直接继续，不固定走完四维，用相称观察验证改善 |
| 基于外部技能设计能力或检查路径 | 507-skill 先核原技能的触发与交付。首轮写清建议层级或落点及借用范围，点名一条规则及复用已有工具时也说明落点。编写时按实际执行分支写清动作、失败停点和交回证据 |
| 初始化仓库或维护文档导航 | setup 按范围建立或维护项目依据；behavior-spec维护现行行为与验收，work-issue维护软件工单和跟进；局部导航直接处理，不串成固定流程 |
| 整理材料、成文或换载体 | 材料确需独立核身份时用 source-material。成文、重写论证及局部润色用 create，成熟内容换受众或载体用 adapt。两者按读者用途安排正文与依据，培训保留使用判断，多页作品核主线和跨页呈现，有指定参考时对照实际成品。 |
| 找产品界面组件 | build 按需读取[包内组件方法](507-build/references/component-reuse.md)；只查不改，已知可用直接采用，没有适用组件且有多个确定使用位置才抽取并迁移，单处留在原地 |
| 制作产品界面展示 | ui-demo 承接静态功能卡片或模拟操作短动画；沿已有产品与内容制作并检查，真实功能、操作录制和完整视频沿原任务 |
| 把复杂关系表达清楚 | visual-explain 按理解动作选择图、表和说明，复用已有材料；简单事实不建图，图解不增加业务操作或资料库写权 |
| 梳理功能与实际操作证据 | product-map 对齐交互点、关系及设计／实现／运行证据；普通实现不强制建图 |
| 推进已有工作或安排协作 | track 持有本次事项与推进结果；需要协作时按需采用 task-dispatch，工程、创作和研究也可直接采用它 |
| 核对已约定的本地交付 | track 运行只读检查器，按逐项状态报告证据已满足、缺项或等待等结果 |

create、adapt 和 visual-explain 新建独立离线阅读页时，按内容和读者要完成的动作组织页面，并打开成品核对。修改已有页面时优先复用项目组件，在原入口验证。见[阅读页方法](../lib/methods/design/reading-page.md)。

资源路径统一按[共有资源合同](../lib/README.md#定位和依赖)从链接所在文档的真实位置解析。共有呈现代码、范例、播放器与检查工具统一在 lib 维护，ui-demo 不保留单独维护源。本地发现入口连接用途、状态、实际接口与预览；ui-demo按结构选范例，外部场景在统一导出前检查类型，不把检查通过称为业务接通。真实产品组件由 build 在目标项目内复用。完整关系见[逐技能资源表](../lib/catalog/skill-resource-map.md)，选用与运行见[共有图解组件](../lib/components/visual/visual-components.md)。旧 `507-component` 的历史身份保持不变。

## 资源维护与构建

[共有资源库](../lib/README.md)分开说明方法、执行代码、运行资源、工具说明、设计参考与名称索引。每技能精确文件和依赖以自己的 `RESOURCES.md` 为准，[packages.json](../packages.json)只保留身份与声明位置及共有文件总清单，[catalog/catalog.json](../lib/catalog/catalog.json)对账共有资源消费者；[逐技能资源表](../lib/catalog/skill-resource-map.md)从这些维护源生成，不另维护调用清单。

共有源修改后直接检查实际消费者，不再生成或同步副本。入口合同或旧名处置改变时，按[名称索引说明](../lib/components/tools/projections/library-view.md)先生成并核对索引，再检查集合。名称查询只返回声明，不执行技能或证明宿主已启用。

首次在新的 Python 环境运行 `check` 或 `build`，先从仓库根执行 `python3 -m pip install -r requirements-package.txt`，安装与 CI 同版本的 Markdown 解析器。

每完成一个技能修改，在实际修改的仓库根必须运行独立检查；失败修复后重跑，不能运行则如实报告，未通过不声称完成。该命令检查全部现行技能，不要求每次打包：

```sh
python3 -B scripts/package_skills.py check
```

声明或职责变化后生成关系表并核对；按变化运行相应回归。只有需要分发、归档或验证交付集合时才 build：

```sh
python3 -B scripts/resource_map.py
python3 -B scripts/resource_map.py --check
python3 -B -m unittest discover -s tests -v
python3 -B -m unittest discover -s lib/components/tools/tests -v
```

从仓库根打包前，将 `TASK_DIR` 设为本次任务的库外目录，然后执行 `python3 -B scripts/package_skills.py build --output "${TASK_DIR:?请设置任务目录}/dist"`。

`check` 直接读取各技能的 `RESOURCES.md`，核对身份、文件多缺、技能与共有库的显式依赖、引用边界、禁止私有执行资源和共有副本、源文件与索引。它也会核对[应用地图](../lib/components/tools/projections/library-view.md#从源码导出本地技能应用地图)的分组和每个共有方法的采用条件。缺项或重复归组须先修正对应维护源。`build` 生成含 `skills/` 和一份 `lib/` 的不可变集合。

包检查按 Markdown 语义提取技能文档、共有库文档及维护文档中的链接和图片，验证相对路径指向集合内已有文件。它检查根目录的 `AGENTS.md`、`README.md`、`CONTRIBUTING.md`、`SECURITY.md`、`PRODUCT.md`、`DESIGN.md`、`GLOSSARY.md`、`CHANGELOG.md`、`PROGRESS.md`，以及 `skills/README.md`、`lib/README.md`、`doc/README.md`、`spec/README.md`、两份现行规格、维护钩子说明、架构与运行资料、独立审计记录和决策档案；另外自动发现项目自有非归档目录中的 `AGENTS.md` 与 `CLAUDE.md`，只排除 `doc/20-能力参考` 内已标识的 `upstream-*` 上游镜像。缺失或越界时，报错给出文档和链接开始的行号，引用式链接报使用处。外部网址与页内锚点跳过。

build 在写入前执行同一 check，实际共有链接漏登 uses、私有实现或缺失依赖会阻止交付；入口回归同时验证没有新增交付且已有包不变。这里验证结构，不执行 TypeScript 编译或裁决图解语义；上述测试、类型检查与目标文件的独立内容／视觉验收仍按变更范围完成。聊天交付并非由构建器自动门控，须明确报告实际调用的检查入口和未覆盖。

可选的宿主适配见[Codex 维护钩子说明](../scripts/codex-maintenance-hooks.md)：现仅保留结束一致性检查的未启用候选，采用依据尚未确认；副本编辑保护已撤除。仓库只提供未启用的示例，不自动配置宿主、生成索引、同步、构建或安装；未启用时继续使用上述维护流程。

GitHub Actions 先用 Gitleaks 扫描当前检出提交可达的提交历史，再在 Python 3.10、3.12 上执行 `check`、`tests` 和 `lib/components/tools/tests`，最后从固定提交隔离运行[历史专项回归](../scripts/test_all.py)。CI 通过只证明这些检查覆盖的包一致性、凭据模式扫描和脚本行为，不证明仓库没有其他类型的私密材料，也不证明宿主发现、自然采用或业务效果。

## 能力与验证边界

入口和资源已实现，不等于每个自然任务都已稳定采用。离线 HTML 与 PNG、PPTX、音频或视频分别核验；源码检查、实际操作、独立审查、安装发现与人的接受保留各自证据。

自然采用试跑遇到入口读取失败时，按[验证与演进](507-skill/references/replay.md)核对宿主发现、模型收到的入口和实际首次读取。

公开能力范围、已知限制与待办在[PROGRESS](../PROGRESS.md)维护；可公开的历史结论见[历史导航](../doc/历史导航.md)，本机安装、试验过程与临时交接留在库外。历史测试命令和已发布专项能力仍保留在原版本记录中，不作为本清单的默认执行流程。
