# 当前技能名与旧能力去向（生成索引）

由library_view读取现行入口清单、共有资源与当前名称处置生成；旧30来源和其后退役入口分别核对。只改维护源后重新生成。这是源码声明快照，不证明宿主已安装或启用，也不增加原任务权限。按需用包内library_view的--index-file与--lookup查询，不必通读所有候选。

```json
{
  "current": [
    {
      "contractSha256": "dde1cf3e04c637f910ec12ee4abd9fbf911746aca24bc0c25ea6627fdccbff92",
      "description": "换载体：把已有成熟内容改写并制作成适合目标受众、场景与载体的作品，保留事实与作者主张。用于改写成不同读者版本、更换发布渠道或转成讲稿。重定主张或从头成文交 507-create，产品界面演示交 507-ui-demo。",
      "entry": "507-adapt/SKILL.md",
      "name": "507-adapt",
      "role": "main"
    },
    {
      "contractSha256": "881520fd161f7a6eb0bca134b0d7da6aad999294c3d00cf6edece9d0d294e227",
      "description": "转门禁：盘点项目现行规则与已有检查缺口，把机器可可靠判断的要求落实为静态检查、测试或持续集成门禁。用于排查规则无人执行或把约定接入 CI。文档依据维护交 507-setup，单次交付的独立只读审查交 507-peer-review。",
      "entry": "507-audit/SKILL.md",
      "name": "507-audit",
      "role": "main"
    },
    {
      "contractSha256": "1aee6b9ec835fb98b0662307c8f0dc210a950a2ea415a17e6e7f5f2872c21e8d",
      "description": "行为规格：已确认需求、方案或清理时须保留的行为需要写成产品需求文档或验收标准时，交付可逐项判断成败的现行规格并返回原任务。编写或运行测试交 507-build，确定清理范围交 507-clean，独立核验成品交 507-peer-review。",
      "entry": "507-behavior-spec/SKILL.md",
      "name": "507-behavior-spec",
      "role": "secondary"
    },
    {
      "contractSha256": "c6bf5e011f0a1e7f1083d2abf4ddc7dfadeb1c5fc1fcb769a43eb05240d2baae",
      "description": "写代码：按需求实现功能、修改界面或修复故障，用原操作和测试验证结果。也用于修 bug、定位报错、只跑指定测试或构建、查找可复用的产品组件。只比较改法交 507-design，清理死代码与失效规则交 507-clean，独立审查交 507-peer-review。",
      "entry": "507-build/SKILL.md",
      "name": "507-build",
      "role": "main"
    },
    {
      "contractSha256": "7b5358aea7392d8c4d932f140810dcb665281fd5a10dd2d670553b0afcc0e7ea",
      "description": "归纳研判：围绕当前决定处理多份访谈、反馈或问题记录，需要去重归纳并分辨哪些差异会改变处理方式时采用，交付分组、优先级与待查项并返回原任务。材料核清交 507-source-material，目标取舍交 507-what。",
      "entry": "507-case-synthesis/SKILL.md",
      "name": "507-case-synthesis",
      "role": "secondary"
    },
    {
      "contractSha256": "e4743909711112cd51bf6752eae9cfeaebb109d50d8c94201d2013ba2b6f93f9",
      "description": "清代码：清理、删掉或收敛指定模块的死代码、重复逻辑与失效规则，并保全现有行为。用于模块瘦身、去除重复实现或退役过期规则。行为规格缺失先交 507-behavior-spec，新功能与故障修复交 507-build。",
      "entry": "507-clean/SKILL.md",
      "name": "507-clean",
      "role": "main"
    },
    {
      "contractSha256": "837a5628886e7585cb3a898fb1b1b8703f2f32abea4db3d129bc214f10327b1b",
      "description": "写作品：起草文章、讲稿、交接说明或正式方案，按作者口吻改稿，交付读者能直接使用的成文。只做明确的字词替换时直接改。成熟内容换受众或载体交 507-adapt，比较产品做法交 507-design，推进已有事项交 507-track，核清资料交 507-source-material。",
      "entry": "507-create/SKILL.md",
      "name": "507-create",
      "role": "main"
    },
    {
      "contractSha256": "69cbd9bc2c773994b17ebe7295c16839c3e5f8b5ce640b749bc892f0e9727ef4",
      "description": "定方案：目标已有，想知道怎么改、哪种做法更合适时，比较可行路径、代价与验证办法。用于讨论性能优化、设计新机制、选择界面改版方向或规划系统拆分迁移。要解决什么交 507-what，解释现状交 507-explain，直接实现或修复交 507-build，排实施步骤交 507-step-plan。",
      "entry": "507-design/SKILL.md",
      "name": "507-design",
      "role": "main"
    },
    {
      "contractSha256": "1389b6f251539087370252ff29709ef7477e53d2dd2003da2923fb1c4a351d2b",
      "description": "领域建模：主任务发现同一概念有多个叫法、词义边界不清或对象关系冲突时采用，交付可用的概念、关系与约束并返回原任务。问题重述与概念转译交 507-reframe，现状解释交 507-explain，验收规格交 507-behavior-spec。",
      "entry": "507-domain-model/SKILL.md",
      "name": "507-domain-model",
      "role": "secondary"
    },
    {
      "contractSha256": "ebdc5be5b1ce66b2a2d0e529dd2ff3fd801a1c139d20d2525ee10cd4635a4dee",
      "description": "讲清楚：刚接手项目想了解它做什么、从哪入手，或需要查清现有机制怎样运作、为什么会这样时，只读追查并给出依据。单个事实直接查答。判断证据是否足以验收交 507-peer-review，比较改法交 507-design，排查报错或修复故障交 507-build，校准业务概念交 507-domain-model。",
      "entry": "507-explain/SKILL.md",
      "name": "507-explain",
      "role": "main"
    },
    {
      "contractSha256": "6457751440d53605d4d2b6ba7624efe78bed01d1431383534ef2cee152515577",
      "description": "独立审查：需要未参与实施者根据已有记录判断流程能否验收，或只读复核代码、权限、接口与成品时，核对遗漏和回归，交付逐项结论、依据与缺口，返回原任务。只核对交付有无缺件交 507-track，修复交 507-build，规则转自动检查交 507-audit。",
      "entry": "507-peer-review/SKILL.md",
      "name": "507-peer-review",
      "role": "secondary"
    },
    {
      "contractSha256": "ca064f72dd178bc983acaf5d4c9268a3f676e27c74b287b0e4e83be9b6858a34",
      "description": "功能地图：需要梳理指定产品功能的交互点及其关系，把设计、实现与运行证据对到同一节点时采用，交付可探索地图、覆盖与差距并返回原任务。机制解释交 507-explain，界面演示交 507-ui-demo。",
      "entry": "507-product-map/SKILL.md",
      "name": "507-product-map",
      "role": "secondary"
    },
    {
      "contractSha256": "2a11b44a44c24bbc2f7013c8d1528de65cd215ad89371209289c234cdf5c2160",
      "description": "换视角：从原话、代码或材料拆解混在一起的问题，借专业概念与邻域经验重写问题表述。用于纠正跑偏理解、质疑结论或自造词、要求重新审视或换白话重述。目标取舍交 507-what，术语校准交 507-domain-model，机制解释交 507-explain。",
      "entry": "507-reframe/SKILL.md",
      "name": "507-reframe",
      "role": "main"
    },
    {
      "contractSha256": "e85278e8f425297aca528e64e2164c944988b96b144149680f7356d77727cd30",
      "description": "立规范：建立、配置或维护项目的 AGENTS 依据、README 与文档阅读导航，整理当前权威来源。用于初始化规范、补齐导航或核对工作指令。规则落实为自动检查或 CI 门禁交 507-audit，行为验收规格交 507-behavior-spec。",
      "entry": "507-setup/SKILL.md",
      "name": "507-setup",
      "role": "main"
    },
    {
      "contractSha256": "d68b55d74f41f19ceed70302a6a589f33887fe701362c18abd0e367e3a919636",
      "description": "造技能：规划、编写、重构或审计技能体系、触发描述与共有资源，核对使用场景和消费者并完成验证。用于新建技能、改写触发描述或整库审计。项目级 AGENTS 与文档导航交 507-setup，工程会话复盘交 507-work-retro。",
      "entry": "507-skill/SKILL.md",
      "name": "507-skill",
      "role": "main"
    },
    {
      "contractSha256": "b4b75231fd6ef99a605064d0f9d79088d9f1f6b00ce2a5351c2aeaeb6d141cc5",
      "description": "整理材料：需要核清一组资料的来源、身份、重复与支持范围，或组织已有知识入口时采用，交付可回查的材料清单与缺口并返回原任务。主张与成文交 507-create，事实机制解释交 507-explain。",
      "entry": "507-source-material/SKILL.md",
      "name": "507-source-material",
      "role": "secondary"
    },
    {
      "contractSha256": "090eb32c54f70fc43c57b1245d2d592515271c809bc99810e2ea029d73d8ef15",
      "description": "执行计划：方案已定，需要安排先做什么、各步依赖什么、怎样验证和回退时，交付执行者可照做的计划并返回原任务。比较方案交 507-design，多人分工交 507-task-dispatch，给读者使用的操作清单交 507-create。",
      "entry": "507-step-plan/SKILL.md",
      "name": "507-step-plan",
      "role": "secondary"
    },
    {
      "contractSha256": "e891f4c3100b1c28624b402d85125573cb52fe2182355c8817a38fbe1942cafc",
      "description": "协同派工：需要协调多个执行者时，交付分工、依赖和写入边界，获准执行时整合并验证各方成果，返回原任务。只安排实施步骤交 507-step-plan，单项工单维护交 507-work-issue，接续已有事项交 507-track。",
      "entry": "507-task-dispatch/SKILL.md",
      "name": "507-task-dispatch",
      "role": "secondary"
    },
    {
      "contractSha256": "93d09f2ab91c7392cad3e1679a3f75ea875e19970b541b2523461510b1ac25f8",
      "description": "推事项：盘点已定、待定和待办，按已有约定核对交付是否齐全，或接手未完事项继续推进。用于整理交接、更新工作进度或确认后接着交付。简单字段替换直接完成。审查质量交 507-peer-review，多人分工交 507-task-dispatch，软件工单交 507-work-issue。",
      "entry": "507-track/SKILL.md",
      "name": "507-track",
      "role": "main"
    },
    {
      "contractSha256": "b0fa07093359fbc8b904f91a89dfc7a2e8adb61cf665d78450eddaaefbcb6516",
      "description": "界面演示：需要把明确的产品与关键动作做成静态功能卡片或带光标的模拟操作短动画时采用，交付可编辑场景与目标实物并返回原任务。作品主线交 507-create，内容适配交 507-adapt。",
      "entry": "507-ui-demo/SKILL.md",
      "name": "507-ui-demo",
      "role": "secondary"
    },
    {
      "contractSha256": "71d3d79e4db4b8a421b505c57c22b809bca185b8432c3e3632b34d1e92dc88fe",
      "description": "版本交付：需要准备版本说明、PR 描述或执行已授权的提交、推送、合并与发布时采用，交付可读的变更说明与读回结果并返回原任务。事项续办交 507-track，实施修复交 507-build。",
      "entry": "507-version-deliver/SKILL.md",
      "name": "507-version-deliver",
      "role": "secondary"
    },
    {
      "contractSha256": "b2eba5d73732acf7e2619a1e49357a4e18698d5a4aed602e7a2494f086b18ef1",
      "description": "图解表达：复杂机制、流程或选项差异需要状态图、时序图、关系图或同条件对比表才能讲清时采用，交付图表与必要说明并返回原任务。事实调查交 507-explain，界面演示交 507-ui-demo。",
      "entry": "507-visual-explain/SKILL.md",
      "name": "507-visual-explain",
      "role": "secondary"
    },
    {
      "contractSha256": "14bf68563e33927c3996ddb1241dca5179ebce36b33bcdc7f4f32eff54f05db0",
      "description": "定目标：想法还没定，需判断值不值得做、先解决谁的什么问题或本次做到哪一步时，提出有依据的建议，厘清范围与成功标准。用于讨论新方向或改版前确定优先级。解释现状交 507-explain，目标明确后比较做法交 507-design，写验收条款交 507-behavior-spec。",
      "entry": "507-what/SKILL.md",
      "name": "507-what",
      "role": "main"
    },
    {
      "contractSha256": "181b52c612c621490a3bc7fe7ca2fc0f2f5b0d93738c439c984ecb3819975db4",
      "description": "软件工单：需要起草或更新缺陷、调查或开发工单时，交付别人可独立接手的正文、当前状态和下一步依据并返回原任务。跟进一般待办交 507-track，直接修复交 507-build，完整需求与验收标准交 507-behavior-spec。",
      "entry": "507-work-issue/SKILL.md",
      "name": "507-work-issue",
      "role": "secondary"
    },
    {
      "contractSha256": "77662aec5f398d8eafd94362a531a62e165138d9d1f87b782cb392f230178a44",
      "description": "工程复盘：一次工程尝试结束、需要解释哪里有效、哪里失败并提炼防复发措施或工具化建议时采用，交付有证据的复盘结论并返回原任务。技能与共有资源演进交 507-skill，自动检查建设交 507-audit。",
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
      "reason": "旧版交付审查先迁至 507-review，现由 507-peer-review 承接；现行同名的 507-audit 负责项目规则与自动检查。",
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
      "consumers": [
        "507-explain",
        "507-source-material",
        "507-create"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "所有分析强制MiniMax-M3/图片API与固定key、只认新video_*命名",
          "reason": "厂商与专用文件是旧adapter合同，不是跨宿主方法；新方法可用真实宿主工具但不能伪造旧validator通过"
        },
        {
          "mechanism": "没有环境/业务调用仍把方法文本称为完成视频包",
          "reason": "观察方法、可用工具、真实取证和validator通过分别成立"
        }
      ],
      "id": "507-breakdown",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "事实/推断/未知、资料覆盖、来源锚点与支持边界已有一般合同",
        "语义模型只作线索；本地ASR/OCR/PTS/scene-cut限定时间；受限视觉搜索→增密抽帧→可见锚点回写；高承重声/画回原片核验；观察包交给内容/借鉴而非直接制作"
      ],
      "source": "archive/legacy/write/507-breakdown/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "489a1dc1e87b131ba84b93a774afe63ea98dfd7c38403fe725bdd1a04c6ac55a",
      "targets": [
        "lib/methods/design/media-study.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-source-material"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "固定 04-知识库/、Obsidian [[]] 和 Canvas 实现",
          "reason": "知识组织是方法；平台连接/目录是宿主和项目实现，优先既有 Obsidian/LingBranch/文件工具"
        },
        {
          "mechanism": "固定≥3与禁止所有脚本聚合",
          "reason": "语义成熟度与实质用户取舍保留，机械已定规则可由工具执行，不由数量和工具形式判职责"
        }
      ],
      "id": "507-cast",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "资料库原请求权限、对象/字段/关系沿库规则、内容证据建关系及读回",
        "成熟主题簇→回访/二次学习入口，定位/子主题/链接及一句定位/覆盖/更新时间/相关页；材料变动只更新受影响入口；不贴全文/凭空长章节"
      ],
      "source": "archive/legacy/write/507-cast/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "f0c680aee2c42d100029e15eedebf9adca19a6fbbb194e900c002061162a596c",
      "targets": [
        "skills/507-source-material/references/knowledge-organization.md",
        "skills/507-source-material/SKILL.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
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
      "source": "doc/90-归档/技能/507-deliver/SKILL.md",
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
        "507-explain",
        "507-create"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "必须从构造→表达→载体不跳层",
          "reason": "新合同允许已知问题直接处理后层，减少无效重复"
        },
        {
          "mechanism": "固定Mermaid类型名单绑定所有宿主",
          "reason": "渲染支持由当前宿主核；失败文字或表格回退继续保留"
        },
        {
          "mechanism": "没有读者反馈也宣称讲懂或可复述",
          "reason": "新合同明确只报解释与表达检查，需要实际反馈才成立"
        }
      ],
      "id": "507-explain",
      "reason": "旧版解释方法由现行同名入口 507-explain 和创作入口按需采用。现行入口还承接原 507-why 的项目调查职责。",
      "retained": [
        "定义的对象可指认，从场景建立概念；术语解释/黑盒/移除三选一；采用条件：定义或读者背景需要时",
        "保留事实与类比、代表性误解与反馈路径；采用条件：解释当前核心，不扩系统课程",
        "感知或条件操作确有收益才用临时观察件；采用条件：在隔离位置，说明模拟、验证和清理状态"
      ],
      "source": "archive/legacy/common/507-explain/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "83371d88755be5362540c7a414c180817085e4ab4f4e10f322c57d3745cba621",
      "targets": [
        "lib/methods/writing/explanation-progression.md",
        "skills/507-explain/references/explanation.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-explain",
        "507-design"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "每轮查证或切换都完整重写探索快照、唯一推荐下一skill",
          "reason": "完整上下文足够时增加重复摘要与路由；当前任务负责人可直答或持续原目标"
        },
        {
          "mechanism": "纯探索停止后必先切技能再处理已授权实施",
          "reason": "只读调查边界须保留，但内部动作完成不应终止原实施授权"
        }
      ],
      "id": "507-explore",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "读实际入口、指定版本、相关规范与现行要求，分清要求、实现和运行证据；采用条件：事实尚未成立时只补当前缺口，已有充分证据直接采用",
        "逐入口查校验、提交、状态写者、保存/恢复与最终消费者；采用条件：当前行为改动的影响存在具体未知时；不强制完整矩阵",
        "可验证候选保留依据、成立边界、反证和最小动作；采用条件：真实技术路径竞争且已有证据不足时"
      ],
      "source": "archive/legacy/common/507-explore/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "bc7782980273c5a26d9a5fa413c385cc26850441917635a0d4b24d150be509f3",
      "targets": [
        "lib/methods/evidence-and-decisions/evidence.md",
        "lib/methods/engineering/architecture-candidates.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-build"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "逐层单例→文件→包→全库机械扩大",
          "reason": "相称必要检查优先，现有效证据复用，新变化/失败/具体疑点才扩大。"
        },
        {
          "mechanism": "修复日志永久追加AGENTS或每故障造规格",
          "reason": "稳定行为/原因/回归沿职责归位，恢复既定行为不机械写新需求。"
        },
        {
          "mechanism": "独立507-fix活动入口",
          "reason": "同一工程入口承接原修复目标，详细方法留在do包内按修复模式读取。"
        }
      ],
      "id": "507-fix",
      "reason": "修复职责曾由 507-do 承接，现由 507-build 保留复现、根因、最小修复和原动作复验；旧 30 及后续版本分别保留原件。",
      "retained": [
        "完整错误与首个真实失败，预期/输入/环境/范围/版本先核，生产故障、规格变化、过时测试和环境分清。",
        "改生产前确定可重复故障信号，断言能拒原错；无确定信号缩小/观测，不症状猜改。",
        "假设→动作→实际结果→新信息；同类两次无新信息且无缩小暂停换诊断，有新信息继续。",
        "根因定位最早输入/状态/转换/时序偏离，报错点与症状分开；公开接缝优先，不巨大内部mock。",
        "最小根因修改沿已有所有者/复用入口，保护无关行为和存量数据，不第二写路、不无关重构、不伪绿。",
        "原动作同输入/条件/观察重放，相关回归与项目必要检查完成，新增旧违规和未覆盖分清。",
        "冲突核全部文件与双方意图，保合理改动，真实业务分歧回用户。",
        "临时插桩标记与敏感输出清理；稳定行为/回归/原因证据分别进规格/测试/doc，独立review与Git动作另立。"
      ],
      "source": "archive/legacy/code/507-fix/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "d1342f5b6887533567d46b7a65b7095c56dd23531bb69315d96d2735eb12a71a",
      "targets": [
        "skills/507-build/references/debugging.md",
        "lib/methods/engineering/engineering-evidence.md"
      ],
      "verification": "旧首次与原独审按原身份保留；本次合并的结构检查与独审另记，不继承自然任务采用或业务效果结论。"
    },
    {
      "consumers": [
        "507-create",
        "507-adapt"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "已有充分内容仍自动建创意卡、碎片化/比较，再写",
          "reason": "新直接进入合同已明确取消无用主链；资料充分即执行"
        },
        {
          "mechanism": "特定作者段首两个全角空格、固定作者尖锐模型、7/8遍固定审计、AI禁词绝对化",
          "reason": "项目格式和作者声音只能来自当前作品/明确约定，语义核对保留，机械遍数不证明结果"
        },
        {
          "mechanism": "AI工作流课程固定13步推进与一套在线表解法",
          "reason": "特定主题案例不能变成所有课程的通用合同；保留领域参考/来源不强制执行"
        }
      ],
      "id": "507-forge",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "三模式与局部润色、作者声线、指定手改、完整首稿责任、真实/准备材料状态、现场读法与段ID",
        "只读中文形状检查和适用边界",
        "解释同案检验：最小合理场景→首个可见缺口→一新区分→同案重跑→机制关系→迁移/反例",
        "标题机制差异/证据/兑现位置一起生成；承诺资源须真实可访问且可用；使用量/效果/第三方好评不互推",
        "实践真实因果链与图像证据位置；不同状态图不冒充时间迭代"
      ],
      "source": "archive/legacy/write/507-forge/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "a1dc986ad1d93e19fa15e98d7410eaa90d65507307721844984a980f829ffe57",
      "targets": [
        "skills/507-create/SKILL.md",
        "lib/methods/writing/explanation-progression.md",
        "lib/methods/writing/title-promises.md",
        "lib/components/tools/checks/check_prose.py",
        "lib/components/tools/checks/check_spoken.py"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-create"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "所有请求强制搜三目录并落 02-创意/候选/ 和 Canvas",
          "reason": "目录和状态权威属于真实项目；当前无写库目标不增加副作用"
        },
        {
          "mechanism": "固定2–5候选、HKR至少两项、多角色压测",
          "reason": "辅助启发不能成为无真实分歧的默认打分/凑数仪式"
        },
        {
          "mechanism": "必须进入 grill 才能继续",
          "reason": "新 create 可直接承接用户决定/原授权；实质取舍用 what方法而不强制身份跳转"
        }
      ],
      "id": "507-fuse",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "真实主线竞争、材料→推进承重、作者位置、反例/边界、候选不等于定案",
        "候选以题目/中心判断/受众入口/材料组合/论证推进/暂不采用解释/作品上限表达；仅需要候选池时保持候选而不顺带写全文",
        "传播目标明确时标题候选、真实点击理由、证据与正文兑现位置一起返回"
      ],
      "source": "archive/legacy/write/507-fuse/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "b5e71b3f10faa349ecc5dff88f7da997d8c78b708448b2bc3ebc96ae836a07e2",
      "targets": [
        "skills/507-create/SKILL.md",
        "skills/507-create/references/authorship.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-version-deliver"
      ],
      "decision": "retain",
      "dropped": [
        {
          "mechanism": "所有引用/标签/推送/渠道动作一律整个工作树干净",
          "reason": "与本次引用无关的改动不必清理或提交；精确引用/目标/验证成立即足，项目更严规则例外保留。"
        },
        {
          "mechanism": "推送每次必须新版本/日志或本地提交也先满足已提交前提",
          "reason": "动作模式前提分别核，对应旧合同有效区别保留。"
        },
        {
          "mechanism": "技能调用自动授权所有Git/安装/消息/渠道或每步重复确认",
          "reason": "具体授权与不变范围延续，同一范围连续完成；新增外部动作另核。"
        }
      ],
      "id": "507-git",
      "reason": "保留独立目标责任，重建到当前入口；旧目录只作来源。",
      "retained": [
        "只草稿、本地提交、精确引用推送/标签、定版发布、已有版本发布不同终点，已有范围授权持续有效。",
        "分支/提交/工作树/暂存/远端/身份核，本次/无关/归属未知分清，未知必要项仅阻对应动作。",
        "本地提交同步必要说明/Unreleased，复用有效验证，逐路径暂存读回，不全量暂存、混私密或无关、跳钩子。",
        "真实约定式提交后哈希/信息/保留状态核；不自动改版本、标签、推送。",
        "只推送不取得未提交内容提交权；只标签不要求远端、日志或版本变；既有版本复用定版不造新记录。",
        "新定版在实际应发布内容/版本规则/manifest/日志下精确提交标签，发布前一致性再核。",
        "远端精确引用及所指提交、渠道身份/registry/包版本/已有状态核，排除渠道跳过不增渠道。",
        "命令成功后独立读回每引用/版本/Release，分支成功不代其它渠道；多行文字文件提交。",
        "失败先外部对账，只瞬时/不变/安全可重复/无冲突最多重试一次；未知/身份变化/冲突停止，不强推覆tag或自撤已成外部动作。"
      ],
      "source": "archive/legacy/code/507-git/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "fc1a598d8f4344d619cc58eb6072e09d258cdc751af16f9fdab7e766bd36f6fb",
      "targets": [
        "skills/507-version-deliver/SKILL.md",
        "skills/507-version-deliver/references/actions.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-what"
      ],
      "decision": "retain",
      "dropped": [
        {
          "mechanism": "固定2–5选项、必须走完预列顶层分支、每分支强制大摘要",
          "reason": "信息充分即返回；新证据可让问题消失，候选按真实路径数量"
        },
        {
          "mechanism": "只对齐也先共同理解确认再做未授权实施",
          "reason": "只对齐应结束；父目标已授权则持续，新增动作按自身授权，不造额外确认门"
        },
        {
          "mechanism": "固定Mermaid五类/四种符号与被阻塞数量模板",
          "reason": "宿主与当前复杂度选择，图不是唯一信息源"
        },
        {
          "mechanism": "代码项目固定目录、ADR模板作为跨域必备",
          "reason": "当前权威职责保留，项目布局归setup/项目规范"
        }
      ],
      "id": "507-grill",
      "reason": "保留独立目标责任，重建到当前入口；旧目录只作来源。",
      "retained": [
        "先查事实，用户只承担目标、成本、责任、风险等实质取舍；采用条件：仍会改变下一动作且尚无决定",
        "依赖先前提、独立题可按工具支持批收，答后重算必要性；采用条件：真实问题依赖时，不提前问被阻塞分支",
        "冲突和持久化回最近当前权威，授权不因归宿扩大；采用条件：只有需要保存且已有该写入授权"
      ],
      "source": "archive/legacy/common/507-grill/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "ad0519061f1ebbdb926405f641e93c6965b0ef2501c1233065c01806f88ac1b2",
      "targets": [
        "skills/507-what/SKILL.md",
        "lib/methods/evidence-and-decisions/question-frontier.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-skill",
        "507-what",
        "507-track",
        "507-explain",
        "507-design",
        "507-create",
        "507-behavior-spec",
        "507-build",
        "507-peer-review",
        "507-work-issue",
        "507-task-dispatch",
        "507-version-deliver",
        "507-work-retro",
        "507-source-material",
        "507-adapt",
        "507-setup"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "普通每次任务默认交接、固定空模板或重抄正式材料",
          "reason": "旧合同本不默认；按接续成本选择必要信息"
        },
        {
          "mechanism": "交接一律本会话到此结束",
          "reason": "真实中断/转交可以结束；内部压缩或继续父目标不能提前停止"
        },
        {
          "mechanism": "自动抓聊天、发送摘要、改持久记录或接管写权",
          "reason": "交接没有新增这些权限，同一工作树写权须明确"
        }
      ],
      "id": "507-handoff",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "临时交接默认只在会话输出；正式资料只引用，敏感数据脱敏；采用条件：真实中断/换会话/压缩/转交时",
        "目标、决定、产物、实际位置、Git脏状态、验证、有效失败/排除、剩余依赖与下一人；采用条件：只有接续必要信息，按实际任务裁剪",
        "接手先核当前权威和较新用户修订，不从摘要补权限；采用条件：实际续办时，写权明确交回"
      ],
      "source": "archive/legacy/common/507-handoff/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "882a825c5314c4dacad2b3cc9300ad8596ad1eba67d65ec3f6c31e120ccdefa8",
      "targets": [
        "lib/methods/collaboration/continuation.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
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
        "507-explain",
        "507-design"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "独立inspect与强制随后simplify",
          "reason": "现有why/how可持有只读结果；报告请求可结束，原任务实施授权才继续，不新增路径依赖。"
        },
        {
          "mechanism": "固定20字段卡/所有代码一律全库扫描",
          "reason": "保留最低证据字段、完整候选去向和范围，不因字段/库大小套固定格式。"
        },
        {
          "mechanism": "更少文件/另有设计直接算交付缺陷",
          "reason": "改善机会与已违反要求的缺陷分清，review仍只审有依据的交付风险。"
        }
      ],
      "id": "507-inspect",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "用户指定范围与实际版本优先；未指定只读必要结构确定范围，不自动全库扫描。",
        "全过程只读，不补测不改源码/配置/文档/基线；报告仅获授权证据位置，不能绕过只读。",
        "代码观察必须定位到文件/符号/调用路径/测试事实或现象，每候选给置信度、依据和未知。",
        "浅模块/接口泄漏/手工状态协调/透传/接缝难测等信号沿真实维护负担追，不能只架构直觉。",
        "抽象收益连调用者少知细节、集中变更、稳定变化/生命周期/副作用和验证；删除测试区分复杂度消失或重现。",
        "旧内部入口/兼容/配置/双轨必须记录当前消费者与检索范围，未见消费者不等没有消费者。",
        "完整报告包含所有候选、不建议与未知、范围未覆盖、有关ADR、推荐与验证缺口，不只拣容易项。",
        "每候选公开行为不变量、设计约束、实质用户取舍与仍需第二层行为基线清楚；方向不是实现步骤/批准。",
        "只调查请求报告完成就停止；原目标有授权实施则回交完整报告逐项建立基线，修改/关闭/行为变化路由。",
        "候选并非缺陷，改变公开API/契约/产品行为归需求实施；不能把inspect变review或直接写入口。"
      ],
      "source": "archive/legacy/code/507-inspect/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "68572b2dd30670b90941613e632542a4ce21268335bfb5a405b609581b733939",
      "targets": [
        "lib/methods/engineering/architecture-candidates.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-work-issue"
      ],
      "decision": "retain",
      "dropped": [
        {
          "mechanism": "无ownership约定时当前登录用户自动为assignee",
          "reason": "登录身份不证明业务拥有者，未经指派不扩大个人承诺；保留未分派及缺口。"
        },
        {
          "mechanism": "固定所有平台都GitHub标签/负责人词表与命令",
          "reason": "实际项目和平台字段权威，缺标签不擅建；GitHub仍按真实规范核对。"
        },
        {
          "mechanism": "发现缺陷即自动远程建单/分派",
          "reason": "发现、追踪与向他人分派不同权限，旧/新均不能由技能名扩权。"
        }
      ],
      "id": "507-issue",
      "reason": "保留独立目标责任，重建到当前入口；旧目录只作来源。",
      "retained": [
        "draft/investigation/ready明示成熟度；调查态不伪装实施合同，充分需求可直接ready。",
        "同一对象原位升级，只有真实独立完整结果才按垂直切片拆分；不按schema/API/UI/测试水平切片。",
        "正文维护当前结论，历史留有效尝试、测试/原型/研究/决定变化；工程判断不伪装用户决定。",
        "ready接手者无需聊天即可理解目标/范围排除/依赖/验收；实现步骤不是需求。",
        "已有规格摘要回链唯一正文，不维护第二份全文；依赖用真实对象，来源链接授权内同步。",
        "依赖结论的证据在平台持久可访问并说明支持对象；聊天预览/本机路径/自报不足，隐私最小化。",
        "先准备正文和证据，再写对象及项目必要元数据，最后读回状态/正文/标签/责任/证据。",
        "发现问题、建单、评论、分派、关闭分别核权限；部分失败保留真实对象与待补，不重建或改权限凑完成。",
        "ready证据/决定失效退调查；只记录请求可停相应状态，父任务已授权实施时返回继续。"
      ],
      "source": "archive/legacy/code/507-issue/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "57211638c990fb6cc7f3683ff54029498f267f00501df75ef63e9ac65ad6b394",
      "targets": [
        "skills/507-work-issue/SKILL.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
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
        "507-source-material"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "没有明确沉淀请求也默认落 01-碎片/，扫描作品与全库",
          "reason": "长期库写入需原请求包含；当前备料不自动增加写库与全库访问"
        },
        {
          "mechanism": "原文摘要强制碎片化/固定冶金链",
          "reason": "独立材料门槛与自然直接工作保留，目录习惯留项目约定"
        }
      ],
      "id": "507-mine",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "可消费独立材料单元、同源复述去重、证据身份与支持上限",
        "沿真实库约定新建补充去重互链并读回，标签不自动证明关系",
        "与主题页维护结合的受影响索引/图谱更新与链接一致性"
      ],
      "source": "archive/legacy/write/507-mine/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "e57d9af100ebd51e33fdbeb043a7beaaf3a3ee880aad118505ccc48c39c4dd46",
      "targets": [
        "skills/507-source-material/SKILL.md",
        "skills/507-source-material/references/material-units.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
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
        "507-adapt",
        "507-create"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "自建officecli双载体生成器、六语言矩阵、固定2–3候选/确认口令、approved manifest硬绑定、固定1–3素材",
          "reason": "通用目标优先宿主presentations的实际合同；旧生产系统保全来源/回退，不重复重造。关键编辑性、来源、版本与真实渲染继续保留"
        },
        {
          "mechanism": "无指定载体自动降成HTML、未验证默认preset",
          "reason": "用户目标格式不能由工具不足静默替换；当前工具能力与可用实物分开"
        }
      ],
      "id": "507-ppt",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "认知台阶/notes分工/标题保义/真实材料/派生版本/实际PPTX检查",
        "语义关系×设计语言×呈现的分离、类型不能渲染器互换、真实目标原型、中文不可拆语义短语、最终截图而非zero issues",
        "真实PPTX原生文字/图表/表格/备注编辑验收与来源，目标工具缺失保持未完成"
      ],
      "source": "archive/legacy/write/507-ppt/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "1ffc1592b8418fa7d4c258ab49954466bbe3b146fa8b33eb3cf39b2d2282c535",
      "targets": [
        "lib/methods/writing/artifact-contract.md",
        "lib/methods/design/guides/target-design.md",
        "lib/components/tools/export/media-adapters.md",
        "lib/components/tools/export/artifact_receipt.py"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-behavior-spec"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "固定英文全模板、章节配额或每改需求必造完整PRD",
          "reason": "保留行为/验收关键字段，表达随真实项目和轻重任务裁剪。"
        },
        {
          "mechanism": "旧兄弟setup/grill/issue安装前提",
          "reason": "按原任务合同处理，不隐式依赖旧包；独立资源闭包。"
        }
      ],
      "id": "507-prd",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "承接已有确认和用户改稿，不重访谈；只有影响目标/范围/验收的真实用户取舍回交。",
        "项目语言和旧词义权威先核，已确认术语不丢失；读当前设计和决定依据。",
        "唯一现行规格优先原位更新，小改只补条目；恢复既定行为/无改义文字不机械造PRD。",
        "角色、触发、操作/公开调用、成功失败、范围排除、身份数据兼容权限恢复与可拒绝错误的验收清楚。",
        "规格描述行为而非逐文件实现；确认的接口/状态/数据约束可保留，内部框架和测试实现由执行者收口。",
        "迁移逐项保全来源/有效要求/排除与未完成，先候选后切换直接消费者，退出旧当前正文，不整份旧版本方案改名。",
        "已确认要求、实现缺口与验收证据分开；测试接缝与代表性跨入口/状态/恢复按风险裁剪。",
        "只规格请求止于规格，父任务已授权实施则返回继续；远程工单回链按对应授权。",
        "关键行为未知不伪定稿；没有TODO/TBD/空章伪装充分，先保原权威并继续明确部分。"
      ],
      "source": "archive/legacy/code/507-prd/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "77d3a0153efb35692ac52b94fecbdc2d7241d960f1172dff650bd1790417863d",
      "targets": [
        "skills/507-behavior-spec/SKILL.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-create",
        "507-source-material"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "旧 prospect→mine→fuse 固定身份链与作者库固定路径",
          "reason": "新合同已允许材料充分直达；采访是按需方法，不要求恢复30入口"
        },
        {
          "mechanism": "录音/ASR 宿主产品绑定",
          "reason": "原合同本就排除；保持宿主输入能力归属"
        }
      ],
      "id": "507-prospect",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "问题依赖、必要缺口、已有信息跳问",
        "作者/Agent/第三方身份、推进许可不是命题认可、引语与转述边界",
        "连续叙述任务；稳定上下文最高增益两三个独立缺口；依赖/矛盾/敏感才逐题；先具体后抽象；一般判断至少尝试反例；内部覆盖快照与会话材料交接"
      ],
      "source": "archive/legacy/write/507-prospect/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "0cb3e78bc5e7be46d20e41f5be440529d52e135bcd9449a243348cdd42dc698e",
      "targets": [
        "lib/methods/writing/author-interview.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-explain",
        "507-design"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "UI候选固定2～4个",
          "reason": "保留能区分结构的候选，数量由主问题决定。"
        },
        {
          "mechanism": "固定NOTES.md与必须原型目录名字",
          "reason": "保留问题/证据/隔离位置，避免把文件名当判断保障。"
        },
        {
          "mechanism": "原型后强制进入PRD/issue/全链",
          "reason": "返回原任务，充分时直接实施，只证据请求可以结束。"
        }
      ],
      "id": "507-prototype",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "一个具体可观察问题，现有文档/实现/测试/推理不足，观察更低成本，收益高于创建/试玩/验证/清理且结果改变决定，五条件同时成立才制作。",
        "正式实现更小安全或结论不改变行动时跳过；成本接近正式实现或不能区分候选时停止。",
        "一个原型一个主问题，假设、支持/否定信号、运行方式、观察范围、停止条件和清理责任清楚。",
        "临时实现放明确可丢弃的隔离范围，优先既有语言/依赖，默认内存/假数据/只读，不连接生产写操作或不可逆系统。",
        "逻辑暴露动作后状态、可行性只做关键探针、视觉候选有真实结构差异；先冒烟核观察件不是坏环境。",
        "Agent可完成观测，只有用户拥有的体验取舍才试玩；supported/rejected/inconclusive与实际反例/未覆盖分清。",
        "先保全观察与结论，再删除外壳/经重写吸收/登记暂留条件和清理责任；临时壳不自动升生产。",
        "证据回交调用问题；正式实现重新设计、测试和审查，原型运行不能冒充生产交付。"
      ],
      "source": "archive/legacy/code/507-prototype/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "e350a1445d8dc721abadd60f6d049dfa7040de579c7f37a68a3f323553ac34f2",
      "targets": [
        "lib/methods/engineering/probe-lifecycle.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-adapt",
        "507-create"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "默认打开旧本地工作台、固定1500×2000/两字体/本地Chrome运行时/旧schema/固定路径",
          "reason": "属于现存软件实现，不作为通用写作/适配合同；旧原件保全可回退，是否迁成组件按真实消费者核定"
        },
        {
          "mechanism": "普通图卡任务必交7种状态文件/清单/HTML/多格式",
          "reason": "用户请求目标文件和必要复验是终点，未请求载体不自动扩大交付"
        }
      ],
      "id": "507-rednote",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "全文图卡默认、摘要须明确提炼、保护手改主稿与派生、实际载体证据独立",
        "真实内容视觉候选、最密/首末/来源/窄屏核查",
        "语义组件/整体语言/局部呈现分离；字体度量影响真实换行，固定物理页是最终阅读切片；必要图/表/代码不得切失可读内容",
        "输出图片目标必须由真实图像/页面导出工具完成；LivePhoto/公众号封面对保留明确按需适配与失败边界"
      ],
      "source": "archive/legacy/write/507-rednote/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "a95065cdacfa969aad6bb2b8a2ba3f2220ff305bda9b96b490320043f2cc9ab4",
      "targets": [
        "lib/methods/writing/artifact-contract.md",
        "lib/methods/design/guides/target-design.md",
        "lib/components/tools/export/media-adapters.md",
        "lib/components/tools/export/artifact_receipt.py"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-create",
        "507-adapt"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "仅特定completed四文件且零迁移、固定七文件/目录和video_remake骨架脚本",
          "reason": "证据完成门与蓝图可消费性保留；已有项目等价文件沿用，普通制作不用新状态库；脚本不能代替创作判断"
        }
      ],
      "id": "507-remix",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "作者主线/来源身份/真实目标/关键事实/制作内容分工仅有一般边界",
        "抽象可迁移手法、来源冲突处理、明确不复制逐句主题/身份/品牌/独特画面、原创叙事任务→分镜/风格/工具无关蓝图、制作交接缺口"
      ],
      "source": "archive/legacy/write/507-remix/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "498ba81fd22093062d345314906024760938b92c518ff8c35b3446f309ca0c78",
      "targets": [
        "lib/methods/design/media-study.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-explain",
        "507-design",
        "507-create",
        "507-source-material",
        "507-skill"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "将完整调研强制独立skill、固定来源数或并行数",
          "reason": "小查证可在原任务内部完成；独立报告才有委托价值"
        },
        {
          "mechanism": "默认落盘或新建资料库",
          "reason": "旧合同也默认轻产物，持久化需真实消费者和权限"
        }
      ],
      "id": "507-research",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "明确证据问题，按独立子问题查一手来源，风险决定深度；采用条件：简单查证最短；重大路线/公开主张补反例和替代",
        "数字单位时间对象范围与因果逐主张回原文，保留冲突；采用条件：影响结论的关键主张",
        "取证失败仍交已成立部分、待核与影响，不用摘要补引用；采用条件：访问、搜索、额度或原件缺失",
        "传播借鉴交标题点击理由、正文兑现、效果证据及迁移条件；采用条件：只有当前目标包含传播/涨粉/业务增长"
      ],
      "source": "archive/legacy/common/507-research/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "4499a53dec2c8dabff1537bd19113bc5efef161a2d405978b1c70a8862899b46",
      "targets": [
        "lib/methods/evidence-and-decisions/external-research.md",
        "lib/methods/evidence-and-decisions/evidence.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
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
      "decision": "retain",
      "dropped": [
        {
          "mechanism": "固定大报告模板/emoji严重性格式与Recommended Next Mode必填",
          "reason": "保留可消费证据/结论/返回，用真实任务可读表达，不以模板字段数判质量。"
        },
        {
          "mechanism": "实施者切换角色自称独立review",
          "reason": "旧只读边界保留且新独立性更明确，另一执行者和所读实际版本必须成立。"
        },
        {
          "mechanism": "review变全库架构寻找或代修",
          "reason": "明确差异审查与候选调查权限/产物分开。"
        }
      ],
      "id": "507-review",
      "reason": "保留独立目标责任，重建到当前入口；旧目录只作来源。",
      "retained": [
        "明确用户范围优先，未指定核暂存/未暂存/相关未跟踪、分支对已核主干；干净不等无差异，缺基准不猜判通过。",
        "标准/要求/有证据质量风险三个视角，现行规范/需求/决定/实际运行事实权威，个人偏好不成规则。",
        "只读不源码/测试/配置/规则/基线/状态写入，不补测不代修；报告授权证据位置不绕只读。",
        "规范依据/适用/退役、PROGRESS当前与历史/未完成/依赖、导航入口/权限/需求消费者实际一致。",
        "真实调用/写入所有者/时序/保存恢复/最终消费者与源码版本核，注释和绿灯不代行为证据。",
        "质量发现可定位、依据/影响/严重性/置信/必要动作清楚，架构偏好连真实负担，不能把一般改进机会判缺陷。",
        "已有检查核副作用和许可，新旧违规/例外/未覆盖分别，不因补证扩权或刷新基线。",
        "结论绑定实际版本/差异与未覆盖，修正后另一执行者复核相关变化；无阻塞不声称业务接受/发布。"
      ],
      "source": "archive/legacy/code/507-review/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "3e986f852afc0ed073bf9001a39bb950503f49b3814814909addc839c0b0f95c",
      "targets": [
        "skills/507-peer-review/SKILL.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-setup"
      ],
      "decision": "retain",
      "dropped": [
        {
          "mechanism": "初始化所有项目必造整套文件或按旧布局直接判例外",
          "reason": "保留职责和风险裁剪，退出文件配额与布局作为权威的默认；无消费者不造空文件。"
        },
        {
          "mechanism": "项目维护作为总控开发/顺手工具建设或全局配置写入",
          "reason": "文档维护结果独立，业务和平台权限须由原任务授予。"
        },
        {
          "mechanism": "旧507-map/507-prd/507-grill硬路由或兄弟包隐式依赖",
          "reason": "新入口直接按合同消费结果，资源完整随包；不恢复旧身份。"
        }
      ],
      "id": "507-setup",
      "reason": "保留项目工作依据与导航的独立目标责任，升格为主要入口507-setup；规格与工单仍由原次要职责承接，两份单消费者方法归入setup包内。旧目录及迁移前方法保留来源身份。",
      "retained": [
        "按项目依据/导航/只读巡检/指定全局四种请求选择最小范围；局部地图不自动跑规范巡检。",
        "项目根、有效版本、用户手改、已确认结论、工作树、唯一写入者和受保护边界先核对；时间戳不自动取得权威。",
        "导航仅地图与必要上下级，不能改规范、设计、词义、进度、规格或业务实现正文；同一请求已授权迁移则连续完成直接引用。",
        "依据建立按真实生命周期、持久化、外部系统、发布与协作风险选择完整或精简职责，不以行数或文件数作阈值。",
        "README定位入口、AGENTS稳定规则、GLOSSARY领域词义、DESIGN共用体验、spec现行行为、doc理由/安排/历史、PROGRESS当前快照、工单细项/历史分别维护。",
        "文档只在内容与消费者成立时创建，不预造空规范、进度、百分比、负责人或运行能力。",
        "规则写入或退役须有具体防错对象、适用条件和依据，既有规则优先校准；可靠承接、风险与恢复先核对，不按固定周期清空有效保障。",
        "PROGRESS只维护当下目标、必要完成证据、未完成/依赖与下一动作；阶段切换先保全历史与未完成，README只回链。",
        "全局规则仅处理明确目标文件，保持跨项目稳定约束；不混私人路径、项目状态、宿主机制，不顺带迁移当前项目。",
        "存量迁移逐项来源映射、差异核对、隔离候选、含义/覆盖验证、同步正文和消费者、退出旧维护、明确外部待同步。",
        "已有工程检查核实际策略/纳管/新旧违规/例外/未覆盖；缺必要机制交工程建设，不用文字或零源码绿灯冒充保障。",
        "走查要求→共用规则→实现→验证路径；巡检、迁移、实现可用、人工接受、提交发布分别成立。"
      ],
      "source": "archive/legacy/code/507-setup/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "2733198dc801fde5ebafd0769d9a3af0d620a2d720372aed257719b554046bec",
      "targets": [
        "skills/507-setup/references/project-foundation.md",
        "skills/507-setup/references/project-navigation.md",
        "skills/507-setup/SKILL.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-design",
        "507-build"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "每项固定20字段卡和以卡数量完整代表收益",
          "reason": "保留观察、置信、范围、不变量、消费者、基线、信号和结果，可在既有报告表达，不强造额外状态表。"
        },
        {
          "mechanism": "inspect推荐即必须改/必须先inspect才simplify",
          "reason": "直接指定范围可实施，候选仍逐项门，关闭是有效结果。"
        },
        {
          "mechanism": "内部重构名义偷改公开行为",
          "reason": "退出本模式按真实需求授权处理，行为不变约束保留。"
        }
      ],
      "id": "507-simplify",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "指定范围/完整inspect报告为输入，报告当前有效且完整消费，未指定不全库扫。",
        "代码观察/置信是第一层，改前行为基线与可执行信号是第二层；推荐强度不能替授权与证据。",
        "公开API、契约、兼容数据、错误时序、持久化事件与资源生命周期保持；确认无消费者且非公开旧内部路径才可清理。",
        "每项明确比较什么/何结果通过；基线不足先补验证或有证据关闭，不能先修改。",
        "逐项修改并验证/带证据关闭/行为变化退出三结果，不要求每候选都改，不只拣容易项。",
        "收益连接调用者少知细节、减少重复/状态协调、局部性/深度/可测性；删除测试防无益抽象，接缝按真实边界。",
        "小步可恢复，状态/跨模块核所有者、复用路、公开入口、时序恢复；不得悄扩写范围。",
        "原基线信号与受影响调用者/失败路径回归，适用检查新旧违规分别，不刷新基线/删覆盖/改断言遮失败。",
        "完整输入逐项结果与未覆盖交回，必要地图同步，独立review另立结果。"
      ],
      "source": "archive/legacy/code/507-simplify/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "c0d66d7fbc22e6608bb8f9875fe56b4bf72ec1ee706908eae62674f1b6548110",
      "targets": [
        "lib/methods/engineering/behavior-preserving-change.md",
        "skills/507-build/SKILL.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-skill"
      ],
      "decision": "retain",
      "dropped": [
        {
          "mechanism": "沿旧30身份重新分目录或自动隐藏旧包",
          "reason": "当前从任务与消费者重新组织，旧材料不是新入口"
        },
        {
          "mechanism": "所有来源方法都默认常驻或读大参考",
          "reason": "按条件使用并减少调用者需知细节"
        }
      ],
      "id": "507-skill",
      "reason": "保留独立目标责任，重建到当前入口；旧目录只作来源。",
      "retained": [
        "任务/消费者/输入结果权限决定技能、包内方法、共有方法、工具或项目权威；采用条件：规划、拆合、重构时",
        "入口保留最低合同，按条件读参考，单包携完整普通资源；采用条件：创建或改结构时",
        "源与消费者同步、身份/链接/闭包/实际行为回放分层核验；采用条件：触发、权限、产物或资源变化时"
      ],
      "source": "archive/legacy/common/507-skill/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "18fe2c3624552fb4454d4acf7a46f56064f4d7576f01d2e1dfe9c9bec12f2406",
      "targets": [
        "skills/507-skill/SKILL.md",
        "lib/components/tools/projections/library_view.py"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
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
        "507-create",
        "507-adapt",
        "507-build"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "至少两轮、9个粗稿、5–10正例/2–3负例、留2弃1",
          "reason": "固定数量与成本未被任务证明，已有偏好可直接承接"
        },
        {
          "mechanism": "每个方向定稿必拆层和离线组合台，必写一键机械脚本",
          "reason": "只有实际复用/操作需要才做；不把通用提示变成未实现工具承诺"
        },
        {
          "mechanism": "没有自动判据就不能直接做/替用户强制审美决定",
          "reason": "局部机械检查与主观推荐可共存，用户可明确授权Agent选择；接受状态照实"
        }
      ],
      "id": "507-taste",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "观点、受众与真实画面前提先明确；用户感受与机械验收分开；采用条件：视觉方向未定且候选有比较价值",
        "粗稿有结构差异，反馈含保留/排除/可得理由，维度推断与确认分开；采用条件：当前方向还不明确",
        "需要归因时控制其它条件，只改当前变量；无新信息返回前提；采用条件：收敛比较或连续失败",
        "结果绑定观点前提、候选版本与实际检查；偏好变化复核依赖；采用条件：需要续用方向记录"
      ],
      "source": "archive/legacy/common/507-taste/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "7cc68b1864ed8a6d5c7822343ab3ccc0d0ad5d586b7c81742818d39bd4edb9f5",
      "targets": [
        "lib/methods/design/visual-direction.md",
        "lib/methods/design/guides/target-design.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-build"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "先写测试关键词自动授权生产GREEN",
          "reason": "以当前任务可写范围为准，缺生产授权停有效RED。"
        },
        {
          "mechanism": "所有普通测试和实施强制完整TDD",
          "reason": "保留各自完成终点，明确测试先行才完整循环。"
        },
        {
          "mechanism": "每项测试必须独立技能/固定测试层级仪式",
          "reason": "implement已经有完整不同模式合同，私有testing方法足够。"
        }
      ],
      "id": "507-test",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "测试维护/环境修复、只跑/只读诊断、明确TDD实施、只先写测试禁止实现四边界独立，普通测试不授生产权。",
        "公开API/CLI/页面/真实用户行为优先，已有框架惯例复用，mock只真实系统边界不模拟内部协作者。",
        "断言拒代表性错误结果，存在/保存/类型/无异常不足以验用户目标；视觉/语义/外部能力保未覆盖。",
        "失败分类生产错误/规格变化/过时测试/fixture编译依赖环境，不改预期遮红；故意错类型只测试。",
        "最小有意义主路径/边界/错误，不内部镜像、无效全组合或巨大对象堆专用架构。",
        "TDD明确授权逐个垂直行为RED→GREEN→REFACTOR，有效RED行为缺失不是环境错，全绿才重构。",
        "只测试有效RED后停止不进入GREEN；普通实施不自动TDD，修已知故障用根因方法。",
        "必要检查后新变化/失败/具体疑点才扩大，证据绑定版本/环境，独立review另立结果。"
      ],
      "source": "archive/legacy/code/507-test/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "b63ccd61587148b82b128e3c7fa803d57737641edbf69ab8eb8ecb3f428e21b5",
      "targets": [
        "skills/507-build/references/testing.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-build",
        "507-adapt"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "独立UI入口与必须先taste采样/固定候选数",
          "reason": "充分要求直接implement；方向缺口用共有候选与反证，不重走形式流程。"
        },
        {
          "mechanism": "Apple风格/弹簧/玻璃/动画库/固定px或时长默认",
          "reason": "原旧合同已拒绝通用化；保留平台按需验证和目标体验。"
        },
        {
          "mechanism": "静态图、DOM或构建绿灯证明完整UI使用",
          "reason": "保留实际动作/正式结果/目标渲染与未覆盖范围。"
        }
      ],
      "id": "507-ui",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "已有需求、指定基座、用户改稿与方向足够直接完成，局部不重做全产品设计；只建议/样稿/独立审查分别停止。",
        "沿现有组件、样式、语义与业务通路落地；共用设计与具体行为/验收分别归位，不另建第二份正式状态。",
        "动作串起输入/草稿、激活、处理中、正式结果与失败/未知恢复；输入焦点校验可用性选择进度可并存。",
        "即时反馈与实际保存/接收/审批/执行/完成分清；防重复不锁住合法输入/取消/暂停。",
        "结果未知回查原操作、身份和幂等；旧响应失效、权限变化和部分成功按对象与阶段处理，保留有效输入。",
        "字段标签、有效默认/保存/未选/失效/无权限/无选项分清；日期业务含义/时区/端点单位可靠，不静默填第一项。",
        "tab与路由链接语义分清，选中与焦点分清，键盘/隐藏面板/账号边界/阅读和草稿保持。",
        "搜索处理输入法、清空、旧响应、加载无结果失败；重要错误可回看和恢复，不只短时toast。",
        "容器按任务、提交退出边界选择；动效可中断追最新状态、直接操控偏移/取消/速度保留，减少动效等价反馈。",
        "图标/文案/长短内容/主题/合成材质/字号缩放与目标平台核，示例数值不作通用阈值；平台细节按需且先复用。",
        "实际目标环境渲染并操作关键路径；源码/DOM/构建/截图不代完整使用，自动与视觉证据分开。",
        "范围内规格/设计与运行记录同步，产品行为/权限/数据变动独立review；adapt采用共有交互不扩工程或业务权限。"
      ],
      "source": "archive/legacy/code/507-ui/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "06c751c58610c08a5ab6ac289fc7507619b2bf6fb2b3997ce8349ebd5f72c920",
      "targets": [
        "lib/methods/engineering/interaction.md",
        "lib/methods/design/guides/interaction-detail.md",
        "lib/methods/design/guides/containers-and-motion.md",
        "lib/methods/design/guides/apple-interaction.md"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-create",
        "507-adapt"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "新片首选Remotion及Studio固定依赖、另外构建通用视频引擎层",
          "reason": "用户要求优先宿主HyperFrames/成熟制作；保留已有项目引擎并走真实合同，不重造maker"
        },
        {
          "mechanism": "所有成片无论明确授权仍要求一句固定当前版最终渲染口令",
          "reason": "建议通用方法承接当次输出授权；已有项目明确审片门保留，所见所听变动旧确认失效继续保留。此为明确机制取舍，由另一执行者独立核对本次授权相容性与现行授权相容"
        },
        {
          "mechanism": "剪映/CapCut工程与发布",
          "reason": "旧合同排除，本轮仍排除，不由普通制作引入"
        }
      ],
      "id": "507-video",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "成熟旁白/内容与呈现分工、目标媒体真实验收与发布隔离、安全替换有一般合同",
        "现有项目原位状态、素材角色与真实元数据、主时间及版本失效、当前可播放预览/审片、最小重跑/保留母版、全片音画与真实规格回执",
        "产品真实功能→允许主张/安全状态/设计令牌→styleframe→功能镜头映射→分镜后真实采集→音乐条件→独立关键帧终检"
      ],
      "source": "archive/legacy/write/507-video/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "55fcb0f9513e1091db3f2d8e6c08600682a61107c5c193b4d0e53fd54870c0bc",
      "targets": [
        "lib/methods/design/media-production.md",
        "lib/components/tools/export/media-adapters.md",
        "lib/components/tools/export/artifact_receipt.py"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
    },
    {
      "consumers": [
        "507-explain",
        "507-design",
        "507-adapt",
        "507-task-dispatch",
        "507-visual-explain"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "固定三栏、全局力导向、动效、框架或宿主安装",
          "reason": "原旧合同本已不默认；当前实际载体选择继续按理解动作"
        },
        {
          "mechanism": "关键词自动映射即语义/能力数量或完成",
          "reason": "机器抽取仅候选，无映射不等于零能力，状态从实际实现与证据来"
        }
      ],
      "id": "507-visualize",
      "reason": "旧入口的理解方法由共有资源维护。2026-10-24 建立的同名图解入口现已改名为 507-visual-explain；其他消费者按需使用这些共有方法。",
      "retained": [
        "先确定理解动作，对象稳定身份/版本与事实/候选分开；采用条件：已有材料需要关系探索、条件观察或同条件比較",
        "关键边有类型、方向、条件和可定位依据；采用条件：引用/依赖/调用/时间/接力/同类不混",
        "单内容维护源，多视角仅派生；选择返回恢复与真实操作一致；采用条件：交互工具或阅读站",
        "语义和操作分别验收；无映射/未知/空结果分别表达；采用条件：理解工具交付，不能用截图或节点存在代替操作"
      ],
      "source": "archive/legacy/common/507-visualize/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "09f4cb86602bd7f8371c99d1faf88d4688765a7f6ded1fa69df31a1fc581e4de",
      "targets": [
        "lib/methods/design/visual-understanding.md",
        "lib/methods/writing/clear-expression.md",
        "skills/507-visual-explain/SKILL.md"
      ],
      "verification": "原方法保留；同名次要入口的结构与试用结果见当前进度，不能由名称恢复推断旧版所有载体已验证。"
    },
    {
      "consumers": [
        "507-create",
        "507-adapt"
      ],
      "decision": "merge",
      "dropped": [
        {
          "mechanism": "所有TTS必须Voicebox、daily/precision Qwen模型和默认1.2倍速",
          "reason": "普通配音复用宿主media-use；本地本人声音是专用adapter，默认参数与能力归其实际版本而非通用方法"
        },
        {
          "mechanism": "能力读取/已安装当作声音许可；自动转写当作声音相似验收",
          "reason": "原有效禁止边界保留，不以工具成功冒称用途授权或人的听感接受"
        }
      ],
      "id": "507-voiceover",
      "reason": "保留有效动作与条件，按实际任务合并到现有职责、共有方法或组件；退出旧独立入口身份。",
      "retained": [
        "旁白内容/稳定段ID/发音说明/估时不是实测/上游变动失效",
        "声源身份/用途授权、短试听、实时兼容/终态、最终音频主时间、段级manifest/哈希与未覆盖听感",
        "既有voicebox_narrate.py可独立保全为本地组件，保持标准库/FFmpeg/Voicebox与当前服务实际contract，不新建wrapper/MCP"
      ],
      "source": "archive/legacy/write/507-voiceover/SKILL.md",
      "sourceRevision": "a4c28d19bfea418333ff1487a958d33b797f2308",
      "sourceSha256": "684def2f97612c2902a3b62978fad0f65799655b52526a8fa2752568b35d2a8d",
      "targets": [
        "lib/methods/design/media-production.md",
        "lib/components/tools/export/media-adapters.md",
        "lib/components/tools/export/artifact_receipt.py"
      ],
      "verification": "本轮已完成源码与消费者登记；静态映射不代表新方法实际遵循或正式业务通过。"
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

