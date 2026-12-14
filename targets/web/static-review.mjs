// Read-only capture of an existing local publication. The browser never has
// network access. Only the optional, private preview keeps document content.
import {strict as assert} from "node:assert"
import {createHash} from "node:crypto"
import {mkdirSync,readFileSync,realpathSync,statSync,writeFileSync} from "node:fs"
import {createRequire} from "node:module"
import {dirname,join,relative,sep} from "node:path"
import {pathToFileURL} from "node:url"
import "../../website/assets/interpreter.js"
import {publishReview,stageArrival} from "../../runner/plan.mjs"
import {runArrival} from "./web-driver.mjs"
import {collect,identity,settled} from "./static-evidence.mjs"

const model="entaxis-ui-static.spec",system="entaxis-ui-static/Review"
const read=path=>readFileSync(path,"utf8")
const source=read(new URL("../../studio/analysis/"+model,import.meta.url))
const digest=value=>createHash("sha256").update(value).digest("hex")
const origin="http://127.0.0.1"
const write=(path,data)=>writeFileSync(path,data,{mode:0o600,flag:"wx"})
const json=(path,data)=>write(path,JSON.stringify(data)+"\n")

// Validate the transport contract before creating any files. No wildcards,
// traversal, network destinations, scripts or user-supplied exception lists.
function planOf(input) {
  function fields(row,allowed) {
    assert(row && typeof row==="object" && !Array.isArray(row) &&
      Object.keys(row).every(k=>allowed.includes(k)),"Unknown review field")
  }
  const text=s=>typeof s==="string" && s.trim()!==""
  fields(input,["pages","viewports","preview"])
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

async function policy() {
  const wasm=readFileSync(new URL("../../website/runtime/entaxis_systems.wasm.gz",import.meta.url))
  assert.equal(digest(wasm),"27c98fdb60b3b899a19125d77476690b566aaf6ae73b06f4aa45e75803d7b2ff","Runtime mismatch")
  const {load,instance,evaluate}=globalThis.entaxisInterpreter()
  await load(wasm.toString("base64"))
  const files={[model]:source},api=instance()
  assert(evaluate({op:"test",system,files},api).ok,"Static policy checks failed")
  return evidence=>{
    const decisions=[]
    for(let i=0;i<evidence.length;i+=1000) {
      const result=evaluate({op:"simulate",system,scenario:"run",params:{evidence:evidence.slice(i,i+1000)}},api)
      assert(result.ok,"Evidence rejected")
      decisions.push(...result.state.dispositions)
    }
    assert.equal(decisions.length,evidence.length)
    return decisions
  }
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
    const row=groups.get(ref(flag))
    if(row?.leaves.has(flag.position))continue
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
    source:g.value===undefined?"activation":"arrival"}))
  const count=kind=>findings.filter(f=>f.disposition===kind).length
  return {...meta,raw:findings.filter(f=>f.source==="arrival").length,activated:findings.filter(f=>f.source==="activation").length,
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

async function capture(browser,route,viewport,root,project,projection,trial,css) {
  const page=await browser.newPage({viewport,offline:true,serviceWorkers:"block",reducedMotion:"reduce"})
  page.setDefaultTimeout(7500)
  const errors=new Set()
  const assets=new Map()
  page.on("pageerror",()=>errors.add("page"))
  page.on("popup",other=>{errors.add("popup");other.close()})
  await page.context().route("**/*",async intercept=>{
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
  try {
    const {name,path,ready="main"}=route
    const journey={...viewport,page:name,steps:[
      {verb:"open",screen:path,at:0},
      {verb:"expect",how:"screen",screen:name,at:1}
    ]}
    let elements
    const result=await runArrival({page,journey,capture:{trace:true,trial},
      open:async dest=>{
        const response=await page.goto(origin+dest)
        assert(response.ok() && page.url()===origin+dest)
        await page.locator(ready).waitFor({state:"visible"})
        if(css) {
          await page.evaluate(key=>{document.body.dataset.entaxisPage=key},path.slice(1))
          await page.addStyleTag({content:css})
        }
        await settled(page)
        elements=await identity(page)
      },screen:()=>page.url()===origin+path?name:null})
    const o=result.observation
    const structure=!route.responsive?.length ? "" : await elements.evaluate(async nodes=>{
      // Reusing a position across widths requires the same element sequence
      // and the same content. No text or application IDs leave the browser.
      const bytes=new TextEncoder().encode(nodes[0].outerHTML)
      const result=await crypto.subtle.digest("SHA-256",bytes)
      return Array.from(new Uint8Array(result)).join(",")
    })
    const proof=await collect(page,elements,route,o)
    const groups=trace(o,proof.active)
    const meta={page:name,path,...viewport,components:o.components.length,
      heightPx:o.components[0].measures.height,scrollPx:o.components[0].measures.scroll}
    const strip=obs=>{delete obs.shown;delete obs.findings}
    strip(o)
    if(o.trial)strip(o.trial)
    assert.equal(errors.size,0,"Page or resource failed")
    if(projection && route.preview!==false)savePreview(assets,project,projection)
    return {meta,proof,groups,structure,observation:o,elapsedMs:result.elapsedMs}
  } finally {await page.close()}
}

// Re-run every activation under the proposed stylesheet. A changed label or
// an unreachable control on a previously closed panel must still fail.
function compare(before,after) {
  const {components:a}=before.observation,{components:b}=after.observation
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

export async function review(file,directory,project,candidate) {
  const plan=planOf(JSON.parse(read(file)))
  const root=realpathSync(directory)
  const judge=await policy()
  const trial=candidate?{name:"Proposed layout",css:read(candidate)}:globalThis.uiTrial
  assert(!candidate || trial.css.trim(),"Missing proposal")
  mkdirSync(project,{mode:0o700})
  write(join(project,model),source)
  const {chromium}=createRequire(import.meta.url)("playwright")
  const browser=await chromium.launch({executablePath:process.env.CHROME || undefined})
  const samples=[],stagedRoutes=[],projection=plan.preview?new Map():undefined
  try {
    for(const route of plan.pages) {
      const captures=[],proposals=[]
      for(const viewport of plan.viewports) {
        const c=await capture(browser,route,viewport,root,project,projection,candidate?null:trial)
        if(candidate) {
          const next=await capture(browser,route,viewport,root,project,projection,null,trial.css)
          next.regressions=compare(c,next)
          c.observation.trial={...trial,...next.observation}
          delete next.observation
          proposals.push(next)
        }
        stagedRoutes.push(stageArrival(project,{...c.meta,name:route.name,expected:route.name,
          elapsedMs:c.elapsedMs,observation:c.observation}))
        delete c.observation
        captures.push(c)
      }
      for (const [i,c] of captures.entries()) {
        const sample=classify(c,captures,judge)
        if(candidate)sample.candidate={...classify(proposals[i],proposals,judge),regressions:proposals[i].regressions}
        samples.push(sample)
      }
    }
  } finally {await browser.close()}
  const totals={pages:plan.pages.length,samples:samples.length}
  for(const key of ["components","raw","activated","inactive","scroll","actionable"])
    totals[key]=samples.reduce((n,row)=>n+row[key],0)
  if(candidate) {
    totals.candidateActionable=samples.reduce((n,r)=>n+r.candidate.actionable,0)
    totals.regressions=samples.reduce((n,r)=>n+r.candidate.regressions.length,0)
  }
  const passed=totals.actionable===0 && (!candidate || !totals.candidateActionable && !totals.regressions)
  const report={format:"entaxis-ui/static-review/1",passed,totals,samples}
  json(join(project,"build/static-review.json"),report)
  publishReview({project,source:project,stagedRoutes,edits:{staticReview:{...totals,
    projection:projection?[...projection.values()]:undefined}}})
  return report
}

if(import.meta.url===pathToFileURL(process.argv[1]).href) {
  const args=process.argv.slice(2)
  assert(args.length===3 || args.length===4,"Usage: static-review.mjs PLAN PUBLIC_DIR NEW_REVIEW_DIR [CANDIDATE.css]")
  const {passed,totals}=await review(...args)
  console.log(JSON.stringify({passed,totals}))
  if(!passed)process.exitCode=1
}
