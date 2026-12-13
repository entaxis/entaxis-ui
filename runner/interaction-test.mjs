// Linux target checks use a synthetic application. All browser traffic terminates here.
import assert from "node:assert/strict"
import {createRequire} from "node:module"
import {mkdirSync,readFileSync,writeFileSync} from "node:fs"
import {join} from "node:path"
import {browserPlan,checkEditor,deriveEdits,routeJourneys} from "./plan.mjs"
import {exploreEdits,requireComplete,requireSelected,runArrival,runInline,runJourney} from "../targets/web/web-driver.mjs"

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
assert.throws(()=>requireComplete({complete:true,models:[evidence],receipts:[],planned:0,passed:0,remaining:0}),/Incomplete/)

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

// A projection with no partial edits. Its row key, route parameter, view and verbs differ.
async function reviewCollection(browser) {
  const project=join(base,"stock"), output=join(base,"stock-results")
  mkdirSync(project)
  const root="pages/catalog", form=root+"/overlays/new", field=form+"/fields/title"
  const confirm=root+"/overlays/check",list=root+"/sections/stock",opener=root+"/add"
  const action=list+"/row_actions/discard"
  const t=(op,symbol="",keys=[],args=[],value=null)=>({op,symbol,keys,args,value})
  const lit=value=>t("literal","",[],[],value)
  const component=(name,terms)=>({name,terms,root:terms.length-1,bindings:[]})
  const views=[
    component("Start",[lit({"data-ui-path":opener,opens:"new"}),t("control","ActionControl",["action"],[0])]),
    component("Create",[lit("insert"),lit([{"data-ui-path":field,field:"title",label:"Title"}]),
      t("control","Form",["does","fields"],[0,1]),lit(form),t("control","Overlay",["data-ui-path"],[3,2])]),
    component("Rows",[lit({view:"books"}),t("binding","read",[],[0]),lit(list),lit(action),
      lit("discard"),lit({ref:"row.code"}),lit("check"),
      t("record","",["data-ui-path","does","bind","confirmOpens"],[3,4,5,6]),t("list","",[],[7]),
      lit([{field:"title"}]),t("control","Collection",["rowActions","columns"],[8,9]),
      t("control","Section",["data-ui-path","data"],[2,1,10])]),
    component("Confirmation",[lit("Discard"),lit("Keep"),t("control","Confirm",["confirmLabel","cancelLabel"],[0,1]),
      lit(confirm),t("control","Overlay",["data-ui-path"],[3,2])])
  ]
  const compile=()=>{
    const units=[{area:"pages",id:"catalog",name:"Books",main:"Start",views}]
    writeFileSync(join(project,"stock.spec"),`/// Synthetic collection.
package stock;
use entaxis-ui-surface;
/// Published declarations.
fn surfaces() -> List<entaxis-ui-surface::Surface> { ${JSON.stringify(units)} }
/// Command names.
fn transport() -> Any { {commands: {insert: [], discard: []}} }
/// Default text input.
fn input_policies() -> Any { {} }
`)
    return deriveEdits({project,output,home,packageName:"stock",collections:{insert:"discard"}})
  }
  const plan=compile()
  assert.equal(plan.collection.pairs[0].key,"code")
  assert.equal(plan.collection.pairs[0].parameter,"ref")
  assert.equal(plan.collection.evidence.states,9)
  assert.equal(plan.collection.evidence.exploration.walks,100)
  assert.match(plan.collection.evidence.audit,/0 survived/)
  views.push(views[0])
  assert.throws(compile,/ambiguous/)
  views.pop()
  views[1].terms[2].keys.push("tabs")
  views[1].terms[2].args.push(1)
  assert.throws(compile,/unsupported/)

  const page=await browser.newPage({serviceWorkers:"block"})
  page.setDefaultTimeout(1600)
  let fault,items,deletes,posts
  await page.route("**/*",route=>{
    const r=route.request(), url=new URL(r.url())
    assert.equal(url.origin,origin)
    if (r.method()==="POST") {
      assert.equal(url.pathname,"/new")
      posts++
      if (fault!=="lost") items.push({code:"fresh",title:r.postDataJSON().title})
      if (fault==="changed") items[0].title="Unexpected"
      return route.fulfill({status:200,json:{success:true}})
    }
    if (r.method()==="DELETE") {
      deletes++
      assert.equal(url.pathname,"/delete/fresh")
      if (fault!=="retained") items.pop()
      return route.fulfill({status:204})
    }
    const fresh=items.find(r=>r.code==="fresh")
    return route.fulfill({contentType:"text/html",body:`
      <button data-ui-path="${opener}" onclick="editor.showModal()">New</button>
      <dialog id="editor" data-ui-path="${form}">
        <label data-ui-path="${field}">Title<input id="draft"></label>
        <button type="submit" onclick="save()">Submit</button></dialog>
      <table data-ui-path="${list}"><tr><td>Original</td></tr>
        ${fresh?`<tr data-ui-path="${list}/rows/fresh"><td>${fresh.title}</td>
          <td><button data-ui-path="${list}/rows/fresh/row_actions/discard"
            onclick="confirmation.showModal()">Discard</button></td></tr>`:""}
      </table>
      <dialog id="confirmation" data-ui-path="${confirm}">
        <button onclick="keep()">Keep</button><button onclick="removeRow()">Discard</button></dialog>
      <script>
        async function save(){
          await fetch("/new",{method:"POST",body:JSON.stringify({title:draft.value})})
          editor.close()
        }
        async function keep(){
          if (${fault==="stray"}) await fetch("/wrong",{method:"POST"}).catch(()=>{})
          confirmation.close()
        }
        async function removeRow(){
          await fetch("/delete/fresh",{method:"DELETE"})
          confirmation.close()
        }
      </script>`})
  })
  const route=(method,path,params=[])=>[{method,path,params}]
  const transport={commands:{insert:route("POST","/new"),discard:route("DELETE","/delete/{ref}",["ref"])},
    views:{books:route("GET","/list")}}
  const collectionOwner={transport,read:async r=>{
    assert.deepEqual(r,{method:"GET",path:"/list"})
    return items
  },visit:async()=>page.goto(origin),settled:async()=>{},allow:async()=>false}
  const run=async error=>{
    fault=error
    items=[{code:"prior",title:"Original"}]
    posts=deletes=0
    await page.goto(origin)
    return exploreEdits({page,origin,plan,collectionOwner})
  }
  const result=await run()
  requireSelected(result)
  assert.equal(result.remaining,1)
  assert.equal(result.total,3)
  assert.equal(deletes,1)
  assert.equal(posts,1)
  assert.throws(()=>requireComplete(result),/outstanding/)
  assert.throws(()=>requireSelected({...result,expected:["other"]}),/Incomplete/)
  assert.doesNotMatch(JSON.stringify(result),/Sam Sample Jr|\/delete\/fresh|Original/)
  for (const [fault,reason] of [["lost",/distinct owner/],["changed",/unexpected data/],
    ["stray",/Unexpected/],["retained",/not restored/]]) {
    await assert.rejects(run(fault),reason)
    assert.equal(deletes,fault==="retained"?1:0)
    assert.equal(posts,1)
  }
  await page.close()
}

const browser = await chromium.launch()
try {
  await reviewCollection(browser)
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
