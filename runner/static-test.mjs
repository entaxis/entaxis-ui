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
const run=(id,input=plan,css,hooks)=>review(put(file,JSON.stringify(input)),site,join(root,id),css,hooks)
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

// An otherwise smaller page must preserve the target between focus and
// activation. A changed descendant or generated icon also affects its control.
put(fixture,'<!doctype html><style>a,button{display:inline-block;width:120px;height:60px}main{padding:24px}</style>'+
  '<main><a id="link" href="#intro">Intro</a><h1 id="intro" tabindex="-1">Title</h1>'+
  '<button id="sensitive-id"><span>Private label</span></button></main>')
const four={derive:true,pages:auto.pages}, hooks={sources:true,requireImprovement:true}
const spacing="main{padding-block:14px}"
const holdout=await run("focus-size",four,put(candidate,spacing+
  "@media(max-width:320px){body:not(:has(:target)) a:focus{height:20px}}"),hooks)
assert(!holdout.passed && holdout.totals.regressions===1)
assert.deepEqual(holdout.samples.map(s=>s.width),[320,390,768,1280])
assert(holdout.samples.every(s=>s.candidate.bodyPx<s.bodyPx && !s.candidate.layoutLoss))
assert(holdout.samples.slice(1).every(s=>s.candidate.affected.length===0))
const [focusChange]=holdout.samples[0].candidate.affected
assert.equal(focusChange.stage,"focus")
assert.deepEqual([focusChange.before,focusChange.after],[[120,60],[120,20]])
for (const [id,style,stage] of [
  ["child",":target+button span{color:purple}","interaction"],
  ["icon",'button::before{content:"Private icon"}',"arrival"]
]) {
  const report=await run("unsupported-"+id,auto,put(candidate,spacing+style),hooks)
  assert(!report.passed && report.totals.unverified===1)
  const [change]=report.samples[0].candidate.affected
  assert.equal(change.stage,stage)
  assert.equal(change.owner,2)
  assert(!change.supported)
  assert.doesNotMatch(JSON.stringify(report),/Private|sensitive-id|data:image|signature|base64/)
}
// A gesture added by the candidate has no matching baseline, even if the
// new destination passes and the text and target size remain identical.
const candidateRoot=join(root,"replacement")
mkdirSync(join(candidateRoot,"guide"),{recursive:true})
const anchor=(href,padding)=>'<main style="padding-block:'+padding+'px"><a href="'+href+'">Intro</a>'+
  '<h1 id="intro">Title</h1></main>'
put(fixture,anchor("/elsewhere",24))
put(join(candidateRoot,"guide/index.html"),anchor("#intro",12))
const changedPlan=await run("new-gesture",auto,null,{...hooks,candidateRoot})
assert(!changedPlan.passed && changedPlan.totals.regressions===2)
assert(changedPlan.samples[0].candidate.regressions.some(id=>String(id).startsWith("fragment-")))
assert.equal(changedPlan.totals.exploration.checked,0)
assert.equal(changedPlan.totals.candidateExploration.checked,1)

// Geometry alone cannot identify the command, label or navigation target.
const fixed=(padding,text="Delete",label="Private label",href="/first")=>
  '<main style="padding:'+padding+'px"><button aria-label="'+label+'" style="width:160px;height:60px">'+
  text+'</button><a href="'+href+'">Help</a></main>'
put(fixture,fixed(24))
for(const [kind,body] of [["text",fixed(12,"Cancel")],["name",fixed(12,undefined,"Changed label")],
    ["link",fixed(12,undefined,undefined,"/other")]]) {
  put(join(candidateRoot,"guide/index.html"),body)
  const report=await run("meaning-"+kind,auto,null,{...hooks,candidateRoot})
  assert(!report.passed && report.samples[0].candidate.regressions.some(id=>String(id).startsWith("meaning-")))
  assert.doesNotMatch(JSON.stringify(report),/Private label|Changed label|Delete|Cancel|\/other|\/first|signature/)
}

const choice=(padding,action,selected)=>'<main style="padding:'+padding+'px">'+
  '<input type="submit" value="'+action+'"><select aria-label="Style"><option>One</option>'+
  '<option '+selected+'>Two</option></select></main>'
put(fixture,choice(24,"Save",""))
put(join(candidateRoot,"guide/index.html"),choice(12,"Delete","selected"))
const selection=await run("choice-meaning",auto,null,{...hooks,candidateRoot})
assert(!selection.passed && selection.samples[0].candidate.regressions.filter(id=>String(id).startsWith("meaning-")).length===2)

// A panel-less file switch is a radio choice. Each witness must really type
// and change the selected value, including a full cycle to the original radio.
const switcher=(name,panel="")=>'<fieldset class="kit-tabs"><legend>Files</legend>'+
  `<input type="radio" name="${name}" id="${name}-1" checked><label for="${name}-1">First</label>`+panel+
  `<input type="radio" name="${name}" id="${name}-2"><label for="${name}-2">Private file</label></fieldset>`
const fields=switcher("private-group")+
  '<select aria-label="Format"><option>Plain</option><option value="private-key">Rich</option></select>'+
  '<input aria-label="Size" type="number" min="1" max="9" step="2" value="1">'+
  '<div><textarea aria-label="Draft">private-draft</textarea></div>'
const native=script=>'<main>'+fields+'</main><script>const keys=[];'+
  'document.onkeydown=e=>{if(e.isTrusted)keys.push(e.key)};'+
  'document.oninput=e=>{if(e.isTrusted)e.target.toggleAttribute("data-changed",e.inputType!=="deleteContentBackward")};'+
  script+'</script>'
put(fixture,native(""))
const witnesses=[]
const typed=await run("native",auto,null,{onAction:async({page,step})=>{
  const gesture=await page.evaluate(kind=>{
    const el=document.activeElement
    const changed={choice:el.checked,choose:el.selectedIndex===1,spin:el.value==="3",edit:el.value==="private-draft "}
    return changed[kind] && el.hasAttribute("data-changed")?keys:[]
  },step.kind)
  witnesses.push([step.kind,...gesture])
}})
assert(typed.passed && typed.totals.exploration.checked===5)
assert.deepEqual(witnesses.sort(),[["choice","ArrowDown"],["choice","ArrowDown","ArrowDown"],
  ["choose","ArrowDown"],["edit"," "],["spin","ArrowUp"]])
const receipt=JSON.parse(readFileSync(join(root,"native/build/ui-review.json")))
const privateField=/private-group|Private file|private-key|private-draft/
assert(!privateField.test(JSON.stringify([typed,receipt])))
for(const route of receipt.routes)
  assert(!privateField.test(readFileSync(join(root,"native/build/ui-tree",route.digest+".json"),"utf8")))

// The proposed CSS clips only the edited state. Restoration must not erase the finding.
const cropped=await run("native-trial",auto,put(candidate,
  'div:has(textarea[data-changed]){overflow:hidden;width:22px;height:12px}'))
assert(!cropped.passed && cropped.totals.actionable===0 && cropped.totals.regressions>0)
assert(cropped.samples[0].candidate.findings.some(f=>f.source==="activation" && f.measure==="clipped"))
put(fixture,native('document.oninput=e=>{if(e.target.type==="number")e.target.title="Size [object Object]";'+
  'if(e.target.matches("select"))e.target.style.opacity="0"}'))
const concealed=await run("native-defects",auto)
assert(!concealed.passed && concealed.totals.exploration.failed===2)
for(const measure of ["hidden","object_text"])
  assert(concealed.samples[0].findings.some(f=>f.source==="activation" && f.measure===measure))
for(const [id,condition,failed] of [["blocked","true",5],["restore","keys.length>1 && e.key!==keys[0]",4]]) {
  put(fixture,native('document.addEventListener("keydown",e=>{if('+condition+')e.preventDefault()})'))
  const result=await run("native-"+id,auto)
  assert(!result.passed && result.totals.exploration.failed===failed,id)
}

// A missing panel must not silently downgrade tabs to choices. Even apparently
// safe native controls belong to the form when associated outside its subtree.
put(fixture,'<main><form id="owner">'+fields+'</form><textarea form="owner"></textarea>'+
  switcher("broken",'<div class="kit-panel">Panel</div>')+
  switcher("ambiguous")+'<label for="ambiguous-1">Another</label>'+
  '<label><input type="radio" name="alone" checked>Single</label><button type="button">Unknown</button>'+
  '<select multiple><option>First</option><option>Last</option></select><textarea readonly></textarea>'+
  '<select><option>First</option><option disabled>Last</option></select>'+
  '<input type="number" value="2"><input type="number" min="0" max="9" step="any" value="2"></main>')
const unsafe=await run("native-unsupported",auto)
assert.equal(unsafe.totals.exploration.planned,0)
assert.equal(unsafe.totals.exploration.unsupported,17)

// Local commands must produce their declared effect. The invalid version
// still handles every click, including a real download of the wrong bytes.
const command=(action,id="stage",extra="")=>'<button type="button" data-ui-action="'+action+
  '" aria-controls="'+id+'" '+extra+'>'+action+'</button>'
const localActions=(broken=false,render='feed.innerHTML="<span>Updated</span>"')=>
  '<main id="stage" aria-busy="false" data-turn="0" data-state="ready">'+
  command("play","stage",'aria-pressed="false"')+command("advance")+command("restart")+
  '<textarea id="draft">private-å</textarea>'+command("reset","draft")+command("refresh")+
  command("download","draft")+'<output id="feed" data-ui-output="true"><span>Waiting</span></output></main>'+
  '<script>const broken='+broken+';document.onclick=e=>{if(!e.isTrusted)return;const b=e.target;'+
  'switch(b.dataset.uiAction){'+
  'case "advance":stage.dataset.turn++;break;'+
  'case "restart":if(!broken)stage.dataset.turn=0;break;'+
  'case "play":b.ariaPressed=String(b.ariaPressed!=="true");if(!broken&&b.ariaPressed==="true")stage.dataset.turn++;break;'+
  'case "reset":if(!broken)draft.value=draft.defaultValue;break;'+
  'case "refresh":stage.ariaBusy="true";if(!broken){'+render+'}stage.ariaBusy="false";break;'+
  'case "download":const a=document.createElement("a");a.download="private.txt";'+
  'a.href=URL.createObjectURL(new Blob([broken?"wrong":draft.value]));a.click();break;'+
  '}}</script>'
put(fixture,localActions())
const commands=await run("commands",auto)
assert(commands.passed)
assert.deepEqual(commands.samples[0].exploration.steps.map(s=>s.kind),
  ["play","advance","restart","edit","reset","refresh","download"])
put(fixture,localActions(true))
const incorrect=await run("wrong-effect",auto)
assert(!incorrect.passed)
assert.deepEqual(incorrect.samples[0].exploration.steps.filter(s=>s.violations).map(s=>s.kind),
  ["play","restart","reset","refresh","download"])
assert(!/private-å|private.txt|blob:/.test(JSON.stringify([commands,incorrect])))
// A late redraw can undo a correct keyboard event while retaining focus.
const redraw=body=>'<script>document.addEventListener("keyup",e=>requestAnimationFrame(()=>{'+body+'}))</script>'
put(fixture,native("")+redraw('if(e.key==="Backspace")e.target.value="late"'))
const lost=await run("late-edit",auto)
assert(!lost.passed && lost.samples[0].exploration.steps.find(s=>s.kind==="edit").violations)
put(fixture,localActions()+redraw('if(e.target.ariaPressed==="false")stage.dataset.turn++'))
const drifting=await run("still-playing",auto)
assert(!drifting.passed && drifting.samples[0].exploration.steps.find(s=>s.kind==="play").violations)
put(fixture,localActions(false,'feed.innerHTML="<span>[object Object]</span>"'))
const dirty=await run("local-output",auto)
assert(!dirty.passed && dirty.samples[0].findings.some(f=>f.source==="activation" && f.measure==="object_text"))
put(fixture,localActions(false,'feed.innerHTML="<button>New control</button>"'))
await assert.rejects(run("local-replacement",auto),/during static review/)
put(fixture,'<main id="stage" aria-busy="false" data-turn="0">'+command("restart")+
  command("refresh")+command("reset")+command("download")+command("play")+command("advance","absent")+
  '<form>'+command("advance")+'</form></main>')
const unbound=await run("unbound-actions",auto)
assert.equal(unbound.totals.exploration.unsupported,7)
assert.equal(unbound.totals.exploration.planned,0)
put(fixture,html)
console.log(join(root,"local"))
