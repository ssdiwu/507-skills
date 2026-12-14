import test from 'node:test'
import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
import {mkdtempSync,readFileSync,rmSync,writeFileSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {fileURLToPath,pathToFileURL} from 'node:url'
import {launch} from './browser.mjs'

const runtime=fileURLToPath(new URL('..',import.meta.url))
const exporter=join(runtime,'scripts/render-artifact.mjs')
const mapSkill = (name, displayName) => ({
 name, displayName, role:'main', description:'核心动作', skip:'跳过条件', input:'输入材料', authority:'只读',
 stop:'完成位置', examples:['实际示例'], upstream:[], downstream:[], resources:[], aliases:[],
})
const mapResource = 'lib/methods/example.md'
const mapData = {
 previousLabels:{'507-执行':'507-build','507-判断陪练':'507-coach'},
 lanes:[{title:'理解与开发',groups:[{title:'核实与实施',skills:['507-explain','507-build']}]}],
 crosscutting:['507-check'],
 recipes:[{title:'从现状到实现',steps:['507-explain','507-build']}],
 skills:[
  {...mapSkill('507-check','独立核对'),role:'secondary',examples:['用浏览器核对保存操作。','独立检查 PR 说明是否列出测试结果。']},
  {...mapSkill('507-explain','讲清楚'),description:'解释保存过程，修复交 507-build。用于梳理代码入口，核实运行状态。',examples:['解释保存后怎样读回。','只分析缓存失效的原因。'],resources:[mapResource],downstream:['507-build'],aliases:['507-why']},
  {...mapSkill('507-build','写代码'),examples:['修复缓存失效问题。'],resources:[mapResource,'lib/components/example.py'],upstream:['507-explain']},
 ],
 resources:[{source:mapResource,kind:'methods',title:'工程证据',consumers:['507-explain','507-build'],
             when:{'507-build':'修复后核实原操作。','507-explain':'解释已有行为时核对实际调用。'}},
            {source:'lib/components/example.py',kind:'components',title:'检查器',consumers:['507-build'],when:{}}],
 legacy:[{id:'507-why',decision:'merge',reason:'更名',consumers:['507-explain']},
         {id:'507-coach',decision:'drop',reason:'已退役',consumers:[]}],
}
function renderMap(data) {
 const python = 'import json,sys; from react_export import render_document; print(render_document("library-map",json.load(sys.stdin)))'
 return spawnSync('python3',['-B','-c',python],{
  cwd:join(runtime,'../tools/export'),input:JSON.stringify(data),encoding:'utf8',maxBuffer:8*1024*1024,
 })
}
test('library map rejects links to missing skills before emitting HTML',()=>{
 const result=renderMap({...mapData,crosscutting:['missing']})
 assert.notEqual(result.status,0)
 assert.match(result.stderr,/Unknown source reference/)
 assert.equal(result.stdout,'')
})
test('library map rejects invalid roles, ambiguous grouping and malformed conditions',()=>{
 const method=mapData.resources[0]
 for(const [changes,error] of [
  [{skills:[{...mapData.skills[0],role:'other'},...mapData.skills.slice(1)]},/Invalid role/],
  [{skills:[{...mapData.skills[0],examples:'单句'},...mapData.skills.slice(1)]},/Expected text array/],
  [{skills:[{...mapData.skills[0],examples:[]},...mapData.skills.slice(1)]},/Invalid examples/],
  [{skills:[{...mapData.skills[0],examples:['有效',' ']},...mapData.skills.slice(1)]},/Invalid examples/],
  [{skills:[{...mapData.skills[0],examples:['重复','重复']},...mapData.skills.slice(1)]},/Invalid examples/],
  [{crosscutting:[]},/exactly once/],
  [{crosscutting:['507-explain','507-check']},/exactly once/],
  [{lanes:[{title:'空跑道',groups:[]}]},/Empty library lane/],
  [{resources:[{...method,consumers:['507-build'],when:{}},mapData.resources[1]]},/Missing condition.*507-build/],
  [{resources:[{...method,consumers:['507-build'],when:{'507-build':'检查操作'}},mapData.resources[1]]},/Inconsistent.*507-explain/],
  [{resources:[{...method,kind:'other'},mapData.resources[1]]},/Invalid resource kind/],
  [{resources:[{...method,kind:'components'},mapData.resources[1]]},/Invalid fields/],
  [{resources:[{...method,when:{'507-build':'检查操作'}},mapData.resources[1]]},/Missing condition.*507-explain/],
  [{resources:[{...method,when:{...method.when,'507-build':'  '}},mapData.resources[1]]},/Missing condition.*507-build/],
  [{resources:[{...method,when:{...method.when,'507-check':'其他'}},mapData.resources[1]]},/Invalid fields/],
 ]){
  const result=renderMap({...mapData,...changes})
  assert.notEqual(result.status,0)
  assert.match(result.stderr,error)
  assert.equal(result.stdout,'')
 }
})
test('offline library map follows keyboard routes and restores the search result',()=>offlinePage(folder=>{
 const html=join(folder,'library.html'),result=renderMap(mapData)
 assert.equal(result.status,0,result.stderr)
 writeFileSync(html,result.stdout)
 return html
},async page=>{
 assert.equal(await page.title(),'技能应用地图')
 const chain=page.getByRole('list',{name:'从现状到实现的接力顺序'})
 assert.deepEqual(await chain.getByRole('button').allTextContents(),['讲清楚','写代码'])
 await chain.getByText('START').waitFor()
 const search=page.getByRole('searchbox')
 const resultIds=page.locator('.lm-search-results .lm-node-id')
 const group=page.locator('.lm-subgroup').filter({hasText:'核实与实施'})
 assert.deepEqual(await group.locator('.lm-node-id').allTextContents(),['507-explain','507-build'])
 await search.fill('507-BUILD')
 assert.deepEqual(await resultIds.allTextContents(),['507-build','507-explain'])
 await search.fill('写代码')
 assert.deepEqual(await resultIds.allTextContents(),['507-build'])
 await search.fill('帮我讲清楚')
 assert.deepEqual(await resultIds.allTextContents(),['507-explain'])
 assert.equal(await page.locator('.lm-example-match').innerText(),'近似名称 · 讲清楚')
 await search.fill('入口梳理')
 assert.deepEqual(await resultIds.allTextContents(),['507-explain'])
 assert.equal(await page.locator('.lm-example-match').innerText(),'近似用途 · 用于梳理代码入口')
 await search.fill('修好')
 assert.deepEqual(await resultIds.allTextContents(),['507-build'])
 for(const query of ['入口 核实','存稿','修画']){
  await search.fill(query)
  assert.deepEqual(await resultIds.allTextContents(),[],query)
 }
 await search.fill('缓存')
 assert.deepEqual(await resultIds.allTextContents(),['507-explain','507-build'])
 await search.fill('缓存  修复')
 assert.deepEqual(await resultIds.allTextContents(),['507-build'])
 await search.fill('缓存 只分析')
 assert.deepEqual(await resultIds.allTextContents(),['507-explain'])
 assert.equal(await page.locator('.lm-example-match').innerText(),'示例 · 只分析缓存失效的原因。')
 await search.fill('缓存 读回')
 assert.equal(await page.getByRole('status').innerText(),'没有匹配项')
 await search.fill('保存')
 assert.deepEqual(await resultIds.allTextContents(),['507-explain','507-check'])
 assert.match(await page.getByRole('button',{name:'讲清楚',exact:true}).innerText(),/示例 · 解释保存后怎样读回/)
 const example=page.getByRole('button',{name:'独立核对',exact:true})
 assert.match(await example.innerText(),/示例 · 用浏览器核对保存操作/)
 await page.getByRole('button',{name:/次要 · 4字/}).click()
 assert.deepEqual(await resultIds.allTextContents(),['507-check'])
 await search.fill('缓存')
 assert.deepEqual(await resultIds.allTextContents(),[])
 await search.fill('pr 说明')
 assert.deepEqual(await resultIds.allTextContents(),['507-check'])
 assert.equal(await example.getAttribute('aria-describedby'),'example-507-check')
 assert.equal(await page.locator('#example-507-check').innerText(),'示例 · 独立检查 PR 说明是否列出测试结果。')
 await example.click()
 await page.getByRole('dialog').getByText(/次要技能/).waitFor()
 assert.deepEqual(await page.getByRole('dialog').locator('.lm-dl-row').filter({hasText:'任务示例'}).locator('dd').allTextContents(),mapData.skills[0].examples)
 await page.keyboard.press('Escape')
 await page.getByRole('button',{name:/全部 \(/}).click()
 await search.fill('507-why')
 const origin=page.getByRole('button',{name:'507-why',exact:true})
 await origin.focus()
 await page.keyboard.press('Enter')
 const dialog=page.getByRole('dialog')
 await dialog.getByRole('button',{name:'讲清楚'}).click()
 await dialog.getByText('解释保存后怎样读回。').waitFor()
 await dialog.getByRole('button',{name:'工程证据'}).click()
 await dialog.getByText(mapResource).waitFor()
 const conditions=dialog.locator('.lm-condition')
 assert.deepEqual(await conditions.locator('button').allTextContents(),['讲清楚','写代码'])
 assert.deepEqual(await conditions.locator('dd').allTextContents(),['解释已有行为时核对实际调用。','修复后核实原操作。'])
 await page.setViewportSize({width:360,height:740})
 assert.equal(await dialog.evaluate(el=>el.scrollWidth<=el.clientWidth),true)
 await page.keyboard.press('Tab')
 assert.equal(await dialog.evaluate(el=>el.ownerDocument.activeElement.textContent),'讲清楚')
 // Reproduce a late hashchange for the already visible route after Tab.
 await page.evaluate(async()=>{
  window.dispatchEvent(new HashChangeEvent('hashchange'))
  await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
 })
 assert.equal(await dialog.evaluate(el=>el.ownerDocument.activeElement.textContent),'讲清楚')
 await page.keyboard.press('Enter')
 await dialog.getByRole('button',{name:'写代码'}).click()
 await dialog.getByText('507-build').waitFor()
 await page.goBack()
 await dialog.getByText('507-explain',{exact:true}).waitFor()
 await page.goForward()
 await dialog.getByText('507-build',{exact:true}).waitFor()
 await dialog.getByRole('button',{name:'检查器'}).click()
 await dialog.getByText('使用此资源的技能').waitFor()
 assert.equal(await conditions.count(),0)
 await page.keyboard.press('Escape')
 assert.equal(await origin.evaluate(element=>element===document.activeElement),true)
 await search.fill(mapResource)
 await page.getByRole('button',{name:'工程证据'}).click()
 await dialog.getByRole('button',{name:'关闭详情'}).click()
 await search.fill('507-coach')
 await page.getByRole('button',{name:'507-coach'}).click()
 await page.reload()
 await dialog.getByText(/已退役/).waitFor()
 await page.keyboard.press('Escape')
 await search.fill('507-执行')
 await page.getByRole('button',{name:'写代码',exact:true}).click()
 await dialog.getByText('507-build',{exact:true}).waitFor()
 await page.keyboard.press('Escape')
 await search.fill('零结果')
 await page.getByRole('status').getByText('没有匹配项').waitFor()
 await page.getByRole('button',{name:'返回地图'}).click()
 await page.setViewportSize({width:360,height:740})
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
}))
test('task search keeps related wording and reordered phrases within one real example',()=>offlinePage(folder=>{
 const {cards,...guide}=JSON.parse(readFileSync(join(runtime,'../../catalog/registry/library-map.json'),'utf8'))
 const skills=Object.entries(cards).map(([name,card])=>({...mapSkill(name,name),...card}))
 const html=join(folder,'tasks.html'),result=renderMap({...guide,skills,resources:[],legacy:[],previousLabels:{}})
 assert.equal(result.status,0,result.stderr)
 writeFileSync(html,result.stdout)
 return html
},async page=>{
 const search=page.getByRole('searchbox')
 const ids=page.locator('.lm-search-results .lm-node-id')
 for(const [query,name,evidence] of [
  ['只改一个错别字','507-create',/^近似示例 · 只改一个错字/],
  ['错别字改一下','507-create',/^近似示例 · .*改.*错字/],
  ['讲稿 现场','507-adapt',/^示例 · .*讲稿.*现场/],
  ['现场发言稿','507-adapt',/^近似示例 · .*讲稿.*现场/],
  ['请帮我修好头像缓存吧','507-build',/^近似示例 · .*修复.*缓存.*头像/],
  ['缓存对比办法','507-design',/^近似示例 · .*比较.*缓存.*方案/],
  ['请帮我写一封客户邮件吧','507-create',/^近似示例 · .*客户.*邮件/],
  ['稍微润色一下这篇稿子','507-create',/^近似示例 · .*润色.*文章/],
  ['把这份技术报告改为汇报材料','507-adapt',/^近似示例 · .*技术报告/],
  ['删掉一下废弃代码','507-clean',/^近似示例 · .*清理.*死代码/],
  ['帮我review一下代码','507-peer-review',/^近似示例 · .*审查代码/],
  ['UI操作demo','507-ui-demo',/^近似示例 · .*界面操作演示/],
  ['ＰＰＴ','507-adapt',/^近似示例 · .*幻灯片/],
 ]){
  await search.fill(query)
  assert.deepEqual(await ids.allTextContents(),[name],query)
  const ref=await page.locator('.lm-search-results .lm-node').getAttribute('aria-describedby')
  assert.match(await page.locator('#'+ref).innerText(),evidence)
 }
 for(const query of ['缓存 预约','笔误 开场白','修好火星飞船','讲稿 气象','请帮我','改画','整理一下火星地质','稍微一点儿','界面 截止日期']){
  await search.fill(query)
  assert.deepEqual(await ids.allTextContents(),[],query)
 }
 await search.fill('线上报错')
 assert.deepEqual(await ids.allTextContents(),['507-build','507-work-issue'])
 assert.match(await page.locator('.lm-example-match').first().innerText(),/^示例 · 只查线上报错/)
 // This unsegmented phrase only partially matches the shared word 缓存.
 await search.fill('缓存策略')
 assert.deepEqual(await ids.allTextContents(),['507-design','507-build','507-clean'])
 for(const matched of await page.locator('.lm-example-match').allTextContents()) {
  assert.match(matched,/^部分匹配 · .*缓存/)
 }
 await search.fill('缓存 策略')
 assert.deepEqual(await ids.allTextContents(),[])
 for(const [query,owner] of [
  ['缓存 方案','507-design'], ['缓存 修复','507-build'], ['缓存 清理','507-clean'],
  ['隐藏 备份','507-clean'], ['本地 版本包','507-version-deliver'],
 ]){
  await search.fill(query)
  assert.deepEqual(await ids.allTextContents(),[owner],query)
  const matched=await page.locator('.lm-example-match').innerText()
  assert.match(matched,/^示例 · /)
  for(const word of query.split(' ')) assert.ok(matched.includes(word),matched)
 }
 await search.fill('提醒时间改一下')
 assert.deepEqual(await ids.allTextContents(),['507-track'])
 await search.fill('字')
 assert.deepEqual(await ids.allTextContents(),['507-create'])
 assert.match(await page.locator('.lm-example-match').innerText(),/^示例 · /)
}))

async function offlinePage(prepare,check){
 const folder=mkdtempSync(join(tmpdir(),'507-visual-views-'));let browser
 try{
  const html=prepare(folder)
  browser=await launch();const page=await browser.newPage({viewport:{width:1280,height:900}})
  const errors=[];page.on('pageerror',error=>errors.push(error.message))
  await page.goto(pathToFileURL(html).href);await page.locator('[data-react-ready]').waitFor()
  await check(page);assert.deepEqual(errors,[])
 }finally{await browser?.close();rmSync(folder,{recursive:true,force:true})}
}
function artifact(folder,data){
 const input=join(folder,'artifact.json'),out=join(folder,'artifact')
 writeFileSync(input,JSON.stringify(data))
 const result=spawnSync(process.execPath,[exporter,'--input',input,'--out-dir',out],{encoding:'utf8'})
 assert.equal(result.status,0,result.stderr)
 return join(out,'index.html')
}
function scene(folder,entry,title){
 const out=join(folder,'scene')
 const result=spawnSync(process.execPath,[exporter,'--scene',join(runtime,entry),'--title',title,'--out-dir',out],{encoding:'utf8'})
 assert.equal(result.status,0,result.stderr)
 return join(out,'index.html')
}
function projection(folder,{script,record,contract}){
 const entry=fileURLToPath(new URL(`../../tools/projections/${script}.py`,import.meta.url))
 const input=join(folder,'record.json'),out=join(folder,'projection')
 writeFileSync(input,JSON.stringify(record))
 const args=[entry,'--record',input]
 if(contract){
  const settings=join(folder,'contract.json')
  writeFileSync(settings,JSON.stringify(contract))
  args.push('--contract',settings,'--out-root',out)
 }else args.push('--out-dir',out)
 const result=spawnSync('python3',['-B',...args],{encoding:'utf8'})
 assert.equal(result.status,0,result.stderr)
 return JSON.parse(result.stdout).page
}
test('record browser native controls preserve search, selection, empty recovery and failure recovery',()=>offlinePage(
 folder=>scene(folder,'scenes/examples/record-browser/index.tsx','记录浏览示例'),
 async page=>{
  const search=page.getByRole('searchbox',{name:'搜索记录'})
  await page.getByRole('button',{name:/会议预约/}).click()
  await page.getByRole('heading',{name:'会议预约'}).waitFor()
  await search.fill('没有匹配')
  await page.getByRole('status').getByText('没有匹配的记录',{exact:true}).waitFor()
  await page.getByRole('button',{name:'清除筛选'}).click()
  assert.equal(await page.getByRole('navigation',{name:'申请列表'}).getByRole('listitem').count(),2)
  await page.getByRole('heading',{name:'会议预约'}).waitFor()
  await search.fill('会议')
  await page.getByRole('button',{name:'模拟加载失败'}).click()
  await page.getByRole('alert').getByText('现有筛选条件已保留。',{exact:false}).waitFor()
  assert.equal(await search.inputValue(),'会议')
  await page.getByRole('button',{name:'重试'}).click()
  await page.getByRole('button',{name:/会议预约/}).waitFor()
  await page.getByRole('heading',{name:'会议预约'}).waitFor()
  await page.setViewportSize({width:390,height:844})
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
  await page.keyboard.press('Tab')
  assert.equal(await page.evaluate(()=>document.activeElement?.tagName), 'BUTTON')
 }))
test('artifact native language and queue controls keep values and update output',()=>offlinePage(folder=>artifact(folder,{
 mode:'site',language:'en',title:'Reading',pages:[{title:'Wait',blocks:[{type:'queue',id:'wait',title:'Wait estimate',model:'serial',taskForms:[1,2],minutesPerForm:1.5,remainingMinutes:1.5}]}],
 translations:{'zh-CN':{mode:'site',title:'阅读',pages:[{title:'等待',blocks:[{type:'queue',id:'wait',title:'等待估算',model:'serial',taskForms:[1,2],minutesPerForm:1.5,remainingMinutes:1.5}]}]}}
}),async page=>{
 const waiting=page.locator('[data-queue-state=waiting]')
 assert.equal(await waiting.getAttribute('aria-pressed'),'true')
 await page.locator('[data-task-count]').fill('3')
 await page.locator('[data-forms]').first().fill('4')
 const values=await page.locator('.queue-example input').evaluateAll(inputs=>inputs.map(input=>input.value))
 const estimate=await page.locator('[data-queue-title]').innerText()
 await page.getByRole('button',{name:'Processing'}).press('Enter')
 await waiting.press('Enter')
 assert.deepEqual(await page.locator('.queue-example input').evaluateAll(inputs=>inputs.map(input=>input.value)),values)
 assert.equal(await page.locator('[data-queue-title]').innerText(),estimate)
 await page.getByRole('button',{name:'中文'}).click()
 await page.getByRole('heading',{name:'阅读'}).waitFor()
 await page.setViewportSize({width:390,height:844})
 await page.emulateMedia({reducedMotion:'reduce'})
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
}))
test('task view keeps execution conditions and status visible while disclosing source guidance',()=>offlinePage(folder=>projection(folder,{
 script:'task_view',
 record:[
  {id:'approval',title:'负责人确认',status:'waiting',owner:'负责人',dependsOn:[],acceptance:'待确认'},
  {id:'delivery',title:'准备交付',status:'draft',owner:'制作人',dependsOn:['approval'],notes:'负责人签字后交付'}
 ],
 contract:{
  title:'交付工作',mode:'continuing',modeNote:'负责人签字后交付',
  source:{format:'json',tasksPath:[]},
  fields:{id:'id',title:'title',status:'status',owner:'owner',dependsOn:'dependsOn',acceptance:'acceptance',notes:'notes'},
  columns:['title','status','owner','acceptance'],
  statusMap:{waiting:{label:'等待确认',dependencySatisfied:false}}
 }
}),async page=>{
 await page.setViewportSize({width:390,height:844})
 await page.getByRole('banner').getByText('负责人签字后交付',{exact:true}).waitFor()
 const table=page.getByRole('table')
 const waitingCell=table.getByRole('cell',{name:'等待确认',exact:true})
 const waitingBounds=await waitingCell.boundingBox()
 assert.ok(waitingBounds&&waitingBounds.y+waitingBounds.height<=844)
 await table.getByRole('cell',{name:'待确认',exact:true}).waitFor()
 const source=page.locator('footer details')
 assert.equal(await source.getAttribute('open'),null)
 await source.getByText('持续工作：沿用现有记录',{exact:true}).waitFor({state:'hidden'})
 await page.getByRole('combobox',{name:'承担者'}).selectOption('制作人')
 assert.equal(await page.getByRole('status').innerText(),'显示 1 / 2 项')
 await page.locator('#graph').getByText('依赖状态尚未明确满足；不是自动冻结指令',{exact:true}).waitFor()
 await table.getByRole('button',{name:'准备交付'}).click()
 const detail=page.getByRole('region',{name:'选定工作详情'})
 await detail.getByRole('heading',{name:'准备交付'}).waitFor()
 assert.equal(await detail.evaluate(element=>element===document.activeElement),true)
 await detail.getByRole('button',{name:'负责人确认'}).press('Enter')
 await detail.getByRole('heading',{name:'负责人确认'}).waitFor()
 await detail.getByRole('button',{name:'准备交付'}).click()
 await detail.getByRole('heading',{name:'准备交付'}).waitFor()
 await source.locator('summary').press('Enter')
 await source.getByText('持续工作：沿用现有记录',{exact:true}).waitFor()
 await source.getByText(/SHA-256/).waitFor()
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
}))
test('product map retains node filtering, source-backed details and history navigation',()=>offlinePage(folder=>{
 const emptyEvidence={design:[],implementation:[],runtime:[]}
 const failed={state:'failed',sourceIds:['run'],scope:'普通成员',note:'打不开详情',action:'打开详情',role:'成员',input:'示例资料',environment:'测试环境',version:'v1',observed:'仍在列表'}
 const node=(id,label,kind,evidence=emptyEvidence)=>({id,label,kind,purpose:'查看资料',conditions:['已登录'],outcomes:['显示资料'],evidence})
 const edge=(id,from,to,kind)=>({id,from,to,kind,condition:'从当前资料进入',evidence:emptyEvidence})
 return projection(folder,{
  script:'product_map',
  record:{
   schema:1,title:'资料交互地图',
   scope:{goal:'核对详情入口',boundary:'示例工作台',version:'v1',conditions:['使用普通成员账号'],limitations:['移动端尚未观察'],coverage:'partial'},
   sources:[{id:'run',kind:'runtime',label:'离线观察',locator:'run.log:12'}],
   nodes:[node('list','资料列表','page'),node('open','打开详情','button',{...emptyEvidence,runtime:[failed]}),node('detail','资料详情','drawer')],
   edges:[edge('list-open','list','open','contains'),edge('list-detail','list','detail','contains'),edge('open-detail','open','detail','open')],
   paths:[{id:'open-flow',label:'查看资料路径',edgeIds:['open-detail'],conditions:['已登录'],evidence:{...emptyEvidence,runtime:[failed]}}]
  }
 })
},async page=>{
 const globalViews=page.getByRole('region',{name:'全局视图'})
 const sections=globalViews.locator(':scope > details')
 assert.equal(await sections.count(),3)
 assert.equal(await globalViews.locator(':scope > details[open]').count(),0)
 await page.getByRole('banner').getByText('限制：移动端尚未观察',{exact:true}).waitFor()
 await page.getByRole('combobox',{name:'证据维度'}).selectOption('runtime')
 await page.getByRole('combobox',{name:'状态',exact:true}).selectOption('failed')
 assert.equal(await page.getByRole('status').innerText(),'显示 1 / 3 个交互点')
 const points=page.locator('#points')
 await points.getByRole('button',{name:/打开详情/}).press('Enter')
 const detail=page.getByRole('region',{name:'交互点详情'})
 await detail.getByText('失败',{exact:true}).waitFor()
 await detail.getByText('打不开详情',{exact:true}).waitFor()
 const missingEvidence=detail.locator(':scope > p').filter({hasText:'未提供证据；不判断该维度已通过或已缺失。'})
 assert.equal(await missingEvidence.count(),2)
 await missingEvidence.first().waitFor()
 assert.equal(await detail.evaluate(element=>element===document.activeElement),true)
 await detail.getByText('打开 · 打开详情 → 资料详情',{exact:true}).press('Enter')
 await detail.getByRole('button',{name:'资料详情',exact:true}).click()
 await detail.getByRole('heading',{name:'资料详情',exact:true}).waitFor()
 assert.equal(new URL(page.url()).hash,'#node=detail')
 await page.goBack()
 await detail.getByRole('heading',{name:'打开详情',exact:true}).waitFor()
 await page.goForward()
 await detail.getByRole('heading',{name:'资料详情',exact:true}).waitFor()
 await page.reload()
 await detail.getByRole('heading',{name:'资料详情',exact:true}).waitFor()
 assert.equal(await globalViews.locator(':scope > details[open]').count(),0)
 await globalViews.getByText('包含树',{exact:true}).press('Enter')
 await globalViews.locator('#tree').getByRole('button',{name:'资料列表',exact:true}).click()
 await detail.getByRole('heading',{name:'资料列表',exact:true}).waitFor()
 await globalViews.getByText('全部关系',{exact:true}).press('Enter')
 await globalViews.getByRole('table').getByRole('row',{name:/打开详情 打开 资料详情/}).getByRole('button',{name:'打开详情',exact:true}).click()
 await detail.getByRole('heading',{name:'打开详情',exact:true}).waitFor()
 await globalViews.getByText('登记路径与独立路径证据',{exact:true}).press('Enter')
 await globalViews.getByText('查看资料路径',{exact:true}).press('Enter')
 await globalViews.locator('#paths').getByText('失败',{exact:true}).waitFor()
 await page.setViewportSize({width:390,height:844})
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true)
}))
