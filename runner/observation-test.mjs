import assert from "node:assert/strict"
import {createRequire} from "node:module"
import {fileURLToPath} from "node:url"
import "./assets/observation.js"
import {jobBound,observePage} from "../targets/web/web-driver.mjs"

for (const name of ["violations","object_text","load_ms","projection_ms","first_paint_ms","screen_ready_ms"])
  assert.throws(()=>componentMeasures([{key:"$",measures:{}}],{"$":{[name]:1}}),/conflicting/)

const {chromium}=createRequire(import.meta.url)("playwright")
const browser=await chromium.launch()
// One bound for this job; no action has a clock of its own. The checks take seconds.
const bound=jobBound(browser,10,"The observer test")
const context=await browser.newContext({offline:true,serviceWorkers:"block",viewport:{width:400,height:300}})
context.setDefaultTimeout(0)
const page=await context.newPage()
const observe=async()=>{
  const {components}=await page.evaluate(globalThis.readObservation)
  const rows=new Map()
  for (const row of components) {
    assert(!rows.has(row.key),row.key)
    if (row.key!=="$") assert(rows.has(row.parent),row.parent)
    for (const n of Object.values(row.measures)) assert(Number.isInteger(n) && n>=0)
    rows.set(row.key,row)
  }
  return rows
}
const expect=(rows,key,expected)=>{
  assert(rows.has(key),key)
  for (const [k,v] of Object.entries(expected)) assert.equal(rows.get(key).measures[k],v,key+"."+k)
}
const html=content=>page.setContent(`<!doctype html><style>
  *{box-sizing:border-box}body{margin:0}button,input{display:block;width:90px;height:44px}
</style>${content}`)
try {
  await html('<details><summary>More</summary><button data-eui-id="private-note">[object Object]</button></details>')
  const folded=await observe()
  expect(folded,"$::button[1]",{inactive:1,object_text:0})
  assert.doesNotMatch(JSON.stringify([...folded.values()]),/private-note/)
  await page.locator("summary").press("Enter")
  expect(await observe(),"$::button[1]",{inactive:0,object_text:1})
  await html(`<style>@media(max-width:350px){[data-ui-id]{display:none}}</style>
    <main data-ui-path="pages/catalog">
      <section data-ui-id="private-panel">
        <input id="private-field" value="private-value">
        <button style="height:25px">private-label</button>
      </section>
      <button style="display:none">A</button><button>B</button>
      <input type="hidden"><button hidden>C</button>
      <div aria-hidden="true"><button>D</button></div>
      <dialog><button>E</button></dialog>
      <details><summary>More</summary><button>F</button></details>
      <div style="opacity:0"><button>G</button></div>
      <div style="visibility:hidden"><button>H</button></div>
      <p style="display:none">Hidden text</p>
      <div data-ui-path="pages/catalog/rows/private-record">
        <button data-ui-path="pages/catalog/rows/private-record/actions/edit">Edit</button>
      </div>
      <div data-ui-path="pages/catalog/rows/private-other">
        <button data-ui-path="pages/catalog/rows/private-other/actions/edit">Edit</button>
      </div>
    </main>`)
  const base=await observe(), panel="pages/catalog::section[1]"
  assert.doesNotMatch(JSON.stringify([...base.values()]),/private/)
  expect(base,"$",{width:400,controls:0,hidden:0})
  expect(base,"pages/catalog",{controls:0,hidden:1,small:0})
  expect(base,panel,{visible:1,small:0})
  expect(base,panel+"::input[1]",{controls:1,small:0,width:90,height:44})
  expect(base,panel+"::button[1]",{controls:1,small:1})
  expect(base,"pages/catalog::input[1]",{inactive:1,hidden:0,controls:0})
  expect(base,"pages/catalog::button[1]",{visible:0,hidden:1,inactive:0,controls:1})
  expect(base,"pages/catalog::button[2]",{visible:1,hidden:0,controls:1})
  expect(base,"pages/catalog::summary[1]",{visible:1,controls:1})
  for (const i of [3,4,5,6]) expect(base,"pages/catalog::button["+i+"]",{inactive:1,hidden:0,controls:0})
  for (const i of [7,8]) expect(base,"pages/catalog::button["+i+"]",{inactive:0,hidden:1,controls:1})
  for (const n of [1,2]) {
    const row="pages/catalog/rows/["+n+"]"
    assert.equal(base.get(row+"/actions/edit").parent,row)
  }
  await page.setViewportSize({width:320,height:300})
  await page.locator("summary").click()
  const changed=await observe()
  assert.deepEqual([...changed.keys()],[...base.keys()])
  expect(changed,panel+"::input[1]",{hidden:1,visible:0,inactive:0})
  expect(changed,"pages/catalog::button[6]",{visible:1,inactive:0,controls:1})

  // A label must project a scalar. Try the same object on visible and accessible
  // surfaces, then correct the projection without changing a single component key.
  await html(`<title>Books</title>
    <main data-ui-path="books">
      <h1 data-ui-path="heading"></h1><p role="status" data-ui-path="status"></p>
      <span data-ui-path="quiet" aria-hidden="true"></span>
      <input data-ui-path="query"><textarea data-ui-path="notes">[object Object]</textarea>
      <select data-ui-path="choice"><option>Pick</option><option>Second</option></select>
      <img width="40" height="40" data-ui-path="cover">
      <button data-ui-path="action">Save</button>
      <span hidden id="private-name"></span>
      <input data-ui-path="named" aria-labelledby="private-name">
      <span data-ui-path="phrase">Found <b>[object</b> Object] today</span>
      <span data-ui-path="tooltip">Hover</span>
      <svg data-ui-path="icon" width="30" height="30"><title>One</title></svg>
      <div data-ui-path="decoys" data-record="[object Object]">
        <script type="application/json">"[object Object]"</script>
        <span hidden>[object Object]</span><dialog>[object Object]</dialog>
        <input type="hidden" value="[object Object]">
        <input type="checkbox" value="[object Object]">
        <select><option value="[object Object]">One</option></select>
      </div>
    </main>`)
  const project=good=>page.evaluate(good=>{
    const book={id:"private-book",label:"One"}, caption=good?book.label:book
    const node=key=>document.querySelector('[data-ui-path="'+key+'"]')
    document.title="Books · "+caption
    node("heading").textContent=caption
    node("status").textContent="Saved "+caption+" today"
    node("quiet").textContent=caption
    node("query").value=caption
    node("query").placeholder="Find "+caption
    node("notes").value=caption
    node("choice").options[1].label=caption
    node("cover").alt="Cover of "+caption
    node("action").setAttribute("aria-label","Edit "+caption)
    document.getElementById("private-name").textContent="Private name "+caption
    node("tooltip").title="Preview "+caption
    node("icon").querySelector("title").textContent=caption
    if (good) node("phrase").textContent="Found "+caption+" today"
  },good)
  await project(false)
  const exposed=await observe()
  for (const key of ["$","heading","status","quiet","notes","choice","cover","action",
      "named","phrase","tooltip","icon"]) expect(exposed,key,{object_text:1})
  expect(exposed,"query",{object_text:2})
  assert.equal([...exposed.values()].reduce((s,n)=>s+n.measures.object_text,0),14)
  assert.doesNotMatch(JSON.stringify([...exposed.values()]),/private|\[object Object\]|Saved|Preview/i)
  await project(true)
  const corrected=await observe()
  assert.deepEqual([...corrected.keys()],[...exposed.keys()])
  for (const key of corrected.keys()) expect(corrected,key,{object_text:0})

  await html(`<form data-ui-path="draft">
      <input name="list" list="suggestions" data-ui-path="search">
      <input name="list" data-ui-path="other" aria-describedby="hint">
      <datalist id="suggestions"><option label="One" value="[object Object]"></datalist>
      <span hidden id="hint">One<script type="application/json">"[object Object]"</script></span>
    </form>`)
  const suggestions=await observe()
  expect(suggestions,"search",{object_text:1})
  expect(suggestions,"other",{object_text:0})

  await html(`<section data-ui-path="card">
    <div style="width:60px;overflow:hidden"><button>Wide</button></div>
    <div data-ui-path="crop" style="width:60px;overflow:clip"><button>Wide</button></div>
    <button data-ui-path="under">Target</button>
    <div style="position:fixed;top:88px;width:100px;background:white">
      <button data-ui-path="over">Dismiss</button>
    </div>
    <button data-ui-path="outside" style="position:fixed;top:400px">Outside</button>
  </section>`)
  const crop=await observe()
  expect(crop,"card",{clipped:1,overflow:30,controls:0})
  expect(crop,"card::button[1]",{clipped:1,scrolling:0,overflow:0})
  expect(crop,"crop",{clipped:1,overflow:30})
  expect(crop,"crop::button[1]",{clipped:1,offscreen:0})
  expect(crop,"under",{occluded:1,hidden:0})
  expect(crop,"over",{occluded:0})
  expect(crop,"outside",{offscreen:1,reach:0})
  await page.locator("[data-ui-path=over]").evaluate(el=>el.parentElement.remove())
  expect(await observe(),"under",{occluded:0})

  await html(`<div style="height:220px"></div>
    <div data-ui-path="outer" style="height:100px;overflow:auto">
      <div style="height:60px"></div>
      <div data-ui-path="inner" style="height:90px;overflow:auto">
        <div style="height:200px"></div><button>Reach</button>
      </div>
    </div>`)
  const snapshot=()=>page.evaluate(()=>[document.body.outerHTML,scrollY,
    ...Array.from(document.querySelectorAll("div"),el=>el.scrollTop)])
  const before=await snapshot(), nested=await observe()
  assert.deepEqual(await snapshot(),before)
  expect(nested,"$",{scroll:20,scrolling:0})
  expect(nested,"outer",{scroll:50,scrolling:1,clipped:0})
  expect(nested,"inner",{scroll:154,scrolling:1,clipped:0})
  expect(nested,"inner::button[1]",{reach:224,offscreen:1,clipped:0})
  await page.locator("[data-ui-path=inner]").evaluate(el=>{el.scrollTop=140})
  expect(await observe(),"inner::button[1]",{reach:84})
  await page.locator("button").evaluate(el=>el.scrollIntoView({block:"end"}))
  expect(await observe(),"inner::button[1]",{reach:0,offscreen:0})

  await html(`<div data-element="list" style="width:60px">
    <button data-element="add">Add</button><button data-element="add">Add</button>
    <span role="menuitem">More</span></div>`)
  await page.evaluate(()=>document.documentElement.setAttribute("data-ui-path","ignored"))
  const catalog=await observe()
  assert.equal(catalog.get("$").parent,"")
  expect(catalog,"list",{overflow:30,clipped:0,scrolling:0})
  for (const key of ["add","add[2]","list::span[1]"]) {
    assert.equal(catalog.get(key).parent,"list")
    expect(catalog,key,{controls:1})
  }

  await html(`<button id="toggle" onclick="const n=document.querySelector('nav'); n.hidden=!n.hidden">Menu</button>
    <nav hidden data-ui-path="nav"><button>One</button><button style="display:none">Two</button></nav>`)
  const disclosure={trigger:"#toggle",region:"nav"}
  const viaMenu=await observePage(page,disclosure)
  assert.equal(await page.evaluate(()=>document.activeElement===document.body),true)
  for(const sample of [viaMenu,viaMenu.trial]) {
    const expanded=sample.components.filter(n=>sample.opened.includes(n.key))
    assert.deepEqual(expanded.map(n=>n.measures.hidden),[0,0,1])
    assert.equal(expanded[1].measures.visible,1)
  }
  assert.equal(await page.locator("nav").isVisible(),false)
  await page.evaluate(()=>{
    document.querySelector("nav").hidden=false
    document.querySelector("#toggle").style.display="none"
  })
  const wide=await observePage(page,disclosure)
  assert.equal(wide.components[1].measures.inactive,1)
  assert.equal(wide.components[2].measures.visible,1)
  assert.equal(wide.components[4].measures.hidden,1)
  assert.throws(()=>componentMeasures(wide.components,{"$":{hidden:0}}),/conflicting/)
  assert.equal(componentMeasures(wide.components,{nav:{hits:7}})[2].measures.hits,7)
  const origin="http://127.0.0.1:1234/inspector"
  await page.route(origin,r=>r.fulfill({contentType:"text/html",body:"<!doctype html><body></body>"}))
  await page.goto(origin)
  await html(`<iframe style="border:0" width="200" height="120" srcdoc="<!doctype html><button data-ui-path='local'>Test</button>"></iframe>`)
  for(const name of ["preview","observation"])
    await page.addScriptTag({path:fileURLToPath(new URL("./assets/"+name+".js",import.meta.url))})
  const frame=await page.evaluate(()=>readObservation(document.querySelector("iframe").contentDocument))
  assert.equal(frame.components[0].measures.width,200)
  assert.equal(frame.components[1].key,"local")
  const projected=await page.evaluate(async()=>{
    const mount=document.createElement("section")
    document.body.append(mount)
    const source='<title>Books · [object Object]</title><svg><title>Icon [object Object]</title></svg>'+
      '<script>throw new Error("[object Object]")</script><div id="book"><button data-eui-id="book">Open</button></div>'
    const frame=await renderProjection(mount,{"index.html":source},"index.html",null)
    const doc=frame.contentDocument
    return {sample:readObservation(doc),removed:!doc.querySelector("script,svg,title")}
  })
  assert(projected.removed)
  assert.deepEqual(projected.sample.components.map(c=>[c.key,c.parent]),[["$",""],["#book","$"],["@book","#book"]])
  assert.equal(projected.sample.components[0].measures.object_text,2)
  assert.doesNotMatch(JSON.stringify(projected),/\[object Object\]|Icon|Books/)
  const alternatives=await page.evaluate(async()=>{
    const mount=document.createElement("section")
    document.body.append(mount)
    const source='<style>details:not([open])+nav,input:not(:checked)+label+.kit-panel{display:none}</style>'+
      '<details><summary aria-controls="books">Menu</summary></details>'+
      '<nav id="books"><a id="open" href="book.html">Open</a><button id="lost" style="display:none">Lost</button></nav>'+
      '<fieldset class="kit-tabs"><input name="view" type="radio" checked id="one"><label for="one">One</label>'+
      '<input name="view" type="radio" id="two"><label for="two">Two</label>'+
      '<div class="kit-panel"><p id="later">Book</p><p id="missing" style="opacity:0">Missing</p></div></fieldset>'
    const frame=await renderProjection(mount,{"index.html":source},"index.html",null)
    const doc=frame.contentDocument
    const rows=readObservation(doc).components
    return {selected:doc.querySelector(":checked").id,expanded:doc.querySelector("details").open,
      flags:Object.fromEntries(rows.map(({key,measures:m})=>[key,[m.inactive,m.hidden]]))}
  })
  assert.equal(alternatives.selected,"one")
  assert(!alternatives.expanded)
  for(const name of ["#open","#later"])assert.deepEqual(alternatives.flags[name],[1,0])
  for(const name of ["#lost","#missing"])assert.deepEqual(alternatives.flags[name],[0,1])
  const svgSnapshot=await page.evaluate(async()=>{
    globalThis.entaxisProject={live:{system:"entaxis-ui-static/Review"}}
    const mount=document.createElement("section")
    document.body.append(mount)
    const source='<title>Books · [object Object]</title>'+
      '<svg style="display:none"><title>Hidden [object Object]</title></svg>'+
      '<svg data-ui-path="icon" width="30" height="30"><title>Icon [object Object]</title></svg>'
    const frame=await renderProjection(mount,{"index.html":source},"index.html",null)
    return readObservation(frame.contentDocument).components.map(c=>[c.key,c.measures.object_text])
  })
  assert.deepEqual(svgSnapshot,[["$",1],["icon",1]])
  console.log("Web observer passed object text, visibility, identity, clipping, occlusion, nested reach and iframe checks")
} catch (error) {
  bound.fail(error)
} finally {
  bound.end()
  await browser.close()
}
