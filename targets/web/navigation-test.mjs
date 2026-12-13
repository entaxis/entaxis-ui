// Compile the actual surface adapter. These fixtures need neither an account nor a server.
import assert from "node:assert/strict"
import {execFileSync} from "node:child_process"
import {createRequire} from "node:module"
import {join} from "node:path"
import {observePage} from "./web-driver.mjs"

const [home]=process.argv.slice(2)
const require=createRequire(import.meta.url)
const [assets]=JSON.parse(execFileSync(join(home,"bin/entaxis-systems"),[
  "-w","0-spec/entaxis-ui-surface.spec","-w","targets/web/entaxis-ui-surface-web.spec",
  "--closure","entaxis-ui-surface-web","query",
  "package entaxis-ui-surface-web | select {js:navigation_module(),css:navigation_css()}","--json"
]))
const {chromium}=require("playwright")
const browser=await chromium.launch()
try {
  const page=await browser.newPage({offline:true,serviceWorkers:"block",viewport:{width:360,height:720}})
  page.setDefaultTimeout(3000)
  const errors=[]
  page.on("pageerror",error=>errors.push(error.message))
  await page.setContent(`<!doctype html><html lang="en"><title>Reading list</title>
    <style>
    *{box-sizing:border-box} body{margin:0;font:15px/1.5 sans-serif}
    button,input,summary{min-height:44px}
    input{max-width:100%} aside{width:min(280px,100%)} #toggle{display:none}
    @media(max-width:800px){#toggle{display:block}aside:not([data-ui-open]){display:none}}
    </style>
    <main></main></html>`)
  await page.addStyleTag({content:assets.css})
  await page.addScriptTag({type:"module",content:assets.js+`
    const labels=['Now reading','Collections','A very long title with spaces','News','History','Archive','Saved','Authors']
    const lifetime = {}
    window.draw = (view=lifetime,ready=true) => {
      const main = document.querySelector("main")
      const shell = main.cloneNode(false)
      shell.innerHTML='<h1>Reading list</h1><button id="toggle">Menu</button><aside></aside><button id="outside">Continue</button>'
      const sections=document.createDocumentFragment()
      for (const [name,names] of [['Library',ready?labels:[]],['More',['Hidden','Drafts']]]) {
        const links=names.map(label=>({label,synonyms:label==='News'?['today']:[]}))
        sections.append(navigationSection({name,label:name,links},item=>{
          if(item.label==='Hidden')return
          const a=document.createElement('a')
          a.href='#'+encodeURIComponent(item.label)
          a.setAttribute('aria-current',item.label==='Now reading'?'page':'false')
          a.textContent=item.label
          return a
        }))
      }
      const panel=shell.querySelector('aside')
      panel.append(navigation(sections,'Main','Search pages'))
      bindDrawer(shell,shell.querySelector('#toggle'),panel,view)
      main.replaceWith(shell)
    }
    window.draw()
  `})
  const trigger=page.locator("#toggle"),panel=page.locator("aside"),search=panel.getByRole("searchbox")
  const active=locator=>locator.evaluate(n=>n===document.activeElement)
  const frame=()=>page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done))))
  const resize=async width=>{
    await page.setViewportSize({width,height:720})
    await frame()
  }
  await page.locator("nav").waitFor({state:"attached"})
  assert.equal(await trigger.getAttribute("aria-controls"),await panel.getAttribute("id"))
  assert.equal(await trigger.getAttribute("aria-expanded"),"false")
  await trigger.focus()
  await page.keyboard.press("Enter")
  assert(await active(search))
  assert.equal(await panel.locator("a").count(),9)
  assert.equal(await panel.locator("a:visible").count(),8)
  const links=panel.getByRole("link")
  for(const size of [320,390,768,1280,1024]){
    await resize(size)
    assert(await active(search))
    assert.equal(await trigger.getAttribute("aria-expanded"),"true")
    const boxes=await links.evaluateAll(ns=>ns.map(n=>n.getBoundingClientRect().toJSON()))
    assert.equal(boxes.length,8)
    assert(boxes.every(b=>b.height>=44 && b.width>=44 && b.right<=size))
    assert.equal(boxes[0].y,boxes[1].y)
    assert(boxes[0].right<=boxes[1].left)
  }
  await resize(390)
  assert.equal(await panel.isVisible(),false)
  assert(await active(trigger),"Collapsing a focused panel should focus its trigger")
  await page.keyboard.press("Space")
  await search.fill("TOday")
  assert.deepEqual(await links.allTextContents(),["News"])
  await page.evaluate(()=>window.draw())
  await frame()
  assert(await active(search),"Rebuilding the same view keeps search focus")
  assert.equal(await search.inputValue(),"TOday")
  assert.deepEqual(await links.allTextContents(),["News"])
  await search.fill("")
  assert.equal(await links.count(),8)
  await page.keyboard.press("Tab")
  assert(await active(panel.locator("summary").first()))
  await page.keyboard.press("Tab")
  assert(await active(links.first()))
  await page.evaluate(()=>window.draw())
  await frame()
  assert(await active(links.first()),"The same link retains focus on refresh")
  await page.keyboard.press("Escape")
  assert.equal(await trigger.getAttribute("aria-expanded"),"false")
  assert(await active(trigger))
  await trigger.click()
  await page.locator("#outside").focus()
  assert.equal(await panel.isVisible(),false)
  assert(await active(page.locator("#outside")))
  await trigger.click()
  await search.fill("News")
  await page.evaluate(()=>window.draw(window.nextView={},false))
  await frame()
  assert.equal(await panel.isVisible(),false)
  assert.equal(await panel.locator("input").inputValue(),"")
  await trigger.click()
  assert.equal(await links.count(),0)
  await page.evaluate(()=>window.draw(window.nextView))
  await frame()
  assert.equal(await links.count(),8,"New current links should be visible after a deferred read")
  await page.mouse.click(352,700)
  assert.equal(await panel.isVisible(),false)
  await page.locator("#outside").focus()
  const observed=await observePage(page,{trigger:"#toggle",region:"aside"})
  assert.deepEqual(observed.keyboard,{enter:true,escape:true,focusReturned:true})
  assert.equal(observed.components.filter(n=>n.tag==="a" && n.measures.visible).length,8)
  assert(observed.components.every(n=>n.measures.small===0 && n.measures.overflow<=1))
  assert(await active(page.locator("#outside")))
  await trigger.evaluate(t=>t.removeAttribute("aria-controls"))
  await assert.rejects(observePage(page,{trigger:"#toggle",region:"aside"}),/Drawer trigger mismatch/)
  assert.deepEqual(errors,[])
} finally {
  await browser.close()
}
