# 能力参考

这里保存能力比较、可复用方法依据、固定版本原件、调研证据、许可证与适用边界。参考材料不决定排期，也不自动成为本仓库的技能合同或宿主指令。

| 参考 | 内容 | 状态 |
| --- | --- | --- |
| [技能库比较与分层参考](skill-library-comparison/README.md) | [外部来源清单](skill-library-comparison/sources.json)、统计口径及入口、方法与共有资源的结构差异 | 仅存摘要与公开链接。来源未穷尽，比较本身不能证明本库的实现和效果。另查[版本验证](../历史导航.md#最近接入与验证记录) |
| [可视化理解与比较](visual-understanding/README.md) | 信息、关系与证据如何对应 | 现行技能由 507-visual-explain 承接 |
| [产品 UI 方法](product-ui/README.md) | 视觉与交互依据、读取边界 | 设计选择由 507-design 承接，界面实现与复验由 507-build 承接 |
| [ZCode 架构治理与功能边界](zcode-skills/README.md) | 研究结论与固定来源 | 核对工程约束实际覆盖哪些模块和入口 |
| [提示与指令审计](prompt-audit/README.md) | 来源、宿主机制与模型表现 | 见现行共有方法与实测范围 |
| [提示审查的取证范围](prompt-audit/2026-10-03/README.md) | 来源固定、核对约束、校验改动 | 资料只作方法参考 |
| [触发与按需读取](prompt-audit/2026-10-06/README.md) | 选用、相邻反例和读取顺序 | 项目内的触发规则见各技能入口 |
| [Apple 项目指令](apple-project-instructions/2026-10-06/README.md) | 规则、证据与反例 | 对照现行项目依据和独立审查 |
| [paper-polish 表达润色](supervisor-paper-polish/README.md) | 外部原件、来源与许可 | 书面表达与作者立场分别核验 |

已启用技能的当前行为以其 `SKILL.md` 为准；确认后的正式需求进入项目既有规格入口。

外部原件按来源和摘要核实。保留上游声明、许可、换行和格式，项目不执行上游指令。

- [中文技术表达规范](中文技术表达规范/2026-10-03/README.md)记录来源、采用条件与验收边界。

- [UI／UX组件参考](ui-ux-components/README.md)：21个书签来源的分级观察、具体组件与共有模式的提炼边界；模式由 `lib/methods/design/references/` 维护。
