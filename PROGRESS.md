# 项目状态

## 当前版本

[v0.7.4](https://github.com/ssdiwu/507-skills/releases/tag/v0.7.4) 已发布，集合指纹以 `f17e4e98` 开头。沿用 [25 个技能入口](skills/README.md)，安装包只更新了[交付检查器和说明](lib/components/tools/checks/delivery-check.md#只在有缺口时展开)。[下载与校验](CHANGELOG.md#074---2026-12-29)

## 当前工作

**观察 v0.7.4 的实际使用，讨论授权变化后谁来决定。** 暂无待发布的技能改动。

[排班交接](tests/behavior/delivery-evidence.json)中，用户定了每班都要带集合地点，排序还在征求意见。有执行者把排序建议写成了硬要求，重读三份文档也没发现。设计入口的试改未解决这个问题，已撤回。见[定版取舍与证据](doc/30-独立审计/2026-12-29-交付证据与决定归属.md)。

## 待办

先对照[排班原件](tests/behavior/fixtures/handoff-files.json)和[决定归属](doc/10-架构与运行/技能分层设计依据.md#保持独立判断)，讨论后续委托改变了哪些选择，哪些约定仍然有效。授权变化的专项对照尚未开展。若获准试验，再核对实际交件和[新接手人会采取的行动](tests/behavior/README.md#文档先行对照)。

其他未完项按[相关场景复查](tests/behavior/README.md#按问题复查)，不作为本次启动清单。过去的试改与验证见[历史导航](doc/历史导航.md#最近接入与验证记录)。

## 已知限制

工具只核对登记条件，不能代替对原意的判断。宿主显示的入口与实际提供的描述可能不同。Antigravity 仅抽查四题，未核实描述全文。[可选维护钩子](scripts/codex-maintenance-hooks.md)未启用，真实触发未验。
