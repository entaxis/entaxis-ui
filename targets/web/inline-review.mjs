// Standalone host for a disposable served catalog application. No consumer browser script.
import {createRequire} from "node:module"
import {browserPlan} from "../../runner/plan.mjs"
import {apiOrigin,runInline} from "./web-driver.mjs"

const [file,url] = process.argv.slice(2)
const {origin,hostname,protocol,username,password} = new URL(url)
if (protocol!=="http:" || !["127.0.0.1","[::1]","localhost"].includes(hostname) || username || password)
  throw new Error("Expected an isolated local app")
const {sites,bindings,checks,session,base} = browserPlan(file)
const api = apiOrigin(origin,base)
const {chromium} = createRequire(import.meta.url)("playwright")
const browser = await chromium.launch()
try {
  const page = await browser.newPage({serviceWorkers:"block"})
  page.setDefaultTimeout(7500)
  await page.route("**/*",route=>[origin,api].includes(new URL(route.request().url()).origin) ? route.continue() : route.abort())
  for (const {site,readback} of checks) {
    await page.goto(url)
    await page.locator('body[data-done="ok"]').waitFor()
    const open = screen=>page.evaluate(id=>{
      if (document.body.dataset.screen!==id) location.hash=encodeURIComponent(id)
    },screen)
    const result = await runInline({page,origin,sites,site,bindings,readback,open,session,base})
    process.stdout.write(JSON.stringify({screen:site.screen,element:site.element,...result})+"\n")
  }
  const pending = sites.filter(s=>s.kind==="operation" && !checks.some(c=>c.site===s)).length
  process.stdout.write(JSON.stringify({submissions:checks.length,pending})+"\n")
  if (pending && process.env.ENTAXIS_REQUIRE_COMPLETE==="1") process.exitCode=1
} finally {
  await browser.close()
}
