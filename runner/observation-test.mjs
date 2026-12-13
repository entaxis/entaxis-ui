import assert from "node:assert/strict"
import {createRequire} from "node:module"
import {fileURLToPath} from "node:url"
import "./assets/observation.js"
import {observePage} from "../targets/web/web-driver.mjs"

for (const name of ["violations","load_ms","projection_ms","first_paint_ms","screen_ready_ms"])
  assert.throws(()=>componentMeasures([{key:"$",measures:{}}],{"$":{[name]:1}}),/conflicting/)

const {chromium}=createRequire(import.meta.url)("playwright")
const browser=await chromium.launch()
const context=await browser.newContext({offline:true,serviceWorkers:"block",viewport:{width:400,height:300}})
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
  await html(`<iframe style="border:0" width="200" height="120" srcdoc="<!doctype html><button data-ui-path='local'>Test</button>"></iframe>`)
  await page.addScriptTag({path:fileURLToPath(new URL("./assets/observation.js",import.meta.url))})
  const frame=await page.evaluate(()=>readObservation(document.querySelector("iframe").contentDocument))
  assert.equal(frame.components[0].measures.width,200)
  assert.equal(frame.components[1].key,"local")
  console.log("Geometry observer passed visibility, identity, clipping, occlusion, nested reach and iframe checks")
} finally {
  await browser.close()
}
