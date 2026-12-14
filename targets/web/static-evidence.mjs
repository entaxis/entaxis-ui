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
    const initial=await node.evaluate(el=>{
      const name=el.getAttribute("aria-label") || (el.getAttribute("aria-labelledby")||"")
        .split(/\s+/).map(key=>document.getElementById(key)?.textContent||"").join(" ")
      if(!name.trim() || el.tabIndex!==0 ||
        !["auto","scroll"].includes(getComputedStyle(el).overflowX))return null
      el.focus({preventScroll:true})
      if(document.activeElement!==el)return null
      return {x:el.scrollLeft,rtl:getComputedStyle(el).direction==="rtl"}
    })
    if(!initial)return false
    const right=initial.rtl?initial.x<0:initial.x===0
    await page.keyboard.press(right?"ArrowRight":"ArrowLeft")
    try {
      await page.waitForFunction(({el,x,right})=>document.activeElement===el &&
        (right?el.scrollLeft>x:el.scrollLeft<x),{el:node,x:initial.x,right},{timeout:650})
      return true
    } catch {return false}
    finally {await node.evaluate((el,x)=>{el.blur();el.scrollTo({left:x,behavior:"instant"})},initial.x)}
  } finally {await node.dispose()}
}

// Capture proof only within the named active region. A still-hidden child
// never inherits visibility from a visible container.
export async function collect(page,elements,route,baseline) {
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
  return {widths,proofs,revealed,responsive,scrolled,active}
}
