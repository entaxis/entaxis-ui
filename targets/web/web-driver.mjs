// Playwright is supplied by the caller. Only this target knows about forms, HTTP and the DOM.
// The owner provides a disposable fixture and an independent projection of the stored record.
import "../../runner/assets/observation.js"
import assert from "node:assert/strict"
import {spawn} from "node:child_process"
import {existsSync} from "node:fs"
import {createInterface} from "node:readline"
import {once} from "node:events"
import {join} from "node:path"
import {fileURLToPath} from "node:url"
import {createHash} from "node:crypto"
import {isDeepStrictEqual} from "node:util"
import {editCoverage,inlineCoverage,inlineExpectation,trialKey,verifiedRecord,validateCreation,validateCreationReceipts} from "../../runner/plan.mjs"

// Apply a reversible, target-only trial in a disposable browser. Keep the two measurements
// paired. A route, focus or control change must never count as a successful optimization.
export async function observePage(page,disclosure,{trace=false,trial=globalThis.uiTrial}={}) {
  await page.evaluate(async()=>{ await document.fonts.ready })
  const {width,height} = page.viewportSize()
  const url=page.url()
  const capture = async()=>{
    const start = performance.now()
    const {trigger,region}=disclosure??{}
    const button=trigger && page.locator(trigger), panel=region && page.locator(region)
    const expanded=panel && await panel.isVisible()
    const alt=expanded && !await button.isVisible() ? {trigger} : undefined
    if(trace && disclosure)throw Error("Trace each disclosure state independently")
    const {components,...evidence}=await page.evaluate(globalThis.readObservation,trace?{trace}:alt)
    let opened,keyboard
    if(panel && !expanded && await button.isVisible()) {
      // Only a declared fixture action can open a disclosure. Replace its own subtree
      // with actual open-state geometry and keep all other measurements at rest.
      const position=await page.evaluateHandle(()=>({
        active:document.activeElement,
        offsets:[document.scrollingElement,...document.querySelectorAll("body *")]
          .filter(n=>n.scrollWidth>n.clientWidth || n.scrollHeight>n.clientHeight)
          .map(n=>[n,n.scrollLeft,n.scrollTop])
      }))
      try {
        const drawer = await panel.getAttribute("data-ui-drawer") !== null
        if (drawer) {
          const id=await panel.getAttribute("id")
          ensure(id && await button.getAttribute("aria-controls")===id &&
            await button.getAttribute("aria-expanded")==="false","Drawer trigger mismatch")
          await button.press("Enter")
        } else await button.click()
        await panel.waitFor({state:"visible"})
        if (drawer) ensure(await button.getAttribute("aria-expanded")==="true" &&
          await panel.evaluate(p=>p.contains(document.activeElement)),"Missing drawer focus")
        const next=await page.evaluate(globalThis.readObservation,{region})
        opened=next.regionKeys
        const byKey=new Map(next.components.map(n=>[n.key,n]))
        const original=new Set(components.map(n=>n.key))
        ensure(opened?.length && opened.every(k=>original.has(k)),"Disclosure changed its component set")
        const keys=new Set(opened)
        for(const n of components) if(keys.has(n.key)) {
          const other=byKey.get(n.key)
          ensure(n.parent===other.parent && n.tag===other.tag,"Disclosure identity changed")
          n.measures=other.measures
        }
        if (drawer) await page.keyboard.press("Escape")
        else await button.click()
        await panel.waitFor({state:"hidden"})
        if (drawer) {
          ensure(await button.getAttribute("aria-expanded")==="false" &&
            await button.evaluate(b=>document.activeElement===b),"Drawer did not return focus")
          keyboard = {enter:true,escape:true,focusReturned:true}
        }
        const restored=await position.evaluate(({active,offsets})=>{
          document.activeElement?.blur()
          active?.focus({preventScroll:true})
          for(const [el,x,y] of offsets) {
            el.scrollLeft=x
            el.scrollTop=y
          }
          return document.activeElement===active &&
            offsets.every(([el,x,y])=>el.isConnected && el.scrollLeft===x && el.scrollTop===y)
        })
        ensure(restored,"Disclosure changed focus or scroll")
      } finally { await position.dispose() }
    }
    ensure(page.url()===url,"Observation changed the route")
    return {components,...evidence,opened,keyboard,inspectionMs:Math.round(performance.now()-start)}
  }
  const baseline = await capture()
  const timing = await page.evaluate(()=>{
    const nav = performance.getEntriesByType("navigation")[0]
    const paint = performance.getEntriesByName("first-contentful-paint")[0]
    return {loadMs:nav?.loadEventEnd ? Math.round(nav.loadEventEnd) : null,
      firstPaintMs:paint ? Math.round(paint.startTime) : null}
  })
  if(trial===null)return {width,height,...timing,...baseline}
  const {name,css} = trial
  const style = await page.addStyleTag({content:css})
  try {
    const candidate = await capture()
    ensure(JSON.stringify(candidate.opened)===JSON.stringify(baseline.opened),"Trial changed disclosure state")
    return {width,height,...timing,...baseline,trial:{name,css,...candidate}}
  } finally {
    await style.evaluate(el=>el.remove())
  }
}

// Only these diagnostics are safe to forward from a private record review. Browser exceptions
// can contain selector matches, filled values or the complete URL of an owner resource.
class ReviewFailure extends Error {}

function ensure(ok, message) {
  if (!ok) throw new ReviewFailure(message)
}

// One bound for one job. No wait inside the job has a clock of its own: each ends on the
// page's own event, so a loaded machine makes the job longer, never wrong. Only a job that
// never gets there reaches the bound. The browser then closes, which ends every pending wait
// at once, and the job fails with its bound and the step it was in.
export function jobBound(browser,minutes,name) {
  let expired=false,step="its first step"
  const timer=setTimeout(()=>{expired=true;browser.close().catch(()=>{})},minutes*60000)
  return {
    step(next){step=next},
    fail(error){throw expired?Error(name+" ran past its bound of "+minutes+" minutes in "+step,{cause:error}):error},
    end(){clearTimeout(timer)},
  }
}

// Catalog ui-journey steps operate on semantic controls. Hosts own navigation, the clock,
// named secrets, and independent operation receipts. Missing evidence is a failed check.
async function locate(root,t) {
  ensure(t && (t.role || t.cells), "Missing journey target")
  const scope = t.in ? await locate(root,t.in) : root
  if (t.cells) {
    const rows = scope.getByRole("row")
    const matches = await rows.evaluateAll((rows,cells)=>rows.flatMap((row,i)=>{
      const values = [...row.querySelectorAll('td,th,[role=cell],[role=gridcell]')].map(c=>c.innerText.trim())
      return JSON.stringify(values) === JSON.stringify(cells) ? [i] : []
    }),t.cells)
    ensure(matches.length <= 1,"Ambiguous table row")
    return rows.nth(matches[0] ?? await rows.count())
  }
  const opts = t.name == null ? {} : {name:t.name,exact:true}
  let locator = scope.getByRole(t.role,opts)
  if (t.text != null) locator = locator.and(scope.getByText(t.text,{exact:true}))
  return locator
}

async function act(node,how,value) {
  if (how === "press") await node.click()
  else if (how === "enter" && typeof value === "string") await node.fill(value)
  else if (how === "choose" && value != null) await node.selectOption(String(value))
  else if (how === "toggle" && typeof value === "boolean") await node.setChecked(value)
  else throw new Error("Unsupported control action")
}

// Submission must be reachable from the field that was filled. A direct locator
// press would focus the submit button even if Tab skipped it.
async function keyboardSubmit(page,button) {
  await page.keyboard.press("Tab")
  ensure(await button.evaluate(el=>document.activeElement===el && !el.disabled),"Unreachable submit control")
  await page.keyboard.press("Enter")
}

export async function runJourney({page,steps,root=page,open,screen,resolve,secret,ran,nowhere,advance,keyboard=false}) {
  ensure(steps?.length,"Empty journey")
  for (const s of steps) {
    try {
      ensure(!s.problem,"Invalid step")
      if (s.verb === "open") await open(s.screen)
      else if (s.verb === "wait") await advance(s.ms)
      else if (s.verb === "expect" && s.how === "screen")
        ensure(await screen() === s.screen,"Unexpected screen")
      else if (s.verb === "expect" && s.how === "ran")
        ensure(await ran(s.ran) === true,"Missing operation receipt")
      else if (s.verb === "expect" && s.how === "nowhere")
        ensure(s.nowhere.length && await nowhere(s.nowhere) === true,"Missing secrecy check")
      else {
        const node = await (resolve?.(s) ?? locate(root,s.target))
        if (s.verb === "act") {
          if (s.target.value != null) ensure(await node.inputValue() === s.target.value,"Unexpected value")
          if(keyboard && s.how==="press") await keyboardSubmit(page,node)
          else await act(node,s.how,s.secret!=null ? await secret(s.secret) : s.text ?? s.option ?? s.checked)
        } else if (s.verb === "expect" && ["shows","absent","focus"].includes(s.how)) {
          if (s.how === "absent") {
            if (s.target.value == null) await node.waitFor({state:"hidden"})
            else ensure(!await node.isVisible() || await node.inputValue() !== s.target.value,"Value still visible")
          } else {
            await node.waitFor({state:"visible"})
            if (s.target.value != null) ensure(await node.inputValue() === s.target.value,"Unexpected value")
            if (s.how === "focus") ensure(await node.evaluate(n=>n===document.activeElement),"Missing focus")
          }
        } else throw new Error("Unsupported journey step")
      }
    } catch {
      // Playwright diagnostics may include filled values or document content.
      throw new Error("Journey step "+s.at+" failed ("+s.verb+" "+s.how+")")
    }
  }
  return {passed:true,steps:steps.length}
}

export async function runArrival({page,journey,expected=journey.page,disclosure,capture,...host}) {
  const {width,height,steps} = journey
  const viewport = page.viewportSize()
  if (viewport?.width !== width || viewport?.height !== height) await page.setViewportSize({width,height})
  const start = performance.now()
  const result = await runJourney({page,...host,steps:steps.map(s=>
    s.verb==="expect" && s.how==="screen" && s.screen===journey.page ? {...s,screen:expected} : s)})
  return {...result,elapsedMs:Math.round(performance.now()-start),observation:await observePage(page,disclosure,capture)}
}

// Observe all writes from the first interaction until readback and dismissal. A caller may
// declare specific control requests, such as a same-origin subscription handshake.
async function observeWrites(page,origin,allow,run) {
  const writes = []
  const capture = r => {
    if (["GET","HEAD","OPTIONS"].includes(r.method())) return
    const u = new URL(r.url())
    if (u.origin===origin && allow?.(r.method(),u.pathname+u.search)===true) return
    writes.push(r)
  }
  page.on("request",capture)
  try {
    const result = await run(async (method,path)=>{
      ensure(writes.length===1 && writes[0].method()===method && writes[0].url()===origin+path,
        "Expected one write to the declared endpoint")
      const request = writes.shift()
      const response = await request.response()
      ensure(response,"No write response")
      return {response,body:request.postDataJSON()}
    },()=>ensure(!writes.length,"Unexpected write before submission"))
    ensure(!writes.length,"Unexpected write during interaction")
    return result
  } finally {
    page.off("request",capture)
  }
}

function localOrigin(origin) {
  const local = new URL(origin)
  ensure(["127.0.0.1","[::1]","localhost"].includes(local.hostname) && local.origin === origin,
    "Expected a disposable loopback origin")
}

// A transport can declare a command under a normally read-only verb. Reject those
// requests during the whole review, including navigation, setup and independent reads.
// The name of a route parameter is local to the transport.
function commandReads(owners) {
  const transports=new Set(owners.map(o=>o?.transport).filter(Boolean))
  const paths=[]
  for (const transport of transports) {
    for (const route of Object.values(transport.commands??{}).flat()) {
      const method=route?.method?.toUpperCase()
      if (!["GET","HEAD","OPTIONS"].includes(method)) continue
      const {path}=route
      ensure(typeof path==="string" && /^\/(?!\/)/.test(path) && !/[?#\\]/.test(path),
        "Invalid command path")
      const parts=path.split("/").filter(Boolean).map(part=>{
        if (/^\{[a-zA-Z_][\w.-]*\}$/.test(part)) return null
        ensure(!/[{}]/.test(part) && ![".",".."].includes(part),"Invalid command segment")
        return decodeURIComponent(part)
      })
      paths.push({method,parts})
    }
  }
  if (!paths.length) return null
  return request=>{
    const method=request.method()
    if (!["GET","HEAD","OPTIONS"].includes(method)) return false
    const raw=new URL(request.url()).pathname
    let segments
    try { segments=raw.split("/").filter(Boolean).map(decodeURIComponent) }
    catch { return true }
    return paths.some(p=>(method===p.method || method==="HEAD" && p.method==="GET") &&
      segments.length===p.parts.length && p.parts.every((part,i)=>part===null || part===segments[i]))
  }
}

// Register before opening a page. An intercepted request can be caught by the
// application, so aborting it must also invalidate the review. Later requests
// cannot spend a write permit after a refused command.
async function guardReads(page,owners,run,onBlocked) {
  const command=commandReads(owners)
  if (!command) return run()
  const context=page.context()
  let blocked=false
  const fence=route=>{
    if (!blocked && !command(route.request())) return route.fallback()
    blocked=true
    return route.abort()
  }
  await context.route("**/*",fence)
  try {
    await page.route("**/*",fence)
    try { return await run() }
    finally { await page.unroute("**/*",fence) }
  } finally {
    await context.unroute("**/*",fence)
    if (blocked) {
      onBlocked?.()
      throw new ReviewFailure("Unexpected command on a read route")
    }
  }
}

function inlineButton(screen,site) {
  const esc = s=>JSON.stringify(String(s))
  const rowSel = site.row!=null && String(site.row)!==""
    ? "[data-row="+esc(site.row)+"]"
    : ""
  return screen.locator("button[data-element="+esc(site.element)+"]"+rowSel)
}

function inlineField(page,screen,site,step) {
  const esc = s=>JSON.stringify(String(s))
  const tag=step.how==="choose"?"select":"input"
  if (site.row!=null && String(site.row)!=="") {
    return screen.locator(
      tag+"[data-element="+esc(site.element)+"][data-row="+esc(site.row)+"][data-field="+esc(step.target.name)+"]"
    )
  }
  const button=inlineButton(screen,site)
  return screen.locator(".bapp-op").filter({has:button}).locator(tag+"[name="+esc(step.target.name)+"]")
}

// Bind a catalog operation to one checked HTTP route. Literal path arguments come from
// bapp_model, the request shape comes from #[http], and the gateway owns credentials.
function endpoint(bindings,site,method,origin) {
  const routes = bindings.map(b=>b.route).filter(r=>r.name===site.operation)
  ensure(routes.length===1 && routes[0].method===method,"Missing or ambiguous operation route")
  const route = routes[0]
  const path = route.path.replace(/\{([^{}]+)\}/g,(_,key)=>{
    const arg = site.input[key]
    ensure(arg?.from==="literal" && ["number","string"].includes(typeof arg.value) &&
      !/^(?:\.{0,2})$|[/\\]/.test(String(arg.value)),"Expected literal path input")
    return encodeURIComponent(arg.value)
  })
  ensure(/^\/(?!\/)/.test(path) && !/[{}\\?#]/.test(path) &&
    new URL(path,origin).href===origin+path,"Invalid request path")
  const body = Object.fromEntries(route.body.filter(k=>Object.hasOwn(site.input,k)).map(k=>{
    const arg = site.input[k]
    if (arg.from==="literal") return [k,arg.value]
    if (Object.hasOwn(site.expected??{},k)) return [k,site.expected[k]]
    if (site.rowValues && Object.hasOwn(site.rowValues,k)) return [k,site.rowValues[k]]
    return [k,undefined]
  }).filter(([,v])=>v!==undefined))
  return {path,body,keys:route.body}
}

// A separate service can use a second port on the same local host.
export function apiOrigin(origin,base) {
  localOrigin(origin)
  const api = base || origin
  localOrigin(api)
  const a = new URL(origin), b = new URL(api)
  ensure(a.hostname===b.hostname && a.protocol===b.protocol,"Expected same-site API")
  return api
}

function identityOf(record,fields) {
  ensure(fields?.length && fields.every(k=>typeof record?.[k]==="string" && record[k].trim()),
    "Missing session identity")
  return Object.fromEntries(fields.map(k=>[k,record[k]]))
}

function assertSnapshot(record,identity) {
  ensure(record && sameKeys(record,Object.keys(identity)),"Incorrect session fields")
  compare(record,identity,"Session")
}

// The owner can specify a projected result when a command changes a field or consumes inputs
// that never appear on the wire again. Match the exact key first, then every declared field.
function inlineReadback({site,readback,session,identity},before) {
  const expect=inlineExpectation(site,readback)
  const target=data=>{
    if (session?.readback) assertSnapshot(data[session.readback],identity)
    if (readback.rows) ensure(Object.hasOwn(data,readback.rows),"Missing readback collection")
    const rows = readback.rows ? data[readback.rows] : data
    ensure(rows && typeof rows==="object" && (!(readback.key || expect) || !Array.isArray(rows)),
      "Missing readback collection")
    if (!expect?.key) return rows
    return Object.hasOwn(rows,expect.key) ? rows[expect.key] : undefined
  }
  const previous=target(before)
  let matches,visible
  if (expect) {
    const fields=Object.entries(expect.fields)
    const equal=(row,k,v)=>row!=null && Object.hasOwn(row,k) && isDeepStrictEqual(row[k],v)
    matches=row=>fields.every(([k,v])=>equal(row,k,v))
    // A pre-existing key cannot on its own prove that the rendered result changed.
    visible=previous===undefined ? expect.key : fields.find(([k,v])=>
      !equal(previous,k,v) && ["string","number","boolean"].includes(typeof v) && String(v).trim())?.[1]
  } else {
    const expected=Object.entries(site.expected)
    ensure(!readback.key || Object.hasOwn(site.expected,readback.key),"Unknown key input")
    matches=rows=>Object.entries(rows).some(([id,row])=>row && expected.every(([k,v])=>
      (k===readback.key ? id : row[readback.fields?.[k]??k])===v))
    visible=expected[0][1]
  }
  ensure(!matches(previous),"Expected a distinct fixture row or a change of state")
  ensure(visible!=null && String(visible).trim(),"Missing visible inline change")
  return {visible:String(visible),contains:data=>matches(target(data))}
}

// Encode members directly. Rebuilding an object would reorder integer-like keys.
function inlineDigest(value) {
  const encode=v=>{
    if (Array.isArray(v)) return "["+v.map(encode).join(",")+"]"
    if (v && typeof v==="object") return "{"+Object.keys(v).sort()
      .map(k=>JSON.stringify(k)+":"+encode(v[k])).join(",")+"}"
    ensure(v===null || typeof v==="string" || typeof v==="boolean" ||
      Number.isFinite(v) && (!Number.isInteger(v) || Number.isSafeInteger(v)),
      "Unsupported inline answer value")
    return JSON.stringify(v)
  }
  return createHash("sha256").update(encode(value)).digest("hex")
}

// A signed inline form. A fresh query must contain the result after a successful POST.
// Browser and independent owner reads must agree. Restrict writes to isolated hosts.
export async function runInline({page,origin,sites,site,bindings,readback,open,read,session,base,digests=false,keyboard=false}) {
  const api = apiOrigin(origin,base)
  const guard = ()=>ensure(new URL(page.url()).origin===origin,"Review origin changed")
  guard()
  ensure(site.kind==="operation" && !site.gap && site.steps.length,"Missing inline policy")
  const queries = sites.filter(q=>q.kind==="query" && q.screen===site.screen && q.element===readback.element)
  ensure(queries.length===1,"Missing or ambiguous readback query")
  const write = endpoint(bindings,site,"POST",api)
  const get = endpoint(bindings,queries[0],"GET",api)
  const ownerRead = read ?? (async path=>{
    // The caller's job bound ends a read that never returns.
    const r = await page.request.get(api+path,{maxRedirects:0,timeout:0,headers:{"Cache-Control":"no-cache"}})
    ensure(r.ok(),"Readback failed")
    return r.json()
  })
  let viewer,identity
  if (session?.precondition || session?.readback) {
    const input = Object.fromEntries(Object.entries(session.input).map(([k,value])=>[k,{from:"literal",value}]))
    viewer = endpoint(bindings,{operation:session.read,input},"GET",api)
    identity = identityOf(await ownerRead(viewer.path),session.identity)
    if(session.precondition) ensure(write.keys.includes(session.precondition) &&
      !Object.hasOwn(site.input,session.precondition),"Expected session field in binding")
  }
  const escape = s=>JSON.stringify(s)
  const screen = page.locator("main[data-screen="+escape(site.screen)+"]")
  const button = inlineButton(screen,site)
  const panel = screen.locator("[data-element="+escape(readback.element)+"]")
  ensure(Object.keys(site.expected).every(k=>Object.hasOwn(write.body,k)),"Unbound entry")
  await open(site.screen)
  await screen.waitFor()
  await panel.waitFor()
  ensure((await button.count())===1,"Ambiguous or missing submission button for "+site.screen+"/"+site.element+(site.row!=null?"/"+site.row:""))
  guard()
  const before=await ownerRead(get.path)
  const {visible,contains}=inlineReadback({site,readback,session,identity},before)
  const proof=digests ? {before:inlineDigest(before)} : undefined
  return observeWrites(page,api,null,async (take,quiet)=>{
    let posted,accepted=false,fresh,verified
    const verify = r=>{
      if (posted && r.request()===posted) accepted=r.ok()
      if (!posted && viewer && r.request().method()==="GET" && r.url()===api+viewer.path) verified=r
    }
    const capture = r=>{
      if (r.method()==="POST" && r.url()===api+write.path) posted=r
      if (accepted && r.method()==="GET" && r.url()===api+get.path) fresh=r
    }
    page.on("request",capture)
    page.on("response",verify)
    try {
      const result=await runJourney({page,steps:site.steps,keyboard,
        open:id=>ensure(id===site.screen,"Unexpected screen"),
        screen:()=>screen.getAttribute("data-screen"),
        resolve:s=>{
          guard()
          quiet()
          if (s.how==="press") { verified=undefined; return button }
          return inlineField(page,screen,site,s)
        },
        ran:async assertion=>{
          ensure(assertion.operation===site.operation && assertion.times===1,"Unexpected operation assertion")
          // Redraw replaces the form only after the new rows have arrived.
          await panel.and(page.getByText(visible,{exact:true})).or(
            panel.getByText(visible,{exact:true})).first().waitFor()
          guard()
          const {response,body} = await take("POST",write.path)
          let current=null
          if (viewer) {
            ensure(verified?.ok(),"Missing pre-submit session check")
            current=await verified.json()
            const snapshot = identityOf(current,session.identity)
            assertSnapshot(snapshot,identity)
            if (session.precondition) {
              assertSnapshot(body[session.precondition],snapshot)
              delete body[session.precondition]
            }
          }
          ensure(response.ok() && sameKeys(body,Object.keys(write.body)),"Unexpected submission")
          compare(body,write.body,"Submission")
          const answer = await fresh?.response()
          if (!answer?.ok()) return false
          const browser=await answer.json()
          if (!contains(browser)) return false
          const stored=await ownerRead(get.path)
          if (!contains(stored)) return false
          if (proof) {
            proof.viewer=inlineDigest(current)
            proof.browser=inlineDigest(browser)
            proof.fresh=inlineDigest(stored)
          }
          return true
        }
      })
      return proof ? {...result,proof} : result
    } finally {
      page.off("request",capture)
      page.off("response",verify)
    }
  })
}

function sameKeys(values, keys) {
  return Object.keys(values).length === keys.length && keys.every(k => Object.hasOwn(values,k))
}

function compare(actual, expected, phase) {
  for (const [key, value] of Object.entries(expected)) {
    // Never print form values, request bodies or owner responses.
    ensure(actual[key] === value, phase + " mismatch for " + key)
  }
}

function partition(plan) {
  const sites = new Map(), groups = new Map(), ids = new Set()
  for (const {site,count} of plan.contracts) {
    ensure(!sites.has(site.path), "Ambiguous site " + site.path)
    const fields = site.fields.filter(f => !f.hidden && !f.bound)
    const keys = fields.map(f => f.key)
    ensure(Number.isSafeInteger(count) && count === 2 ** fields.length,"Invalid edit scope at "+site.path)
    sites.set(site.path, {site,fields,keys,covered:new Set(),count})
  }
  for (const t of plan.trials) {
    const entry = sites.get(t.path)
    ensure(entry?.site.form && entry.keys.length, "Unbound edit site " + t.path)
    const {keys} = entry
    const records=t.setup==="autosave"?[t.inputs]:[t.inputs,t.draft,t.expected]
    ensure(records.every(v => sameKeys(v,keys)), "Missing edit field at " + t.path)
    const group = JSON.stringify([t.path,t.setup])
    const id = JSON.stringify([group,t.setup==="autosave" ? t.edge : keys.map(k => t.inputs[k])])
    ensure(!ids.has(id), (t.setup==="autosave" ? "Duplicate autosave edge at " : "Duplicate trial at ") + t.path)
    ids.add(id)
    if (!groups.has(group)) groups.set(group,{entry,trials:[]})
    groups.get(group).trials.push(t)
  }
  ensure(groups.size > 0 || plan.collection?.pairs?.length || plan.requirements?.length, "Empty edit plan")
  const models = new Map(plan.models.map(m=>[m.path,m]))
  ensure(models.size===plan.models.length && models.size===new Set(plan.trials.map(t=>t.path)).size,
    "Missing model or duplicate model")
  for (const [path,model] of models) {
    const trials = plan.trials.filter(t=>t.path===path)
    const unique=model.replay?.system==="entaxis-ui-autosave/Form" ? model.states : model.submissions
    ensure(trials.length && new Set(trials.map(t=>t.state)).size===unique &&
      trials.length===model.submissions,"Missing or repeated model states at "+path)
  }
  for (const row of plan.records??[]) {
    const trials=plan.trials.filter(t=>t.path===row.path && t.setup!=="autosave")
    ensure(trials.some(t=>t.outcome==="saved") && Object.keys(row.conflicts).every(k=>
      trials.some(t=>t.outcome==="conflict" && t.inputs[k]==="conflict")),
      "Missing record model or conflict partition at "+row.path)
  }
  return {sites,groups}
}

const pendingOpening=step=>step?.row ? "No matching row action" :
  step?.conditional ? "Opening condition not met" : null
const requiredKey=r=>JSON.stringify(["required",r.path,r.fields,r.steps??[],r.blockedAt==null?r.reason??"":""])
const boundaryKey=b=>JSON.stringify(["integer",b.path,b.component,b.reason])
const collectionKey=t=>JSON.stringify(t.state==null ? [t.path,t.removal] :
  [t.path,t.removal,t.state,t.fields,t.outcome])

// Check the planned walk before writes, then the actual ordered receipts independently.
// An edit to the same destination from a different source is a distinct obligation.
function autosaveCycle(model,runs) {
  const {path,coverage,states,transitions,submissions}=model
  const {graph}=model.replay
  const {edges,actions}=graph
  const column=graph.fields.find(f=>f.name==="changed")
  const start=graph.states.init[0]
  let state=start,previous=column.values[column.of[start]]
  const keys=Object.keys(previous)
  const visited=new Set(),masks=new Set()
  const problem="Incomplete autosave transition cycle at "+path
  ensure((coverage==="states" || coverage==="transitions") && graph.states.count===states &&
    graph.states.init.length===1 && keys.every(k=>previous[k]===false) &&
    states===2**keys.length && transitions===states*keys.length &&
    submissions===(coverage==="states"?states:transitions) && runs.length===submissions,problem)
  for (const t of runs) {
    const i=3*t.edge,action=actions[edges[i+2]]
    const row=column.values[column.of[t.state]]
    const change=JSON.stringify([state,t.field])
    ensure(Number.isSafeInteger(t.edge) && !visited.has(change) &&
      edges[i]===state && edges[i+1]===t.state && action?.do==="flip" && action.input.field===t.field &&
      t.outcome===(t.state===start?"restored":"saved") && keys.includes(t.field) &&
      row && sameKeys(row,keys) && sameKeys(t.inputs,keys) && keys.every(k=>typeof row[k]==="boolean" &&
        (row[k]!==previous[k])===(k===t.field) && t.inputs[k]===(row[k]?"change":"keep")),problem)
    visited.add(change)
    masks.add(JSON.stringify(keys.filter(k=>row[k])))
    state=t.state
    previous=row
  }
  ensure(masks.size===states && state===start,problem)
  return {path,states,transitions,verified:visited.size}
}

// A selected model may be fully exercised even when other structural masks remain uncovered.
export function requireSelected(report) {
  const receipts = report.receipts ?? [], collections = report.collections ?? []
  const requirements=report.requirements??[]
  const boundaries=report.boundaries??[]
  ensure((report.models?.length || (!receipts.length && !collections.length && requirements.length)) &&
    report.models.every(m=>m.unreached?.length===0),"Unreached model targets")
  const coverage=report.models.filter(m=>m.replay?.system==="entaxis-ui-autosave/Form").map(model=>{
    const runs=receipts.filter(t=>t.path===model.path && t.setup==="autosave")
    ensure(runs.at(-1)?.reloaded===true && (model.coverage!=="transitions" ||
      runs.every(t=>t.simulation===true)),"Incomplete autosave restoration")
    return autosaveCycle(model,runs)
  })
  ensure(new Set(report.models.map(m=>m.path)).size===report.models.length &&
    receipts.filter(r=>r.setup==="autosave").length===coverage.reduce((n,c)=>n+c.verified,0) &&
    isDeepStrictEqual(coverage,report.autosaveCoverage??[]),"Incomplete autosave coverage")
  const drafts=report.models.filter(m=>m.replay?.system==="entaxis-ui-creation/Draft")
  for (const model of drafts) validateCreationReceipts(model,collections.filter(t=>t.path===model.path),report.gaps)
  ensure(collections.every(t=>drafts.some(m=>m.path===t.path) ||
    (t.state==null && !t.outcome && t.kept && t.restored && t.created>=200 && t.created<300 &&
      t.deleted>=200 && t.deleted<300)),"Incomplete collection evidence")
  const expected = new Set(report.expected)
  for (const path of report.recordPaths??[]) {
    const runs=receipts.filter(t=>t.path===path)
    ensure(runs.length>0 && runs.every(verifiedRecord),"Incomplete record evidence at "+path)
  }
  const received = [...receipts.map(trialKey),
    ...collections.map(collectionKey),...requirements.map(requiredKey),
    ...boundaries.map(boundaryKey)]
  ensure(received.length>0 && receipts.length===report.planned && report.passed===report.planned &&
    expected.size===received.length && received.every(key=>expected.delete(key)) &&
    boundaries.every(b=>b.passed===true) &&
    requirements.every(r=>r.reason ? !r.passed && !r.checked?.length && !r.returned && !r.draftChecked && (r.blockedAt==null ||
      Number.isInteger(r.blockedAt) && pendingOpening(r.steps?.[r.blockedAt])===r.reason)
      : r.blockedAt==null && r.passed && r.fields.length &&
      (!r.steps?.at(-1)?.preserve || r.returned===true && typeof r.draftChecked==="boolean") &&
      Array.isArray(r.checked) && new Set(r.checked).size===r.checked.length &&
      r.checked.every(f=>r.fields.includes(f))) &&
    receipts.every(t=>t.passed && (t.setup!=="autosave" ||
      t.status>=200 && t.status<300 && t.refetched && t.readback)) &&
    collections.length===(report.collectionPlanned??0) &&
    collections.every(t=>t.passed),"Incomplete selected browser evidence")
}

export function requireComplete(report) {
  requireSelected(report)
  ensure(report.complete && report.remaining===0 && report.total>0 && report.gaps?.length===0 &&
    (report.requirements??[]).every(r=>r.passed && r.checked.length===r.fields.length),
    "Incomplete edit coverage (" + report.remaining + " outstanding masks)")
}

// Only static, local routes with the declared parameter in the final segment qualify.
function fixtureRoute(table,name,methods,origin,parameter) {
  const routes=table?.[name],r=routes?.[0]
  const suffix=parameter?"/{"+parameter+"}":""
  const path=typeof r?.path==="string" ? r.path : ""
  const base=path.slice(0,path.length-suffix.length)
  ensure(Array.isArray(routes) && routes.length===1 && methods.includes(r?.method) &&
    isDeepStrictEqual(r.params,parameter?[parameter]:[]) && path.endsWith(suffix) &&
    /^\/(?!\/)/.test(base) && !/[{}\\?#\s]/.test(base) && new URL(base,origin).href===origin+base,
    "Invalid fixture route")
  return {method:r.method,path:base}
}

// Only an explicitly selected pair on a disposable loopback owner can execute. A complete
// collection and a fresh row identity are required before the driver can even open removal.
function collectionBinding(pair,sites,transport,origin) {
  const insert = sites.get(pair.path), remove = sites.get(pair.removal)
  ensure(insert?.site.form && remove && !remove.site.form && !remove.keys.length &&
    [insert,remove].every(s=>s.site.page===pair.page) &&
    isDeepStrictEqual(insert.keys,pair.fields.map(f=>f.key)),"Unbound collection sites")
  const post=fixtureRoute(transport.commands,insert.site.command,["POST"],origin).path
  const get=fixtureRoute(transport.views,pair.view,["GET"],origin).path
  const del=fixtureRoute(transport.commands,remove.site.command,["DELETE"],origin,pair.parameter).path
  const expected=Object.fromEntries(pair.fields.map(({key,canonical},i)=>
    [key,insert.fields[i].kind==="tags" ? (canonical ? canonical.split(", ") : []) : canonical]))
  ensure(typeof expected[pair.column]==="string" && expected[pair.column].trim() &&
    [pair.opener,pair.dialog.path,pair.dialog.label,pair.dialog.cancel].every(Boolean),
    "Missing collection evidence")
  return {insert,remove,expected,post,get,del:id=>del+"/"+encodeURIComponent(id)}
}

// Validate every selected model and transport before granting the first write.
function collectionRuns(collection,sites,owner,origin) {
  const {pairs,coverage,evidence,witness}=collection
  const scenario=evidence.scenarios.find(s=>s.name===witness)
  ensure(scenario && pairs.length && owner?.read && owner.visit && owner.settled,
    "Missing collection owner or model")
  const expanded=coverage==="subsets"
  ensure((coverage==null || expanded) && (!expanded || owner.simulation===true),
    "Creation subsets require a disposable simulation")
  const paths=pairs.flatMap(p=>[p.path,p.removal])
  ensure(new Set(paths).size===paths.length,"Repeated collection sites")
  const models=[evidence],runs=[]
  for (const pair of pairs) {
    const {path,removal,creation}=pair
    const binding=collectionBinding(pair,sites,owner.transport,origin)
    ensure(expanded===!!creation,"Missing or unexpected creation model")
    if (expanded) {
      const profile=validateCreation(creation.evidence,creation.trials)
      ensure(creation.evidence.path===path &&
        isDeepStrictEqual(profile,binding.insert.fields.map(({key,required})=>({key,required}))) &&
        binding.insert.fields.some(f=>f.key===pair.column && f.kind==="text" && f.required),
        "Creation model does not match the form at "+path)
      models.push(creation.evidence)
    }
    for (const t of creation?.trials??[null]) {
      const proof={path,removal,model:evidence.path,simulation:owner.simulation===true}
      if (t) Object.assign(proof,{state:t.state,fields:t.fields,outcome:t.outcome})
      if (t?.outcome!=="blocked") proof.witness=witness
      const expected=t ? Object.fromEntries(t.fields.map(k=>[k,binding.expected[k]])) : binding.expected
      runs.push({pair,binding:{...binding,expected},steps:scenario.steps,receipt:proof})
    }
  }
  return {models,runs}
}

// Verify the entire fixture, including rows unrelated to this operation. Order is immaterial.
function collectionRows(items,key) {
  ensure(Array.isArray(items),"Expected a complete collection read")
  const rows=new Map()
  for (const item of items) {
    const id=item?.[key]
    ensure(typeof id==="string" && id && !rows.has(id),"Missing or duplicate row identity")
    rows.set(id,item)
  }
  return rows
}

function freshRow(baseline,created,expected) {
  const added=[...created.keys()].filter(k=>!baseline.has(k))
  ensure(added.length===1,"Creation missing a distinct owner row")
  const [id]=added,item=created.get(id),rest=new Map(created)
  rest.delete(id)
  ensure(/^[a-zA-Z0-9_-]+$/.test(id) && isDeepStrictEqual(rest,baseline) &&
    Object.keys(expected).every(k=>isDeepStrictEqual(item[k],expected[k])),
    "Creation changed unexpected data")
  return id
}

// A single permitted method, endpoint and payload. The fallback runs the owner's
// existing transport, including any network restriction on a disposable context.
async function guardedWrites(page,origin,allow,run) {
  let permitted,unexpected=false,refuse
  const context=page.context(),approved=new WeakSet(),closing=[]
  ensure(context.pages().length===1,"Expected an isolated review page")
  const refusal="Unexpected write, external request or popup during review"
  // A page may never answer its own refused write: a dialog stays open, a form stays busy.
  // A wait that follows a submission therefore ends with the first refusal, not with a clock.
  const refused=new Promise((_,reject)=>{refuse=reject})
  refused.catch(()=>{})
  const until=wait=>Promise.race([wait,refused])
  const popup=other=>{unexpected=true;refuse(new ReviewFailure(refusal));closing.push(other.close().catch(()=>{}))}
  const deny=route=>{unexpected=true;refuse(new ReviewFailure(refusal));return route.abort()}
  // The first popup request bypasses page routes. A request from the review page
  // can also arrive between installing (or removing) the two routes. Check it
  // against the same policy exactly once. Unknown frames never inherit a permit.
  const fence=route=>{
    const request=route.request()
    if (approved.has(request)) return route.fallback()
    let source
    try { source=request.frame().page() } catch { return deny(route) }
    return source===page ? restrict(route) : deny(route)
  }
  const restrict=async route=>{
    const r=route.request(),method=r.method(),u=new URL(r.url())
    if (u.origin!==origin) return deny(route)
    approved.add(r)
    if (["GET","HEAD","OPTIONS"].includes(method) || allow(method,u.pathname+u.search)) return route.fallback()
    let valid=permitted && method===permitted.method && r.url()===origin+permitted.path
    if (valid) {
      try { valid=permitted.body===undefined ? !r.postData() : isDeepStrictEqual(r.postDataJSON(),permitted.body) }
      catch { valid=false }
    }
    if (!valid) return deny(route)
    permitted=null
    return route.fallback()
  }
  const check=()=>ensure(!permitted && !unexpected,"Unexpected or missing write")
  const permit=(method,path,body)=>{check();permitted={method,path,body}}
  context.on("page",popup)
  try {
    await context.route("**/*",fence)
    await page.route("**/*",restrict)
    await observeWrites(page,origin,allow,async(take,quiet)=>{
      await run(take,()=>{check();quiet()},permit,until)
      check()
    })
  } catch (error) {
    if (unexpected) throw new ReviewFailure(refusal)
    throw error
  } finally {
    await page.unroute("**/*",restrict)
    await context.unroute("**/*",fence)
    context.off("page",popup)
    await Promise.all(closing)
  }
  check()
}

const byPath=path=>"[data-ui-path="+JSON.stringify(path)+"]"

// Playwright errors can include the resolved DOM, including row names and keys.
async function privateControl(path,run) {
  try { return await run() }
  catch { throw Error("Cannot verify opening control at "+path) }
}

// A row path always identifies the original command. Open only its own SDK
// popover. The trigger may redraw the list, so check the same path again.
async function rowButton(page,marker,inline) {
  const menu=marker.locator('xpath=ancestor::*[@data-ui-row-actions][1]')
  if (!await menu.count()) return inline
  const command=page.getByRole("menuitem",{includeHidden:true})
  const button=marker.and(command).or(marker.getByRole("menuitem",{includeHidden:true}))
  if (!await button.isEnabled()) return button
  const trigger=menu.locator('xpath=../button[@data-ui-trigger and @aria-haspopup="menu"]')
  const paired=()=>menu.evaluate(m=>{
    const b=m.previousElementSibling
    return b?.popoverTargetElement===m && b.getAttribute("aria-controls")===m.id
  })
  ensure(await trigger.count()===1 && await paired(),"Unbound row menu")
  if (!await menu.isVisible()) await act(trigger,"press")
  ensure(await menu.isVisible() && await button.isVisible() && await paired(),"Row menu changed")
  return button
}

async function openingButton(page,scope,step,selected,settled) {
  const {action,row,tab,conditional}=step
  if (tab) {
    const panel=scope.locator(byPath(tab))
    const id=await panel.getAttribute("id")
    ensure(id,"Missing tab panel identity")
    const trigger=scope.getByRole("tab").and(page.locator("[aria-controls="+JSON.stringify(id)+"]"))
    await act(trigger,"press")
    await settled()
    // The panel's own read ends when it drops aria-busy. Then it is open, or the tab failed.
    await panel.and(page.locator(':not([aria-busy="true"])')).waitFor({state:"attached"})
    ensure(await panel.isVisible() && await trigger.getAttribute("aria-selected")==="true","Tab failed to open")
    scope=panel
  }
  const locate=path=>{
    const marker=scope.locator(byPath(path))
    return marker.and(page.getByRole("button")).or(marker.getByRole("button"))
  }
  const available=async button=>await button.isVisible() && await button.isEnabled()
  if (!row) {
    const button=locate(action)
    if (conditional) return await available(button) ? button : null
    // The scope is ready: the owner reported the page settled and a lazy tab has finished its
    // read (aria-busy). The required control is mounted now, or it is missing.
    ensure(await button.count(),"Missing opening control at "+action)
    return button
  }
  const suffix=action.lastIndexOf("/row_actions/")
  ensure(suffix>0,"Missing collection path")
  const prefix=action.slice(0,suffix)+"/rows/",end=action.slice(suffix)
  const rows=scope.locator("[data-ui-path^="+JSON.stringify(prefix)+"][data-ui-path$="+JSON.stringify(end)+"]")
  const paths=await rows.evaluateAll((nodes,{prefix,end})=>nodes.map(n=>n.dataset.uiPath).filter(path=>{
    const key=path.slice(prefix.length,-end.length)
    return key && !key.includes("/")
  }),{prefix,end})
  ensure(new Set(paths).size===paths.length,"Ambiguous row action")
  // Repeat omissions against the same fixture row, even when the owner reorders it.
  for (const path of paths) {
    if (selected.has(action) && selected.get(action)!==path) continue
    const button=await rowButton(page,scope.locator(byPath(path)),locate(path))
    if (!await available(button)) continue
    selected.set(action,path)
    return button
  }
  return null
}

// Only static control paths belong in the plan. A row instance is selected inside
// the declared list at execution time. Its identity never enters the receipt.
async function openRequired(page,site,owner,guard,checkReturn,selected) {
  const {page:id,path,opener,steps}=site
  const route=steps??[{action:opener,target:path}]
  ensure(route.length && route.at(-1).target===path && route.at(-1).action===opener,
    "Incomplete opening path at "+path)
  let scope=page,back
  for (const [i,step] of route.entries()) {
    guard()
    const {action,source,target}=step
    ensure(!i || source===route[i-1].target,"Disconnected opening path at "+path)
    const dialog=page.getByRole("dialog").and(page.locator(byPath(target)))
    ensure(!await dialog.isVisible(),"Dialog already open at "+target)
    const button=await privateControl(action,()=>openingButton(page,scope,step,selected,()=>owner.settled(id)))
    if (!button) return {blockedAt:i,reason:pendingOpening(step)}
    guard()
    if (checkReturn && step.preserve && i===route.length-1) {
      // Exercise the return from a child form without retaining any owner data.
      // Password fields and readonly values must never become test inputs.
      back=await privateControl(action,async()=>{
        const form=button.locator("xpath=ancestor::form[1]")
        ensure(await form.count()===1,"Missing parent form")
        const sample=form.locator(':is(input[type="text"],input:not([type]),textarea):visible:enabled:not([readonly],[aria-readonly=true])').first()
        const value=await sample.count() ? await sample.evaluate(n=>n.value==="Draft"?"Edited":"Draft") : null
        if (value) await act(sample,"enter",value)
        return {parent:scope,button,sample,value}
      })
    }
    ensure(!await dialog.isVisible(),"Dialog already open at "+target)
    await privateControl(action,()=>act(button,"press"))
    // A settled page can host a dialog still replacing its controls after a read.
    await dialog.waitFor()
    await owner.settled(id)
    await dialog.and(page.locator(':not([aria-busy="true"])')).waitFor()
    guard()
    scope=dialog
  }
  return {dialog:scope,back}
}

// A blank submission is a refusal check. It never gives credit for a stored change.
// The caller supplies a disposable browser with service workers blocked, as for edits.
export async function verifyRequiredForms(options) {
  return guardReads(options.page,[options.owner],()=>checkRequiredForms(options))
}

async function checkRequiredForms({page,origin,requirements,owner}) {
  localOrigin(origin)
  ensure(owner?.visit && owner.settled && Array.isArray(requirements),"Missing form review host")
  ensure(new Set(requirements.map(r=>r.path)).size===requirements.length,"Duplicate form path")
  const results=[]
  const guard=()=>ensure(new URL(page.url()).origin===origin,"Review origin changed")
  const allow=(method,path)=>method==="POST" && owner.allow?.(method,path)===true
  for (const site of requirements) {
    const {page:id,path,fields,opener,steps,reason}=site
    const evidence={path,fields,...(steps?{steps}:{})}
    if (reason) { results.push({...evidence,reason}); continue }
    ensure(opener && fields.length && new Set(fields).size===fields.length,"Missing field or opener at "+path)
    const checked=[],selected=new Map()
    let pending
    // Exercise one completely blank form, then isolate each omission from valid siblings.
    for (const target of fields.length===1 ? [null] : [null,...fields]) {
      await guardedWrites(page,origin,allow,async(_,quiet,permit,until)=>{
        await owner.visit(id)
        await owner.settled(id)
        guard()
        const opened=await openRequired(page,site,owner,guard,target===null,selected)
        if (opened.reason) {
          ensure(target===null,"Opening path disappeared at "+path)
          pending=opened
          await page.goto("about:blank")
          quiet()
          return
        }
        const {dialog}=opened
        const form=dialog.locator("form")
        const controls=[]
        let ready=true
        for (const field of fields) {
          const scope=form.locator(byPath(field))
          const type="input,select,textarea"
          const control=scope.and(page.locator(type)).or(scope.locator(type))
          ensure(await control.count()===1 && await control.isVisible() &&
            await control.evaluate(n=>n.required && n.willValidate && n.checkVisibility({opacityProperty:true})),
            "Missing required control at "+field)
          await control.click({trial:true})
          const empty=!target || field===target
          const {select,value,example}=await control.evaluate(n=>{
            const select=n.tagName==="SELECT"
            const option=select && [...n.options].find(o=>!o.matches(":disabled") && o.value.trim())
            const example=select ? option?.value : n.type==="number" ? n.min || "1" :
              n.type==="date" ? n.min || "2000-01-15" : n.type==="email" ? "example@example.invalid" :
              n.type==="url" ? "https://example.invalid/" : n.type==="password" ? null : "Example"
            return {select,value:!!n.value,example}
          })
          if (empty && value) await act(control,select?"choose":"enter","")
          if (!empty && !value) {
            if (example==null) ready=false
            else await act(control,select?"choose":"enter",example)
          }
          controls.push({field,control,empty})
        }
        await owner.settled(id)
        for (const {control,empty,field} of controls) {
          if (empty) ensure(await control.evaluate(n=>n.willValidate && n.validity.valueMissing),
            "Empty value accepted at "+field)
          else if (!await control.evaluate(n=>n.willValidate && n.validity.valid && !!n.value)) ready=false
        }
        guard()
        quiet()
        if (ready) {
          const first=controls.find(c=>c.empty)
          await act(form.locator('button[type="submit"]'),"press")
          await until(owner.settled(id))
          guard()
          quiet()
          ensure(await form.isVisible() && await first.control.evaluate(n=>
            n===document.activeElement && !n.validity.valid),"Missing invalid focus at "+first.field)
          if (target || fields.length===1) checked.push(first.field)
        }
        if (opened.back) {
          const {parent,button,sample,value}=opened.back
          await page.keyboard.press("Escape")
          await dialog.waitFor({state:"hidden"})
          await owner.settled(id)
          guard()
          ensure(await parent.isVisible(),"Parent form lost at "+path)
          await privateControl(opener,()=>button.and(page.locator(":focus")).waitFor())
          ensure(!value || await privateControl(opener,()=>sample.inputValue())===value,"Parent draft lost at "+path)
          evidence.returned=true
          evidence.draftChecked=!!value
        }
        // End the document under the same write guard, including unload handlers.
        await page.goto("about:blank")
        quiet()
      })
      if (pending) break
    }
    results.push(pending ? {...evidence,...pending} :
      {...evidence,checked,passed:true,simulation:owner.simulation===true})
  }
  return results
}

// A field omitted in the model must start and stay blank. Track the values only inside
// the browser check so a refusal cannot discard or replace another control's draft.
async function creationDraft(dialog,fields,expected) {
  const values=[]
  for (const f of fields) {
    const present=Object.hasOwn(expected,f.key)
    const control=dialog.getByLabel(f.label,{exact:true})
    const value=await control.evaluate((n,{present,required})=>{
      if (!n.willValidate || !n.checkVisibility({opacityProperty:true}) ||
          n.required!==required || !!n.value!==present ||
          (required && !present ? !n.validity.valueMissing : !n.validity.valid)) return null
      return n.value
    },{present,required:f.required})
    ensure(value!==null,"Creation control does not match the draft at "+f.path)
    values.push(value)
  }
  return values
}

async function exerciseCollection({page,origin,owner,pair,binding,steps,receipt}) {
  const {insert,expected,post,get,del}=binding
  const {visit,settled,read}=owner
  const allow=(method,path)=>method==="POST" && path.split("?")[0]!==post &&
    owner.allow?.(method,path)===true
  const guard=()=>ensure(new URL(page.url()).origin===origin,"Review origin changed")
  const at=path=>page.locator("[data-ui-path="+JSON.stringify(path)+"]")
  const scope=at(pair.list)
  const table=scope.and(page.getByRole("table")).or(scope.getByRole("table"))
  const dialog=page.getByRole("dialog")
  const load=async()=>{guard(); return collectionRows(structuredClone(await read({method:"GET",path:get})),pair.key)}
  const arrive=async()=>{
    await visit(pair.page)
    await settled(pair.page)
    guard()
    await table.waitFor()
  }
  const label=expected[pair.column]
  let baseline,created,id,row
  const write=async(method,path,button,take,permit,until)=>{
    guard()
    permit(method,path,method==="POST"?expected:undefined)
    await act(button,"press")
    await until(dialog.waitFor({state:"hidden"}))
    await until(settled(pair.page))
    const {response}=await take(method,path)
    ensure(response.ok(),"Collection write refused")
    return response.status()
  }
  const visible=async()=>{
    await arrive()
    await row.waitFor()
    await row.getByText(label,{exact:true}).first().waitFor()
  }
  await guardedWrites(page,origin,allow,async (take,quiet,permit,until)=>{
    for (const step of steps) {
      guard()
      quiet()
      ensure(!step.refused,"Unexpected collection action")
      switch(step.do) {
        case "create": {
          await arrive()
          baseline=await load()
          if (label!=null) ensure(![...baseline.values()].some(v=>v[pair.column]===label),"Fixture row already present")
          await act(at(pair.opener),"press")
          await dialog.waitFor()
          ensure(await dialog.getAttribute("data-ui-path")===pair.path,"Wrong creation form")
          for (const [i,f] of insert.fields.entries()) {
            const control=dialog.getByLabel(f.label,{exact:true})
            ensure(await control.evaluate(n=>n.closest("[data-ui-path]")?.dataset.uiPath)===f.path,
              "Wrong creation field")
            if (receipt.fields) ensure(await control.inputValue()==="","Creation field already populated at "+f.path)
            if (Object.hasOwn(expected,f.key)) await act(control,"enter",pair.fields[i].change)
          }
          const submit=dialog.locator('button[type="submit"]')
          if (receipt.fields) {
            await settled(pair.page)
            const draft=await creationDraft(dialog,insert.fields,expected)
            guard()
            quiet()
            if (receipt.outcome==="blocked") {
              const missing=insert.fields.find(f=>f.required && !Object.hasOwn(expected,f.key))
              ensure(missing,"Missing refusal field")
              await act(submit,"press")
              await until(settled(pair.page))
              guard()
              quiet()
              ensure(await dialog.isVisible() && await dialog.getByLabel(missing.label,{exact:true})
                .evaluate(n=>n===document.activeElement && n.validity.valueMissing),
                "Missing invalid focus at "+missing.path)
              ensure(isDeepStrictEqual(draft,await creationDraft(dialog,insert.fields,expected)),
                "Rejected creation changed the draft")
              ensure(isDeepStrictEqual(await load(),baseline),"Rejected creation changed owner data")
              await arrive()
              quiet()
              receipt.unchanged=true
              receipt.focused=true
              return
            }
          }
          receipt.created=await write("POST",post,submit,take,permit,until)
          break
        }
        case "readback": {
          created=await load()
          id=freshRow(baseline,created,expected)
          row=table.locator("[data-ui-path="+JSON.stringify(pair.list+"/rows/"+id)+"]")
          await visible()
          break
        }
        case "request_removal": {
          ensure(id && isDeepStrictEqual(await load(),created),"Unverified deletion target")
          const path=pair.list+"/rows/"+id+pair.removal.slice(pair.list.length)
          const marker=row.locator(byPath(path))
          const button=await rowButton(page,marker,marker)
          guard()
          quiet()
          await act(button,"press")
          await dialog.waitFor()
          ensure(await dialog.getAttribute("data-ui-path")===pair.dialog.path,"Wrong confirmation")
          break
        }
        case "cancel":
          await act(dialog.getByRole("button",{name:pair.dialog.cancel,exact:true}),"press")
          await dialog.waitFor({state:"hidden"})
          break
        case "retain":
          ensure(isDeepStrictEqual(await load(),created),"Cancellation changed owner data")
          await visible()
          receipt.kept=true
          break
        case "remove":
          ensure(receipt.kept && isDeepStrictEqual(await load(),created),"Unverified cancellation")
          receipt.deleted=await write("DELETE",del(id),
            dialog.getByRole("button",{name:pair.dialog.label,exact:true}),take,permit,until)
          break
        case "restore":
          ensure(receipt.deleted && isDeepStrictEqual(await load(),baseline),"Collection was not restored")
          await arrive()
          ensure(await row.count()===0 && await table.getByText(label,{exact:true}).count()===0,
            "Removed row survived reload")
          receipt.restored=true
          break
        default: throw Error("Unsupported collection action")
      }
    }
    ensure(receipt.restored,"Incomplete collection witness")
  })
}

// An on-change form loads one record. Resolve the same literal path parameters on the
// read and write bindings. A field path must refer to an existing own member of that row.
function autosaveBinding({entry,trials},owner,origin,model) {
  const {site,keys,count}=entry, params=site.params??{}
  ensure(site.autosave && owner?.visit && owner.read && owner.settled && owner.transport &&
    model.replay?.system==="entaxis-ui-autosave/Form" && model.states===count &&
    site.fields.length===keys.length,"Incomplete autosave binding at "+site.path)
  ensure(model.coverage!=="transitions" || owner.simulation===true,
    "Transition coverage requires a disposable simulation")
  const route=(routes,methods)=>{
    const r=routes?.[0]
    ensure(routes?.length===1 && methods.includes(r.method) && Array.isArray(r.params) &&
      sameKeys(params,r.params),"Missing autosave route")
    const used=new Set()
    const path=r.path.replace(/\{([^{}]+)\}/g,(_,key)=>{
      ensure(r.params.includes(key) && typeof params[key]==="string" &&
        /^[\w-][\w.-]*$/.test(params[key]),"Invalid autosave parameter")
      used.add(key)
      return encodeURIComponent(params[key])
    })
    ensure(used.size===r.params.length && /^\/(?!\/)/.test(path) && !/[{}\\?#%]/.test(path) &&
      new URL(path,origin).href===origin+path,"Invalid autosave path")
    return {path,method:r.method}
  }
  const get=route(owner.transport.views[site.loads],["GET"])
  const put=route(owner.transport.commands[site.command],["PUT","PATCH"])
  return {get,put,params,coverage:autosaveCycle(model,trials)}
}

function fieldSlot(record,key) {
  const parts=key.split(".")
  let target=record
  for (const [i,k] of parts.entries()) {
    ensure(/^[a-zA-Z_][\w-]*$/.test(k) && !["__proto__","prototype","constructor"].includes(k) &&
      target && typeof target==="object" && !Array.isArray(target) && Object.hasOwn(target,k),
      "Missing owner field "+key)
    if (i===parts.length-1) return {target,k}
    target=target[k]
  }
}

// Take one snapshot of all the rendered controls after each save. A select may have
// a more specific nested choice path. Its field must still enclose the control.
async function formSnapshot(form,fields) {
  const controls=await form.evaluate((node,fields)=>fields.map(f=>{
    const candidates=[...node.querySelectorAll("input,select")].filter(el=>{
      for (let p=el;p && p!==node;p=p.parentElement) if (p.dataset.uiPath===f.path) return true
      return false
    })
    const el=candidates[0]
    if (candidates.length!==1 || !el.getClientRects().length || el.matches(":disabled") ||
        ![...el.labels].some(l=>l.textContent.trim()===f.label)) return null
    return {type:el.type,value:el.type==="checkbox"?el.checked:el.value,
      min:el.min,max:el.max,step:el.step,required:el.required,component:el.dataset.component,
      choices:el.options && [...el.options].filter(o=>!o.disabled).map(o=>o.value)}
  }),fields)
  for (const [i,f] of fields.entries()) {
    const type={toggle:"checkbox",number:"number",choice:"select-one",text:"text",tags:"text"}[f.kind]
    ensure(type && controls[i]?.type===type,"Unavailable autosave control at "+f.path)
    const c=controls[i],range=f.integer?.range
    if (f.component) ensure(c.component===f.component,"Wrong autosave component at "+f.path)
    if (range) ensure(c.min===String(range.minimum) && c.max===String(range.maximum) &&
      c.step==="1" && c.required===range.required,"Wrong integer constraints at "+f.path)
  }
  return controls
}

function alternative(f,control,value) {
  if (f.kind==="toggle" && typeof value==="boolean") return !value
  if (f.integer) {
    const {minimum,maximum,required}=f.integer.range
    if (!required && value===null) return minimum
    if (Number.isSafeInteger(value) && minimum<=value && value<=maximum) {
      if (minimum!==maximum) return value===minimum?maximum:minimum
      if (!required) return null
    }
    throw Error("No reversible integer alternative at "+f.path)
  }
  if (f.kind==="number" && Number.isSafeInteger(value)) {
    const lo=control.min===""?value-1:Number(control.min),hi=control.max===""?value+1:Number(control.max)
    if (Number.isSafeInteger(lo) && Number.isSafeInteger(hi) && lo<=value && value<=hi && lo<hi)
      return value===lo?hi:lo
  }
  if (f.kind==="choice" && (value===null || typeof value==="string")) {
    const next=control.choices.find(v=>v && v!==value)
    if (next && control.choices.includes(value??"")) return next
  }
  if (f.kind==="text" && typeof value==="string") return value==="sample"?"alternate":"sample"
  if (f.kind==="tags" && Array.isArray(value) && value.every(x=>typeof x==="string"))
    return isDeepStrictEqual(value,["sample"])?["alternate"]:["sample"]
  throw Error("No reversible autosave alternative at "+f.path)
}

const display=v=>Array.isArray(v)?v.join(", "):typeof v==="boolean"?v:String(v??"")

// Exercise refusals without ever granting a write permit. Keep drafts and row values private.
async function checkBoundaries(form,fields,settled,quiet,restore) {
  for (const f of fields) for (const {reason,draft} of f.integer?.refusals??[]) {
    const node=form.locator(byPath(f.path)).getByLabel(f.label,{exact:true})
    ensure(await node.evaluate(input=>input.validity.valid && input.getAttribute("aria-invalid")!=="true"),
      "Stale integer warning at "+f.path)
    await act(node,"enter",draft)
    await node.press("Enter")
    await node.blur()
    await settled()
    quiet()
    const refused=await node.evaluate((input,{draft,reason})=>{
      const id=input.getAttribute("aria-errormessage"),error=id && document.getElementById(id)
      const flag={below:"rangeUnderflow",above:"rangeOverflow",fraction:"stepMismatch",blank:"valueMissing"}[reason]
      return input.value===draft && input.validity[flag] && input.getAttribute("aria-invalid")==="true" &&
        !!error?.textContent.trim() && error.checkVisibility({opacityProperty:true,visibilityProperty:true}) &&
        [...error.getClientRects()].some(r=>r.width>0 && r.height>0)
    },{draft,reason})
    ensure(refused,"Missing integer refusal at "+f.path)
    await restore()
  }
}

async function exerciseAutosave({page,origin,owner,entry,trials,binding,report}) {
  const {site,fields}=entry, {get,put,params}=binding
  const form=page.locator("form[data-ui-path="+JSON.stringify(site.path)+"]")
  const allow=(method,path)=>method==="POST" && owner.allow?.(method,path)===true
  const guard=()=>ensure(new URL(page.url()).origin===origin,"Review origin changed")
  const read=async()=>{guard();return structuredClone(await owner.read(get))}
  const snapshot=async expected=>{
    guard()
    const controls=await formSnapshot(form,fields)
    for (const [i,f] of fields.entries()) {
      const {target,k}=fieldSlot(expected,f.key)
      ensure(controls[i].value===display(target[k]),"Stale autosave control at "+f.path)
    }
    return controls
  }
  const receipts=[]
  await guardedWrites(page,origin,allow,async(take,quiet,permit,until)=>{
    await owner.visit(site.page)
    await owner.settled(site.page)
    const baseline=await read(),expected=structuredClone(baseline)
    compare(baseline,params,"Autosave identity")
    const controls=await snapshot(baseline)
    const variants=new Map(fields.map((f,i)=>{
      const {target,k}=fieldSlot(baseline,f.key)
      return [f.key,{field:f,keep:target[k],change:alternative(f,controls[i],target[k])}]
    }))
    for (const t of trials) {
      guard()
      quiet()
      const variant=variants.get(t.field),f=variant.field,value=variant[t.inputs[t.field]]
      const {target,k}=fieldSlot(expected,f.key)
      target[k]=value
      let body=value
      for (const key of f.key.split(".").reverse()) body={[key]:body}
      for (const name of owner.carry??[]) {
        ensure(Object.hasOwn(baseline,name) && !Object.hasOwn(body,name) &&
          ["string","number","boolean"].includes(typeof baseline[name]),"Invalid autosave envelope")
        body[name]=baseline[name]
      }
      const {path,edge,state,field,setup,inputs,outcome}=t
      const receipt={path,edge,state,field,setup,inputs,outcome,simulation:owner.simulation===true,passed:false}
      receipts.push(receipt)
      report.receipts.push(receipt)
      // Only a request begun after the acknowledged write and before the owner reports the
      // page settled counts: the refresh is part of the page's answer to its write. A slow
      // earlier read or the driver's own subsequent GET must never certify a refresh.
      let ack,refresh
      const observe=r=>{
        if (r.url()===origin+put.path && r.request().method()===put.method) ack=r
      }
      const matches=r=>ack?.ok() && r.url()===origin+get.path && r.method()==="GET"
      const capture=r=>{if (!refresh && matches(r)) refresh=r}
      page.on("response",observe)
      page.on("request",capture)
      try {
        permit(put.method,put.path,body)
        const node=form.locator(byPath(f.path)).getByLabel(f.label,{exact:true})
        if (f.kind==="toggle") await act(node,"press")
        else if (f.kind==="choice") await act(node,"choose",display(value))
        else {
          await act(node,"enter",display(value))
          await node.press("Enter")
        }
        await until(owner.settled(site.page))
        const {response}=await take(put.method,put.path)
        ensure(response.ok() && response===ack,"Autosave write refused at "+f.path)
        receipt.status=response.status()
        const fresh=await refresh?.response()
        ensure(fresh?.ok(),"Missing or refused autosave refresh")
        const payload=await fresh.json()
        ensure(isDeepStrictEqual(owner.unwrap?owner.unwrap(payload):payload,expected),"Refetched autosave row differs")
        receipt.refetched=true
      } finally {
        page.off("response",observe)
        page.off("request",capture)
      }
      await owner.settled(site.page)
      ensure(isDeepStrictEqual(await read(),expected),"Independent autosave read differs")
      receipt.readback=true
      await snapshot(expected)
      quiet()
      entry.covered.add(JSON.stringify(fields.filter(f=>t.inputs[f.key]==="change").map(f=>f.path)))
    }
    ensure(isDeepStrictEqual(expected,baseline) && entry.covered.size===entry.count,"Autosave cycle incomplete")
    const restore=async()=>{
      await owner.visit(site.page)
      await owner.settled(site.page)
      await snapshot(baseline)
      ensure(isDeepStrictEqual(await read(),baseline),"Autosave restoration lost after reload")
    }
    await restore()
    await checkBoundaries(form,fields,()=>until(owner.settled(site.page)),quiet,restore)
  })
  receipts.at(-1).reloaded=true
  report.autosaveCoverage.push(binding.coverage)
  for (const b of entry.boundaries) report.boundaries.push({...b,passed:true,simulation:owner.simulation===true})
  for (const r of receipts) r.passed=true
  report.passed+=receipts.length
  report.remaining-=entry.covered.size
}

const inputValue=(field,value)=>field.kind==="tags" ? (value ? value.split(", ") : []) : value

// Bind a model to the owner's already published store. No labels, initial row IDs or
// route naming conventions are needed. All bindings are checked before the first fixture write.
function recordEditor(page,origin,entry,profile,owner) {
  const {site,keys,fields}=entry
  const {transport,read,write,volatile=[],conflicts,refusal}=owner
  ensure(owner.simulation===true && read && write && owner.visit && owner.settled && profile &&
    profile.path===site.path && sameKeys(profile.canonical,keys),"Missing disposable record owner or row profile")
  const matches=transport.stores.filter(s=>[s.edit,s.create,s.remove].includes(site.command))
  const store=matches[0]
  ensure(matches.length===1 && store.edit===site.command && store.edit!==store.create &&
    transport.stores.filter(s=>[s.create,s.edit,s.remove].includes(store.create)).length===1 &&
    !store.parent && store.parameter===profile.parameter &&
    store.rows===profile.view && store.detail===site.loads && store.rows!==store.detail &&
    store.key && !keys.includes(store.key) && !keys.includes(store.parameter) &&
    profile.creates.filter(c=>c===store.create).length===1 &&
    !volatile.some(k=>k===store.key || keys.includes(k)),"Ambiguous or unsupported record store")
  const post=fixtureRoute(transport.commands,store.create,["POST"],origin)
  const list=fixtureRoute(transport.views,store.rows,["GET"],origin)
  const edit=fixtureRoute(transport.commands,store.edit,["PATCH","PUT"],origin,store.parameter)
  const detail=fixtureRoute(transport.views,store.detail,["GET"],origin,store.parameter)
  const unique=Object.keys(profile.conflicts)
  ensure(unique.length ? conflicts?.length && refusal && sameKeys(profile.reserved,keys) &&
    unique.every(k=>keys.includes(k) && typeof profile.conflicts[k]==="string" && profile.conflicts[k]) :
    !Object.keys(profile.reserved).length,"Missing conflict fixture")
  const identity=item=>Object.fromEntries(Object.entries(item).filter(([k])=>!keys.includes(k) && !volatile.includes(k)))
  const values=record=>Object.fromEntries(fields.map(f=>[f.key,inputValue(f,record[f.key])]))
  const load=async()=>collectionRows(structuredClone(await read(list)),store.key)
  let id,stable,others
  const route=base=>({method:base.method,path:base.path+"/"+id})
  const check=async expected=>{
    const item=await read(route(detail))
    ensure(item?.[store.key]===id && isDeepStrictEqual(identity(item),stable),"Owner identity changed")
    ensure(keys.every(k=>isDeepStrictEqual(item[k],expected[k])),"Fixture readback mismatch")
    const rows=await load(),row=rows.get(id)
    rows.delete(id)
    ensure(row && isDeepStrictEqual(others,rows) && keys.every(k=>isDeepStrictEqual(row[k],expected[k])),
      "Owner collection changed unexpectedly")
    return Object.fromEntries(fields.map(f=>[f.key,f.kind==="tags"?item[f.key].join(", "):item[f.key]]))
  }
  return {
    method:edit.method,get path(){return route(edit).path},conflicts,refusal,unique,
    allow:(method,path)=>method==="POST" && path.split("?")[0]!==post.path && owner.allow?.(method,path)===true,
    async prepare({baseline}) {
      const expected=values(baseline)
      if (!id) {
        let before=await load()
        const create=async data=>{
          const answer=await write(post,data),after=await load()
          const key=freshRow(before,after,data)
          ensure(answer?.[store.key]===key,"Unconfirmed fixture identity")
          before=after
          return key
        }
        if (unique.length) {
          // A disposable fixture may already contain the conflicting value. That row
          // is evidence only. The edited identity must still come from a fresh POST.
          const reserved=values(profile.reserved)
          const occupied=unique.filter(field=>{
            const key=value=>{
              const v=owner.uniqueKey?owner.uniqueKey(site.command,field,value):value
              ensure(typeof v==="string" && v.length>0,"Invalid unique field projection")
              return v
            }
            const wanted=key(reserved[field])
            const matches=[...before.values()].filter(row=>row[field]!=null && row[field]!=="" &&
              key(row[field])===wanted)
            ensure(matches.length<=1,"Ambiguous occupied fixture")
            return matches.length===1
          })
          ensure(!occupied.length || occupied.length===unique.length,"Partially occupied fixture")
          if(!occupied.length)await create(reserved)
        }
        id=await create(expected)
        const initial=await read(route(detail))
        ensure(initial?.[store.key]===id,"Unexpected fixture detail")
        stable=structuredClone(identity(initial))
        before.delete(id)
        others=before
      } else {
        ensure((await write(route(edit),expected))?.[store.key]===id,"Unconfirmed fixture update")
      }
      await check(expected)
    },
    async arrive() {
      await owner.visit(site.page)
      await owner.settled(site.page)
    },
    async open() {
      const row=profile.list+"/rows/"+id
      const path=row+profile.opener.slice(profile.list.length)
      const marker=page.locator(byPath(row)).locator(byPath(path))
      const button=marker.and(page.getByRole("button")).or(marker.getByRole("button"))
      await privateControl(profile.opener,async()=>act(await rowButton(page,marker,button),"press"))
    },
    patch(changed,outcome,stored) {
      return Object.fromEntries(changed.map(f=>{
        const value=outcome==="saved" ? stored[f.key] : f.intent==="conflict" ? profile.conflicts[f.key] :
          f.intent==="clear" ? "" : profile.canonical[f.key]
        return [f.key,inputValue(f,value)]
      }))
    },
    settled:()=>owner.settled(site.page),
    read:(_site,expected)=>check(values(expected))
  }
}

// A common row editor contract. The application owns authentication and synthetic seed data.
// Resolve routes only from the caller's checked transport, never from untrusted input values.
export function rowEditor({page,transport,owner,request,visit,settled}) {
  const {command,id,opener,rowKey,create,reserved,identity,conflicts} = owner
  const endpoint = (table,key) => {
    const routes = table[key]
    ensure(routes?.length === 1, "Expected one route for "+key)
    const {method,path} = routes[0]
    const pathWithId = path.replace("{id}",encodeURIComponent(id))
    ensure(/^\/(?!\/)/.test(pathWithId) && !/[{}\\?#]/.test(pathWithId),"Invalid row route")
    return {method,path:pathWithId}
  }
  const route = endpoint(transport.commands,command)
  ensure(["PUT","PATCH"].includes(route.method),"Expected a partial update")
  let seeded = false, stable
  return {
    ...route,transport,conflicts,refusal:owner.refusal,allow:owner.allow,
    async prepare({site,baseline}) {
      if (!seeded && reserved) {
        const insert = endpoint(transport.commands,create)
        ensure(insert.method === "POST","Expected a fixture creation route")
        await request(insert,reserved)
        seeded = true
      }
      const values = {...baseline}
      for (const f of site.fields) {
        if (f.kind === "tags") values[f.key] = values[f.key] ? values[f.key].split(", ") : []
      }
      stable = identity(await request(route,values))
      await visit(site.page)
    },
    open({expected}) {
      return page.getByRole("row").filter({hasText:expected[rowKey]})
        .getByRole("button",{name:opener,exact:true}).click()
    },
    settled:site => settled(site.page),
    async read(site) {
      const read = endpoint(transport.views,site.loads)
      ensure(read.method === "GET","Expected an independent read")
      const item = await request(read)
      ensure(isDeepStrictEqual(identity(item),stable),"Owner identity changed")
      const result = {...item}
      for (const f of site.fields) {
        if (f.kind === "tags") result[f.key] = item[f.key].join(", ")
      }
      return result
    }
  }
}

// Exercise a partial edit. Owners choose the opener, route and data. Shared assertions cover every
// changed and untouched field, the patch shape, feedback, persistence, dismissal and reopening.
export async function exploreEdits(options) {
  const {page,owners={},collectionOwner,autosaveOwner,requiredOwner,recordOwner,report={}}=options
  const sources=[collectionOwner,autosaveOwner,requiredOwner,recordOwner,...Object.values(owners)]
  const reset=()=>{
    for(const key of Object.keys(report))delete report[key]
    Object.assign(report,{complete:false,models:[],receipts:[],collections:[],requirements:[],passed:0})
  }
  reset()
  return guardReads(page,sources,()=>reviewEdits({...options,report}),reset)
}

async function reviewEdits({page,plan,owners={},origin,report,observe,collectionOwner,autosaveOwner,requiredOwner,recordOwner,home}) {
  localOrigin(origin)
  const guard = () => ensure(new URL(page.url()).origin === origin, "Review origin changed")
  const {sites,groups} = partition(plan)
  const automatic=new Map(),editors=new Map()
  for (const group of groups.values()) {
    const {entry}=group,{site}=entry
    if (group.trials[0].setup==="autosave") {
      entry.boundaries=entry.fields.flatMap(f=>(f.integer?.refusals??[]).map(({reason})=>({
        path:f.path,component:f.component,reason
      })))
      const model=plan.models.find(m=>m.path===site.path)
      automatic.set(entry,autosaveBinding(group,autosaveOwner,origin,model))
    } else if (!editors.has(entry)) {
      if (Object.hasOwn(owners,site.command)) editors.set(entry,owners[site.command])
      else {
        const selected=plan.records?.filter(p=>p.path===site.path)
        ensure(recordOwner && selected?.length===1,"Missing or ambiguous record owner at "+site.path)
        editors.set(entry,recordEditor(page,origin,entry,selected[0],recordOwner))
      }
    }
  }
  const total = [...sites.values()].reduce((n,s) => n+s.count,0)
  const {models,runs}=plan.collection ? collectionRuns(plan.collection,sites,collectionOwner,origin) :
    {models:[],runs:[]}
  const allModels=[...plan.models,...models]
  const edited=new Set(plan.models.map(m=>m.path))
  ensure(new Set(allModels.map(m=>m.path)).size===allModels.length && !runs.some(({pair})=>
    edited.has(pair.path) || edited.has(pair.removal)),"Repeated collection sites")
  const expected=[...plan.trials.map(trialKey),
    ...[...automatic.keys()].flatMap(entry=>entry.boundaries.map(boundaryKey)),
    ...runs.map(t=>collectionKey(t.receipt)),
    ...(requiredOwner ? plan.requirements.map(requiredKey) : [])]
  const recordPaths=[...editors].filter(([,owner])=>owner?.patch).map(([entry])=>entry.site.path)
  Object.assign(report,{recordPaths,models:allModels,planned:plan.trials.length,passed:0,complete:false,total,remaining:total,
    receipts:[],boundaries:[],autosaveCoverage:[],collections:[],collectionPlanned:runs.length,gaps:[],expected})
  for (const run of runs) {
    const {binding,receipt}=run
    receipt.passed=false
    report.collections.push(receipt)
    try {
      await exerciseCollection({page,origin,owner:collectionOwner,...run})
    } catch (error) {
      if (error instanceof ReviewFailure) throw error
      throw new ReviewFailure("Cannot verify private collection at "+receipt.path)
    }
    receipt.passed=true
    // Missing required fields prove a refusal, never a saved combination. All successful
    // subsets exercise the same deletion site, which can count only once.
    if (receipt.outcome==="blocked") continue
    for (const s of [binding.insert,binding.remove]) {
      const mask=JSON.stringify(s.fields.filter(f=>Object.hasOwn(binding.expected,f.key)).map(f=>f.path))
      if (!s.covered.has(mask)) report.remaining--
      s.covered.add(mask)
    }
  }
  const dialog = page.getByRole("dialog")
  const button = name => dialog.getByRole("button",{name,exact:true})
  const control = f => dialog.getByLabel(f.label,{exact:true})
  const values = async fields => Object.fromEntries(await Promise.all(
    fields.map(async f => [f.key,await control(f).inputValue()])))
  const observed = new Set()
  for (const {entry,trials} of groups.values()) {
    const {site,fields,covered,count} = entry
    if (automatic.has(entry)) {
      try {
        await exerciseAutosave({page,origin,owner:autosaveOwner,entry,trials,binding:automatic.get(entry),report})
      } catch (error) {
        if (error instanceof ReviewFailure) throw error
        throw new ReviewFailure("Cannot verify private autosave at "+site.path)
      }
      continue
    }
    const owner = editors.get(entry)
    ensure(owner, "Missing owner for " + site.command)
    const seeds = trials.filter(t => t.outcome === "unchanged")
    ensure(seeds.length === 1, "Missing or repeated baseline at " + site.path)
    const {setup,expected:baseline} = seeds[0]
    guard()
    const open = async expected => {
      guard()
      await owner.open({site,expected})
      await dialog.waitFor()
      ensure(await dialog.getAttribute("data-ui-path")===site.path,"Wrong editor at "+site.path)
      for (const f of fields) {
        const path = await control(f).evaluate(n=>n.closest("[data-ui-path]")?.dataset.uiPath)
        ensure(path===f.path,"Wrong control at "+f.path)
      }
      compare(await values(fields),expected,"Open")
    }
    const change = async (changed,draft) => {
      for (const field of changed) await act(control(field),"enter",draft[field.key])
    }
    const close = async () => {
      if (owner.patch) await page.keyboard.press("Escape")
      else await act(button(owner.close ?? "Close"),"press")
      await dialog.waitFor({state:"hidden"})
    }
    const drive=async run=>{
      try {
        await owner.prepare({site,setup,baseline})
        const interact=owner.patch ? guardedWrites : observeWrites
        await interact(page,origin,owner.allow,run)
      } catch (error) {
        if (error instanceof ReviewFailure) throw error
        throw new ReviewFailure("Cannot verify private editor at "+site.path)
      }
    }
    await drive(async (take,quiet,permit,until=wait=>wait)=>{
      await owner.arrive?.()
      for (const t of trials) {
        const changed = fields.filter(f => t.inputs[f.key] !== "keep")
          .map(f => ({...f,intent:t.inputs[f.key]}))
        const receipt = {state:t.state,witnesses:t.witnesses,path:t.path,setup,inputs:t.inputs,outcome:t.outcome,passed:false}
        report.receipts.push(receipt)
        const submit = async (outcome,stored) => {
          guard()
          quiet()
          if (permit && (outcome==="saved" || outcome==="conflict"))
            permit(owner.method,owner.path,owner.patch(changed,outcome,stored))
          await act(permit ? dialog.locator('button[type="submit"]') : button(owner.save ?? "Save"),"press")
          if (outcome === "invalid" || outcome === "conflict") {
            await until(dialog.getByRole("alert").filter({hasText:/\S/}).first().waitFor())
            const invalid=changed.filter(f=>f.intent===outcome)
            if (outcome==="invalid" || owner.unique && changed.filter(f=>owner.unique.includes(f.key) &&
                f.intent!=="clear").length===1) {
              ensure((await Promise.all(invalid.map(f => control(f).evaluate(el =>
                el.getAttribute("aria-invalid") === "true" && el === document.activeElement)))).some(Boolean),
                "Invalid field lacks focus or feedback")
            }
          } else {
            await until(dialog.waitFor({state:"hidden"}))
            await until(owner.settled?.(site))
          }
          guard()
          if (outcome !== "saved" && outcome !== "conflict") return null
          const {response,body} = await take(owner.method,owner.path)
          ensure(outcome==="saved" ? response.ok() :
            owner.conflicts.includes(response.status()) && await owner.refusal(response)===true,
            "Unexpected write response")
          ensure(sameKeys(body,changed.map(f => f.key)), "Unexpected patch fields")
          if (outcome==="saved") for (const f of changed) {
            const value = stored[f.key]
            const expected = inputValue(f,value)
            ensure(JSON.stringify(body[f.key])===JSON.stringify(expected),"Incorrect patch value for "+f.key)
          }
          return response.status()
        }
        await open(baseline)
        if (observe && !observed.has(site.path)) {
          await observe({site,dialog,page,measure:()=>measureForm({page,dialog})})
          observed.add(site.path)
          compare(await values(fields),baseline,"After measurement")
        }
        await change(changed,t.draft)
        receipt.status = await submit(t.outcome,t.expected)
        compare(await owner.read(site,t.expected),t.expected,"Stored record")
        if (permit) Object.assign(receipt,{simulation:true,readback:true,refused:t.outcome==="conflict"})
        let saved=t.outcome==="saved" ? t.expected : null
        if (t.outcome === "invalid" || t.outcome === "conflict") {
          compare(await values(fields),t.draft,"Rejected draft")
          if (t.outcome==="conflict" && permit) {
            // Correct the draft in the same dialog using a valid Core witness for
            // exactly this field set. Never infer replacement values from the DOM.
            const retry=trials.find(x=>x.outcome==="saved" && fields.every(f=>
              (x.inputs[f.key]!=="keep") === (t.inputs[f.key]!=="keep")) &&
              changed.every(f=>x.inputs[f.key]==="change"))
            ensure(retry,"Missing correction witness")
            await change(changed,retry.draft)
            receipt.retry=await submit("saved",retry.expected)
            compare(await owner.read(site,retry.expected),retry.expected,"Corrected record")
            saved=retry.expected
          } else await close()
        }
        if (saved) {
          await open(saved)
          await change(changed,baseline)
          await submit("saved",baseline)
          compare(await owner.read(site,baseline),baseline,"Restored record")
          receipt.restored=true
        }
        guard()
        quiet()
        receipt.passed = true
        report.passed++
        if (t.outcome === "saved" || t.outcome === "unchanged") {
          const mask = JSON.stringify(changed.map(f => f.path))
          if (!covered.has(mask)) report.remaining--
          covered.add(mask)
        }
      }
    })
    ensure(covered.size === count,"Missing accepted changes at " + site.path)
  }
  if (observe?.results) ensure([...editors.keys()].every(({site})=>
    observe.results.filter(r=>r.path===site.path && r.measured.length).length===1),
    "Missing or repeated form measurements")
  if (requiredOwner) report.requirements=await checkRequiredForms({
    page,origin,requirements:plan.requirements,owner:requiredOwner
  })
  report.gaps = [...sites.values()].filter(s => s.covered.size < s.count)
    .map(({site,count,covered}) => ({path:site.path,command:site.command,remaining:count-covered.size}))
  requireSelected(report)
  report.complete = report.remaining === 0 && report.requirements.every(r=>r.passed && r.checked.length===r.fields.length)
  if(plan.coverage)report.coverage=editCoverage(plan,report,home)
  return report
}

// One ready screen state, one declared spacing property. Capture the full component
// tree on each pass. Do not retain any control values or change the project's files.
export async function measureLayout({page,element,property},sizes,gaps) {
  ensure(/^--[a-z][a-z0-9-]*$/.test(property) && gaps.length && gaps.every(n=>Number.isSafeInteger(n) && n>=0),
    "Invalid spacing trial")
  const viewport=page.viewportSize(), rows=[]
  ensure(viewport && sizes.length && sizes.every(([w,h])=>[w,h].every(n=>Number.isSafeInteger(n) && n>0)),
    "Expected viewport dimensions")
  ensure(await element.evaluate((node,p)=>getComputedStyle(node).getPropertyValue(p).trim()!=="",property),
    "Undeclared spacing property")
  const target=await element.elementHandle()
  const original=await target.getAttribute("style")
  const start=await page.evaluate(()=>[location.href,scrollX,scrollY])
  try {
    for (const [width,height] of sizes) {
      await page.setViewportSize({width,height})
      await page.evaluate(()=>window.scrollTo({top:0,left:0,behavior:"instant"}))
      const variants=[]
      for (const gap of gaps) {
        const gutter=await target.evaluate(async (node,{property,gap,width,height})=>{
          node.style.setProperty(property,gap+"px")
          await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))
          if (!node.isConnected || innerWidth!==width || innerHeight!==height ||
              getComputedStyle(node).getPropertyValue(property).trim()!==gap+"px") return -1
          return innerWidth-document.documentElement.clientWidth
        },{property,gap,width,height})
        ensure(gutter>=0 && page.url()===start[0],"Layout trial did not reach the requested state")
        const {components}=await observePage(page,null,{trial:null})
        variants.push({gap,gutter,nodes:components})
      }
      rows.push({width,height,variants})
    }
    return rows
  } finally {
    try {
      await target.evaluate((node,value)=>{
        // Reading the attribute synchronizes pending CSSOM changes before removal.
        if (node.getAttribute("style")===value) return
        if (value===null) node.removeAttribute("style")
        else node.setAttribute("style",value)
      },original)
    } finally {
      await target.dispose()
      await page.setViewportSize(viewport)
      await page.evaluate(([,left,top])=>window.scrollTo({left,top,behavior:"instant"}),start)
    }
  }
}

// Observe a dialog in isolation. Keep all geometry relative to its own scrollport and restore
// the original inline style and viewport before entering any draft.
export async function measureForm({page,dialog},sizes=[[320,568],[568,320],[390,844],[768,1024],[1280,840]]) {
  const viewport = page.viewportSize()
  const form = dialog.locator("form")
  const original = await form.getAttribute("style")
  const rows = []
  try {
    for (const [width,height] of sizes) {
      await page.setViewportSize({width,height})
      const variants = await form.evaluate(async (form,original) => {
        await document.fonts.ready
        const pane = form.closest('dialog,[role="dialog"]')
        const controls = [...form.querySelectorAll("input:not([type=hidden]),textarea,select,button")]
          .filter(c => !c.closest("[hidden]"))
        const reset = () => original === null ? form.removeAttribute("style") : form.setAttribute("style",original)
        reset()
        const baseline = parseFloat(getComputedStyle(form).rowGap)
        if (!Number.isFinite(baseline) || baseline < 12) throw new Error("No 12px spacing range on this form")
        const styles = controls.map(c => c.getAttribute("style"))
        const scroll = pane.scrollTop
        try {
          pane.scrollTop = 0
          return [0,4,8,12].map(gap => {
            reset()
            if (gap) {
              form.style.rowGap = (baseline-gap)+"px"
              // All changed candidates must meet the same minimum target size.
              for (const c of controls) if (c.getBoundingClientRect().height < 44) c.style.minBlockSize = "44px"
            }
            const paneRect = pane.getBoundingClientRect()
            const box = form.getBoundingClientRect()
            const targets = controls.map(c => {
              const r = c.getBoundingClientRect()
              const visible = c.checkVisibility({opacityProperty:true,visibilityProperty:true})
              return {width:r.width,height:r.height,missing:!r.width || !r.height || !visible,
                reach:Math.max(0,Math.ceil(r.bottom-paneRect.bottom)),
                outside:r.left < paneRect.left-1 || r.right > paneRect.right+1 || r.top < paneRect.top-1 ||
                  r.bottom > paneRect.top+pane.scrollHeight+1}
            })
            const clipped = [form,...form.querySelectorAll("*")].some(el => {
              const css = getComputedStyle(el)
              return (el.scrollWidth>el.clientWidth+1 && ["hidden","clip"].includes(css.overflowX)) ||
                (el.scrollHeight>el.clientHeight+1 && ["hidden","clip"].includes(css.overflowY))
            })
            return {gap,targets,height:Math.ceil(box.height),scroll:pane.scrollHeight-pane.clientHeight,
              overflow:Math.max(0,pane.scrollWidth-pane.clientWidth),clipped:Number(clipped)}
          })
        } finally {
          reset()
          controls.forEach((c,i) => styles[i] === null ? c.removeAttribute("style") : c.setAttribute("style",styles[i]))
          pane.scrollTop = scroll
        }
      },original)
      rows.push({width,height,variants})
    }
  } finally {
    await page.setViewportSize(viewport)
  }
  return rows
}

// Replay from a fresh page with Playwright's keyboard. No focus or value assignment.
// Selecting an already selected option cannot produce a native change event.
async function keyboardPaths(page,child,url,plan,walking=false) {
  const controls = new Map(plan.observed.map(s=>[s.path.at(-1),s]));
  const sequence = walking ? plan.walk : plan;
  const paths = [];
  for (const {index} of sequence.keyboard) {
    const path = sequence.paths[index];
    await child.goto(url);
    await page.evaluate(()=>screenKeys.start());
    for (const move of path) {
      const {id,key,resetSearch} = await page.evaluate(move=>screenKeys.target(move),move);
      // Consecutive letters form one search until the native select loses focus.
      if (resetSearch) {
        await page.keyboard.press("Tab");
        await page.keyboard.press("Shift+Tab");
        assert(await child.evaluate(id=>document.activeElement===document.getElementById(id),id),
          "Focus did not return to the choice");
      }
      if (id) {
        const seen = new Set();
        for (;;) {
          const current = await child.evaluate(()=>document.activeElement.id);
          if (current===id) break;
          assert(!seen.has(current) && seen.size<=controls.size,"Cannot reach "+id+" from the keyboard");
          seen.add(current);
          await page.keyboard.press("Tab");
        }
      }
      await page.keyboard.press(key);
      if (key==="Escape") await child.locator("dialog[open]").waitFor({state:"detached"});
      await page.evaluate(({move,walking})=>screenKeys.check(move,walking),{move,walking});
    }
    const events = await page.evaluate(()=>screenKeys.events);
    paths.push({index,events});
  }
  return paths;
}

// Exercise a public, finite preview. Gestures and expected outcomes come from the Headless
// projection. No application selectors, row values or state transitions are defined here.
export async function replayScreen(browser,files,plan,{audit,probe,colorScheme="light"}={}) {
  assert(plan.paths.length && plan.observed.length);
  const errors = [];
  const page = await browser.newPage({colorScheme,serviceWorkers:"block"});
  // Each wait ends on its own event: a document that loaded, a dialog that closed. The caller's
  // one bound for its job ends a replay that never gets there.
  page.setDefaultTimeout(0);
  try {
    const origin = "https://screen.invalid/";
    page.on("pageerror",error=>errors.push(error.message));
    await page.route("**/*",route=>{
      const url = route.request().url();
      const file = url.slice(origin.length);
      if(url===origin) return route.fulfill({contentType:"text/html",body:"<!doctype html><body style='margin:0'></body>"});
      if(!url.startsWith(origin) || !Object.hasOwn(files,file)) { errors.push("Unknown screen asset"); return route.abort(); }
      const type = {"js":"text/javascript","css":"text/css","html":"text/html"}[file.split(".").pop()];
      return route.fulfill({contentType:type,body:files[file]});
    });
    await page.goto(origin);
    for(const name of probe?["preview","observation","geometry","evolve"]:["preview","observation"])
      await page.addScriptTag({path:fileURLToPath(new URL("../../runner/assets/"+name+".js",import.meta.url))});
    const results = [];
    for(const [width,height] of [[320,568],[375,700],[768,1024],[1280,800]]) {
      await page.setViewportSize({width,height});
      const result = await page.evaluate(async ({first,paths,observed})=>{
        const frame = document.createElement("iframe");
        frame.style.cssText = "border:0;width:100vw;height:100vh;display:block";
        const views = new Map(), controls = new Map(observed.map(s=>[s.path.at(-1),s]));
        let attempts = 0;
        function check(doc,index) {
          if (!views.size) {
            const data = JSON.parse(doc.querySelector("main[data-preview]").dataset.preview);
            if (Object.keys(data).sort().join()!=="controls,playback" ||
                Object.keys(data.playback).sort().join()!=="first,frames")
              throw Error("Unexpected preview data");
          }
          const values = {};
          for(const [id,site] of controls) {
            const el = doc.getElementById(id);
            if(!el) throw Error("Missing "+id);
            const expected = site.values[index];
            const value = el.localName==="dialog" ? (el.open ? "open" : "closed") :
              el.localName==="select" ? el.value : el.textContent;
            if(expected!==null) values[id]=value;
            if(expected!==null && value!==expected) throw Error("Readback "+id+" in "+index);
            if(["ActionButton","Choice"].includes(site.control) && el.disabled===!!site.actions[index].length)
              throw Error("Guard "+id+" in "+index);
            if (site.control==="Choice") for (const option of el.options) {
              if (option.disabled===site.actions[index].some(m=>m.value===option.value))
                throw Error("Option guard "+option.id+" in "+index);
            }
            if (site.control==="SubmitButton" && el.disabled===!!controls.get(el.form.id).actions[index].length)
              throw Error("Submit guard "+id+" in "+index);
          }
          if(!views.has(index)) views.set(index,{values,nodes:readObservation(doc).components});
        }
        // A fresh document for each shortest path prevents one path from seeding the next.
        for(const path of paths) {
          const ready = new Promise(resolve=>frame.onload=resolve);
          frame.src = "index.html";
          if(!frame.isConnected) document.body.append(frame);
          await ready;
          const doc = frame.contentDocument;
          check(doc,first);
          for(const {id,value,to} of path) {
            const el = doc.getElementById(id);
            switch(controls.get(id).control) {
              case "Form": el.querySelector('button[type="submit"]').click(); break;
              case "Choice":
                el.value=value;
                el.dispatchEvent(new frame.contentWindow.Event("change",{bubbles:true}));
                break;
              case "Dialog": el.requestClose(); break;
              case "ActionButton": el.focus(); el.click(); break;
              default: throw Error("Missing gesture "+id);
            }
            attempts++;
            check(doc,to);
          }
        }
        // Use the same readback and guard assertions on the independent keyboard run.
        const snapshots=new Map();
        globalThis.screenKeys = {
          start() {
            const doc = frame.contentDocument;
            check(doc,first);
            this.events=[];
            this.invokers=new Map();
            this.modal=doc.querySelector("dialog:modal");
            this.trigger=null;
            for(const type of ["click","submit","change","cancel"]) doc.addEventListener(type,event=>{
              const el=event.target;
              if(type==="click" && el.type==="submit") return;
              if(!event.isTrusted) throw Error("Synthetic "+type);
              this.trigger=doc.activeElement;
              this.events.push({id:el.id,value:type==="change" ? el.value : ""});
            },true);
          },
          target({id,value}) {
            const el = frame.contentDocument.getElementById(id);
            switch(controls.get(id).control) {
              case "Dialog": return {key:"Escape"};
              case "Form": return {id:el.querySelector('button[type="submit"]').id,key:"Enter"};
              case "Choice": {
                const options=Array.from(el.options);
                const next=options.findIndex(o=>o.value===value);
                if(next<0 || Math.abs(next-el.selectedIndex)!==1) throw Error("Unsupported keyboard selection");
                // macOS opens the picker on arrows. Prefer one unambiguous native
                // typeahead key so each model move still emits just one change.
                const initial=option=>option.label.trimStart().toLowerCase().charAt(0);
                const key=initial(options[next]);
                if (/^[a-z0-9]$/.test(key) && !options.some((o,i)=>
                  i!==next && o.matches(":enabled") && initial(o)===key))
                  return {id,key,resetSearch:this.events.at(-1)?.id===id};
                return {id,key:next>el.selectedIndex ? "ArrowDown" : "ArrowUp"};
              }
              case "ActionButton": return {id,key:"Enter"};
              default: throw Error("Missing keyboard gesture "+id);
            }
          },
          visits:[],snapshots:[],
          async check({to},walking) {
            const doc=frame.contentDocument;
            if (walking) await new Promise(resolve=>frame.contentWindow.requestAnimationFrame(resolve));
            check(doc,to);
            const modal=doc.querySelector("dialog:modal");
            if(modal && !modal.contains(doc.activeElement)) throw Error("Focus escaped the dialog");
            if(this.modal && !this.modal.open) {
              const opener=this.invokers.get(this.modal);
              if(opener && doc.activeElement!==opener) throw Error("Focus did not return to the opener");
              this.invokers.delete(this.modal);
            }
            if(modal && modal!==this.modal && !this.invokers.has(modal)) this.invokers.set(modal,this.trigger);
            this.modal=modal;
            this.trigger=null;
            // A second visit to the same model state may have different layout or focus.
            if (walking) {
              const nodes=readObservation(doc).components;
              const signature=JSON.stringify(nodes);
              if(!snapshots.has(signature)) snapshots.set(signature,this.snapshots.push(nodes)-1);
              this.visits.push({state:to,index:snapshots.get(signature)});
            }
          }
        };
        return {attempts,paths:paths.length,views:[...views].map(([state,view])=>({state,...view}))};
      },plan);
      assert.equal(result.views.length,plan.observed[0].values.length);
      const child = page.frames()[1];
      if(audit)await audit(page,child,origin);
      result.keyboard = await keyboardPaths(page,child,origin+"index.html",plan);
      assert.deepEqual(result.keyboard,plan.keyboard,"Unexpected keyboard sequence");
      if (plan.walk) {
        const walked=await keyboardPaths(page,child,origin+"index.html",plan,true);
        assert.deepEqual(walked,plan.walk.keyboard,"Unexpected walk events");
        const {visits,snapshots}=await page.evaluate(()=>({visits:screenKeys.visits,snapshots:screenKeys.snapshots}));
        result.visits=visits.map(({state,index})=>({state,nodes:snapshots[index]}));
        assert.deepEqual(result.visits.map(v=>v.state),plan.walk.paths.flat().map(m=>m.to),
          "Walk did not visit its planned states");
      }
      await page.evaluate(()=>document.querySelector("iframe").remove());
      results.push({width,height,...result});
    }
    const trials=probe ? await probe(page) : [];
    assert.deepEqual(errors,[]);
    return {results,trials};
  } finally {await page.close();}
}

// Host only the packaged disposable service. Restart with the same private journal to
// distinguish a confirmed write from a screen update or an in-memory change. The service
// starts when it prints its address or fails when it exits; only the job's bound ends a
// start that does neither.
async function withService(home,work,args,visit,deadline) {
  const bin=process.env.SPEC_BIN || (home && existsSync(join(home,"bin/spec")) ? join(home,"bin/spec") : "spec")
  const child=spawn(bin,args,{cwd:work,
    env:{...process.env,HOME:work,TMPDIR:work},stdio:["ignore","ignore","pipe"]})
  const lines=createInterface({input:child.stderr})
  const stopped=once(child,"exit")
  let timer
  try {
    const ready=new Promise((resolve,reject)=>{
      timer=setTimeout(()=>reject(new Error("The service did not start within the job's bound")),
        Math.max(0,deadline-Date.now()))
      lines.on("line",line=>{
        const bound=line.match(/^serving \S+ on (http:\/\/127\.0\.0\.1:\d+)\b/)
        if(bound)resolve(bound[1])
      })
    })
    const origin=await Promise.race([ready,stopped.then(()=>{throw Error("Service unavailable")})])
    clearTimeout(timer)
    localOrigin(origin)
    return await visit(origin)
  } finally {
    clearTimeout(timer)
    lines.close()
    if(child.exitCode===null && child.signalCode===null)child.kill("SIGTERM")
    await stopped
  }
}

// Only a declared refusal witness permits a session switch and conflicting draft.
async function refusalWitness(page,site,fixture,query,read,gate) {
  const keys=Object.keys(site.expected)
  ensure(keys.length===1 && fixture.peer && fixture.peer!==fixture.principal &&
    fixture.conflict && fixture.challenge===412 && fixture.duplicate===409,"Invalid refusal witness")
  const before=await read(query)
  const screen=page.locator("main[data-screen="+JSON.stringify(site.screen)+"]")
  const button=screen.locator("button[data-element="+JSON.stringify(site.element)+"]")
  const field=screen.locator("input[name="+JSON.stringify(keys[0])+"]")
  const submit=async(value,status,switched)=>{
    await field.fill(value)
    gate.peer=switched
    gate.remaining=1
    const [response]=await Promise.all([
      page.waitForResponse(r=>r.request().method()==="POST" && r.url()===gate.target),
      keyboardSubmit(page,button)
    ])
    gate.peer=false
    ensure(!gate.remaining && response.status()===status,"Unexpected refusal")
    ensure(isDeepStrictEqual(before,await read(query)),"Refusal changed the owner")
  }
  await submit(site.expected[keys[0]],fixture.challenge,true)
  await page.locator("body[data-screen="+JSON.stringify(fixture.away)+"]").waitFor()
  ensure(!await field.count(),"Stale session retained a draft")
  await gate.open()
  await submit(fixture.conflict,fixture.duplicate,false)
  await screen.locator("[data-element="+JSON.stringify(fixture.refused)+"]").waitFor()
  ensure(await field.isEditable() && await button.isEnabled(),"Conflict blocked recovery")
}

// Reuse the catalog binding and independent readback for every operation in owner order.
// Each viewport observes the same post-submit state. A replay has its own empty journal.
// No wait has a clock of its own; the caller's deadline is the one bound of its job.
export async function replayServed(browser,{args,config,fixture},home,work,colorScheme,deadline) {
  const {sites,bindings,checks,session,base}=config
  assert(Number.isFinite(deadline),"Missing the job's bound")
  const context=await browser.newContext({colorScheme,serviceWorkers:"block",viewport:{width:1280,height:800}})
  context.setDefaultTimeout(0)
  const read=async(origin,path)=>{
    const response=await context.request.get(origin+path,{maxRedirects:0,timeout:0,headers:{
      authorization:fixture.principal,"cache-control":"no-cache"}})
    ensure(response.ok(),"Independent query failed")
    return response.json()
  }
  const saved=new Map(),verified=new Set(),failedSites=new Set(),samples=[]
  let refused=0
  try {
    await withService(home,work,args,async origin=>{
      const get=path=>read(origin,path)
      for(const {site,readback} of checks) {
        const key=site.screen+"/"+site.element
        const lookup=sites.find(s=>s.screen===site.screen && s.element===readback.element && s.kind==="query")
        const query=endpoint(bindings,lookup,"GET",origin).path
        const page=await context.newPage()
        const screen=page.locator("main[data-screen="+JSON.stringify(site.screen)+"]")
        const button=screen.locator("button[data-element="+JSON.stringify(site.element)+"]")
        const gate={target:origin+endpoint(bindings,site,"POST",origin).path,remaining:0,peer:false,
          open:async()=>{
            await page.goto(origin+"/index.html")
            await page.locator('body[data-done="ok"]').waitFor()
            await page.evaluate(id=>{if(document.body.dataset.screen!==id) location.hash=encodeURIComponent(id)},site.screen)
            await button.waitFor()
          }}
        let blocked=false
        page.on("pageerror",()=>{blocked=true})
        const connect=bindings.find(b=>b.route?.name===fixture.opening)
        await page.route("**/*",route=>{
          const request=route.request(),url=new URL(request.url())
          const method=request.method()
          const write=request.url()===gate.target && method==="POST"
          const opening=method==="POST" && connect && connect.route.path===url.pathname && !url.search
          if(url.origin!==origin || request.headers().authorization ||
             (write ? gate.remaining!==1 : method!=="GET" && !opening)) {
            blocked=true
            return route.abort()
          }
          if(write)gate.remaining--
          const authorization=write && gate.peer?fixture.peer:fixture.principal
          return route.continue({headers:{...request.headers(),authorization}})
        })
        await gate.open()
        if(fixture.site===key) {
          await refusalWitness(page,site,fixture,query,get,gate)
          refused+=2
        }
        gate.remaining=1
        const result=await runInline({page,origin,sites,site,bindings,readback,session,base,keyboard:true,
          open:()=>screen.waitFor(),read:get})
        ensure(result.passed && !gate.remaining && !blocked,"Unconfirmed submission")
        saved.set(query,await get(query))
        const entries=site.steps.filter(s=>s.how==="choose" || s.how==="enter")
          .map(s=>inlineField(page,screen,site,s))
        for(const [width,height] of [[390,844],[768,1024],[1280,800],[320,720]]) {
          await page.setViewportSize({width,height})
          await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))))
          const {components}=await observePage(page,null,{trace:true})
          const visible=await button.isVisible() && await screen.isVisible() &&
            (await Promise.all(entries.map(field=>field.isVisible()))).every(Boolean)
          const failed=components.filter(n=>n.measures.object_text || n.measures.controls &&
            (n.measures.hidden || n.measures.occluded || n.measures.clipped)).length
          if(failed || !visible)failedSites.add(key)
          samples.push({width,height,checked:components.length,failed:failed+Number(!visible)})
        }
        await page.close()
        ensure(!blocked,"Unexpected request")
        verified.add(key)
      }
    },deadline)
    await withService(home,work,args,async origin=>{
      for(const [query,value] of saved)
        ensure(isDeepStrictEqual(value,await read(origin,query)),"Restart lost a confirmed change")
    },deadline)
    const coverage=inlineCoverage(config,verified,home,failedSites)
    return {samples,paths:verified.size+refused,keyboard:verified.size+refused,refused,accepted:verified.size,
      readback:true,restarted:true,pending:coverage.pending,coverage}
  } finally {await context.close()}
}
