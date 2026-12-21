# 现行技能与名称迁移（生成索引）

由 library_view 按现行技能、共有资源及登记的名称迁移生成。只改维护源后重新生成。这是源码声明快照，不证明宿主已安装或启用，也不增加原任务权限。按需用包内library_view的--index-file与--lookup查询，不必通读所有候选。

```json
{
  "current": [
    {
      "contractSha256": "34f8f50183afaf700fd2885d4db202fa4a55fb002a85994472f8487b325c4b45",
      "description": "换载体：把同一份定稿分成各自能转发的提醒、文字卡或讲义，也用于修订、重排、重设计或压缩演示稿、课件、刊物、文档和设计稿。包括 PPT 增页、路演更新、换受众或转成讲稿。整理资料交 507-source-material，重定主张或从头成文交 507-create，产品界面演示交 507-ui-demo。",
      "entry": "507-adapt/SKILL.md",
      "name": "507-adapt",
      "role": "main"
    },
    {
      "contractSha256": "71116fd9f43fe2e0cb7751cda54ab8335f5e5c6d240f07a2d3ee5123d3c16e9a",
      "description": "转门禁：判断自动检查能否拦住违规、替换测试是否漏掉旧行为，盘点现行规则与检查缺口，按授权建立静态检查、测试或持续集成门禁。只问已描述的检查能否守住规则时，按材料判断并给必要补测。文档依据维护交 507-setup，单次交付的独立只读审查交 507-peer-review。",
      "entry": "507-audit/SKILL.md",
      "name": "507-audit",
      "role": "main"
    },
    {
      "contractSha256": "97044630ef8362979ca97b29f4b061ef84751fa7627fd1e0fff028043743777d",
      "description": "行为规格：要把定案、例外或清理时需保留的行为写入新旧验收规格时，将产品需求文档或验收标准交回原任务。保留有效规则和未定条件，交付前读回。编写或运行测试交 507-build，确定清理范围交 507-clean，独立核验成品交 507-peer-review。",
      "entry": "507-behavior-spec/SKILL.md",
      "name": "507-behavior-spec",
      "role": "secondary"
    },
    {
      "contractSha256": "d56644d600d4b171e69dfa1eff043eab77071ea1a42439a97a8f773722d4eb9f",
      "description": "写代码：修复显示或计算错误、补齐同一故障漏改的入口、实现功能、修改界面或只跑指定测试。只许改一个文件或不能运行时也适用。收到纠正时，按原约定检查受影响路径与应保留的行为。也用于定位报错、构建和查找可复用的产品组件。只比较改法交 507-design，清理死代码或失效规则交 507-clean，独立审查交 507-peer-review。",
      "entry": "507-build/SKILL.md",
      "name": "507-build",
      "role": "main"
    },
    {
      "contractSha256": "e95105d8075b4401dbc36a9e2b065ffab392ddabfdda5ebe27f7957e1b81aa6d",
      "description": "归纳研判：围绕当前决定处理多份访谈、反馈或问题记录，需要合并转发、辨认独立事件并排列处理优先级时，交付分组、优先级与待查项并返回原任务。材料核清交 507-source-material，目标取舍交 507-what。",
      "entry": "507-case-synthesis/SKILL.md",
      "name": "507-case-synthesis",
      "role": "secondary"
    },
    {
      "contractSha256": "fb04ff106e1113fe555ff58d4b2be19346732701b2bff9488545de6dd46672e3",
      "description": "做清理：判断存量内容该删、合并、迁移、提炼还是保留，精简文档、规格、规则、进度页和长讨论交接稿。也清理死代码、重复逻辑、磁盘冗余、旧备份、软件残留、缓存、本地临时分支与失效工作树。未合入指定目标的工作，先归档并验证可恢复才可清。盘点只交依据，获准才改。只修导航用 507-setup，代码保全依据缺失用 507-behavior-spec，行为改变交 507-build。普通收尾由原负责人完成。",
      "entry": "507-clean/SKILL.md",
      "name": "507-clean",
      "role": "main"
    },
    {
      "contractSha256": "901edca22126f23a0bae1cb1ad2d59ccfc6e2f71f0e51d117b180fbdc9879b5d",
      "description": "写作品：从口述、讨论或旧稿写实践分享、个人回顾、文章、邮件、可直接转发的短消息、通知或讲稿。也用于写作采访、只问一个问题核实亲历或先后、共创选题、整稿编辑、按反馈重选主线或局部修订、会前开场、表达体检和行动改写。写法可重构，作者决定经历的意义。保留指定原句与实际进度，只交正文时整条回复就是成品，不加说明或新条件。修订演示文件或拆分定稿交 507-adapt，核资料交 507-source-material，产品方案交 507-design，已有事项续办交 507-track。",
      "entry": "507-create/SKILL.md",
      "name": "507-create",
      "role": "main"
    },
    {
      "contractSha256": "565e5743631b5d80a28ef51b60be5a8e62d14bc7561ae613bb2d850785de06ed",
      "description": "定方案：选开发或交付路径、比较可行做法、代价和验法，给出推荐。用于产品能力与演示取舍、赶工、性能优化、界面改版和迁移。保住约定的交付条件，分清能推迟的探索与必须兑现的承诺。部分已定时只比较未定部分，按授权维护理由。定目标交 507-what，解释现状交 507-explain，直接实现交 507-build，排步骤交 507-step-plan。",
      "entry": "507-design/SKILL.md",
      "name": "507-design",
      "role": "main"
    },
    {
      "contractSha256": "50c36a6cd5a9624bd49ae3e6ba8a1e11813c5b5bd96ae69b4017d2762b37ae38",
      "description": "领域建模：需要判断两个状态能否合并、同义词是否等价或厘清对象关系时，交付可用的概念、关系与约束并返回原任务。问题重述与概念转译交 507-reframe，现状解释交 507-explain，验收规格交 507-behavior-spec。",
      "entry": "507-domain-model/SKILL.md",
      "name": "507-domain-model",
      "role": "secondary"
    },
    {
      "contractSha256": "995da9ce05ca40ffb0c2941ab1680c22b645b2f37c3c6e911dabb0168277e9cc",
      "description": "讲清楚：刚接手项目想了解它做什么、从哪入手，或要解释现有机制、界面提示与实际结果为何有差异时，只读追查并给出依据。单个事实直接查答。判断证据是否足以验收交 507-peer-review，比较改法交 507-design，排查报错或修复故障交 507-build，校准业务概念交 507-domain-model。",
      "entry": "507-explain/SKILL.md",
      "name": "507-explain",
      "role": "main"
    },
    {
      "contractSha256": "607eb0729eb1f6efcca6d94e16fb9fe3a06bd54dff484b8cabd461500c0cd272",
      "description": "独立审查：由未参与实施者按约定和实物只读判断能否放行，复核成品、流程、代码与接口，也审代笔稿的归属与读者可能产生的误解，核对修订前后的差异，交回能否验收、决定性证据与缺口，返回原任务。只清点缺件交 507-track，修复交 507-build，建设自动检查交 507-audit。",
      "entry": "507-peer-review/SKILL.md",
      "name": "507-peer-review",
      "role": "secondary"
    },
    {
      "contractSha256": "e450770b1313c92bf333f4ca2c2a129eae112e4c2a6b272d129b294ddd0e0f54",
      "description": "功能地图：梳理交互关系，或按记录核对地图中入口、去向和往返覆盖时，将可探索地图或指定的核查结果交回原任务。对照设计、实现和实测，查节点、返回路径和覆盖证据。机制解释交 507-explain，界面演示交 507-ui-demo。",
      "entry": "507-product-map/SKILL.md",
      "name": "507-product-map",
      "role": "secondary"
    },
    {
      "contractSha256": "867a231b75086ba59fca72cd03ac731200002826208e56e868a8ef659c8942f3",
      "description": "换视角：重新审视一句判断，把混在一起的原因、观察和假设改写成能接着查的问题。可结合代码、专业概念和邻域经验。用于纠正跑偏理解、质疑结论或自造词、要求重新审视或换白话重述。目标取舍交 507-what，术语校准交 507-domain-model，机制解释交 507-explain。",
      "entry": "507-reframe/SKILL.md",
      "name": "507-reframe",
      "role": "main"
    },
    {
      "contractSha256": "28a722da60fa19acffb43e87b632d6f976f344e6d4e22e80b60ba0f70fb0d1ce",
      "description": "立规范：修正文档入口、链接或章节锚点，建立或维护 AGENTS、README 和项目依据，整理权威来源。用于初始化规范、补齐导航或核对工作指令。规则落实为自动检查或 CI 门禁交 507-audit，行为验收规格交 507-behavior-spec。",
      "entry": "507-setup/SKILL.md",
      "name": "507-setup",
      "role": "main"
    },
    {
      "contractSha256": "9731a8f869133ce124c2bc0d35f28b10a1e645fde07711f3552bd1c4b1105c42",
      "description": "造技能：规划、编写、重构或审计技能体系、触发描述与共有资源，核对使用场景和消费者并完成验证。用于新建技能、评估一条技能修改建议、改写触发描述或整库审计。只给提议就按所给材料评估。项目级 AGENTS 与文档导航交 507-setup，工程会话复盘交 507-work-retro。",
      "entry": "507-skill/SKILL.md",
      "name": "507-skill",
      "role": "main"
    },
    {
      "contractSha256": "76ac5ed009802a3152dec25a329258d421510a4b513a5b1728f4acb6b037a4d1",
      "description": "整理材料：核对来源与支持范围，查清实践记录、截图与转发的来历，理清多份资料各自怎么用、还缺哪几项，交回可用材料与缺口。也用于发现值得记录的素材、整理经历卡、换人执笔前提取口述和改稿决定、去重及组织知识入口。分清作者原意、共创判断和助手推断。主张与成文交 507-create，事实机制解释交 507-explain。",
      "entry": "507-source-material/SKILL.md",
      "name": "507-source-material",
      "role": "secondary"
    },
    {
      "contractSha256": "74dad56f0987e233f52b33ff52eaef39edf44e004f9c5be823b02a98038b7aaa",
      "description": "执行计划：方案已定，需要安排实施次序、独立准备、切换条件与失败恢复时，交付执行者可照做的计划并返回原任务。比较方案交 507-design，多人分工交 507-task-dispatch，给读者使用的操作清单交 507-create。",
      "entry": "507-step-plan/SKILL.md",
      "name": "507-step-plan",
      "role": "secondary"
    },
    {
      "contractSha256": "2ead344a40c83954e33839822cc637f2701ab4e9b0459f5f084bc53e7826f09a",
      "description": "协同派工：需要主动并行、独立构思、交接目标或整合多组交件时，交回分工安排或从最终入口核实过的成品。各方已交齐、无需再派工时同样适用。只换去向时保留原标签，等入口读回后再按新指向核实正文。仅整理资料交 507-source-material，只排步骤交 507-step-plan，单个工单交 507-work-issue，逐件核错而不整合交 507-track。",
      "entry": "507-task-dispatch/SKILL.md",
      "name": "507-task-dispatch",
      "role": "secondary"
    },
    {
      "contractSha256": "f99bbb4460f31f679fe10e11ba84064c64f4b7b74d2de9f24310af8095683d2c",
      "description": "推事项：接班、插问后续办、按交付单逐件复核同事意见，修正确有错误的实物。只按对话预演就用所给材料，转发稿不附进度、不新增条件。只盘点不写，限改成品不写进度。登记也获准时先重读成品再登记。整合多方成果并打通入口交 507-task-dispatch。明确字段替换直接改。质量审查交 507-peer-review，软件工单交 507-work-issue。",
      "entry": "507-track/SKILL.md",
      "name": "507-track",
      "role": "main"
    },
    {
      "contractSha256": "e1894f1aadd66b39cc1d00141c5e939208ec749b670f1e065391983937800847",
      "description": "界面演示：需要用静态界面卡、可编辑示意图或带光标的短动画展示操作及当前状态时，交付可编辑场景与目标实物并返回原任务。作品主线交 507-create，内容适配交 507-adapt。",
      "entry": "507-ui-demo/SKILL.md",
      "name": "507-ui-demo",
      "role": "secondary"
    },
    {
      "contractSha256": "95adfa837821731e551e545b9d4d20439cc1217b7718aad04fb3f0ac5bdc472b",
      "description": "版本交付：按约定交付新版文件或离线包，拟 PR 或发布说明，按授权提交、推送、合并或发布，交回实物或渠道结果。也用于核验能否原样替换，先查收件人能否独立使用。仅准原样交付时，候选不合格就保留旧版，不能在成品上补写。核指定目标与分支，复查残留。事项续办交 507-track，专项清理交 507-clean，修复交 507-build。",
      "entry": "507-version-deliver/SKILL.md",
      "name": "507-version-deliver",
      "role": "secondary"
    },
    {
      "contractSha256": "22109b3b7f1ecf9db1728605c852fc309184320c909a0fa6db8f6a12199f482c",
      "description": "图解表达：需要按记录画 Mermaid 时序图、状态图、关系图，或用同条件对比表说明选项差异时，交付图表与必要说明并返回原任务。事实调查交 507-explain，界面演示交 507-ui-demo。",
      "entry": "507-visual-explain/SKILL.md",
      "name": "507-visual-explain",
      "role": "secondary"
    },
    {
      "contractSha256": "f4e849bc59af49f6f54c09014b44fae1dfcccc14253682f3ef8890c7a4215761",
      "description": "定目标：想法还没定，需判断值不值得做、先解决谁的什么问题或本次做到哪一步时，提出有依据的建议，厘清范围与成功标准。适合讨论新方向、判断局部提速是否值得做或决定改版优先级。解释现状交 507-explain，目标明确后比较做法交 507-design，写验收条款交 507-behavior-spec。",
      "entry": "507-what/SKILL.md",
      "name": "507-what",
      "role": "main"
    },
    {
      "contractSha256": "bf06ffe41b7b079bf6dfa29c37124e3f905d87dde3b349208f9d6af8e61f51a5",
      "description": "软件工单：需要起草或原位更新缺陷单、调查单、开发工单，或核对改版后的截图和原型是否仍支持工单、让同事接手现有问题单时，交付别人可独立接手的正文、当前状态和下一步依据并返回原任务。跟进一般待办交 507-track，直接修复交 507-build，完整需求与验收标准交 507-behavior-spec。",
      "entry": "507-work-issue/SKILL.md",
      "name": "507-work-issue",
      "role": "secondary"
    },
    {
      "contractSha256": "51fd2bb25dfd67b763b8717198f53639ea3b1da2222eeddf8ef9a9abb2fb9701",
      "description": "工程复盘：复盘工程尝试或交付失败、追查为何检查通过仍不可用并提炼防复发措施时，交付有证据的复盘结论并返回原任务。技能与共有资源演进交 507-skill，自动检查建设交 507-audit。",
      "entry": "507-work-retro/SKILL.md",
      "name": "507-work-retro",
      "role": "secondary"
    }
  ],
  "kind": "skill-declarations",
  "legacy": [
    {
      "consumers": [
        "507-peer-review"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-audit",
      "reason": "现行 507-audit 负责项目规则与自动检查。交付质量的独立审查由 507-peer-review 承接。",
      "retained": [
        "根据已确认要求独立审查交付，报告发现与证据边界。"
      ],
      "source": "code/507-audit/SKILL.md",
      "sourceRevision": "4d165e56aaaf8dfb909ac0a78d0cee2b6ac4f520",
      "sourceSha256": "4e157b662c73a5057e413629df37070f35a71d199cc9305c3a18d0b6df25b189",
      "targets": [
        "skills/507-peer-review/SKILL.md"
      ],
      "verification": "固定版本和指纹用于追溯历史；当前入口、安装与实际审查各自验证。"
    },
    {
      "consumers": [],
      "decision": "drop",
      "dropped": [
        {
          "mechanism": "独立判断陪练入口",
          "reason": "缺少需要独立入口的真实使用场景，判断陪练退出活动清单。"
        }
      ],
      "id": "507-coach",
      "reason": "缺少需要独立入口的真实使用场景，判断陪练退出活动清单。",
      "retained": [],
      "source": "doc/90-归档/技能/507-coach/SKILL.md",
      "sourceSha256": "815f464e021998fe551613e4e63fb805a0883831f481ed3801cca2bdb715cdb3",
      "targets": [],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-build"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "独立507-component活动入口及do到component的职责交接",
          "reason": "do已持有原工程目标和操作范围，包内方法承接专用判断，不再重复转交同一任务。"
        }
      ],
      "id": "507-component",
      "reason": "产品界面组件查找、复用和抽取迁移曾由 507-do 直接承接，现归 507-build，专用方法留在包内按需读取。",
      "retained": [
        "只查找时交可定位结果，不修改组件、调用、依赖或库配置",
        "已有适用组件直接采用；同语义且多个已存在或已确认使用位置才抽取并迁移范围内已有调用",
        "单处无适用组件留在原地；保留原操作授权、行为、原页面验证与返回"
      ],
      "source": "doc/90-归档/技能/507-component/SKILL.md",
      "sourceSha256": "96c729cd5b53e6bd5049ef85489c55b3261162fb327a4aa9efd1da7b43077c0f",
      "targets": [
        "skills/507-build/SKILL.md",
        "skills/507-build/references/component-reuse.md"
      ],
      "verification": "原入口全包及历史首次证据保持原身份；本次源码、独审和安装另记，不继承真实任务采用或效率结论。"
    },
    {
      "consumers": [
        "507-create"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "独立507-compose活动入口及create到compose的职责交接",
          "reason": "同一创作入口直接持有内容结果，文类方法留包内按需读取。"
        }
      ],
      "id": "507-compose",
      "reason": "成文与修订并入主要创作入口507-create，文类方法和成熟稿直接进入保持。",
      "retained": [
        "完整文章、面向人的方案、现场讲稿与局部改稿",
        "指定版本、作者声音、事实与有效修订范围",
        "内容检查与已请求载体的相称验证"
      ],
      "source": "doc/90-归档/技能/507-compose/SKILL.md",
      "sourceSha256": "c67ff3da93d0ee898b1b8679d50856f641c62082c65f5968c4f96fad154ae928",
      "targets": [
        "skills/507-create/SKILL.md",
        "skills/507-create/references/prose.md",
        "skills/507-create/references/proposal.md",
        "skills/507-create/references/spoken.md"
      ],
      "verification": "原独审及首次证据保持原身份；本次合并的包检查和独审另记，不继承自然任务效果结论。"
    },
    {
      "consumers": [
        "507-task-dispatch"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-coordinate",
      "reason": "按已确认的职责命名，原入口由 507-task-dispatch 接续。",
      "retained": [
        "拆分多执行者的工作，隔离写入范围，接收并验证组合结果"
      ],
      "source": "doc/90-归档/技能/507-coordinate/SKILL.md",
      "sourceSha256": "ad1e1bb47b7ec020340f6922499b131e6e09155866c59bcbec9b47b669b4466b",
      "targets": [
        "skills/507-task-dispatch/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-version-deliver"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-deliver",
      "reason": "按已确认的职责命名，原入口由 507-version-deliver 接续。",
      "retained": [
        "准备版本交付与 PR 说明，跟进评审评论并读回已授权动作的结果"
      ],
      "source": "skills/507-deliver/SKILL.md",
      "sourceRevision": "e9f7ab41de1c77a2b5b380bdb8c42f1333dbfabc",
      "sourceSha256": "244121d70fa68e77af9745ec97c729238131ef5ce9f71c9d2580c1d477e2c433",
      "targets": [
        "skills/507-version-deliver/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-ui-demo"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-demo",
      "reason": "按已确认的职责命名，原入口由 507-ui-demo 接续。",
      "retained": [
        "制作产品界面的静态功能卡片或带光标的模拟操作短动画"
      ],
      "source": "doc/90-归档/技能/507-demo/SKILL.md",
      "sourceSha256": "b7b4c9b70ecbfa64c6fa3418b0d74ce632d4454bec31565ca4563886b2f33a22",
      "targets": [
        "skills/507-ui-demo/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-build"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-do",
      "reason": "按已确认的职责命名，原入口由 507-build 接续。",
      "retained": [
        "按需求写代码开发功能，复现并修复故障，用原操作和测试验证结果"
      ],
      "source": "doc/90-归档/技能/507-do/SKILL.md",
      "sourceSha256": "1fea2c62e5f3f4625d5798e07506a2a6863b6abb68eb3eb75b3401c14973f273",
      "targets": [
        "skills/507-build/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-domain-model"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-domain",
      "reason": "按已确认的职责命名，原入口由 507-domain-model 接续。",
      "retained": [
        "构建或校准领域概念、词义边界与关系"
      ],
      "source": "doc/90-归档/技能/507-domain/SKILL.md",
      "sourceSha256": "e66a82b971f948c517eefceb6e5e19bfb60f5da76a04a46c48dec1d6654f494d",
      "targets": [
        "skills/507-domain-model/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-build"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-fix",
      "reason": "v0.3.0 的 507-fix 由 507-build 接续。",
      "retained": [
        "复现故障、修复并复验原操作。"
      ],
      "source": "doc/90-归档/技能/507-fix/SKILL.md",
      "sourceSha256": "0e155767beeb79d7366d8389e58ed69613991f8e7963e97de827d4c4198dd22a",
      "targets": [
        "skills/507-build/SKILL.md"
      ],
      "verification": "仅说明已发布名称的接续关系，使用时核对现行入口和本次授权。"
    },
    {
      "consumers": [
        "507-design"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-how",
      "reason": "按已确认的职责命名，原入口由 507-design 接续。",
      "retained": [
        "在目标与约束下构造新方案或已有系统的变更路径"
      ],
      "source": "doc/90-归档/技能/507-how/SKILL.md",
      "sourceSha256": "970b97b2750b30d1b54923a5fcba07368e49fbda2bc707eb9406207636791317",
      "targets": [
        "skills/507-design/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-build"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "独立507-implement次要入口",
          "reason": "主要入口采用简短动作名do，详细工程定义和模式写在包内。"
        }
      ],
      "id": "507-implement",
      "reason": "原实施能力先升格为 507-do，现由 507-build 承接，保留已有需求直接执行及各类测试限定。",
      "retained": [
        "新增功能和已确认行为的完整工程结果",
        "指定版本、局部修改、行为不变调整及必要验证",
        "只跑测试、补测试、测试先行和只写失败测试的各自边界",
        "独立审查、原任务返回和失败保全"
      ],
      "source": "doc/90-归档/技能/507-implement/SKILL.md",
      "sourceSha256": "8d5a4790a1563125e0a10544af07e87d51ff4b23ed0c532b513c7ade86aee994",
      "targets": [
        "skills/507-build/SKILL.md",
        "skills/507-build/references/testing.md"
      ],
      "verification": "本次源码、包闭包及独审另记；原首次、反馈与旧独审不重归类。"
    },
    {
      "consumers": [
        "507-work-issue"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-issue",
      "reason": "v0.3.6 的 507-issue 由 507-work-issue 接续。",
      "retained": [
        "维护可接手的软件工单。"
      ],
      "source": "skills/507-issue/SKILL.md",
      "sourceRevision": "e9f7ab41de1c77a2b5b380bdb8c42f1333dbfabc",
      "sourceSha256": "e4b53cc5d0ba64cc476d8b3461c8f9f2b8f85b469fb08c857f8fa4c0e6548206",
      "targets": [
        "skills/507-work-issue/SKILL.md"
      ],
      "verification": "仅说明已发布名称的接续关系，使用时核对现行入口和本次授权。"
    },
    {
      "consumers": [
        "507-source-material"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-material",
      "reason": "按已确认的职责命名，原入口由 507-source-material 接续。",
      "retained": [
        "核清指定资料的来源、身份、重复与支持范围，或按请求组织已有知识入口"
      ],
      "source": "doc/90-归档/技能/507-material/SKILL.md",
      "sourceSha256": "45e51c13118c4e95b2ef8fa130977cf6c20c9fafc18e88f57f91fcbe3a119ea1",
      "targets": [
        "skills/507-source-material/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-step-plan"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-plan",
      "reason": "按已确认的职责命名，原入口由 507-step-plan 接续。",
      "retained": [
        "为当前任务的执行者安排实施步骤、依赖、验证点和恢复办法"
      ],
      "source": "doc/90-归档/技能/507-plan/SKILL.md",
      "sourceSha256": "41b7cf2b4f08422fd5aa003a9ae1a6595dc2bb13eac81b1089ccfda365ccc35d",
      "targets": [
        "skills/507-step-plan/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-work-retro"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-retro",
      "reason": "按已确认的职责命名，原入口由 507-work-retro 接续。",
      "retained": [
        "复盘已发生的工程尝试与重复摩擦，提炼有依据的防复发措施或工具化建议"
      ],
      "source": "doc/90-归档/技能/507-retro/SKILL.md",
      "sourceSha256": "9c7fea91cda540d7113d30f38e2f5fdb28f9505daf0c2e6d4282bef0f8eb398d",
      "targets": [
        "skills/507-work-retro/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-peer-review"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-review",
      "reason": "v0.3.6 的 507-review 由 507-peer-review 接续。",
      "retained": [
        "独立复核变更与现有证据。"
      ],
      "source": "skills/507-review/SKILL.md",
      "sourceRevision": "e9f7ab41de1c77a2b5b380bdb8c42f1333dbfabc",
      "sourceSha256": "7afc8d3d991424c27449dfdaff7e9a52e1406fc1d0d4866a34f89fef51b4067c",
      "targets": [
        "skills/507-peer-review/SKILL.md"
      ],
      "verification": "仅说明已发布名称的接续关系，使用时核对现行入口和本次授权。"
    },
    {
      "consumers": [
        "507-behavior-spec"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-spec",
      "reason": "按已确认的职责命名，原入口由 507-behavior-spec 接续。",
      "retained": [
        "整理唯一现行的软件行为要求与验收规格"
      ],
      "source": "doc/90-归档/技能/507-spec/SKILL.md",
      "sourceSha256": "2aa3261e28118f9b8069f51dfed8be42accb2f3820e5d8e5ed184a6aab3dda83",
      "targets": [
        "skills/507-behavior-spec/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-case-synthesis"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-synthesize",
      "reason": "按已确认的职责命名，原入口由 507-case-synthesis 接续。",
      "retained": [
        "围绕当前决策，去重归纳多份访谈、反馈或问题记录"
      ],
      "source": "doc/90-归档/技能/507-synthesize/SKILL.md",
      "sourceSha256": "ecf5ac4dd0ef8789d71a383777901cda3bdef4609df3e5d2e94f62c42606130c",
      "targets": [
        "skills/507-case-synthesis/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-visual-explain"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-visualize",
      "reason": "v0.3.6 的 507-visualize 由 507-visual-explain 接续。",
      "retained": [
        "用图表说明关系和差异。"
      ],
      "source": "skills/507-visualize/SKILL.md",
      "sourceRevision": "e9f7ab41de1c77a2b5b380bdb8c42f1333dbfabc",
      "sourceSha256": "4498420e57f07bca3a0890185f7906897ad77cdcf73efefe7e1fb1184a5d237d",
      "targets": [
        "skills/507-visual-explain/SKILL.md"
      ],
      "verification": "仅说明已发布名称的接续关系，使用时核对现行入口和本次授权。"
    },
    {
      "consumers": [
        "507-explain"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-why",
      "reason": "按已确认的职责命名，原入口由 507-explain 接续。",
      "retained": [
        "只读调查陌生项目，解释现有代码或机制怎样运作、为何如此"
      ],
      "source": "doc/90-归档/技能/507-why/SKILL.md",
      "sourceSha256": "3af5a25396b15f7262e5efae9adf1d8d8d9cc9c6e576775bf3572537c20b2496",
      "targets": [
        "skills/507-explain/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-track"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "507-work",
      "reason": "按已确认的职责命名，原入口由 507-track 接续。",
      "retained": [
        "发现并推进待办事项，接续已有工作的约定和交付"
      ],
      "source": "doc/90-归档/技能/507-work/SKILL.md",
      "sourceSha256": "bf54debf02648daab7f91e0bcb46aa6c37fca51e63f8b9804c49fef25f8db44d",
      "targets": [
        "skills/507-track/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    },
    {
      "consumers": [
        "507-track"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "独立507-work-update次要入口",
          "reason": "由简短主要入口work承接同一工作目标，不保留两个竞争入口。"
        }
      ],
      "id": "507-work-update",
      "reason": "原工作能力先升格为 507-work，现由 507-track 承接；507-task-dispatch 保留独立的协调职责。",
      "retained": [
        "工作事项发现、组织、建议排序、授权内推进与原记录更新",
        "事项身份、日期、条件、来源与接受状态的保全",
        "局部更新直接处理，复杂状态才按需生成视图",
        "真实中断接续、独立协作及结果验收的原有边界"
      ],
      "source": "doc/90-归档/技能/507-work-update/SKILL.md",
      "sourceSha256": "8d3ce8e08c26d769d978e6da057728b5f55042af09010cc65a8086906ab6e7e0",
      "targets": [
        "skills/507-track/SKILL.md",
        "skills/507-track/references/process.md",
        "skills/507-track/references/state-views.md"
      ],
      "verification": "原包、首次及旧独审保留原身份；本次源码、包检查与独审另记，不继承自然任务采用结论。"
    },
    {
      "consumers": [
        "507-skill"
      ],
      "decision": "merge",
      "dropped": [],
      "id": "skill-design",
      "reason": "按已确认的职责命名，原入口由 507-skill 接续。",
      "retained": [
        "规划、编写、重构或审计技能体系与共有资源"
      ],
      "source": "doc/90-归档/技能/skill-design/SKILL.md",
      "sourceSha256": "8e2c3535e4b9d19fbed0d206a3a76d606a74efff00d32f2e61f3fef78dc3d894",
      "targets": [
        "skills/507-skill/SKILL.md"
      ],
      "verification": "原合同按改名前的版本归档；当前宿主发现和自然采用另验。"
    }
  ],
  "schema": 1
}
```

