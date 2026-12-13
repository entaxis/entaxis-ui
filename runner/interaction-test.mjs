// Linux target checks use a synthetic application. All browser traffic terminates here.
import assert from "node:assert/strict"
import {createRequire} from "node:module"
import {readFileSync,writeFileSync} from "node:fs"
import {join} from "node:path"
import {browserPlan,checkEditor,routeJourneys} from "./plan.mjs"
import {exploreEdits,requireComplete,runArrival,runInline,runJourney} from "../targets/web/web-driver.mjs"

const [home,base] = process.argv.slice(2)
const write = (name,data)=>{
  const path=join(base,name)
  writeFileSync(path,JSON.stringify(data))
  return path
}
const profile = JSON.parse(readFileSync(new URL("./edits/profile.json",import.meta.url)))
const {trials,evidence} = checkEditor({home,profile,output:join(base,"editor")})
assert.equal(trials.length,27)
assert.equal(evidence.states,63)
assert.deepEqual(evidence.unreached,[])
assert.equal(evidence.exploration.walks,100)
assert.match(evidence.audit,/0 survived/)
assert.throws(()=>requireComplete({complete:true,models:[{unreached:["example"]}]}),/Unreached/)
assert.throws(()=>requireComplete({complete:true,models:[evidence],receipts:[],planned:1,passed:1,remaining:0}),/Incomplete/)

const routes = routeJourneys({home,file:write("routes.json",{pages:{start:{path:"/"}},
  routes:[{path:"/",page:"start"},{path:"/home",page:"start"}]}),viewports:["1280x720","390x844"]})
assert.deepEqual(routes.map(r=>r.path),["/","/home","/"])
assert.throws(()=>routeJourneys({home,viewports:["1234"]}),/viewport/)

const model = {format:"entaxis:systems-browser-app/1",screens:[{id:"list",elements:[
  {id:"rows",kind:"query",name:"list",input:{}},
  {id:"add",kind:"operation",name:"add",input:{name:{from:"entry",type:"string"},label:{from:"entry",type:"string"}}},
  {id:"other",kind:"operation",name:"other",input:{id:{from:"row-key"}}}
]}]}
const field = change=>({samples:{initial:"old",change,canonical:change}})
const source = {model,bindings:[
  {route:{name:"list",path:"/rows",method:"GET",body:[]}},
  {route:{name:"add",path:"/rows",method:"POST",body:["name","label"]}}
],policies:{add:{partial:false,fields:{name:field("Ink"),label:field("Red")}}},readback:{"list/add":{element:"rows"}}}
const plan = browserPlan(write("private.json",source),home)
assert.equal(plan.sites.length,3)
assert.equal(plan.checks[0].site.steps.length,6)
assert.throws(()=>browserPlan(write("gap.json",{...source,policies:{}}),home),/Incomplete/)

const {chromium} = createRequire(import.meta.url)("playwright")
const origin = "http://127.0.0.1:1234"
const browser = await chromium.launch()
try {
  const page = await browser.newPage({serviceWorkers:"block"})
  page.setDefaultTimeout(2000)
  let rows = [], posts=0, extra=false
  const api="http://127.0.0.1:2345"
  const identity={space:"one",member:"sample"}
  let signed=false,wrong,entries={}
  const reply=()=>({entries,expected:identity})
  await page.route("**/*",route=>{
    const req=route.request()
    const url=new URL(req.url())
    if (url.origin===api) {
      const headers={"Access-Control-Allow-Origin":origin,"Access-Control-Allow-Credentials":"true"}
      if (url.pathname==="/viewer")return route.fulfill({headers,json:wrong==="viewer"?{...identity,member:"other"}:identity})
      if (req.method()==="POST"){
        const {name,label}=req.postDataJSON()
        entries={[wrong==="key"?"other":name]:{title:label}}
      }
      return route.fulfill({headers,json:reply()})
    }
    assert.equal(url.origin,origin)
    if (url.pathname==="/rows") {
      if(req.method()==="POST"){posts++;rows.push(req.postDataJSON())}
      return route.fulfill({json:rows})
    }
    if (url.pathname==="/early") return route.fulfill({json:{}})
    return route.fulfill({contentType:"text/html",body:`
      <main data-screen="list"><span class="bapp-op">
      <input aria-label="Name" name="name"><input name="label">
      <button data-element="add" onclick="save()">Add</button></span>
      <div id="rows" data-element="rows">Empty</div>
      <select aria-label="Tone"><option>Red</option><option>Green</option></select>
      <button id="info" onclick="this.hidden=true">Dismiss</button></main>
      <script>
      async function save(){
        const body=Object.fromEntries(Array.from(document.querySelectorAll("input"),i=>[i.name,i.value]))
        const api=window.service||""
        if(api){
          const viewer=await (await fetch(api+"/viewer")).json()
          body.expected=window.wrong==="body"?{...viewer,space:"two"}:viewer
        }
        await fetch(api+"/rows",{method:"POST",body:JSON.stringify(body)})
        const list=await (await fetch(api+"/rows")).json()
        rows.textContent=api?body.name:list[0].name
      }
      </script>`})
  })
  const open = path=>page.goto(origin+path)
  await runArrival({page,journey:routes[2],open,screen:()=>"start"})
  assert.equal(page.viewportSize().width,390)
  await assert.rejects(runArrival({page,journey:routes[0],open,screen:()=>"away"}),/step 1/)
  const act = (how,role,name,props)=>({verb:"act",how,target:{role,name},...props})
  const expect = (how,role,name,props)=>({verb:"expect",how,target:{role,name,...props}})
  await runJourney({page,steps:[
    act("enter","textbox","Name",{text:"Ink"}), expect("focus","textbox","Name",{value:"Ink"}),
    act("choose","combobox","Tone",{option:"Green"}), expect("shows","combobox","Tone",{value:"Green"}),
    act("press","button","Dismiss"),expect("absent","button","Dismiss")
  ]})
  for (const step of [{verb:"expect",how:"ran"},{verb:"other"},{verb:"wait"}])
    await assert.rejects(runJourney({page,steps:[step]}),/failed/)
  const args = {...plan,...plan.checks[0],origin,page,read:async()=>rows,open:async()=>{
    await open("/")
    if(signed)await page.evaluate(([api,wrong])=>{window.service=api;window.wrong=wrong},[api,wrong])
    if(extra)await page.locator("input").first().evaluate(n=>n.oninput=()=>fetch("/early",{method:"POST"}))
  }}
  assert.equal((await runInline(args)).passed,true)
  assert.equal(posts,1)
  assert.deepEqual(rows,[{name:"Ink",label:"Red"}])
  await assert.rejects(runInline(args),/distinct fixture/)
  rows=[];extra=true
  await assert.rejects(runInline(args),/failed|Unexpected write/)
  assert.equal(posts,1)
  await assert.rejects(runInline({...args,origin:"https://example.org"}),/loopback/)
  extra=false;signed=true
  const secure={...args,base:api,
    session:{read:"viewer",input:{},identity:["space","member"],precondition:"expected",readback:"expected"},
    bindings:[plan.bindings[0],{route:{...plan.bindings[1].route,body:["name","label","expected"]}},
      {route:{name:"viewer",method:"GET",path:"/viewer",body:[]}}],
    readback:{element:"rows",rows:"entries",key:"name",fields:{label:"title"}},
    read:async path=>path==="/viewer"?identity:reply()}
  assert.equal((await runInline(secure)).passed,true)
  for(const failure of ["body","key","viewer"]){
    entries={};wrong=failure
    await assert.rejects(runInline(secure),/step 5 failed/)
  }
  await assert.rejects(runInline({...secure,base:"http://localhost:2345"}),/same-site/)
  const site={path:profile.path,form:true,fields:profile.fields}
  await assert.rejects(exploreEdits({page,origin,plan:{models:[evidence],trials:trials.slice(1),
    contracts:[{site,count:4}]}}),/model states/)
} finally {
  await browser.close()
}
console.log("Catalog routes, control actions, inline submissions and Core editor evidence verified")
