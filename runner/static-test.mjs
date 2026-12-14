// Disposable browser inputs. Nothing comes from an application or generated golden file.
import {strict as assert} from "node:assert"
import {join} from "node:path"
import {mkdirSync,readFileSync,writeFileSync} from "node:fs"
import {review} from "../targets/web/static-review.mjs"

const root=process.argv[2],site=join(root,"site")
mkdirSync(join(site,"guide"),{recursive:true})
const put=(path,text)=>{writeFileSync(path,text);return path}
const fixture=join(site,"guide/index.html")
put(join(site,"layout.css"),'article{padding:24px} #choices{overflow:auto;width:220px}'+
  '#choices div{width:440px;height:60px}.narrow,details .close,details[open] .show,#extra,.tip{display:none}'+
  'details[open] .close,#extra:target,button:focus+.tip{display:block}'+
  '@media(max-width:600px){.narrow{display:block}.wide{display:none}}')
const html='<!doctype html><html><head><link rel="stylesheet" href="../layout.css"></head><body>'+
  '<main id="contents"><article id="sample">A private paragraph</article>'+
  '<nav><a href="#extra">Open</a></nav><section id="extra"><h2>Action</h2><button id="submit">Proceed</button></section>'+
  '<div class="narrow"><a href="#sample">Compact</a></div><div class="wide"><a href="#sample">Wide</a></div>'+
  '<button class="hint">Hint</button><span class="tip">Help</span>'+
  '<details><summary><span class="show">Expand</span><span class="close">Close</span></summary>Detail</details>'+
  '<div id="choices" tabindex="0" aria-label="Choices" role="region"><div>Wheel</div></div></main></body></html>'
put(fixture,html)
const path="/guide/index.html",page={path,name:"guide",tabs:"nav a",
  disclosures:[{trigger:"details summary",closed:".show",open:".close"}],
  focus:[{trigger:"button.hint",region:".tip"}],responsive:[{wide:".wide",narrow:".narrow"}]}
const plan={viewports:["390x844","960x640"],pages:[page]}
const file=join(root,"plan.json"),candidate=join(root,"test.css")
const run=(id,input=plan,css)=>review(put(file,JSON.stringify(input)),site,join(root,id),css)
const initial=await run("first")
assert(initial.passed)
assert.equal(initial.totals.samples,2)
assert.equal(initial.totals.scroll,2)
assert(initial.totals.inactive>0)
const published=JSON.parse(readFileSync(join(root,"first/build/ui-review.json")))
assert.equal(published.routes.length,2)
assert.equal(published.staticReview.projection,undefined)
for(const route of published.routes) {
  const tree=readFileSync(join(root,"first/build/ui-tree",route.digest+".json"),"utf8")
  assert(!tree.includes("private paragraph"))
}
await assert.rejects(run("first"),/exist/)
await assert.rejects(run("invalid",{...plan,pages:[]}),/Empty review/)
await assert.rejects(run("external",{...plan,pages:[{...page,path:"https://example.invalid/"}]}),/Invalid page/)
await assert.rejects(run("except",{...plan,pages:[{...page,ignore:["hidden"]}]}),/Unknown review/)
await assert.rejects(run("bad-tab",{...plan,pages:[{...page,tabs:".missing"}]}),/Invalid tab/)
const defect=await run("tab-defect",plan,put(candidate,
  '[data-entaxis-page="guide/index.html"] #extra:target #submit {display:none}'))
assert(!defect.passed && defect.totals.actionable===0 && defect.totals.candidateActionable===2)
assert(defect.samples.every(s=>s.heightPx===s.candidate.heightPx && s.components===s.candidate.components &&
  s.candidate.findings.some(f=>f.measure==="hidden" && f.disposition==="actionable")))
// One control exposes two fields only after activation. Neither keyboard access
// nor a visible alternative can excuse a malformed label.
put(fixture,html.replace('id="submit">Proceed','id="submit" title="Save [object Object]">Send [object Object]'))
const caption=await run("tab-caption")
assert(!caption.passed && caption.samples.every(s=>s.findings.some(f=>f.measure==="object_text" &&
  f.source==="activation" && f.value===2 && f.leaves===1 && f.disposition==="actionable")))
put(fixture,html.replace('Help','Help [object Object]'))
const tooltip=await run("focus-caption")
assert(!tooltip.passed && tooltip.samples.every(s=>s.findings.some(f=>f.measure==="object_text" &&
  f.source==="activation" && f.disposition==="actionable")))
put(fixture,html.replace('A private paragraph','A private [object Object] paragraph'))
const visible=await run("arrival-caption")
assert(!visible.passed && visible.samples.every(s=>s.findings.some(f=>f.measure==="object_text" &&
  f.source==="arrival" && f.value===1 && f.disposition==="actionable")))
put(fixture,html)
const one=await run("one-width",{...plan,viewports:["390x844"]})
assert(!one.passed && one.totals.actionable>0)
put(fixture,html.replace('aria-label="Choices"',''))
assert(!(await run("unlabelled")).passed)
put(fixture,html.replace("</main>",'<script>document.querySelector("#choices").onkeydown=e=>e.preventDefault()</script></main>'))
const blocked=await run("cancelled")
assert(!blocked.passed && blocked.samples.every(s=>s.findings.some(f=>f.measure==="overflow" && f.disposition==="actionable")))
put(fixture,html.replace("</article>",'<div id="clip" style="overflow:hidden;width:15px;height:12px">'+
  '<button style="width:91px;height:34px">Open</button></div></article>'))
const clipped=await run("clipped")
assert(clipped.samples.every(s=>s.findings.some(f=>f.measure==="clipped" && f.disposition==="actionable")))
put(fixture,html.replace("</article>",'<button id="behind">Behind</button></article>')
  .replace("</main>",'<aside style="position:fixed;inset:0;background:white;z-index:10"></aside></main>'))
const covered=await run("overlay")
assert(covered.samples.every(s=>s.findings.some(f=>f.measure==="occluded" && f.disposition==="actionable")))
put(fixture,html.replace("</article>",
  '<button style="display:none">Lost</button></article>'))
assert(!(await run("missing")).passed)
put(fixture,html)
const local=await run("local",{...plan,preview:true})
assert(local.passed)
assert(JSON.parse(readFileSync(join(root,"local/build/ui-review.json"))).staticReview.projection.some(p=>p.key==="layout.css"))
console.log(join(root,"local"))
