// Linux target checks use a synthetic application. All browser traffic terminates here.
import assert from "node:assert/strict"
import {createHash} from "node:crypto"
import {createRequire} from "node:module"
import {mkdirSync,readFileSync,writeFileSync} from "node:fs"
import {join} from "node:path"
import {execFileSync} from "node:child_process"
import {browserPlan,checkEditor,deriveEdits,editCoverage,observeForms,publishReview,routeJourneys} from "./plan.mjs"
import {exploreEdits,jobBound,requireComplete,requireSelected,runArrival,runInline,runJourney,verifyRequiredForms} from "../targets/web/web-driver.mjs"

const [home,base] = process.argv.slice(2)
// No action has a clock of its own. Each wait ends on the page's own event: a dialog that
// opens or closes, a form that is ready again, a write the guard refused. The one bound of
// this job is where the browser starts, at the end of the file.
const openPage=async(browser,options)=>{
  const page=await browser.newPage(options)
  page.setDefaultTimeout(0)
  return page
}
process.env.ENTAXIS_HOME=home
const write = (name,data)=>{
  const path=join(base,name)
  writeFileSync(path,JSON.stringify(data))
  return path
}
// Exercise the same derived routes through a real secondary menu. No
// additional operation or journey is declared for that presentation.
const [controls]=JSON.parse(execFileSync(join(home,"bin/entaxis-systems"),[
  "--no-stdlib","-w","0-spec/entaxis-ui-surface.spec","-w","targets/web/entaxis-ui-surface-web.spec",
  "query","package entaxis-ui-surface-web | select controls_module()","--json"
]))
const rowMenus=`<script type="module">${controls}
  for (const group of document.querySelectorAll("[data-example-actions]")) {
    bindRowActions(group)
  }
</script>`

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

// Compile a second form from one owner declaration. Check the actual emitted
// module, including typed zero and false, without a renderer or a network.
async function reviewFields(browser) {
  const policy={partial:true,fields:{title:{duplicate:"Title taken",max:24,message:"Required"},
    code:{duplicate:"Code taken",max:24,message:"Invalid"},caption:{max:48,message:"Too long"}}}
  const patches=[{title:"A"},{caption:"A"},{title:"A",code:"B"},{title:" ",code:"B"},{code:null}]
  const request = write("form.json",{
    policy,patches,
    form:{does:"insert",fields:[{field:"title"},{field:"shelf",as:"choice"}]},
    inputs:{insert:["title","shelf"]}
  })
  const {js,fields,feedback}=JSON.parse(execFileSync(join(home,"bin/entaxis-systems"),[
    "-w","0-spec/entaxis-ui-surface.spec","-w","targets/web/entaxis-ui-surface-web.spec",
    "query","input | select {js:input_module(),fields:form_with_requirements(it.form,it.inputs).fields,"+
      "feedback:map(it.patches,|p| duplicate_feedback(it.policy,p))}",
    "--in",request,"--lines"
  ]))
  const page=await openPage(browser,{offline:true,serviceWorkers:"block"})
  await page.setContent('<form><input id="title"><select id="shelf" aria-describedby="hint"></select>'+
    '<small id="hint">Shelf code</small><small id="note"></small><button>Save</button></form>')
  await page.addScriptTag({type:"module",content:js+"\nwindow.bindings={bindChoice,bindRequirement,inputLabels,normalizedInput,duplicateFeedback}"})
  await page.waitForFunction(()=>window.bindings)
  assert.deepEqual(feedback,[{field:"title",message:"Title taken"},null,{field:"",message:""},
    {field:"code",message:"Code taken"},null])
  assert.deepEqual(await page.evaluate(({policy,patches})=>patches.map(p=>window.bindings.duplicateFeedback(policy,p)),
    {policy,patches}),feedback)
  assert.deepEqual(await page.evaluate(()=>{
    const {inputLabels,normalizedInput}=window.bindings
    const labels={limit:2,max:2,required:true}
    return ["hi, ,🌿","hey","a,b,c",""].map(text=>normalizedInput(labels,inputLabels(text)))
      .concat([normalizedInput(labels,"a"),normalizedInput({max:2},["a"])])
  }),[["hi","🌿"],null,null,null,null,null])
  const mount=(rows,current="stale")=>page.evaluate(({fields,rows,current})=>{
    const {bindChoice,bindRequirement}=window.bindings
    const select=document.querySelector("select")
    window.choice=current
    const optionsReady=bindChoice(select,rows,{
      required:fields[1].required,read:()=>window.choice,change:value=>window.choice=value
    })
    bindRequirement(select,fields[1],{optionsReady,note:document.getElementById("note")})
    return {optionsReady,count:select.options.length,invalid:!select.validity.valid,value:select.value}
  },{fields,rows,current})
  await page.evaluate(field=>window.bindings.bindRequirement(document.querySelector("input"),field),fields[0])
  const empty={optionsReady:false,count:1,invalid:true,value:""}
  const book={id:"b1",label:"One"}
  await assert.rejects(mount([{value:book.id,label:book}]),/Expected a scalar display field/)
  await assert.rejects(mount([{value:book.id,label:"Book "+book}]),/Expected a scalar display field/)
  await assert.rejects(page.evaluate(book=>{
    const input=document.createElement("select")
    window.bindings.bindChoice(input,[],{required:false,read:()=>book})
  },book),/Expected a scalar display field/)
  await mount([{value:book.id,label:book.label}],book.id)
  assert.equal(await page.locator("select option:checked").textContent(),"One")
  assert.equal(await page.locator("select").inputValue(),book.id)
  await assert.rejects(mount([{value:book.id,label:book}]),/Expected a scalar display field/)
  assert(await page.locator("select").evaluate(input=>!input.options.length && input.onchange===null))
  const optional=current=>page.evaluate(current=>{
    const input=document.createElement("select")
    input.multiple=true
    let changed
    window.bindings.bindChoice(input,[{value:"added"}],{
      required:false,read:()=>current,change:next=>changed=next
    })
    input.options[0].selected=true
    input.dispatchEvent(new Event("change"))
    return changed
  },current)
  assert.deepEqual(await optional(""),["added"])
  assert.deepEqual(await optional([0,false]),["added",0,false])
  await assert.rejects(optional([0,"0"]),/Ambiguous choice key/)
  await assert.rejects(page.evaluate(()=>{
    window.bindings.bindChoice(document.createElement("select"),[{value:0}],{read:()=>"0"})
  }),/Ambiguous choice key/)
  assert.deepEqual(await mount([]),empty)
  assert.deepEqual(await mount([{value:false,disabled:true},{value:" "},{value:null}]),empty)
  assert.deepEqual(await mount([{value:1},{value:"1"}]),empty)
  const title=page.locator("input"),select=page.locator("select")
  await title.fill("  ")
  await page.locator("button").click()
  assert(await title.evaluate(n=>n===document.activeElement && !n.validity.valid))
  await title.fill("Book")
  await page.locator("button").click()
  assert(await select.evaluate(n=>n===document.activeElement && n.willValidate))
  assert.equal(await select.getAttribute("aria-describedby"),"hint note")
  assert.match(await page.locator("#note").textContent(),/No options/)
  for (const prior of ["0","false",[0],{id:0}]) {
    assert.deepEqual(await mount([{value:0},{value:false}],prior),{optionsReady:true,count:3,invalid:true,value:""})
  }
  assert.equal(await select.getAttribute("aria-describedby"),"hint")
  assert.equal(await select.getAttribute("aria-invalid"),null)
  assert.equal(await page.locator("#note").textContent(),"")
  assert.deepEqual(await mount([{value:0},{value:false}],false),{optionsReady:true,count:3,invalid:false,value:"false"})
  for(const value of [false,0]) {
    await select.selectOption(String(value))
    assert.equal(await page.evaluate(()=>window.choice),value)
    assert(await page.locator("form").evaluate(f=>f.checkValidity()))
  }
  await page.close()
  return js
}

// Compare the target with the portable rule on the same JSON evidence. A create is scoped
// by the shelf. An edit takes its item id from the original command, never the answer.
async function reviewRecords(browser) {
  const store={rows:"books",detail:"book",key:"id",parent:"shelf",parameter:"bookId",
    create:"add",edit:"revise",remove:"remove",normalize:{title:"trim",tags:"labels"}}
  const path="/shelves/{shelf}/books"
  const post={method:"POST",path,params:["shelf"]}
  const edit={method:"PATCH",path:path+"/{bookId}",params:["shelf","bookId"]}
  const get={method:"GET",path:path+"/{item}",params:["shelf","item"]}
  const resource=(reads=[get],writes=[post])=>({stores:[store],commands:{add:writes,revise:[edit]},views:{book:reads}})
  const invalid=[
    {...resource(),stores:[{...store,normalize:{shelf:"trim"}}]},
    ...[{writable:[]},{writable:["title","title"]},{writable:["shelf","tags","title"]},
      {writable:["title"]},{collections:{shelf:{ordered:false}}},
      {parent:"id",collections:{parts:{ordered:false,replace:true}}},
      {collections:{parts:{ordered:true,generated:"__proto__"}}},
      {collections:{title:{ordered:true}}},{collections:{tags:{ordered:false,generated:"key"}}}]
      .map(change=>({...resource(),stores:[{...store,...change}]})),
    resource([]),resource([get,get]),resource([get],[post,post]),
    ...[{method:"POST"},{open:true},{path:"/other/{item}"},{params:["item"]},
      {params:["shelf","constructor"]}].map(change=>resource([{...get,...change}])),
    resource([get],[{...post,params:[]}]),resource([get],[{...post,pick:"pass"}])
  ]
  const input={shelf:"a",title:"New",visible:false,rank:0,tags:["a","b"],extra:{count:2,note:null}}
  const {shelf,...fields}=input
  const row={...fields,id:0,version:2},partial={shelf,bookId:0,title:"New"}
  const cases=[
    [true,"add",input,{id:0},[row]],
    [false,"add",input,{id:0},[]],
    [false,"add",input,{id:0},[row,row]],
    [false,"add",input,{id:0},[0]],
    [false,"add",input,{id:0,success:false},[row]],
    [false,"add",input,{id:0},[{...row,shelf:"b"}]],
    [false,"add",input,{},[row]],
    [false,"add",{...input,shelf:""},{id:0},[row]],
    ...[{id:"0"},{title:"Old"},{rank:1},{visible:true},{tags:["b","a"]},{extra:{count:2}}]
      .map(change=>[false,"add",input,{id:0},[{...row,...change}]]),
    [true,"revise",partial,null,[{...row,rank:11}]],
    [false,"revise",partial,{id:2},[{...row,id:2}]],
    [false,"revise",{...partial,bookId:1.5},null,[{...row,id:1.5}]],
    [false,"revise",{...partial,note:null},null,[row]]
  ]
  const draft={...input,title:" New ",tags:[" a ","b","a","","b"]}
  const replacement={...store,writable:["title","parts","tags"],normalize:{tags:"lowercaseLabels"},
    collections:{parts:{generated:"key",ordered:false,replace:true},tags:{ordered:false}}}
  const a={qty:1,meta:{label:"a",extra:null}},b={qty:2}
  const old={id:0,shelf,title:"Old",parts:[{key:"one",...a},{key:"two",...b}],tags:["new","a"]}
  const fresh={...old,parts:[{key:0,...b},{key:"b",qty:1,meta:{extra:null,label:"a"}}]}
  const change={...old,...partial,tags:["New","A","NEW",""],readOnly:"metadata"}
  const expected={...partial,tags:["new","a"],parts:[a,b]}
  const stored={...fresh,title:"New",tags:["a","new"]}
  const replacements=[
    // input, baseline, current detail, final detail, preflight reads, submit, confirmed
    [change,old,fresh,stored,1,true,true],
    [change,old,{...fresh,title:"Concurrent"},stored,1,false,false],
    [change,{...old,title:undefined},fresh,stored,0,false,false],
    [change,old,{...fresh,parts:[]},stored,1,false,false],
    [change,{...old,id:1},fresh,stored,0,false,false],
    [change,{...old,shelf:"other"},fresh,stored,0,false,false],
    [change,{...old,shelf:undefined},fresh,stored,0,false,false],
    [change,{...old,parts:null},fresh,stored,0,false,false],
    [partial,old,fresh,stored,0,false,false],
    [{...change,parts:[{key:1}]},old,fresh,stored,0,false,false],
    [{...change,parts:[]},old,fresh,{...stored,parts:[]},1,true,true],
    ...[[],[a,b],[{key:"1",...a},{key:"1",...b}],[{key:1,...a},{key:2,...a}],
      [{key:1,...a},{key:2,qty:3}],[{key:1,qty:1,meta:{label:"a"}},{key:2,...b}]]
      .map(parts=>[change,old,fresh,{...stored,parts},1,true,false])
  ]
  const fixture=write("confirmation.json",{resources:[resource(),...invalid],cases,draft,replacement,replacements})
  const query=expr=>JSON.parse(execFileSync(join(home,"bin/entaxis-systems"),[
    "-w","0-spec/entaxis-ui-surface.spec","-w","targets/web/entaxis-ui-surface-web.spec",
    "query","input | select "+expr,"--in",fixture,"--lines"
  ]))
  const {js,plans}=query(`{js:confirmation_module()+input_module(),
      plans:map(it.resources,|r| record_confirmations(r.stores,r.commands,r.views))}`)
  assert.equal(plans[0].valid,true)
  assert.deepEqual(Object.keys(plans[0].bindings).sort(),["add","revise"])
  assert.deepEqual(query("record_input(record_checks(it.resources[0].stores).bindings.add,it.draft)"),input)
  for(const plan of plans.slice(1))assert.deepEqual(plan,{valid:false,bindings:{}})
  const binding=query("record_confirmations([it.replacement],it.resources[0].commands,it.resources[0].views).bindings.revise")
  const rule="record_checks([it.replacement]).bindings.revise"
  const request="record_input("+rule+",c[0])"
  const portable=query(`map(it.replacements, |c| map(
    [record_precondition(${rule},${request},c[1])],
    |g| [g.needsRead,g.valid && (!g.needsRead || record_matches(${rule},g.input,null,[c[2]])),
      record_matches(${rule},${request},null,[c[3]])])[0])`)
    .map(([read,send,confirmed])=>[Number(read),send,send && confirmed])
  assert.deepEqual(portable,replacements.map(row=>row.slice(4)))
  assert.deepEqual(query("record_input(record_checks([it.replacement]).bindings.revise,it.replacements[0][0])"),expected)
  assert.deepEqual(query(`map(it.cases, |c| record_matches(
    record_checks(it.resources[0].stores).bindings[c[1]], c[2], c[3], c[4]))`),cases.map(c=>c[0]))
  const page=await openPage(browser,{offline:true,serviceWorkers:"block",viewport:{width:320,height:568}})
  await page.setContent('<button>Save</button><div style="height:600px"></div><p></p>')
  await page.addScriptTag({type:"module",content:js+"\nwindow.bindings={recordInput,prepareRecord,confirmRecord,reportFormMessage}"})
  await page.waitForFunction(()=>window.bindings)
  const checked=await page.evaluate(async({binding,replacements})=>{
    const {recordInput,prepareRecord,confirmRecord}=window.bindings,results=[]
    for (const [draft,baseline,prior,saved] of replacements) {
      let reads=0,detail=prior
      const owner={current:()=>true,read:async()=>{reads++;return {rows:[detail]}}}
      const request=await prepareRecord(binding,draft,baseline,owner)
      detail=saved
      results.push([reads,!!request,!!request && await confirmRecord(binding,request,null,owner)])
    }
    return {results,projected:recordInput(binding,replacements[0][0])}
  },{binding,replacements})
  assert.deepEqual(checked,{results:portable,projected:expected})
  assert.deepEqual(await page.evaluate(({binding,draft})=>window.bindings.recordInput(binding,draft),
    {binding:plans[0].bindings.add,draft}),input)
  const {verdicts,queries,blocked}=await page.evaluate(async({cases,rules})=>{
    const {confirmRecord}=window.bindings
    const verdicts=[],queries=[],blocked=[]
    for(const [,op,input,answer,rows] of cases) {
      const read=async q=>{queries.push(q);return {rows}}
      verdicts.push(await confirmRecord(rules[op],input,answer,{read,current:()=>true}))
    }
    const [,,input,answer,rows]=cases[0]
    for(const fault of ["denied","stale","missing","partial","unsafe","refused","offline"]) {
      let reads=0,active=fault!=="denied"
      const read=async()=>{
        reads++
        if(fault==="missing")throw Error("Read refused")
        if(fault==="stale")active=false
        if(fault==="refused")return {rows,success:false}
        if(fault==="offline")return {rows,status:503}
        return {rows,total:fault==="partial"?2:1}
      }
      const result=await confirmRecord(rules.add,input,fault==="unsafe"?{id:".."}:answer,{read,current:()=>active})
      blocked.push([result,reads])
    }
    return {verdicts,queries,blocked}
  },{cases,rules:plans[0].bindings})
  assert.deepEqual(verdicts,cases.map(c=>c[0]))
  assert(queries.length>=2)
  for(const q of queries)assert.deepEqual(q,{view:"book",params:{shelf:"a",item:0},refresh:true})
  assert.deepEqual(blocked,[[false,0],[false,1],[false,1],[false,1],[false,0],[false,1],[false,1]])
  await page.locator("button").focus()
  await page.evaluate(()=>window.bindings.reportFormMessage(document.querySelector("p"),"Save unconfirmed",true))
  assert(await page.getByRole("alert").evaluate(n=>n.getBoundingClientRect().bottom<=innerHeight &&
    document.activeElement.tagName==="BUTTON"))
  await page.close()
}

// A form without an edit model. Refusing only a completely blank submission
// must not certify the other controls.
async function reviewOmissions(browser) {
  const page=await openPage(browser,{serviceWorkers:"block"})
  const fields=["title","number"]
  const requirements=[{page:"list",path:"new",opener:"open",fields,reason:""}]
  // The host reports the page settled while the dialog still holds aria-busy. The driver then
  // waits on the page's own busy flag, which the loading fixture never clears. Only that one
  // wait, armed here, has a bound, and any bound ends it the same way; no step before it has one.
  const requiredOwner={visit:()=>page.goto(origin),settled:async()=>{
    if (fault==="loading" && await page.locator('dialog[open][aria-busy="true"]').count()) page.setDefaultTimeout(1)
  }}
  const site={path:"new",fields:fields.map(key=>({key}))}
  const plan={contracts:[{site,count:4}],models:[],trials:[],requirements}
  const report={}
  const run=()=>exploreEdits({page,origin,report,plan,requiredOwner})
  let fault,writes=0
  await page.route("**/*",route=>{
    if (route.request().method()!=="GET") {writes++;return route.abort()}
    return route.fulfill({contentType:"text/html",body:`
      <button data-ui-path="open" onclick="editor.showModal()">Add</button>
      <dialog data-ui-path="new" id="editor" aria-busy="${fault==="loading"}"><form novalidate>
        <input required data-ui-path="title">
        <input type="number" required data-ui-path="number" style="opacity:${fault==="hidden"?0:1}">
        <button type="submit">Save</button>
      </form></dialog>
      <script>
        document.forms[0].onsubmit=event=>{
          event.preventDefault()
          const fields=event.target.elements
          if (!fields[0].reportValidity()) return
          if (!${fault==="unchecked"} && !fields[1].reportValidity()) return
          fetch("/unexpected",{method:"POST"}).catch(()=>{})
        }
      </script>`})
  })
  await run()
  assert.deepEqual(report.requirements[0].checked,fields)
  assert.equal(report.remaining,4)
  fault="unchecked"
  await assert.rejects(run,/Unexpected|Missing invalid focus/)
  assert.equal(writes,0)
  assert.throws(()=>requireSelected(report),/Unreached|Incomplete/)
  fault="hidden"
  await assert.rejects(run,/Missing required/)
  assert.deepEqual(report.requirements,[])
  // The host can report a settled page while the dialog is replacing its controls.
  fault="loading"
  await assert.rejects(run,{name:"TimeoutError",message:/aria-busy/})
  page.setDefaultTimeout(0)
  assert.deepEqual(report.requirements,[])
  assert.equal(writes,0)
  await page.close()
}

// A GET can be a command. Exercise the guard both directly and inside the
// full runner. Even a handled fetch failure invalidates the apparent refusal.
async function reviewCommandReads(browser) {
  const page=await openPage(browser,{offline:true,serviceWorkers:"block"})
  const requirements=[{page:"list",path:"new",opener:"open",fields:["title"],reason:""}]
  const plan={contracts:[{site:{path:"new",fields:[{key:"title"}]},count:2}],models:[],trials:[],requirements}
  const transport={commands:{archive:[{method:"GET",path:"/shelves/{id}/archive",params:["id"]}]}}
  const owner={transport,visit:()=>page.goto(origin),settled:()=>page.evaluate(()=>window.pending)}
  const report={},visits=[]
  const review=()=>exploreEdits({page,origin,report,plan,requiredOwner:owner})
  const check=()=>verifyRequiredForms({page,origin,owner,requirements})
  let method="GET",path="/shelves/4/active"
  await page.route("**/*",route=>{
    const r=route.request()
    if (r.url()===origin+"/") return route.fulfill({contentType:"text/html",body:`
      <button data-ui-path="open" onclick="editor.showModal()">Add</button>
      <dialog data-ui-path="new" id="editor"><form>
        <input required data-ui-path="title">
        <button type="submit" onclick="window.pending=fetch('${path}',{method:'${method}'}).then(()=>true,()=>false)">Save</button>
      </form></dialog>`})
    visits.push(new URL(r.url()).pathname)
    return route.fulfill({json:{}})
  })
  await review()
  requireSelected(report)
  const refused=/Unexpected command on a read route/
  for (path of ["/shelves/4/archive?test=1","/shelves/4/archive/","/shelves/4/%61rchive"]) {
    await assert.rejects(review,refused)
    assert.throws(()=>requireSelected(report))
  }
  method="HEAD"
  await assert.rejects(check,refused)
  method="GET"
  assert.deepEqual(visits,["/shelves/4/active"])
  path="/shelves/5/history"
  assert.equal((await check())[0].passed,true)
  await assert.rejects(verifyRequiredForms({page,origin,requirements,
    owner:{...owner,visit:()=>page.goto(origin+"/shelves/5/archive")}}),refused)
  assert.deepEqual(visits,["/shelves/4/active",path])
  await page.close()
}

// The page declares a row -> tab -> editor -> child journey. All identifiers in
// the review must be declaration paths, even when the host assigns a row key.
async function reviewOpenings(browser) {
  const project=join(base,"nested"),output=join(base,"nested-results")
  mkdirSync(project)
  const root="pages/catalog",over=root+"/overlays/",list=root+"/sections/books"
  const edit=over+"edit",tab=edit+"/tabs/labels",sub=tab+"/labels",parent=over+"new"
  const form=over+"category",field=form+"/fields/title"
  const path=p=>({"data-ui-path":p})
  const action=(p,opens)=>({...path(p),opens})
  const t=(op,symbol="",keys=[],args=[],value=null)=>({op,symbol,keys,args,value})
  const lit=value=>t("literal","",[],[],value)
  const view=(name,...terms)=>({name,terms,root:terms.length-1,bindings:[]})
  const overlay=(p,symbol,keys,...values)=>view(p.split("/").at(-1),...values.map(lit),
    t("control",symbol,keys,keys.map((_,i)=>i)),lit(p),
    t("control","Overlay",["data-ui-path"],[keys.length+1,keys.length]))
  const row=action(list+"/row_actions/manage","edit")
  const add=action(sub+"/actions/add","new"),choose=action(parent+"/actions/add","category")
  const views=[
    view("Books",lit(list),lit([row]),t("control","Collection",["data-ui-path","rowActions"],[0,1])),
    overlay(edit,"Collection",["data-ui-path","actions"],sub,[add]),
    overlay(parent,"Form",["actions"],[choose]),
    overlay(form,"Form",["fields"],[{...path(field),field:"title",required:true}])
  ]
  const compile=()=>{
    const units=[{area:"pages",id:"catalog",name:"Books",main:"Books",views}]
    writeFileSync(join(project,"nested.spec"),`/// Synthetic navigation.
package nested;
use entaxis-ui-surface;
/// Composed application.
fn surfaces() -> List<entaxis-ui-surface::Surface> { ${JSON.stringify(units)} }
/// No owner commands.
fn transport() -> Any { {commands: {}} }
/// No custom field policies.
fn input_policies() -> Any { {} }
`)
    return deriveEdits({project,output,home,packageName:"nested"})
  }
  const plan=compile(),steps=plan.requirements[0].steps
  assert.deepEqual(steps.map(s=>s.target),[edit,parent,form])
  assert.equal(steps[0].row,true)
  assert.equal(steps[1].tab,tab)
  assert.equal(steps[2].preserve,true)
  const inaccessible=()=>assert.equal(compile().requirements[0].reason,"Needs an opening action")
  choose.does="save"
  inaccessible()
  delete choose.does
  choose.opens="edit"
  inaccessible()
  choose.opens="category"
  views[2].terms[0].value.push(action(parent+"/actions/other","category"))
  inaccessible()
  views[2].terms[0].value.pop()
  const page=await openPage(browser,{serviceWorkers:"block"})
  let fault,visits=0,unexpected=0,subscriptions=0
  await page.context().route("**/*",route=>{
    if(route.request().method()==="POST" && route.request().url()===origin+"/subscribe"){
      subscriptions++
      return route.fulfill({status:204})
    }
    if(route.request().method()!=="GET" || route.request().url()!==origin+"/") {
      unexpected++
      return route.abort()
    }
    const row=(key,onClick,disabled=false)=>`<div data-example-actions><button>Primary</button><span data-ui-path="${list}/rows/${key}/row_actions/manage">
      <button ${disabled?"disabled":""} onclick="${onClick}">private-label</button></span></div>`
    const candidate=row("private-key","editBox.open||editBox.showModal()",fault==="disabled")
    const other=row("other","fetch('/unexpected',{method:'POST'}).catch(()=>{})")
    const second=++visits>1
    const rows=fault==="empty"?"":fault==="duplicate"?candidate+candidate:
      fault==="replaced"&&second?other:fault==="reordered"&&second?other+candidate:candidate
    const unsafe={
      write:"fetch('/save',{method:'POST'}).catch(()=>{});",
      external:"fetch('http://127.0.0.1:1235/other').catch(()=>{});",
      popup:"window.open('/new-page');",
      submit:"document.getElementById('post').submit();"
    }
    return route.fulfill({contentType:"text/html",body:`
      ${rows}${["reordered","replaced","unbound"].includes(fault)?rowMenus:""}
      ${fault==="unbound"?'<script type="module">document.querySelector("[data-ui-trigger]").removeAttribute("aria-controls")</script>':""}
      <form id="post" target="_blank" method="post" action="/other"></form>
      <dialog id="editBox" data-ui-path="${edit}" ${fault==="stale"?"open":""}>
        <button role="tab" aria-controls="panel" onclick="panel.hidden=false;this.setAttribute('aria-selected','true')">Labels</button>
        <section id="panel" hidden data-ui-path="${tab}">${fault==="tab"?"</section>":""}
          <span data-ui-path="${add["data-ui-path"]}"><button onclick="editBox.close();draftBox.showModal()">Add</button></span>
        ${fault==="tab"?"":"</section>"}</dialog>
      <dialog id="draftBox" data-ui-path="${parent}"><form><input></form><form><input id="draft">
        <button type="button" data-ui-path="${choose["data-ui-path"]}"
          onclick="${unsafe[fault]??""}child.showModal()">Category</button></form></dialog>
      <dialog id="child" data-ui-path="${form}" oncancel="${fault==="loss"?"draft.value=''":""}">
        <form><input data-ui-path="${field}" required>
        ${["reordered","replaced"].includes(fault)?'<input data-ui-path="extra" required>':""}
        <button type="submit">Save</button></form></dialog>`})
  })
  const requiredOwner={visit:()=>page.goto(origin),settled:async()=>{}}
  const run=()=>exploreEdits({page,origin,plan,requiredOwner})
  // Dispatch a real request while only the context route is installed. The
  // subscription and a business write must have different outcomes at this point.
  const duringSetup=async path=>{
    await page.goto(origin)
    const install=page.route
    page.route=async(...args)=>{
      await page.evaluate(url=>fetch(url,{method:"POST"}).then(()=>true,()=>false),path)
      return install.apply(page,args)
    }
    try {
      return await verifyRequiredForms({page,origin,requirements:plan.requirements,
        owner:{...requiredOwner,allow:(method,url)=>method==="POST" && url==="/subscribe"}})
    } finally { page.route=install }
  }
  assert((await duringSetup("/subscribe"))[0].passed)
  assert.equal(subscriptions,1)
  await assert.rejects(duringSetup("/save"),/Unexpected/)
  assert.equal(unexpected,0)
  const report=await run()
  const [result]=report.requirements
  assert(result.passed && result.returned && result.draftChecked)
  assert(!JSON.stringify(report).includes("private-key"))
  assert.equal(report.remaining,report.total)
  assert.throws(()=>requireSelected({...report,requirements:[{...result,steps:steps.slice(1)}]}),/Incomplete/)
  for (const key of ["returned","draftChecked"])
    assert.throws(()=>requireSelected({...report,requirements:[{...result,[key]:undefined}]}),/Incomplete/)
  for (fault of ["empty","disabled"]) {
    const pending=await run()
    assert.equal(pending.requirements[0].blockedAt,0)
    assert(!pending.requirements[0].passed && !pending.complete)
    assert.throws(()=>requireComplete(pending),/Incomplete/)
  }
  fault="stale"
  await assert.rejects(run,/already open/)
  for (fault of ["tab","duplicate","unbound"]) {
    await assert.rejects(run,e=>/opening control/.test(e.message) && !/private-(key|label)/.test(e.message))
  }
  const repeat=()=>verifyRequiredForms({page,origin,owner:requiredOwner,
    requirements:[{...plan.requirements[0],fields:[field,"extra"]}]})
  fault="reordered"
  visits=0
  assert.deepEqual((await repeat())[0].checked,[field,"extra"])
  fault="replaced"
  visits=0
  await assert.rejects(repeat,/disappeared/)
  fault="loss"
  await assert.rejects(run,/Parent draft lost/)
  for (fault of ["write","external","popup","submit"]) {
    await assert.rejects(run,/Unexpected/)
    assert.equal(page.context().pages().length,1)
  }
  assert.equal(unexpected,0)
  await page.close()
}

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
    component("Create",[lit("insert"),lit([{"data-ui-path":field,field:"title",label:"Title",required:true}]),
      t("control","Form",["does","fields"],[0,1]),lit(form),t("control","Overlay",["data-ui-path"],[3,2])]),
    component("Rows",[lit({view:"books"}),t("binding","read",[],[0]),lit(list),lit(action),
      lit("discard"),lit({ref:"row.code"}),lit("check"),
      t("record","",["data-ui-path","does","bind","confirmOpens"],[3,4,5,6]),t("list","",[],[7]),
      lit([{field:"title"}]),t("control","Collection",["rowActions","columns"],[8,9]),
      t("control","Section",["data-ui-path","data"],[2,1,10])]),
    component("Confirmation",[lit("Discard"),lit("Keep"),t("control","Confirm",["confirmLabel","cancelLabel"],[0,1]),
      lit(confirm),t("control","Overlay",["data-ui-path"],[3,2])])
  ]
  const compile=collectionCoverage=>{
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
    return deriveEdits({project,output,home,packageName:"stock",collections:{insert:"discard"},collectionCoverage})
  }
  const plan=compile()
  const steps=[{source:root,target:form,action:opener,row:false,conditional:false,tab:"",preserve:false}]
  assert.deepEqual(plan.requirements,[{page:"catalog",path:form,opener,fields:[field],reason:"",steps}])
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
  views[1].terms[2].keys.pop()
  views[1].terms[2].args.pop()
  const controls=views[1].terms[1].value
  controls.push({"data-ui-path":form+"/fields/author",field:"author",label:"Author",required:true},
    {"data-ui-path":form+"/fields/subject",field:"subject",label:"Subject"})
  assert.throws(()=>compile("other"),/coverage/i)
  const subsets=compile("subsets")
  const creation=subsets.collection.pairs[0].creation
  assert.equal(creation.trials.length,8)
  assert.equal(creation.evidence.states,23)
  assert.deepEqual(creation.evidence.unreached,[])
  assert.equal(creation.evidence.exploration.walks,100)
  assert.deepEqual(new Set(creation.trials.filter(t=>t.outcome==="accepted").map(t=>t.fields.join(" "))),
    new Set(["title author","title author subject"]))

  const page=await openPage(browser,{serviceWorkers:"block"})
  let fault,items,deletes,posts,multiple,bodies
  await page.route("**/*",route=>{
    const r=route.request(), url=new URL(r.url())
    assert.equal(url.origin,origin)
    if (r.method()==="POST") {
      assert.equal(url.pathname,"/new")
      posts++
      bodies.push(Object.keys(r.postDataJSON()).sort())
      if (fault!=="lost") items.push({code:"fresh",...r.postDataJSON()})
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
        <form onsubmit="event.preventDefault();save()">
        <label data-ui-path="${field}">Title<input id="draft" ${fault==="missing"?"":"required"}></label>
        ${multiple?`<label data-ui-path="${form}/fields/author">Author<input id="author" required></label>
          <label data-ui-path="${form}/fields/subject">Subject<input id="subject" value="${fault==="seeded"?"Prior":""}"></label>`:""}
        <button type="submit" onclick="if (!draft.value && ${fault==="unsafe"}) save()">Submit</button>
        </form></dialog>
      <table data-ui-path="${list}"><tr><td>Original</td></tr>
        ${fresh?`<tr data-ui-path="${list}/rows/fresh"><td>${fresh.title}</td>
          <td data-example-actions><button>Edit</button><button data-ui-path="${list}/rows/fresh/row_actions/discard"
            onclick="confirmation.showModal()">Discard</button></td></tr>`:""}
      </table>
      ${multiple?rowMenus:""}
      <dialog id="confirmation" data-ui-path="${confirm}">
        <button onclick="keep()">Keep</button><button onclick="removeRow()">Discard</button></dialog>
      <script>
        if (${fault==="altered"}) document.addEventListener("invalid",()=>{subject.value="changed"},true)
        if (${fault==="mutation"}) document.addEventListener("invalid",()=>{window.changed=true},true)
        async function save(){
          const item={title:draft.value}
          if (${multiple}) {
            item.author=author.value
            if (subject.value || ${fault==="extra"}) item.subject=subject.value
          }
          await fetch("/new",{method:"POST",body:JSON.stringify(item)})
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
    if (fault==="mutation" && await page.evaluate(()=>window.changed)) items[0].title="Unexpected"
    return items
  },visit:async()=>page.goto(origin),settled:async()=>{},allow:async()=>false}
  const run=async (error,selected=plan,simulation=selected===subsets)=>{
    fault=error
    multiple=selected!==plan
    bodies=[]
    items=[{code:"prior",title:"Original"}]
    posts=deletes=0
    await page.goto(origin)
    return exploreEdits({page,origin,plan:selected,collectionOwner:{...collectionOwner,simulation},requiredOwner:collectionOwner})
  }
  const result=await run()
  assert.deepEqual(result.requirements,[{path:form,fields:[field],checked:[field],simulation:false,passed:true,steps}])
  assert.throws(()=>requireSelected({...result,requirements:[]}),/Incomplete/)
  requireSelected(result)
  assert.equal(result.remaining,1)
  assert.equal(result.total,3)
  const verified=collections=>editCoverage(plan,{...result,collections},home).verified
  assert.equal(verified(result.collections),2)
  const [submitted]=result.collections
  for (const mismatch of [{removal:"other"},{model:"other"},{witness:"other"},{kept:false}])
    assert.equal(verified([{...submitted,...mismatch}]),0)
  assert.equal(verified([submitted,submitted]),0)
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
  for(const [fault,why] of [["missing",/Missing required/],["unsafe",/Unexpected/]]) {
    await assert.rejects(run(fault),why)
    assert.equal(posts,1,"Only the authorized creation can reach the owner")
  }
  const expanded=await run(null,subsets)
  requireSelected(expanded)
  assert.equal(expanded.collectionPlanned,8)
  assert.equal(expanded.total,9)
  assert.equal(expanded.remaining,6,"Count each saved combination once and deletion once")
  assert.equal(deletes,2)
  assert.deepEqual(bodies.sort(),[["author","title"],["author","subject","title"]].sort())
  const refused=expanded.collections.filter(t=>t.outcome==="blocked")
  assert.equal(refused.length,6)
  assert(refused.every(t=>t.focused && t.unchanged && !t.created && !t.deleted && !t.witness))
  assert.doesNotMatch(JSON.stringify(expanded),/Sam Sample Jr|\/delete\/fresh|Original/)
  const publish=edits=>publishReview({project,source:project,plan:subsets,edits})
  publish(expanded)
  const inflated={...expanded,gaps:[],remaining:0}
  assert.throws(()=>requireSelected(inflated),/coverage/)
  assert.throws(()=>publish(inflated),/coverage/)
  for (const change of [{focused:false},{unchanged:false},{created:201},{fields:["title","author"]}]) {
    const bad=structuredClone(expanded)
    Object.assign(bad.collections.find(t=>t.outcome==="blocked"),change)
    assert.throws(()=>requireSelected(bad))
    assert.throws(()=>publish(bad))
  }
  await assert.rejects(run(null,subsets,false),/disposable simulation/)
  assert.equal(posts,0)
  for(const tamper of [pair=>pair.creation.trials.pop(),pair=>pair.creation.trials.push(pair.creation.trials[0]),
      pair=>{pair.creation.trials.at(-1).state=-1},pair=>{delete pair.creation}]){
    const broken=structuredClone(subsets)
    tamper(broken.collection.pairs[0])
    await assert.rejects(run(null,broken,true))
    assert.deepEqual([posts,deletes],[0,0],"Preflight must check the final trial before any write")
  }
  for (const [failure,why] of [["unsafe",/Unexpected/],["seeded",/populated/],["extra",/Unexpected/],
    ["altered",/draft/],["mutation",/changed owner data/]]) {
    await assert.rejects(run(failure,subsets),why)
    assert.equal(posts,deletes,"No unauthorized submission reached the owner")
  }
  await page.close()
}

// The owner supplies a disposable store. The runner must derive the row, action and
// patches from the published surface, even when the key and route parameter differ.
async function reviewRecordEdits(browser) {
  const actions=join(base,"actions")
  mkdirSync(actions)
  writeFileSync(join(actions,"catalog.spec"),`/// Two actions and no editors.
package inventory-only;
use ui-action-checks, entaxis-ui-surface;
/// Composed book list.
fn surfaces() -> List<entaxis-ui-surface::Surface> { [books_surface()] }
/// One command, used twice.
fn transport() -> Any { {commands: {"library.Remove": []}} }
/// No editable inputs.
fn input_policies() -> Any { {} }
`)
  const pending=deriveEdits({project:actions,output:join(base,"inventory"),home,
    packageName:"inventory-only",world:["fixtures/action-inventory.spec"]})
  assert.equal(pending.coverage.pending,2)
  assert.equal(pending.coverage.modeled,0)
  assert(!pending.coverage.complete)
  const project=join(base,"books"),output=join(base,"books-results")
  mkdirSync(project)
  const root="pages/catalog",list=root+"/sections/books",edit=root+"/overlays/edit"
  const create=root+"/overlays/new",action=list+"/row_actions/edit"
  const route=(method,path,params=[])=>[{method,path,params}]
  const transport={
    stores:[{create:"insert",edit:"update",rows:"books",detail:"book",key:"code",parameter:"ref",parent:"",remove:""}],
    commands:{insert:route("POST","/new"),update:route("PUT","/book/{ref}",["ref"])},
    views:{books:route("GET","/list"),book:route("GET","/book/{ref}",["ref"])}
  }
  const rules={
    title:{required:true,max:32,message:"Enter a title",duplicate:"Title already used",
      samples:{initial:"Atlas",change:"Map",canonical:"Map",invalid:"  ",conflict:"Index"}},
    note:{max:32,limit:3,message:"Short note",samples:{initial:"Old",change:"New, More",canonical:"New, More",invalid:null,conflict:null}}
  }
  const policies={insert:{partial:false,fields:rules},update:{partial:true,fields:rules}}
  const term=(op,symbol="",keys=[],args=[],value=null)=>({op,symbol,keys,args,value})
  const lit=value=>term("literal","",[],[],value)
  const view=(name,...terms)=>({name,terms,root:terms.length-1,bindings:[]})
  const fields=path=>["title","note"].map(field=>({name:field,field,label:field==="title"?"Title":"Note",
    as:field==="title"?"text":"tags",
    "data-ui-path":path+"/fields/"+field,required:path===create && field==="title"}))
  const views=[
    view("Books",lit({view:"books"}),term("binding","read",[],[0]),lit(list),
      lit([{"data-ui-path":action,opens:"edit"}]),lit([{field:"title"}]),
      term("control","Collection",["rowActions","columns"],[3,4]),
      term("control","Section",["data-ui-path","data"],[2,1,5])),
    view("Create",lit("insert"),lit(fields(create)),term("control","Form",["does","fields"],[0,1]),
      lit(create),term("control","Overlay",["data-ui-path"],[3,2])),
    view("Edit",lit("update"),lit({view:"book",params:{ref:"params.ref"}}),
      lit([{name:"ref",field:"ref",binds:"params.ref",visible:"false","data-ui-path":edit+"/fields/ref"},...fields(edit)]),
      term("control","Form",["does","loads","fields"],[0,1,2]),lit(edit),
      term("control","Overlay",["data-ui-path"],[4,3]))
  ]
  const unit={area:"pages",id:"catalog",name:"Books",main:"Books",views}
  writeFileSync(join(project,"books.spec"),`/// Synthetic row editor.
package books;
use entaxis-ui-surface;
/// A collection, standalone creation form and edit drawer.
fn surfaces() -> List<entaxis-ui-surface::Surface> { [${JSON.stringify(unit)}] }
/// Store associations and routes.
fn transport() -> Any { ${JSON.stringify(transport)} }
/// A title is unique across this catalog.
fn input_policies() -> Any { ${JSON.stringify(policies)} }
`)
  const plan=deriveEdits({project,output,home,packageName:"books",editCommands:["update"]})
  assert.throws(()=>deriveEdits({project,output,home,packageName:"books",editCommands:["insert"]}),/edit command/)
  const unselected=deriveEdits({project,output:join(base,"none"),home,packageName:"books",editCommands:[]})
  assert.deepEqual(unselected.contracts,plan.contracts)
  assert.equal(unselected.models.length+unselected.records.length,0)
  assert.deepEqual(plan.models.map(m=>m.path),[edit])
  assert.equal(plan.trials.length,20)
  const page=await openPage(browser,{serviceWorkers:"block"})
  const prior={code:"prior",title:"Original",note:["Other"],stock:3}
  let fault,items,posts,updates,attempts,rogue,duplicates
  const find=path=>items.find(row=>path==="/book/"+row.code)
  const read=async({method,path})=>{
    assert.equal(method,"GET")
    if (path==="/list") return structuredClone(items)
    const item=find(path)
    assert(item)
    return fault==="identity"?{...item,code:prior.code}:item
  }
  const write=async({method,path},body)=>{
    if (method==="POST") {
      assert.equal(path,"/new")
      posts++
      const code=fault==="reuse"?prior.code:"generated-"+posts
      const item={code,stock:0,metadata:{edition:1},...body}
      items.push(item)
      return {...item}
    }
    assert.equal(method,"PUT")
    const item=find(path)
    assert(item && item.code!==prior.code)
    updates++
    return {...Object.assign(item,body)}
  }
  await page.route("**/*",route=>{
    const request=route.request(),url=new URL(request.url()),path=url.pathname
    assert.equal(url.origin,origin)
    if (request.method()!=="GET") {
      if (request.method()!=="PUT" || !find(path)) {
        rogue++
        return route.fulfill({status:403})
      }
      attempts++
      const item=find(path),body=request.postDataJSON()
      if (items.some(r=>r!==item && r.title.toLowerCase()===body.title?.toLowerCase())) {
        duplicates++
        return route.fulfill({status:400,json:{reason:"duplicate"}})
      }
      Object.assign(item,body)
      if (fault==="sibling") item.metadata.edition++
      if (fault==="other") items[1].stock++
      if (fault==="merged" && body.note?.length>1) item.note=[body.note.join(", ")]
      return route.fulfill({json:item})
    }
    if (find(path)) return route.fulfill({json:find(path)})
    return route.fulfill({contentType:"text/html",body:`
      <table data-ui-path="${list}">${items.map(row=>`<tr data-ui-path="${list}/rows/${row.code}">
        <td>${row.title}</td><td data-example-actions><button>Read</button><button data-ui-path="${list}/rows/${row.code}/row_actions/edit"
          onclick="openRow('${row.code}')"><span aria-hidden="true">+</span></button></td></tr>`).join("")}</table>
      ${fault?"":rowMenus}
      <dialog id="editor" data-ui-path="${edit}"><form style="display:grid;row-gap:16px" onsubmit="event.preventDefault();save()">
        <label data-ui-path="${edit}/fields/title">Title<input id="heading"></label>
        ${fault==="private"?'<label>Title<input value="private-marker"></label>':""}
        <label data-ui-path="${edit}/fields/note">Note<input id="note"></label>
        <div role="alert" id="problem"></div><button type="submit">Apply</button>
      </form></dialog>
      <script>
        let row
        async function openRow(code) {
          row=await (await fetch("/book/"+code)).json()
          heading.value=row.title
          note.value=row.note.join(", ")
          problem.textContent=""
          heading.removeAttribute("aria-invalid")
          heading.removeAttribute("aria-errormessage")
          editor.showModal()
        }
        function reject(message) {
          problem.textContent=message
          heading.setAttribute("aria-invalid","true")
          heading.setAttribute("aria-errormessage","problem")
          heading.focus()
        }
        async function save() {
          if (!heading.value.trim()) return reject("Enter a title")
          const patch={}
          if (heading.value!==row.title) patch.title=heading.value
          if (note.value!==row.note.join(", ")) patch.note=note.value?note.value.split(", "):[]
          if (Object.keys(patch).length) {
            if (${fault==="rogue"}) await fetch("/other",{method:"POST"}).catch(()=>{})
            const result=await fetch("/book/"+row.code,{method:"PUT",body:JSON.stringify(patch)})
            if (!result.ok) {
              if (${fault==="feedback"}) {problem.textContent="Rejected"; return}
              return reject("Title already used")
            }
          }
          editor.close()
        }
      </script>`})
  })
  const run=async error=>{
    fault=error
    items=[{...prior}]
    if(fault==="occupied")items[0].title="INDEX"
    posts=updates=attempts=rogue=duplicates=0
    const registry=structuredClone(transport)
    if (fault==="missing") delete registry.commands.insert
    if (fault==="ambiguous") registry.commands.update.push(...route("PUT","/elsewhere/{ref}",["ref"]))
    const visit=async()=>page.goto(origin)
    await visit()
    const review=fault==="dropped"?{...plan,records:[...plan.records,{...plan.records[0],path:"lost"}]}:plan
    return exploreEdits({page,origin,plan:review,observe:fault?undefined:observe,
      recordOwner:{transport:registry,visit,settled:async()=>{},uniqueKey:(_,field,value)=>value.toLowerCase(),
      simulation:fault!=="real",read,write,conflicts:[400],refusal:async r=>(await r.json()).reason==="duplicate"}})
  }
  const observe=observeForms(join(output,"spacing"),home)
  const result=await run()
  requireSelected(result)
  assert.deepEqual(observe.results.map(r=>r.path),[edit])
  assert.deepEqual(result.recordPaths,[edit])
  const publish=receipts=>publishReview({project,source:project,plan,edits:{...result,receipts}})
  publish(result.receipts)
  assert.throws(()=>publish(result.receipts.map(()=>result.receipts[0])),/Action evidence/)
  const broken=result.receipts.map(t=>({...t,retry:null}))
  assert.throws(()=>publish(broken),/Action evidence/)
  assert.throws(()=>publishReview({project,source:project,plan,
    edits:{...result,receipts:broken,recordPaths:[]}}),/Action evidence/)
  assert.throws(()=>requireSelected({...result,receipts:result.receipts.map(r=>({...r,retry:null}))}),/Incomplete record/)
  assert.throws(()=>requireSelected({...result,receipts:result.receipts.map(r=>({...r,readback:false}))}),/Incomplete record/)
  assert.equal(result.passed,plan.trials.length)
  assert.equal(result.coverage.verified,1)
  assert.equal(result.coverage.pending,1)
  assert(result.receipts.filter(r=>r.outcome==="conflict").every(r=>r.retry===200 && r.restored))
  assert.equal(posts,2)
  assert.equal(duplicates,plan.trials.filter(t=>t.outcome==="conflict").length)
  assert(duplicates>0 && attempts>duplicates)
  assert.deepEqual(items[0],prior)
  assert(items.slice(1).every(row=>row.stock===0))
  assert.doesNotMatch(JSON.stringify(result),/Atlas|Index|generated-|Original/)
  requireSelected(await run("occupied"))
  assert.equal(posts,1)
  assert.equal(duplicates,plan.trials.filter(t=>t.outcome==="conflict").length)
  assert.deepEqual(items[0],{...prior,title:"INDEX"})
  for (const [error,reason] of Object.entries({real:/disposable record/,missing:/fixture route/,
    ambiguous:/fixture route/,dropped:/Missing record model/,reuse:/duplicate row identity/,
    identity:/fixture detail/,sibling:/Owner identity/,other:/collection changed/,merged:/readback mismatch/,
    private:/Cannot verify private editor/,
    rogue:/Unexpected write/,feedback:/focus or feedback/})) {
    await assert.rejects(run(error),err=>{
      assert.match(err.message,reason)
      assert.doesNotMatch(String(err),/private-marker|Atlas|generated-/)
      return true
    })
    if (["real","missing","ambiguous","dropped"].includes(error)) assert.equal(posts,0)
    if (["real","missing","ambiguous","reuse"].includes(error)) assert.equal(updates+attempts,0)
    if (error==="sibling") assert(attempts>0)
    if (error==="feedback") assert(duplicates>0)
    assert.equal(rogue,0)
    assert.deepEqual(items[0],prior)
  }
  await page.close()
}

// Optional integers distinguish clearing a value from a bad draft. The control
// keeps existing descriptions and withdraws its warning after correction.
async function reviewInteger(page,js) {
  await page.setContent('<label>Offset<input id="offset" aria-describedby="unit"></label>'+
    '<span id="unit">Schedule offset</span><small></small><strong role="alert"></strong>')
  await page.addScriptTag({type:"module",content:js+`
    window.acceptsGroupValue=acceptsGroupValue
    window.readOffset=bindInteger(document.querySelector("input"),
      {minimum:-2,maximum:2,unit:"minutes",required:false},
      {hint:document.querySelector("small"),error:document.querySelector("strong")})`})
  await page.waitForFunction(()=>!!window.readOffset)
  assert.deepEqual(await page.evaluate(()=>{
    const range={minimum:-2,maximum:2,unit:"",required:false}
    const values=[{},[],undefined,"1",null,true,false,0,1.5,2,3]
    return [{as:"number",range},{as:"number",range:{...range,required:true}},{as:"toggle"},
      {as:"toggle",nullable:false},{as:"toggle",nullable:true}]
      .map(f=>values.filter(value=>window.acceptsGroupValue(f,value)))
  }),[[null,0,2],[0,2],[null,true,false],[true,false],[null,true,false]])
  const control=page.getByLabel("Offset"),hint=page.locator("small"),error=page.getByRole("alert")
  const hintId=await hint.getAttribute("id"),errorId=await error.getAttribute("id")
  assert(hintId && errorId && hintId!==errorId)
  assert.equal(await control.getAttribute("aria-describedby"),"unit "+hintId)
  assert.match(await hint.textContent(),/-2.*2 minutes.*blank/)
  const read=async draft=>{
    await control.fill(draft)
    return page.evaluate(()=>window.readOffset())
  }
  assert.equal(await read(""),null)
  for (const draft of ["-3","3","0.5"]) {
    assert.equal(await read(draft),undefined)
    assert.equal(await control.getAttribute("aria-invalid"),"true")
    assert.equal(await control.getAttribute("aria-errormessage"),errorId)
    assert.match(await error.textContent(),/\S/)
  }
  for (const value of [0,-2,2]) assert.equal(await read(String(value)),value)
  assert.equal(await error.textContent(),"")
  assert.equal(await control.getAttribute("aria-invalid"),null)
  assert.equal(await control.getAttribute("aria-errormessage"),null)
  assert.equal(await control.getAttribute("aria-describedby"),"unit "+hintId)
  assert.equal(await read(""),null)
}

// The form only declares its controls and the view supplying its initial record.
// Exercise the same runner against a different envelope, parameter and update verb.
async function reviewAutosave(browser,js) {
  const project=join(base,"prefs"), output=join(base,"prefs-results")
  mkdirSync(project)
  const path="pages/preferences/form"
  const fields=["alert","delay"].map((key,i)=>({"data-ui-path":path+"/"+key,
    field:"options."+key,label:i?"Delay":"Alerts",as:i?"number":"toggle"}))
  fields[1].component="Delay"
  fields[1].range={minimum:2,maximum:60,required:true,unit:"minutes"}
  const lit=value=>({op:"literal",symbol:"",args:[],keys:[],value})
  const terms=[lit("save"),lit({view:"options",params:{id:"private-row"}}),lit("on_change"),
    lit(fields),lit(path),{op:"control",symbol:"Form",value:null,args:[0,1,2,3,4],
      keys:["does","loads","save","fields","data-ui-path"]}]
  const compile=(commands=["save"],autosaveCoverage)=>{
    const unit={area:"pages",id:"preferences",name:"Preferences",main:"Options",
      views:[{name:"Options",root:5,bindings:[],terms}]}
    writeFileSync(join(project,"prefs.spec"),`/// Synthetic preferences.
package prefs;
use entaxis-ui-surface;
/// Published declarations.
fn surfaces() -> List<entaxis-ui-surface::Surface> { [${JSON.stringify(unit)}] }
/// Command names.
fn transport() -> Any { {commands: {save: []}} }
/// No examples.
fn input_policies() -> Any { {} }
`)
    return deriveEdits({project,output,home,packageName:"prefs",autosave:commands,autosaveCoverage})
  }
  const plan=compile()
  const expanded=compile(["save"],"transitions")
  const original=readFileSync(join(project,"prefs.spec"))
  assert.throws(()=>compile(["save"],"unknown"),/coverage/)
  const [model]=plan.models
  assert.deepEqual([model.states,model.transitions,model.unreached.length],[4,8,0])
  assert.match(model.audit,/0 survived/)
  assert.equal(model.bounds.commands,3)
  plan.trials[0].draft={private:"internal-sample"}
  assert.throws(()=>compile(["save","missing"]),/selection/)
  fields[1].visible="role.permits"
  assert.throws(()=>compile(),/Unsupported autosave/)
  delete fields[1].visible
  const formTerm=terms.pop()
  terms.push(lit({fields}),{op:"binding",symbol:"read",args:[1],keys:[],value:null},
    {op:"record",symbol:"",args:[6],keys:["fields"],value:null},
    {op:"list",symbol:"",args:[5,7],keys:[],value:null},
    {...formTerm,keys:["does","loads","save","groups","data-ui-path"],args:[0,1,2,8,4]})
  assert.throws(()=>compile(),/Unsupported autosave/)
  terms.splice(5,5,formTerm)
  terms[2].value="explicit"
  assert.throws(()=>compile(),/Unsupported autosave/)
  writeFileSync(join(project,"prefs.spec"),original)
  const page=await openPage(browser,{serviceWorkers:"block"})
  await reviewInteger(page,js)
  const initial={id:"private-row",options:{delay:37,alert:false,untouched:true}}
  let row,writes,fault,held,received
  // The stale-read case needs the first GET in flight before PATCH starts.
  const started=new Promise(resolve=>{received=resolve})
  await page.exposeFunction("readStarted",()=>started)
  await page.route("**/*",async route=>{
    const r=route.request()
    if (r.url()===origin+"/release") {
      await held.fulfill({json:{result:row}})
      return route.fulfill({json:{}})
    }
    if (r.url()===origin+"/prefs/private-row") {
      if (r.method()==="PATCH") {
        writes++
        if (fault!=="discard") Object.assign(row.options,r.postDataJSON().options)
        if (fault==="sibling") row.options.untouched=false
        return route.fulfill({json:{ok:true}})
      }
      if (fault==="early" && writes===0) {held=route;received();return}
      return route.fulfill({json:{result:row}})
    }
    return route.fulfill({contentType:"text/html",body:`<form data-ui-path="${path}">
      <label data-ui-path="${path}/alert">Alerts<input id="flag" type="checkbox" ${row.options.alert?"checked":""}></label>
      <label data-ui-path="${path}/delay">Delay<input id="delay" data-component="${fields[1].component}"
        value="${fault==="reload"&&writes?11:row.options.delay}"></label>
      <small></small><strong role="alert"></strong>
      </form><script type="module">
      ${js}
      const form=document.querySelector("form"), fail=${JSON.stringify(fault)}
      const flag=form.querySelector("#flag"),delay=form.querySelector("#delay")
      const error=form.querySelector("strong")
      const read=bindInteger(delay,${JSON.stringify(fields[1].range)},{hint:form.querySelector("small"),error})
      if (fail==="wrong-min") delay.min="3"
      async function edit(key,value) {
        delete form.dataset.ready
        const options={[key]:value}
        if (fail==="extra") options.another=true
        const url="/prefs/private-row"
        try {
          const early=fail==="early" && fetch(url)
          if (early) await window.readStarted()
          await fetch(url,{method:"PATCH",body:JSON.stringify({options})})
          if (early) await fetch("/release")
          const {result}=await (await (early||fetch(url))).json()
          flag.checked=fail==="stale"?false:result.options.alert
          delay.value=result.options.delay
        } finally { form.dataset.ready="" }
      }
      flag.onchange=()=>edit("alert",flag.checked)
      delay.onkeydown=e=>{
        if (e.key!=="Enter") return
        e.preventDefault()
        const value=read()
        if (value!==undefined) edit("delay",value)
        else if (fail==="invalid-write") edit("delay",delay.value)
      }
      delay.onblur=()=>{
        if (fail==="no-warning") error.textContent=""
        if (fail==="hidden-warning") error.style.visibility="hidden"
      }
      form.dataset.ready=""
    </script>`})
  })
  const route=method=>[{method,path:"/prefs/{id}",params:["id"]}]
  const transport={commands:{save:route("PATCH")},views:{options:route("GET")}}
  const autosaveOwner={transport,simulation:true,unwrap:d=>d.result,
    read:async()=>fault==="dishonest" && writes?initial:row,
    visit:async()=>page.goto(origin),settled:()=>page.locator("form[data-ready]").waitFor()}
  const run=async (error,source=plan,report={})=>{
    fault=error
    row=structuredClone(initial)
    writes=0
    return exploreEdits({page,origin,plan:source,autosaveOwner,report})
  }
  // Match each actual save to a directed flip in Core, including the return to baseline.
  const checkCycle=(source,report,coverage,verified)=>{
    requireComplete(report)
    const [m]=source.models
    assert.deepEqual([m.coverage,m.submissions,report.planned,report.passed,writes],
      [coverage,verified,verified,verified,verified])
    assert.deepEqual(report.autosaveCoverage,[{path,states:4,transitions:8,verified}])
    assert.deepEqual([report.total,report.remaining],[4,0])
    const {states,edges,actions}=m.replay.graph
    const step=({edge,state,field,setup})=>[edge,state,field,setup]
    assert.deepEqual(report.receipts.map(step),source.trials.map(step))
    const seen=new Set()
    let previous=states.init[0]
    for (const {edge,state,field,setup} of report.receipts) {
      assert(Number.isInteger(edge) && edge>=0 && !seen.has(edge))
      const [from,to,action]=edges.slice(3*edge,3*edge+3)
      assert.deepEqual([from,to,actions[action].do,actions[action].input.field,setup],
        [previous,state,"flip",field,"autosave"])
      seen.add(edge)
      previous=state
    }
    assert.equal(seen.size,verified)
    assert.equal(new Set(report.receipts.map(r=>r.state)).size,4)
    assert.equal(previous,states.init[0])
    assert.deepEqual(row,initial)
  }
  const result=await run()
  checkCycle(plan,result,"states",4)
  const full=await run(null,expanded)
  checkCycle(expanded,full,"transitions",8)
  const inventory=(source,edits)=>{
    publishReview({project,source:project,plan:source,edits})
    const data=readFileSync(join(project,"build/ui-review.json"),"utf8")
    assert.doesNotMatch(data,/private-row|untouched|internal-sample/)
    return JSON.parse(data).autosaveInventory
  }
  const partial=inventory(plan,result),complete=inventory(expanded,full)
  assert.equal(partial.inventory,complete.inventory)
  assert.deepEqual(complete.counts,{sites:fields.map(f=>({
    page:"preferences",parent:path,path:f["data-ui-path"],count:4
  })),gaps:[],total:8,remaining:0})
  assert.deepEqual(partial.counts,{...complete.counts,remaining:4,
    gaps:fields.map(f=>({path:f["data-ui-path"],remaining:2}))})
  const failed=structuredClone(full)
  failed.receipts[0].refetched=false
  assert.throws(()=>inventory(expanded,failed),/Invalid autosave evidence/)
  for (const change of [s=>s.loads="other",s=>s.fields[1].integer.range.minimum++]) {
    const source=structuredClone(expanded)
    change(source.contracts[0].site)
    assert.notEqual(inventory(source,full).inventory,complete.inventory)
  }
  assert.doesNotMatch(JSON.stringify(full),/private-row|untouched|internal-sample/)
  // The same target has two incoming edges. Substituting or swapping them
  // preserves every state count and the last restoration receipt.
  const {receipts}=full
  const again=receipts.findIndex((r,i)=>i>0 && r.state===receipts[0].state)
  assert(again>0 && again<receipts.length-1)
  const repeated=receipts.slice(),shuffled=receipts.slice()
  repeated[again]=receipts[0]
  shuffled[0]=receipts[again]
  shuffled[again]=receipts[0]
  for (const damaged of [receipts.slice(1),repeated,shuffled]) {
    assert.throws(()=>requireSelected({...full,receipts:damaged}),/Incomplete/)
    assert.throws(()=>inventory(expanded,{...full,receipts:damaged}),/autosave/)
  }
  assert.throws(()=>requireSelected({...full,models:[{...full.models[0],coverage:"states"}]}),/Incomplete/)
  assert.throws(()=>requireSelected({...full,autosaveCoverage:result.autosaveCoverage}),/Incomplete/)
  const ambiguous={...full,models:full.models.concat(full.models)}
  assert.throws(()=>requireSelected(ambiguous),/Incomplete/)
  assert.throws(()=>inventory(expanded,ambiguous),/autosave/)
  const invalid=structuredClone(expanded)
  invalid.trials.at(-1).edge=invalid.trials[0].edge
  await assert.rejects(run(null,invalid),/autosave|transition|edge/i)
  assert.equal(writes,0)
  await assert.rejects(exploreEdits({page,origin,plan:expanded,autosaveOwner:{...autosaveOwner,simulation:false}}),
    /simulation|disposable/i)
  assert.equal(writes,0)
  await assert.rejects(run("hidden-warning"),/integer/i)
  assert.equal(writes,4)
  assert.equal(result.receipts.at(-1).outcome,"restored")
  assert.equal(result.receipts.filter(r=>r.readback && r.refetched && r.simulation).length,4)
  assert.deepEqual(result.boundaries,["below","above","fraction","blank"].map(reason=>({
    path:path+"/delay",component:"Delay",reason,passed:true,simulation:true
  })))
  assert.throws(()=>requireSelected({...result,boundaries:result.boundaries.slice(1)}),/Incomplete/)
  assert.doesNotMatch(JSON.stringify(result),/private-row|untouched|internal-sample/)
  result.receipts[0].readback=false
  assert.throws(()=>requireSelected(result),/Incomplete/)
  for(const [fault,reason] of [["discard",/Refetched/],["sibling",/Refetched/],
    ["dishonest",/Independent/],["stale",/Stale/],["early",/refresh/],["extra",/write/i]]) {
    await assert.rejects(run(fault),reason)
    assert.equal(writes,fault==="extra"?0:1)
  }
  for (const [fault,reason] of [["wrong-min",/integer/i],["no-warning",/integer/i],["invalid-write",/unexpected write/i]]) {
    await assert.rejects(run(fault),reason)
    assert.equal(writes,fault==="wrong-min"?0:4)
    assert.deepEqual(row,initial)
  }
  const incomplete={}
  await assert.rejects(run("reload",plan,incomplete),/Stale/)
  assert.throws(()=>requireSelected(incomplete),/restoration/)
  assert.equal(incomplete.remaining,4)
  const wrong=structuredClone(plan)
  wrong.trials[0].field="options.delay"
  await assert.rejects(run(null,wrong),/transition/)
  assert.equal(writes,0)
  transport.commands.save[0].path="/../other/{id}"
  await assert.rejects(run(),/autosave path/)
  assert.equal(writes,0)
  await page.close()
}

// The one bound of this job. The whole interact step took 231 s at a load of 55, so the bound
// ends only a run that never finishes, and it ends it inside the stage's 30 minutes.
const browser = await chromium.launch()
const bound = jobBound(browser,10,"The interaction test")
const step = (name,review)=>{bound.step(name);return review()}
try {
  const inputs=await step("reviewFields",()=>reviewFields(browser))
  await step("reviewRecords",()=>reviewRecords(browser))
  await step("reviewOmissions",()=>reviewOmissions(browser))
  await step("reviewCommandReads",()=>reviewCommandReads(browser))
  await step("reviewOpenings",()=>reviewOpenings(browser))
  await step("reviewAutosave",()=>reviewAutosave(browser,inputs))
  await step("reviewCollection",()=>reviewCollection(browser))
  await step("reviewRecordEdits",()=>reviewRecordEdits(browser))
  bound.step("the route, journey and inline checks")
  const page = await openPage(browser,{serviceWorkers:"block"})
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
  const unsigned=await runInline({...args,digests:true})
  assert.equal(unsigned.passed,true)
  assert.equal(unsigned.proof.viewer,createHash("sha256").update("null").digest("hex"))
  assert.equal(unsigned.proof.before,createHash("sha256").update("[]").digest("hex"))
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
} catch (error) {
  bound.fail(error)
} finally {
  bound.end()
  await browser.close()
}
console.log("Catalog routes, control actions, inline submissions, autosaves and Core editor evidence verified")
