// The host supplies paths and transports Core's output. No generated source or second search engine.
import {spawnSync} from "node:child_process"
import {createHash,randomUUID} from "node:crypto"
import {copyFileSync,existsSync,mkdirSync,mkdtempSync,readFileSync,readdirSync,renameSync,rmSync,writeFileSync} from "node:fs"
import {fileURLToPath} from "node:url"
import {join,relative} from "node:path"
import {tmpdir} from "node:os"
import {isDeepStrictEqual} from "node:util"
import "./assets/observation.js"

const local = path => fileURLToPath(new URL(path,import.meta.url))
const read = file => JSON.parse(readFileSync(file,"utf8"))
const write = (file,data) => writeFileSync(file,JSON.stringify(data)+"\n",{mode:0o600})
const system = "entaxis-ui-edit-model/Editor"

// Only structural keys and observations enter the shared policy. No owner data,
// request bodies or executable expressions may travel in the query argument.
export function reviewPlan(rows,home=process.env.ENTAXIS_HOME,change) {
  const beforeRows=Array.isArray(change?.before)?change.before:null
  const affected=new Set(Array.isArray(change?.affected)?change.affected:[])
  const summarize=list=>{
    const seen=new Set()
    let modeled=0,exercised=0,readback=0,failed=0,pending=0
    for(const r of list) {
      if(!r || typeof r.key!=="string" || !r.key || seen.has(r.key))throw Error("Missing or ambiguous review site")
      seen.add(r.key)
      if(r.modeled)modeled++
      if(r.exercised)exercised++
      if(r.readback)readback++
      if(r.failed)failed++
      if(!r.modeled || !r.exercised || !r.readback)pending++
    }
    return {total:list.length,modeled,exercised,readback,failed,pending,sites:list}
  }
  const current=summarize(rows)
  if(!beforeRows)return current
  const prev=summarize(beforeRows)
  const regressions=current.sites.filter(r=>affected.has(r.key) && r.failed).length
  return {...current,before:prev,regressions}
}

// A query and a command may share a name on different screens. Retain every operation.
export function inlineCoverage(config,verified,home,failures=new Set()) {
  const {sites,checks}=config
  return reviewPlan(sites.filter(site=>site.kind==="operation").map(site=>{
    const key=site.screen+"/"+site.element
    const bound=checks.some(c=>c.site===site)
    const complete=bound && verified.has(key)
    return {key,kind:bound?"inline":"unbound",modeled:bound,exercised:complete,readback:complete,failed:failures.has(key)}
  }),home)
}

export const trialKey=t=>JSON.stringify(t.setup==="autosave" ? [t.path,t.state,t.edge] : [t.path,t.state])

export function verifiedRecord(t) {
  return t.simulation===true && t.readback===true &&
    (t.outcome==="saved" ? t.status>=200 && t.status<300 && t.restored :
      t.outcome==="conflict" ? t.status>=400 && t.status<500 && t.refused &&
        t.retry>=200 && t.retry<300 && t.restored : t.status===null)
}

export function editCoverage(plan,report,home) {
  const pairs=plan.collection?.pairs??[]
  const sites=plan.contracts.map(({site},i)=>{
    const model=plan.models.find(m=>m.path===site.path)
    const pair=pairs.find(p=>p.path===site.path || p.removal===site.path)
    const kind=pair?"collection":site.autosave?"autosave":site.form?"editor":"unbound"
    const trials=plan.trials.filter(t=>t.path===site.path)
    const runs=pair ? report?.collections?.filter(t=>t.path===pair.path) :
      report?.receipts?.filter(t=>t.path===site.path)
    const exercised=!!runs?.length
    const records=report?.recordPaths?.includes(site.path) || plan.records?.some(r=>r.path===site.path) &&
      runs?.some(t=>t.readback===true)
    const expected=new Map(trials.map(t=>[trialKey(t),t.outcome]))
    const failed=exercised && (runs.some(t=>t.passed!==true) || !pair && (
      expected.size!==trials.length || runs.some(t=>{
        const key=trialKey(t)
        return expected.get(key)!==t.outcome || !expected.delete(key) || records && !verifiedRecord(t)
      })))
    const readback=exercised && !failed && (pair ?
      runs.length===(pair.creation?.trials.length??1) && runs.every(t=>t.removal===pair.removal &&
        t.model===plan.collection.evidence?.path && (t.outcome==="blocked" ||
        t.kept && t.witness===plan.collection.witness && t.created>=200 && t.created<300 &&
        t.deleted>=200 && t.deleted<300 && t.restored)) && runs.some(t=>t.restored) :
      runs.length===trials.length && runs.every(t=>t.readback===true))
    return {key:"action-"+i,kind,modeled:!!(model || pair),exercised,readback,failed}
  })
  return reviewPlan(sites,home)
}

function resolveSpecBin(home) {
  if(process.env.SPEC_BIN)return process.env.SPEC_BIN
  if(home && existsSync(join(home,"bin/spec")))return join(home,"bin/spec")
  return "spec"
}

function core(home,roots,packages=[],privateRun) {
  const cmd = resolveSpecBin(home)
  return (...args) => {
    const r = spawnSync(cmd,[...args,...roots],{encoding:"utf8",maxBuffer:64*1024*1024,
      env:{...process.env,...(privateRun?{TMPDIR:privateRun}:{})}})
    if (r.error) throw r.error
    if (r.status !== 0) throw new Error("Spec "+args[0]+" failed\n"+(r.stderr+r.stdout).slice(-1800))
    return r
  }
}

// Compile an application route manifest with the release catalog. Values in the manifest
// travel as data. The query contains only checked viewport dimensions.
export function routeJourneys({file,viewports,home=process.env.ENTAXIS_HOME}) {
  if (!viewports.length || !viewports.every(v=>typeof v==="string" && /^[1-9]\d{1,4}x[1-9]\d{1,4}$/.test(v)))
    throw new Error("Expected viewport dimensions")
  const run = core(home,[join(home,"systems/specs"),local("../studio/web/entaxis-ui-journeys.spec")],["entaxis-ui-journeys"])
  run("check")
  const rows = JSON.parse(run("query","input | select route_journeys(it,"+JSON.stringify(viewports)+")",
    "--in",file,"--lines").stdout)
  if (!rows.length || rows.some(r=>!r.page || !r.path || r.steps.some(s=>s.problem)))
    throw new Error("Missing or invalid routes")
  return rows
}

// A projected assertion is independent of the wire inputs. Keep its meaning unambiguous
// even for controls that send no editable fields.
export function inlineExpectation(site,readback) {
  const record=v=>v && typeof v==="object" && !Array.isArray(v)
  const label=v=>typeof v==="string" && v.trim().length>0
  if (!record(readback) || !label(readback.element) ||
      ("rows" in readback && !label(readback.rows))) throw new Error("Missing inline readback")
  if (!("expect" in readback)) {
    if (!Object.keys(site.expected).length) throw new Error("Missing explicit inline expectation")
    return
  }
  const {expect}=readback
  if ("key" in readback || "fields" in readback || !record(expect) ||
      Object.keys(expect).some(k=>k!=="key" && k!=="fields") ||
      ("key" in expect && !label(expect.key)) || !record(expect.fields) ||
      !Object.keys(expect.fields).length || !Object.keys(expect.fields).every(label))
    throw new Error("Invalid inline expectation")
  return expect
}

// Native Systems 2 implementation of `browser_journeys(model, policies)` matching
// `studio/web/entaxis-ui-journeys.spec` — supports String, Int, Bool, Number, choice, and
// row-scoped (`per_query` + `row`/`row-key`/`pin`) submissions without legacy `spec query`.
function nativeInlineSample(arg, rule) {
  const samples = rule?.samples ?? {}
  const change = samples.change ?? null
  const canonical = samples.canonical ?? null
  const rawT = String(arg?.type ?? "").replace(/\?/g, "").toLowerCase()
  if (arg?.from === "choice") {
    const choices = Array.isArray(arg.values) ? arg.values : []
    return typeof change === "string" && typeof canonical === "string" &&
      choices.every(v => typeof v === "string") && new Set(choices).size === choices.length &&
      choices.includes(change) && canonical === change
  }
  if (rawT === "bool") return typeof change === "boolean" && typeof canonical === "boolean"
  if (rawT === "int") return Number.isSafeInteger(change) && Number.isSafeInteger(canonical)
  if (rawT === "number") return typeof change === "number" && Number.isFinite(change) && typeof canonical === "number" && Number.isFinite(canonical)
  return typeof change === "string" && typeof canonical === "string" && (rawT === "string" || rawT === "")
}

function nativeBrowserJourneys(model, policies = {}) {
  const sites = []
  for (const screen of model.screens ?? []) {
    for (const e of screen.elements ?? []) {
      const name = e.name ?? ""
      const args = e.input ?? {}
      const entries = Object.keys(args).filter(k => args[k]?.from === "entry" || args[k]?.from === "choice")
      const policy = policies?.[name] ?? {}
      const fields = policy.fields ?? {}
      const rowKey = policy.row != null && String(policy.row).trim() !== "" ? String(policy.row) : null
      const usesRow = Boolean(e.per_query) || Object.keys(args).some(k => ["row", "row-key", "pin"].includes(args[k]?.from))
      const unsupportedArg = Object.keys(args).some(k => !["entry", "choice", "literal", "row", "row-key", "pin"].includes(args[k]?.from))
      const complete = fields && typeof fields === "object" && !Array.isArray(fields) &&
        (entries.length > 0 || policy.partial === false) &&
        entries.length === Object.keys(fields).length &&
        entries.every(k => nativeInlineSample(args[k], fields[k]))
      const gap = e.kind !== "operation" ? "No inline submission"
        : (e.per != null || unsupportedArg || (usesRow && rowKey == null)) ? "Needs a bound fixture"
        : (policy.partial === true || !complete) ? "Needs a complete entry policy"
        : ""
      const steps = gap ? [] : [
        { verb: "open", how: "open", target: { screen: screen.id } },
        { verb: "expect", how: "screen", target: { screen: screen.id } },
        ...entries.map(k => {
          const arg = args[k]
          const rawT = String(arg?.type ?? "").replace(/\?/g, "").toLowerCase()
          if (arg.from === "choice") return { verb: "act", how: "choose", target: { role: "combobox", name: k }, value: fields[k].samples.change }
          if (rawT === "bool") return { verb: "act", how: "toggle", target: { role: "checkbox", name: k }, value: fields[k].samples.change }
          return { verb: "act", how: "enter", target: { role: "textbox", name: k }, value: String(fields[k].samples.change) }
        }),
        { verb: "act", how: "press", target: { role: "button", name: e.id } },
        { verb: "expect", how: "ran", target: { operation: name, times: 1 } },
      ]
      sites.push({
        screen: screen.id,
        element: e.id,
        row: rowKey,
        rowValues: policy.rowValues && typeof policy.rowValues === "object" ? policy.rowValues : undefined,
        kind: e.kind,
        component: e.component ?? "",
        operation: name,
        input: args,
        expected: gap ? {} : Object.fromEntries(entries.map(k => [k, fields[k].samples.canonical])),
        steps,
        gap,
      })
    }
  }
  return sites
}

// The owner can emit this one private document with a query over bapp_model and its
// checked HTTP bindings. The public application never receives samples or test inputs.
export function browserPlan(file,_home=process.env.ENTAXIS_HOME) {
  const {model,policies,bindings,readback,session,order} = read(file)
  if (model.format!=="entaxis:systems-browser-app/1" || !bindings?.length || !readback ||
      typeof readback!=="object" || Array.isArray(readback))
    throw new Error("Missing browser model, bindings or readback")
  const ids = Object.keys(readback).sort()
  if (order!==undefined && (!Array.isArray(order) || !order.every(id=>typeof id==="string") ||
      !isDeepStrictEqual([...order].sort(),ids))) throw new Error("Invalid inline submission order")
  const sites = nativeBrowserJourneys(model,policies)
  const checks = (order??ids).map(id=>{
    const candidates = sites.filter(s=>
      s.screen+"/"+s.element===id ||
      (s.row!=null && s.screen+"/"+s.element+"/"+s.row===id)
    )
    if (candidates.length!==1 || candidates[0].gap) throw new Error("Incomplete submission site: "+id)
    const site=candidates[0], result=readback[id]
    inlineExpectation(site,result)
    if (sites.filter(s=>s.kind==="query" && s.screen===site.screen && s.element===result.element).length!==1)
      throw new Error("Missing or ambiguous readback query")
    return {site,readback:result}
  })
  if (!checks.length) throw new Error("No inline readback checks")
  return {sites,bindings,checks,session,base:model.transport?.base}
}

// A metaspec may be set aside by score on a broken world. Always check that world first.
export function scoreProject(file,home=process.env.ENTAXIS_HOME) {
  const run = core(home,[file])
  run("check")
  const result = JSON.parse(run("score","--json").stdout)
  const definitions = new Map(run("query",globalThis.uiMeasureQuery,"--lines").stdout
    .split("\n").filter(Boolean).map(line=>JSON.parse(line)))
  for (const {metaspec,measures} of result.scores)
    for (const m of measures) Object.assign(m,definitions.get(metaspec)?.[m.measure])
  return result
}

// A checked finite model supplies its source explicitly. Only pass framework models or
// public schemas to the review. Owner files and per-field samples stay with their driver.
function checkModel({system,run,output,files,depth,walks,own=false}) {
  const graph = join(output,"graph.json"), suite = join(output,"suite.yaml")
  run("check")
  run("test",...(own?["--system",system]:[]),"--full")
  run("check-model",system,"--no-reduce","--graph",graph)
  const file = read(graph), g = file.graphs[0]
  if (file.format !== "entaxis:systems-mcgraph/1" || !file.ok || file.graphs.length !== 1 ||
      g.bounds.truncated || g.bounds.cut || !g.verdicts.length || !g.verdicts.every(v => v.checked && v.ok))
    throw new Error("Incomplete model graph at "+system)
  const exploration = JSON.parse(run("explore",system,"--depth",depth,"--random",String(walks)).stdout)
  if (!exploration.ok || exploration.truncated || exploration.skipped.length || exploration.errors.length ||
      exploration.states !== g.states.count) throw new Error("Incomplete exploration at "+system)
  const derived = run("derive-suite",system,"--depth",depth,"--max-states",String(g.states.count+1),"--out",suite)
  const diagnostic = derived.stderr.trim()
  const unreached = [...diagnostic.matchAll(/^\s*unreached: (.+)$/gm)].map(m=>m[1])
  const counts = diagnostic.match(/(\d+) scenario\(s\) over \d+ state\(s\), (\d+) target\(s\) unreached/)
  if (!counts || Number(counts[2]) !== unreached.length || /failed again:/.test(diagnostic))
    throw new Error("Incomplete or failed Core derivation at "+system)
  const audit = run("mutants",system,"--derived").stdout.trim()
  const query = (path,expr) => JSON.parse(run("query","input | select "+expr,"--in",path,"--lines").stdout)
  const scenarios = query(suite,"it.scenarios")
  if (scenarios.length !== Number(counts[1])) throw new Error("Missing model cases")
  const {actions,fields,states,edges,bounds} = g
  const commands = actions.map((a,i)=>i).filter(i=>!["(idle)","(deadlock)"].includes(actions[i].do))
  const transitions = edges.filter((a,i)=>i%3===2 && commands.includes(a)).length
  const replay = {system,graph:{actions,states,edges,fields,bounds},files}
  const evidence = {path:system,states:g.states.count,transitions,replay,
    bounds:{depth:Number(depth),maxStates:g.states.count+1,commands:commands.length},
    checks:g.verdicts,exploration,derivation:diagnostic,unreached,audit,
    scenarios}
  return {evidence,query,graph,suite}
}

// Core resolves declarations in the project package. Only functions with checked
// signatures are eligible. No source scanning, preview URLs or runtime page selectors.
export function discoverReview(project,system,home=process.env.ENTAXIS_HOME) {
  if(!system)return
  if(!/^[a-zA-Z][\w-]*\/[a-zA-Z][\w-]*$/.test(system))throw Error("Invalid application system")
  const owner=system.split("/")[0]
  const sdk=["0-spec","1-kit","2-web","3-web/entaxis-ui-publication.spec","targets/web"].map(p=>local("../"+p))
  const catalog=["std/html.spec","pillars/information.spec","pillars/logic.spec"].map(p=>join(home,"systems/specs",p))
  const run=mkdtempSync(join(tmpdir(),"eui-discovery-"))
  const declarations=core(home,[project,...sdk,...catalog],[owner],run)
  const q='functions | where it.package == "'+owner+'" && len(it.params) == 0 | select {name:it.name,result:it.returns}'
  let rows
  try { rows=JSON.parse(declarations("query",q,"--json").stdout) }
  finally { rmSync(run,{recursive:true,force:true}) }
  // A composed app owns the binding of its views. Its policy functions can be
  // imported. Evaluate them in the owner's scope when deriving the inventory.
  if(rows.some(f=>f.name==="surfaces" && f.result==="list<entaxis-ui-surface/Surface>") &&
     rows.some(f=>f.name==="transport"))return {surfaces:true}
  const screens=rows.filter(f=>f.result==="entaxis-ui-compose/BoundView").map(f=>f.name)
  if(screens.length)return {screens}
}

// Bind a checked owner to its existing JSX view. Only public, finite screens are eligible.
// Core owns the graph, witnesses and seeds. No user-provided function body or query is accepted.
export function screenPlan({project,output,system,view,home=process.env.ENTAXIS_HOME}) {
  if(!/^[a-zA-Z][\w-]*\/[a-zA-Z][\w-]*$/.test(system)||!/^[a-zA-Z][\w_]*$/.test(view))
    throw Error("Invalid screen declaration")
  const owner=system.split("/")[0]
  const sdk=["0-spec","1-kit","2-web","2-headless","studio/analysis","targets/web"].map(p=>local("../"+p))
  const catalog=["std/html.spec","pillars/information.spec","pillars/logic.spec"].map(p=>join(home,"systems/specs",p))
  const run=core(home,[project,...sdk,...catalog],[owner],output)
  const {graph,evidence}=checkModel({system,run,output,depth:"12",walks:16,own:true})
  const inspect=core(home,[project,...sdk,...catalog],[owner,"entaxis-ui-screen-headless",
    "entaxis-ui-screen-web","entaxis-ui-screen-tools","entaxis-ui-kit-web","entaxis-ui-styles",
    "entaxis-ui-surface-web"],output)
  const input=join(output,"replay.json")
  const seed=JSON.parse(run("query","system "+system+" | select it.explore.seed","--lines").stdout)??0
  write(input,{graph:read(graph),suite:{scenarios:evidence.scenarios},seed,
    walks:evidence.exploration.walks,depth:evidence.bounds.depth})
  const screen="finite_screen("+view+"(),"+JSON.stringify(system)+")"
  const playback="screen_playback("+screen+",it.graph)"
  const select=expr=>JSON.parse(inspect("query","input | select "+expr,"--in",input,"--lines","--exit-status").stdout)
  const {plan,walk,definitions,html,css,script}=select("{plan:playback_plan("+playback+",it.suite),"+
    "walk:walk_plan("+playback+",it.seed,it.walks,it.depth),"+
    "definitions:jsx_sources(["+JSON.stringify(owner+"/")+" + "+view+"().name]) + screen_definitions("+screen+"),"+
    "html:screen_html("+view+"().name,"+playback+"),"+
    "css:kit_css(kit_theme()).css + document_layout(),script:simulation_module()}")
  if(!plan.paths?.length || !plan.keyboard?.length || !walk.paths?.length ||
      walk.keyboard.length!==walk.paths.length || !html || !script || !css)
    throw Error("No complete screen playback")
  const sources=new Map()
  for(const d of definitions) {
    const file=relative(project,d.file)
    if(/^[\w-]+(?:\/[\w-]+)*\.spec$/.test(file) && Number.isSafeInteger(d.span.line) && d.span.line>0)
      sources.set(d.name,{file,line:d.span.line})
  }
  const reading=(views,baseline,groups)=>{
    write(input,{views,baseline,groups})
    return select("screen_visits("+screen+",it.views,it.baseline,it.groups)")
  }
  return {files:{"index.html":html,"simulation.js":script,"theme.css":css},
    plan:{...plan,walk},sources,reading,seed,evidence}
}

// An operator selects a trusted fixture outside the application. The application
// can name its catalog declaration, never an address, executable or credential.
export function servedPlan({output,home=process.env.ENTAXIS_HOME,owner,fixtureFile}) {
  const name=owner?.split("/")[0]??"entaxis-ui-http-fixtures"
  if(owner!==undefined && (!/^[a-zA-Z][\w-]*\/[a-zA-Z][\w-]*$/.test(owner) || !fixtureFile))
    throw Error("Missing isolated owner")
  // Only the bytes bound to the fixture revision may supply the application.
  // Loading the original path directly would also import untracked sibling parts.
  const source=owner?join(output,"owner.spec"):local("../fixtures/http")
  if(owner)writeFileSync(source,readFileSync(fixtureFile),{flag:"wx",mode:0o600})
  const sources=[local("../3-web/entaxis-ui-http.spec"),local("../targets/web/entaxis-ui-http-web.spec"),
    source,join(home,"systems/specs")]
  const run=core(home,sources,[name],output)
  run("check")
  const data=JSON.parse(run("query","package "+name+" | select studio_fixture()",
    "--lines","--exit-status").stdout)
  const {app,script,fixture,...plan}=data
  if((owner && app!==owner) || !/^[a-zA-Z][\w-]*\/[a-zA-Z][\w-]*$/.test(app))
    throw Error("Owner mismatch")
  const world=["--no-stdlib",...sources.flatMap(p=>["-w",p]),"--closure",name]
  const site=join(output,"site")
  // The catalog owns the page, assets and theme. Replace only the declared session binding.
  const specBin=resolveSpecBin(home)
  const page=spawnSync(specBin,["sim",...sources,"--member","browser-app::AppProgram/write","--param","app="+JSON.stringify(app),"--timeline"],
    {cwd:home?join(home,"systems"):process.cwd(),env:{...process.env,HOME:output,TMPDIR:output}})
  if(page.status!==0)throw Error("Incomplete catalog review application")
  const model=read(join(site,"app.json")),path=join(output,"served.json")
  write(path,{model,...plan})
  const config=browserPlan(path,home)
  if(model.app!==app || model.placement?.split("/")[0]!==name || config.base ||
     typeof fixture?.principal!=="string" || !fixture.principal || !script ||
     fixture.site && !config.checks.some(c=>c.site.screen+"/"+c.site.element===fixture.site))
    throw Error("Invalid disposable review")
  writeFileSync(join(site,"app.js"),script,{mode:0o600})
  const args=["serve",...sources,"--system",model.placement,"--host","127.0.0.1","--port","0",
    "--store","dir:"+join(output,"store"),"--files",site]
  return {config,fixture,args}
}

export function checkInline({project,home=process.env.ENTAXIS_HOME}) {
  const model = "entaxis-ui-inline.spec"
  const file = join(project,model)
  const output = mkdtempSync(join(project,".checking-"))
  try {
    const {evidence} = checkModel({system:"entaxis-ui-inline/Review",run:core(home,[file]),output,
      files:{["./"+model]:readFileSync(file,"utf8")},depth:"6",walks:100})
    return evidence
  } finally { rmSync(output,{recursive:true}) }
}

export function checkEditor({profile,output,walks=100,home=process.env.ENTAXIS_HOME}) {
  if (!profile.fields.length) throw new Error("Unclassified fields at "+profile.path)
  mkdirSync(output,{recursive:true})
  const model = "entaxis-ui-edit-model.spec"
  copyFileSync(local("./edits/"+model),join(output,model))
  write(join(output,"profile.json"),profile)
  const run = core(home,[join(output,model)])
  const files = {["./"+model]:readFileSync(join(output,model),"utf8")}
  const {evidence,query,graph,suite} = checkModel({system,run,output,files,depth:String(profile.fields.length+3),walks})
  files["./profile.json"] = JSON.stringify(query(graph,"replay_profile()"))
  const trials = query(graph,"replay(it.graphs[0])")
  const witnesses = query(suite,"witnesses(it)")
  if (!trials.length) throw new Error("Missing model cases")
  // Match Core's shortest witnesses to the full state graph. Execute shared prefixes only once.
  for (const w of witnesses) {
    const t = trials.find(t => t.setup === w.setup &&
      profile.fields.every((f,i) => t.inputs[f.key] === w.intents[i]))
    if (!t) throw new Error("Unmapped witness "+w.name)
    t.witnesses ??= []
    t.witnesses.push(w.name)
  }
  trials.sort((a,b) => Number(!!b.witnesses)-Number(!!a.witnesses))
  Object.assign(evidence,{path:profile.path,witnesses:witnesses.length,submissions:trials.length})
  write(join(output,"review.json"),evidence)
  return {trials,evidence}
}

// Core derives the positive path through cancel, confirmation and both owner reads.
// One public model covers all selected sites. Application samples stay in the private plan.
export function checkCollection({output,home=process.env.ENTAXIS_HOME,walks=100}) {
  const model = "entaxis-ui-collection-model.spec"
  const file = local("./collections/"+model)
  mkdirSync(output,{recursive:true})
  const {evidence} = checkModel({system:"entaxis-ui-collection-model/Collection",run:core(home,[file]),
    output,files:{["./"+model]:readFileSync(file,"utf8")},depth:"10",walks})
  const witnesses = evidence.scenarios.filter(s=>s.steps.at(-1)?.do==="restore" &&
    s.steps.every(step=>!step.refused))
  if (new Set(witnesses.map(s=>JSON.stringify(s.steps))).size!==1 || evidence.unreached.length)
    throw Error("Missing or ambiguous collection completion witness")
  return {evidence,witness:witnesses[0].name}
}

// Only names and required flags enter Core and the public replay. Examples and
// canonical values belong to the private collection driver.
const creationSystem="entaxis-ui-creation/Draft"
const creationFile="entaxis-ui-creation.spec"
function creationProfile({path,fields}) {
  if (typeof path!=="string" || !path.trim() || !Array.isArray(fields) || !fields.length || fields.length>8 ||
      fields.some(f=>typeof f?.key!=="string" || !f.key.trim() || typeof f.required!=="boolean") ||
      new Set(fields.map(f=>f.key)).size!==fields.length)
    throw Error("Invalid creation profile")
  return {fields:fields.map(({key,required})=>({key,required}))}
}

// Verify the Core projection independently before using it as a write plan or a
// receipt inventory. Every prefix has one predecessor, and every full draft has
// one terminal state. No browser samples are needed to identify a submission.
export function validateCreation(model,trials) {
  const invalid=()=>{throw Error("Incomplete creation model or submissions")}
  const {system,graph,files}=model?.replay??{}
  if (system!==creationSystem || !graph || !Array.isArray(trials) ||
      typeof files?.["./"+creationFile]!=="string" || Object.keys(files).length!==2) invalid()
  let profile
  try { profile=JSON.parse(files["./profile.json"]) } catch { invalid() }
  if (!profile) invalid()
  const {fields}=creationProfile({path:model.path,fields:profile.fields})
  const count=2**fields.length,size=3*count-1
  if (!isDeepStrictEqual(profile,{fields}) || model.submissions!==count || trials.length!==count ||
      model.states!==size || model.transitions!==size-1 || graph.states.count!==size ||
      graph.states.init.length!==1 || graph.fields.length!==2 || graph.edges.length%3 ||
      model.unreached?.length!==0 || graph.bounds?.cut || graph.bounds?.truncated) invalid()
  const column=name=>{
    const c=graph.fields.find(f=>f.name===name)
    if (c?.of.length!==size || !c.of.every(i=>Number.isInteger(i) && i>=0 && i<c.values.length)) invalid()
    return c.of.map(i=>c.values[i])
  }
  const drafts=column("draft"),phases=column("phase"),root=graph.states.init[0]
  if (!Number.isInteger(root) || !drafts.every(d=>Array.isArray(d) && d.length<=fields.length && d.every(p=>typeof p==="boolean")) ||
      drafts[root]?.length!==0 || phases[root]!=="draft") invalid()
  const reached=new Set([root])
  for (let i=0;i<graph.edges.length;i+=3) {
    const [from,to,index]=graph.edges.slice(i,i+3),action=graph.actions[index]
    if (![from,to,index].every(Number.isInteger) || !action || !drafts[from] || !drafts[to]) invalid()
    if (action.do==="(idle)" || action.do==="(deadlock)") {
      if (from!==to) invalid()
      continue
    }
    if (phases[from]!=="draft" || reached.has(to)) invalid()
    if (action.do==="choose") {
      if (phases[to]!=="draft" || !isDeepStrictEqual(drafts[to],[...drafts[from],action.input?.present])) invalid()
    } else if (action.do!=="submit" || phases[to]==="draft" || drafts[from].length!==fields.length ||
        !isDeepStrictEqual(drafts[to],drafts[from])) invalid()
    reached.add(to)
  }
  if (reached.size!==size) invalid()
  const seen=new Set()
  for (const {state,fields:present,outcome} of trials) {
    const draft=drafts[state]
    if (!Number.isInteger(state) || draft?.length!==fields.length || outcome!==phases[state] ||
        outcome!==(fields.some((f,i)=>f.required && !draft[i])?"blocked":"accepted") ||
        !isDeepStrictEqual(present,fields.filter((f,i)=>draft[i]).map(f=>f.key))) invalid()
    seen.add(JSON.stringify(draft))
  }
  if (seen.size!==count) invalid()
  return fields
}

export function validateCreationReceipts(model,runs,gaps) {
  const fields=validateCreation(model,runs)
  const success=status=>Number.isInteger(status) && status>=200 && status<300
  if (!runs.every(r=>r.path===model.path && r.simulation===true && r.passed===true &&
      (r.outcome==="accepted" ? !!r.witness && r.kept===true && r.restored===true && success(r.created) && success(r.deleted) :
        r.unchanged===true && r.focused===true && r.created==null && r.deleted==null && !r.witness && !r.kept && !r.restored)))
    throw Error("Incomplete creation receipts at "+model.path)
  // One deletion site is exercised repeatedly. Only accepted drafts count as saved.
  const pending=runs.filter(r=>r.outcome==="blocked").length
  const missing=gaps.filter(g=>g.path===model.path || g.path===runs[0].removal)
  if (!runs[0].removal || runs.some(r=>r.removal!==runs[0].removal) ||
      missing.length!==1 || missing[0].path!==model.path || missing[0].remaining!==pending)
    throw Error("Inconsistent creation coverage at "+model.path)
  return fields
}

export function checkCreation({profile,output,walks=100,home=process.env.ENTAXIS_HOME}) {
  const data=creationProfile(profile)
  const file=join(output,creationFile)
  mkdirSync(output,{recursive:true})
  copyFileSync(local("./collections/"+creationFile),file)
  write(join(output,"profile.json"),data)
  const files={["./"+creationFile]:readFileSync(file,"utf8"),"./profile.json":JSON.stringify(data)}
  const {evidence,query,graph}=checkModel({system:creationSystem,run:core(home,[file]),
    output,files,depth:String(data.fields.length+2),walks})
  const trials=query(graph,'replay(find(it.graphs[0].fields,|f| f.name=="draft"),find(it.graphs[0].fields,|f| f.name=="phase"))')
  Object.assign(evidence,{path:profile.path,submissions:trials.length})
  validateCreation(evidence,trials)
  return {evidence,trials}
}

// A successful subset still needs a fresh, visible label for independent row
// identification. Do not select an arbitrary replacement for an optional label.
function creationSite(pair,contracts) {
  const sites=contracts.filter(c=>c.site.path===pair.path)
  const site=sites[0]?.site
  if (sites.length!==1 || !site.form || site.unresolved ||
      !site.fields.some(f=>f.key===pair.column && f.kind==="text" && f.required && !f.hidden && !f.bound && !f.conditional))
    throw Error("Creation subsets require a visible required text column at "+pair.path)
  return {path:pair.path,fields:site.fields}
}

// The specification chooses the walk. Retain the exact Core edge for replay even when
// several different changes lead to the same configuration.
function checkAutosave({site,automatic:fields,count},coverage,output,home,walks=100) {
  const {path}=site
  if (!fields?.length) throw Error("Unsupported autosave form at "+path)
  const name="entaxis-ui-autosave.spec",file=join(output,name)
  mkdirSync(output,{recursive:true})
  copyFileSync(local("./autosave/"+name),file)
  write(join(output,"profile.json"),{fields})
  const files={["./"+name]:readFileSync(file,"utf8"),"./profile.json":JSON.stringify({fields})}
  const {evidence,query,graph}=checkModel({system:"entaxis-ui-autosave/Form",run:core(home,[file]),
    output,files,depth:String(fields.length+1),walks})
  const {states,actions,edges,fields:columns}=evidence.replay.graph
  const changed=columns.find(c=>c.name==="changed")
  const next=Array.from({length:count},()=>new Map())
  if (states.count!==count || states.init.length!==1 || evidence.unreached.length ||
      evidence.transitions!==count*fields.length || !changed) throw Error("Incomplete autosave graph at "+path)
  for (let i=0;i<edges.length;i+=3) {
    const action=actions[edges[i+2]]
    if (action.do==="flip") next[edges[i]].set(action.input.field,i/3)
  }
  const expanded=coverage==="transitions"
  const submissions=expanded ? evidence.transitions : count
  let state=states.init[0]
  const trials=query(graph,(expanded?"transition_cycle":"cycle")+"(profile().fields)").map(field=>{
    const edge=next[state].get(field)
    if (edge===undefined) throw Error("Missing autosave transition at "+path)
    state=edges[3*edge+1]
    const row=changed.values[changed.of[state]]
    const inputs=Object.fromEntries(fields.map(k=>[k,row[k]?"change":"keep"]))
    return {path,edge,state,field,setup:"autosave",inputs,outcome:state===states.init[0]?"restored":"saved"}
  })
  if (trials.length!==submissions || new Set(trials.map(t=>t.edge)).size!==submissions ||
      new Set(trials.map(t=>t.state)).size!==count || state!==states.init[0])
    throw Error("Incomplete autosave cycle at "+path)
  Object.assign(evidence,{path,coverage,submissions})
  return {evidence,trials}
}

export function deriveEdits({project,world=[],packageName,output,home=process.env.ENTAXIS_HOME,walks,editCommands,
    collections={},collectionCoverage="full",autosave=[],autosaveCoverage="states"}) {
  if (!/^[a-zA-Z][\w-]*$/.test(packageName)) throw new Error("Expected an application package")
  if (!["states","transitions"].includes(autosaveCoverage)) throw Error("Unknown autosave coverage")
  if (!["full","subsets"].includes(collectionCoverage)) throw Error("Unknown collection coverage")
  const inputs = manifest(project)
  const run = core(home,[project,local("../0-spec"),local("../1-kit"),
    local("../studio/analysis/entaxis-ui-edits.spec"),
    join(home,"systems/specs/std"),join(home,"systems/specs/pillars"),...world],[packageName,"entaxis-ui-edits"])
  run("check")
  const pairs = Object.entries(collections)
  if ((!pairs.length && collectionCoverage==="subsets") ||
      !pairs.flat().every(k=>typeof k==="string" && /^[A-Za-z_][\w.-]*$/.test(k)) ||
      new Set(pairs.flat()).size!==2*pairs.length) throw Error("Invalid collection command pairs")
  const inventory = pairs.length ?
    "interaction_inventory(surfaces(),keys(transport().commands),input_policies(),from_entries("+JSON.stringify(pairs)+"))" :
    "edit_inventory(surfaces(),keys(transport().commands),input_policies())"
  if(editCommands!==undefined && (!Array.isArray(editCommands) ||
      editCommands.some(k=>typeof k!=="string" || !/^[A-Za-z_][\w.-]*$/.test(k))))
    throw Error("Invalid edit commands")
  const selection=editCommands===undefined?inventory:"authorized_edits("+inventory+","+JSON.stringify(editCommands)+")"
  const rows = JSON.parse(run("query","package "+packageName+" | select "+selection,"--json").stdout)
  if(!rows[0])throw Error("Unknown, ambiguous or repeated edit command")
  if (rows.length !== 1 || rows[0].missing.length ||
    (!rows[0].contracts.length && !rows[0].requirements.length))
    throw new Error("Incomplete application edit inventory")
  if (pairs.length && (rows[0].collections.length!==pairs.length || rows[0].collections.some(c=>!c)))
    throw Error("Missing, ambiguous or unsupported collection pair")
  const [{contracts,profiles}] = rows
  if (!Array.isArray(autosave) || autosave.some(k=>typeof k!=="string" || !k))
    throw Error("Invalid autosave selection")
  const automatic=contracts.filter(c=>c.site.form && autosave.includes(c.site.command))
  if (new Set(automatic.map(c=>c.site.command)).size!==autosave.length ||
      automatic.some(c=>!c.site.command || profiles.some(p=>p.path===c.site.path)))
    throw Error("Unknown or ambiguous autosave selection")
  const checked = profiles.map((profile,i) => checkEditor({profile,output:join(output,String(i)),home,walks}))
  for (const [i,c] of automatic.entries())
    checked.push(checkAutosave(c,autosaveCoverage,join(output,"autosave-"+i),home,walks))
  const plan = {inputs,contracts,requirements:rows[0].requirements,records:rows[0].records,
    trials:checked.flatMap(c => c.trials),models:checked.map(c => c.evidence)}
  if (pairs.length) {
    plan.collection = {...checkCollection({output:join(output,"collections"),home,walks}),pairs:rows[0].collections}
    if (collectionCoverage==="subsets") {
      plan.collection.coverage=collectionCoverage
      const paths=new Set([...plan.models,plan.collection.evidence].map(m=>m.path))
      for (const [i,pair] of plan.collection.pairs.entries()) {
        if (paths.has(pair.path)) throw Error("Repeated creation model at "+pair.path)
        paths.add(pair.path)
        pair.creation=checkCreation({profile:creationSite(pair,contracts),output:join(output,"creation-"+i),home,walks})
      }
    }
  }
  mkdirSync(output,{recursive:true})
  plan.coverage=editCoverage(plan,null,home)
  write(join(output,"plan.json"),plan)
  return plan
}

function spacingModel(home,layout) {
  const packages=["evolve","spacing"]
  if(layout)packages.push("observations","layout-search")
  return core(home,packages.map(name=>local("../studio/analysis/entaxis-ui-"+name+".spec")))
}

export function spacingGaps(home=process.env.ENTAXIS_HOME) {
  return JSON.parse(spacingModel(home,false)("query","package entaxis-ui-spacing | select spacing_gaps()","--lines").stdout)
}

// Both kinds of observation feed the same objective. With a held-out set, only
// evaluate the supplied choice. It must not be reselected from those measurements.
function optimizeSpacing(rows,output,home,layout,held) {
  const run = spacingModel(home,layout)
  mkdirSync(output,{recursive:true})
  const raw = join(output,"observations.json"), samples = join(output,"samples.json")
  write(raw,rows)
  const project = (input,fn) => JSON.parse(run("query","input | select "+fn+"(it)","--in",input,"--lines").stdout)
  const measured = project(raw,layout?"layout_samples":"spacing_samples")
  if (!measured.length) throw new Error("Missing or incomplete viewport data")
  write(samples,measured)
  if(held!==undefined) {
    const index=spacingGaps(home).indexOf(held)
    if(index<0)throw Error("Unknown spacing choice")
    const passed=JSON.parse(run("query","input | select spacing_allowed(it,"+index+")","--in",samples,"--lines").stdout)
    return {measured,passed}
  }
  const climb = project(samples,"spacing_climb")
  const search = JSON.parse(run("optimize","entaxis-ui-spacing/Spacing","compact","--all","-p","samples=@"+samples).stdout)
  write(join(output,"search.json"),search)
  return {measured,climb,grid:search.best?.params.gap ?? null}
}

export function optimizeForm(rows,output,home=process.env.ENTAXIS_HOME) {
  return optimizeSpacing(rows,output,home,false)
}

export function optimizeLayout(rows,output,{home=process.env.ENTAXIS_HOME,held}={}) {
  return optimizeSpacing(rows,output,home,true,held)
}

// Keep one independent Core search per declaration. Never use a path from an application
// directly as a filesystem name. The target supplies a reversible measurement operation.
export function observeForms(output,home=process.env.ENTAXIS_HOME) {
  const results=[]
  const observe=async ({site:{path},measure})=>{
    if (!path || results.some(r=>r.path===path)) throw Error("Missing or repeated form path")
    const directory=join(output,createHash("sha256").update(path).digest("hex"))
    results.push({path,...optimizeForm(await measure(),directory,home)})
  }
  return Object.assign(observe,{results})
}

// Reports live in the source store, outside public assets. Omit draft values, transport, responses
// and private data. A changed specification invalidates the displayed result.
function manifest(source) {
  const sources = readdirSync(source,{recursive:true}).filter(p => p==="entaxis.ui.css" || p.endsWith(".spec") && !p.startsWith("build/")).sort()
  const sha = createHash("sha256")
  for (const p of sources) sha.update(p+"\0"+readFileSync(join(source,p),"utf8").trimEnd()+"\0")
  return {sources,hash:sha.digest("hex")}
}

// A field can be changed once from every configuration. Export only declaration
// paths and counts. Keep the denominator independent of the selected walk.
function transitionInventory(plan,edits) {
  const models=plan?.models?.filter(m=>m.replay?.system==="entaxis-ui-autosave/Form")??[]
  if (!models.length && !edits.autosaveCoverage?.length) return
  const summary=models.map(({path,states,transitions,submissions:verified})=>({path,states,transitions,verified}))
  const observed=new Map(edits.models.map(m=>[m.path,m]))
  if (observed.size!==edits.models.length || !isDeepStrictEqual(summary,edits.autosaveCoverage) ||
      edits.receipts.filter(r=>r.setup==="autosave").length!==summary.reduce((n,s)=>n+s.verified,0))
    throw Error("Inconsistent autosave coverage")
  const sites=[],gaps=[],scope=[]
  let total=0,remaining=0
  for (const [i,model] of models.entries()) {
    const {path,states,transitions,verified}=summary[i]
    const {site,count}=plan.contracts.find(c=>c.site.path===path)
    const trials=plan.trials.filter(r=>r.path===path)
    const runs=edits.receipts.filter(r=>r.path===path && r.setup==="autosave")
    const byField=new Map(site.fields.map(f=>[f.key,new Set()]))
    if (!site.autosave || !runs.at(-1)?.reloaded || count!==states || byField.size*states!==transitions ||
        runs.length!==verified || trials.length!==verified || model.coverage==="transitions" && !runs[0].simulation ||
        !isDeepStrictEqual(model,observed.get(path)))
      throw Error("Inconsistent autosave coverage at "+path)
    for (const [index,r] of runs.entries()) {
      const trial=trials[index]
      const seen=byField.get(r.field)
      if (!seen || seen.has(r.state) || !r.passed || !r.refetched || !r.readback || !(r.status>=200 && r.status<300) ||
          r.simulation!==runs[0].simulation || r.edge!==trial.edge || r.field!==trial.field || r.state!==trial.state ||
          r.outcome!==trial.outcome || !isDeepStrictEqual(r.inputs,trial.inputs))
        throw Error("Invalid autosave evidence at "+path)
      seen.add(r.state)
    }
    // Hash only static declaration identity, never the owner's initial or alternative values.
    const read=[site.loads,Object.entries(site.params??{}).sort(([a],[b])=>a<b?-1:a>b?1:0)]
    for (const f of site.fields) {
      sites.push({page:site.page,parent:path,path:f.path,count})
      const pending=count-byField.get(f.key).size
      if (pending) gaps.push({path:f.path,remaining:pending})
      scope.push(JSON.stringify([site.page,path,site.command,read,f.path,f.key,f.kind,f.component,
        f.required,f.integer?.range,count,runs[0].simulation]))
    }
    total+=transitions
    remaining+=transitions-verified
  }
  const inventory=createHash("sha256").update(JSON.stringify(scope.sort())).digest("hex")
  return {inventory,counts:{sites,gaps,total,remaining}}
}

// A browser review may only claim the declared subsets, with the original
// replay evidence and one independently checked outcome per trial.
function checkCreationReview(plan,edits) {
  const pairs=plan?.collection?.pairs??[]
  const models=edits.models??[]
  const expanded=plan?.collection?.coverage==="subsets"
  const drafts=models.filter(m=>m.replay?.system===creationSystem)
  if (!expanded && !drafts.length && !pairs.some(p=>p.creation)) return
  const rows=edits.collections??[]
  const lifecycle=plan?.collection?.evidence
  if (!expanded || !pairs.length || pairs.length!==drafts.length ||
      !Array.isArray(edits.gaps) || edits.remaining!==edits.gaps.reduce((n,g)=>n+g.remaining,0) ||
      edits.collectionPlanned!==rows.length || !lifecycle || !plan.collection.witness ||
      !isDeepStrictEqual(lifecycle,models.find(m=>m.path===lifecycle.path)) ||
      new Set(models.map(m=>m.path)).size!==models.length ||
      new Set(pairs.map(p=>p.path)).size!==pairs.length ||
      rows.length!==drafts.reduce((n,m)=>n+m.submissions,0))
    throw Error("Inconsistent creation coverage")
  for (const pair of pairs) {
    const model=drafts.find(m=>m.path===pair.path)
    if (!model || !isDeepStrictEqual(model,pair.creation?.evidence))
      throw Error("Invalid creation model at "+pair.path)
    const runs=rows.filter(r=>r.path===pair.path)
    const fields=validateCreationReceipts(model,runs,edits.gaps)
    if (!isDeepStrictEqual(fields,creationProfile(creationSite(pair,plan.contracts)).fields) ||
        runs.some(r=>r.removal!==pair.removal || r.model!==lifecycle.path ||
          r.outcome==="accepted" && r.witness!==plan.collection.witness) ||
        !isDeepStrictEqual(runs.map(({state,fields,outcome})=>({state,fields,outcome})),pair.creation.trials))
      throw Error("Invalid creation trials at "+pair.path)
  }
}

// Stage large immutable browser samples as they arrive. A staged tree alone
// is not a review. Only publishReview can commit the checked manifest.
export function stageArrival(project,{name,path,width,page,expected,elapsedMs,observation:o}) {
  const dir = join(project,"build")
    const route = {name,path,width,page,expected,elapsedMs}
    if (!o) return route
    if (o.width!==width || !o.components?.length || !o.height) throw Error("Incomplete observation")
    // Keep individual trees out of the initial page load. Content-address each immutable sample.
    // The local dev server's source store reads these. They never enter published assets.
    const tree = JSON.stringify(o)+"\n"
    const digest = createHash("sha256").update(tree).digest("hex")
    const directory = join(dir,"ui-tree")
    mkdirSync(directory,{recursive:true})
    const dest = join(directory,digest+".json")
    const tmp = join(directory,"."+randomUUID())
    writeFileSync(tmp,tree,{mode:0o600,flag:"wx"})
    renameSync(tmp,dest)
    return {...route,height:o.height,digest,count:o.components.length,loadMs:o.loadMs,
      firstPaintMs:o.firstPaintMs,inspectionMs:o.inspectionMs}
}

export function publishReview({project,source,plan,edits={},budget,spacing,arrivals=[],journeys=[],stagedRoutes=[],coverage,home}) {
  const {sources,hash} = manifest(source)
  if (plan && hash !== plan.inputs.hash || hash !== manifest(project).hash)
    throw new Error("Review inputs have changed")
  const autosaveInventory=transitionInventory(plan,edits)
  checkCreationReview(plan,edits)
  const dir = join(project,"build")
  mkdirSync(dir,{recursive:true})
  const routes = [...stagedRoutes,...arrivals.map(row=>stageArrival(project,row))]
  const scores = budget?.scores.map(({metaspec,measures,score,rating})=>({metaspec,measures,score,rating}))
  const metrics = scores?.flatMap(s=>s.measures
    .filter(m=>m.unit==="files" && m.better==="lower" && typeof m.value === "number")
    .map(m=>({name:m.measure,value:m.value})))
  const sites = (plan?.contracts??[]).map(({site,count}) => ({path:site.path,page:site.page,command:site.command,count,
    fields:site.fields.filter(f=>!f.bound && !f.hidden).map(f=>f.key)}))
  const actions=plan?.coverage?editCoverage(plan,edits,home):coverage
  if(edits.coverage && !isDeepStrictEqual(actions,edits.coverage))
    throw new Error("Action evidence does not match the current receipts")
  const staged = join(dir,".review-"+randomUUID())
  write(staged,{format:"entaxis-ui/review/1",at:new Date().toISOString(),sources,
    hash,routes,metrics,scores,journeys,spacing,sites,...edits,autosaveInventory,
    coverage:actions})
  renameSync(staged,join(dir,"ui-review.json"))
}
