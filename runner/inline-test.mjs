// End-to-end standalone review using a disposable loopback app and synthetic owner.
import assert from "node:assert/strict"
import {execFile} from "node:child_process"
import {createHash} from "node:crypto"
import {once} from "node:events"
import {existsSync,mkdirSync,mkdtempSync,readFileSync,readdirSync,rmSync,writeFileSync} from "node:fs"
import {createServer} from "node:http"
import {join} from "node:path"
import {fileURLToPath} from "node:url"
import {promisify} from "node:util"
import {reviewPlan} from "./plan.mjs"

const execute=promisify(execFile)
const home=process.argv[2] ?? process.env.ENTAXIS_HOME
const build=process.argv[3] ?? fileURLToPath(new URL("../build/",import.meta.url))
const siteProof={key:"site",kind:"screen",modeled:true,exercised:true,readback:false,failed:false}
for(const bad of [{kind:"typo"},{kind:null},{kind:""},{key:1},{exercised:"yes"},{modeled:null}])
  assert.throws(()=>reviewPlan([{...siteProof,...bad}],home))
assert(reviewPlan([siteProof],home).complete)
mkdirSync(build,{recursive:true})
const work=mkdtempSync(join(build,"inline-"))
const file=join(work,"private.json"), output=join(work,"review")
const model={format:"entaxis:systems-browser-app/1",screens:[{id:"list",elements:[
  {id:"rows",kind:"query",name:"list",input:{}},
  {id:"add",kind:"operation",name:"create",input:{title:{from:"entry",type:"string"}}}
]}]}
const change="PrivateValue"
const identity={member:"PrivateMember"}
writeFileSync(file,JSON.stringify({model,bindings:[
  {route:{name:"list",path:"/private-rows",method:"GET",body:[]}},
  {route:{name:"create",path:"/private-rows",method:"POST",body:["title","expected"]}},
  {route:{name:"viewer",path:"/private-viewer",method:"GET",body:[]}}
],policies:{create:{fields:{title:{samples:{initial:"PrivateInitial",change,canonical:change}}}}},
session:{read:"viewer",input:{},identity:["member"],precondition:"expected",readback:"expected"},
readback:{"list/add":{element:"rows",rows:"items"}}}))

let rows=[],posts=0,reads=0,attempt=false
let scenario
const app=createServer(async(req,res)=>{
  const json=value=>{
    res.setHeader("Content-Type","application/json")
    res.end(JSON.stringify(value))
  }
  if(req.url==="/private-viewer")return json(scenario ? {...identity,read:++scenario.viewers} : identity)
  if(scenario)return serveChain(req,res,json)
  if(req.method==="POST"){
    posts++
    let data=""
    for await(const part of req)data+=part
    const {title}=JSON.parse(data)
    if(title)rows.push({title})
    return json({})
  }
  if(req.url==="/private-rows"){
    reads++
    return json({items:rows,expected:identity})
  }
  res.setHeader("Content-Type","text/html")
  res.end(`<!doctype html><body data-screen="list" data-done="ok">
    <main data-screen="list">
      <span class="bapp-op" data-ui-path="PrivateRow">
        <input name="title" id="PrivateDom">
        <button data-element="add" onclick="save()">PrivateLabel</button>
      </span>
      <div data-element="rows">Empty</div>
    </main>
    <script>
      async function save(){
        const title=document.querySelector("input").value
        const expected=await(await fetch("/private-viewer")).json()
        await fetch("/private-rows",{method:"POST",body:JSON.stringify({title,expected})})
        const data=await(await fetch("/private-rows")).json()
        const row=document.createElement("span")
        row.dataset.element=data.items[0].title
        row.textContent=data.items[0].title
        document.querySelector("[data-element=rows]").replaceChildren(row)
        if(${attempt})onresize=()=>fetch("/extra",{method:"POST",body:"{}"})
      }
    </script>`)
})
app.listen(0,"127.0.0.1")
await once(app,"listening")
try {
  const url="http://127.0.0.1:"+app.address().port+"/private-app"
  const driver=fileURLToPath(new URL("../targets/web/inline-review.mjs",import.meta.url))
  const review=(...args)=>execute(process.execPath,[driver,file,url,...args],
    {env:{...process.env,ENTAXIS_HOME:home,ENTAXIS_INLINE_DIGESTS:scenario?.digests?"1":""}})
  const strict=join(work,"strict"),complete=readFileSync(file,"utf8")
  const partial=JSON.parse(complete)
  partial.model.screens[0].elements.push({id:"next",kind:"operation",name:"create",input:{title:{from:"entry",type:"string"}}})
  writeFileSync(file,JSON.stringify(partial))
  await assert.rejects(execute(process.execPath,[driver,file,url,strict],
    {env:{...process.env,ENTAXIS_HOME:home,ENTAXIS_REQUIRE_COMPLETE:"1"}}),/1 operation sites pending/)
  assert.equal(posts,0)
  assert(!existsSync(strict))
  writeFileSync(file,complete)
  const {stdout}=await review(output)
  assert.deepEqual(stdout.trim().split("\n").map(line=>JSON.parse(line)),[
    {screen:"list",element:"add",passed:true,steps:5},{submissions:1,pending:0}
  ])
  assert.equal(posts,1)
  assert.equal(reads,3)
  const report=JSON.parse(readFileSync(join(output,"build/ui-review.json")))
  assert.equal(report.models[0].scenarios.length,13)
  assert.equal(report.models[0].states,18)
  assert.equal(report.models[0].transitions,17)
  assert.deepEqual(report.sources,["entaxis-ui-inline.spec"])
  assert.deepEqual(report.journeys,[{name:"list/add",passed:true,steps:[
    {verb:"open",how:""},{verb:"expect",how:"screen"},{verb:"act",how:"enter"},
    {verb:"act",how:"press"},{verb:"expect",how:"ran"}
  ]}])
  assert.deepEqual(report.routes.map(r=>[r.width,r.height]),[[390,844],[768,1024],[1280,720]])
  for(const route of report.routes){
    for(const field of ["page","expected"])assert.equal(route[field],"list")
    for(const field of ["name","path"])assert.equal(route[field],"list/add")
    const raw=readFileSync(join(output,"build/ui-tree",route.digest+".json"))
    assert.equal(createHash("sha256").update(raw).digest("hex"),route.digest)
    const tree=JSON.parse(raw)
    assert.equal(tree.width,route.width)
    assert.equal(tree.components.length,route.count)
    assert.ok(tree.components.some(c=>c.tag==="span" && c.measures.visible))
    assert.ok(tree.components.some(c=>c.tag==="button" && c.measures.small))
    assert.ok(tree.trial.components.some(c=>c.tag==="button" && !c.measures.small))
    const keys=t=>t.components.map(c=>[c.key,c.parent])
    assert.deepEqual(keys(tree),keys(tree.trial))
    const seen=new Set([""])
    for(const {key,parent} of tree.components){
      assert.ok(seen.has(parent) && !seen.has(key))
      seen.add(key)
    }
  }
  const files=readdirSync(output,{recursive:true,withFileTypes:true}).filter(f=>f.isFile())
  assert.equal(report.coverage.verified,1)
  assert.equal(report.coverage.pending,0)
  assert.equal(report.coverage.complete,true)
  assert.equal(files.length,5)
  for(const path of files)assert.doesNotMatch(readFileSync(join(path.parentPath,path.name),"utf8"),
    /private|127\.0\.0\.1|https?:|viewer|session|member|title/i)
  const core=(...args)=>execute(join(home,"bin/entaxis-systems"),["-w",output,...args])
  const systems=await core("query","systems | where len(default(it.scenarios, [])) > 0 | select it._key","--json")
  assert.deepEqual(JSON.parse(systems.stdout),["entaxis-ui-inline/Review"])
  await core("test","--full")

  rows=[]
  await assert.rejects(review(output),/EEXIST/)
  assert.equal(posts,1)
  attempt=true
  const denied=join(work,"denied")
  await assert.rejects(review(denied),/Unexpected write/)
  assert.equal(posts,2)
  assert.ok(!existsSync(join(denied,"build/ui-review.json")))
  rows=[]
  assert.equal((await review()).stdout,stdout)
  assert.equal(posts,3)
  await checkChain(review)
  console.log(process.argv[3] ? output : "Standalone inline review passed")
} finally {
  app.close()
  rmSync(file)
  if(!process.argv[3])rmSync(work,{recursive:true})
}

// Each document opens a session. The two forms share a record and use distinct oracles.
async function serveChain(req,res,json) {
  const {fault,items,log}=scenario
  if(req.method==="POST") {
    log.push(req.url)
    if(req.url==="/open")return json({})
    if(req.url==="/submit") {
      let raw=""
      for await(const part of req)raw+=part
      const {mode,note}=JSON.parse(raw)
      items.PrivateKey={mode,note,count:1}
    } else if(req.url==="/accept" && items.PrivateKey)scenario.state="PrivateReady"
    return json({})
  }
  if(req.url==="/summary") {
    scenario.reads++
    const snapshot={items,state:scenario.state,expected:identity}
    if(fault==="unsafe")snapshot.number=Number.MAX_SAFE_INTEGER+1
    if(scenario.digests)snapshot.detail={"2":scenario.reads,"10":[1.125,null,"Private\nÅ",false]}
    if(scenario.reads===3 && fault==="changed")return json({...snapshot,expected:{member:"other"}})
    if(scenario.reads===3 && fault==="missing")return json({...snapshot,items:{PrivateKey:{mode:"PrivateMode"}}})
    return json(snapshot)
  }
  res.setHeader("Content-Type","text/html")
  res.end(`<!doctype html><body data-screen="panel">
    <main data-screen="panel">
      <span class="bapp-op">
        <input name="note">
        <select name="mode"><option>Other</option><option>PrivateMode</option></select>
        <button data-element="submit" onclick="save(true)">Submit</button>
      </span>
      <button data-element="accept" onclick="save(false)">Accept</button>
      <div id="result" data-element="result">Empty</div>
    </main>
    <script>
      fetch("/open",{method:"POST"}).then(r=>{if(r.ok)document.body.dataset.done="ok"})
      async function save(create) {
        const {member}=await(await fetch("/private-viewer")).json()
        const expected={member}
        const data=create?{mode:document.querySelector("select").value,note:document.querySelector("input").value,
          flag:${fault==="body"},expected}:{expected}
        const read=()=>fetch("/summary").then(r=>r.json())
        if(${fault==="early"})await read()
        const sent=await fetch(create?"/submit":"/accept",{method:"POST",body:JSON.stringify(data)})
        if(!sent.ok)return
        if(!${fault==="early"})await read()
        document.querySelector("#result").textContent=create?"PrivateKey":"PrivateReady"
      }
    </script>`)
}

async function checkChain(review) {
  const sample=change=>({samples:{change,canonical:change}})
  const call=(name,input)=>({name,id:name,kind:"operation",input})
  const binding=(name,body)=>({route:{name,path:"/"+name,method:body?"POST":"GET",body:body??[]}})
  const plan={
    model:{format:"entaxis:systems-browser-app/1",screens:[{id:"panel",elements:[
      {id:"result",name:"summary",kind:"query",input:{}},call("accept",{}),
      call("submit",{mode:{from:"choice",values:["Other","PrivateMode"]},
        flag:{from:"literal",value:false},note:{from:"entry",type:"string?"}})
    ]}]},
    bindings:[binding("submit",["note","flag","mode","expected"]),binding("accept",["expected"]),
      binding("summary"),binding("private-viewer"),binding("open",[])],
    policies:{submit:{fields:{note:sample("PrivateNote"),mode:sample("PrivateMode")}},
      accept:{fields:{},partial:false}},
    session:{read:"private-viewer",input:{},identity:["member"],precondition:"expected",readback:"expected"},
    order:["panel/submit","panel/accept"],
    readback:{
      "panel/accept":{element:"result",expect:{fields:{state:"PrivateReady"}}},
      "panel/submit":{element:"result",rows:"items",expect:{key:"PrivateKey",fields:{mode:"PrivateMode",note:"PrivateNote",count:1}}}
    }
  }
  const setup=(fault="",input=plan)=>{
    scenario={items:{},state:"idle",log:[],reads:0,viewers:0,fault}
    writeFileSync(file,JSON.stringify(input))
  }
  for(const order of [[],["panel/submit","panel/submit"],["panel/submit","panel/unknown"]]){
    setup("",{...plan,order})
    await assert.rejects(review(),/Invalid inline submission order/)
    assert.deepEqual(scenario.log,[])
  }
  const malformed=structuredClone(plan)
  malformed.readback["panel/accept"].expect.fields={}
  setup("",malformed)
  await assert.rejects(review(),/Invalid inline expectation/)
  assert.deepEqual(scenario.log,[])
  for(const fault of ["body","early","changed","missing","stale"]){
    setup(fault)
    if(fault==="stale")scenario.items.PrivateKey={mode:"PrivateMode",note:"PrivateNote",count:1}
    await assert.rejects(review(),e=>/step 5 failed|distinct fixture/.test(e.message) &&
      !/PrivateNote|PrivateMode|PrivateMember/.test(e.message))
    assert.deepEqual(scenario.log,fault==="stale"?["/open"]:["/open","/submit"])
  }
  setup()
  const out=join(work,"ordered")
  const {stdout}=await review(out)
  assert.deepEqual(stdout.trim().split("\n").map(line=>JSON.parse(line)),[
    {screen:"panel",element:"submit",passed:true,steps:6},
    {screen:"panel",element:"accept",passed:true,steps:4},{submissions:2,pending:0}
  ])
  assert.deepEqual(scenario.log,["/open","/submit","/open","/accept"])
  assert.equal(scenario.reads,6)
  const report=JSON.parse(readFileSync(join(out,"build/ui-review.json")))
  assert.deepEqual(report.journeys.map(j=>j.name),plan.order)
  assert.equal(report.journeys[0].steps.filter(s=>s.how==="choose").length,1)
  assert.equal(report.routes.length,6)
  for(const path of readdirSync(out,{recursive:true,withFileTypes:true}).filter(f=>f.isFile()))
    assert.doesNotMatch(readFileSync(join(path.parentPath,path.name),"utf8"),/PrivateKey|PrivateNote|PrivateMode|PrivateReady|PrivateMember/)

  // Distinct counters ensure the receipt uses the browser viewer and the right three query answers.
  setup()
  scenario.digests=true
  const local=join(work,"proof")
  const result=await review(local)
  assert.equal(scenario.viewers,4)
  assert.equal(scenario.reads,6)
  assert.doesNotMatch(result.stdout+result.stderr,/Private|member|detail/i)
  const hash=s=>createHash("sha256").update(s).digest("hex")
  const viewer=n=>hash('{"member":"PrivateMember","read":'+n+'}')
  const answer=n=>hash('{"detail":{"10":[1.125,null,"Private\\nÅ",false],"2":'+n+'},'+
    '"expected":{"member":"PrivateMember"},"items":'+(n===1?'{}':
      '{"PrivateKey":{"count":1,"mode":"PrivateMode","note":"PrivateNote"}}')+
    ',"state":"'+(n>4?"PrivateReady":"idle")+'"}')
  const receipts=result.stdout.trim().split("\n").map(line=>JSON.parse(line))
  assert.deepEqual(receipts,[
    {screen:"panel",element:"submit",passed:true,steps:6,
      proof:{viewer:viewer(2),before:answer(1),browser:answer(2),fresh:answer(3)}},
    {screen:"panel",element:"accept",passed:true,steps:4,
      proof:{viewer:viewer(4),before:answer(4),browser:answer(5),fresh:answer(6)}},
    {submissions:2,pending:0}
  ])
  for(const path of readdirSync(local,{recursive:true,withFileTypes:true}).filter(f=>f.isFile())){
    const text=readFileSync(join(path.parentPath,path.name),"utf8")
    assert.doesNotMatch(text,/Private|member|detail|"proof"/i)
    for(const row of receipts.slice(0,2))for(const digest of Object.values(row.proof))
      assert(!text.includes(digest))
  }
  setup("unsafe")
  scenario.digests=true
  await assert.rejects(review(),e=>e.stdout==="" && /Unsupported inline answer value/.test(e.stderr)
    && !/PrivateMember|PrivateNote|9007199254740992/.test(e.stderr))
  assert.deepEqual(scenario.log,["/open"])
}
