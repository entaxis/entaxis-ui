// Disposable browser inputs. Nothing comes from an application or generated golden file.
import {strict as assert} from "node:assert"
import {join} from "node:path"
import {mkdirSync,readFileSync,symlinkSync,writeFileSync} from "node:fs"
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
await assert.rejects(run("invalid-derive",{...plan,derive:"yes"}),/Invalid derivation mode/)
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
const local=await run("local",{...plan,preview:true,derive:true})
assert(local.passed)
assert.equal(local.totals.exploration.checked,6)
assert(JSON.parse(readFileSync(join(root,"local/build/ui-review.json"))).staticReview.projection.some(p=>p.key==="layout.css"))

// No control selectors or route list. The only reachable targets are on this
// page. A form, a download and an external tab must never receive Enter.
const derived='<!doctype html><style>#extra,.tip{display:none}#extra:target,button:focus+.tip{display:block}'+
  'button{width:128px;height:50px}</style><main><a href="#intro">Intro</a><h1 id="intro">Heading</h1>'+
  '<a role="tab" href="#extra" aria-controls="extra">Tab</a>'+
  '<div id="extra"><button>Action</button></div>'+
  '<details><summary>Books</summary><button id="sensitive-id">Private content</button>'+
  '<div id="rail" tabindex="0" aria-label="Shelf" style="overflow:auto;width:125px">'+
  '<div style="width:250px;height:40px">Books</div></div></details>'+
  '<button aria-describedby="hint">Hint</button><span class="tip" id="hint" role="tooltip">Help</span>'+
  '<button aria-controls="panel" aria-expanded="false" type="button" '+
  'onclick="panel.hidden=!panel.hidden;this.ariaExpanded=String(!panel.hidden)">More</button>'+
  '<section id="panel" hidden>Panel</section>'+
  '<form method="post"><button role="tab" aria-controls="extra">Submit</button></form>'+
  '<a href="#extra" download>Download</a><a href="https://example.invalid/" role="tab">External</a></main>'
put(fixture,derived)
symlinkSync(fixture,join(site,"skipped.html"))
const all=await review("auto",site,join(root,"derived"))
assert(all.passed)
assert.equal(all.totals.pages,1)
assert.equal(all.totals.samples,4)
assert.equal(all.totals.scroll,4)
const report=readFileSync(join(root,"derived/build/ui-review.json"),"utf8")
assert(!/sensitive-id|Private content|example.invalid/.test(report))
const {exploration}=JSON.parse(report).staticReview
assert.equal(JSON.parse(report).staticReview.passed,true)
assert.deepEqual(exploration.rows,all.samples.map(r=>r.exploration))
assert.equal(exploration.planned,20)
assert.equal(exploration.checked,20)
assert.equal(exploration.unsupported,12)
assert.equal(exploration.failed,0)
for(const row of exploration.rows) {
  assert.deepEqual(row.steps.map(s=>s.kind),["fragment","tab","disclosure","focus","disclosure"])
  assert.equal(row.unsupportedSites.length,3)
  const controls=[...row.steps,...row.unsupportedSites]
  assert.equal(new Set(controls.map(c=>c.site)).size,8)
  assert(controls.every(c=>c.key && Number.isInteger(c.component)))
}
const auto={derive:true,pages:[{name:"guide",path}],viewports:["390x844"]}
// A labelled list is populated asynchronously. A later trigger keeps its original
// index, and a label that only exists after loading still fails the check.
const lazy=body=>'<main><details><summary>Read</summary><ol></ol></details>'+
  '<details><summary>Next</summary>More</details></main><script>'+
  'const list=document.querySelector("ol");list.parentElement.ontoggle=()=>{'+
  'if(!list.parentElement.open)return;list.ariaBusy="true";let frames=5;'+
  'requestAnimationFrame(function finish(){if(--frames)return requestAnimationFrame(finish);'+
  body+';list.ariaBusy="false"})}</script>'
const line='const li=document.createElement("li");list.append(li);li.textContent='
put(fixture,lazy(line+'"Chapter"'))
const loaded=await run("loaded",auto,put(candidate,"li{padding:1px}"))
assert(loaded.passed && loaded.totals.exploration.checked===2)
put(fixture,lazy(line+'"[object Object]"'))
const malformed=await run("loaded-label",auto)
assert(!malformed.passed && malformed.totals.exploration.failed===1)
assert(malformed.samples[0].findings.some(f=>f.source==="activation" && f.measure==="object_text"))
for(const [id,body] of [
  ["replaced",'list.replaceWith(document.createElement("ol"))'],
  ["outside",'document.body.append(document.createElement("p"))'],
  ["new-control",'list.append(document.createElement("button"))'],
  ["new-player",'list.insertAdjacentHTML("beforeend","<video controls></video>")'],
  ["new-role",'list.role="button";list.tabIndex=0']
]) {
  put(fixture,lazy(body))
  await assert.rejects(run(id,auto),/during static review/)
}
put(fixture,derived)
const compact=await run("smaller",auto,put(candidate,"details[open] button{height:20px}"))
assert(!compact.passed && compact.totals.actionable===0 && compact.totals.regressions>0)
const vanished=await run("removed",auto,put(candidate,"details{display:none}"))
assert(!vanished.passed && vanished.samples[0].candidate.exploration.checked===4 && vanished.totals.regressions>0)
put(fixture,derived.replace(">Action<",">Action [object Object]<"))
const exposed=await run("after-open",auto)
assert(!exposed.passed && exposed.samples[0].findings.some(f=>f.source==="activation" && f.measure==="object_text"))
assert.equal(exposed.totals.exploration.failed,1)
// An attribute alone does not close a panel. No driver refocus can hide a
// lost trigger, and labels first exposed on closure still count.
for(const [id,body] of [
  ["stuck","panel.hidden=false"],
  ["lost","panel.hidden=true;this.blur()"],
  ["caption","panel.hidden=true;this.title='Broken [object Object]'"]
]) {
  put(fixture,'<main><button type="button" aria-controls="panel" aria-expanded="false" '+
    'onclick="if(panel.hidden){this.ariaExpanded=true;panel.hidden=false}else{this.ariaExpanded=false;'+
    body+'}">Open</button><div id="panel" hidden>Panel</div></main>')
  const result=await run(id,auto)
  assert(!result.passed && result.totals.exploration.failed===1,id)
  assert.equal(JSON.parse(readFileSync(join(root,id,"build/ui-review.json"))).staticReview.passed,false)
}

// Responsive navigation and native keyboard tabs become ready asynchronously.
// The wide trigger needs its narrow counterpart, and both panels need real
// arrow-key transitions. No application selector is passed to the review.
const controls='<!doctype html><style>details,.kit-panel{display:none}'+
  '@media(max-width:600px){details{display:block}details:not([open])+nav{display:none}}'+
  'input:checked+label+.kit-panel{display:block}.space{padding-top:20px}</style>'+
  '<main><details><summary aria-controls="sections">Menu</summary></details>'+
  '<nav id="sections"><a href="other.html">Browse</a></nav>'+
  '<fieldset class="kit-tabs"><legend>Books</legend>'+
  '<input id="a" type="radio" name="tabs" checked><label for="a">One</label><div class="kit-panel">First</div>'+
  '<input id="b" type="radio" name="tabs"><label for="b">Two</label><div class="kit-panel">'+
  '<button id="sensitive-id">Private content</button></div></fieldset>'+
  '<div class="space" aria-busy="true"></div></main><script>'+
  'const space=document.querySelector(".space");let frames=6;'+
  'requestAnimationFrame(function finish(){if(--frames)return requestAnimationFrame(finish);'+
  'space.append(document.createElement("button"));space.firstChild.textContent="Edit";space.ariaBusy="false"})</script>'
put(fixture,controls)
const paired={...auto,viewports:plan.viewports}
let arrivals=0,actions=0,completed=0
const revised=await review(put(file,JSON.stringify(paired)),site,join(root,"paired"),
  put(candidate,".space{padding-top:0}summary{color:purple}"),{
    colorScheme:"dark",
    onArrival:async({page})=>{
      assert(await page.evaluate(()=>matchMedia("(prefers-color-scheme: dark)").matches &&
        !!document.querySelector('.space[aria-busy="false"] button')))
      arrivals++
    },
    onAction:async({page,step})=>{
      assert(step.key)
      assert(await page.evaluate(kind=>kind==="tab" ?
        document.activeElement.matches('input[type="radio"]:checked') : !!document.querySelector("details[open]"),step.kind))
      actions++
    },
    onProgress:()=>{completed++}
  })
assert.deepEqual([arrivals,actions,completed],[4,10,4])
assert(revised.passed && revised.totals.inactive>0 && revised.totals.unverified===0)
assert.deepEqual(revised.samples[0].candidate.affected.map(s=>s.supported),[true])
assert.equal(revised.samples[1].candidate.affected.length,0)
const unsupported=await run("unsupported",auto,put(candidate,"button{color:purple}"))
assert(!unsupported.passed && unsupported.totals.unverified===2)
assert.equal(unsupported.samples[0].exploration.unsupportedSites.length,1)
assert.deepEqual(unsupported.samples[0].candidate.affected.map(s=>s.supported),[false,false])
assert(!/sensitive-id|Private content/.test(JSON.stringify(unsupported)))
const outbound=await run("outbound",paired,put(candidate,"nav a{color:purple}"))
assert(!outbound.passed && outbound.totals.unverified>0)
const desktop=await run("unpaired",{...auto,viewports:["960x640"]})
assert(!desktop.passed && desktop.totals.actionable>0)
put(fixture,controls+'<script>document.onkeydown=event=>event.preventDefault()</script>')
const cancelled=await run("blocked-controls",paired)
assert(!cancelled.passed && cancelled.totals.exploration.failed===5)
put(fixture,html)
console.log(join(root,"local"))
