# 作品按载体交付

只展开与你要交的成品有关的部分。只在对话里交正文或备注时，不创建任何稿件文件。

- **视觉与页面**：有呈现参考或视觉取舍时，先按[视觉方向](../../../lib/methods/design/visual-direction.md)提取做法并在实物对照；中文密页、图表用[视觉语义](../../../lib/methods/design/guides/target-design.md)。改已有页复用项目组件并沿原入口检查；新建独立阅读页按[独立阅读页方法](../../../lib/methods/design/reading-page.md)（需视觉方向用[呈现提示](../../../lib/methods/design/guides/artifact-prompts.md)），实页核内容关系、来源与交互；仅要正文或备注时止于内容。
- **文本检查**：需要工具提醒时，只用获准读取的文件或标准输入。工具无法在此范围内使用时，直接对照文字核查，不另存稿件。先读[检查器说明](../../../lib/components/tools/checks/text-checks.md)，再跑只读[书面检查器](../../../lib/components/tools/checks/check_prose.py)或[口播检查器](../../../lib/components/tools/checks/check_spoken.py)；零命中不证事实或接受，朗读与计时如实交代未实测范围。
- **导出媒体与演示**：需图片、可编辑 PPTX、音视频时，首次动作前读齐[真实载体适配](../../../lib/components/tools/export/media-adapters.md)所选工具说明并查成品，不以 HTML 冒充；必要文件身份用[回执说明](../../../lib/components/tools/export/artifact-receipt.md)及[文件组件](../../../lib/components/tools/export/artifact_receipt.py)。同格式修订 PPTX 可按[PPTX 对照说明](../../../lib/components/tools/checks/pptx-diff.md)用[只读工具](../../../lib/components/tools/checks/pptx_diff.py)核受影响的页面与资源，结合授权和现场播放判断。需界面图、功能卡片或模拟操作动画可调用 `507-ui-demo`（无则复用可用工具，不设安装前提）；缺素材或工具只阻塞对应动作。
- **多模块交互**：含相连交互模块时核共同状态、动作与返回，按[交互方法](../../../lib/methods/engineering/interaction.md)查可访问性，局部演示不代完整交付；正式产品行为沿原项目依据。

## 互动作品的阅读动作

- 作品里有可搜索、切换或提交的内容时，按[交互质量](../../../lib/methods/design/guides/interaction-detail.md)核读者得到的结果，不能把选中标成已完成。
- 章节切换或移动的信息面板影响理解时，按[容器与连续反馈](../../../lib/methods/design/guides/containers-and-motion.md)查中断后能否继续阅读。
- 讲解 Apple 平台原生动作时，用[平台交互](../../../lib/methods/design/guides/apple-interaction.md)核实手势和系统反馈，不把它当作通用版式。

## 具体表达任务

| 条件 | 方法与动作 |
| --- | --- |
| 方案、汇报或培训的读者正文与依据 | [作品合同的受众安排](../../../lib/methods/writing/artifact-contract.md#根据受众和容量安排内容)：按读者用途选主张与条件 |
| 方案或汇报结构松散、读者难定行动 | 见[方案成文](proposal.md)的结构与分组做法 |
| 借鉴视听手法或进入媒体制作 | [参考视听证据](../../../lib/methods/design/media-study.md)、[媒体制作](../../../lib/methods/design/media-production.md) |
