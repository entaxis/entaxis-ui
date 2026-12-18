// Proof is tied to actual elements. No selector is an exemption. The unchanged page
// observation remains available for reviewing counts before any interaction.
import {strict as assert} from "node:assert"
import {createHash} from "node:crypto"

// A page can advance on its own clock: a step every 1.7 s after Play, a rotating panel.
// While the observer settles, measures and fingerprints a page, the page's setTimeout and
// setInterval callbacks wait and run in order afterwards. Then every reading sees the state the
// last gesture left, whatever the load. Outside an inspection the page's timers run unchanged.
// requestAnimationFrame is not held: the observer's own frame waits and Playwright's polling
// run on the page's frames in the same world.
export function timerHold() {
  const key=Symbol.for("entaxis-ui.observer.hold")
  if(Object.hasOwn(globalThis,key))return
  const native={setTimeout,clearTimeout,setInterval,clearInterval}
  const due=new Map(),moved=new Map()
  let depth=0
  const schedule=(start,callback,delay,args)=>{
    if(typeof callback!=="function")return start.call(globalThis,callback,delay,...args)
    const id=start.call(globalThis,()=>{
      const run=()=>callback.apply(globalThis,args)
      if(depth)due.set(id,run)
      else run()
    },delay)
    return id
  }
  const clear=stop=>id=>{
    stop.call(globalThis,id)
    due.delete(id)
    if(moved.has(id))native.clearTimeout.call(globalThis,moved.get(id))
    moved.delete(id)
  }
  globalThis.setTimeout=(callback,delay,...args)=>schedule(native.setTimeout,callback,delay,args)
  globalThis.setInterval=(callback,delay,...args)=>schedule(native.setInterval,callback,delay,args)
  globalThis.clearTimeout=clear(native.clearTimeout)
  globalThis.clearInterval=clear(native.clearInterval)
  Object.defineProperty(globalThis,key,{value:{
    hold:()=>{depth++},
    release:()=>{
      if(!depth || --depth)return
      for(const [id,run] of due)moved.set(id,native.setTimeout.call(globalThis,()=>{moved.delete(id);run()},0))
      due.clear()
    }
  }})
}

// Holds nest. The last release runs the callbacks that came due, in the order they came due.
export async function hold(page,on) {
  await page.evaluate(on=>globalThis[Symbol.for("entaxis-ui.observer.hold")]?.[on?"hold":"release"](),on)
}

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
// Moving an ancestor or the document is not a successful check. 40 frames are the
// former 650 ms at 60 frames a second.
const scrollFrames=40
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
      // The key's default action moves the scrollport within the frames rendered after its
      // dispatch, also when it animates. Count frames, not milliseconds: a loaded machine
      // renders them later, never fewer, so the answer does not depend on the load.
      return await node.evaluate(async(el,{x,right,frames})=>{
        const moved=()=>document.activeElement===el && (right?el.scrollLeft>x:el.scrollLeft<x)
        for(let n=0;n<frames && !moved();n++)await new Promise(requestAnimationFrame)
        return moved()
      },{x:initial.x,right,frames:scrollFrames})
    } finally {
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
  const controls=[],wide=[]
  const shown=el=>el?.getClientRects().length && el.checkVisibility({opacityProperty:true,visibilityProperty:true})
  // Keep the native keyboard cycle in document order. A kit tab must also
  // reveal its own panel. A shared editor has one labelled radio per file.
  const tabs=new Map()
  const groups=new Map()
  for(const el of document.querySelectorAll("input[type=radio]")) {
    if(el.form || !el.name)continue
    if(!groups.has(el.name))groups.set(el.name,[])
    groups.get(el.name).push(el)
  }
  for(const buttons of groups.values()) {
    if(buttons.length<2 || buttons.length>64)continue
    const initial=buttons.findIndex(b=>b.checked)
    if(initial<0)continue
    const group=buttons[initial].closest("fieldset.kit-tabs")
    const panels=group?.querySelectorAll(":scope > .kit-panel").length
    if(panels && panels!==buttons.length)continue
    const entries=buttons.map(b=>{
      if(b.closest("fieldset.kit-tabs")!==group || !indexes.has(b) || b.tabIndex<0 ||
          b.matches(":disabled,[aria-disabled=true],[form],[role],[aria-controls]") ||
          b.closest("[hidden],[aria-hidden=true],[inert]") || !b.getClientRects().length)return null
      const label=b.labels.length===1 && b.labels[0],panel=label?.nextElementSibling
      if(!label || label.control!==b || !shown(label))return null
      if(panels && (b.parentElement!==group || label!==b.nextElementSibling ||
          !panel?.matches(".kit-panel") || !!shown(panel)!==b.checked))return null
      return {site:indexes.get(b),label:indexes.get(label),target:indexes.get(panels?panel:b),
        role:panels?"radio-tab":"radio-choice"}
    })
    if(entries.every(Boolean)) {
      // Include a full cycle back to the selected tab. A cancelled key must
      // not pass merely because the requested tab was already selected.
      const cycle=[...entries.slice(initial+1),...entries.slice(0,initial+1)]
      const moves=[]
      for(const entry of cycle) {
        moves.push(entry.site)
        tabs.set(entry.site,{...entry,start:entries[initial].site,moves:[...moves]})
      }
    }
  }
  for(const [site,el] of nodes.entries()) {
    if(!el.matches("summary,button,input,textarea,select,[role=button],[role=tab],a[href^='#'],[tabindex][aria-describedby]") ||
      el.closest("[hidden],[inert],[aria-hidden=true]") || el.matches(":disabled,[aria-disabled=true]"))continue
    let target,local=false,role="other"
    const ref=ids.get(el.getAttribute("aria-controls"))
    const tip=ids.get(el.getAttribute("aria-describedby"))
    const button=el.matches("button[type=button]")
    const summary=el.matches("details:not([open]) > summary:first-of-type")
    if(!el.getClientRects().length || !el.checkVisibility({visibilityProperty:true})) {
      // Only a matching narrow-mode keyboard witness can prove that this
      // collapsed trigger has an independently reachable wide layout.
      if(summary && !el.parentElement.getClientRects().length && shown(ref) &&
          !el.parentElement.contains(ref))wide.push(site)
      continue
    }
    if(tabs.has(site)) {
      controls.push({...tabs.get(site),local:true,bound:true})
      continue
    }
    if(summary) {
      const controlled=el.hasAttribute("aria-controls")
      role=controlled?"controlled-summary":"summary"
      target=controlled?ref:el.parentElement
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
    } else if(!el.form && !el.matches("[form],[role],[readonly],[aria-readonly=true]") && el.tabIndex>=0) {
      // The control itself is the observable target of a reversible native
      // edit. Never infer a command from a caption or click an unknown button.
      if(button && ref && ref!==el && shown(ref) && !el.matches("[formaction],[popovertarget],[commandfor]")) {
        const action=el.getAttribute("data-ui-action")
        const editor=ref.matches("textarea:not(:disabled,[form],[readonly],[aria-readonly=true])") &&
          !ref.form && !ref.closest("[hidden],[inert],[aria-hidden=true]") && ref.tabIndex>=0
        const scope=ref.contains(el) && ref.getAttribute("aria-busy")==="false"
        const cursor=scope && /^\d+$/.test(ref.dataset.turn) && Number.isSafeInteger(Number(ref.dataset.turn))
        const advance=cursor && [...ref.querySelectorAll('button[data-ui-action="advance"][type=button]')]
          .filter(b=>!b.form && !b.matches(":disabled,[form],[role],[aria-disabled=true],[formaction],[popovertarget],[commandfor]") &&
            !b.closest("[hidden],[inert],[aria-hidden=true]") && b.tabIndex>=0 &&
            b.getAttribute("aria-controls")===ref.id && shown(b))
        if(action==="reset" && editor && (ref.maxLength<0 || ref.value.length<ref.maxLength) ||
            action==="download" && editor ||
            action==="refresh" && scope && ref.dataset.state==="ready" && ref.querySelector('output,[data-ui-output="true"]') ||
            action==="play" && cursor && el.getAttribute("aria-pressed")==="false" ||
            action==="advance" && cursor ||
            action==="restart" && cursor && advance.length===1) {
          controls.push({site,role:"local-"+action,target:indexes.get(ref),bound:true,local:true,
            prepare:action==="restart"?indexes.get(advance[0]):undefined})
          continue
        }
      } else if(!el.hasAttribute("aria-controls")) {
        if(el.matches("textarea") && (el.maxLength<0 || el.value.length<el.maxLength))role="textarea"
        if(el.matches("select:not([multiple])") && el.size<=1 && el.selectedIndex>=0 &&
            el.options[el.selectedIndex].matches(":enabled:not([hidden])") &&
            el.querySelectorAll("option:enabled:not([hidden])").length>=2)role="select-one"
        if(el.matches("input[type=number][min][max]") && el.validity.valid &&
            Number.isFinite(el.valueAsNumber) && el.step!=="any" && el.min && el.max &&
            Number(el.max)-Number(el.min)>=(Number(el.step)||1))role="number"
        if(role!=="other") {
          controls.push({site,role,local:true,bound:true,target:site})
          continue
        }
      }
    }
    const bound=target!==el && indexes.has(target)
    controls.push({site,role,local,bound,target:bound?indexes.get(target):-1})
  }
  return {controls,wide}
}

// CSS can change an unsupported control without changing its bounding box.
// Compare the rendered label, icons and native labels as part of the target.
// Only geometry and transient hashes leave the page. A changed custom property
// counts only through properties actually using that value.
async function appearance(nodes,interactiveAt) {
  const signatures=await nodes.evaluate((all,sites)=>{
    const encoder=new TextEncoder()
    const resolved=style=>[...style].filter(k=>!k.startsWith("--")).map(k=>style.getPropertyValue(k))
    const fingerprint=async parts=>{
      const hash=await crypto.subtle.digest("SHA-256",encoder.encode(JSON.stringify(parts)))
      return [...new Uint8Array(hash)].join(",")
    }
    const record=async site=>{
      const el=all[site]
      const bounds=el.getBoundingClientRect()
      const parts=[],positions=[],meaning=[]
      const referenced=id=>document.getElementById(id)?.textContent
      for(const root of [el,...(el.labels??[])]) {
        const labels=(root.getAttribute("aria-labelledby")||"").split(/\s+/).filter(Boolean)
        meaning.push([root.textContent,root.getAttribute("aria-label"),labels.map(referenced),
          root.title,root.alt,root.placeholder,root.href,root.target,root.form?.action,root.formAction,
          root.type,root.getAttribute("role"),root.getAttribute("aria-controls")])
        if(root instanceof HTMLInputElement && ["submit","button","reset"].includes(root.type))
          meaning.push(root.value)
        if(root instanceof HTMLSelectElement)
          meaning.push([...root.options].map(o=>[o.label,o.selected,o.disabled,o.value]))
        const top=root.getBoundingClientRect().top
        positions.push(top+scrollY)
        for(const node of [root,...root.querySelectorAll("*")]) {
          if(node!==root && !node.getClientRects().length)continue
          const box=node.getBoundingClientRect(),style=getComputedStyle(node)
          parts.push([box.left+scrollX,box.top-top,box.width,box.height,resolved(style)])
          if(node!==root)meaning.push([node.alt,node.getAttribute("aria-label"),node.title])
          for(const pseudo of ["::before","::after"]) {
            const generated=getComputedStyle(node,pseudo)
            if(generated.content!=="none" && generated.content!=="normal")parts.push([pseudo,resolved(generated)])
          }
        }
      }
      return [site,{signature:await fingerprint(parts),meaning:await fingerprint(meaning),positions,
        size:[Math.round(bounds.width),Math.round(bounds.height)]}]
    }
    // Include visible controls which are unsafe to activate, even ordinary outbound links.
    return Promise.all(sites.filter(site=>all[site].getClientRects().length).map(record))
  },Object.keys(interactiveAt).map(Number))
  return new Map(signatures)
}

// Keep editor contents and native values inside the disposable document.
// Only the key to press and boolean assertions cross the browser boundary.
function localState(all,{site,target,kind}) {
  const el=all[site], result=all[target], root=el.closest("[aria-busy]")??result
  const position=()=>/^\d+$/.test(result.dataset.turn) && Number.isSafeInteger(Number(result.dataset.turn)) ?
    Number(result.dataset.turn) : null
  const text=result.value, turn=position()
  let forward,reverse,changed,restored
  if(kind==="choose") {
    const options=[...el.options].filter(n=>n.matches(":enabled:not([hidden])"))
    const selected=el.selectedOptions[0], i=options.indexOf(selected)
    const next=options[i+1]??options[i-1]
    forward=i+1<options.length?"ArrowDown":"ArrowUp"
    reverse=forward==="ArrowUp"?"ArrowDown":"ArrowUp"
    changed=()=>el.selectedOptions[0]===next
    restored=()=>el.selectedOptions[0]===selected
  } else if(kind==="spin") {
    const probe=el.cloneNode(), initial=el.valueAsNumber
    probe.stepUp()
    if(probe.valueAsNumber>initial) {
      forward="ArrowUp";reverse="ArrowDown"
    } else {
      probe.stepDown()
      forward="ArrowDown";reverse="ArrowUp"
    }
    changed=()=>el.validity.valid && el.valueAsNumber!==initial && el.valueAsNumber===probe.valueAsNumber
    restored=()=>el.valueAsNumber===initial
  } else if(kind==="edit" || kind==="reset") {
    forward="Space";reverse="Backspace"
    changed=()=>result.value===text+" "
    restored=()=>result.value===text
  }
  // A refresh may produce identical content. Require actual work followed by
  // a successful idle state, even if it completes in the same event turn.
  const ready=root.dataset.state==="ready"
  let busy=false,updated=false
  if(kind==="refresh") new MutationObserver(records=>{
    for (const r of records) {
      if(r.target===result && r.attributeName==="aria-busy" && r.oldValue==="true")busy=true
      if(r.type==="childList" && r.target.closest('output,[data-ui-output="true"]'))updated=true
    }
  }).observe(result,{subtree:true,childList:true,attributes:true,attributeFilter:["aria-busy"],attributeOldValue:true})
  const pressed=()=>el.getAttribute("aria-pressed")
  const recovered=()=>!ready || root.dataset.state==="ready"
  let stopping
  return {forward,reverse,changed,restored,
    focus:i=>{all[i].focus({preventScroll:true});return document.activeElement===all[i]},
    active:i=>document.activeElement===all[i],
    selected:i=>document.activeElement===all[i] && all[i].checked,
    idle:()=>!root.matches('[aria-busy="true"],:has([aria-busy="true"])'),
    recovered,
    end:()=>result.setSelectionRange(text.length,text.length),
    digest:async()=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",new TextEncoder().encode(text)))),
    download:()=>result.value===text,
    advance:()=>position()===turn+1,
    play:()=>position()>turn && pressed()==="true",
    pause:()=>{stopping=position()},
    paused:()=>stopping>turn && position()===stopping && pressed()==="false",
    restart:()=>position()===turn && recovered(),
    refresh:()=>busy && updated && result.dataset.state==="ready" && result.getAttribute("aria-busy")==="false"}
}

// Keep only a digest in the harness. A download must be produced in the
// same document, contain the bound editor bytes and leave no saved file.
async function saveLocal(page,state) {
  const expected=await state.evaluate(s=>s.digest())
  const pending=page.waitForEvent("download",{timeout:2000}).catch(()=>null)
  await page.keyboard.press("Enter")
  const file=await pending
  if(!file)return false
  try {
    const url=new URL(file.url())
    if(url.protocol!=="blob:" || url.origin!==new URL(page.url()).origin || await file.failure())return false
    const hash=createHash("sha256")
    for await(const chunk of await file.createReadStream())hash.update(chunk)
    return hash.digest().equals(Buffer.from(expected))
  } finally {await file.delete()}
}

async function exerciseLocal(page,nodes,step,control,inspect,onAction) {
  const {site,kind}=step
  const state=await nodes.evaluateHandle(localState,{...control,kind})
  const active=i=>state.evaluate((s,i)=>s.active(i),i)
  const press=async(key,i=site)=>{
    if(!await active(i))return false
    await page.keyboard.press(key)
    await page.waitForFunction(s=>s.idle(),state)
    return active(i)
  }
  // A transient selection or a focus that disappears on the next frame
  // cannot prove either the activation or the return to the initial value.
  const read=async(effect,i=site)=>{
    await inspect(false)
    return state.evaluate((s,{effect,i})=>s.idle() && s.active(i) && s[effect](i),{effect,i})
  }
  const witness=async effect=>{
    if(!await read(effect))return false
    await onAction?.(page,step)
    return true
  }
  if(kind==="choice") {
    const order=[control.start,...control.moves]
    const move=async(key,i)=>{
      await page.keyboard.press(key)
      await page.waitForFunction(s=>s.idle(),state)
      return state.evaluate((s,i)=>s.selected(i),i)
    }
    for(const i of control.moves)if(!await move("ArrowDown",i))return false
    if(!await witness("selected"))return false
    if(site!==control.start) {
      for(const i of order.slice(0,-1).reverse())if(!await move("ArrowUp",i))return false
      return read("selected",control.start)
    }
    return true
  }
  if(kind==="edit" || kind==="reset") {
    if(!await state.evaluate((s,i)=>s.focus(i),control.target))return false
    await state.evaluate(s=>s.end())
  }
  if(["choose","spin","edit","reset"].includes(kind)) {
    const {forward,reverse}=await state.evaluate(({forward,reverse})=>({forward,reverse}))
    if(!await press(forward,control.target))return false
    if(kind==="reset") {
      if(!await read("changed",control.target) || !await state.evaluate((s,i)=>s.focus(i),site) ||
          !await press("Enter"))return false
      return await witness("restored") && state.evaluate(s=>s.recovered())
    }
    if(!await witness("changed") || kind!=="edit" && !await state.evaluate(s=>s.recovered()))return false
    if(!await press(reverse) || !await read("restored"))return false
    return kind==="edit" || state.evaluate(s=>s.recovered())
  }
  if(kind==="restart") {
    const i=control.prepare
    if(!await state.evaluate((s,i)=>s.focus(i),i) || !await press("Enter",i) ||
        !await read("advance",i))return false
    if(!await state.evaluate((s,i)=>s.focus(i),site))return false
  }
  if(kind==="download")return await saveLocal(page,state) && witness("download")
  if(kind!=="play")return await press("Enter") && witness(kind)
  // A playing control advances on the page's clock. Hold the page's timers from the frame in
  // which the first step has rendered until Pause has been read, so one step separates Play
  // and Pause at any load.
  if(!await active(site))return false
  await page.keyboard.press("Enter")
  await page.waitForFunction(s=>s.idle() && (globalThis[Symbol.for("entaxis-ui.observer.hold")]?.hold(),true),state)
  try {
    if(!await active(site) || !await witness("play"))return false
    await state.evaluate(s=>s.pause())
    return await press("Enter") && read("paused")
  } finally {await hold(page,false)}
}

// Each supported witness starts in an independent document. Focus must actually
// land on the trigger before a key is sent, even for a focus-only anchor.
async function exercise(page,nodes,step,control,baseline,onAction,compare) {
  const {site,kind}=step
  const {target,role}=control
  const radio=role==="radio-tab"
  const local=!["tab","fragment","focus","disclosure"].includes(kind)
  const locator=await nodes.evaluateHandle((all,i)=>all[i],control.start??site)
  const original=page.url()
  const proof={...step,target,violations:0,shown:[],scrolled:[],flags:[],appearances:[]}
  const scope=await nodes.evaluate((all,{site,target,label,local})=>{
    const trigger=[],region=[],outputs=[]
    const root=local?all[site].closest("[aria-busy]"):null
    all.forEach((n,i)=>{
      if(all[site].contains(n) || all[label]?.contains(n))trigger.push(i)
      if(all[target].contains(n) || root?.contains(n))region.push(i)
      if(root && root.contains(n) && n.matches('[data-ui-output="true"]'))
        outputs.push([i,n.querySelectorAll("*").length])
    })
    const panel=all[target]
    return {trigger,region,outputs,visible:!!panel.getClientRects().length &&
      panel.checkVisibility({opacityProperty:true,visibilityProperty:true})}
  },{...control,local})
  for(const [start,count] of scope.outputs)for(let i=start+1;i<=start+count;i++)
    assert(!baseline.interactiveAt[i] && baseline.componentAt[i]===undefined,"Addressable content in dynamic output")
  const shown=new Set(baseline.shown),trigger=new Set(scope.trigger)
  const expected=new Set([...scope.trigger,...scope.region])
  const before=new Map(baseline.findings.map(f=>[f.position+"/"+f.measure,f.value]))
  const checked=async focus=>{
    // Let a disclosure finish announcing its contents before sampling or closing.
    const panel=!focus && kind==="disclosure" ? target : -1
    if(panel>=0) {
      await settled(page)
      await page.waitForFunction(({all,i})=>!all[i].matches('[aria-busy="true"],:has([aria-busy="true"])'),
        {all:nodes,i:panel})
    }
    await hold(page,true)
    try {
      await settled(page)
      // Check element identity in the same browser turn as the measurements.
      const obs=await page.evaluate(globalThis.readObservation,
        {trace:true,initial:nodes,panel,outputs:focus?[]:scope.outputs,interactiveAt:baseline.interactiveAt})
      // Keep each state separate. An activation can restore the original size
      // immediately after focus has made a target too small.
      if(compare)proof.appearances.push({stage:focus || kind==="focus"?"focus":"interaction",
        targets:await appearance(nodes,baseline.interactiveAt),controls:obs.components.filter(n=>n.measures.controls)})
      const within=focus?trigger:expected
      for(const pos of obs.shown)if(within.has(pos))proof.shown.push(pos)
      if(focus && !obs.shown.includes(control.label??site))proof.violations++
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
      return obs
    } finally {await hold(page,false)}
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
    if(local) {
      if(!await exerciseLocal(page,nodes,step,control,checked,onAction))proof.violations++
      assert(page.url()===original,"Interaction changed the route")
      return proof
    }
    if(radio) {
      for(const move of control.moves) {
        await page.keyboard.press("ArrowDown")
        if(!await nodes.evaluate((all,i)=>document.activeElement===all[i] && all[i].checked,move)) {
          proof.violations++
          break
        }
      }
    } else await page.keyboard.press("Enter")
  }
  await checked(false)
  const valid=await nodes.evaluate((all,{site,target,role})=>{
    const el=all[site],panel=all[target]
    if(!panel.getClientRects().length || !panel.checkVisibility({opacityProperty:true,visibilityProperty:true}))return false
    if(el.matches("a") && location.hash!==el.hash)return false
    if(role==="radio-tab")return document.activeElement===el && el.checked &&
      [...el.parentElement.querySelectorAll(":scope > .kit-panel")].every(n=>n===panel || !n.getClientRects().length)
    if(role==="tab" && el.hasAttribute("aria-selected"))return el.getAttribute("aria-selected")==="true"
    if(role==="summary")return panel.open
    if(role==="controlled-summary")return el.parentElement.open
    if(role==="expand")return el.getAttribute("aria-expanded")==="true"
    if(role==="tooltip")return document.activeElement===el
    return true
  },control)
  if(!valid)proof.violations++
  await onAction?.(page,step)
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
      const collapsed=role==="controlled-summary"?!el.parentElement.open:el.getAttribute("aria-expanded")==="false"
      return collapsed && (!panel.getClientRects().length ||
        !panel.checkVisibility({opacityProperty:true,visibilityProperty:true}))
    },control)
    const now=new Set(restored.shown)
    if(!close || !closed || role!=="summary" && scope.visible ||
        scope.region.some(i=>shown.has(i)!==now.has(i)))proof.violations++
    if(!proof.violations && role==="controlled-summary")proof.narrow=true
  }
  assert(page.url().split("#")[0]===original,"Interaction changed the route")
  return proof
}

export async function explore(elements,derive,visit,baseline,onAction,compare) {
  const {controls,wide}=await elements.evaluate(inventory)
  const arrival=compare?await appearance(elements,baseline.interactiveAt):null
  const {steps,planned,unsupported,unsupported_sites,pending_sites,limit}=derive(controls.map(
    ({site,role,local,bound})=>({site,role,local,bound})))
  const run=step=>visit(async(page,nodes)=>{
    const index=controls.findIndex(control=>control.site===step.site)
    assert(index>=0 && controls[index].local && controls[index].bound,"Unknown interaction")
    assert.deepEqual((await nodes.evaluate(inventory)).controls[index],controls[index],"Interaction target changed")
    return exercise(page,nodes,step,controls[index],baseline,onAction,compare)
  })
  // Two isolated contexts at a time, retaining plan order regardless of timing.
  const results=[]
  for(let i=0;i<steps.length;i+=2)
    results.push(...await Promise.all(steps.slice(i,i+2).map(run)))
  return {planned,unsupported,unsupportedSites:unsupported_sites,pendingSites:pending_sites,limit,results,wide,arrival}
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
  for(const i of automatic?.wide??[])responsive.add(i)
  for(const step of automatic?.results??[]) {
    if(step.narrow)responsive.add(step.site)
    mark(step.shown,step.kind)
    for(const pos of step.scrolled)scrolled.add(pos)
    active.push(...step.flags)
  }
  return {widths,proofs,revealed,responsive,scrolled,active,automatic}
}
