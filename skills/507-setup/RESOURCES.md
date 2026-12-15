# 507-setup 资源声明

`files` 相对本技能目录，`uses` 相对集合根。按需读取，见[资源声明](../../lib/README.md#资源声明)。

```json
{
  "schema": 1,
  "files": [
    "RESOURCES.md",
    "SKILL.md",
    "agents/openai.yaml",
    "references/project-foundation.md",
    "references/project-navigation.md"
  ],
  "uses": [
    "lib/README.md",
    "lib/components/tools/projections/library-view.md",
    "lib/components/tools/projections/library_view.py",
    "lib/methods/collaboration/continuation.md",
    "lib/methods/collaboration/prompt-instruction-audit.md",
    "lib/methods/collaboration/skill-entry-resolution.md",
    "lib/methods/collaboration/work-records.md",
    "lib/catalog/registry/skill-entry-index.md"
  ]
}
```
