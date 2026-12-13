// The host supplies paths and transports Core's output. No generated source or second search engine.
import {spawnSync} from "node:child_process"
import {createHash,randomUUID} from "node:crypto"
import {copyFileSync,mkdirSync,readFileSync,readdirSync,renameSync,writeFileSync} from "node:fs"
import {fileURLToPath} from "node:url"
import {join} from "node:path"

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
  return JSON.parse(run("score","--json").stdout)
}

export function checkEditor({profile,output,walks=100,home=process.env.ENTAXIS_HOME}) {
  if (!profile.fields.length) throw new Error("Unclassified fields at "+profile.path)
  mkdirSync(output,{recursive:true})
  const model = "entaxis-ui-edit-model.spec"
  copyFileSync(local("./edits/"+model),join(output,model))
  write(join(output,"profile.json"),profile)
  const run = core(home,[join(output,model)])
  const graph = join(output,"graph.json"), suite = join(output,"suite.yaml")
  const depth = String(profile.fields.length+3)
  run("check")
  run("test","--full")
  run("check-model",system,"--no-reduce","--graph",graph)
  const file = read(graph), g = file.graphs[0]
  if (file.format !== "entaxis:systems-mcgraph/1" || !file.ok || file.graphs.length !== 1 ||
      g.bounds.truncated || g.bounds.cut || !g.verdicts.length || !g.verdicts.every(v => v.checked && v.ok))
    throw new Error("Incomplete editor graph at "+profile.path)
  const exploration = JSON.parse(run("explore",system,"--depth",depth,"--random",String(walks)).stdout)
  if (!exploration.ok || exploration.truncated || exploration.skipped.length || exploration.errors.length ||
      exploration.states !== g.states.count) throw new Error("Incomplete exploration at "+profile.path)
  const derived = run("derive-suite",system,"--depth",depth,"--max-states",String(g.states.count+1),"--out",suite)
  const diagnostic = derived.stderr.trim()
  const unreached = [...diagnostic.matchAll(/^\s*unreached: (.+)$/gm)].map(m=>m[1])
  const counts = diagnostic.match(/(\d+) scenario\(s\) over \d+ state\(s\), (\d+) target\(s\) unreached/)
  if (!counts || Number(counts[2]) !== unreached.length || /failed again:/.test(diagnostic))
    throw new Error("Incomplete or failed Core derivation at "+profile.path)
  const audit = run("mutants",system,"--derived").stdout.trim()
  const query = (path,expr) => JSON.parse(run("query","input | select "+expr,"--in",path,"--lines").stdout)
  const trials = query(graph,"replay(it.graphs[0])")
  const witnesses = query(suite,"witnesses(it)")
  const scenarios = query(suite,"it.scenarios")
  if (scenarios.length !== Number(counts[1]) || !trials.length) throw new Error("Missing model cases")
  // Match Core's shortest witnesses to the full state graph. Execute shared prefixes only once.
  for (const w of witnesses) {
    const t = trials.find(t => t.setup === w.setup &&
      profile.fields.every((f,i) => t.inputs[f.key] === w.intents[i]))
    if (!t) throw new Error("Unmapped witness "+w.name)
    t.witnesses ??= []
    t.witnesses.push(w.name)
  }
  trials.sort((a,b) => Number(!!b.witnesses)-Number(!!a.witnesses))
  const evidence = {path:profile.path,states:g.states.count,transitions:g.edges.length/3,
    checks:g.verdicts,exploration,derivation:diagnostic,unreached,audit,
    scenarios,witnesses:witnesses.length,submissions:trials.length}
  write(join(output,"review.json"),evidence)
  return {trials,evidence}
}

export function deriveEdits({project,world=[],packageName,output,home=process.env.ENTAXIS_HOME,walks}) {
  if (!/^[a-zA-Z][\w-]*$/.test(packageName)) throw new Error("Expected an application package")
  const inputs = manifest(project)
  const run = core(home,[project,local("../spec/entaxis-ui-surface.spec"),
    local("./entaxis-ui-edits.spec"),
    join(home,"systems/specs/std"),join(home,"systems/specs/pillars"),...world],[packageName,"entaxis-ui-edits"])
  run("check")
  const inventory = "edit_inventory(surfaces(),keys(transport().commands),input_policies())"
  const rows = JSON.parse(run("query","package "+packageName+" | select "+inventory,"--json").stdout)
  if (rows.length !== 1 || rows[0].missing.length || !rows[0].profiles.length)
    throw new Error("Incomplete application edit inventory")
  const [{contracts,profiles}] = rows
  const checked = profiles.map((profile,i) => checkEditor({profile,output:join(output,String(i)),home,walks}))
  const plan = {inputs,contracts,trials:checked.flatMap(c => c.trials),models:checked.map(c => c.evidence)}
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

// Reports live in the source store, outside public assets. Omit draft values, transport, responses
// and private data. A changed specification invalidates the displayed result.
function manifest(source) {
  const sources = readdirSync(source,{recursive:true}).filter(p => p.endsWith(".spec") && !p.startsWith("build/")).sort()
  const sha = createHash("sha256")
  for (const p of sources) sha.update(p+"\0"+readFileSync(join(source,p),"utf8").trimEnd()+"\0")
  return {sources,hash:sha.digest("hex")}
}

export function publishReview({project,source,plan,edits,budget,spacing,arrivals=[]}) {
  const {sources,hash} = manifest(source)
  if (hash !== plan.inputs.hash || hash !== manifest(project).hash)
    throw new Error("Review inputs have changed")
  const routes = arrivals.map(({name,path,width,page,expected,elapsedMs})=>({name,path,width,page,expected,elapsedMs}))
  const metrics = budget?.scores.flatMap(s=>s.measures
    .filter(m=>["runtime","total"].includes(m.measure) && typeof m.value === "number")
    .map(m=>({name:m.measure,value:m.value})))
  const sites = plan.contracts.map(({site,count}) => ({path:site.path,page:site.page,command:site.command,count,
    fields:site.fields.filter(f=>!f.bound && !f.hidden).map(f=>f.key)}))
  const dir = join(project,"build")
  mkdirSync(dir,{recursive:true})
  const staged = join(dir,".review-"+randomUUID())
  write(staged,{format:"entaxis-ui/review/1",at:new Date().toISOString(),sources,
    hash,routes,metrics,spacing,sites,...edits})
  renameSync(staged,join(dir,"ui-review.json"))
}
