// The host supplies paths and transports Core's output. No generated source or second search engine.
import {spawnSync} from "node:child_process"
import {createHash,randomUUID} from "node:crypto"
import {copyFileSync,mkdirSync,mkdtempSync,readFileSync,readdirSync,renameSync,rmSync,writeFileSync} from "node:fs"
import {fileURLToPath} from "node:url"
import {join} from "node:path"
import {isDeepStrictEqual} from "node:util"
import "./assets/observation.js"

const local = path => fileURLToPath(new URL(path,import.meta.url))
const read = file => JSON.parse(readFileSync(file,"utf8"))
const write = (file,data) => writeFileSync(file,JSON.stringify(data)+"\n",{mode:0o600})
const system = "entaxis-ui-edit-model/Editor"

function core(home,roots,packages=[]) {
  const cmd = join(home,"bin/entaxis-systems")
  const world = [...roots.flatMap(p => ["-w",p]), ...packages.flatMap(p => ["--closure",p])]
  return (...args) => {
    const r = spawnSync(cmd,[...world,...args],{encoding:"utf8",maxBuffer:64*1024*1024})
    if (r.error) throw r.error
    if (r.status !== 0) throw new Error("Core "+args[0]+" failed\n"+(r.stderr+r.stdout).slice(-1800))
    return r
  }
}

// Compile an application route manifest with the release catalog. Values in the manifest
// travel as data. The query contains only checked viewport dimensions.
export function routeJourneys({file,viewports,home=process.env.ENTAXIS_HOME}) {
  if (!viewports.length || !viewports.every(v=>typeof v==="string" && /^[1-9]\d{1,4}x[1-9]\d{1,4}$/.test(v)))
    throw new Error("Expected viewport dimensions")
  const run = core(home,[join(home,"systems/specs"),local("./entaxis-ui-journeys.spec")],["entaxis-ui-journeys"])
  run("check")
  const rows = JSON.parse(run("query","input | select route_journeys(it,"+JSON.stringify(viewports)+")",
    "--in",file,"--lines").stdout)
  if (!rows.length || rows.some(r=>!r.page || !r.path || r.steps.some(s=>s.problem)))
    throw new Error("Missing or invalid routes")
  return rows
}

// The owner can emit this one private document with a query over bapp_model and its
// checked HTTP bindings. The public application never receives samples or test inputs.
export function browserPlan(file,home=process.env.ENTAXIS_HOME) {
  const run = core(home,[join(home,"systems/specs"),local("./entaxis-ui-journeys.spec")],["entaxis-ui-journeys"])
  run("check")
  const {model,bindings,readback,session} = read(file)
  if (model.format!=="entaxis:systems-browser-app/1" || !bindings?.length || !readback)
    throw new Error("Missing browser model, bindings or readback")
  const sites = JSON.parse(run("query","input | select browser_journeys(it.model,it.policies)",
    "--in",file,"--lines").stdout)
  const checks = Object.entries(readback).map(([id,result])=>{
    const candidates = sites.filter(s=>s.screen+"/"+s.element===id)
    if (candidates.length!==1 || candidates[0].gap) throw new Error("Incomplete submission site "+id)
    return {site:candidates[0],readback:result}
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
function checkModel({system,run,output,files,depth,walks}) {
  const graph = join(output,"graph.json"), suite = join(output,"suite.yaml")
  run("check")
  run("test","--full")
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

export function deriveEdits({project,world=[],packageName,output,home=process.env.ENTAXIS_HOME,walks,
    collections={},autosave=[],autosaveCoverage="states"}) {
  if (!/^[a-zA-Z][\w-]*$/.test(packageName)) throw new Error("Expected an application package")
  if (!["states","transitions"].includes(autosaveCoverage)) throw Error("Unknown autosave coverage")
  const inputs = manifest(project)
  const run = core(home,[project,local("../spec"),
    local("./entaxis-ui-edits.spec"),
    join(home,"systems/specs/std"),join(home,"systems/specs/pillars"),...world],[packageName,"entaxis-ui-edits"])
  run("check")
  const pairs = Object.entries(collections)
  if (!pairs.flat().every(k=>typeof k==="string" && /^[A-Za-z_][\w.-]*$/.test(k)) ||
      new Set(pairs.flat()).size!==2*pairs.length) throw Error("Invalid collection command pairs")
  const inventory = pairs.length ?
    "interaction_inventory(surfaces(),keys(transport().commands),input_policies(),from_entries("+JSON.stringify(pairs)+"))" :
    "edit_inventory(surfaces(),keys(transport().commands),input_policies())"
  const rows = JSON.parse(run("query","package "+packageName+" | select "+inventory,"--json").stdout)
  if (rows.length !== 1 || rows[0].missing.length ||
    (!rows[0].profiles.length && !pairs.length && !autosave.length && !rows[0].requirements.length))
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
  if (pairs.length) plan.collection = {...checkCollection({output:join(output,"collections"),home,walks}),
    pairs:rows[0].collections}
  mkdirSync(output,{recursive:true})
  write(join(output,"plan.json"),plan)
  return plan
}

/// Compare the complete Core sweep with a strict neighbor climb on the same observations.
export function optimizeForm(rows,output,home=process.env.ENTAXIS_HOME) {
  const run = core(home,[local("./entaxis-ui-evolve.spec"),local("./entaxis-ui-spacing.spec")])
  mkdirSync(output,{recursive:true})
  const raw = join(output,"observations.json"), samples = join(output,"samples.json")
  write(raw,rows)
  const project = (input,fn) => JSON.parse(run("query","input | select "+fn+"(it)","--in",input,"--lines").stdout)
  const measured = project(raw,"spacing_samples")
  if (!measured.length) throw new Error("Missing or incomplete viewport data")
  write(samples,measured)
  const climb = project(samples,"spacing_climb")
  const search = JSON.parse(run("optimize","entaxis-ui-spacing/Spacing","compact","--all","-p","samples=@"+samples).stdout)
  write(join(output,"search.json"),search)
  return {measured,climb,grid:search.best?.params.gap ?? null}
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

export function publishReview({project,source,plan,edits={},budget,spacing,arrivals=[],journeys=[]}) {
  const {sources,hash} = manifest(source)
  if (plan && hash !== plan.inputs.hash || hash !== manifest(project).hash)
    throw new Error("Review inputs have changed")
  const autosaveInventory=transitionInventory(plan,edits)
  const dir = join(project,"build")
  mkdirSync(dir,{recursive:true})
  const routes = arrivals.map(({name,path,width,page,expected,elapsedMs,observation:o})=>{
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
  })
  const scores = budget?.scores.map(({metaspec,measures,score,rating})=>({metaspec,measures,score,rating}))
  const metrics = scores?.flatMap(s=>s.measures
    .filter(m=>m.unit==="files" && m.better==="lower" && typeof m.value === "number")
    .map(m=>({name:m.measure,value:m.value})))
  const sites = (plan?.contracts??[]).map(({site,count}) => ({path:site.path,page:site.page,command:site.command,count,
    fields:site.fields.filter(f=>!f.bound && !f.hidden).map(f=>f.key)}))
  const staged = join(dir,".review-"+randomUUID())
  write(staged,{format:"entaxis-ui/review/1",at:new Date().toISOString(),sources,
    hash,routes,metrics,scores,journeys,spacing,sites,...edits,autosaveInventory})
  renameSync(staged,join(dir,"ui-review.json"))
}
