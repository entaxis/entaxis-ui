import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { compareLayouts, compareStudio } from "./campaign.mjs";
import { prove } from "../targets/web/static-review.mjs";
import { jobBound } from "../targets/web/web-driver.mjs";
import { createRequire } from "node:module";
import { lstat, mkdir, readFile, readdir, writeFile } from "node:fs/promises";
import { basename, resolve } from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const axe = await readFile(require.resolve("axe-core/axe.min.js"), "utf8");
const [site, out, home=process.env.ENTAXIS_HOME] = process.argv.slice(2);
await mkdir(out, { recursive: true });
const html = (await readdir(site)).filter(file => file.endsWith(".html")).sort();
assert.deepEqual(html, ["climb.html", "components.html", "guide.html", "index.html", "playground.html", "reference.html", "source.html"]);
const url = file => pathToFileURL(resolve(site, file)).href;
const checks = { pages: [], screens: [], touch: [], views: [], climbs: [], errors: [] };
const scripts = {
  "playground.html": ["playground-runtime.js", "interpreter.js", "playground.js"],
  "climb.html": ["playground-runtime.js", "interpreter.js", "climb.js"],
};
// No action of this review has a clock of its own. Each wait ends on the page's own event: a
// document that loaded, a state the page reports, a search that ended. Where a page reports an
// error state, the wait ends on it too, and the check fails with it. The one bound of this job
// is where the browser starts, at the end of the file.
const unclocked = async (browser, options) => {
  const page = await browser.newPage(options);
  page.setDefaultTimeout(0);
  return page;
};
// A search or an Accept ends in one of these states; Studio's own bound for a search ends it as
// failed. Wait for its end, then require the expected one, so a failure fails with its status.
async function tuned(page, expected, ends) {
  await page.locator("#ui-tuning:is(" + ends.map(state => "[data-state=" + state + "]").join(",") + ")").waitFor();
  assert.equal(await page.locator("#ui-tuning").getAttribute("data-state"), expected,
    await page.innerText("#ui-search-status"));
}

// Exercise a real offline search independently from the JSX editor and its worker.
async function reviewClimb(browser) {
  bound.step("the live climb");
  const page = await unclocked(browser, { viewport:{width:1280,height:900}, isMobile:true, hasTouch:true, offline:true });
  page.on("pageerror", e => checks.errors.push(e.message));
  page.on("request", r => { if (/^https?:/.test(r.url())) checks.errors.push(r.url()); });
  await page.clock.install();
  const search = page.locator("#search");
  const start = page.locator("#start");
  const step = page.locator("#step");
  const restart = page.locator("#restart");
  const minimum = page.locator("#minimum");
  const gap = page.locator("#gap");
  const speed = page.locator("#speed");
  const snapshot = () => search.evaluate(n => {
    const {state, phase, turn, score, one, two} = n.dataset;
    return {state, phase, turn:Number(turn), score:Number(score), one:Number(one), two:Number(two)};
  });
  async function expectState(state, condition = "") {
    await page.locator('#search:is([data-state="' + state + '"]' + condition + ',[data-state="error"])').waitFor();
    const seen = await snapshot();
    assert.equal(seen.state, state, seen.state === "error"
      ? await page.locator("#explanation").innerText() : JSON.stringify(seen));
    return seen;
  }
  async function fits(width, height) {
    await page.setViewportSize({width,height});
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth),
      "Live search overflow at " + width);
    assert(await search.locator("button,input,select").evaluateAll(controls =>
      controls.filter(c=>c.getClientRects().length).every(c=>c.offsetHeight >= 44)), "Small search control at " + width);
  }
  async function edit(control, value) {
    await control.fill(String(value));
    await control.blur();
    assert.equal(await control.inputValue(), String(value));
  }
  async function finish(score, one, two) {
    await speed.selectOption("fast");
    await start.tap();
    const end = await expectState("done");
    assert.equal(end.phase, "done");
    assert(end.turn > 0);
    assert.deepEqual([end.score, end.one, end.two], [score, one, two]);
    checks.climbs.push({ minimum:Number(await minimum.inputValue()), gap:Number(await gap.inputValue()), ...end });
  }
  try {
    await page.goto(url("climb.html"));
    const initial = await expectState("ready");
    assert.deepEqual(initial, {state:"ready", phase:"start", turn:0, score:11790, one:864, two:1216});
    assert.equal(await minimum.inputValue(), "320");
    assert.equal(await gap.inputValue(), "16");
    assert.equal(await page.locator("#points .point").count(), 42);
    assert.equal(await page.locator("#cards .tile").count(), 14);
    await page.screenshot({path:out+"/climb-ready.png", fullPage:true});
    await step.press("Enter");
    const first = await expectState("paused", '[data-turn="1"]');
    assert.equal(first.phase, "first");
    assert.equal(await page.locator("#points .testing").count(), 1);
    assert.equal(await page.locator("#before-caption").textContent(), "1 column · 14 rows");
    assert.equal(await page.locator("#cards-caption").textContent(), "2 columns · 8 rows");
    // Pause before a worker can reply. Only the displayed cursor may be resumed.
    const [active] = page.workers();
    const halted = active.waitForEvent("close");
    await start.evaluate(button => { button.click(); button.click(); });
    await halted;
    assert.deepEqual(await snapshot(), first);
    // Freeze the second move at its first frame and rotate while cards are still moving.
    await search.evaluate(root => {
      const observer = new MutationObserver(() => {
        if (root.dataset.turn !== "2") return;
        observer.disconnect();
        for (const effect of root.querySelector(".search-preview").getAnimations({subtree:true})) {
          effect.pause();
          effect.currentTime = 0;
        }
      });
      observer.observe(root, {attributes:true, attributeFilter:["data-turn"]});
    });
    await step.tap();
    await expectState("paused", '[data-turn="2"]');
    await fits(257, 568);
    await search.evaluate(root => {
      const effects = root.querySelector(".search-preview").getAnimations({subtree:true});
      if (!effects.length) throw Error("No card animation to inspect");
      for (const tile of root.querySelectorAll(".tile")) {
        const card = tile.getBoundingClientRect();
        const grid = tile.closest(".grid-preview").getBoundingClientRect();
        if (card.left < grid.left - 1 || card.right > grid.right + 1) throw Error("Card outside its grid");
      }
      effects.forEach(effect => effect.finish());
    });
    await edit(minimum, 0);
    await expectState("invalid");
    assert.equal(await page.locator("#points [title]").count(), 0);
    assert.equal(await page.locator("#rounds li").count(), 0);
    assert.equal(await search.getAttribute("data-score"), null);
    await edit(minimum, 320);
    await expectState("ready");
    await restart.press("Enter");
    assert.deepEqual(await expectState("ready"), initial);

    // Advance the clock well beyond a turn. A paused search must not consume any timer.
    await fits(257, 568);
    await start.tap();
    await expectState("running", ':not([data-turn="0"])');
    await fits(258, 568);
    await start.press("Enter");
    const paused = await expectState("paused");
    assert(paused.turn > 0);
    await page.clock.fastForward(30000);
    await fits(568, 257);
    await fits(256, 568);
    await fits(257, 568);
    assert.deepEqual(await snapshot(), paused);
    await step.tap();
    await expectState("paused", '[data-turn="' + (paused.turn + 1) + '"]');
    await page.screenshot({path:out+"/climb-touch.png", fullPage:true});
    await finish(10766, 736, 1088);
    assert.equal(await page.locator("#points .visited").count(), 5);
    assert(await page.locator("#points .rejected").count());
    assert.equal(await page.locator("#rounds li").count(), 16);
    await start.evaluate(button => { button.click(); button.click(); button.click(); });
    await expectState("running");
    await fits(269, 640);
    await restart.tap();
    assert.deepEqual(await expectState("ready"), initial);

    // These results come from the CLI's hill-climb scenario, including an off-grid width.
    await edit(minimum, 333);
    await expectState("ready", '[data-turn="0"]');
    await finish(10894, 736, 1152);
    await edit(gap, 32);
    await expectState("ready", '[data-turn="0"]');
    await finish(11278, 800, 1152);
    await fits(390, 844);
    await edit(gap, 16);
    await expectState("ready", '[data-turn="0"]');
    await edit(minimum, 360);
    await expectState("ready", '[data-turn="0"]');
    await finish(11406, 800, 1216);
    await edit(minimum, 385);
    const impossible = await expectState("impossible");
    assert.equal(impossible.phase, "impossible");
    await fits(257, 568);
    await edit(minimum, 320);
    assert.deepEqual(await expectState("ready"), initial);
  } finally {
    await page.close();
  }
}

// Use the checked inventory instead of copying a directory into the deployment.
async function publication() {
  const roots=[resolve(home,"systems/specs"),"0-spec","1-kit","2-web","2-headless","3-web","studio",
    "runner","targets","fixtures","examples/books","website/hello/index.spec","ui-proof.spec"];
  const assets=JSON.parse(execFileSync(resolve(home,"bin/entaxis-systems"),[
    "--no-stdlib",...roots.flatMap(path=>["-w",path]),"--closure","ui-proof","query","@ui-proof/public_assets","--json"
  ]));
  const generated=[...html,"code.css","controls.css","components.css","playground-runtime.js","LICENSE","THIRD-PARTY-NOTICES"];
  const files=new Map(generated.map(name=>[name,resolve(site,name)]));
  const studio=resolve(site,"../try");
  const inputs=[site,studio,"runner/assets"];
  for (const dir of [...inputs,"website/assets"]) {
    assert((await lstat(dir)).isDirectory(),"Invalid publication directory");
  }
  for (const name of ["try.html","session.json"]) files.set(name,resolve(studio,name));
  for (const source of assets) {
    const name=basename(source);
    assert(!files.has(name),"Duplicate public asset");
    const file=source.startsWith("runner/")?resolve(source):resolve(site,name);
    assert((await lstat(source)).isFile() && (await lstat(file)).isFile(),"Invalid public asset");
    assert((await readFile(source)).equals(await readFile(file)),"Published asset differs from the checked source");
    files.set(name,file);
  }
  for (const dir of inputs) {
    for (const entry of await readdir(dir,{withFileTypes:true})) {
      assert(entry.isFile() && files.get(entry.name)===resolve(dir,entry.name),"Unexpected publication input");
    }
  }
  return files;
}

// Serve the precise public tree at the Pages prefix, with no server API, writes or outside requests.
async function reviewStudio(browser) {
  const root="https://entaxis.github.io/entaxis-ui/";
  const files=await publication();
  // Use the same evidence as Pages. A stale or failing proof must never be
  // silently replaced when testing a previously prepared publication.
  const sessionFile=files.get("session.json");
  const readSession=async()=>JSON.parse(await readFile(sessionFile,"utf8"));
  let session=await readSession();
  if(!Object.hasOwn(session,"proof")) {
    bound.step("the published proof");
    await prove(site,sessionFile);
    session=await readSession();
  }
  const {proof,version}=session;
  assert.equal(proof.version,version);
  assert.equal(proof.passed,true);
  const targets=html.flatMap(file=>[320,390,768,1280].map(width=>"/"+file+"@"+width));
  assert.deepEqual(proof.samples.map(s=>s.path+"@"+s.width).sort(),targets.sort());
  assert.equal(proof.totals.exploration.unsupported,0,"Missing keyboard bindings in the docs");
  const stage=process.argv[6];
  if(stage) await mkdir(stage);
  for (const [name,file] of files) {
    const bytes=await readFile(file);
    assert(!bytes.includes("globalThis.entaxisProject = {"),"Private Studio output in the publication");
    if(stage) {
      const target=resolve(stage,name);
      await writeFile(target,bytes,{flag:"wx"});
      files.set(name,target);
    }
  }
  assert(proof.samples.every(s=>s.height>0 && s.heightPx>0 && s.elapsedMs>=0 && s.scrollPx>=0 &&
    s.actionable===0 && s.steps.length===s.planned && s.steps.every(step=>!step.violations)));
  bound.step("Try it");
  const page=await unclocked(browser,{viewport:{width:375,height:844},isMobile:true,hasTouch:true,reducedMotion:"reduce"});
  const errors=[];
  page.on("pageerror",error=>errors.push(error.message));
  const serve=route=>{
    const request=route.request(),url=request.url(),name=url.slice(root.length)||"index.html";
    if(request.method()==="GET" && url.startsWith(root) && files.has(name)) return route.fulfill({path:files.get(name)});
    errors.push(request.method()+" "+url);
    return route.abort();
  };
  // The local walkthrough opens alongside the in-memory session. Serve both tabs from this build.
  await page.context().route(/^https?:/,serve);
  try {
    await page.goto(root);
    await page.tap("#menu-toggle summary");
    await page.tap("#try-studio");
    await page.waitForURL(root+"try.html");
    const ready=(target=page)=>target.locator("#ui-summary").filter({hasText:/7 pages .* 21 viewport checks/}).waitFor();
    await ready();
    const original=await page.evaluate(()=>entaxisProject.sandbox.css);
    await page.locator('#ui-evidence[data-origin="published"]').waitFor();
    assert.deepEqual(await page.evaluate(()=>entaxisProject.sandbox.proof),proof);
    assert(await page.isHidden("#ui-stateful"));
    const [books]=await Promise.all([
      page.waitForEvent("popup"),
      page.getByRole("link",{name:/Run Books locally/}).tap()
    ]);
    try {
      await books.waitForURL(root+"reference.html#runner-stateful");
      assert.equal(await books.locator("h2:target").innerText(),"Run Books locally");
      assert.match(await books.locator("#browser-tools code").textContent(),/playwright.*\n.*install chromium-headless-shell/);
      assert.equal((await books.locator("#books-demo code").textContent()).trim(),
        'cp -R "$ENTAXIS_HOME/entaxis-ui/examples/books" ./books\nentaxis-ui dev books --ui');
      assert.match(await books.locator("#shelf-demo code").textContent(),
        /node runner\/review\.mjs --examples build\/books\nentaxis-ui dev build\/books\/served --ui/);
    } finally {await books.close()}
    assert.equal(page.url(),root+"try.html");
    // Every authored action and native field needs its own successful
    // keyboard witness at every size, including initially busy buttons.
    for (const file of html) {
      const expected=await page.evaluate(source=>{
        const doc=document.createElement("template");
        doc.innerHTML=source;
        const owners=[...doc.content.querySelectorAll("[id],[data-eui-id]")];
        const fields='[data-ui-action],:is(select,textarea,input[type=number],input[type=radio]):enabled';
        return [...doc.content.querySelectorAll(fields)].map(node=>[owners.indexOf(node),node.dataset.uiAction]);
      },await readFile(files.get(file),"utf8"));
      for (const sample of proof.samples.filter(s=>s.path==="/"+file)) {
        const view=file+" at "+sample.width;
        assert.deepEqual(sample.gaps,[],view);
        for (const [owner,action] of expected) {
          const found=sample.steps.filter(s=>s.owner===owner && (!action || s.kind===action));
          assert(owner>=0 && found.length===1,view+" missing keyboard check for owner "+owner);
        }
      }
    }
    assert.equal(await page.locator("#live-page option").count(),7);
    assert.equal(await page.locator("#application iframe").getAttribute("sandbox"),"allow-scripts");
    for(const width of [320,375,768,1280]) {
      await page.setViewportSize({width,height:844});
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),"Studio overflow at "+width);
      for (const control of ["#sandbox a","#quick-run"]) {
        const box=await page.locator(control).boundingBox();
        assert(box && box.x>=0 && box.x+box.width<=width && box.height>=44,
          control+" must remain usable at "+width);
      }
      if(width===375 || width===1280) for (const colorScheme of ["dark","light"]) {
        await page.emulateMedia({colorScheme});
        await page.screenshot({path:out+"/studio-"+width+"-"+colorScheme+".png"});
      }
    }
    await page.selectOption("#size","390");
    await page.frameLocator("#application iframe").locator("#menu-toggle summary").tap();
    await page.frameLocator("#application iframe").locator("#read").tap();
    await page.frameLocator("#application iframe").locator("#install").waitFor();
    assert.equal(await page.inputValue("#live-page"),"guide.html");
    await page.selectOption("#live-page","index.html");
    // Framework controls have their own HTML IDs. Show the closest declared
    // container separately from a link to a directly authored node.
    await page.tap("#ui-coverage");
    for (const sample of proof.samples) {
      const view=sample.path.slice(1)+"@"+sample.width;
      await page.selectOption("#ui-evidence-sample",view);
      assert.equal(await page.locator("#ui-witnesses li > button[data-source]").count(),
        sample.steps.length+sample.gaps.length,view);
      assert.equal(await page.locator("#ui-witnesses li").filter({hasText:"Unsupported"}).count(),0,view);
    }
    await page.selectOption("#ui-evidence-sample","climb.html@390");
    const sourceFor=id=>page.locator("#ui-witnesses li").filter({hasText:id}).locator("button");
    assert.match(await sourceFor("#skip").innerText(),/^Source · Site/);
    assert.match(await sourceFor("#menu-toggle").innerText(),/^Container · Site/);
    assert.match(await sourceFor("#start").innerText(),/^Container · ClimbPage/);
    await sourceFor("#start").tap();
    assert.match(await page.textContent("#component-source code"),/^component ClimbPage\(/);
    await page.tap("#component-source-close");
    await page.tap("#ui-coverage");
    // Replay the real page in its own frame. Open the compact menu without
    // touching the sandbox preview or the application selected there.
    await page.selectOption("#ui-evidence-sample","guide.html@390");
    await page.tap("#ui-replay");
    const frame=page.locator("#ui-browser-frame");
    await frame.waitFor();
    assert.equal(await frame.getAttribute("sandbox"),"allow-scripts allow-same-origin");
    assert.equal(await frame.evaluate(node=>node.src),root+"guide.html");
    const guide=page.frameLocator("#ui-browser-frame");
    await guide.locator("#install").waitFor();
    assert(await guide.locator("#menu #reference-link").isHidden());
    await guide.locator("#menu-toggle summary").press("Enter");
    await guide.locator("#menu #reference-link").waitFor();
    await page.tap("#ui-replay-close");
    await frame.waitFor({state:"hidden"});
    assert.equal(await page.inputValue("#live-page"),"index.html");
    await page.emulateMedia({colorScheme:"dark"});
    await page.locator("#ui-search-status").filter({hasText:"Theme changed"}).waitFor();
    await ready();
    await page.addScriptTag({content:axe});
    const contrast=async()=>assert.deepEqual(await page.evaluate(async ()=>
      (await axe.run(document,{runOnly:["color-contrast"]})).violations.flatMap(v=>v.nodes.map(n=>n.target))),[]);
    await page.tap("#open-library");
    await page.fill("#library-query","AppGuide");
    assert.equal(await page.innerText("#library-detail h2"),"AppGuide");
    await page.fill("#library-query"," overview ");
    assert.equal(await page.locator("#library-list").getByText("AppGuide",{exact:true}).count(),1);
    assert.equal(await page.innerText("#library-list [aria-pressed=true] strong"),"Overview");
    assert.match(await page.innerText("#library-detail"),/Used in .*1[\s\S]*Site/);
    await page.tap("#library-detail > [data-source]");
    await page.locator("dialog#component-source[open]").waitFor();
    const source=await readFile("website/entaxis-ui-landing.spec","utf8");
    const declaration=source.match(/^component Overview\(\) \{[\s\S]*?^\}/m);
    assert(declaration,"Missing Overview component");
    const line=source.slice(0,declaration.index).split("\n").length;
    assert((await page.innerText("#component-source-location")).endsWith("entaxis-ui-landing.spec:"+line));
    assert.equal((await page.textContent("#component-source code")).trim(),declaration[0]);
    await page.tap("#component-source-close");
    await page.locator("#component-source").waitFor({state:"hidden"});
    await contrast();
    await page.tap("#back-live");
    await page.tap("#quick-run");
    await page.locator("#status").filter({hasText:"Passed"}).waitFor();
    const check=async n=>{
      await page.tap("#open-metrics");
      await page.locator("#history-status").filter({hasText:n+" recorded run"}).waitFor();
      assert.match(await page.innerText("#tree-progress"),/21 distinct samples .* 0 violations/);
      if(n===1)await contrast();
      await page.tap("#back-metrics");
    };
    await check(1);
    await page.tap("#ui-evolve");
    await tuned(page,"proposed",["proposed","failed","unchanged"]);
    assert.match(await page.innerText("#ui-scope"),/in this tab/);
    await page.tap("#ui-accept");
    await tuned(page,"accepted",["accepted","failed"]);
    assert.notEqual(await page.evaluate(()=>entaxisProject.sandbox.css),original);
    await page.locator('#ui-evidence[data-origin="mismatch"]').waitFor();
    assert(await page.isHidden("#ui-measured"));
    await check(2);
    await page.tap("#ui-undo");
    await ready();
    assert.equal(await page.evaluate(()=>entaxisProject.sandbox.css),original);
    await page.locator('#ui-evidence[data-origin="published"]').waitFor();
    // Same project token and stylesheet, different published bytes.
    await page.route(root+"guide.html",route=>route.fulfill({body:"<main>A newer build</main>",contentType:"text/html"}));
    await page.selectOption("#ui-evidence-sample","guide.html@390");
    await page.tap("#ui-replay");
    await page.locator('#ui-evidence[data-origin="mismatch"]').waitFor();
    assert(await page.isHidden("#ui-replay-dialog"));
    await page.tap("#back-docs");
    await page.waitForURL(root+"index.html");
    bound.step("Studio's own layout");
    const trial=await unclocked(browser,{viewport:{width:1280,height:800},reducedMotion:"reduce"});
    trial.on("pageerror",error=>errors.push(error.message));
    try {
      await trial.route(/^https?:/,serve);
      await trial.goto(root+"try.html");
      await ready(trial);
      await trial.locator('#ui-evidence[data-origin="published"]').waitFor();
      checks.studioLayouts=await compareStudio(trial,home,out);
    } finally {await trial.close()}
    assert.deepEqual(errors,[]);
    console.log("Try it replayed the docs, opened the JSX source, ran the scenario, compared two measurements and restored the layout");
  } finally {await page.close()}
}

async function reviewDocs(browser) {
  bound.step("the pages at 17 widths");
  const page = await unclocked(browser, { javaScriptEnabled: false });
  page.on("pageerror", e => checks.errors.push(e.message));
  page.on("requestfailed", r => checks.errors.push(r.url()));
  page.on("request", r => {
    if (!r.url().startsWith("file:") && !r.url().startsWith("data:")) checks.errors.push(r.url());
  });
  for (const file of html) {
    await page.goto(url(file));
    assert.deepEqual(await page.locator("script").evaluateAll(nodes=>nodes.map(e=>e.getAttribute("src"))),
      scripts[file] || []);
    assert.deepEqual(await page.locator("#menu a").allTextContents(), ["Get started", "Reference", "Playground", "Try it"]);
    assert.equal(await page.locator("#brand").getAttribute("href"), "index.html");
    assert.equal(await page.locator("#menu [aria-current]").count(), file === "index.html" ? 0 : 1);
    if (file === "playground.html") assert(await page.locator("#offline-example").isVisible());
    // Inspect the printed JSX too. The guide and its source must teach the standalone command.
    const copy = await page.locator("body").textContent();
    assert.doesNotMatch(copy, /--here\b|\btask\b|\bslot\b/i);
    if (file === "guide.html" || file === "source.html") assert(copy.includes("entaxis-ui build hello"));
    for (const link of await page.locator("a.brand").all()) {
      assert.equal((await link.textContent()).replace(/\s/g, ""), "EntaxisUI");
    }
    assert.equal(await page.locator("h1").count(), 1);
    const ids = await page.locator("[id]").evaluateAll(nodes => nodes.map(n => n.id));
    assert.equal(new Set(ids).size, ids.length, "Duplicate ID " + file);
    for (const a of await page.locator("a").all()) {
      const href = await a.getAttribute("href");
      const id = await a.getAttribute("id");
      if (id === "try-studio" || (file === "index.html" && id === "open-studio"))
        assert.equal(href, "https://entaxis.github.io/entaxis-ui/try.html");
      else if (file === "guide.html" && id === "install")
        assert.equal(href, "https://github.com/entaxis/entaxis-ui#build-a-page");
      else if (file === "index.html" && id === "read-study")
        assert.equal(href, "https://github.com/entaxis/entaxis-ui/blob/main/records/website-study.md");
      else
        assert(href.startsWith("#") ? ids.includes(href.slice(1)) : html.includes(href.split("?")[0]), file + " " + href);
    }
    await page.evaluate(() => document.fonts.ready);
    assert(await page.evaluate(() => [...document.images].every(i => i.complete && i.naturalWidth)));
    checks.pages.push(file);
    for (const width of [240, 257, 269, 280, 320, 360, 390, 430, 568, 704, 705, 768, 844, 928, 1024, 1153, 1440]) {
      await page.setViewportSize({ width, height: 920 });
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      assert.equal(overflow, 0, file + " at " + width + "px overflowed by " + overflow);
      if (file === "components.html") {
        const escaped = await page.locator(".specimen > :is(dialog,select,ul)").evaluateAll(nodes =>
          nodes.filter(node => {
            const box = node.getBoundingClientRect(), region = node.parentElement.getBoundingClientRect();
            return !box.width || !box.height || box.left < region.left || box.right > region.right ||
              box.top < region.top || box.bottom > region.bottom;
          }).map(node => node.id));
        assert.deepEqual(escaped, [], "Controls outside the preview at " + width);
      }
      const compact = width <= 704;
      assert.equal(await page.locator("#menu-toggle").isVisible(), compact, "Menu at " + width);
      assert.equal(await page.locator("#menu").isVisible(), !compact);
      if (compact) {
        const toggle = page.locator("#menu-toggle summary");
        assert(await toggle.evaluate(b => b.offsetWidth >= 44 && b.offsetHeight >= 44));
        await toggle.click();
        assert(await page.locator("#menu").isVisible());
        assert(await page.locator("#menu a").evaluateAll(links => links.every(a => a.offsetHeight >= 44)));
        await toggle.press("Enter");
        assert(!await page.locator("#menu").isVisible());
      } else {
        const lines = await page.locator("#menu a").evaluateAll(links => new Set(links.map(a => a.offsetTop)).size);
        assert.equal(lines, 1, "Wrapped links at " + width);
      }
      if ([257, 320, 390].includes(width)) {
        const small = await page.evaluate(() => [...document.querySelectorAll('a:not(.skip), .kit-tools label')]
          .filter(a=>a.getClientRects().length && a.offsetHeight < 44).map(a=>a.id||a.textContent));
        assert.deepEqual(small,[], file + " has small tap targets");
        await page.evaluate(()=>document.documentElement.style.fontSize="200%");
        assert(await page.evaluate(()=>document.documentElement.scrollWidth <= document.documentElement.clientWidth), file + " enlarged");
        await page.evaluate(()=>document.documentElement.style.fontSize="");
      }
      if (width === 390 || width === 1440)
        await page.screenshot({path: out + "/" + file + "-" + width + ".png", fullPage:true});
      checks.screens.push([file, width]);
    }
  }
  await page.goto(url("index.html"));
  await page.locator("#learn").click();
  assert.equal(page.url(), url("guide.html"));
  assert.equal(await page.locator("#build pre").textContent(), "entaxis-ui init hello\nentaxis-ui build hello");
  for (const [id,file] of [["example","hello/index.spec"],["change","hello/theme.spec"]]) {
    assert.equal(await page.locator("#"+id+" .code-file").textContent(), file);
    const code = await page.locator("#"+id+" pre").textContent();
    assert.equal(code.trim(), (await readFile("website/"+file,"utf8")).trim());
  }
  assert.doesNotMatch(await page.locator("main").textContent(), /jsx_project|sample_view|Bind a name|decl\(/);
  for (const selector of [".keyword", ".literal", ".tag", ".binding", ".prop", ".call", ".command", ".number"]) {
    assert(await page.locator(".code " + selector).count(), "Missing syntax color " + selector);
  }
  const replacement = await page.locator("#compose-example code").textContent();
  await page.locator("#next").click();
  assert.equal(page.url(), url("reference.html"));
  assert.equal(await page.locator("#contents a").count(),7);
  assert.equal(await page.locator("#fit-demo").getAttribute("href"), "climb.html");
  await page.locator("#components-link").click();
  assert.equal(page.url(), url("components.html"));
  const gallery = await readFile("website/entaxis-ui-gallery.spec", "utf8");
  const demos = page.locator(".kit-entry");
  assert.equal(await demos.count(), 23);
  const kit = (await demos.locator(":scope > h2").allTextContents()).flatMap(title=>title.split(" / "));
  assert.equal(kit.length, 25);
  assert.equal(new Set(kit).size, kit.length);
  assert.equal(await page.locator(".kit-tools p").textContent(),kit.length + " components");
  await page.locator(".kit-jump summary").click();
  assert.equal(await page.locator(".kit-index a:visible").count(),await demos.count());
  await page.locator(".kit-index a[href='#demo-Tabs']").click();
  assert(page.url().endsWith("#demo-Tabs"));
  await page.locator("#draft").focus();
  await page.keyboard.press("ArrowRight");
  assert(await page.locator("#version").isVisible());
  assert(!await page.locator("#plan").isVisible());
  assert.equal(await page.locator("#edit").count(),0);
  assert.equal(await page.locator("#editor").textContent(),"Sign in to edit.");
  assert.equal(await page.locator("#profile :disabled").count(),4);
  assert.equal(await page.locator("#name").getAttribute("aria-describedby"),"name-hint");
  const choice = page.getByRole("combobox", {name:"Genre"});
  assert(await choice.isVisible() && await choice.isDisabled());
  assert.deepEqual(await choice.locator("option").evaluateAll(options=>options.map(o=>[o.value,o.text])),
    [["fiction","Fiction"],["history","History"]]);
  const collection = page.getByRole("list", {name:"Reading list"});
  assert.deepEqual(await collection.getByRole("listitem").evaluateAll(items=>
    items.map(li=>[...li.querySelectorAll("p")].map(p=>p.textContent))),
    [["The Time Machine","On loan"],["The Secret Garden","Available"]]);
  const dialog = page.getByRole("dialog", {name:"Loan details"});
  assert(await dialog.isVisible());
  assert(await dialog.evaluate(el=>el.open && !el.matches(":modal")));
  assert.equal(await dialog.locator("#due-date").textContent(),"Due Friday");
  for (const demo of await demos.all()) {
    const call = await demo.locator(".kit-pair > .code-panel code").textContent();
    assert(gallery.includes(call.replaceAll("\n","\n      ")), call);
    assert.doesNotMatch(call, /\s(source|text)=/);
    if (call.startsWith("<Code ")) {
      assert.equal(call, '<Code id="command" filename="Terminal" language="Shell">entaxis-ui test hello</Code>');
    }
    assert(call.startsWith("<" + (await demo.locator(":scope > h2").textContent()).split(" / ")[0] + " "), call);
    assert(await demo.locator(".specimen").isVisible());
  }
  const shade = () => page.locator(".specimen").first().evaluate(n => getComputedStyle(n).backgroundColor);
  const light = await shade();
  await page.locator("label[for=night]").click();
  const fading = await page.locator(".showroom").evaluate(root => root.getAnimations({subtree:true})
    .map(a=>a.transitionProperty).filter(property=>["color","background-color"].includes(property)));
  assert.deepEqual(fading, [], "Kit colors must switch together");
  assert.equal(light, "rgb(245, 250, 249)");
  assert.equal(await shade(), "rgb(11, 26, 35)");
  await page.locator("#compose").click();
  assert.equal(page.url(), url("reference.html"));
  await page.locator("#source").click();
  assert.equal(page.url(), url("source.html"));
  const shown = await page.locator(".source-listing code").textContent();
  assert.equal(shown.trim(), (await readFile("website/entaxis-ui-landing.spec","utf8")).trim());
  assert(await page.locator(".source-listing .tag").count());
  await page.locator("#back").click();
  assert.equal(page.url(), url("reference.html"));
  // Real touch controls and the page interpreter must work from disk without a server.
  bound.step("the touch walk and the playground");
  const touch = await unclocked(browser, { viewport:{width:390,height:844}, hasTouch:true, isMobile:true, offline:true });
  touch.on("pageerror", e => checks.errors.push(e.message));
  touch.on("request", r => { if (/^https?:/.test(r.url())) checks.errors.push(r.url()); });
  const tap = selector => touch.locator(selector).tap();
  async function follow(selector) {
    if (!await touch.locator(selector).isVisible() && await touch.locator(selector).evaluate(el => !!el.closest("#menu"))) await tap("#menu-toggle summary");
    const target = new URL(await touch.locator(selector).getAttribute("href"), touch.url()).href;
    await Promise.all([touch.waitForURL(target), tap(selector)]);
  }
  async function built() {
    await touch.locator("#studio:is([data-state=ready],[data-state=error])").waitFor();
    assert.equal(await touch.locator("#diagnostic").textContent(), "");
  }
  await touch.goto(url("index.html"));
  await follow("#read");
  assert.equal(touch.url(), url("guide.html"));
  await follow("#reference-link");
  await follow("#tools-nav");
  assert.equal(touch.url(), url("reference.html")+"#tools");
  await follow("#components-link");
  await tap("label[for=night]");
  assert(await touch.locator("#night").isChecked());
  await follow("#demo-Form a.inline");
  await built();
  assert.equal(await touch.locator("#project").inputValue(), "form");
  await follow("#brand");
  assert.equal(touch.url(), url("index.html"));
  await follow("#try");
  await built();
  assert.equal(touch.url(), url("playground.html"));
  assert.equal(await touch.locator("#climb-link").getAttribute("href"), "climb.html");
  const editor = touch.locator("#editor");
  const initial = await editor.inputValue();
  const heading = () => touch.frameLocator("#frame").locator("h1").textContent();
  const result = () => touch.locator("#markup code").textContent();
  assert.equal(initial, await readFile("website/hello/index.spec","utf8"));
  assert.equal(await result(), await readFile(resolve(out,"../starter/index.html"),"utf8"));
  assert.deepEqual(JSON.parse(await touch.locator("#json code").textContent()),
    JSON.parse(await readFile(resolve(out,"../starter.json"),"utf8")));
  assert.equal(await touch.locator("#frame").getAttribute("sandbox"), "");
  assert.equal(await touch.locator("#markup .code-file").textContent(), "index.html");
  assert.equal(await touch.locator("#json .code-file").textContent(), "page.json");
  assert.deepEqual(await touch.locator("#result .code-lang").allTextContents(), ["HTML", "JSON"]);
  for (const selector of ["#markup .tag", "#markup .prop", "#json .prop", "#json .literal"]) {
    assert(await touch.locator(selector).count(), selector + " has no syntax highlighting");
  }
  await touch.locator("#tokens .keyword").first().waitFor();
  for (const [width,height] of [[240,790],[257,1268],[269,1358],[280,620],[320,568],[568,320],[390,844],[844,390],[768,1024],[1024,768]]) {
    await touch.setViewportSize({width,height});
    await touch.locator("#editor").scrollIntoViewIfNeeded();
    assert.deepEqual(await touch.evaluate(() => [
      innerWidth, document.documentElement.scrollWidth === document.documentElement.clientWidth,
      document.querySelectorAll(".lab-controls button, .lab-controls select, .kit-tabs>label").length,
      [...document.querySelectorAll(".lab-controls button, .lab-controls select, .kit-tabs>label")].every(el=>el.offsetHeight>=44)
    ]), [width,true,9,true], "Editor controls at " + width);
    assert(await touch.frameLocator("#frame").locator("body").evaluate(b => b.scrollWidth <= b.ownerDocument.documentElement.clientWidth));
    if (width <= 928) {
      assert(await editor.evaluate(e => e.scrollHeight <= e.clientHeight + 1 && e.scrollWidth === e.clientWidth), "Starter clipped at " + width);
      assert(await editor.evaluate(e => e.clientWidth === document.querySelector("#tokens").clientWidth));
    }
    if (width === 257) {
      await touch.evaluate(() => scrollTo(0,0));
      await touch.screenshot({path:out+"/narrow.png"});
      await tap("#menu-toggle summary");
      assert(await touch.locator("#menu").isVisible());
      await tap("#menu-toggle summary");
    }
    checks.touch.push([width,height]);
  }
  await touch.setViewportSize({width:390,height:844});
  for (const [name,text] of [["hello","Hello, world."], ["reading","Reading list"], ["command","Test your page"], ["tabs","Field notes"], ["form","Your profile"]]) {
    await touch.selectOption("#project",name);
    await built();
    for (const [mode,selector] of [["tree","#json"],["html-code","#markup"],["preview","#frame"]]) {
      await tap("label[for="+mode+"]");
      assert(await touch.locator(selector).isVisible());
      if (mode === "preview") assert.equal(await heading(),text);
      else assert((await touch.locator(selector).textContent()).includes(text));
      checks.views.push([name,mode]);
    }
    await touch.setViewportSize({width:257,height:1268});
    await touch.locator(".edit-area.colored").waitFor();
    assert(await editor.evaluate(e => e.scrollHeight <= e.clientHeight + 1 &&
      e.clientWidth === document.querySelector("#tokens").clientWidth), name + " clipped at narrow width");
    await touch.setViewportSize({width:390,height:844});
    if (name === "tabs") {
      const frame = touch.frameLocator("#frame");
      await frame.locator("label[for=published]").tap();
      assert(await frame.locator("#story").isVisible());
      assert(!await frame.locator("#next").isVisible());
    }
    if (name === "form") {
      const frame = touch.frameLocator("#frame");
      assert.equal(await frame.locator("#profile :disabled").count(),4);
      await editor.fill((await editor.inputValue()).replace("allowed={true}", "allowed={false}"));
      await tap("#run");
      await built();
      assert.equal(await frame.locator("#editor").textContent(), "Sign in to edit.");
      assert.equal(await frame.locator("form").count(), 0);
      assert(!(await result()).includes("Display name"));
      assert(!(await touch.locator("#json code").textContent()).includes("Display name"));
    }
    if (name === "reading") {
      const frame = touch.frameLocator("#frame");
      await frame.locator("#again").tap();
      assert(touch.frames().some(f=>f.url()==="about:srcdoc#title"));
    }
  }
  await touch.selectOption("#project","hello");
  await built();
  await editor.fill(initial.replace("world","Zoë & Ada"));
  await tap("#run");
  await built();
  assert.equal(await heading(),"Hello, Zoë & Ada.");
  assert((await result()).includes("Zoë &amp; Ada"));
  await touch.setViewportSize({width:844,height:390});
  assert.equal(await heading(),"Hello, Zoë & Ada.");
  await tap("label[for=theme]");
  const palette = await editor.inputValue();
  await editor.fill(palette.replace("kit_theme()", "kit_dark_theme()"));
  await editor.press("Control+Enter");
  await built();
  assert.equal(await touch.frameLocator("#frame").locator("body").evaluate(b=>getComputedStyle(b).backgroundColor), "rgb(11, 26, 35)");
  await tap("label[for=index]");
  assert((await editor.inputValue()).includes("Zoë & Ada"));
  await tap("#reset");
  await built();
  assert.equal(await heading(),"Hello, world.");
  await tap("#reset");
  await built();
  assert.equal(await heading(),"Hello, Zoë & Ada.");
  const exported = touch.waitForEvent("download");
  await tap("#download");
  const download = await exported;
  assert.equal(download.suggestedFilename(), "index.spec");
  assert.equal(await readFile(await download.path(),"utf8"), await editor.inputValue());
  for (const [broken, message] of [
    [initial.replace("Heading","Unknown"), /ES\d+.*index.spec/],
    [initial.replace("Index()", "NotAnIndex()"),/Define component Index/],
    [initial.replace('id="title"', 'id=""'), /unique IDs/]
  ]) {
    await editor.fill(broken);
    await tap("#run");
    await touch.locator("#studio[data-state=error]").waitFor();
    assert.match(await touch.locator("#diagnostic").textContent(), message);
    assert.equal(await touch.locator("#frame").count(),0);
    assert.equal(await result(),"");
  }
  // Copy the two steps from Get started into the editor and compile them as one page.
  const composed = initial.replace("use entaxis-ui-kit;", "use entaxis-ui-jsx, entaxis-ui-kit;")
    .replace(/component Index\(\)[\s\S]*$/, replacement);
  await editor.fill(composed);
  await tap("label[for=theme]");
  await editor.fill(await readFile("website/hello/theme.spec","utf8"));
  await tap("#run");
  await built();
  assert.equal(await heading(),"Hello, Ada.");
  assert.equal(await touch.frameLocator("#frame").locator("#status").textContent(),"Ready");
  await tap("label[for=index]");
  await touch.locator("#preview").focus();
  await touch.keyboard.press("ArrowRight");
  assert(await touch.locator("#html-code").isChecked());
  await touch.setViewportSize({width:390,height:844});
  await tap("label[for=preview]");
  await touch.screenshot({path:out+"/playground-touch.png",fullPage:true});
  await touch.close();
  await reviewClimb(browser);
  assert.deepEqual(checks.errors, []);
  bound.step("the accessibility scans");
  const audit = await unclocked(browser, { reducedMotion:"reduce" });
  for (const file of html) {
    for (const theme of ["light", "dark"]) {
      await audit.emulateMedia({ colorScheme:theme });
      await audit.setViewportSize({width:theme === "light"?1280:375,height:900});
      await audit.goto(url(file));
      await audit.evaluate(() => document.fonts.ready);
      if (file === "playground.html") await audit.locator("#studio[data-state=ready]").waitFor();
      if (file === "climb.html") await audit.locator("#search[data-state=ready]").waitFor();
      await audit.addScriptTag({content:axe});
      const violations = await audit.evaluate(async () => (await axe.run(document, { runOnly: {type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa"]} })).violations.map(v=>[v.id,v.nodes.slice(0,3).map(n=>n.target)]));
      if (violations.length) checks.errors.push({file,theme,violations});
      if (theme === "dark") await audit.screenshot({path:out+"/"+file+"-dark.png",fullPage:true});
    }
  }
  assert.deepEqual(checks.errors, []);
  console.log(checks.pages.length + " pages, " + checks.screens.length + " page and width combinations, " + checks.views.length + " playground views, " + kit.length + " kit components, " + checks.climbs.length + " completed climbs, touch, keyboard and 14 accessibility scans passed");
}

// The one bound of this review. The whole website step took 233 to 285 s at a load of 24 to 26 and
// 532 s at 55 to 83, so the bound ends only a run that never finishes. It leaves room for the
// published proof's own 10 minutes and ends the run inside the Studio plan's 30-minute step limit.
const browser = await chromium.launch({ ignoreDefaultArgs:["--hide-scrollbars"] });
const bound = jobBound(browser, 20, "The website review");
try {
  if (process.argv[5]!=="--studio") await reviewDocs(browser);
  await reviewStudio(browser);
  bound.step("the paired layouts");
  checks.layoutPairs=await compareLayouts(browser,html,url);
  console.log(checks.layoutPairs.length+" paired layouts · "+checks.layoutPairs.filter(x=>x.heldOut).length+" held out");
  await writeFile(out + "/browser.json", JSON.stringify(checks, null, 2));
} catch (error) {
  bound.fail(error);
} finally {
  bound.end();
  await browser.close();
}
