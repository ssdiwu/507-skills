# 项目状态

本页仅维护当前运行期状态；`v0.3.3`–`v0.3.6` 的历史验证过程已归档至[2026-11-23 阶段快照](doc/90-归档/阶段快照/2026-11-23-v0.4.0定版前.md)，更早记录见[历史导航](doc/历史导航.md)。

## 当前版本

- **发布版本**：`v0.4.2`（2026-11-30，含全库 `v0.0.1`–`v0.4.2` 共 25/25 GitHub Release 对齐；`Unreleased` 含新增主要技能 `507-reframe`、全部技能描述分层重写及 `507-version-deliver` 远端发布惯例核查，待下次定版）
- **技能规模**：**25 个现行技能**（12 个主要技能，13 个次要工作能力）；退役 `507-coach`「判断陪练」，15 个非初代 30 旧入口已归档至 `doc/90-归档/技能/`。
- **本地应用地图**：可从[投影合同](lib/components/tools/projections/library-view.md)导出零外网单文件 HTML，提供 5 列 `Stage Flow`、6 条接力配方、5 列 78 项共有原则与 50 条历史旧名检索。
- **已验证范围**：
  - 仓库与工具检查：包检查（25 技能 / 332 文件 / 0 副本，构建 333 文件）、`resource_map.py --check`、仓库测试 65 项、共有工具测试 108 项（含 `test_check_run.py` 4 项及边界属性测试）与 `git diff --check` 均通过；此前核心提交 `885d60f`（[Run #46398192694](https://github.com/ssdiwu/507-skills/actions/runs/46398192694)）、定版 `v0.4.2`（[Run #46400423042](https://github.com/ssdiwu/507-skills/actions/runs/46400423042)）及补推 `v0.3.5`（[Run #46426059926](https://github.com/ssdiwu/507-skills/actions/runs/46426059926)）均通过 GitHub Actions（Python 3.10 / 3.12）。
  - 改前／改后同条件对照（6 组隔离样本，基线 `6308cc0` vs 候选构建，同模型 `flash`）：候选组 0/6 次执行 `realpath` 壳命令（基线 5/6 次），T1/T2/T4/T5 保持只读、T2 保留动态反射入口、T6 零过度展开，T1 补充定量瓶颈探针、T3 落地 300 组边界属性测试、T4 交付隐含不变量与具体反例路径、T5 建议用属性／多输入测试锁住往返与幂等并给出具体反例。
  - 独立审查与本机切换：`v0.4.2` 与 `Unreleased` 增量独立审查均零阻塞通过；`~/.agents/skills/507-skills` 已原子切换至 `7d5f68af8ecbe893515aee50cd1d0f45cd14b64926b89b64f48fefae4ea8645a`（`visual` 依赖及 `kit:Stage` 探测、`npm test` 4 项、`test:library` 10 项通过，333 个跟踪文件哈希与 `bundle.json` 一致），保留上一版 `f028f741…` 供回退。

## 能力范围

| 范围 | 已提供能力 |
| --- | --- |
| 判断与设计 | 明确目标（`507-what`）、换视角（`507-reframe`）、解释现状（`507-explain`）、构造方案（`507-design`）、领域建模（`507-domain-model`）、归纳研判（`507-case-synthesis`）与造技能（`507-skill`） |
| 工程与审查 | 功能实现与修复（`507-build`）、清理（`507-clean`）、行为规格（`507-behavior-spec`）、执行计划（`507-step-plan`）、软件工单（`507-work-issue`）、功能地图（`507-product-map`）、独立审查（`507-peer-review`）、版本交付（`507-version-deliver`）与工程复盘（`507-work-retro`） |
| 内容与表达 | 创作成文（`507-create`）、换载体（`507-adapt`）、整理材料（`507-source-material`）、图解表达（`507-visual-explain`）与界面演示（`507-ui-demo`） |
| 推进与治理 | 推进事项（`507-track`）、协同派工（`507-task-dispatch`）、立规范（`507-setup`）与转门禁（`507-audit`） |
| 共有资源 | `lib/` 单份维护方法、校验与投影脚本、离线 React 呈现运行库与注册表 |

各入口职责见[技能清单](skills/README.md)、[术语表](GLOSSARY.md)和[共有资源库](lib/README.md)。

## 已知限制

- 当前仅完成 3 个单轮隔离样本的自然触发验证，其余 22 个技能及复杂多轮跨任务的长期自然选用率尚未做批量实测。
- 全部 25 个现行技能描述已完成前置展示词、分层触发条件与兄弟技能互指的收口，新增 `507-reframe` 的跨任务自然触发对照仍待实测。
- 结构、打包、静态和离线浏览器测试通过，不代表真实业务需求理解、跨宿主环境配置或最终用户验收自动通过。
- 可选的 [Codex 维护钩子](scripts/codex-maintenance-hooks.md)保持未启用状态，实际宿主触发未验证。

## 待办

- 在日常真实任务中持续观察新命名（1 词 3 字主要技能 / 2 词 4 字次要技能）的长期自然命中率。
- 若本机桌面端 Codex App（`ChatGPT.app`）尚未重启，需先彻底退出再清空 `~/.codex/memories/` 回写残留，防止旧记忆继续影响新会话。

## 现行目录

`skills/` 为唯一现行技能源码，根目录 `packages.json` 为精确包清单，`lib/` 为共有维护源，`scripts/`、`tests/` 为维护与验证入口。旧 30 技能原件固定于 `v0.3.4`，可通过[历史导航](doc/历史导航.md#旧版原件与回归)查看并运行 `scripts/test_all.py`。
