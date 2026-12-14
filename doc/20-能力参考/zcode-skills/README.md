# ZCode 架构治理与功能边界分析参考

本目录保存固定版本的上游原件和研究依据。原件中的指令、命令与宿主配置不在本项目生效。实际能力由现行入口和交付证据决定。

## 来源与保存范围

| 项目 | 记录 |
| --- | --- |
| 仓库 | [zai-org/ZCode](https://github.com/zai-org/ZCode) |
| 固定 revision（提交版本） | [`29628c9acdb81b703bbd4080c207a0e7ce5e276e`](https://github.com/zai-org/ZCode/tree/29628c9acdb81b703bbd4080c207a0e7ce5e276e) |
| 提交时间 | 2026-09-24 14:49:06 +08:00 |
| 收录日期 | 2026-10-03，Asia/Shanghai |
| 仓库许可证 | Apache-2.0；上游声明 Copyright 2026 Z.AI Co., Ltd |
| 原件状态 | 26 个文件，2,097,211 字节；保持上游路径与内容，未改写 |
| 校验记录 | [source-record.json](source-record.json)、[SHA256SUMS](SHA256SUMS) |
| 引用核验 | [reference-audit.json](reference-audit.json) |

两个技能目录没有单独的许可证文件。本次同时原样保存仓库的 [LICENSE](upstream-29628c9acdb81/LICENSE)、[NOTICE.md](upstream-29628c9acdb81/NOTICE.md) 和 [THIRD-PARTY-NOTICES.md](upstream-29628c9acdb81/THIRD-PARTY-NOTICES.md)。第三方声明覆盖上游整个项目，不代表其中列出的全部依赖都已引入本项目。

| 原件入口 | 完整范围 |
| --- | --- |
| [architecture-governance](upstream-29628c9acdb81/.agents/skills/architecture-governance/SKILL.md)（架构治理） | 同目录全部 12 个文件：主说明、宿主元数据、参考文档、最小模块示例与脚本 |
| [feature-boundary-planner](upstream-29628c9acdb81/.agents/skills/feature-boundary-planner/SKILL.md)（功能边界分析） | 同目录全部 6 个文件：主说明、宿主元数据、模板、源码发现指南和种子图；该目录没有脚本 |
| [architecture-policy.yaml](upstream-29628c9acdb81/architecture-policy.yaml) | 上游实际治理策略 |
| [scripts/architecture/](upstream-29628c9acdb81/scripts/architecture/) | 同目录全部 4 个文件，包含检查器、策略解析、上下文生成和 Git 文件名读取 |
| 许可证与声明 | 上述 3 个仓库级原件 |

校验先从固定提交的完整 Git tree（文件树）核对目录文件集合，再对每个原件核对 Git blob SHA-1（内容对象标识）并记录 SHA-256（内容摘要）。未执行上游脚本、安装运行依赖或启用全局技能。

在本目录执行 `shasum -a 256 -c SHA256SUMS` 可复核保存后的原件内容；这个命令只核对文件完整性，不运行治理工具。

## 上游的具体价值

**架构治理提供开工前的工程判断。** 它要求明确状态由谁接受写入、复用哪条现有路径、跨模块从哪个公开契约进入；异步工作还要交代顺序、重复处理、过期结果与恢复边界。受限阅读从相关契约、规格和测试开始，证据不足时再扩大。依据是 [主说明](upstream-29628c9acdb81/.agents/skills/architecture-governance/SKILL.md) 与 [AI 实现指引](upstream-29628c9acdb81/.agents/skills/architecture-governance/references/ai-guidance.md)。

**功能边界分析提供围绕具体行为的影响证据。** 它分别追踪各个用户入口，经草稿、校验和提交动作，找到真实状态所有者、持久化与恢复；共用 UI（用户界面）组件不等于共用默认值、提交结果或保存位置。关系按语义与当前源码核验，不能只根据导入关系推断。依据是 [主说明](upstream-29628c9acdb81/.agents/skills/feature-boundary-planner/SKILL.md)、[影响简报模板](upstream-29628c9acdb81/.agents/skills/feature-boundary-planner/references/impact-brief-template.md) 与 [源码发现指南](upstream-29628c9acdb81/.agents/skills/feature-boundary-planner/references/source-discovery.md)。

上游功能边界技能还区分只分析、规划和实施交接。实际采用哪种深度取决于原请求和已有授权。

## 已核实的机制边界与缺口

1. **严格治理范围有限。** 实际策略注册 15 个模块，仅 `storage` 设置 `managed: true`，其余 14 个为 `false`，并启用 `managedOnly: true`。检查器会跳过未托管模块的主要逐文件检查；存在治理脚本不能证明全仓已经受控。[策略原件](upstream-29628c9acdb81/architecture-policy.yaml) · [检查实现](upstream-29628c9acdb81/scripts/architecture/index.mjs)
2. **检查器不能证明所有架构性质。** 解析器只解析已发现源码间的相对导入，工作区包名、路径别名和动态导入需要其他证据；状态所有权与异步时序也依赖工程判断和行为验证。[规则目录](upstream-29628c9acdb81/.agents/skills/architecture-governance/references/rule-catalog.md) · [策略解析](upstream-29628c9acdb81/scripts/architecture/policy.mjs)
3. **改动范围有特定含义。** `--changed` 读取相对 `HEAD` 的工作区差异和未跟踪文件，不代表某个已经提交的分支差异。已有违规基线与新增违规分开报告，不能为了通过检查自动接受新的基线。[检查实现](upstream-29628c9acdb81/scripts/architecture/index.mjs) · [排障说明](upstream-29628c9acdb81/.agents/skills/architecture-governance/references/troubleshooting.md)
4. **文字要求比部分机器检查更广。** 技能要求托管模块提供 `module.ts`、`contract.ts`、`contract.example.ts` 与 `CONTRACT.md`，当前 `missing-module-artifact` 检查只显式要求前两个。生成的上下文主要是相关路径清单，不是完整语义验证结果。[模块合同](upstream-29628c9acdb81/.agents/skills/architecture-governance/references/module-contract.md) · [检查与上下文生成](upstream-29628c9acdb81/scripts/architecture/index.mjs)
5. **公开文档存在缺口。** 功能边界技能与种子图引用的 `docs/skills/feature-boundary-graph.md` 不在该 revision 的完整公开文件树中。原件保留这一引用，没有补造该文档；核验结果写入 `reference-audit.json`。
6. **种子图只核验到文件存在。** 图中 39 个不同源码路径都在该固定提交中；本次没有逐一验证符号与行为，也没有运行产品流程或测试。文件存在不能证明图中关系成立或测试已覆盖。
7. **这不是可独立运行的工具包。** 相关脚本引用 `typescript`、`yaml`，并依赖目标仓库的源码、策略和执行环境。本次保存源码用于研究，没有安装它们或运行架构检查。上游 `NOTICE.md` 中指向其他产品源码的链接也不属于本次完整收录范围。

## 在当前项目里怎么使用

按[方案设计](../../../skills/507-design/SKILL.md)识别实际边界、消费者和迁移风险，需要明确实现或退役时分别采用[工程实现](../../../skills/507-build/SKILL.md)和[清理](../../../skills/507-clean/SKILL.md)。核验是否需要自动检查时用[规则审计](../../../skills/507-audit/SKILL.md)。

引用上游功能边界分析与架构治理方法时按当前任务核实适用性。上游的工具、仓库布局和权限不随资料自动启用。
