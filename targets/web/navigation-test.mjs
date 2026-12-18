// Compile the actual surface adapter. These fixtures need neither an account nor a server.
import assert from "node:assert/strict"
import {execFileSync} from "node:child_process"
import {createRequire} from "node:module"
import {join} from "node:path"
import {jobBound,observePage} from "./web-driver.mjs"

const [home]=process.argv.slice(2)
const require=createRequire(import.meta.url)
const [assets]=JSON.parse(execFileSync(join(home,"bin/entaxis-systems"),[
  "-w","0-spec/entaxis-ui-surface.spec","-w","targets/web/entaxis-ui-surface-web.spec",
  "--closure","entaxis-ui-surface-web","query",
  "package entaxis-ui-surface-web | select {js:navigation_module(),css:navigation_css()}","--json"
]))
const {chromium}=require("playwright")
const browser=await chromium.launch()
// One bound for this job; no action has a clock of its own. The checks take seconds.
const bound=jobBound(browser,10,"The navigation test")
try {
  const page=await browser.newPage({offline:true,serviceWorkers:"block",viewport:{width:360,height:720}})
  page.setDefaultTimeout(0)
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
    window.section = navigationSection
  `})
  await page.waitForFunction(()=>window.section)
  await assert.rejects(page.evaluate(()=>window.section({label:{label:"One"},links:[]},()=>{})),
    /Expected a scalar display field/)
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
  await checkControls(page,frame,resize,active)
  assert.deepEqual(errors,[])
} catch (error) {
  bound.fail(error)
} finally {
  bound.end()
  await browser.close()
}

// Attach the original fields and handlers from the checked JSX page. The host owns
// history, a disposable confirmation dialog and the command receipt.
function booksHost(view) {
  window.surfaceProjection=surfaceProjection
  window.bindFilterSelection=bindFilterSelection
  const page=surfaceProjection(view)
  const [filters,collection]=page.children.map(child=>child.props)
  const key=filters["data-ui-path"], memory=new Map()
  const main=document.querySelector("main"), dialog=document.querySelector("dialog")
  const log=window.receipt={asks:[],sends:[]}
  const query=()=>new URLSearchParams(location.search)
  const get=path=>query().get(path.split(".").at(-1))
  const rows=["b","a"]
  function draw() {
    const bar=document.createElement("section")
    function field({binds,label},tag) {
      const field=document.createElement(tag)
      field.dataset.bind=binds
      field.setAttribute("aria-label",label)
      if (tag==="select") for (const v of ["","A","B"]) field.add(new Option(v,v))
      else field.type="search"
      field.value=get(binds)??""
      field.onchange=()=>{
        const params=query()
        params.set(binds.split(".").at(-1),field.value)
        history.pushState(null,"","?"+params)
        draw()
      }
      return field
    }
    bar.append(field(filters.search,"input"))
    bindFilters(bar,filters.choices.map(({props})=>({
      node:field(props,"select"),binds:[props.binds]
    })),{memory,get},key)
    const reset=document.createElement("button")
    reset.textContent=filters.reset.label
    reset.dataset.bind=key+"/reset"
    reset.onclick=()=>{memory.delete(key);history.pushState(null,"","/");draw()}
    if (!window.conditionalClear || filters.binds.some(get)) bar.append(reset)
    const list=document.createElement("table")
    for (const id of rows) {
      const tr=list.insertRow(), group=tr.insertCell()
      tr.dataset.uiPath=collection["data-ui-path"]+"/rows/"+id
      for (const a of collection.rowActions) {
        const node=document.createElement("button")
        node.textContent=a.label
        if (a.confirm) node.onclick=()=>{
          log.asks.push(id)
          node.disabled=true
          dialog.returnValue=""
          dialog.onclose=()=>{
            node.disabled=false
            if (dialog.returnValue==="yes") log.sends.push([a.does,id])
          }
          dialog.showModal()
        }
        group.append(node)
      }
      bindRowActions(group)
    }
    main.replaceChildren(bar,list)
  }
  window.addEventListener("popstate",draw)
  window.sortBooks=()=>{rows.reverse();draw()}
  window.bindFilters=bindFilters
  window.bindRowActions=bindRowActions
  window.restorePagerFocus=restorePagerFocus
  draw()
}

async function checkControls(page, frame, resize, active) {
  const run=args=>JSON.parse(execFileSync(join(home,"bin/entaxis-systems"),["--no-stdlib",...args,"--json"]))[0]
  const {js,project,fields}=run(["-w","0-spec/entaxis-ui-surface.spec","-w","targets/web/entaxis-ui-surface-web.spec",
    "--closure","entaxis-ui-surface-web","query",
    "package entaxis-ui-surface-web | select {js:controls_module(),project:surface_module(),fields:input_module()}"])
  const view=run(["-w","0-spec","-w","studio/analysis/entaxis-ui-edits.spec","-w","fixtures/action-inventory.spec",
    "--closure","ui-action-checks","query","package ui-action-checks | select books_surface().views[0]"])
  await page.route("https://books.test/**",r=>r.fulfill({contentType:"text/html",body:`<!doctype html>
    <title>Books</title><style>body{margin:0}button,input,select{min-height:44px}
    input{width:7rem}section{display:flex;flex-wrap:wrap}#outside{margin-top:14rem}</style>
    <main></main><dialog aria-label="Remove"><form method="dialog">
    <button value="no">Cancel</button><button value="yes">Confirm</button></form></dialog>
    <button id="outside">Continue</button>`}))
  await resize(375)
  await page.goto("https://books.test/?q=read&genre=A")
  await page.addScriptTag({type:"module",content:[project,fields,assets.js,js].join("\n")+"\n;("+booksHost+")("+JSON.stringify(view)+")"})
  const key=k=>page.keyboard.press(k)
  const button=name=>page.getByRole("button",{name,exact:true})
  const filters=page.locator("section [aria-expanded]")
  const search=page.getByRole("searchbox"),clear=button("Clear")
  const genre=page.locator('[data-bind="state.genre"]'),author=page.locator('[data-bind="state.author"]')
  const original=page.url()
  await filters.waitFor()
  // The host redraws before restoring focus. Both end buttons remain present but disabled.
  assert.deepEqual(await page.evaluate(()=>{
    const pager=document.createElement("nav")
    document.body.append(pager)
    function redraw(invoked, page, last=3, moved=false) {
      pager.innerHTML='<button id="previous">Previous</button><button id="next">Next</button><select id="size"><option>25</option></select>'
      const controls=Object.fromEntries([...pager.children].map(c=>[c.id,c]))
      controls.previous.disabled=page===1
      controls.next.disabled=page===last
      if (moved) document.getElementById("outside").focus()
      window.restorePagerFocus(pager,invoked,controls)
      return document.activeElement.id
    }
    const ids=[redraw("next",2),redraw("next",3),redraw("previous",2),redraw("previous",1),
      redraw("size",1),redraw("next",1,1),redraw("next",2,3,true)]
    pager.remove()
    document.activeElement.blur()
    return ids
  }),["next","previous","previous","next","size","size","outside"])
  const editor=run(["-w","0-spec","-w","1-kit","-w","fixtures/composition.spec",
    "--closure","ui-composition-checks","query",
    "package ui-composition-checks | select guarded_editor().unit.views[0]"])
  const projected=await page.evaluate(editor=>[
    {name:"One",category:{code:"history"}},{name:{label:"One"},category:"history"},
    {name:"  ",category:{code:{x:1}}},{name:"Book [object Object]",category:[1]},{}
  ].map(book=>{
    const {props}=surfaceProjection(editor,()=>book,(owner,key)=>owner?.[key])
    return [props.title,props.selected??null]
  }),editor)
  assert.deepEqual(projected,[["One","history"],["Edit book","history"],["Edit book",null],
    ["Edit book",null],["Edit book",null]])
  const invalid=await page.evaluate(()=>{
    const group=document.createElement("section")
    const raw=JSON.parse(new URLSearchParams("?genreIds=%5B%7B%7D%5D").get("genreIds"))
    let cleared=0
    const read=items=>bindFilterSelection(group,items,"Genres",()=>cleared++)
    const valid=read([false,0,"history"])
    const mixed=read([null,"valid"])
    const bad=read(raw)
    const reset=group.querySelector("button")
    const before=cleared
    reset.click()
    return {valid,mixed,bad,before,cleared,label:reset.textContent}
  })
  assert.deepEqual(invalid,{valid:[false,0,"history"],mixed:null,bad:null,before:0,cleared:1,
    label:"Clear invalid selection for Genres"})
  assert.equal(await filters.textContent(),"Filters (1 active)")
  assert.equal(await search.inputValue(),"read")
  assert.equal(await page.getByRole("combobox").count(),0)
  assert.equal(await filters.evaluate(b=>b.getAttribute("aria-controls").split(" ").filter(id=>document.getElementById(id)).length),2)
  await filters.focus()
  await key("Enter")
  assert(await active(genre))
  assert.equal(await genre.inputValue(),"A")
  await key("Tab")
  assert(await active(author))
  await author.selectOption("B")
  assert(await active(author))
  const both=page.url()
  assert.equal(new URL(both).search,"?q=read&genre=A&author=B")
  assert.equal(await filters.textContent(),"Filters (2 active)")
  await key("Escape")
  assert(await active(filters))
  await resize(768)
  assert(await active(genre))
  assert.equal(await filters.isVisible(),false)
  await resize(1280)
  assert.equal(await author.inputValue(),"B")
  await resize(375)
  assert(await active(filters))
  assert.equal(page.url(),both)
  await filters.click()
  await resize(768)
  await resize(375)
  await page.evaluate(()=>window.sortBooks())
  assert.equal(await genre.isVisible(),false,"Redraw must not reopen an old disclosure")
  await clear.click()
  assert(await active(clear))
  assert.equal(new URL(page.url()).search,"")
  assert.equal(await filters.textContent(),"Filters")
  await page.goBack()
  await frame()
  assert.equal(page.url(),both)
  assert.equal(await author.inputValue(),"B")
  assert.equal(await filters.textContent(),"Filters (2 active)")
  await page.goBack()
  await frame()
  assert.equal(page.url(),original)
  assert.equal(await filters.textContent(),"Filters (1 active)")
  assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),375)

  const row=id=>page.locator('tr[data-ui-path$="/'+id+'"]')
  const more=id=>row(id).getByRole("button",{name:"More actions"})
  const remove=page.getByRole("menuitem",{name:"Delete"})
  const log=()=>page.evaluate(()=>window.receipt)
  assert.equal(await button("Edit").count(),2)
  assert.equal(await button("Delete").count(),0)
  await more("b").focus()
  await key("Enter")
  assert(await active(remove))
  await key("Escape")
  assert(await active(more("b")))
  await more("a").click()
  await remove.click()
  await key("Escape")
  await frame()
  assert(await active(more("a")))
  await page.evaluate(()=>window.sortBooks())
  assert.equal(await page.locator("tr").first().getAttribute("data-ui-path"),"pages/books/list/rows/b")
  await more("b").focus()
  await key("ArrowDown")
  await key("Enter")
  await page.evaluate(()=>window.sortBooks())
  await button("Cancel").click()
  await frame()
  assert(await active(more("b")),"Restore the same row after replacement")
  assert.deepEqual(await log(),{asks:["a","b"],sends:[]})
  await more("b").click()
  await remove.click()
  await button("Confirm").click()
  await frame()
  assert.deepEqual(await log(),{asks:["a","b","b"],sends:[["library.Remove","b"]]})
  await more("a").click()
  await more("a").evaluate(t=>t.addEventListener("focus",()=>window.sortBooks(),{once:true}))
  await remove.click()
  assert.equal(await page.locator("dialog").isVisible(),false,"A detached row must not dispatch")
  assert.equal((await log()).asks.length,3)
  for (const width of [375,768,1280,1440]) {
    await resize(width)
    await page.evaluate(()=>{
      window.conditionalClear=true
      history.replaceState(null,"","?q=read")
      window.sortBooks()
    })
    await clear.focus()
    await key("Enter")
    assert.equal(await clear.count(),0)
    assert.equal(new URL(page.url()).search,"")
    assert(await active(width===375 ? filters : search),"Reset must retain focus at "+width)
  }
  await resize(375)
  await page.evaluate(()=>{
    const bar=document.createElement("section")
    document.querySelector("main").replaceChildren(bar)
    const values=[0,false,["a","b"],[],"   ",true]
    const fields=values.map((_,i)=>({node:document.createElement("input"),binds:["p"+i],pinned:i===5}))
    const get=path=>values[Number(path.slice(1))]
    bindFilters(bar,fields,{get,memory:new Map()},"facets")
  })
  assert.equal(await filters.textContent(),"Filters (2 active)")
  assert.equal(await page.getByRole("textbox").count(),1)
  await resize(1280)
  assert.equal(await filters.textContent(),"Filters")
  assert.equal(await page.getByRole("textbox").count(),4)
  await resize(375)
  await assert.rejects(page.evaluate(()=>{
    const group=document.createElement("div")
    group.innerHTML="<button>Edit</button><button>Remove</button>"
    window.bindRowActions(group,{label:{label:"Actions"}})
  }),/Expected a scalar display field/)
  await checkMenu(page,key,active)
}

async function checkMenu(page,key,active) {
  await page.evaluate(()=>{
    const group=document.createElement("div")
    group.id="items"
    group.innerHTML='<button>Edit</button><button aria-pressed="true">Pinned</button>'+
      '<button>Copy</button><button disabled>Print</button><button>Remove</button>'
    window.bindRowActions(group)
    document.querySelector("main").replaceChildren(group)
  })
  const trigger=page.locator("#items [aria-haspopup]")
  const choice=name=>page.getByRole("menuitem",{name})
  assert(await page.getByRole("button",{name:"Pinned"}).isVisible())
  await trigger.focus()
  for (const [k,name] of [["ArrowUp","Remove"],["ArrowDown","Copy"],["ArrowDown","Remove"],
    ["ArrowUp","Copy"],["ArrowUp","Remove"],["Home","Copy"],["End","Remove"]]) {
    await key(k)
    assert(await active(choice(name)),k+" should select "+name)
  }
  await key("Tab")
  assert(await active(page.locator("#outside")))
  await page.locator("#items").evaluate(n=>Object.assign(n.style,{position:"fixed",right:0,bottom:"12px"}))
  await trigger.click()
  const box=await page.getByRole("menu").boundingBox()
  assert(box && box.x>=0 && box.x+box.width<=375 && box.y>=0 && box.y+box.height<=720)
  assert(box.height>=44)
  await key("Escape")
  await page.locator("#items").evaluate(n=>n.removeAttribute("style"))
  await trigger.focus()
  await key("Space")
  assert(await active(choice("Copy")))
  await page.locator("#outside").click()
  assert(await active(page.locator("#outside")))
  assert.equal(await page.getByRole("menu").count(),0)
}
