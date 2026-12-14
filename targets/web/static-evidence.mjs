// Proof is tied to actual elements. No selector is an exemption. The unchanged page
// observation remains available for reviewing counts before any interaction.
import {strict as assert} from "node:assert"

export async function settled(page) {
  await page.evaluate(async()=>{
    await document.fonts.ready
    await new Promise(resolve=>requestAnimationFrame(resolve))
    const finite=document.getAnimations().filter(a=>a.playState==="running" &&
      Number.isFinite(a.effect?.getComputedTiming().endTime))
    if(finite.length)await Promise.allSettled(finite.map(a=>a.finished))
    await new Promise(resolve=>requestAnimationFrame(resolve))
  })
}

// Opening a tab or changing width may change visibility, never the positions used
// as evidence. Save references in the driver rather than writing to the document.
export async function identity(page) {
  return page.evaluateHandle(()=>Array.from(document.querySelectorAll("body,body *")))
}

async function verifyIdentity(elements) {
  assert(await elements.evaluate(before=>{
    const now=document.querySelectorAll("body,body *")
    return before.length===now.length && before.every((el,i)=>now[i]===el)
  }),"DOM changed during static review")
}

function members(elements,selector) {
  return elements.evaluate((nodes,s)=>nodes.flatMap((n,i)=>n.closest(s)?[i]:[]),selector)
}

// A focusable, named horizontal scrollport must actually accept keyboard input.
// Moving an ancestor or the document is not a successful check.
async function keyboard(page,elements,index) {
  if(index<0)return false
  const node=await elements.evaluateHandle((nodes,i)=>nodes[i],index)
  try {
    const initial=await elements.evaluate((nodes,index)=>{
      const el=nodes[index],previous=nodes.indexOf(document.activeElement)
      const name=el.getAttribute("aria-label") || (el.getAttribute("aria-labelledby")||"")
        .split(/\s+/).map(key=>document.getElementById(key)?.textContent||"").join(" ")
      if(!name.trim() || el.tabIndex!==0 ||
        !["auto","scroll"].includes(getComputedStyle(el).overflowX))return null
      el.focus({preventScroll:true})
      if(document.activeElement!==el)return null
      return {previous,x:el.scrollLeft,rtl:getComputedStyle(el).direction==="rtl"}
    },index)
    if(!initial)return false
    const right=initial.rtl?initial.x<0:initial.x===0
    await page.keyboard.press(right?"ArrowRight":"ArrowLeft")
    try {
      await page.waitForFunction(({el,x,right})=>document.activeElement===el &&
        (right?el.scrollLeft>x:el.scrollLeft<x),{el:node,x:initial.x,right},{timeout:650})
      return true
    } catch {return false}
    finally {
      // Undo only the observer's own focus change. A lost focus remains lost.
      await elements.evaluate((nodes,{index,x,previous})=>{
        const el=nodes[index]
        el.scrollTo({left:x,behavior:"instant"})
        if(document.activeElement===el && index!==previous) {
          if(previous>0)nodes[previous].focus({preventScroll:true})
          else el.blur()
        }
      },{index,...initial})
    }
  } finally {await node.dispose()}
}

// Project references to document positions in the browser. IDs, fragment text,
// labels, values and selectors never enter the derived plan.
function inventory(nodes) {
  const indexes=new Map(nodes.map((n,i)=>[n,i]))
  const ids=new Map()
  for(const node of document.querySelectorAll("[id]"))if(node.id)
    ids.set(node.id,ids.has(node.id)?null:node)
  const controls=[]
  for(const [site,el] of nodes.entries()) {
    if(!el.matches("summary,button,input,textarea,select,[role=button],[role=tab],a[href^='#'],[tabindex][aria-describedby]") ||
      el.closest("[hidden],[inert],[aria-hidden=true]") || el.matches(":disabled,[aria-disabled=true]") ||
      !el.getClientRects().length || !el.checkVisibility({visibilityProperty:true}))continue
    let target,local=false,role="other"
    const ref=ids.get(el.getAttribute("aria-controls"))
    const tip=ids.get(el.getAttribute("aria-describedby"))
    const button=el.matches("button[type=button]")
    if(el.matches("details:not([open]) > summary:first-of-type")) {
      role="summary"
      target=el.parentElement
      local=true
    } else if(el instanceof HTMLAnchorElement && el.matches("a[href^='#']")) {
      role=el.matches("[role=tab]")?"tab":"anchor"
      const url=new URL(el.href)
      const same=url.href.split("#")[0]===location.href.split("#")[0]
      local=same && !el.matches("[target],[download],[ping]") && !document.querySelector("base[target]")
      try {target=ids.get(decodeURIComponent(url.hash.slice(1)))} catch {}
      if(el.hasAttribute("aria-controls") && target!==ref)target=null
    } else if(button && el.matches("[role=tab]")) {
      role="tab"
      target=ref
      local=true
    } else if(button && el.matches("[aria-expanded=false][aria-controls]")) {
      role="expand"
      target=ref
      local=true
    } else if(tip?.matches("[role=tooltip]")) {
      role="tooltip"
      target=tip
      local=true
    }
    const bound=target!==el && indexes.has(target)
    controls.push({site,role,local,bound,target:bound?indexes.get(target):-1})
  }
  return controls
}

// Each supported witness starts in an independent document. Focus must actually
// land on the trigger before a key is sent, even for a focus-only anchor.
async function exercise(page,nodes,step,control,baseline) {
  const {site,kind}=step
  const {target,role}=control
  const locator=await nodes.evaluateHandle((all,i)=>all[i],site)
  const original=page.url()
  const proof={...step,target,violations:0,shown:[],scrolled:[],flags:[],controls:[]}
  const scope=await nodes.evaluate((all,{site,target})=>{
    const trigger=[],region=[]
    all.forEach((n,i)=>{
      if(all[site].contains(n))trigger.push(i)
      if(all[target].contains(n))region.push(i)
    })
    const panel=all[target]
    return {trigger,region,visible:!!panel.getClientRects().length &&
      panel.checkVisibility({opacityProperty:true,visibilityProperty:true})}
  },{site,target})
  const shown=new Set(baseline.shown),trigger=new Set(scope.trigger)
  const expected=new Set([...scope.trigger,...scope.region])
  const before=new Map(baseline.findings.map(f=>[f.position+"/"+f.measure,f.value]))
  const checked=async focus=>{
    await settled(page)
    // Let a disclosure finish announcing its contents before sampling or closing.
    // Check element identity in the same browser turn as the measurements.
    const panel=!focus && kind==="disclosure" ? target : -1
    if(panel>=0) {
      await page.waitForFunction(({all,i})=>!all[i].matches('[aria-busy="true"],:has([aria-busy="true"])'),
        {all:nodes,i:panel})
      await settled(page)
    }
    const obs=await page.evaluate(globalThis.readObservation,
      {trace:true,initial:nodes,panel,interactiveAt:baseline.interactiveAt})
    const within=focus?trigger:expected
    for(const pos of obs.shown)if(within.has(pos))proof.shown.push(pos)
    if(focus && !obs.shown.includes(site))proof.violations++
    for (const f of obs.findings) {
      const {measure,position}=f
      if(position>=0 && !within.has(position))continue
      // Arrival flags have their own obligations. Inspect every new or worse
      // occurrence, including text only exposed while the trigger has focus.
      if(before.get(position+"/"+measure)>=f.value)continue
      if(measure==="hidden" && role==="summary" && trigger.has(position) &&
        shown.has(position) && position!==site && obs.shown.some(i=>trigger.has(i) && !shown.has(i)))continue
      proof.flags.push(position < -1 ? {...f,position:site+"/"+position} : f)
      if(measure==="overflow" && await keyboard(page,nodes,position))proof.scrolled.push(position)
      else proof.violations++
    }
    if(!focus)proof.controls.push(...obs.components.filter(n=>n.measures.controls))
    return obs
  }
  await locator.evaluate(el=>el.focus({preventScroll:true}))
  if(!(await locator.evaluate(el=>document.activeElement===el))) {
    proof.violations++
    return proof
  }
  if(kind!=="focus") {
    await checked(true)
    if(!(await locator.evaluate(el=>document.activeElement===el))) {
      proof.violations++
      return proof
    }
    await page.keyboard.press("Enter")
  }
  await checked(false)
  const valid=await nodes.evaluate((all,{site,target,role})=>{
    const el=all[site],panel=all[target]
    if(!panel.getClientRects().length || !panel.checkVisibility({opacityProperty:true,visibilityProperty:true}))return false
    if(el.matches("a") && location.hash!==el.hash)return false
    if(role==="tab" && el.hasAttribute("aria-selected"))return el.getAttribute("aria-selected")==="true"
    if(role==="summary")return panel.open
    if(role==="expand")return el.getAttribute("aria-expanded")==="true"
    if(role==="tooltip")return document.activeElement===el
    return true
  },control)
  if(!valid)proof.violations++
  if(valid && kind==="disclosure") {
    // ElementHandle.press would restore lost focus before sending the key.
    // A disclosure retains focus on its trigger or moves it into the panel.
    const close=await nodes.evaluate((all,{site,target})=>
      document.activeElement===all[site]?"Enter":
        all[target].contains(document.activeElement)?"Escape":null,control)
    if(close)await page.keyboard.press(close)
    const restored=await checked(false)
    const closed=await nodes.evaluate((all,{site,target,role})=>{
      const el=all[site],panel=all[target]
      if(document.activeElement!==el)return false
      if(role==="summary")return !panel.open
      return el.getAttribute("aria-expanded")==="false" && (!panel.getClientRects().length ||
        !panel.checkVisibility({opacityProperty:true,visibilityProperty:true}))
    },control)
    const now=new Set(restored.shown)
    if(!close || !closed || role==="expand" && scope.visible ||
        scope.region.some(i=>shown.has(i)!==now.has(i)))proof.violations++
  }
  assert(page.url().split("#")[0]===original,"Interaction changed the route")
  return proof
}

export async function explore(elements,derive,visit,baseline) {
  const controls=await elements.evaluate(inventory)
  const {steps,planned,unsupported,limit}=derive(controls.map(({target,...facts})=>facts))
  const run=step=>visit(async(page,nodes)=>{
    const index=controls.findIndex(control=>control.site===step.site)
    assert(index>=0 && controls[index].local && controls[index].bound,"Unknown interaction")
    assert.deepEqual((await nodes.evaluate(inventory))[index],controls[index],"Interaction target changed")
    return exercise(page,nodes,step,controls[index],baseline)
  })
  // Two isolated contexts at a time, retaining plan order regardless of timing.
  const results=[]
  for(let i=0;i<steps.length;i+=2)
    results.push(...await Promise.all(steps.slice(i,i+2).map(run)))
  return {planned,unsupported,limit,results}
}

// Capture proof only within the named active region. A still-hidden child
// never inherits visibility from a visible container.
export async function collect(page,elements,route,baseline,automatic) {
  const revealed=new Map(),responsive=new Set(),proofs=[],active=[]
  const mark=(positions,kind)=>{for(const pos of positions)revealed.set(pos,kind)}
  const widths=[]
  for(const {wide,narrow} of route.responsive??[]) {
    const branches=await elements.evaluate((nodes,{wide,narrow})=>{
      const query=s=>[...document.querySelectorAll(s)].map(el=>({
        i:nodes.indexOf(el),on:el.checkVisibility({opacityProperty:true,visibilityProperty:true}) &&
          el.getClientRects().length>0,details:el.matches("details:not([open])")
      }))
      return {wide:query(wide),narrow:query(narrow)}
    },{wide,narrow})
    const {wide:w,narrow:n}=branches
    assert(w.length && w.length===n.length && w.every((b,i)=>b.i!==n[i].i && (b.on||n[i].on)),
      "Missing responsive alternative")
    widths.push({wide:w.map(x=>x.on),narrow:n.map(x=>x.on)})
    for (const i of await members(elements,[wide,narrow].join(",")))responsive.add(i)
    mark(baseline.shown.filter(i=>responsive.has(i)),"responsive")
    for(const entry of n.filter(x=>x.on && x.details)) {
      const summary=await elements.evaluateHandle((nodes,i)=>nodes[i].querySelector(":scope > summary"),entry.i)
      try {
        await summary.asElement().press("Enter")
        assert(await summary.evaluate(el=>el.parentElement.open),"Responsive alternative did not open")
        await settled(page)
        const extra=await page.evaluate(globalThis.readObservation,{trace:true})
        const within=await elements.evaluate((nodes,i)=>nodes.flatMap((n,j)=>nodes[i].contains(n)?[j]:[]),entry.i)
        const inside=new Set(within)
        mark(extra.shown.filter(i=>inside.has(i)),"responsive")
        active.push(...extra.findings.filter(f=>inside.has(f.position)))
        await summary.asElement().press("Enter")
        assert(await summary.evaluate(el=>!el.parentElement.open),"Responsive alternative did not close")
      } finally {await summary.dispose()}
    }
  }

  for(const {trigger,region} of route.focus??[]) {
    // Observe while the trigger still has focus. A region can be entirely
    // absent from the exposed text on arrival and after blur.
    const controls=await page.locator(trigger).all()
    const scope=new Set(await members(elements,region)),shown=new Set()
    assert(controls.length && scope.size,"Missing focus overlay")
    let focused=0
    for(const control of controls) {
      const acquired=await control.evaluate(el=>{
        if(!el.getClientRects().length || !el.checkVisibility({opacityProperty:true,visibilityProperty:true}))return false
        el.focus({preventScroll:true})
        return document.activeElement===el
      })
      if(!acquired)continue
      try {
        focused++
        await settled(page)
        await verifyIdentity(elements)
        const next=await page.evaluate(globalThis.readObservation,{trace:true})
        for(const pos of next.shown)if(scope.has(pos))shown.add(pos)
        active.push(...next.findings.filter(f=>scope.has(f.position) && f.measure!=="hidden"))
      } finally {await control.blur()}
    }
    proofs.push({kind:"focus",activated:focused,revealed:shown.size})
    mark(shown,"focus")
  }
  for(const {trigger,closed,open} of route.disclosures??[]) {
    const count=await page.locator(trigger).count()
    assert(count,"Missing disclosure control")
    // Batch the native toggles, then verify every pair, including repeated labels.
    const labels=async expanded=>elements.evaluate((nodes,{trigger,closed,open,expanded})=>{
      const controls=[...document.querySelectorAll(trigger)]
      const result=[]
      const visible=n=>n.getClientRects().length && n.checkVisibility({opacityProperty:true,visibilityProperty:true})
      for(const summary of controls) {
        const [front,back]=[closed,open].map(sel=>summary.querySelectorAll(sel))
        if(!summary.matches("details > summary") || !visible(summary) ||
          summary.parentElement.open!==expanded || front.length!==1 || back.length!==1 ||
          !!visible(front[0])===expanded || !!visible(back[0])!==expanded)return null
        const current=(expanded?back:front)[0]
        for (const n of [current,...current.querySelectorAll("*")])if(visible(n))result.push(nodes.indexOf(n))
      }
      return result
    },{trigger,closed,open,expanded})
    assert(await labels(false),"Invalid resting disclosure")
    const toggle=()=>page.locator(trigger).evaluateAll(controls=>controls.forEach(el=>el.click()))
    await toggle()
    await settled(page)
    const expanded=await labels(true)
    assert(expanded,"Invalid active disclosure")
    mark(expanded,"disclosure")
    const next=await page.evaluate(globalThis.readObservation,{trace:true})
    const scope=new Set(await elements.evaluate((nodes,trigger)=>{
      const parents=new Set([...document.querySelectorAll(trigger)].map(el=>el.parentElement))
      return nodes.flatMap((n,i)=>parents.has(n.closest("details"))?[i]:[])
    },trigger))
    // The independently verified label is the one sibling allowed to be inactive.
    const off=new Set(await elements.evaluate((nodes,{trigger,closed})=>{
      const labels=[...document.querySelectorAll(trigger)].map(n=>n.querySelector(closed))
      return nodes.flatMap((n,i)=>labels.some(el=>el.contains(n))?[i]:[])
    },{trigger,closed}))
    active.push(...next.findings.filter(f=>scope.has(f.position) && !off.has(f.position)))
    await toggle()
    await settled(page)
    assert(await labels(false),"Disclosure did not restore")
    proofs.push({kind:"disclosure",activated:count,revealed:expanded.length})
  }

  const states=[...(route.states??[])]
  if(route.tabs) {
    const regions=await page.locator(route.tabs).evaluateAll(nodes=>nodes.map(n=> {
      const hash=n.getAttribute("href")
      const id=n.getAttribute("aria-controls")
      if(id)return "#"+CSS.escape(id)
      return hash?.startsWith("#") && hash.length>1 ? "#"+CSS.escape(decodeURIComponent(hash.slice(1))) : null
    }))
    assert(regions.length && regions.every(Boolean) && new Set(regions).size===regions.length,"Invalid tab targets")
    regions.forEach((region,i)=>states.push({region,button:page.locator(route.tabs).nth(i)}))
  }
  const scrolled=new Set()
  async function proveScroll(rows) {
    for(const {measure,position} of rows)if(measure==="overflow" && !scrolled.has(position) &&
        await keyboard(page,elements,position))scrolled.add(position)
  }
  await proveScroll(baseline.findings)
  for(const {trigger,button,region} of states) {
    const target=page.locator(region)
    assert(await target.count()===1,"Missing or ambiguous target")
    const control=button??page.locator(trigger)
    assert(await control.count()===1 && await control.isVisible(),"Missing or ambiguous trigger")
    const original=new URL(page.url())
    const href=await control.getAttribute("href")
    await control.press("Enter")
    await settled(page)
    const now=new URL(page.url())
    assert(original.origin===now.origin && original.pathname===now.pathname &&
      original.search===now.search && (!href?.startsWith("#") || now.hash===new URL(href,original).hash) &&
      await target.isVisible(),"Activation did not reveal the target")
    await verifyIdentity(elements)
    const scope=new Set(await members(elements,region))
    const next=await page.evaluate(globalThis.readObservation,{trace:true})
    const shown=next.shown.filter(i=>scope.has(i))
    mark(shown,"activation")
    const flags=next.findings.filter(f=>scope.has(f.position))
    await proveScroll(flags)
    active.push(...flags)
    proofs.push({kind:"activation",activated:1,revealed:shown.length})
  }
  await verifyIdentity(elements)
  for(const step of automatic?.results??[]) {
    mark(step.shown,step.kind)
    for(const pos of step.scrolled)scrolled.add(pos)
    active.push(...step.flags)
  }
  return {widths,proofs,revealed,responsive,scrolled,active,automatic}
}
