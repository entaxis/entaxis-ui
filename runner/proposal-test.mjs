// Offline browser seam test. Real publication frames and geometry. Controlled
// worker and Inspector responses isolate the decision to offer a proposal.
import assert from "node:assert/strict"
import {createRequire} from "node:module"
import {fileURLToPath} from "node:url"
import {execFileSync} from "node:child_process"
import {join} from "node:path"
import {jobBound} from "../targets/web/web-driver.mjs"
const home=process.argv[2]??process.env.ENTAXIS_HOME
const catalog=join(home,"systems/specs")
const live=execFileSync(join(home,"bin/entaxis-systems"),["--no-stdlib",
  ...["0-spec","2-web","targets/web","studio/web/entaxis-ui-runner.spec",join(catalog,"std/html.spec"),
    join(catalog,"pillars/information.spec"),join(catalog,"pillars/logic.spec")].flatMap(root=>["-w",root]),
  "--closure","entaxis-ui-runner","query","package entaxis-ui-runner | select LivePage()","--lines","--exit-status"
],{encoding:"utf8"})
const {chromium}=createRequire(import.meta.url)("playwright")
const browser=await chromium.launch()
// One bound for this job; no action has a clock of its own. The checks take seconds.
const bound=jobBound(browser,10,"The proposal test")
const context=await browser.newContext({offline:true,serviceWorkers:"block"})
context.setDefaultTimeout(0)
const page=await context.newPage()
const errors=[]
page.on("pageerror",error=>errors.push(error.message))
try {
  const url="http://127.0.0.1:1234/test"
  await page.route("**/*",route=>route.request().url()===url
    ? route.fulfill({contentType:"text/html",body:"<!doctype html><body></body>"})
    : route.abort())
  await page.goto(url)
  for (const asset of ["preview","geometry","observation","evolve","screenshots","tuning"]) {
    await page.addScriptTag({path:fileURLToPath(new URL("./assets/"+asset+".js",import.meta.url))})
  }
  // The actual raster must include pixels below the fold. A large transparent PNG
  // with the right dimensions is not a full-page screenshot.
  const picture=await page.evaluate(async()=>{
    const source='<style>body{margin:0}section{height:760px;background:#a00}'+
      'section:last-child{height:60px;background:#0a0;padding-block:24px}</style>'+
      '<section id="end">Above</section><section data-eui-id="end"><a href="#end">Below</a></section>';
    const pages={"index.html":source},sizes=[[320,720],[320,844]];
    const samples=await captureProjection(pages,"index.html",sizes);
    const a=await auditApp(pages,sizes);
    try {
      const current=a.read("",readObservation);
      const css=a.changes(new Map(a.tunable.map(k=>[k,{gap:0,padding:4}])));
      const next=a.read(css);
      return samples.map(({image,targets},i)=>{
        const ctx=document.createElement("canvas").getContext("2d");
        ctx.drawImage(image,0,-799);
        const link=current[i].components.find(c=>c.tag==="a");
        return {pixel:Array.from(ctx.getImageData(70,0,1,1).data),ids:[...targets.keys()],
          heights:[...next[i].components.values()].map(c=>c.height),link:link.measures.controls};
      });
    } finally {a.close()}
  })
  assert.deepEqual(picture,Array(2).fill({pixel:[0,170,0,255],ids:["","end","@end"],heights:[760,100],link:1}))
  await page.evaluate(live=>{
    document.body.innerHTML=live+'<p id="system">Example</p><button id="ui-evolve">Evolve</button>'
    document.getElementById("live-page").append(new Option("first.html"))
    const pages=(gap,role="menuitem")=>Object.fromEntries(["first","second"].map(name=>[name+".html",
      '<style>section{min-height:'+gap+'px}</style><section id="card" data-ui-path="'+name+'">Label</section>'+
      '<div role="'+role+'" data-element="action">Open</div>']))
    globalThis.entaxisProject={files:{"demo.spec":"original"}}
    globalThis.componentReport=()=>{}
    globalThis.captureProjection=async()=>[390,768,1280].map(width=>({width,height:60}))
    globalThis.compareShots=()=>{run.shots++}
    globalThis.entaxisWorker=fn=>({
      terminate(){},
      postMessage({params}) {
        const data=fn.name==="optimize" ? {
          result:{ranking:[],candidates:2,feasible:2,best:{params:{gap:56},value:56}},
          change:{file:"demo.spec",metric:"gap",from:60,pages:pages(56,run.role)}
        } : params?.pages ? {passed:true} : params?.components ?
          {winners:params.components.map(()=>1)} : {choices:[{gap:0,padding:0},{gap:4,padding:0}]}
        queueMicrotask(()=>this.onmessage({data}))
      }
    })
    globalThis.inspectUI=async({baseline,nodes,rules,compare})=>{
      if(!compare)throw Error("Missing Inspector evidence")
      const name=nodes[1].key, width=nodes[0].measures.width
      run.seen.push([name,width,baseline[1].measures.height,nodes[1].measures.height,rules.map(r=>r.key)])
      const lost=baseline[2].measures.controls && !nodes[2].measures.controls
      const veto=rules.some(r=>r.key==="second") && width===768
      return {comparisons:{"$":{}},regressions:lost ? ["action"] : veto ? ["second"] : []}
    }
    const publish=setupTuning(()=>{},()=>{})
    globalThis.begin=({key,role})=>{
      globalThis.run={seen:[],shots:0,role}
      const rules=key ? ["*",key].map(k=>({key:k,name:"floor"+k,aggregate:"self",measure:"height",
        better:"higher",limit:59})) : undefined
      publish({pages:pages(60),params:{gap:60},css:null,objective:"height",rules})
    }
  },live)
  async function search(action,options={}) {
    await page.evaluate(o=>begin(o),options)
    await page.click("#ui-"+action)
    await page.waitForFunction(()=>document.getElementById("ui-tuning").dataset.state!=="searching")
    const result=await page.evaluate(()=>({
      ...run,state:document.getElementById("ui-tuning").dataset.state,
      status:document.getElementById("ui-search-status").textContent,
      offered:!document.getElementById("ui-accept").hidden,
      locked:document.getElementById("ui-accept").disabled,
      frames:document.querySelectorAll("iframe").length
    }))
    assert.equal(result.frames,2,"Only the original page frames should remain")
    return result
  }
  for (const action of ["search","objective"]) {
    const ok=await search(action)
    assert.equal(ok.state,"proposed",ok.status)
    assert.equal(ok.shots,1)
    assert.equal(ok.offered,true)
    assert.equal(ok.locked,true,"A preview alone must never authorize a source edit")
    assert.deepEqual(ok.seen,["first","second"].flatMap(name=>[390,768,1280].map(w=>[name,w,60,56,[]])))
    const refused=await search(action,{key:"second"})
    assert.equal(refused.state,"unchanged",refused.status)
    assert.match(refused.status,/second.html at 768 × 1024/)
    assert.equal(refused.shots,0)
    assert.equal(refused.offered,false)
    assert.deepEqual(refused.seen[0].at(-1),["*"])
    assert.deepEqual(refused.seen.at(-1).at(-1),["*","second"])
  }
  const lost=await search("objective",{role:"presentation"})
  assert.equal(lost.offered,false)
  assert.match(lost.status,/Regression on action/)
  const invalid=await search("search",{key:"absent"})
  assert.equal(invalid.offered,false)
  assert.equal(invalid.state,"failed")
  assert.deepEqual(errors,[])
  console.log("Both final proposal checks passed on two pages at three widths, including custom veto and lost control")
} catch (error) {
  bound.fail(error)
} finally {
  bound.end()
  await browser.close()
}
