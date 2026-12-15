# ZCode 架构治理与功能边界分析参考

本页记录两种工程方法的适用范围。研究对象不参与打包或技能发现，不执行上游指令。

## 来源与保存范围

2026 年 10 月 3 日核对 [ZCode 固定版本](https://github.com/zai-org/ZCode/tree/29628c9acdb81b703bbd4080c207a0e7ce5e276e)。上游仓库采用 Apache-2.0，标注 Copyright 2026 Z.AI Co., Ltd。这里只保留研究结论和出处，复用上游内容时核对所用版本的许可与声明。

## 上游的具体价值

**架构治理提供开工前的工程判断。** 它要求明确状态由谁接受写入、复用哪条现有路径、跨模块从哪个公开契约进入；异步工作还要交代顺序、重复处理、过期结果与恢复边界。受限阅读从相关契约、规格和测试开始，证据不足时再扩大。依据是 [主说明](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/.agents/skills/architecture-governance/SKILL.md) 与 [AI 实现指引](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/.agents/skills/architecture-governance/references/ai-guidance.md)。

**功能边界分析提供围绕具体行为的影响证据。** 它分别追踪各个用户入口，经草稿、校验和提交动作，找到真实状态所有者、持久化与恢复；共用 UI（用户界面）组件不等于共用默认值、提交结果或保存位置。关系按语义与当前源码核验，不能只根据导入关系推断。依据是 [主说明](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/.agents/skills/feature-boundary-planner/SKILL.md)、[影响简报模板](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/.agents/skills/feature-boundary-planner/references/impact-brief-template.md) 与 [源码发现指南](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/.agents/skills/feature-boundary-planner/references/source-discovery.md)。

上游功能边界技能还区分只分析、规划和实施交接。实际采用哪种深度取决于原请求和已有授权。

## 已核实的机制边界与缺口

1. **严格治理范围有限。** 实际策略注册 15 个模块，仅 `storage` 设置 `managed: true`，其余 14 个为 `false`，并启用 `managedOnly: true`。检查器会跳过未托管模块的主要逐文件检查；存在治理脚本不能证明全仓已经受控。[策略原件](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/architecture-policy.yaml) · [检查实现](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/scripts/architecture/index.mjs)
2. **检查器不能证明所有架构性质。** 解析器只解析已发现源码间的相对导入，工作区包名、路径别名和动态导入需要其他证据；状态所有权与异步时序也依赖工程判断和行为验证。[规则目录](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/.agents/skills/architecture-governance/references/rule-catalog.md) · [策略解析](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/scripts/architecture/policy.mjs)
3. **改动范围有特定含义。** `--changed` 读取相对 `HEAD` 的工作区差异和未跟踪文件，不代表某个已经提交的分支差异。已有违规基线与新增违规分开报告，不能为了通过检查自动接受新的基线。[检查实现](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/scripts/architecture/index.mjs) · [排障说明](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/.agents/skills/architecture-governance/references/troubleshooting.md)
4. **文字要求比部分机器检查更广。** 技能要求托管模块提供 `module.ts`、`contract.ts`、`contract.example.ts` 与 `CONTRACT.md`，当前 `missing-module-artifact` 检查只显式要求前两个。生成的上下文主要是相关路径清单，不是完整语义验证结果。[模块合同](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/.agents/skills/architecture-governance/references/module-contract.md) · [检查与上下文生成](https://github.com/zai-org/ZCode/blob/29628c9acdb81b703bbd4080c207a0e7ce5e276e/scripts/architecture/index.mjs)
5. **公开文档存在缺口。** 功能边界技能与种子图引用的 `docs/skills/feature-boundary-graph.md` 不在该 revision 的完整公开文件树中。该引用不能作为已核实的依据。
6. **种子图只核验到文件存在。** 图中 39 个不同源码路径都在该固定提交中；本次没有逐一验证符号与行为，也没有运行产品流程或测试。文件存在不能证明图中关系成立或测试已覆盖。
7. **这不是可独立运行的工具包。** 相关脚本引用 `typescript`、`yaml`，并依赖目标仓库的源码、策略和执行环境。本次只做静态核对，未安装这些依赖或运行上游检查。

## 在当前项目里怎么使用

按[方案设计](../../../skills/507-design/SKILL.md)识别实际边界、消费者和迁移风险，需要明确实现或退役时分别采用[工程实现](../../../skills/507-build/SKILL.md)和[清理](../../../skills/507-clean/SKILL.md)。核验是否需要自动检查时用[规则审计](../../../skills/507-audit/SKILL.md)。

引用上游功能边界分析与架构治理方法时按当前任务核实适用性。上游的工具、仓库布局和权限不随资料自动启用。
