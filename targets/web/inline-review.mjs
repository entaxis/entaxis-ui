// Standalone host for a disposable served catalog application. No consumer browser script.
import {constants,copyFileSync,mkdirSync} from "node:fs"
import {createRequire} from "node:module"
import {join} from "node:path"
import {browserPlan,checkInline,inlineCoverage,publishReview} from "../../runner/plan.mjs"
import {apiOrigin,jobBound,observePage,runInline} from "./web-driver.mjs"

// Keep baseline and trial keys aligned without exporting row identities or DOM paths.
function anonymous(observation,keys) {
  const structural = key=>{
    if (!keys.has(key)) keys.set(key,"node-"+(keys.size-1))
    return keys.get(key)
  }
  for (const tree of [observation,observation.trial]) {
    tree.components = tree.components.map(({key,parent,tag,measures})=>({
      key:structural(key),parent:structural(parent),tag,measures
    }))
  }
  return observation
}

const [file,url,output] = process.argv.slice(2)
const digests=process.env.ENTAXIS_INLINE_DIGESTS==="1"
const arrivals=[], journeys=[]
const viewports=[{width:390,height:844},{width:768,height:1024},{width:1280,height:720}]
const {origin,hostname,protocol,username,password} = new URL(url)
if (protocol!=="http:" || !["127.0.0.1","[::1]","localhost"].includes(hostname) || username || password)
  throw new Error("Expected an isolated local app")
const {sites,bindings,checks,session,base} = browserPlan(file)
const pending = sites.filter(s=>s.kind==="operation" && !checks.some(c=>c.site===s)).length
if (pending && process.env.ENTAXIS_REQUIRE_COMPLETE==="1")
  throw new Error(pending+" operation sites pending")
const api = apiOrigin(origin,base)
if (output) {
  for (const {site} of checks) {
    if (![site.screen,site.element].every(id=>/^[a-z_][a-z0-9_.-]*$/i.test(id)))
      throw new Error("Expected declared screen and action names")
  }
  // Reserve a new project before any browser write. Never merge with an existing source tree.
  mkdirSync(output,{mode:0o700})
}
const {chromium} = createRequire(import.meta.url)("playwright")
const browser = await chromium.launch()
// One bound for this job; no action has a clock of its own. Each wait ends on the page's own
// event, such as the session opener's data-done or the readback that appears after a write.
const bound = jobBound(browser,10,"The inline review")
try {
  const context = await browser.newContext({serviceWorkers:"block",viewport:viewports.at(-1)})
  context.setDefaultTimeout(0)
  for (const {site,readback} of checks) {
    // Keep cookies and owner state. An observed document stays read-only until it closes.
    // The following document can then run its own session opener.
    const page = await context.newPage()
    let observing=false, blocked=false
    await page.route("**/*",route=>{
      const request = route.request()
      if (observing && !["GET","HEAD","OPTIONS"].includes(request.method())) {
        blocked=true
        return route.abort()
      }
      return [origin,api].includes(new URL(request.url()).origin) ? route.continue() : route.abort()
    })
    await page.goto(url)
    await page.locator('body[data-done="ok"]').waitFor()
    const open = screen=>page.evaluate(id=>{
      if (document.body.dataset.screen!==id) location.hash=encodeURIComponent(id)
    },screen)
    const result = await runInline({page,origin,sites,site,bindings,readback,open,session,base,digests})
    process.stdout.write(JSON.stringify({screen:site.screen,element:site.element,...result})+"\n")
    if (!output) {
      await page.close()
      continue
    }
    // Sample the verified result in place. Resizing must never submit the form a second time.
    observing=true
    const {screen,element,steps} = site
    const keys = new Map([["$","$"],["",""]])
    const name=screen+"/"+element
    journeys.push({name,steps:steps.map(({verb,how})=>({verb,how})),passed:result.passed})
    for (const viewport of viewports) {
      await page.setViewportSize(viewport)
      await page.evaluate(()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done))))
      const observation = anonymous(await observePage(page),keys)
      if (blocked || new URL(page.url()).origin!==origin ||
          !await page.locator("main[data-screen="+JSON.stringify(screen)+"]").isVisible())
        throw new Error("Unexpected write or screen change during observation")
      arrivals.push({name,page:screen,expected:screen,path:name,width:viewport.width,observation})
    }
    await page.close()
    if (blocked) throw new Error("Unexpected write during observation")
  }
  if (output) {
    const model = "entaxis-ui-inline.spec"
    copyFileSync(new URL("../../runner/inline/"+model,import.meta.url),join(output,model),constants.COPYFILE_EXCL)
    const models=[checkInline({project:output})]
    const coverage=inlineCoverage({sites,checks},new Set(journeys.filter(j=>j.passed).map(j=>j.name)))
    publishReview({project:output,source:output,arrivals,journeys,coverage,edits:{models,pending}})
  }
  process.stdout.write(JSON.stringify({submissions:checks.length,pending})+"\n")
} catch (error) {
  bound.fail(error)
} finally {
  bound.end()
  await browser.close()
}
