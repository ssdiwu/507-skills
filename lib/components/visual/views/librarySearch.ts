import type {LibraryData} from './model'

type Skill = LibraryData['skills'][number]

// Equivalent task vocabulary, independent of the skills that own the examples.
const taskVocabulary = [
  ['错别字', '错字', '笔误'], ['讲稿', '演讲稿', '发言稿', '口播稿', '演说稿'],
  ['幻灯片', 'ppt', '演示文稿'], ['口语', '口语化', '大白话', '口头', '说人话'],
  ['修复', '修好', '修一下', '修一修'], ['故障', 'bug', '报错', '坏了', '坏掉了'],
  ['比较', '对比', '比一比'], ['方案', '办法', '做法'],
  ['回退', '回滚'], ['核对', '核实', '核验'], ['工单', '问题单'],
  ['复盘', '回顾'], ['拍板', '敲定', '定下来', '定了'], ['交接', '交班'],
  ['采访', '访谈'], ['提醒', '提示我'], ['截止日期', '截止日', '最后期限', '截止时间', 'deadline'],
  ['检查', '排查', '查一查', '查一下'], ['审查', '评审', '审阅', 'review'], ['代码', '源码', '源代码', 'code'],
  ['合并请求', 'pr', 'pull request'], ['更新日志', '变更日志', 'changelog'], ['发布说明', 'release notes'],
  ['崩溃', '闪退', '崩了'], ['登录', '登陆'], ['定位', '找出', '找到'], ['原因', '根因', '为啥', '为什么'],
  ['死代码', '无用代码', '废弃代码'], ['没人用', '没人调用', '不再使用', '用不到'],
  ['清理', '清除', '删掉', '删除', '移除', '去掉'], ['重复', '冗余', '重复项'], ['测试', 'test'],
  ['实现', '开发', '新增'], ['功能', 'feature'], ['界面', 'ui'], ['布局', '排版'], ['改版', '重新设计'],
  ['调整', '修改', '改动'], ['梳理', '整理', '理清', '理一理'], ['解释', '讲清楚', '讲解', '讲讲', '说明一下'],
  ['理解', '看懂', '了解', '熟悉', '读懂'], ['陌生项目', '新项目', '新仓库'], ['项目', '工程'],
  ['确定', '明确', '定下'], ['优缺点', '利弊'], ['标准', '条件', '准则'],
  ['统一', '对齐'], ['概念', '术语'], ['叫法', '名称', '命名'], ['边界', '界限'],
  ['归纳', '总结', '汇总'], ['拆分', '拆解', '拆成'], ['计划', '规划'],
  ['并行', '同时', '并发'], ['分工', '派工', '分配'], ['智能体', 'agent', '助手'],
  ['继续', '接着', '续办', '接着做'], ['待办', '待办事项', 'todo'], ['上次', '上回', '之前'],
  ['完成', '做完', '办完'], ['交付', '交差'], ['文件', '文档'],
  ['规则', '规范', '规矩'], ['门禁', '关卡'], ['阻止', '拦截', '拦住'], ['技能', 'skill'],
  ['来源', '出处'], ['资料', '材料'], ['原文', '原始内容'], ['演示', 'demo'], ['动画', '动效'],
  ['点击', '点按'], ['鼠标', '光标'], ['拖拽', '拖动'], ['截图', '截屏'],
  ['润色', '改稿', '修订', '改一改'], ['语气', '口吻', '语调'],
  ['开场白', '开场词'], ['结束语', '收尾'],
  ['文章', '稿子', '文稿'], ['改写', '改成', '换成', '改为', '转成', '变成'], ['做成', '制作成'],
  ['文案', '文字'], ['用途', '干嘛', '做什么', '干什么'], ['反馈', '吐槽', '意见'],
  ['取舍', '权衡', '优先考虑'], ['顺序', '先后', '次序'], ['撰写', '起草'],
  ['文档导航', '文档索引'], ['步骤', '流程步骤'],
  ['教训', '踩坑', '踩过的坑'], ['问题', '难题'], ['建议', '推荐'],
  ['时序图', '顺序图'], ['执行', '实施'], ['重述', '换个问法', '重新表述'],
]
const canonical = new Map(taskVocabulary.flatMap(group => group.map(term => [term, group[0]] as const)))
const vocabulary = new RegExp([...canonical.keys()].sort((a, b) => b.length - a.length)
  .map(term => /^[a-z ]+$/.test(term) ? `\\b${term}\\b` : term).join('|'), 'gu')
const normalizeTask = (text: string) => text.normalize('NFKC').toLowerCase()
  .replace(vocabulary, term => canonical.get(term)!)

// Every meaningful phrase must occur in one source. A filler or a short
// verb can connect phrases but cannot establish a match by itself.
const filler = /(?:如何|怎么|哪些|哪个|什么|有啥|帮我|帮忙|给我|请问|麻烦|我想|能不能|可以|一下子?|一些|一点儿?|稍微|太多|还没|这个|那个|这些|那些|这次|那次|[一这那][个份篇封张段套下条遍种]|更(?!新)|[请把将给我这那了的得些个吗呢吧啊])+/uy

function taskTerms(query: string) {
  if (query.length > 128) return []
  return normalizeTask(query).split(/[\s,、。?!]+|(?<=[a-z])(?=\p{Script=Han})|(?<=\p{Script=Han})(?=[a-z])/u).filter(Boolean)
}

function matchTask(terms: string[], source: string) {
  const text = normalizeTask(source)
  let anchored = false
  for (const term of terms) {
    // Explore overlapping splits without discarding unfamiliar words.
    const reachable = new Set([0])
    for (const start of reachable) {
      filler.lastIndex = start
      if (filler.test(term)) {
        reachable.add(filler.lastIndex)
        continue
      }
      if (start === term.length) continue
      const verb = term[start]
      if (/[改写画查修做看删跑排]/u.test(verb)
          && (text.includes(verb) || (verb === '改' && text.includes('调整')))) reachable.add(start + 1)
      for (let end = start + 2; end <= term.length; end++) {
        if (!text.includes(term.slice(start, end))) break
        reachable.add(end)
        anchored = true
      }
    }
    if (!reachable.has(term.length)) return false
  }
  return anchored
}

// When a short, unspaced request has no full match, show why a suggestion
// is related. Never combine unrelated examples or weaken explicit word filters.
const fillers = new RegExp(filler.source, 'gu')
function partialPhrase(query: string) {
  return normalizeTask(query).replace(fillers, '')
}

function partialMatch(phrase: string, skill: Skill) {
  if (!/^\p{Script=Han}{3,24}$/u.test(phrase)) return
  const sources = [
    skill.displayName, ...skill.examples,
    ...skill.description.split(/[。！？；]/u).filter(line => !line.includes('507-')),
    ...skill.input.split(/[，。；]/u),
  ]
  const characters = Array.from(phrase)
  const pairs = new Set(characters.slice(1).map((char, i) => characters[i] + char))
  let best = 0
  let evidence = ''
  for (const source of sources) {
    const text = normalizeTask(source)
    const hits = [...pairs].filter(pair => text.includes(pair))
    if (hits.length <= best) continue
    // One word suffices only for a short request. Longer requests need
    // multiple matching pairs, avoiding accidental matches on generic verbs.
    if (hits.length * 3 < pairs.size || (hits.length === 1 && /^(修复|处理|整理|生成|解释|使用|调整|需要|一个|一下|已经|内容|结果|问题|帮忙)$/.test(hits[0]))) continue
    best = hits.length
    evidence = '部分匹配 · ' + source
  }
  return best ? {item: skill, rank: -best, evidence} : undefined
}

export function searchLibrary(data: LibraryData, skills: ReadonlyMap<string, Skill>, query: string, roleFilter: 'all' | Skill['role']) {
  const queryText = query.trim().toLowerCase()
  const words = queryText.split(/\s+/)
  const terms = taskTerms(queryText)
  const matches = (...terms: string[]) => terms.some(term => term.toLowerCase().includes(queryText))
  const previousNames = Object.entries(data.previousLabels)
  const exactTarget = previousNames.find(([name]) => name.toLowerCase() === queryText)?.[1]
  const previousMatches = new Set(previousNames.filter(([name]) => matches(name)).map(([, id]) => id))

  function skillRank(item: Skill, literal?: string) {
    if (item.name.toLowerCase() === queryText || item.displayName.toLowerCase() === queryText) return 0
    if (exactTarget) return item.name === exactTarget ? 1 : null
    if (previousMatches.has(item.name) || matches(item.name, item.displayName, ...item.aliases)) return 1
    if (matches(item.description)) return 2
    if (literal) return 3
    return null
  }

  const foundSkills = data.skills.flatMap(item => {
    if (roleFilter !== 'all' && item.role !== roleFilter) return []
    if (!queryText) return []
    const literal = item.examples.find(example => words.every(word => example.toLowerCase().includes(word)))
    const rank = skillRank(item, literal)
    if (rank !== null) {
      const description = item.description.split(/[。！？]/u).find(sentence => matches(sentence))
      const evidence = literal ? `示例 · ${literal}` : rank === 2 ? `用途 · ${description ?? item.description}` : undefined
      return [{item, rank, evidence}]
    }
    if (exactTarget || !terms.length) return []
    if (matchTask(terms, item.displayName)) return [{item, rank: 4, evidence: `近似名称 · ${item.displayName}`}]
    const related = item.examples.find(example => matchTask(terms, example))
    if (related) return [{item, rank: 5, evidence: `近似示例 · ${related}`}]
    // Handoff clauses refer to other skills. Do not promote them as task matches.
    const clause = item.description.split(/[：，。！？；]/u).find(part => !part.includes('507-') && matchTask(terms, part))
    if (clause) return [{item, rank: 6, evidence: `近似用途 · ${clause}`}]
    const input = item.input.split(/[，。；]/u).find(part => matchTask(terms, part))
    return input ? [{item, rank: 7, evidence: `相关输入 · ${input}`}] : []
  }).sort((a, b) => a.rank - b.rank)
  const foundResources = data.resources.filter(item => matches(item.source, item.title))
  const foundLegacy = data.legacy.filter(item => exactTarget
    ? item.id === exactTarget && !skills.has(exactTarget)
    : matches(item.id) || (!skills.has(item.id) && previousMatches.has(item.id)))
  if (!foundSkills.length && !foundLegacy.length && !foundResources.length && terms.length === 1 && !exactTarget) {
    const phrase = partialPhrase(queryText)
    const suggestions = data.skills.flatMap(item => {
      if (roleFilter !== 'all' && item.role !== roleFilter) return []
      return partialMatch(phrase, item) ?? []
    }).sort((a, b) => a.rank - b.rank)
    foundSkills.push(...suggestions.slice(0, 3))
  }
  const total = foundSkills.length + foundResources.length + foundLegacy.length
  return {queryText, foundSkills, foundResources, foundLegacy, total}
}
