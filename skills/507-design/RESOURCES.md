# 507-design 资源声明

本文件是本技能自有文件和直接共有依赖的唯一维护源。files 路径相对本技能目录，uses 路径相对集合根目录；包含按条件读取和运行所需的依赖，不表示每次任务全部调用。

本技能只保存入口、元数据、本声明和专用文字方法；共有脚本及组件放 lib，原始素材、客户资料和生成产物留在获授权的业务或证据位置，不放技能目录。登记文件不能取消这些边界。

```json
{
  "schema": 1,
  "files": [
    "RESOURCES.md",
    "SKILL.md",
    "agents/openai.yaml",
    "references/change-strategy.md",
    "references/solution-design.md"
  ],
  "uses": [
    "lib/README.md",
    "lib/components/tools/checks/delivery-check.md",
    "lib/components/tools/checks/delivery_check.py",
    "lib/methods/evidence-and-decisions/alternatives.md",
    "lib/methods/engineering/architecture-candidates.md",
    "lib/methods/evidence-and-decisions/authority-and-return.md",
    "lib/methods/engineering/behavior-preserving-change.md",
    "lib/methods/writing/clear-expression.md",
    "lib/methods/collaboration/continuation.md",
    "lib/methods/evidence-and-decisions/decision-ownership.md",
    "lib/methods/engineering/engineering-evidence.md",
    "lib/methods/evidence-and-decisions/evidence.md",
    "lib/methods/evidence-and-decisions/external-research.md",
    "lib/methods/engineering/interaction-map.md",
    "lib/methods/engineering/probe-lifecycle.md",
    "lib/methods/evidence-and-decisions/question-frontier.md",
    "lib/methods/evidence-and-decisions/validation.md",
    "lib/methods/design/visual-direction.md",
    "lib/methods/design/visual-understanding.md",
    "lib/methods/collaboration/work-records.md"
  ]
}
```
