#!/usr/bin/env node
// Read-only capture of an existing local publication. The browser never has
// network access. Only the optional, private preview keeps document content.
import {strict as assert} from "node:assert"
import {createHash,randomBytes} from "node:crypto"
import {execFileSync,fork} from "node:child_process"
import {cpSync,existsSync,linkSync,mkdirSync,mkdtempSync,readdirSync,readFileSync,realpathSync,renameSync,rmSync,statSync,writeFileSync} from "node:fs"
import {homedir,tmpdir} from "node:os"
import {createRequire} from "node:module"
import {dirname,join,relative,sep} from "node:path"
import {fileURLToPath,pathToFileURL} from "node:url"
import {gunzipSync} from "node:zlib"
import {loadSpecSimWeb} from "../../website/runtime/spec-sim-web.js"
import {publishReview,stageArrival,checkInline,screenPlan,servedPlan,deriveEdits,discoverReview,reviewPlan} from "../../runner/plan.mjs"
import {runArrival,replayScreen,replayServed} from "./web-driver.mjs"
import {collect,explore,hold,identity,settled,timerHold} from "./static-evidence.mjs"

const model="entaxis-ui-static.spec",system="entaxis-ui-static/Review"
const read=path=>readFileSync(path,"utf8")
const source=read(new URL("../../studio/analysis/"+model,import.meta.url))
const jobs="entaxis-ui-jobs.spec"
const jobSource=read(new URL("../../studio/analysis/"+jobs,import.meta.url))
const digest=value=>createHash("sha256").update(value).digest("hex")
const origin="http://127.0.0.1"
const write=(path,data)=>writeFileSync(path,data,{mode:0o600,flag:"wx"})
const json=(path,data)=>write(path,JSON.stringify(data)+"\n")

// One bound for one observer run. Each wait inside it ends on its own event: a build that
// exits, a page that is ready, a control that is idle. A loaded machine makes the run longer,
// never wrong. The bound ends only a run that never gets there; Studio's wait for the job
// (runner/assets/tuning.js) is the same 10 minutes.
const runBoundMs=600000
const expiry="The browser check ran past its bound of "+runBoundMs/60000+" minutes. No approval was issued."
const left=deadline=>{
  const ms=deadline-Date.now()
  if(ms<=0)throw Error(expiry)
  return ms
}
function rebuild(out,options,deadline) {
  try {execFileSync("entaxis-ui",["build",".","--out",out,...options],{timeout:left(deadline)})}
  catch(error) {throw error.code==="ETIMEDOUT"?Error(expiry):error}
}
function bounded(browser,deadline=Date.now()+runBoundMs) {
  let expired=false
  const timer=setTimeout(()=>{expired=true;browser.close().catch(()=>{})},Math.max(0,deadline-Date.now()))
  return {
    get expired(){return expired},
    fail:error=>{throw expired?Error(expiry):error},
    end:()=>clearTimeout(timer),
  }
}

// A publication root is explicit. Never follow directory symlinks or read hidden trees.
function publications(root) {
  const paths=[]
  function visit(base) {
    for (const entry of readdirSync(join(root,base),{withFileTypes:true})) {
      if(entry.name.startsWith("."))continue
      const path=join(base,entry.name)
      if(entry.isDirectory())visit(path)
      if(entry.isFile() && path.endsWith(".html"))paths.push(path)
    }
  }
  visit("")
  return paths.sort().map((file,i)=>({name:"page-"+(i+1),path:"/"+file.split(sep).join("/")}))
}

// Validate the transport contract before creating any files. No wildcards,
// traversal, network destinations, scripts or user-supplied exception lists.
function planOf(input,root) {
  function fields(row,allowed) {
    assert(row && typeof row==="object" && !Array.isArray(row) &&
      Object.keys(row).every(k=>allowed.includes(k)),"Unknown review field")
  }
  const text=s=>typeof s==="string" && s.trim()!==""
  fields(input,["pages","viewports","preview","derive"])
  assert(input.derive===undefined || typeof input.derive==="boolean","Invalid derivation mode")
  if(input.derive)input={
    viewports:["320x720","390x844","768x1024","1280x800"],
    pages:input.pages===undefined?publications(root):input.pages,
    ...input
  }
  assert(input.preview===undefined || typeof input.preview==="boolean")
  for(const rows of [input.viewports,input.pages])assert(Array.isArray(rows) && rows.length,"Empty review")
  assert(new Set(input.viewports).size===input.viewports.length,"Duplicate viewport")
  const viewports=input.viewports.map(key=>{
    assert(text(key) && /^[1-9]\d{1,3}x[1-9]\d{1,3}$/.test(key),"Invalid viewport")
    const [width,height]=key.split("x").map(Number)
    return {width,height}
  })
  for(const route of input.pages) {
    fields(route,["name","path","ready","states","tabs","responsive","disclosures","focus","preview"])
    assert(route.preview===undefined || typeof route.preview==="boolean")
    assert(text(route.name) && /^[a-z][a-z0-9-]*$/i.test(route.name),"Invalid page name")
    assert(text(route.path) && /^\/(?:[\w.-]+\/)*[\w.-]+\.html$/.test(route.path) &&
      !route.path.includes("..") && new URL(route.path,origin).pathname===route.path,"Invalid page path")
    for(const k of ["tabs","ready"])assert(!(k in route) || text(route[k]),"Invalid selector")
    for(const [kind,names] of Object.entries({states:["trigger","region"],responsive:["wide","narrow"],
      focus:["trigger","region"],disclosures:["trigger","closed","open"]})) {
      if(!(kind in route))continue
      assert(Array.isArray(route[kind]),"Expected a list")
      for(const row of route[kind]) {
        fields(row,names)
        assert(names.every(k=>text(row[k])),"Missing selector")
      }
    }
  }
  for(const key of ["name","path"])assert(new Set(input.pages.map(r=>r[key])).size===input.pages.length,"Duplicate page")
  assert(!input.preview || input.pages.some(r=>r.preview!==false),"Empty preview")
  return {...input,viewports}
}

const SIM_WASM_SHA256="f151bed8407eff3406cb928b0a8ebbf51d5802160d39f8283e5741c94f129cea"
let compiledSim
async function scenarioRunner(system,model,_source,livePreview=false) {
  const wasmGz=readFileSync(new URL("../../website/runtime/spec_sim_web.wasm.gz",import.meta.url))
  assert.equal(digest(wasmGz),SIM_WASM_SHA256,"Runtime mismatch")
  const sim=await (compiledSim??=loadSpecSimWeb(gunzipSync(wasmGz)))
  const sysName=system.replace("/","::")
  let modelJson
  if(livePreview && process.env.SPEC_BIN) {
    const specFile=fileURLToPath(new URL("../../studio/analysis/"+model,import.meta.url))
    modelJson=execFileSync(process.env.SPEC_BIN,["model",specFile],{encoding:"utf8",maxBuffer:32*1024*1024})
  } else {
    const modelGz=readFileSync(new URL("../../studio/analysis/"+model.replace(/\.spec$/,".model.json.gz"),import.meta.url))
    modelJson=gunzipSync(modelGz).toString("utf8")
  }
  const parsed=JSON.parse(modelJson)
  const decl=parsed.systems?.find(s=>s.name===sysName)
  assert(decl,"Missing policy system "+sysName)
  return (scenario,params)=>{
    const result=sim.runSession(modelJson,sysName,{
      member:scenario,
      given:{params:params??{}},
      steps:[],
    })
    assert.equal(result.failures.length,0,"Evidence rejected: "+result.failures.join("; "))
    return result.final_state.self
  }
}

async function policy() {
  const simulate=await scenarioRunner(system,model,source)
  const judge=evidence=>{
    const decisions=[]
    for(let i=0;i<evidence.length;i+=1000) {
      decisions.push(...simulate("run",{evidence:evidence.slice(i,i+1000)}).dispositions)
    }
    assert.equal(decisions.length,evidence.length)
    return decisions
  }
  const verdict=(actionable,exploration,regressions=0,unverified=0,replay)=>{
    const {planned,checked,failed}=exploration??{planned:0,checked:0,failed:0}
    return simulate("verdict",{coverage:{planned,checked,failed,actionable,regressions,unverified},replay})
  }
  return {judge,derive:controls=>simulate("derive",{controls}),verdict}
}

function measured(measure,leaves) {
  if(measure==="overflow")return Math.max(...leaves.values())
  if(measure==="object_text")return [...leaves.values()].reduce((sum,n)=>sum+n,0)
  return leaves.size
}

// Components sharing a finding count once, with the original measured value.
// Verify the complete occurrence inventory against the independent aggregate.
function trace(observation,active) {
  const groups=new Map()
  const ref=({key,measure})=>key+"\0"+measure
  const add=flag=>{
    if(!groups.has(ref(flag)))groups.set(ref(flag),{key:flag.key,measure:flag.measure,leaves:new Map()})
    const row=groups.get(ref(flag))
    row.leaves.set(flag.position,Math.max(row.leaves.get(flag.position)??0,flag.value))
  }
  for(const flag of observation.findings)add(flag)
  const expected=[]
  for(const {key,measures} of observation.components)for(const measure of ["hidden","clipped","occluded","overflow","object_text"]) {
    if(measures[measure]<=(measure==="overflow"?1:0))continue
    const row=groups.get(ref({key,measure}))
    assert(row && measures[measure]===measured(measure,row.leaves),
      "Missing observation evidence")
    row.value=measures[measure]
    expected.push(row)
  }
  assert.equal(groups.size,expected.length)
  // Hidden leaves in activated states are verified using the exact same element.
  // Additional clipping and overflow count even when absent on initial arrival.
  for(const flag of active) {
    add(flag)
  }
  return [...groups.values()]
}

function classify(capture,others,judge) {
  const {groups,proof,meta}=capture
  for(const [i,pair] of proof.widths.entries()) {
    for(const side of ["wide","narrow"]) {
      assert(others.every(o=>o.proof.widths[i][side].length===pair[side].length),
        "Responsive inventory changed")
      proof.proofs.push({kind:"responsive-"+side,activated:pair[side].filter(Boolean).length,
        branches:pair[side].length})
    }
  }
  const evidence=groups.map(({measure,leaves})=>{
    const positions=[...leaves.keys()]
    const shown=positions.filter(pos=>proof.revealed.has(pos) || (proof.responsive.has(pos) &&
      others.some(o=>o.meta.width!==meta.width && o.structure===capture.structure &&
        o.proof.responsive.has(pos) && o.proof.revealed.has(pos))))
    return {measure,value:measured(measure,leaves),
      leaves:positions.length,revealed:measure==="hidden"?shown.length:0,
      scrolled:measure==="overflow"?positions.filter(pos=>proof.scrolled.has(pos)).length:0}
  })
  const verdicts=judge(evidence)
  const findings=groups.map((g,i)=>({key:g.key,...evidence[i],disposition:verdicts[i],
    owner:capture.owners?.[g.leaves.keys().next().value]??undefined,
    source:g.value===undefined?"activation":"arrival"}))
  const count=kind=>findings.filter(f=>f.disposition===kind).length
  let exploration
  if(proof.automatic) {
    const {planned,unsupported,unsupportedSites,pendingSites,limit,results}=proof.automatic
    const steps=results.map(({kind,site,key,component,violations,owner,target})=>({
      kind,site,key,component,violations,...owner===undefined?{}:{owner,target}
    }))
    const {page,width,height}=meta
    exploration={page,width,height,planned,checked:steps.length,unsupported,unsupportedSites,pendingSites,limit,
      failed:steps.filter(s=>s.violations).length,steps}
  }
  return {...meta,elapsedMs:capture.elapsedMs,exploration,
    raw:findings.filter(f=>f.source==="arrival").length,activated:findings.filter(f=>f.source==="activation").length,
    inactive:count("inactive"),scroll:count("scroll"),actionable:count("actionable"),proofs:proof.proofs,findings}
}

// Capture the original generated files and only the local resources actually requested.
// The dashboard reads this private content separately from the checked scenario.
function savePreview(assets,project,projection) {
  // Browsers load only the active font faces. The Evolve comparison also
  // needs faces and images used at the other target widths.
  for(const [key,path] of assets)if(key.endsWith(".css")) {
    for(const [,value] of read(path).matchAll(/url\(["']?([\w./-]+\.(?:woff2?|svg|png|jpe?g|webp|gif|avif))["']?\)/gi)) {
      const file=new URL(value,origin+"/"+key).pathname.slice(1)
      const root=path.slice(0,-key.length)
      assert(path===join(root,key) && realpathSync(join(root,file))===join(root,file),"Invalid preview dependency")
      assets.set(file,join(root,file))
    }
  }
  for(const [key,path] of assets) {
    if(!/\.(html|css|woff2?|svg|png|jpe?g|webp|gif|avif)$/i.test(key))continue
    assert(/^[\w][\w./-]*$/.test(key) && !key.includes(".."),"Invalid preview resource")
    const text=key.endsWith(".html") || key.endsWith(".css")
    const data=readFileSync(path)
    const hash=digest(data)
    if(projection.has(key)) {
      assert.equal(projection.get(key).hash,hash,"Preview changed during inspection")
      continue
    }
    projection.set(key,{key,hash,text})
    const target=text?join(project,"build/ui-static",hash+".json"):join(project,"assets",key)
    mkdirSync(dirname(target),{mode:0o700,recursive:true})
    if(text) {
      if([...projection.values()].filter(item=>item.hash===hash).length===1)json(target,data.toString("utf8"))
    } else write(target,data)
  }
}

async function capture(browser,route,viewport,root,project,projection,trial,css,derive,hooks) {
  const {name,path,ready="main"}=route
  const context={name,viewport,trial:Boolean(css) || root===hooks.candidateRoot}
  const errors=new Set(),assets=new Map()
  // Keep storage, history, focus and disclosure state independent for each gesture.
  async function visit(run) {
    const ctx=await browser.newContext({viewport,offline:true,serviceWorkers:"block",reducedMotion:"reduce",
      colorScheme:hooks.colorScheme??"light"})
    let failed=false
    try {
      const page=await ctx.newPage()
      // Each wait ends on its own event. The review's one bound ends a page that never gets there.
      page.setDefaultTimeout(0)
      await page.addInitScript(timerHold)
      page.on("pageerror",()=>errors.add("page"))
      page.on("popup",other=>{errors.add("popup");other.close()})
      let downloads=0
      page.on("download",()=>downloads++)
      await ctx.route("**/*",async intercept=>{
        try {
          const req=intercept.request(),url=new URL(req.url())
          assert(url.origin===origin && req.method()==="GET")
          const key=decodeURIComponent(url.pathname).slice(1)
          const path=realpathSync(join(root,key))
          assert(!relative(root,path).split(sep).includes("..") && statSync(path).isFile())
          if(req.isNavigationRequest())assert(url.pathname===route.path && req.frame()===page.mainFrame())
          assets.set(key,path)
          await intercept.fulfill({path})
        } catch {errors.add("resource");await intercept.abort()}
      })
      const open=async dest=>{
        const response=await page.goto(origin+dest)
        assert(response.ok() && page.url()===origin+dest)
        // Bound both the visible shell and its asynchronous publication.
        // A visible main alone cannot establish the interaction inventory.
        await page.locator(ready).waitFor({state:"visible"})
        await page.waitForFunction(sel=>{
          const el=document.querySelector(sel)
          return Boolean(el && el.getAttribute("aria-busy")!=="true" && !el.querySelector('[aria-busy="true"]'))
        },ready)
        if(css && !hooks.candidateRoot) {
          await page.evaluate(key=>{document.body.dataset.entaxisPage=key},path.slice(1))
          await page.addStyleTag({content:css})
        }
        await settled(page)
        return identity(page)
      }
      const result=await run(page,open)
      assert(!downloads || downloads===1 && result.kind==="download","Unexpected download during static review")
      return result
    } catch(error) {
      failed=true
      throw error
    } finally {
      await ctx.close().catch(closeErr=>{if(!failed)throw closeErr})
    }
  }
  const signature=elements=>elements.evaluate(async nodes=>{
    // Reusing a position across widths requires the same element sequence
    // and the same content. No text or application IDs leave the browser.
    const bytes=new TextEncoder().encode(nodes[0].outerHTML)
    const result=await crypto.subtle.digest("SHA-256",bytes)
    return Array.from(new Uint8Array(result)).join(",")
  })
  return visit(async(page,open)=>{
    const journey={...viewport,page:name,steps:[
      {verb:"open",screen:path,at:0},
      {verb:"expect",how:"screen",screen:name,at:1}
    ]}
    let elements
    // The arrival reading, its screenshot, its owners and its structure describe one state of the
    // page. Its timers wait until they are taken (static-evidence.mjs, timerHold).
    const result=await runArrival({page,journey,capture:{trace:true,trial},
      open:async dest=>{elements=await open(dest);await hold(page,true)},screen:()=>page.url()===origin+path?name:null})
    const o=result.observation
    const bodyPx=await page.evaluate(()=>Math.ceil(document.body.getBoundingClientRect().height))
    // Playwright's default caret masking leaves empty style attributes on inputs.
    const screen=hooks.compare?digest(await page.screenshot({caret:"initial"})):undefined
    // Bind only unique author IDs that occur in the original document. The
    // browser receives ordinals into its own source, never captured text or IDs.
    const owners=hooks.sources?await elements.evaluate((nodes,html)=>{
      const template=document.createElement("template")
      template.innerHTML=html
      const names=new Map()
      const key=el=>el.id || (el.dataset.euiId?"@"+el.dataset.euiId:null)
      const selector="[id],[data-eui-id]"
      for (const [i,el] of template.content.querySelectorAll(selector).entries()) {
        const name=key(el)
        if(name)names.set(name,names.has(name)?null:i)
      }
      return nodes.map(el=>{
        const owner=el.closest(selector)
        return owner?names.get(key(owner))??null:null
      })
    },read(join(root,path))):null
    const components=o.componentAt
    const at=site=>({...siteRef(site,components,o.components),...owners?{owner:owners[site]}:{}})
    await hooks.onArrival?.({...context,page})
    const structure=derive || route.responsive?.length ? await signature(elements) : ""
    await hold(page,false)
    const automatic=derive && await explore(elements,derive,run=>visit(async(fresh,load)=>{
      const nodes=await load(path)
      assert(await signature(nodes)===structure,"Structure changed between interaction replays")
      return run(fresh,nodes)
    }),o,(page,step)=>hooks.onAction?.({...context,page,step:{...step,...at(step.site)}}),hooks.compare)
    const proof=await collect(page,elements,route,o,automatic)
    if(automatic) {
      for (const step of automatic.results)Object.assign(step,at(step.site))
      automatic.unsupportedSites=automatic.unsupportedSites.map(at)
      automatic.pendingSites=automatic.pendingSites.map(at)
    }
    const groups=trace(o,proof.active)
    const meta={page:name,path,...viewport,bodyPx,loadMs:o.loadMs,firstPaintMs:o.firstPaintMs,screen,components:o.components.length,
      heightPx:o.components[0].measures.height,scrollPx:o.components[0].measures.scroll}
    const strip=obs=>{delete obs.shown;delete obs.findings;delete obs.componentAt;delete obs.interactiveAt}
    strip(o)
    if(o.trial)strip(o.trial)
    assert.equal(errors.size,0,"Page or resource failed")
    if(projection && route.preview!==false)savePreview(assets,project,projection)
    await hooks.onProgress?.(context)
    return {meta,proof,groups,structure,components,owners,observation:o,elapsedMs:result.elapsedMs}
  })
}

// A position refers to an anonymous node in this observation. Ignore any
// application-provided path when publishing an interaction identifier.
function siteRef(site,positions,components) {
  const component=positions[site],key=components[component]?.key
  assert(Number.isInteger(component) && key,"Unmeasured interaction site")
  return {site,key:key.startsWith("$")?key:"node-"+component,component}
}

// Re-run every activation under the proposed stylesheet. A changed label or
// an unreachable control on a previously closed panel must still fail.
function compareNodes(a,b) {
  assert.equal(a.length,b.length,"Trial changed the component inventory")
  const impaired=[]
  for(const [i,n] of a.entries()) {
    const m=b[i]
    assert(n.key===m.key && n.tag===m.tag && n.parent===m.parent,"Trial changed a component")
    const from=n.measures,to=m.measures
    const active=from.controls && from.visible
    if(active && (!to.visible || !to.controls || to.width<from.width || to.height<from.height) ||
      ["small","offscreen","reach","scroll","scrolling"].some(k=>to[k]>from[k]))impaired.push(n.key)
  }
  return impaired
}

function compare(before,after) {
  const impaired=compareNodes(before.observation.components,after.observation.components)
  const a=before.proof.automatic,b=after.proof.automatic
  if(!a)return {regressions:impaired,affected:[]}
  const changed=new Map(),verified=new Set()
  function inspect(left,right,stage,trigger) {
    for(const site of new Set([...left.keys(),...right.keys()])) {
      const from=left.get(site),to=right.get(site)
      // Vertical compaction alone is allowed. The independent geometry
      // comparison still checks reach, clipping and scrolling in every state.
      const same=from && to && from.meaning===to.meaning
      if(from && to && !same)impaired.push("meaning-"+site)
      if(same && from.signature===to.signature &&
          !to.positions.some((pos,i)=>pos>from.positions[i]+0.5))continue
      // Show the first changed rendering, prioritising a shrunken target
      // over a cosmetic difference on arrival. No image or style is retained.
      if(!changed.has(site) || from && (!to || to.size.some((n,i)=>n<from.size[i])))
        changed.set(site,{stage,trigger,before:from?.size,after:to?.size})
    }
  }
  inspect(a.arrival,b.arrival,"arrival")
  const visited=new Map(b.results.map(s=>[s.site,s]))
  for(const step of a.results) {
    const next=visited.get(step.site)
    visited.delete(step.site)
    if(!next || next.kind!==step.kind || next.target!==step.target ||
        next.violations>step.violations || step.appearances.length!==next.appearances.length) {
      impaired.push(step.kind+"-"+step.site)
      continue
    }
    for(const [i,state] of step.appearances.entries()) {
      const trial=next.appearances[i]
      inspect(state.targets,trial.targets,state.stage,step.site)
      if(state.stage!==trial.stage || state.controls.length!==trial.controls.length)
        impaired.push(step.kind+"-"+step.site)
      else impaired.push(...compareNodes(state.controls,trial.controls))
    }
    if(!step.violations && !next.violations)verified.add(step.site)
  }
  for(const step of visited.values())impaired.push(step.kind+"-"+step.site)
  const affected=[...changed.keys()].sort((a,b)=>a-b).map(site=>({
    ...siteRef(site,before.components,before.observation.components),...changed.get(site),
    supported:verified.has(site),owner:before.owners?.[site]??undefined
  }))
  return {regressions:[...new Set(impaired)],affected}
}

function summary(rows) {
  const report={limit:rows[0].limit,rows}
  for(const key of ["planned","checked","unsupported","failed"])
    report[key]=rows.reduce((n,r)=>n+r[key],0)
  return report
}

export async function review(file,directory,project,candidate,hooks={}) {
  const root=realpathSync(directory)
  const plan=planOf(file==="auto"?{derive:true}:JSON.parse(read(file)),root)
  const {judge,derive,verdict}=await policy()
  const discover=plan.derive?derive:undefined
  const trial=candidate?{name:"Proposed layout",css:read(candidate)}:
    hooks.candidateRoot?{name:"Proposed model"}:globalThis.uiTrial
  const options={...hooks,compare:Boolean(candidate || hooks.candidateRoot)}
  if(hooks.candidateRoot)assert.deepEqual(publications(hooks.candidateRoot),publications(root),"Page coverage changed")
  assert(!candidate || trial.css.trim(),"Missing proposal")
  mkdirSync(project,{mode:0o700})
  write(join(project,model),source)
  const {chromium}=createRequire(import.meta.url)("playwright")
  const browser=await chromium.launch({
    executablePath:process.env.CHROME || undefined,
    args:["--disable-dev-shm-usage","--disable-gpu"],
  })
  const run=bounded(browser,hooks.deadline)
  const samples=[],stagedRoutes=[],projection=plan.preview?new Map():undefined
  let reviewFailed=false
  try {
    for(const route of plan.pages) {
      const captures=[],proposals=[]
      // Capture one viewport at a time so Chromium holds at most one full-page renderer
      // and Node retains at most one component tree in memory before staging it to disk.
      // Cross-width responsive classification runs once all viewports of the page finish.
      for(const viewport of plan.viewports) {
        const c=await capture(browser,route,viewport,root,project,projection,options.compare?null:trial,null,discover,options)
        if(options.compare) {
          const next=await capture(browser,route,viewport,options.candidateRoot??root,project,projection,null,trial.css,discover,options)
          next.comparison=compare(c,next)
          c.observation.trial={...trial,...next.observation}
          delete next.observation
          delete next.components
          proposals.push(next)
        }
        stagedRoutes.push(stageArrival(project,{...c.meta,name:route.name,expected:route.name,
          elapsedMs:c.elapsedMs,observation:c.observation}))
        delete c.observation
        delete c.components
        captures.push(c)
      }
      for (const [i,c] of captures.entries()) {
        const sample=classify(c,captures,judge)
        if(options.compare)sample.candidate={...classify(proposals[i],proposals,judge),...proposals[i].comparison}
        samples.push(sample)
      }
    }
  } catch(error) {reviewFailed=true;run.fail(error)}
  finally {
    run.end()
    await browser.close().catch(closeErr=>{if(!reviewFailed)throw closeErr})
  }
  const totals={pages:plan.pages.length,samples:samples.length}
  for(const key of ["components","raw","activated","inactive","scroll","actionable"])
    totals[key]=samples.reduce((n,row)=>n+row[key],0)
  const unresolved={}
  for(const sample of samples)for(const {measure,disposition} of sample.findings)
    if(disposition==="actionable")unresolved[measure]=(unresolved[measure]??0)+1
  totals.unresolved=unresolved
  if(options.compare) {
    totals.candidateActionable=samples.reduce((n,r)=>n+r.candidate.actionable,0)
    totals.regressions=samples.reduce((n,r)=>n+r.candidate.regressions.length,0)
    totals.unverified=samples.reduce((n,r)=>n+r.candidate.affected.filter(s=>!s.supported).length,0)
  }
  const exploration=plan.derive?summary(samples.map(row=>row.exploration)):undefined
  const candidateExploration=plan.derive && options.compare?summary(samples.map(row=>row.candidate.exploration)):undefined
  if(exploration) {
    const {rows,...counts}=exploration
    totals.exploration=counts
  }
  const replay=hooks.requireImprovement?samples.map(row=>({before:row.bodyPx,after:row.candidate.bodyPx,
    scroll_before:row.scrollPx,scroll_after:row.candidate.scrollPx})):undefined
  const baseline=verdict(totals.actionable,exploration)
  const trialDecision=options.compare && verdict(totals.candidateActionable,candidateExploration,totals.regressions,totals.unverified,replay)
  if(replay)for(const [i,sample] of samples.entries())sample.candidate.layoutLoss=trialDecision.losses[i]
  if(candidateExploration) {
    const {rows,...counts}=candidateExploration
    totals.candidateExploration=counts
  }
  const passed=baseline.passed && (!options.compare || trialDecision.passed)
  const report={format:"entaxis-ui/static-review/1",passed,totals,samples}
  json(join(project,"build/static-review.json"),report)
  publishReview({project,source:project,stagedRoutes,edits:{staticReview:{...totals,passed,exploration,candidateExploration,
    projection:projection?[...projection.values()]:undefined}}})
  return report
}

// A snapshot covers all the files delivered by the CLI. Check it again before writing
// and on the rebuilt site. The private publisher receipt itself is not a page asset.
function manifest(root,project=false) {
  const files=[]
  function collect(dir) {
    for(const entry of readdirSync(dir,{withFileTypes:true})) {
      if(project ? entry.name.startsWith(".") || ["node_modules","build"].includes(entry.name) :
         entry.name===".entaxis-ui" && dir===root)continue
      const path=join(dir,entry.name)
      if(entry.isDirectory())collect(path)
      else {
        assert(entry.isFile(),"Non-regular publication asset")
        files.push([relative(root,path),digest(readFileSync(path))])
      }
    }
  }
  collect(root)
  return files.sort(([a],[b])=>a<b?-1:a>b?1:0)
}
const snapshot=root=>digest(JSON.stringify(manifest(root)))

// Keep the checked page, ordinal, type of gesture and measurements. Never return
// a screenshot, DOM text, field value or local filename from the observer.
async function observe(directory,work,{colorScheme="light",candidateRoot,deadline}={}) {
  const {passed,totals,samples}=await review("auto",directory,join(work,"review"),null,
    {candidateRoot,colorScheme,deadline,sources:true,requireImprovement:!!candidateRoot})
  const measures=({heightPx,bodyPx,scrollPx,elapsedMs,loadMs,firstPaintMs,screen,actionable,exploration,regressions,affected,layoutLoss,findings})=>({
    heightPx,bodyPx,scrollPx,elapsedMs,loadMs,firstPaintMs,screen,actionable,regressions,affected,layoutLoss,steps:exploration.steps,
    findings:findings.filter(f=>f.disposition==="actionable").map(({owner,measure,value})=>({owner,measure,value})),
    planned:exploration.planned,gaps:exploration.unsupportedSites,pending:exploration.pendingSites
  })
  // A control can have different permissions at different widths. Compare the
  // same positions before and after each trial, retaining untested positions.
  const key=(i,n)=>"view-"+i+"-"+n
  const rows=trial=>samples.flatMap((sample,i)=>{
    const {steps,unsupportedSites,pendingSites}=trial?sample.candidate.exploration:sample.exploration
    return [{key:key(i,"arrival"),kind:"publication",modeled:false,exercised:true,readback:false,failed:false},
      ...[...steps,...unsupportedSites,...pendingSites].sort((a,b)=>a.site-b.site).map(s=>({
        key:key(i,s.site),kind:"publication",modeled:false,exercised:s.violations!==undefined,
        readback:false,failed:s.violations>0
      }))]
  })
  const before=rows(false),after=candidateRoot?rows(true):before
  const coverage=reviewPlan(after)
  const affected=candidateRoot?samples.flatMap((s,i)=>[key(i,"arrival"),...s.candidate.affected.map(a=>key(i,a.site))]):[]
  const eligible=!candidateRoot || reviewPlan(after,process.env.ENTAXIS_HOME,{before,affected})
  return {format:"entaxis-ui/browser-proof/1",colorScheme,passed:passed && eligible,totals,coverage,
    samples:samples.map(row=>({path:row.path,width:row.width,height:row.height,...measures(row),
      candidate:row.candidate && measures(row.candidate)}))}
}

// Bind the receipt to the published source archive and each delivered asset.
export async function prove(directory,sessionFile) {
  const session=JSON.parse(read(sessionFile))
  const work=mkdtempSync(join(tmpdir(),"eui-docs-"))
  try {
    const build=snapshot(directory)
    const proof=await observe(directory,work)
    assert(proof.passed && build===snapshot(directory),"Documentation verification failed")
    const sheet=digest(read(join(directory,"entaxis.ui.css")))
    assert.equal("sha256:"+digest(JSON.stringify(session.files)),session.version)
    session.proof={...proof,version:session.version,build,sheet,assets:manifest(directory)}
    writeFileSync(sessionFile,JSON.stringify(session))
    return proof
  } finally {rmSync(work,{recursive:true,force:true})}
}

// For a project's first edit, link `entaxis.ui.css` with the exact contract of `2-web/entaxis-ui-sheet.spec`.
function linkStyles(directory,_work) {
  const pages=publications(directory)
  assert(!existsSync(join(directory,"entaxis.ui.css")),"Stylesheet collision")
  const linked={}
  for(const {path} of pages) {
    const key=path.slice(1)
    const doc=read(join(directory,path))
    const depth=Math.max(0,key.split("/").length-1)
    const href="../".repeat(depth)+"entaxis.ui.css"
    const parts=doc.split("</head>")
    assert(parts.length===2,"Malformed page head: "+key)
    const head=parts[0]
    const body=parts[1].split("<body")
    assert(head.split("<head>").length===2 && !head.includes("<body") && !head.includes('href="'+href+'"') &&
      body.length>=2 && !parts[1].includes("data-entaxis-page="),"Malformed page structure: "+key)
    const escaped=key.replaceAll("&","&amp;").replaceAll('"',"&quot;").replaceAll("<","&lt;")
    linked[key]=head+'<link rel="stylesheet" href="'+href+'">'+"</head>"+body[0]+'<body data-entaxis-page="'+escaped+'"'+body.slice(1).join("<body")
  }
  for(const [key,html] of Object.entries(linked))writeFileSync(join(directory,key),html)
}

// Bind each replay to its local sources. The manifest selects one public view or the
// packaged owner. No absolute file path, identity, raw operation, DOM value or server
// diagnostic crosses the Studio boundary.
function statefulBuild(project,colorScheme,candidateRoot) {
  const files=manifest(project,true).filter(([file])=>file.endsWith(".spec") ||
    file==="entaxis.ui.json" || file==="entaxis.ui.css" && !candidateRoot)
  if(candidateRoot) {
    const path=join(candidateRoot,"entaxis.ui.css")
    if(existsSync(path))files.push(["entaxis.ui.css",digest(readFileSync(path))])
  }
  return digest(JSON.stringify([colorScheme,files.sort()]))
}

async function screenProof(browser,model,project,candidateRoot,colorScheme) {
  const {plan,files,sources,reading,evidence,seed}=model
  const source=sources.values().next().value
  assert(source,"Missing application source")
  const capture=async root=>{
    const sheet=join(root,"entaxis.ui.css")
    const assets={...files}
    if(existsSync(sheet))assets["theme.css"]+="\n"+read(sheet)
    return (await replayScreen(browser,assets,plan,{colorScheme})).results
  }
  const current=await capture(project)
  const proposed=candidateRoot?await capture(candidateRoot):null
  // Only identical pairs can reuse a reading. Keep every visit in the ordered evidence.
  const unique=new Map(),observations=[],baseline=[],groups=[]
  const group=visits=>{
    assert(visits.length)
    return groups.push({states:visits.map(v=>v.state),rows:visits.map(v=>v.row)})-1
  }
  const indexes=(proposed||current).map(({width,height,views,visits,keyboard},i)=>{
    const prior=current[i]
    assert(width===prior.width && height===prior.height)
    const index=(row,before)=>{
      assert.equal(row.state,before.state)
      const signature=JSON.stringify(proposed?[row.nodes,before.nodes]:row.nodes)
      if(!unique.has(signature)){
        unique.set(signature,observations.length)
        observations.push(row.nodes)
        if(proposed)baseline.push(before.nodes)
      }
      return {state:row.state,row:unique.get(signature)}
    }
    const byState=new Map(views.map((v,j)=>[v.state,[index(v,prior.views[j])]]))
    const sequence=visits.map((v,j)=>index(v,prior.visits[j]))
    for(const visit of sequence)byState.get(visit.state).push(visit)
    let offset=0
    const walks=plan.walk.trace.map(path=>{
      const start=offset
      offset+=path.length
      return group(sequence.slice(start,offset))
    })
    assert.equal(offset,sequence.length)
    const states=Array.from(byState,([state,rows])=>({state,index:group(rows)}))
    return {width,height,checked:keyboard.length,states,walks}
  })
  const {readings,summaries}=reading(observations,baseline,groups)
  assert.equal(readings.length,observations.length)
  assert.equal(summaries.length,groups.length)
  assert(summaries.every((s,i)=>s.steps===groups[i].states.length))
  const failures=new Map()
  const fail=(key,reason)=>{
    const site=plan.observed.find(s=>"#"+s.path.at(-1)===key)
    const component=site?.control??"Screen"
    const owner=sources.has(site?.definition)?site.definition:sources.keys().next().value
    const where=sources.get(owner)
    failures.set([where.file,where.line,component,reason].join("/"),
      {...where,component,reason,owner})
  }
  for(const row of readings)if(!row.passed) {
    for(const key of row.failed) {
      const rules=row.violations[key]
      if (!rules.length)fail(key,"invariant")
      for (const rule of rules) fail(key,rule.replaceAll("_","-"))
    }
    for(const key of row.regressions)fail(key,"regression")
    if(!row.failed.length && !row.regressions.length)fail(null,"missing-observation")
  }
  const samples=indexes.map(sample=>{
    const states=sample.states.map(({state,index})=>{
      const {passed,tested,reach,before,regressions,steps}=summaries[index]
      return {state,passed,tested,reach,before,regressions,visits:steps}
    })
    return {...sample,walks:sample.walks.map(i=>summaries[i]),failed:states.filter(s=>!s.passed).length,states}
  })
  return {states:evidence.states,paths:plan.paths.length,keyboard:plan.keyboard.length,trace:plan.trace,
    refused:plan.refused.length,pending:evidence.unreached.length,seed,walks:evidence.exploration.walks,
    walkTrace:plan.walk.trace,walkDepth:plan.walk.depth,
    bounds:evidence.bounds,witnesses:evidence.scenarios.length,owner:sources.keys().next().value,source,samples,failures:[...failures.values()]}
}

function trustedFixture(project) {
  const file=process.env.ENTAXIS_UI_FIXTURE
  assert(file?.startsWith("/") && file.endsWith(".spec") &&
    realpathSync(file)===file && statSync(file).isFile() &&
    !file.startsWith(realpathSync(project)+sep),"Expected a trusted external fixture")
  return file
}

function statefulPlan(project,colorScheme) {
  const file=join(project,"entaxis.ui.json")
  if(!existsSync(file))return
  let manifest
  const text=read(file)
  try {manifest=JSON.parse(text)??{}}catch{throw Error("Invalid application manifest")}
  assert(manifest && typeof manifest==="object" && !Array.isArray(manifest),"Invalid application manifest")
  const system=typeof manifest.flow==="string" && manifest.flow ? manifest.flow :
    typeof manifest.system==="string" && manifest.system ? manifest.system : null
  assert(system,"Invalid application manifest")
  let input
  if(Object.hasOwn(manifest,"stateful")) {
    const hint=manifest.stateful
    assert(hint && typeof hint==="object" && Object.keys(hint).length===1 &&
      (typeof hint.screen==="string" || hint.fixture==="shelf" ||
        typeof hint.owner==="string" && /^[\w-]+\/[\w-]+$/.test(hint.owner)),"Unsupported stateful review")
    input=hint.screen!==undefined?{screens:[hint.screen]}:hint
  } else if(system!=="entaxis-ui-starter/Site")input=discoverReview(project,system)
  if(!input)return
  assert(["dark","light"].includes(colorScheme))
  const fixtureFile=input.owner && trustedFixture(project)
  const fingerprint=root=>{
    const snapshot=statefulBuild(project,colorScheme,root)
    return fixtureFile?digest(snapshot+digest(readFileSync(fixtureFile))):snapshot
  }
  return {system,input,fixtureFile,fingerprint,build:fingerprint()}
}

// Discovery never attaches to a preview. The owner supplies a separate isolated
// session for editor writes. Missing permissions leave those sites pending.
function surfaceProof(project,system,output) {
  const plan=deriveEdits({project,packageName:system.split("/")[0],output,
    world:[fileURLToPath(new URL("./entaxis-ui-surface-web.spec",import.meta.url))]})
  return {coverage:plan.coverage,states:plan.models.reduce((n,m)=>n+m.states,0),
    witnesses:plan.models.reduce((n,m)=>n+m.scenarios.length,0),paths:plan.trials.length,
    forms:plan.contracts.filter(c=>c.site.form).length,pending:plan.coverage.pending,
    keyboard:0,refused:0,samples:[],failures:[]}
}

function screenGroup(proofs) {
  const sum=k=>proofs.reduce((n,p)=>n+p[k],0)
  const samples=proofs.flatMap((p,screen)=>p.samples.map(s=>({...s,screen})))
  const coverage=reviewPlan(proofs.map((p,i)=>({key:"screen-"+i,kind:"screen",
    modeled:true,exercised:p.keyboard>0,readback:false,
    failed:!!(p.failures.length || p.pending || p.samples.some(s=>s.failed))})))
  if(proofs.length===1)return {...proofs[0],coverage}
  return {screens:proofs,states:sum("states"),witnesses:sum("witnesses"),keyboard:sum("keyboard"),
    paths:sum("paths"),pending:sum("pending"),refused:sum("refused"),samples,
    failures:proofs.flatMap(p=>p.failures),coverage}
}

// The replays have the same one bound as a browser approval: the job's deadline, by default
// the 10 minutes Studio waits for it. No wait inside them has a clock of its own.
export async function runStateful({project=process.cwd(),colorScheme="light",replay,candidateRoot,
    deadline=Date.now()+runBoundMs}={}) {
  const request=statefulPlan(project,colorScheme)
  if(!request)return
  const {system,input,build,fixtureFile,fingerprint}=request
  if(replay!==undefined && replay!==build)throw Error("Stale stateful review")
  const target=input.surfaces?"application":input.screens?"screen":"served"
  const home=process.env.ENTAXIS_HOME,proposed=candidateRoot && fingerprint(candidateRoot)
  const receipt={format:"entaxis-ui/stateful/1",target,build,colorScheme,proposed}
  const work=mkdtempSync(join(tmpdir(),"eui-stateful-"))
  let browser,run,source={file:"entaxis.ui.json",line:1},reason="model"
  try {
    let proof
    if(target==="application") {
      proof=surfaceProof(project,system,work)
    }
    if(target==="served" || input.screens?.length) {
      const {chromium}=createRequire(import.meta.url)("playwright")
      browser=await chromium.launch({
        executablePath:process.env.CHROME || undefined,
        ignoreDefaultArgs:["--hide-scrollbars"],
        args:["--disable-dev-shm-usage","--disable-gpu"],
      })
      run=bounded(browser,deadline)
    }
    if(input.screens?.length) {
      const screens=[]
      for(const view of input.screens) {
        const output=mkdtempSync(join(work,"view-"))
        reason="model"
        const model=screenPlan({project,output,system,view})
        source=model.sources.values().next().value??source
        reason="keyboard-readback"
        screens.push(await screenProof(browser,model,project,candidateRoot,colorScheme))
      }
      const group=screenGroup(screens)
      if(!proof)proof=group
      else {
        proof.screens=screens
        proof.samples=group.samples
        proof.failures=group.failures
        proof.pending+=group.pending
      }
    } else if(target==="served") {
      assert(!candidateRoot,"A served fixture cannot verify a publication")
      const name="entaxis-ui-inline.spec"
      const trusted=read(new URL("../../runner/inline/"+name,import.meta.url))
      assert(system==="entaxis-ui-inline/Review" && read(join(project,name))===trusted)
      write(join(work,name),trusted)
      const evidence=checkInline({project:work})
      const model=servedPlan({output:work,owner:input.owner,fixtureFile})
      reason="service-readback"
      proof={states:evidence.states,witnesses:evidence.scenarios.length,bounds:evidence.bounds,failures:[],
        ...await replayServed(browser,model,home,work,colorScheme,deadline)}
    }
    reason="stale"
    assert.equal(fingerprint(),build)
    if(candidateRoot)assert.equal(fingerprint(candidateRoot),proposed)
    if(proof.pending)proof.failures.push({...source,component:target,reason:"pending"})
    if(!proof.failures.length && proof.samples.some(s=>!s.checked || s.failed))
      proof.failures.push({...source,component:target,reason:"invariant"})
    return {...receipt,...proof,passed:proof.coverage.complete && proof.samples.length>0 && !proof.failures.length}
  } catch {
    // A replay stopped by the bound names the bound, not the step it was in.
    if(run?.expired || Date.now()>=deadline)reason="past-bound"
    return {...receipt,passed:false,states:0,paths:0,keyboard:0,pending:1,refused:0,samples:[],
      failures:[{...source,component:target,reason}]}
  } finally {
    run?.end()
    try {await browser?.close()} finally {rmSync(work,{recursive:true,force:true})}
  }
}

// Invoked through the local Entaxis queue. The request never chooses paths or commands.
async function verify({colorScheme,delta,params,base,inspect,stateful,replay}) {
  assert(["dark","light"].includes(colorScheme))
  if(stateful===true) {
    const result=await runStateful({colorScheme,replay})
    assert(result,"Missing stateful review")
    return result
  }
  const deadline=Date.now()+runBoundMs
  const work=mkdtempSync(join(tmpdir(),"eui-verify-"))
  try {
    const current=join(work,"current")
    const started=performance.now()
    rebuild(current,[],deadline)
    const cleanBuildMs=Math.ceil(performance.now()-started)
    const build=snapshot(current)
    if(inspect)return {build,stateful:statefulPlan(process.cwd(),colorScheme)?.build}
    const sheet=join(current,"entaxis.ui.css")
    const original=existsSync(sheet)?read(sheet):null
    assert.equal(base,original===null?null:digest(original),"Reload the changed stylesheet")
    let candidateRoot,proposed
    if(params) {
      assert(delta===undefined && Object.keys(params).length)
      const options=Object.entries(params).flatMap(([name,value])=>{
        assert(/^[a-zA-Z_][\w-]*$/.test(name) && Number.isSafeInteger(value) && value>=0)
        return ["--param",name+"="+value]
      })
      candidateRoot=join(work,"proposed")
      rebuild(candidateRoot,options,deadline)
      proposed=snapshot(candidateRoot)
    } else if(delta!==undefined) {
      assert(typeof delta==="string" && delta.trim())
      candidateRoot=join(work,"proposed")
      cpSync(current,candidateRoot,{recursive:true})
      if(original===null)linkStyles(candidateRoot,work)
      writeFileSync(join(candidateRoot,"entaxis.ui.css"),(original??"")+delta)
      proposed=snapshot(candidateRoot)
    }
    const proof=await observe(current,work,{colorScheme,candidateRoot,deadline})
    const interactions=await runStateful({colorScheme,candidateRoot,deadline})
    if(interactions) {
      // The finite view accepts a checked stylesheet. Parameterized publication settings
      // have no mapping to the app model and therefore cannot be approved here.
      assert(!params,"No parameter projection for the interactive model")
      proof.stateful=interactions
      if(!interactions.passed)proof.passed=false
    }
    return {...proof,build,proposed,cleanBuildMs}
  } finally {rmSync(work,{recursive:true,force:true})}
}

// The client chooses an action on its workspace. It cannot supply a path or a command.
const runId=()=>randomBytes(16).toString("hex")
const jobKey=/^[a-f0-9]{32}$/
const revisionKey=/^[a-f0-9]{64}$/
function workspaceRevision() {
  const inputs=manifest(".",true)
  assert(inputs.some(([name])=>name.endsWith(".spec")))
  const config=inputs.some(([file])=>file==="entaxis.ui.json")?JSON.parse(read("entaxis.ui.json")):null
  let fixture=null
  if(config?.stateful?.owner) {
    try { fixture=digest(readFileSync(trustedFixture("."))) }
    catch { fixture="unavailable" }
  }
  return digest(JSON.stringify([digest(source),digest(jobSource),inputs,fixture]))
}

// One private, immutable claim per predecessor serializes competing requests.
// A worker may exit at any point after the claim. Its receipt remains replayable.
function jobStore() {
  const home=process.env.XDG_STATE_HOME || join(homedir(),".local","state")
  assert(home.startsWith("/"))
  const dir=join(home,"entaxis-ui","studio",digest(realpathSync(".")))
  mkdirSync(dir,{recursive:true,mode:0o700})
  const mode=statSync(dir)
  assert(realpathSync(dir)===dir && mode.uid===process.getuid() && !(mode.mode&0o077))
  const claim=id=>join(dir,(id || "first")+".next")
  const head=join(dir,"head")
  const receipt=id=>{assert(jobKey.test(id));return join(dir,id+".json")}
  function latest(){
    let id=existsSync(head)?read(head):""
    if(id)assert(jobKey.test(id))
    const seen=new Set()
    while(existsSync(claim(id))) {
      assert(!seen.has(id))
      seen.add(id)
      id=read(claim(id))
      assert(jobKey.test(id))
    }
    if(!id)return null
    const row=JSON.parse(read(receipt(id)))
    assert(row.report.id===id && revisionKey.test(row.report.revision))
    return row
  }
  function save(report,pid=0,build="") {
    const temp=join(dir,runId()+".tmp")
    json(temp,{pid,report,build})
    renameSync(temp,receipt(report.id))
  }
  function begin(after,report) {
    const temp=join(dir,runId()+".tmp")
    save(report,process.pid)
    write(temp,report.id)
    try {linkSync(temp,claim(after))}
    catch(e) {
      rmSync(temp)
      rmSync(receipt(report.id))
      if(e.code==="EEXIST")return false
      throw e
    }
    renameSync(temp,head)
    return true
  }
  return {latest,begin,save}
}

function notice(status,revision="",id="",detail="") {
  return {format:"entaxis-ui/studio/1",status,revision,id,checked:0,failed:0,unsupported:0,
    pending:0,kpis:[],failures:[],detail}
}

function jobResult(report,proof,job) {
  const rows=proof.samples
  const counts=proof.totals?.exploration
  const checked=counts?.checked ?? rows.reduce((a,r)=>a+r.checked,0)
  const failed=counts?.failed ?? rows.reduce((a,r)=>a+r.failed,0)
  const failures=proof.failures?.map(({file,line,component,reason})=>
    file.endsWith(".spec")?{file,line,component,reason}:{file:"",line:0,component,reason}) ?? rows.flatMap(r=>[
    ...r.steps.filter(s=>s.violations).map(s=>({component:"Control "+s.site,reason:s.kind})),
    ...r.findings.map(f=>({component:"Component "+f.owner,reason:f.measure}))
  ].map(f=>({...f,file:"",line:0,reason:f.reason+" at "+r.width+"px"})))
  const peak=key=>rows.length && rows.every(r=>Number.isFinite(r[key]))
    ? Math.ceil(Math.max(...rows.map(r=>r[key]))) : null
  const {summary}=job({evidence:{passed:proof.passed,checked,failed,findings:failures.length,
    pending:proof.pending ?? (counts?counts.planned-checked:proof.coverage?.pending??0),unsupported:counts?.unsupported ?? 0,
    scroll:peak("scrollPx"),body:peak("bodyPx"),load:peak("loadMs"),clean_build:proof.cleanBuildMs??null,states:proof.states??null,
    refused:proof.refused??null,submitted:proof.target==="served"?proof.keyboard:null,accepted:proof.accepted??null,
    walks:rows.flatMap(r=>(r.walks??[]).map(({passed,steps,reach})=>({passed,steps,reach})))}})
  assert(summary)
  return {...report,...summary,failures}
}

async function localJob(action,input,worker) {
  const submit=action==="run" || action==="replay"
  assert(submit || action==="inspect" || action==="status")
  assert(input && typeof input==="object" && !Array.isArray(input))
  assert.deepEqual(Object.keys(input).sort(),action==="replay"?["id","revision"]:submit?["revision"]:[])
  if(submit)assert(typeof input.revision==="string" && revisionKey.test(input.revision))
  if(action==="replay")assert(typeof input.id==="string" && jobKey.test(input.id))
  const store=jobStore(),revision=workspaceRevision()
  const previous=store.latest()
  const last=previous?.report ?? notice("idle",revision)
  let alive=false
  if(previous?.pid>1) {
    try {process.kill(previous.pid,0);alive=true}
    catch(err){if(err.code!=="ESRCH")throw err}
  }
  const current=revision===last.revision
  const matches=(!submit || input.revision===revision) && (action!=="replay" || input.id===last.id)
  const simulate=await scenarioRunner("entaxis-ui-jobs/LocalJob",jobs,jobSource)
  const job=params=>simulate("request",params)
  const {start,status}=job({action,previous:last.status,current,alive,matches})
  if(!start) {
    if(status==="idle")return notice(status,revision)
    if(status==="stale")return notice(status,revision,last.id,"Inspect the changed project before running again.")
    if(status==="interrupted")return notice(status,revision,last.id,"The observer stopped. Replay to retry.")
    if(status==="unavailable")return notice(status,revision,"","No result available for replay.")
    return {...last,status,detail:submit && alive?"Run already active.":last.detail}
  }
  if(!worker) {
    const child=fork(fileURLToPath(import.meta.url),["studio-worker"],{detached:true,execArgv:[],stdio:["ignore","ignore","ignore","ipc"]})
    return new Promise((resolve,reject)=>{
      child.once("error",reject)
      child.once("exit",()=>reject(Error("Worker stopped before acknowledging the request")))
      child.once("message",result=>{child.disconnect();child.unref();resolve(result)})
      child.send({action,input,after:last.id})
    })
  }
  if(worker.after!==last.id)return last
  const report=notice("queued",revision,runId())
  if(!store.begin(last.id,report))return store.latest().report
  process.send(report)
  store.save({...report,status:"running"},process.pid)
  try {
    const stateful=statefulPlan(process.cwd(),"light")
    const proof=stateful
      ? await runStateful({project:process.cwd(),colorScheme:"light",replay:action==="replay"?previous.build || undefined:undefined})
      : await verify({colorScheme:"light",base:existsSync("entaxis.ui.css")?digest(read("entaxis.ui.css")):null})
    assert(proof && revisionKey.test(proof.build))
    const unchanged=workspaceRevision()===revision &&
      !(action==="replay" && previous.build && previous.build!==proof.build)
    store.save(unchanged?jobResult(report,proof,job):notice("stale",revision,report.id,"Inputs changed during verification."),0,proof.build)
  } catch {
    store.save(notice("failed",revision,report.id,"Verification failed. Check the build and browser installation in Studio."))
  }
}

if(process.argv[1] && existsSync(process.argv[1]) && import.meta.url===pathToFileURL(realpathSync(process.argv[1])).href) {
  const args=process.argv.slice(2)
  if(args[0]==="studio-worker" && process.send) {
    process.once("message",async request=>{
      const result=await localJob(request.action,request.input,request)
      if(result)process.send(result)
    })
  } else if(args[0]==="studio" && args.length===2) {
    try {console.log(JSON.stringify(await localJob(args[1],JSON.parse(readFileSync(0,"utf8")))))}
    catch {console.log(JSON.stringify(notice("unavailable","","","Could not read the Studio workspace or request.")))}
  } else if(args[0]==="verify" && args.length===2) {
    console.log(JSON.stringify(await verify(JSON.parse(args[1]))))
  } else if(args[0]==="proof" && args.length===3) {
    console.log(JSON.stringify((await prove(args[1],args[2])).totals))
  } else {
    assert(args.length===3 || args.length===4,"Usage: static-review.mjs PLAN|auto PUBLIC_DIR NEW_REVIEW_DIR [CANDIDATE.css]")
    const {passed,totals}=await review(...args)
    console.log(JSON.stringify({passed,totals}))
    if(!passed)process.exitCode=1
  }
}
