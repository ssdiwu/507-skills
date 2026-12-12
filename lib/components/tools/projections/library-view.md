# 当前库投影与技能名查询

507-skill 核对库级当前实现、历史来源及待补能力时采用来源投影。507-setup、507-version-deliver、507-task-dispatch 接续旧引用时查询同一共有库的索引；集合在没有作者仓库和兄弟技能实现的位置也可查询名称。投影只用 Python 标准库，结果写到标准输出，离线页面另由共有 React 导出器生成。

## 查询共有声明

```sh
python3 <共有库>/components/tools/projections/library_view.py --index-file <共有库>/catalog/registry/skill-entry-index.md --lookup 507-git
```

名字按字面查询；当前声明、旧来源声明、索引外名字分别返回CURRENT_DECLARATION_FOUND、LEGACY_DECLARATION_FOUND、UNKNOWN_NAME。0表示找到了声明，1表示名字不在索引，2表示输入／运行错误；都不是任务或授权通过。重复JSON键／身份、未知消费者、错误路径或索引结构拒绝。

输出保留原处置、保留动作、退出机制及当前候选的职责与入口声明。runtimeAvailability保持NOT_CHECKED，actionAuthority保持UNCHANGED；不检查或写用户安装目录。根据原目标选择必要职责，核对其宿主存在性与完整合同，不把全部候选排成链。旧名与当前名相同时优先当前声明，旧来源另列；未知名不猜替代。

索引是由维护源生成的快照，不是第二份手工映射。更新技能合同或旧处置后重新生成并校核，打包检查拒绝旧索引；只编辑来源，不生成技能副本。完整来源投影仍要求下面明确提供的资料，不隐式寻找作者目录。

## 维护源投影与索引生成

```sh
python3 <共有库>/components/tools/projections/library_view.py --source-root <待核库> --packages <入口清单> --catalog <共有资源清单> --dispositions <逐项处置记录>
```

同一命令加--emit-index输出声明索引Markdown。维护者先在新位置生成候选、核对后切换共有源；索引不携带依赖自身的包文件指纹。普通查询不需要这些源参数。

活动入口清单采用 packages.json schema 3 的 skills/name/source/role/resources 结构；每技能 RESOURCES.md 的单个 JSON 块声明 schema 1、files 和 uses，是唯一资源维护源。投影、资源关系表和 check/build 共用 library_view.resource_entries 解析，不维护重复清单。解析器只为冻结历史投影保留 schema 1/2 读取，活动 check 拒绝旧结构，不能借历史兼容跳过声明。catalog含methods/components及真实consumers；当前处置维护源为 `lib/catalog/registry/skill-dispositions.json`，带日期的旧记录保留历史身份。处置记录含schema、date、legacy、pending、historicalPlanning，并可含retired列表。每个旧项有id/source/decision/reason/retained/dropped/targets/consumers/verification，decision为retain/merge/drop。保留动作与放弃机制分开，不用旧名字数量判断完整。retired记录其后退出的入口，必须没有同名当前／旧30身份，归档合同位于`doc/90-归档/技能/<id>/SKILL.md`且name一致；仍按同样的目标资源及消费者规则验证。退役名称参与旧名查询，不恢复活动入口。

对现行清单（schema 3），`catalog.json` 里每个共有方法的 `consumers` 条目必须同时提供 `skillId` 和非空字符串 `when`。工具核对消费者与技能声明，缺少采用条件时报出方法路径和技能名。冻结的 schema 1/2 来源投影继续按原始声明读取。名称索引仍只记录技能声明与旧名去向。

输入必须是普通文件，拒绝重复JSON键、重复身份、越界／软链／缺资源、消费者不一致、旧common/code/write实际SKILL清单缺项及保留方法没有当前消费者。成功为SOURCE_PROJECTED、exit0，输入错误为INPUT_ERROR、exit2。处置格式第 2 版从 `legacySnapshot.contracts` 核对旧 30 项原路径及 SHA-256，查询同时返回 `sourceRevision`。使用 `git show <sourceRevision>:<source>` 可读取原件。仓库的 `scripts/test_all.py` 另从固定提交核对这份清单与文件内容。现行文件和其后退役合同仍直接核对源码。上述检查，不替代打包检查、语义审查、宿主发现或业务效果。

当前数据由真实清单生成，安装／发现由各自回执另核。历史85候选和旧试跑保持原版本，不随源码补强冒称已验证新版本。网页只消费组件输出；记录变化后重生成，布局和交互不足修改网页生成组件，再验证并重生成，不能直接编辑生成HTML。

旧版本已迁走、后来又用于不同现行职责的同名入口，在处置源的 `historicalAliases` 登记固定提交、原路径、指纹与当时去向；查询仍优先现行声明，同时返回历史来源。投影校验格式及现行消费者，不联网读取历史原件；需要核验原件时按固定提交与指纹另查。

## 从源码导出本地技能应用地图

在含现行技能与历史归档的仓库根目录运行。首次使用渲染器时在 `lib/components/visual` 执行 `npm ci --ignore-scripts` 安装锁定的依赖。以下命令在新的临时目录生成模型和可离线打开的单文件 HTML。

```sh
(
  set -eu
  map_dir=$(mktemp -d "${TMPDIR:-/tmp}/507-library-map.XXXXXX")
  python3 -B lib/components/tools/projections/library_view.py \
    --source-root . --packages packages.json --catalog lib/catalog/catalog.json \
    --dispositions lib/catalog/registry/skill-dispositions.json \
    --library-map > "$map_dir/model.json"
  node lib/components/visual/scripts/render-artifact.mjs \
    --input "$map_dir/model.json" --document > "$map_dir/candidate.html"
  mv "$map_dir/candidate.html" "$map_dir/library-map.html"
  printf '%s\n' "$map_dir/library-map.html"
)
```

`--library-map` 输出 `{"kind":"library-map","data":{...}}`。当前地图数据和渲染器应配套使用，旧数据需从源码重新导出。各项来源如下。

| 数据 | 唯一维护位置与用途 |
| --- | --- |
| `skills[].name`、`role` | `packages.json` 登记身份与主要（`main`）或次要（`secondary`）角色。角色不由名称推算。 |
| 用途与展示名 | 分别来自技能的 `SKILL.md` 和 `agents/openai.yaml`。 |
| `lanes[].groups[]`、`crosscutting` | [地图导读维护源](../../../catalog/registry/library-map.json)登记跑道及子组标题、组内技能顺序和横切能力。 |
| `skills[].examples` | 导读中每张卡片的 `examples` 是至少含一句话的列表。原来的 `example` 移到第一项。每句是可直接提出的任务，不得空白或重复。 |
| `resources[].kind`、`consumers`、`when` | `RESOURCES.md` 与 `catalog.json` 核对直接消费者。共有方法（`methods`）的 `when` 按技能名给出各自的采用条件，其他资源（`components`、`runtime`、`references`）为 `{}`。该条件说明何时使用，不表示执行者实际读取或获得授权。 |

可用空格组合任务词，如“缓存 方案”和“缓存 修复”。搜索示例时，所有词须命中同一条示例，顺序不限。名称、用途和资源保留连续文本查找。单个汉字仅按原文查找。

优先按原文匹配。长度不超过 128 个 UTF-16 码元的查询还会尝试近似匹配，识别部分礼貌用语、量词、程度词、全半角和[本地近义词组](../../visual/views/librarySearch.ts)，也可把连续汉字拆成至少两字的短语换序查找。例如“现场发言稿”可找到现场代讲的讲稿。“写”“改”等单字动作可限定两字以上的对象。近似匹配依次查找技能展示名、单条示例、用途中的单个短句、输入材料中的单个短句。不同来源不拼接，带有其他技能标识的交接短句也不扩展。权限、跳过条件与停止位置不参与匹配。卡片标明近似匹配的来源和原文，详情列出全部示例。词组只关联表达，不指定技能。检索不调用模型，也不触发技能。只改一个错字时直接改即可，无需额外流程。

原文、近似、资源及旧名结果都为空时，短中文请求还可显示最多三条“部分匹配”建议。去除常见请求语后保留 3 至 24 个连续汉字，在单条示例、展示名、用途的一整句或输入短句内，按重合的相邻双字片段数排序，至少覆盖三分之一的不同片段。只有“结果”等常用词相同时不推荐。空格分词时不启用这一步。部分匹配可能遗漏限定条件，选择前应阅读卡片。

旧名去向来自同一次来源投影。退役且无消费者的旧名仍可查到原因，同名历史记录与现行入口分别保留。

地图导读保存四条跑道、两项横切能力、六条示例配方与各卡片的阅读提示。修改权限和停止位置以对应技能合同及本次授权为准。每条跑道至少含一个非空子组，同一跑道内子组标题唯一。每个现行身份在全部子组与横切区合计出现一次。配方 `steps[0]` 是显示为 `START` 的起点，后续相邻步骤生成卡片可跳转的上下游；同一方案允许返回原技能。配方供查阅，用户可从已有进展直接进入所需步骤。

卡片缺失、配方引用未知身份、分组重复或遗漏、源文件缺失、方法采用条件为空及目录消费者不符时，命令返回 2 并将错误原因写入标准错误。数据投影与 HTML 导出各自验收，离线交互另用浏览器核对。
