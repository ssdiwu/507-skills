# 技能职责与共有库直接依赖

本表由现行入口合同、packages.json 身份登记和每技能 RESOURCES.md 资源声明生成。所有技能目录只保留职责、采用条件、交付标准、专用文字方法和元数据；执行代码、共有方法、React 组件、范例与运行工具只在 lib 存在一份。技能集合按 skills/ 与 lib/ 并列布局使用，禁止生成共有资源副本。

各列按用途统计声明文件。工具列统计交付工具，库维护测试列标明维护共有库时需要回归的技能。每项声明在合计中只计一次。点击技能名查看明细。

| 技能 | 独有职责 | 方法 | 工具 | 界面组件 | 库务资料 | 库维护测试 | 合计 |
| --- | --- |  ---: | ---: | ---: | ---: | ---: | ---: |
| [507-skill](#507-skill) | 造技能：规划、编写、重构或审计技能体系、触发描述与共有资源，核对使用场景和消费者并完成验证。 | 12 | 3 | 0 | 3 | 1 | 19 |
| [507-what](#507-what) | 定目标：想法还没定，需判断值不值得做、先解决谁的什么问题或本次做到哪一步时，提出有依据的建议，厘清范围与成功标准。 | 9 | 0 | 0 | 1 | 0 | 10 |
| [507-reframe](#507-reframe) | 换视角：重新审视一句判断，把混在一起的原因、观察和假设改写成能接着查的问题。 | 4 | 0 | 0 | 1 | 0 | 5 |
| [507-track](#507-track) | 推事项：接班、插问后续办、按交付单逐件复核同事意见，修正确有错误的实物。 | 7 | 10 | 4 | 2 | 1 | 24 |
| [507-explain](#507-explain) | 讲清楚：刚接手项目想了解它做什么、从哪入手，或要解释现有机制、界面提示与实际结果为何有差异时，只读追查并给出依据。 | 15 | 0 | 0 | 1 | 0 | 16 |
| [507-design](#507-design) | 定方案：选开发或交付路径、比较可行做法、代价和验法，给出推荐。 | 17 | 2 | 0 | 1 | 0 | 20 |
| [507-create](#507-create) | 写作品：从口述、讨论或旧稿写实践分享、个人回顾、文章、邮件、可直接转发的短消息、通知或讲稿。 | 26 | 9 | 0 | 1 | 0 | 36 |
| [507-behavior-spec](#507-behavior-spec) | 行为规格：要把定案、例外或清理时需保留的行为写入新旧验收规格时，将产品需求文档或验收标准交回原任务。 | 9 | 0 | 0 | 1 | 0 | 10 |
| [507-build](#507-build) | 写代码：修复显示或计算错误、补齐同一故障漏改的入口、实现功能、修改界面或只跑指定测试。 | 13 | 5 | 3 | 2 | 1 | 24 |
| [507-clean](#507-clean) | 做清理：判断存量内容该删、合并、迁移、提炼还是保留，精简文档、规格、规则、进度页和长讨论交接稿。 | 4 | 2 | 0 | 1 | 0 | 7 |
| [507-peer-review](#507-peer-review) | 独立审查：由未参与实施者按约定和实物只读判断能否放行，复核成品、流程、代码与接口，也审代笔稿的归属与读者可能产生的误解，核对修订前后的差异，交回能否验收、决定性证据与缺口，返回原任务。 | 9 | 8 | 0 | 1 | 0 | 18 |
| [507-work-issue](#507-work-issue) | 软件工单：需要起草或原位更新缺陷单、调查单、开发工单，或核对改版后的截图和原型是否仍支持工单、让同事接手现有问题单时，交付别人可独立接手的正文、当前状态和下一步依据并返回原任务。 | 6 | 0 | 0 | 1 | 0 | 7 |
| [507-task-dispatch](#507-task-dispatch) | 协同派工：需要主动并行、独立构思、交接目标或整合多组交件时，交回分工安排或从最终入口核实过的成品。 | 12 | 8 | 4 | 3 | 1 | 28 |
| [507-version-deliver](#507-version-deliver) | 版本交付：按约定交付新版文件或离线包，拟 PR 或发布说明，按授权提交、推送、合并或发布，交回实物或渠道结果。 | 8 | 3 | 0 | 2 | 0 | 13 |
| [507-work-retro](#507-work-retro) | 工程复盘：复盘工程尝试或交付失败、追查为何检查通过仍不可用并提炼防复发措施时，交付有证据的复盘结论并返回原任务。 | 7 | 0 | 0 | 1 | 0 | 8 |
| [507-source-material](#507-source-material) | 整理材料：核对来源与支持范围，查清实践记录、截图与转发的来历，理清多份资料各自怎么用、还缺哪几项，交回可用材料与缺口。 | 7 | 0 | 0 | 1 | 0 | 8 |
| [507-adapt](#507-adapt) | 换载体：把同一份定稿分成各自能转发的提醒、文字卡或讲义，也用于修订、重排、重设计或压缩演示稿、课件、刊物、文档和设计稿。 | 16 | 11 | 4 | 2 | 1 | 34 |
| [507-setup](#507-setup) | 立规范：修正文档入口、链接或章节锚点，建立或维护 AGENTS、README 和项目依据，整理权威来源。 | 4 | 2 | 0 | 2 | 0 | 8 |
| [507-audit](#507-audit) | 转门禁：判断自动检查能否拦住违规、替换测试是否漏掉旧行为，盘点现行规则与检查缺口，按授权建立静态检查、测试或持续集成门禁。 | 1 | 0 | 0 | 1 | 0 | 2 |
| [507-product-map](#507-product-map) | 功能地图：梳理交互关系，或按记录核对地图中入口、去向和往返覆盖时，将可探索地图或指定的核查结果交回原任务。 | 5 | 6 | 4 | 2 | 1 | 18 |
| [507-step-plan](#507-step-plan) | 执行计划：方案已定，需要安排实施次序、独立准备、切换条件与失败恢复时，交付执行者可照做的计划并返回原任务。 | 7 | 0 | 0 | 1 | 0 | 8 |
| [507-visual-explain](#507-visual-explain) | 图解表达：需要按记录画 Mermaid 时序图、状态图、关系图，或用同条件对比表说明选项差异时，交付图表与必要说明并返回原任务。 | 5 | 3 | 3 | 2 | 1 | 14 |
| [507-ui-demo](#507-ui-demo) | 界面演示：需要用静态界面卡、可编辑示意图或带光标的短动画展示操作及当前状态时，交付可编辑场景与目标实物并返回原任务。 | 8 | 4 | 4 | 4 | 1 | 21 |
| [507-domain-model](#507-domain-model) | 领域建模：需要判断两个状态能否合并、同义词是否等价或厘清对象关系时，交付可用的概念、关系与约束并返回原任务。 | 5 | 0 | 0 | 1 | 0 | 6 |
| [507-case-synthesis](#507-case-synthesis) | 归纳研判：围绕当前决定处理多份访谈、反馈或问题记录，需要合并转发、辨认独立事件并排列处理优先级时，交付分组、优先级与待查项并返回原任务。 | 3 | 0 | 0 | 1 | 0 | 4 |

## 统一分工

- create 负责作品内容和作者表达，adapt 负责受众与载体，visual-explain 负责图解关系与理解路径。新建独立阅读页采用[阅读页方法](../methods/design/reading-page.md)，修改已有页面优先复用项目组件。
- ui-demo 负责产品识别、构图和动作编排。
- track 和 task-dispatch 校验过程记录，再按[任务页方法](../methods/design/task-page.md)组织页面。product-map 校验交互与证据记录，再按[地图页方法](../methods/design/product-map-page.md)组织页面。共有 React 渲染器继续承接已有生成页。
- build 负责真实产品行为，按目标项目和本次参考选择界面实现。
- peer-review 独立核对职责、直接依赖、实际效果与未覆盖范围。


## 507-skill

[技能说明](../../skills/507-skill/SKILL.md) · [资源声明](../../skills/507-skill/RESOURCES.md)

### 方法（12）

- 指引 · [methods/evidence-and-decisions/alternatives.md](../methods/evidence-and-decisions/alternatives.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/writing/clear-expression.md](../methods/writing/clear-expression.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/evidence-and-decisions/external-research.md](../methods/evidence-and-decisions/external-research.md)
- 指引 · [methods/collaboration/prompt-instruction-audit.md](../methods/collaboration/prompt-instruction-audit.md)
- 指引 · [methods/evidence-and-decisions/question-frontier.md](../methods/evidence-and-decisions/question-frontier.md)
- 指引 · [methods/collaboration/skill-entry-resolution.md](../methods/collaboration/skill-entry-resolution.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 工具（3）

- 使用说明 · [components/tools/projections/library-view.md](../components/tools/projections/library-view.md)
- 执行文件 · [components/tools/projections/library_view.py](../components/tools/projections/library_view.py)
- 执行文件 · [components/visual/scripts/render-artifact.mjs](../components/visual/scripts/render-artifact.mjs)

### 库务资料（3）

- 导航 · [README.md](../README.md)
- 登记与溯源 · [catalog/registry/library-map.json](../catalog/registry/library-map.json)
- 登记与溯源 · [catalog/registry/skill-entry-index.md](../catalog/registry/skill-entry-index.md)

### 库维护测试（1）

- 回归测试 · [components/visual/scripts/ui.test.mjs](../components/visual/scripts/ui.test.mjs)

## 507-what

[技能说明](../../skills/507-what/SKILL.md) · [资源声明](../../skills/507-what/RESOURCES.md)

### 方法（9）

- 指引 · [methods/evidence-and-decisions/alternatives.md](../methods/evidence-and-decisions/alternatives.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/writing/clear-expression.md](../methods/writing/clear-expression.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/evidence-and-decisions/question-frontier.md](../methods/evidence-and-decisions/question-frontier.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-reframe

[技能说明](../../skills/507-reframe/SKILL.md) · [资源声明](../../skills/507-reframe/RESOURCES.md)

### 方法（4）

- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/evidence-and-decisions/external-research.md](../methods/evidence-and-decisions/external-research.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-track

[技能说明](../../skills/507-track/SKILL.md) · [资源声明](../../skills/507-track/RESOURCES.md)

### 方法（7）

- 指引 · [methods/design/task-page.md](../methods/design/task-page.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/collaboration/task-coordination.md](../methods/collaboration/task-coordination.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 工具（10）

- 使用说明 · [components/tools/checks/delivery-check.md](../components/tools/checks/delivery-check.md)
- 执行文件 · [components/tools/checks/delivery_check.py](../components/tools/checks/delivery_check.py)
- 执行文件 · [components/tools/export/react_export.py](../components/tools/export/react_export.py)
- 执行文件 · [components/tools/checks/state_diff.py](../components/tools/checks/state_diff.py)
- 使用说明 · [components/tools/projections/task-view.md](../components/tools/projections/task-view.md)
- 执行文件 · [components/tools/projections/task_view.py](../components/tools/projections/task_view.py)
- 运行配置 · [components/visual/package.json](../components/visual/package.json)
- 执行文件 · [components/visual/scripts/component-library.mjs](../components/visual/scripts/component-library.mjs)
- 执行文件 · [components/visual/scripts/render-artifact.mjs](../components/visual/scripts/render-artifact.mjs)
- 执行文件 · [components/tools/projections/work_view.py](../components/tools/projections/work_view.py)

### 界面组件（4）

- 接入说明 · [components/visual/visual-components.md](../components/visual/visual-components.md)
- 接入说明 · [components/visual/visual-runtime.md](../components/visual/visual-runtime.md)
- 示例 · [components/visual/scenes/examples/record-browser/index.tsx](../components/visual/scenes/examples/record-browser/index.tsx)
- 示例 · [components/visual/scenes/examples/record-browser/records.css](../components/visual/scenes/examples/record-browser/records.css)

### 库务资料（2）

- 导航 · [README.md](../README.md)
- 导航 · [components/visual/catalog.json](../components/visual/catalog.json)

### 库维护测试（1）

- 回归测试 · [components/visual/scripts/component-library.test.mjs](../components/visual/scripts/component-library.test.mjs)

## 507-explain

[技能说明](../../skills/507-explain/SKILL.md) · [资源声明](../../skills/507-explain/RESOURCES.md)

### 方法（15）

- 指引 · [methods/evidence-and-decisions/alternatives.md](../methods/evidence-and-decisions/alternatives.md)
- 指引 · [methods/engineering/architecture-candidates.md](../methods/engineering/architecture-candidates.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/writing/clear-expression.md](../methods/writing/clear-expression.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/writing/explanation-progression.md](../methods/writing/explanation-progression.md)
- 指引 · [methods/evidence-and-decisions/external-research.md](../methods/evidence-and-decisions/external-research.md)
- 指引 · [methods/design/media-study.md](../methods/design/media-study.md)
- 指引 · [methods/engineering/probe-lifecycle.md](../methods/engineering/probe-lifecycle.md)
- 指引 · [methods/evidence-and-decisions/question-frontier.md](../methods/evidence-and-decisions/question-frontier.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/design/visual-understanding.md](../methods/design/visual-understanding.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-design

[技能说明](../../skills/507-design/SKILL.md) · [资源声明](../../skills/507-design/RESOURCES.md)

### 方法（17）

- 指引 · [methods/evidence-and-decisions/alternatives.md](../methods/evidence-and-decisions/alternatives.md)
- 指引 · [methods/engineering/architecture-candidates.md](../methods/engineering/architecture-candidates.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/engineering/behavior-preserving-change.md](../methods/engineering/behavior-preserving-change.md)
- 指引 · [methods/writing/clear-expression.md](../methods/writing/clear-expression.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/engineering/engineering-evidence.md](../methods/engineering/engineering-evidence.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/evidence-and-decisions/external-research.md](../methods/evidence-and-decisions/external-research.md)
- 指引 · [methods/engineering/interaction-map.md](../methods/engineering/interaction-map.md)
- 指引 · [methods/engineering/probe-lifecycle.md](../methods/engineering/probe-lifecycle.md)
- 指引 · [methods/evidence-and-decisions/question-frontier.md](../methods/evidence-and-decisions/question-frontier.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/design/visual-direction.md](../methods/design/visual-direction.md)
- 指引 · [methods/design/visual-understanding.md](../methods/design/visual-understanding.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 工具（2）

- 使用说明 · [components/tools/checks/delivery-check.md](../components/tools/checks/delivery-check.md)
- 执行文件 · [components/tools/checks/delivery_check.py](../components/tools/checks/delivery_check.py)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-create

[技能说明](../../skills/507-create/SKILL.md) · [资源声明](../../skills/507-create/RESOURCES.md)

### 方法（26）

- 指引 · [methods/design/guides/apple-interaction.md](../methods/design/guides/apple-interaction.md)
- 指引 · [methods/design/guides/artifact-prompts.md](../methods/design/guides/artifact-prompts.md)
- 指引 · [methods/design/guides/containers-and-motion.md](../methods/design/guides/containers-and-motion.md)
- 指引 · [methods/design/guides/interaction-detail.md](../methods/design/guides/interaction-detail.md)
- 指引 · [methods/design/guides/target-design.md](../methods/design/guides/target-design.md)
- 指引 · [methods/evidence-and-decisions/alternatives.md](../methods/evidence-and-decisions/alternatives.md)
- 指引 · [methods/writing/artifact-contract.md](../methods/writing/artifact-contract.md)
- 指引 · [methods/design/reading-page.md](../methods/design/reading-page.md)
- 指引 · [methods/writing/author-and-source.md](../methods/writing/author-and-source.md)
- 指引 · [methods/writing/author-interview.md](../methods/writing/author-interview.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/writing/clear-expression.md](../methods/writing/clear-expression.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/writing/explanation-progression.md](../methods/writing/explanation-progression.md)
- 指引 · [methods/evidence-and-decisions/external-research.md](../methods/evidence-and-decisions/external-research.md)
- 指引 · [methods/engineering/interaction.md](../methods/engineering/interaction.md)
- 指引 · [methods/design/media-production.md](../methods/design/media-production.md)
- 指引 · [methods/design/media-study.md](../methods/design/media-study.md)
- 指引 · [methods/evidence-and-decisions/question-frontier.md](../methods/evidence-and-decisions/question-frontier.md)
- 指引 · [methods/collaboration/task-coordination.md](../methods/collaboration/task-coordination.md)
- 指引 · [methods/writing/title-promises.md](../methods/writing/title-promises.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/design/visual-direction.md](../methods/design/visual-direction.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 工具（9）

- 使用说明 · [components/tools/export/artifact-receipt.md](../components/tools/export/artifact-receipt.md)
- 执行文件 · [components/tools/export/artifact_receipt.py](../components/tools/export/artifact_receipt.py)
- 执行文件 · [components/tools/checks/check_prose.py](../components/tools/checks/check_prose.py)
- 执行文件 · [components/tools/checks/check_spoken.py](../components/tools/checks/check_spoken.py)
- 执行文件 · [components/tools/checks/check_verbatim.py](../components/tools/checks/check_verbatim.py)
- 使用说明 · [components/tools/checks/pptx-diff.md](../components/tools/checks/pptx-diff.md)
- 执行文件 · [components/tools/checks/pptx_diff.py](../components/tools/checks/pptx_diff.py)
- 使用说明 · [components/tools/export/media-adapters.md](../components/tools/export/media-adapters.md)
- 使用说明 · [components/tools/checks/text-checks.md](../components/tools/checks/text-checks.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-behavior-spec

[技能说明](../../skills/507-behavior-spec/SKILL.md) · [资源声明](../../skills/507-behavior-spec/RESOURCES.md)

### 方法（9）

- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/engineering/engineering-evidence.md](../methods/engineering/engineering-evidence.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/engineering/interaction-map.md](../methods/engineering/interaction-map.md)
- 指引 · [methods/evidence-and-decisions/question-frontier.md](../methods/evidence-and-decisions/question-frontier.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-build

[技能说明](../../skills/507-build/SKILL.md) · [资源声明](../../skills/507-build/RESOURCES.md)

### 方法（13）

- 指引 · [methods/design/guides/apple-interaction.md](../methods/design/guides/apple-interaction.md)
- 指引 · [methods/design/guides/containers-and-motion.md](../methods/design/guides/containers-and-motion.md)
- 指引 · [methods/design/guides/interaction-detail.md](../methods/design/guides/interaction-detail.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/engineering/behavior-preserving-change.md](../methods/engineering/behavior-preserving-change.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/engineering/engineering-evidence.md](../methods/engineering/engineering-evidence.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/engineering/interaction.md](../methods/engineering/interaction.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/design/visual-direction.md](../methods/design/visual-direction.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 工具（5）

- 使用说明 · [components/tools/checks/check-run.md](../components/tools/checks/check-run.md)
- 执行文件 · [components/tools/checks/check_run.py](../components/tools/checks/check_run.py)
- 运行配置 · [components/visual/package.json](../components/visual/package.json)
- 执行文件 · [components/visual/scripts/component-library.mjs](../components/visual/scripts/component-library.mjs)
- 执行文件 · [components/visual/scripts/render-artifact.mjs](../components/visual/scripts/render-artifact.mjs)

### 界面组件（3）

- 接入说明 · [components/visual/visual-runtime.md](../components/visual/visual-runtime.md)
- 示例 · [components/visual/scenes/examples/record-browser/index.tsx](../components/visual/scenes/examples/record-browser/index.tsx)
- 示例 · [components/visual/scenes/examples/record-browser/records.css](../components/visual/scenes/examples/record-browser/records.css)

### 库务资料（2）

- 导航 · [README.md](../README.md)
- 导航 · [components/visual/catalog.json](../components/visual/catalog.json)

### 库维护测试（1）

- 回归测试 · [components/visual/scripts/component-library.test.mjs](../components/visual/scripts/component-library.test.mjs)

## 507-clean

[技能说明](../../skills/507-clean/SKILL.md) · [资源声明](../../skills/507-clean/RESOURCES.md)

### 方法（4）

- 指引 · [methods/engineering/behavior-preserving-change.md](../methods/engineering/behavior-preserving-change.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/collaboration/prompt-instruction-audit.md](../methods/collaboration/prompt-instruction-audit.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 工具（2）

- 执行文件 · [components/tools/checks/branch_inventory.py](../components/tools/checks/branch_inventory.py)
- 执行文件 · [components/tools/checks/workspace_inventory.py](../components/tools/checks/workspace_inventory.py)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-peer-review

[技能说明](../../skills/507-peer-review/SKILL.md) · [资源声明](../../skills/507-peer-review/RESOURCES.md)

### 方法（9）

- 指引 · [methods/writing/artifact-contract.md](../methods/writing/artifact-contract.md)
- 指引 · [methods/writing/author-and-source.md](../methods/writing/author-and-source.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/engineering/engineering-evidence.md](../methods/engineering/engineering-evidence.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/engineering/interaction-map.md](../methods/engineering/interaction-map.md)
- 指引 · [methods/collaboration/prompt-instruction-audit.md](../methods/collaboration/prompt-instruction-audit.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)

### 工具（8）

- 使用说明 · [components/tools/checks/check-run.md](../components/tools/checks/check-run.md)
- 执行文件 · [components/tools/checks/check_run.py](../components/tools/checks/check_run.py)
- 执行文件 · [components/tools/checks/check_verbatim.py](../components/tools/checks/check_verbatim.py)
- 使用说明 · [components/tools/checks/pptx-diff.md](../components/tools/checks/pptx-diff.md)
- 执行文件 · [components/tools/checks/pptx_diff.py](../components/tools/checks/pptx_diff.py)
- 执行文件 · [components/tools/export/artifact_receipt.py](../components/tools/export/artifact_receipt.py)
- 使用说明 · [components/tools/export/artifact-receipt.md](../components/tools/export/artifact-receipt.md)
- 使用说明 · [components/tools/checks/text-checks.md](../components/tools/checks/text-checks.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-work-issue

[技能说明](../../skills/507-work-issue/SKILL.md) · [资源声明](../../skills/507-work-issue/RESOURCES.md)

### 方法（6）

- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-task-dispatch

[技能说明](../../skills/507-task-dispatch/SKILL.md) · [资源声明](../../skills/507-task-dispatch/RESOURCES.md)

### 方法（12）

- 指引 · [methods/design/task-page.md](../methods/design/task-page.md)
- 指引 · [methods/evidence-and-decisions/alternatives.md](../methods/evidence-and-decisions/alternatives.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/writing/clear-expression.md](../methods/writing/clear-expression.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/collaboration/skill-entry-resolution.md](../methods/collaboration/skill-entry-resolution.md)
- 指引 · [methods/collaboration/task-coordination.md](../methods/collaboration/task-coordination.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/design/visual-understanding.md](../methods/design/visual-understanding.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 工具（8）

- 使用说明 · [components/tools/projections/library-view.md](../components/tools/projections/library-view.md)
- 执行文件 · [components/tools/projections/library_view.py](../components/tools/projections/library_view.py)
- 执行文件 · [components/tools/export/react_export.py](../components/tools/export/react_export.py)
- 使用说明 · [components/tools/projections/task-view.md](../components/tools/projections/task-view.md)
- 执行文件 · [components/tools/projections/task_view.py](../components/tools/projections/task_view.py)
- 运行配置 · [components/visual/package.json](../components/visual/package.json)
- 执行文件 · [components/visual/scripts/component-library.mjs](../components/visual/scripts/component-library.mjs)
- 执行文件 · [components/visual/scripts/render-artifact.mjs](../components/visual/scripts/render-artifact.mjs)

### 界面组件（4）

- 接入说明 · [components/visual/visual-components.md](../components/visual/visual-components.md)
- 接入说明 · [components/visual/visual-runtime.md](../components/visual/visual-runtime.md)
- 示例 · [components/visual/scenes/examples/record-browser/index.tsx](../components/visual/scenes/examples/record-browser/index.tsx)
- 示例 · [components/visual/scenes/examples/record-browser/records.css](../components/visual/scenes/examples/record-browser/records.css)

### 库务资料（3）

- 导航 · [README.md](../README.md)
- 导航 · [components/visual/catalog.json](../components/visual/catalog.json)
- 登记与溯源 · [catalog/registry/skill-entry-index.md](../catalog/registry/skill-entry-index.md)

### 库维护测试（1）

- 回归测试 · [components/visual/scripts/component-library.test.mjs](../components/visual/scripts/component-library.test.mjs)

## 507-version-deliver

[技能说明](../../skills/507-version-deliver/SKILL.md) · [资源声明](../../skills/507-version-deliver/RESOURCES.md)

### 方法（8）

- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/writing/clear-expression.md](../methods/writing/clear-expression.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/collaboration/skill-entry-resolution.md](../methods/collaboration/skill-entry-resolution.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 工具（3）

- 执行文件 · [components/tools/checks/branch_inventory.py](../components/tools/checks/branch_inventory.py)
- 使用说明 · [components/tools/projections/library-view.md](../components/tools/projections/library-view.md)
- 执行文件 · [components/tools/projections/library_view.py](../components/tools/projections/library_view.py)

### 库务资料（2）

- 导航 · [README.md](../README.md)
- 登记与溯源 · [catalog/registry/skill-entry-index.md](../catalog/registry/skill-entry-index.md)

## 507-work-retro

[技能说明](../../skills/507-work-retro/SKILL.md) · [资源声明](../../skills/507-work-retro/RESOURCES.md)

### 方法（7）

- 指引 · [methods/evidence-and-decisions/alternatives.md](../methods/evidence-and-decisions/alternatives.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-source-material

[技能说明](../../skills/507-source-material/SKILL.md) · [资源声明](../../skills/507-source-material/RESOURCES.md)

### 方法（7）

- 指引 · [methods/writing/author-and-source.md](../methods/writing/author-and-source.md)
- 指引 · [methods/writing/author-interview.md](../methods/writing/author-interview.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/evidence-and-decisions/external-research.md](../methods/evidence-and-decisions/external-research.md)
- 指引 · [methods/design/media-study.md](../methods/design/media-study.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-adapt

[技能说明](../../skills/507-adapt/SKILL.md) · [资源声明](../../skills/507-adapt/RESOURCES.md)

### 方法（16）

- 指引 · [methods/design/guides/apple-interaction.md](../methods/design/guides/apple-interaction.md)
- 指引 · [methods/design/guides/artifact-prompts.md](../methods/design/guides/artifact-prompts.md)
- 指引 · [methods/design/guides/containers-and-motion.md](../methods/design/guides/containers-and-motion.md)
- 指引 · [methods/design/guides/interaction-detail.md](../methods/design/guides/interaction-detail.md)
- 指引 · [methods/design/guides/target-design.md](../methods/design/guides/target-design.md)
- 指引 · [methods/writing/artifact-contract.md](../methods/writing/artifact-contract.md)
- 指引 · [methods/design/reading-page.md](../methods/design/reading-page.md)
- 指引 · [methods/writing/author-and-source.md](../methods/writing/author-and-source.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/engineering/interaction.md](../methods/engineering/interaction.md)
- 指引 · [methods/design/media-production.md](../methods/design/media-production.md)
- 指引 · [methods/design/media-study.md](../methods/design/media-study.md)
- 指引 · [methods/writing/title-promises.md](../methods/writing/title-promises.md)
- 指引 · [methods/design/visual-direction.md](../methods/design/visual-direction.md)
- 指引 · [methods/design/visual-understanding.md](../methods/design/visual-understanding.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 工具（11）

- 使用说明 · [components/tools/export/artifact-receipt.md](../components/tools/export/artifact-receipt.md)
- 执行文件 · [components/tools/export/artifact_receipt.py](../components/tools/export/artifact_receipt.py)
- 执行文件 · [components/tools/checks/check_prose.py](../components/tools/checks/check_prose.py)
- 执行文件 · [components/tools/checks/check_spoken.py](../components/tools/checks/check_spoken.py)
- 执行文件 · [components/tools/checks/check_verbatim.py](../components/tools/checks/check_verbatim.py)
- 使用说明 · [components/tools/checks/pptx-diff.md](../components/tools/checks/pptx-diff.md)
- 执行文件 · [components/tools/checks/pptx_diff.py](../components/tools/checks/pptx_diff.py)
- 使用说明 · [components/tools/export/media-adapters.md](../components/tools/export/media-adapters.md)
- 使用说明 · [components/tools/checks/text-checks.md](../components/tools/checks/text-checks.md)
- 运行配置 · [components/visual/package.json](../components/visual/package.json)
- 执行文件 · [components/visual/scripts/component-library.mjs](../components/visual/scripts/component-library.mjs)

### 界面组件（4）

- 接入说明 · [components/visual/visual-components.md](../components/visual/visual-components.md)
- 接入说明 · [components/visual/visual-runtime.md](../components/visual/visual-runtime.md)
- 示例 · [components/visual/scenes/examples/record-browser/index.tsx](../components/visual/scenes/examples/record-browser/index.tsx)
- 示例 · [components/visual/scenes/examples/record-browser/records.css](../components/visual/scenes/examples/record-browser/records.css)

### 库务资料（2）

- 导航 · [README.md](../README.md)
- 导航 · [components/visual/catalog.json](../components/visual/catalog.json)

### 库维护测试（1）

- 回归测试 · [components/visual/scripts/component-library.test.mjs](../components/visual/scripts/component-library.test.mjs)

## 507-setup

[技能说明](../../skills/507-setup/SKILL.md) · [资源声明](../../skills/507-setup/RESOURCES.md)

### 方法（4）

- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/collaboration/prompt-instruction-audit.md](../methods/collaboration/prompt-instruction-audit.md)
- 指引 · [methods/collaboration/skill-entry-resolution.md](../methods/collaboration/skill-entry-resolution.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 工具（2）

- 使用说明 · [components/tools/projections/library-view.md](../components/tools/projections/library-view.md)
- 执行文件 · [components/tools/projections/library_view.py](../components/tools/projections/library_view.py)

### 库务资料（2）

- 导航 · [README.md](../README.md)
- 登记与溯源 · [catalog/registry/skill-entry-index.md](../catalog/registry/skill-entry-index.md)

## 507-audit

[技能说明](../../skills/507-audit/SKILL.md) · [资源声明](../../skills/507-audit/RESOURCES.md)

### 方法（1）

- 指引 · [methods/engineering/engineering-evidence.md](../methods/engineering/engineering-evidence.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-product-map

[技能说明](../../skills/507-product-map/SKILL.md) · [资源声明](../../skills/507-product-map/RESOURCES.md)

### 方法（5）

- 指引 · [methods/design/product-map-page.md](../methods/design/product-map-page.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/engineering/interaction-map.md](../methods/engineering/interaction-map.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)

### 工具（6）

- 使用说明 · [components/tools/projections/product-map.md](../components/tools/projections/product-map.md)
- 执行文件 · [components/tools/projections/product_map.py](../components/tools/projections/product_map.py)
- 执行文件 · [components/tools/export/react_export.py](../components/tools/export/react_export.py)
- 运行配置 · [components/visual/package.json](../components/visual/package.json)
- 执行文件 · [components/visual/scripts/component-library.mjs](../components/visual/scripts/component-library.mjs)
- 执行文件 · [components/visual/scripts/render-artifact.mjs](../components/visual/scripts/render-artifact.mjs)

### 界面组件（4）

- 接入说明 · [components/visual/visual-components.md](../components/visual/visual-components.md)
- 接入说明 · [components/visual/visual-runtime.md](../components/visual/visual-runtime.md)
- 示例 · [components/visual/scenes/examples/record-browser/index.tsx](../components/visual/scenes/examples/record-browser/index.tsx)
- 示例 · [components/visual/scenes/examples/record-browser/records.css](../components/visual/scenes/examples/record-browser/records.css)

### 库务资料（2）

- 导航 · [README.md](../README.md)
- 导航 · [components/visual/catalog.json](../components/visual/catalog.json)

### 库维护测试（1）

- 回归测试 · [components/visual/scripts/component-library.test.mjs](../components/visual/scripts/component-library.test.mjs)

## 507-step-plan

[技能说明](../../skills/507-step-plan/SKILL.md) · [资源声明](../../skills/507-step-plan/RESOURCES.md)

### 方法（7）

- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/collaboration/continuation.md](../methods/collaboration/continuation.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/evidence-and-decisions/question-frontier.md](../methods/evidence-and-decisions/question-frontier.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/collaboration/work-records.md](../methods/collaboration/work-records.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-visual-explain

[技能说明](../../skills/507-visual-explain/SKILL.md) · [资源声明](../../skills/507-visual-explain/RESOURCES.md)

### 方法（5）

- 指引 · [methods/design/artifact-rendering.md](../methods/design/artifact-rendering.md)
- 指引 · [methods/design/reading-page.md](../methods/design/reading-page.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)
- 指引 · [methods/design/visual-understanding.md](../methods/design/visual-understanding.md)

### 工具（3）

- 运行配置 · [components/visual/package.json](../components/visual/package.json)
- 执行文件 · [components/visual/scripts/component-library.mjs](../components/visual/scripts/component-library.mjs)
- 执行文件 · [components/visual/scripts/render-artifact.mjs](../components/visual/scripts/render-artifact.mjs)

### 界面组件（3）

- 接入说明 · [components/visual/visual-components.md](../components/visual/visual-components.md)
- 示例 · [components/visual/scenes/examples/record-browser/index.tsx](../components/visual/scenes/examples/record-browser/index.tsx)
- 示例 · [components/visual/scenes/examples/record-browser/records.css](../components/visual/scenes/examples/record-browser/records.css)

### 库务资料（2）

- 导航 · [README.md](../README.md)
- 导航 · [components/visual/catalog.json](../components/visual/catalog.json)

### 库维护测试（1）

- 回归测试 · [components/visual/scripts/component-library.test.mjs](../components/visual/scripts/component-library.test.mjs)

## 507-ui-demo

[技能说明](../../skills/507-ui-demo/SKILL.md) · [资源声明](../../skills/507-ui-demo/RESOURCES.md)

### 方法（8）

- 指引 · [components/visual/references/choreography.md](../components/visual/references/choreography.md)
- 指引 · [components/visual/references/craft.md](../components/visual/references/craft.md)
- 指引 · [components/visual/references/framing.md](../components/visual/references/framing.md)
- 指引 · [components/visual/references/kit.md](../components/visual/references/kit.md)
- 指引 · [components/visual/references/motion.md](../components/visual/references/motion.md)
- 指引 · [components/visual/references/rehearse.md](../components/visual/references/rehearse.md)
- 指引 · [components/visual/references/review.md](../components/visual/references/review.md)
- 指引 · [methods/design/artifact-rendering.md](../methods/design/artifact-rendering.md)

### 工具（4）

- 运行配置 · [components/visual/package.json](../components/visual/package.json)
- 执行文件 · [components/visual/scripts/component-library.mjs](../components/visual/scripts/component-library.mjs)
- 执行文件 · [components/visual/scripts/film.mjs](../components/visual/scripts/film.mjs)
- 执行文件 · [components/visual/scripts/render-artifact.mjs](../components/visual/scripts/render-artifact.mjs)

### 界面组件（4）

- 接入说明 · [components/visual/visual-components.md](../components/visual/visual-components.md)
- 接入说明 · [components/visual/visual-runtime.md](../components/visual/visual-runtime.md)
- 示例 · [components/visual/scenes/examples/record-browser/index.tsx](../components/visual/scenes/examples/record-browser/index.tsx)
- 示例 · [components/visual/scenes/examples/record-browser/records.css](../components/visual/scenes/examples/record-browser/records.css)

### 库务资料（4）

- 导航 · [README.md](../README.md)
- 登记与溯源 · [components/visual/LICENSE](../components/visual/LICENSE)
- 登记与溯源 · [components/visual/UPSTREAM.json](../components/visual/UPSTREAM.json)
- 导航 · [components/visual/catalog.json](../components/visual/catalog.json)

### 库维护测试（1）

- 回归测试 · [components/visual/scripts/component-library.test.mjs](../components/visual/scripts/component-library.test.mjs)

## 507-domain-model

[技能说明](../../skills/507-domain-model/SKILL.md) · [资源声明](../../skills/507-domain-model/RESOURCES.md)

### 方法（5）

- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/evidence-and-decisions/decision-ownership.md](../methods/evidence-and-decisions/decision-ownership.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)
- 指引 · [methods/evidence-and-decisions/question-frontier.md](../methods/evidence-and-decisions/question-frontier.md)
- 指引 · [methods/evidence-and-decisions/validation.md](../methods/evidence-and-decisions/validation.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)

## 507-case-synthesis

[技能说明](../../skills/507-case-synthesis/SKILL.md) · [资源声明](../../skills/507-case-synthesis/RESOURCES.md)

### 方法（3）

- 指引 · [methods/evidence-and-decisions/alternatives.md](../methods/evidence-and-decisions/alternatives.md)
- 指引 · [methods/evidence-and-decisions/authority-and-return.md](../methods/evidence-and-decisions/authority-and-return.md)
- 指引 · [methods/evidence-and-decisions/evidence.md](../methods/evidence-and-decisions/evidence.md)

### 库务资料（1）

- 导航 · [README.md](../README.md)
