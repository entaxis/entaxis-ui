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

const execute=promisify(execFile)
const home=process.argv[2] ?? process.env.ENTAXIS_HOME
const build=process.argv[3] ?? fileURLToPath(new URL("../build/",import.meta.url))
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
const app=createServer(async(req,res)=>{
  const json=value=>{
    res.setHeader("Content-Type","application/json")
    res.end(JSON.stringify(value))
  }
  if(req.url==="/private-viewer")return json(identity)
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
  const review=(...args)=>execute(process.execPath,[driver,file,url,...args],{env:{...process.env,ENTAXIS_HOME:home}})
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
  console.log(process.argv[3] ? output : "Standalone inline review passed")
} finally {
  app.close()
  rmSync(file)
  if(!process.argv[3])rmSync(work,{recursive:true})
}
