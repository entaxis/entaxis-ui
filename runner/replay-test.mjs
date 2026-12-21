// Compare the native graph and shortest witnesses with the shipped browser interpreter.
import assert from "node:assert/strict"
import {resolveObjectURL} from "node:buffer"
import {createHash} from "node:crypto"
import {mkdirSync,mkdtempSync,readFileSync,rmSync,writeFileSync} from "node:fs"
import {createRequire} from "node:module"
import {join} from "node:path"
import {fileURLToPath} from "node:url"
import {Worker} from "node:worker_threads"
import {checkCollection,checkCreation,checkEditor,publishReview,scoreProject} from "./plan.mjs"
import {jobBound} from "../targets/web/web-driver.mjs"
import "../website/assets/interpreter.js"
import "./assets/replay.js"

const home=process.argv[2] ?? process.env.ENTAXIS_HOME
const build=fileURLToPath(new URL("../build/",import.meta.url))
mkdirSync(build,{recursive:true})
const output=mkdtempSync(join(build,"replay-"))
process.env.ENTAXIS_RUN_HOME=output

// Capture the same blob as a browser. Run it in an isolated thread with a message bridge.
globalThis.Worker=class {
  constructor(url) { this.source=resolveObjectURL(url).text() }
}
const source=await globalThis.entaxisWorker(globalThis.replayWorker).source
const wrapper=`
import {parentPort,workerData} from "node:worker_threads"
globalThis.self=globalThis
globalThis.postMessage=data=>parentPort.postMessage(data);
${source}
await self.onmessage({data:workerData})
`
const url=new URL("data:text/javascript;base64,"+Buffer.from(wrapper).toString("base64"))
const moduleBytes=readFileSync(new URL("../website/runtime/entaxis_systems.wasm.gz",import.meta.url))
assert.equal(createHash("sha256").update(moduleBytes).digest("hex"),
  "6490dac2b7ebd84e16407b8cdb285b64dd7e65bbcb1654fe3a631ba88d31ece0")

async function replay(data) {
  const started=performance.now(), progress=[]
  const worker=new Worker(url,{workerData:data})
  try {
    const r=await new Promise((resolve,reject)=>{
      worker.on("error",reject)
      worker.on("exit",()=>reject(Error("Worker exited without a result")))
      worker.on("message",m=>{
        if (m.type==="progress") progress.push(m)
        else if (m.type==="result") resolve(m)
        else reject(Error(m.message))
      })
    })
    assert.equal(progress[0].done,0)
    assert.equal(progress.at(-1).done,r.total)
    assert.ok(progress.every((p,i)=>p.total===r.total && p.passed+p.failed===p.done &&
      (!i || p.done>progress[i-1].done)))
    assert.equal(r.passed+r.failed,r.total)
    assert.equal(r.mode,data.mode)
    r.ms=Math.round(performance.now()-started)
    return r
  } finally {
    await worker.terminate()
  }
}

// Mount the review panel with a synthetic store and no network access.
// Run goes through the shipped interpreter, worker and native Core graph.
async function reviewDrafts(creation,profile,shared) {
  const {chromium}=createRequire(import.meta.url)("playwright")
  const project=join(output,"review")
  mkdirSync(project)
  const {evidence,trials}=creation
  const pair={path:profile.path,column:"title",removal:"discard",creation}
  const plan={inputs:{hash:createHash("sha256").digest("hex")},
    contracts:[{site:{...profile,form:true,page:"books",command:"add"},count:trials.length}],
    collection:{...shared,coverage:"subsets",pairs:[pair]}}
  const collections=trials.map(t=>({...t,path:evidence.path,removal:"discard",passed:true,simulation:true,
    model:shared.evidence.path,...(t.outcome==="blocked"?{focused:true,unchanged:true}:
      {witness:shared.witness,created:201,deleted:204,kept:true,restored:true})}))
  publishReview({project,source:project,plan,edits:{models:[shared.evidence,evidence],collections,
    collectionPlanned:4,remaining:2,gaps:[{path:profile.path,command:"add",remaining:2}]}})
  const report=JSON.parse(readFileSync(join(project,"build/ui-review.json")))
  const browser=await chromium.launch()
  // One bound for this job; no action has a clock of its own. The replays take seconds.
  const bound=jobBound(browser,10,"The review panel replay")
  try {
    const page=await browser.newPage({offline:true,serviceWorkers:"block"})
    page.setDefaultTimeout(0)
    const origin="http://127.0.0.1:1234",unexpected=[]
    page.on("pageerror",error=>unexpected.push(error.message))
    await page.route("**/*",route=>{
      const request=route.request(),url=request.url()
      if(request.method()==="GET") {
        if(url===origin+"/")return route.fulfill({contentType:"text/html",body:`
          <select id="review-kind"></select><input id="review-query">
          <button id="review-more"></button><button id="open-derived"></button>
          <button id="run-derived"></button><button id="run-matrix"></button><button id="stop-derived"></button>
          <p id="file-budget"></p><p id="review-result"></p><div id="review-kpis"></div>
          <p id="review-size"></p><div id="review-list"></div>
          <p id="replay-note"></p><p id="replay-status"></p><div id="replay-detail"></div>`})
        if(url===origin+"/api/store/digest?path=build/ui-review.json")return route.fulfill({json:"digest"})
        if(url===origin+"/api/store/read?path=build/ui-review.json")return route.fulfill({json:report})
      }
      unexpected.push(request.method()+" "+url)
      return route.abort()
    })
    await page.goto(origin)
    for (const script of ["../website/assets/interpreter.js","./assets/replay.js","./assets/review.js"])
      await page.addScriptTag({path:fileURLToPath(new URL(script,import.meta.url))})
    await page.evaluate(module=>{
      window.entaxisProject={module}
      window.review=setupReview({load(){}})
    },moduleBytes.toString("base64"))
    const query=page.locator("#review-query"),rows=page.locator("#review-list > div")
    const show=async()=>{
      await page.evaluate(()=>window.review.load({sources:{},pages:{}},()=>true))
      await page.selectOption("#review-kind","Collection journeys")
    }
    const run=async button=>{
      await button.click()
      await page.locator("#stop-derived").waitFor({state:"hidden"})
      assert.match(await page.locator("#replay-status").innerText(),/0 failed/)
      return (await page.locator("#replay-detail code").allTextContents()).map(s=>JSON.parse(s).state)
    }
    await show()
    assert.equal(await rows.count(),4)
    const facts=await page.locator("#review-kpis").innerText()
    assert.match(facts,/2 create and delete journeys restored/)
    assert.match(facts,/2 creation drafts blocked without a write/)
    await query.fill("title omitted")
    assert.equal(await rows.count(),2)
    assert.doesNotMatch(await page.locator("#review-list").textContent(),/POST|DELETE|restored/i)
    const empty=rows.filter({hasText:"note omitted"})
    assert.match(await empty.textContent(),/Blocked.*No write.*focused.*unchanged/)
    assert.deepEqual(await run(empty.getByRole("button")),[{draft:[false,false],phase:"blocked"}])
    await query.fill("posted")
    assert.equal(await rows.count(),2)
    assert.match(await rows.first().textContent(),/POST 201.*DELETE 204.*restored/)
    await query.fill("")
    const states=await run(page.locator("#run-derived"))
    assert.deepEqual(states,trials.map(t=>({draft:["title","note"].map(k=>t.fields.includes(k)),phase:t.outcome})))
    await page.selectOption("#review-kind","Core witnesses")
    await query.fill(shared.witness)
    const witness=rows.filter({hasText:shared.evidence.path}).getByRole("button")
    assert.equal((await run(witness))[0].phase,"verified")
    // A damaged draft must never fall back to the successful lifecycle witness.
    report.collections[0].state=evidence.replay.graph.states.init[0]
    await query.fill("")
    await show()
    assert.match(await rows.first().innerText(),/Unmatched draft/)
    assert.equal(await rows.first().getByRole("button").count(),0)
    assert.deepEqual(unexpected,[])
  } catch (error) {
    bound.fail(error)
  } finally {
    bound.end()
    await browser.close()
  }
}

try {
  const profile=JSON.parse(readFileSync(new URL("./edits/profile.json",import.meta.url)))
  const {trials,evidence}=checkEditor({home,profile,output})
  const {fields,actions,states,edges}=JSON.parse(readFileSync(join(output,"graph.json"))).graphs[0]
  const graph={fields,actions,states,edges}
  const scenarios=evidence.scenarios
  const {files}=evidence.replay
  const domain=JSON.parse(files["./profile.json"])
  assert.deepEqual(domain.fields.map(f=>[f.key,f.required,f.invalid!=null,f.conflict!=null]),
    profile.fields.map(f=>[f.key,f.required,f.invalid!=null,f.conflict!=null]))
  for(const field of domain.fields) for(const key of ["initial","change","canonical","invalid","conflict"])
    assert(!field[key],"Private sample in model replay")
  assert.equal(evidence.transitions,124)
  assert.deepEqual({...evidence.replay.graph,bounds:undefined},{...graph,bounds:undefined})
  const form={path:"pages/books/new",fields:[
    {key:"title",kind:"text",required:true},{key:"note",kind:"text",required:false}]}
  const creation=checkCreation({home,output:join(output,"drafts"),profile:form})
  const drafts=await replay({...creation.evidence.replay,wasm:moduleBytes.toString("base64"),mode:"state",
    indices:creation.trials.map(t=>t.state)})
  assert.equal(drafts.passed,4)
  for (const [i,c] of drafts.cases.entries()) {
    const t=creation.trials[i]
    assert.equal(c.target,t.state)
    assert.deepEqual(c.state,{draft:["title","note"].map(k=>t.fields.includes(k)),phase:t.outcome})
    assert.equal(c.steps.at(-1).do,"submit")
  }
  const project=process.argv[3]
  const shared=(project || process.env.UI_BROWSER==="1") && checkCollection({output:join(output,"shared"),home})
  if(shared)await reviewDrafts(creation,form,shared)
  if(project) {
    const source=join(output,"units.spec")
    writeFileSync(source,`/// Synthetic project with a higher-is-better total.
package units;
/// Each measure owns its meaning.
metaspec progress {
    measures: {
        authored: {expr: 4, unit: "files", better: "lower", summary: "Source files."},
        total: {expr: 8, unit: "pages", better: "higher", summary: "Ready pages."},
    };
}`)
    const budget=scoreProject(source,home)
    const collections=["books","authors"].map(path=>({path,removal:path+"/discard",simulation:true,
      passed:true,model:shared.evidence.path,witness:shared.witness,created:201,deleted:204,kept:true,restored:true}))
    publishReview({project,source:project,budget,edits:{models:[evidence,shared.evidence],collections,
      collectionPlanned:2,planned:0,passed:0,total:0,remaining:0}})
    const review=JSON.parse(readFileSync(join(project,"build/ui-review.json")))
    assert.deepEqual(review.metrics,[{name:"authored",value:4}])
    const total=review.scores.find(s=>s.metaspec==="units/progress").measures.find(m=>m.measure==="total")
    assert.equal(total.better,"higher")
    assert.equal(total.unit,"pages")
  }
  const run=options=>replay({system:"entaxis-ui-edit-model/Editor",wasm:moduleBytes.toString("base64"),
    files,graph,scenarios,...options})
  const examples=await run({mode:"scenario"})
  assert.equal(examples.passed,scenarios.length)
  assert.ok(examples.refused>0)
  for (const [i,c] of examples.cases.entries()) {
    assert.equal(c.name,scenarios[i].name)
    assert.equal(c.steps.length,scenarios[i].steps.length)
    for (const [j,step] of c.steps.entries()) {
      const expected=scenarios[i].steps[j]
      assert.equal(step.do,expected.do)
      assert.deepEqual(step.input,expected.input ?? {})
      assert.equal(step.accepted,!expected.refused)
      assert.equal(step.reason,expected.reason ?? null)
    }
  }
  const ids=trials.map(t=>t.state).reverse()
  const batch=await run({mode:"state",indices:ids})
  assert.equal(batch.passed,ids.length)
  assert.deepEqual(batch.cases.map(c=>c.index),ids)
  for (const c of batch.cases) {
    const trial=trials.find(t=>t.state===c.index)
    assert.equal(c.steps.length,states.depth[c.index])
    assert.equal(c.target,c.index)
    assert.equal(c.state.phase,trial.outcome)
    assert.equal(c.measures.changed,Object.values(trial.inputs).filter(v=>v!=="keep").length)
  }

  const matrix=await run({mode:"matrix"})
  assert.deepEqual([states.count,matrix.total,matrix.passed,matrix.refused],[63,567,567,443])
  assert.equal(matrix.refusals.length,matrix.refused)
  assert.equal(matrix.cases.length,0)
  assert.equal(new Set(matrix.refusals.map(r=>r.source+":"+r.action)).size,matrix.refused)
  const {source:index,action,reason}=matrix.refusals.find(r=>r.reason==="incomplete")
  const one=await run({mode:"matrix",index,action})
  assert.equal(one.passed,1)
  assert.deepEqual(one.refusals,[{source:index,action,reason}])
  const last=one.cases[0].steps.at(-1)
  assert.equal(last.accepted,false)
  assert.equal(last.reason,reason)
  assert.equal(last.target,index)
  assert.ok(last.guard)
  await assert.rejects(run({mode:"matrix",index,action:actions.findIndex(a=>a.do==="(idle)")}),
    /Invalid matrix command/)

  // A stale witness must fail on the actual refusal, even when the final state is identical.
  const bad=structuredClone(scenarios)
  const which=bad.findIndex(s=>s.steps.at(-1)?.refused)
  bad[which].steps.at(-1).reason="wrong"
  const mismatch=await run({mode:"scenario",indices:[0,which],scenarios:bad})
  assert.equal(mismatch.failed,1)
  assert.match(mismatch.cases[1].failure,/refusal reason/)
  assert.equal(mismatch.cases[1].steps.at(-1).reason,scenarios[which].steps.at(-1).reason)
  const refusal=mismatch.cases[1].steps.at(-1)
  const staleCell=await run({mode:"matrix",index:refusal.source,action:refusal.action,scenarios:bad})
  assert.equal(staleCell.failed,1)
  assert.match(staleCell.cases[0].failure,/refusal reason/)
  assert.equal(staleCell.refusals[0].reason,refusal.reason)

  // Missing reset edge: the real interpreter still accepts the command.
  const incomplete=structuredClone(graph)
  const reset=actions.findIndex(a=>a.do==="reset")
  const offset=edges.findIndex((from,i)=>i%3===0 && from===1 && edges[i+2]===reset)
  assert.ok(offset>=0)
  incomplete.edges.splice(offset,3)
  const absent=await run({mode:"matrix",index:1,action:reset,graph:incomplete})
  assert.equal(absent.failed,1)
  assert.equal(absent.refused,0)
  assert.match(absent.cases[0].failure,/accepted command absent/)

  // Distinct resets all lead to the initial state. Replaying only that state
  // would report success without executing any of these commands.
  const ordinals=Array.from({length:edges.length/3},(_,i)=>i)
  const resets=ordinals.filter(i=>edges[3*i+2]===reset && edges[3*i+1]===states.init[0])
  const selected=resets.slice(-2).reverse()
  assert.equal(new Set(selected.map(i=>edges[i*3])).size,2)
  const transitions=await run({mode:"edge",indices:selected})
  assert.equal(transitions.passed,2)
  assert.deepEqual(transitions.cases.map(c=>c.index),selected)
  for (const c of transitions.cases) {
    const [from,to,a]=edges.slice(c.index*3,c.index*3+3),last=c.steps.at(-1)
    assert.deepEqual([c.source,c.target,c.action],[from,to,a])
    assert.equal(c.steps.length,states.depth[from]+1)
    assert.deepEqual([last.source,last.target,last.action,last.do,last.accepted],[from,to,a,"reset",true])
  }
  const every=await run({mode:"edge"})
  assert.equal(every.total,evidence.transitions)
  assert.equal(every.passed,every.total)
  assert.equal(every.cases.length,50)
  const exact=await run({mode:"edge",index:selected[0]})
  assert.deepEqual(exact.cases,transitions.cases.slice(0,1))
  const idle=ordinals.find(i=>actions[edges[i*3+2]].do==="(idle)")
  assert.ok(Number.isInteger(idle))
  for (const pick of [{index:idle},{index:-1},{index:ordinals.length},{index:0.5},
    {index:0,indices:[1]},{indices:[]},{indices:[selected[0],selected[0]]}])
    await assert.rejects(run({mode:"edge",...pick}),/Invalid replay selection/)
  const misdirected=structuredClone(graph)
  misdirected.edges[selected[0]*3+1]=edges[selected[0]*3]
  const wrongTarget=await run({mode:"edge",index:selected[0],graph:misdirected})
  assert.equal(wrongTarget.failed,1)
  assert.match(wrongTarget.cases[0].failure,/final state differs/)
  const badPrefix=structuredClone(graph)
  const phase=badPrefix.fields.find(f=>f.name==="phase")
  phase.of[edges[selected[0]*3]]=phase.of[states.init[0]]
  const wrongSource=await run({mode:"edge",index:selected[0],graph:badPrefix})
  assert.equal(wrongSource.failed,1)
  assert.match(wrongSource.cases[0].failure,/state differs from graph/)

  const stale=structuredClone(graph)
  stale.fields.find(f=>f.name==="phase").of[ids[0]]=0
  const wrongState=await run({mode:"state",index:ids[0],graph:stale})
  assert.equal(wrongState.failed,1)
  assert.match(wrongState.cases[0].failure,/state differs/)
  console.log(examples.passed,"witnesses,",drafts.passed,"creation drafts,",batch.passed,"submissions,",every.passed,"transitions,",matrix.total,"pairs,",
    matrix.refused,"refusals,",matrix.ms,"ms,",matrix.wasmBytes,"WASM bytes. Negative controls passed.")
} finally {
  rmSync(output,{recursive:true,force:true})
}
