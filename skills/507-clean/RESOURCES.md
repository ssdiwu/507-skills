# 507-clean 资源声明

`files` 相对本技能目录，`uses` 相对集合根。按需读取，见[资源声明](../../lib/README.md#资源声明)。

```json
{
  "schema": 1,
  "files": [
    "RESOURCES.md",
    "SKILL.md",
    "agents/openai.yaml",
    "references/document-cleanup.md",
    "references/engineering-cleanup.md",
    "references/workspace-cleanup.md"
  ],
  "uses": [
    "lib/README.md",
    "lib/components/tools/checks/branch_inventory.py",
    "lib/components/tools/checks/workspace_inventory.py",
    "lib/methods/engineering/behavior-preserving-change.md",
    "lib/methods/collaboration/continuation.md",
    "lib/methods/collaboration/prompt-instruction-audit.md",
    "lib/methods/collaboration/work-records.md"
  ]
}
```
