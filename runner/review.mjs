// Offline developer runner built from examples/form. Only the Run actions need the project.
import { jobBound, replayScreen } from "../targets/web/web-driver.mjs";
import assert from "node:assert/strict";
import { execFileSync, spawn } from "node:child_process";
import { once } from "node:events";
import { readFileSync, watch } from "node:fs";
import { createRequire } from "node:module";
import { cp, mkdir, mkdtemp, readdir, readFile, realpath, rm, symlink, writeFile } from "node:fs/promises";
import { basename, dirname, relative, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const [site, out, ...inputs] = process.argv.slice(2);
const [failing, starter, cli, release, app, inline] = inputs;
await mkdir(out, { recursive:true });
if (site === "--examples") {
  await stageStateful(out);
  console.log("Created the Books screen and disposable Shelf projects.");
  process.exit(0);
}
if (site === "--install") await rm(resolve(out,"install.json"),{force:true});
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const axe = await readFile(require.resolve("axe-core/axe.min.js"), "utf8");
const url = pathToFileURL(resolve(site,"index.html")).href;
const checks = { screens:[], runs:[], audits:[], errors:[] };
const controls = "#run, #run-all, #cases button, #steps button, #previous, #next, #ui-tuning button, #ui-stateful button";
const mobile = [[257,568], [320,568], [844,390], [390,844]];
// A browser job ends on its own: the observer has one bound of ten minutes and Studio
// reports it. Every wait for a job's outcome uses this bound, never a shorter clock.
const browserJob = {timeout:610000};
// No other wait of this review has a clock of its own: each ends on Studio's or the runner's
// own event, and Studio ends each operation it starts with a bound of its own. The review has
// one bound, set where the browser starts at the end of the file.

// A search ends proposed, failed or unchanged; Studio's own bound for it ends it as failed.
// Wait for its end, then require the expected one, so a failed search fails with its status.
async function searched(page, expected) {
  await page.locator("#ui-tuning:is([data-state=proposed],[data-state=failed],[data-state=unchanged])").waitFor();
  assert.equal(await page.locator("#ui-tuning").getAttribute("data-state"),expected,
    await page.locator("#ui-search-status").innerText());
}

async function fit(page, sizes, phase, touch = false) {
  for (const [width,height] of sizes) {
    await page.setViewportSize({width,height});
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= document.documentElement.clientWidth),
      phase + " overflow at " + width);
    if (touch) {
      const small = await page.locator(controls).evaluateAll(buttons => buttons
        .filter(b => b.getClientRects().length && (b.offsetHeight < 44 || b.offsetWidth < 44))
        .map(b => b.id || b.textContent));
      assert.deepEqual(small, [], phase + " small tap targets at " + width);
    }
    checks.screens.push([phase,width,height]);
  }
}

async function audit(page, name, scope="body") {
  await page.addScriptTag({content:axe});
  // Axe otherwise attempts a second stylesheet load using XHR, forbidden on file URLs.
  // Keep the real document, computed styles and the application's network guard intact.
  const violations = await page.evaluate(async selector => (await axe.run(selector==="body"?document:document.querySelector(selector), {
    preload:false,
    runOnly:{type:"tag", values:["wcag2a","wcag2aa","wcag21a","wcag21aa"]},
  })).violations.map(v => [v.id, v.nodes.slice(0,3).map(n => n.target)]),scope);
  if (violations.length) checks.errors.push({name,violations});
  checks.audits.push(name);
}

async function review(browser, touch) {
  bound.step("the offline runner with "+(touch ? "touch" : "the keyboard"));
  // A new context gives the touch run an empty cache and a separate worker.
  const page = await browser.newPage({
    offline:true, hasTouch:touch, isMobile:touch, viewport:touch ? {width:390,height:844} : {width:1440,height:920},
  });
  page.setDefaultTimeout(0);
  const sizes = touch ? mobile : [[1280,800],[1440,920]];
  const mode = touch ? "touch" : "keyboard";
  let loads = 0;
  page.on("pageerror", e => checks.errors.push(e.message));
  page.on("requestfailed", r => checks.errors.push("Failed to load " + new URL(r.url()).pathname));
  page.on("request", r => {
    const resource = new URL(r.url());
    if (!["file:","data:","blob:"].includes(resource.protocol)) checks.errors.push("Network request to " + resource.origin);
    if (resource.pathname.endsWith("/project.js")) loads++;
  });
  const scenario = name => page.locator("#cases button").filter({hasText:name});
  const steps = page.locator("#steps button");
  const state = page.locator("#state code");
  const activate = button => touch ? button.tap() : button.press("Enter");
  async function ready() {
    await page.locator("#runner[data-state=ready]").waitFor();
    await page.evaluate(() => document.fonts.ready);
    assert.equal(await page.locator("#cases button").count(), 3);
    for (const name of ["save","refuse","retry"]) assert.equal(await scenario(name).count(), 1);
    assert.equal(loads, 0, "project.js loaded before Run");
  }
  async function run(name, expected) {
    if (name !== "save") await activate(scenario(name));
    await activate(page.locator("#run"));
    await page.locator('#runner[data-state=done][data-scenario="' + name + '"]').waitFor();
    await state.filter({hasText:expected}).waitFor();
    assert.equal(loads, 1, "Expected one project load per session");
    assert.deepEqual(JSON.parse(await page.locator("#measures code").textContent()), {
      resolved_edits:name === "retry" ? 2 : 1, pending_edits:0
    });
    const timing = {};
    for (const phase of ["load","run","render"]) {
      timing[phase] = await page.locator("#" + phase + "-time").innerText();
      assert.match(timing[phase], /\d\s*ms\b/i, phase + " timing");
    }
    checks.runs.push({mode, name, timing});
  }
  try {
    await page.goto(url);
    await ready();
    await fit(page, sizes, mode + "-ready", touch);
    assert.equal(loads, 0);
    await run("save","Mira");
    await fit(page, sizes, mode + "-save", touch);
    if (!touch) await page.screenshot({path:out+"/save-desktop.png", fullPage:true});

    // Start and the first snapshot precede submit. The candidate is pending at that step.
    assert.equal(await steps.count(), 9);
    assert.match(await steps.first().innerText(), /start/i);
    assert.match(await steps.last().innerText(), /snapshot/i);
    await activate(steps.first());
    await state.filter({hasText:"Ada", hasNotText:"Mira"}).waitFor();
    await activate(steps.filter({hasText:"submit"}).first());
    await state.filter({hasText:"Mira"}).waitFor();
    assert((await state.textContent()).includes("Ada"));
    await activate(page.locator("#previous"));
    await state.filter({hasText:"Ada", hasNotText:"Mira"}).waitFor();
    await activate(page.locator("#next"));
    await state.filter({hasText:"Mira"}).waitFor();
    await fit(page, sizes, mode + "-step", touch);
    await activate(steps.last());
    await state.filter({hasText:"Mira", hasNotText:"Ada"}).waitFor();

    if (touch) {
      await run("refuse","Ada");
      await activate(steps.nth(1));
      assert.match(await page.locator("#outcome").textContent(),/Refused.*unauthenticated/);
      assert.equal(await page.locator("#status").textContent(),"Passed");
      await run("retry","Lee");
      await fit(page, sizes, "touch-retry", true);
    }
    // A cold reload must restore the lightweight shell even after inspecting a trace.
    loads = 0;
    await page.reload();
    await ready();
    await activate(page.locator("#run-all"));
    await page.locator("#overall").filter({hasText:/3\s+passed/i}).waitFor();
    assert.equal(loads, 1);
    await activate(page.locator("#explore-run"));
    await page.locator("#coverage").filter({hasText:"100 walks"}).waitFor();
    assert.equal(await page.locator("#chart > div").count(),4);
    const explored = JSON.parse(await page.locator("#evidence code").textContent());
    assert.equal(explored.states,7);
    assert.equal(explored.ok,true);
    await fit(page, sizes, mode + "-all", touch);
    if (touch) await page.screenshot({path:out+"/completed-mobile.png"});
    await audit(page, mode);
  } finally {
    await page.close();
  }
}

async function checkFailure(browser) {
  bound.step("the failing model and the starter");
  const page = await browser.newPage({offline:true,viewport:{width:320,height:640}});
  page.setDefaultTimeout(0);
  page.on("pageerror", e => checks.errors.push(e.message));
  try {
    await page.goto(pathToFileURL(resolve(failing,"index.html")).href);
    const root = page.locator("#runner");
    assert.equal(await root.getAttribute("data-scenario"),"needs-two");
    // Stop while the lazy payload is still loading. A new run owns the worker.
    await page.evaluate(() => {
      const start = document.getElementById("run");
      start.click(); start.click(); start.click();
    });
    await page.locator("#runner[data-state=done][data-verdict=fail]").waitFor();
    assert((await page.locator("#issue").textContent()).length > 0);
    assert.deepEqual(JSON.parse(await page.locator("#measures code").textContent()),{actions:1});
    await page.locator("#run-all").click();
    await page.locator("#overall").filter({hasText:"1 passed · 1 failed"}).waitFor();
    await page.locator("#runner[data-state=done]").waitFor();
    await fit(page, mobile, "failure");
    let renderers = 0;
    page.on("request",r=>{ if (r.url().endsWith("/preview.js")) renderers++; });
    await page.goto(pathToFileURL(resolve(starter,"index.html")).href);
    await page.locator("#run").click();
    await page.locator("#runner[data-state=done][data-verdict=pass]").waitFor();
    const view = JSON.parse(await page.locator("#state code").textContent());
    assert.match(view.files["index.html"],/Hello, world/);
    assert.equal(renderers,0);
    assert.equal(await page.locator("iframe").count(),0);
    await page.locator("#preview summary").click();
    await page.locator("#page-time").filter({hasText:/Preview load .* ms/}).waitFor();
    assert.equal(renderers,1);
    assert.equal(await page.locator("#mount iframe").getAttribute("sandbox"),"");
    assert.equal(await page.frameLocator("#mount iframe").locator("h1").textContent(),"Hello, world.");
    await fit(page, mobile, "deferred-preview");
  } finally { await page.close(); }
}

function packageFiles(tools,query) {
  return JSON.parse(execFileSync(resolve(tools,"bin/entaxis-systems"), [
    "--no-stdlib","-w","3-web/entaxis-ui-command.spec","query","@entaxis-ui-command/"+query,"--json"
  ], {encoding:"utf8"}));
}

// Keep the starter independent of the optional browser driver and example projects.
async function reviewInstallation(browser,home,binary,tools) {
  const [bundle] = packageFiles(tools,"installation");
  const companion = resolve(dirname(await realpath(binary)),basename(bundle.companion));
  const root = resolve(home,"installation"), cwd = resolve(home,"hello");
  const command = resolve(root,bundle.launcher);
  await cp(binary,command,{dereference:true});
  await cp(companion,resolve(root,bundle.companion),{dereference:true});
  for (const name of bundle.release)
    await cp(resolve(tools,name),resolve(root,name),{dereference:true});
  const files = (await readdir(root,{recursive:true,withFileTypes:true}))
    .filter(file=>file.isFile()).map(file=>relative(root,resolve(file.parentPath,file.name))).sort();
  const env = {HOME:home,PATH:"",TMPDIR:home};
  const run = action=>execFileSync(command,[action,"hello"],{cwd:home,env,encoding:"utf8"});
  run("init");
  run("build");
  run("test");
  const page = await readdir(resolve(home,"build/site"));
  const matching = run("render") === await readFile(resolve(home,"build/site/index.html"),"utf8");

  const project = await readdir(cwd);
  const preview = await reviewDevelopment(browser,cwd,reviewStarter,{command,env});
  const receipt = {files,environment:Object.keys(env).sort(),empty_path:env.PATH==="",
    project,page,matching,...preview};
  await writeFile(resolve(out,"install.json"),JSON.stringify(receipt)+"\n",{mode:0o600});
}

async function reviewDevelopment(browser, cwd, review,
    {command=resolve(cli),env={...process.env,ENTAXIS_HOME:release}}={}) {
  bound.step("Studio on "+basename(cwd)+(review.name ? " ("+review.name+")" : ""));
  const page = await browser.newPage({viewport:{width:1280,height:850}});
  const dev = spawn(command, ["dev","--ui","--no-open"], {
    cwd, env, stdio:["ignore","pipe","pipe"]
  });
  const closed = once(dev,"exit");
  let diagnostic = "";
  dev.stderr.on("data",chunk=>{diagnostic = (diagnostic+chunk).slice(-600);});
  page.setDefaultTimeout(0);
  try {
    const [chunk] = await Promise.race([once(dev.stdout,"data"),closed.then(()=>{throw Error(diagnostic);})]);
    const url = chunk.toString().trim();
    assert.match(url,/^http:\/\/127\.0\.0\.1:\d+\/site\/index\.html$/);
    await page.goto(url);
    return await review(page, cwd);
  } finally {
    dev.kill("SIGTERM");
    await closed;
    await page.close();
  }
}

async function measurements(page, count) {
  const custom=await page.evaluate(async()=>{
    const nodes=readObservation().components.slice(0,1);
    const rules=[{key:"$",name:"Time",measure:"ready_ms",aggregate:"self",better:"lower",limit:10}];
    const sample=ready_ms=>componentMeasures(nodes,{"$":{ready_ms}});
    const run=await inspectUI({nodes:sample(12),baseline:sample(11),rules});
    return [run.results[0].kpis.Time,run.results[0].violations,run.regressions];
  });
  assert.deepEqual(custom,[12,["Time"],["$"]]);
  assert.equal(await page.evaluate(async()=>{
    const nodes=readObservation().components.slice(0,1);
    try {
      await inspectUI({nodes,rules:[{key:"$",name:"violations",measure:"width",aggregate:"self",better:"higher"}]});
      return false;
    } catch {return true}
  }),true,"A consumer cannot change the direction of the failure count");
  await page.locator("#open-metrics").click();
  await page.locator("#measure-all").click();
  await page.locator("#tree-progress").filter({hasText:/visits|Incomplete/}).waitFor();
  assert.match(await page.locator("#tree-progress").innerText(),new RegExp(count+" distinct samples"));
  await page.locator("#stop-tree").waitFor({state:"hidden"});
  await page.locator("#history-plot strong").waitFor();
  assert.match(await page.locator("#history-plot strong").innerText(),/Baseline/);
  assert.equal(await page.locator("#history-base option").count(),1);
  await page.locator("#walk-tree").click();
  await page.locator("#stop-tree").waitFor({state:"hidden"});
  const trace=page.locator("#tree-trace button");
  const order=await trace.allTextContents();
  assert.equal(order.length,24);
  await page.locator("#walk-tree").click();
  await page.locator("#stop-tree").waitFor({state:"hidden"});
  assert.deepEqual(await trace.allTextContents(),order);
  await trace.first().click();
  await page.locator("#metric-detail .metric-values").first().waitFor();
  await page.locator("#history-status").filter({hasText:"×"}).waitFor();
  for (const metric of ["object_text","subtree_object_text","subtree_controls"])
    await page.selectOption("#history-metric",metric);
  await page.locator("#history-plot strong").waitFor();
  await page.locator("#metric-detail summary").first().click();
  await page.locator("#metric-detail .rule-form select").first().selectOption("height");
  await page.locator("#metric-detail .rule-form button").click();
  await page.locator("#metric-detail [data-bad=true]").first().waitFor();
  await page.locator("#measure-all").click();
  await page.locator("#stop-tree").waitFor({state:"hidden"});
  assert.equal(await page.locator("#history-base option").count(),1,"Trial limits cannot change history");
  await page.locator("#page-tree button").first().click();
  await page.locator("#history-status").filter({hasText:"· Site ·"}).waitFor();
  await audit(page,"measurements","#app-metrics");
  await page.locator("#back-metrics").click();
}
async function reviewInline(page) {
  await page.locator("#app-metrics").waitFor();
  await page.locator("#compare-tree").click();
  await page.locator("#stop-tree").waitFor({state:"hidden"});
  assert.match(await page.locator("#tree-progress").innerText(),/3 samples .*0 component regressions/);
  await page.locator("#back-metrics").click();
  await measurements(page,3);
  await page.locator("#open-derived").click();
  assert.equal(await page.inputValue("#review-kind"),"Core witnesses");
  assert.ok(await page.isVisible("#run-derived"),"Open the runnable scenarios first");
  await page.locator("#run-derived").click();
  await page.locator("#stop-derived").waitFor({state:"hidden"});
  assert.match(await page.locator("#replay-status").innerText(),/13 passed · 0 failed/);
  await page.selectOption("#review-kind","Action evidence");
  assert.match(await page.locator("#review-list").innerText(),/list\/add\s+inline · owner/);
  assert.equal(await page.isVisible("#run-derived"),false);
  await page.selectOption("#review-kind","Inline journeys");
  assert.match(await page.locator("#review-list").innerText(),/list\/add/);
}
async function reviewStarter(page,cwd) {
  const file = resolve(cwd,"index.spec"), source = await readFile(file,"utf8");
  const heading = page.frameLocator("#application iframe").locator("h1");
  await heading.filter({hasText:"Hello, world."}).waitFor();
  const initial = await heading.textContent();
  await writeFile(file, source.replace("world","Rae"));
  await heading.filter({hasText:"Hello, Rae."}).waitFor();
  const edited = await heading.textContent();
  const {during,after,diagnostic} = await reviewRepair(page,file,source,heading);
  return {headings:[initial,edited,during,after],diagnostic};
}

async function reviewReload(page, cwd) {
  const file = resolve(cwd,"index.spec"), source = await readFile(file,"utf8");
  const heading=page.frameLocator("#application iframe").locator("h1");
  await heading.filter({hasText:"Hello, world."}).waitFor();
  assert.match(await page.locator("#clean-build").innerText(),/^\d+ ms$/);
  await page.locator("#open-derived").click();
  await page.locator("#run-derived").click();
  await page.locator("#stop-derived").waitFor({state:"hidden"});
  assert.match(await page.locator("#replay-status").innerText(),/66 passed · 0 failed/);
  await page.selectOption("#review-kind","Collection journeys");
  assert.equal(await page.locator("#review-list details").count(),2);
  assert.equal(await page.locator("#run-derived").innerText(),"Run model paths · 1");
  await page.locator("#run-derived").click();
  await page.locator("#stop-derived").waitFor({state:"hidden"});
  assert.match(await page.locator("#replay-status").innerText(),/1 passed · 0 failed/);
  await page.locator("#run-matrix").click();
  await page.locator("#stop-derived").waitFor({state:"hidden"});
  assert.match(await page.locator("#replay-status").innerText(),/684 passed · 0 failed · 552 refused/);
  await page.locator("#review-list button").first().click();
  await page.locator("#stop-derived").waitFor({state:"hidden"});
  assert.match(await page.locator("#replay-detail").innerText(),/Refused/);
  await audit(page,"derived","#app-derived");
  await page.locator("#back-derived").click();
  await measurements(page,3);
  assert.match(await page.locator("#file-budget").innerText(),/^4 authored files/);
  const names=await page.locator("#history-metric option").allTextContents();
  assert(names.includes("Unprojected object text"));
  assert(names.includes("units/progress · total · pages"));
  assert(names.includes("units/progress · authored · files"));
  assert(!names.includes("total files"));
  await page.locator("#open-library").click();
  assert.equal(new URL(page.url()).hash,"#components");
  await page.locator("#library-list button").filter({hasText:"Welcome"}).first().waitFor();
  await page.fill("#library-query","Welcome");
  await page.getByRole("button",{name:/^Welcome/}).first().click();
  assert.match(await page.locator("#library-detail").innerText(),/Index/);
  await page.locator("#back-live").click();
  await page.selectOption("#size","390");
  await fit(page, mobile, "live");
  await writeFile(file, source.replace("world","Rae"));
  await heading.filter({hasText:"Hello, Rae."}).waitFor();
  await page.locator("#review-result").filter({hasText:"Source changed"}).waitFor({state:"attached"});
  assert.equal(await page.locator("#run-matrix").getAttribute("hidden")!==null,true);
  await page.click("#open-metrics");
  await page.locator("#history-plot strong[data-change=unchanged]").waitFor();
  assert.equal(await page.locator("#history-base option").count(),2);
  assert.equal(await page.locator("#history-plot circle").count(),2);
  await page.locator("#history-base").selectOption({index:1});
  await page.locator("#history-plot strong[data-change=initial]").waitFor();
  await page.click("#back-metrics");
  await page.locator("#run").click();
  await page.locator("#runner[data-state=done]").waitFor();
  assert.match(await page.locator("#state code").textContent(),/Hello, Rae/);
  await reviewRepair(page,file,source,heading);
  assert.equal(await page.locator("#steps button").count(),0);
  // The publisher reuses a single greeting as both the document title and
  // the heading. Each of the three viewports must independently report both.
  await writeFile(file, source.replace("world","[object Object]"));
  await heading.filter({hasText:"Hello, [object Object]."}).waitFor();
  await page.click("#open-metrics");
  await page.locator("#tree-progress").filter({hasText:/distinct samples|Incomplete/}).waitFor();
  assert.match(await page.locator("#tree-progress").innerText(),/3 distinct samples .* 6 violations$/);
  await page.locator("#stop-tree").waitFor({state:"hidden"});
  await page.selectOption("#history-metric","Unprojected object text");
  await page.locator("#history-plot strong[data-change=regressed]").waitFor();
  await page.click("#walk-tree");
  await page.locator("#stop-tree").waitFor({state:"hidden"});
  const bad=page.locator("#tree-trace button").filter({hasText:"object_text"});
  assert.equal(await bad.count(),24);
  await bad.first().click();
  await page.locator("#metric-detail p").filter({hasText:"1 violation below"}).waitFor();
  await page.locator("#page-tree button").filter({hasText:"#title"}).first().click();
  await page.locator("#metric-detail [data-bad=true]").filter({hasText:"Unprojected object text"}).waitFor();
  assert.doesNotMatch(await page.locator("#metric-detail").innerText(),/\[object Object\]/);
  await page.click("#back-metrics");
  await writeFile(file, source.replace("world","reader"));
  await heading.filter({hasText:"Hello, reader."}).waitFor();
  await page.click("#open-metrics");
  await page.locator("#tree-progress").filter({hasText:/distinct samples|Incomplete/}).waitFor();
  assert.match(await page.locator("#tree-progress").innerText(),/3 distinct samples .* 0 violations$/);
  await page.locator("#stop-tree").waitFor({state:"hidden"});
  await page.selectOption("#history-metric","Unprojected object text");
  const points=await page.locator("#history-base option").count();
  await page.locator("#history-base").selectOption({index:points-2});
  await page.locator("#history-plot strong[data-change=improved]").waitFor();
  await page.click("#back-metrics");
  await writeFile(file, source);
  await heading.filter({hasText:"Hello, world."}).waitFor();
  checks.objectText={samples:3,walk:24,counts:[0,6,0],trend:"improved"};
  checks.hotReload = true;
  console.log("Live edit, refreshed scenario, diagnostic, last working page and recovery passed");
}

async function reviewRepair(page,file,source,heading) {
  await writeFile(file,"package app; broken declaration");
  await page.locator("#build-error").waitFor();
  const diagnostic = await page.locator("#build-error").isVisible();
  const during = await heading.textContent();
  assert.equal(during,"Hello, Rae.");
  await writeFile(file, source);
  await heading.filter({hasText:"Hello, world."}).waitFor();
  assert.equal(await page.locator("#build-error").isVisible(),false);
  return {during,after:await heading.textContent(),diagnostic};
}

async function screenshots(page) {
  await page.locator("#ui-shots").waitFor();
  assert.match(await page.innerText("#ui-scope"),/script-free layout preview/);
  const shots=await page.locator("#ui-shots img").evaluateAll(nodes=>Promise.all(nodes.map(async img=>{
    await img.decode();
    return [img.currentSrc.startsWith("data:image/png"),img.naturalWidth,img.naturalHeight];
  })));
  assert.equal(shots.length,2);
  assert(shots.every(([png,width,height])=>png && width && height));
  return shots;
}

async function reviewSearch(page, cwd) {
  const file = resolve(cwd,"entaxis-ui-form-site.spec");
  const source = await readFile(file,"utf8");
  const gap = "layout_gap: Int = 16";
  const kpi = value => page.locator("#ui-kpis").filter({hasText:String(value)}).waitFor();
  const styles = () => page.frameLocator("#application iframe").locator("#editor").evaluate(form =>
    [getComputedStyle(form).rowGap, getComputedStyle(form.querySelector("#handle")).minBlockSize]);
  const search = async () => {
    await page.locator("#ui-objective").click();
    await page.locator("#ui-tuning:is([data-state=proposed],[data-state=failed],[data-state=unchanged])").waitFor();
    assert.equal(await page.locator("#ui-tuning").getAttribute("data-state"),"proposed",await page.locator("#ui-search-status").innerText());
    assert.match(await page.locator("#ui-result").innerText(),/148/);
    assert.equal(await readFile(file,"utf8"),source);
  };
  await kpi(184);
  assert.deepEqual(await styles(),["16px","52px"]);
  await search();
  await fit(page, mobile, "proposal", true);
  await fit(page, [[1280,850]], "proposal");
  assert.equal(await page.inputValue("#ui-target"),"editor");
  assert.match(await page.innerText("#ui-deltas"),/Max reach/);
  assert.match(await page.innerText("#ui-deltas"),/Rule violations/);
  const [before,after]=await screenshots(page);
  assert(before[2]>after[2]);
  assert((await page.innerText("#ui-deltas")).includes(before[2]+" → "+after[2]+" px"));
  await page.selectOption("#size","390");
  assert.equal(before[1],await page.frameLocator("#application iframe").locator("#editor").evaluate(el=>el.offsetWidth));
  await page.locator("#ui-tuning").screenshot({path:out+"/proposal.png"});
  await page.selectOption("#ui-target","submit");
  const [button,next]=await screenshots(page);
  assert(button[1]<before[1] && next[2]<button[2]);
  assert((await page.innerText("#ui-deltas")).includes(button[2]+" → "+next[2]+" px"));
  await page.selectOption("#ui-target",{label:"Full page"});
  for (const width of ["390","768","1280"]) {
    await page.selectOption("#ui-width",width);
    assert.deepEqual((await screenshots(page)).map(v=>v[1]),[+width,+width]);
  }
  await page.locator("#ui-toggle").click();
  await page.locator('#application iframe[sandbox=""]').waitFor();
  assert.deepEqual(await styles(),["12px","44px"]);
  await page.locator("#ui-toggle").click();
  await page.locator('#application iframe[sandbox="allow-scripts"]').waitFor();
  assert.deepEqual(await styles(),["16px","52px"]);
  // The model's compact winner depends on an unavailable service. A successful
  // model simulation cannot authorize a change to the actual profile editor.
  assert(await page.isDisabled("#ui-accept"));
  await page.click("#ui-verify");
  await page.locator("#ui-verdict").filter({hasText:/unavailable/}).waitFor(browserJob);
  assert(await page.isDisabled("#ui-accept"));
  assert.equal(await readFile(file,"utf8"),source);
  assert.deepEqual(await styles(),["16px","52px"]);
  await search();
  const edited = source.replace(gap,"layout_gap: Int = 15");
  await writeFile(file,edited);
  await kpi(179);
  assert.equal(await page.locator("#ui-accept:visible:enabled").count(),0);
  assert.equal(await readFile(file,"utf8"),edited);
  checks.tuning = {before:184,unverified:148,external:179};
  console.log("Blocked unavailable service and invalidated stale proposal");
}

async function reviewVerifiedSource(page,cwd) {
  const file=resolve(cwd,"optimization.spec"), original=await readFile(file,"utf8");
  const kpi=value=>page.locator("#ui-kpis").filter({hasText:String(value)}).waitFor();
  await kpi(48);
  await page.click("#ui-objective");
  await searched(page,"proposed");
  assert(await page.isDisabled("#ui-accept"));
  await page.click("#ui-verify");
  await page.locator('#ui-evidence[data-origin="proposal"][data-passed="true"]').waitFor(browserJob);
  assert.match(await page.innerText("#ui-verdict"),/4\/4 keyboard checks/);
  assert.equal(await readFile(file,"utf8"),original);
  await page.click("#ui-accept");
  await page.locator("#ui-tuning[data-state=accepted]").waitFor(browserJob);
  assert.match(await page.innerText("#ui-kpi-pair"),/\d+ → \d+ px/);
  await kpi(24);
  assert.equal(await page.getAttribute("#ui-evidence","data-origin"),"saved");
  assert.equal(await readFile(file,"utf8"),original.replace("inset: Int = 24","inset: Int = 12"));
  // The next run owns the rebuilt source, without the previous proposal.
  await page.click("#ui-verify");
  await page.locator('#ui-evidence[data-origin="local"][data-passed="true"]').waitFor(browserJob);
  assert.doesNotMatch(await page.innerText("#ui-kpi-pair"),/→/);
  await page.click("#ui-objective");
  await searched(page,"unchanged");
  assert.equal(await page.locator("#ui-accept:visible").count(),0);
  await page.click("#ui-undo");
  await kpi(48);
  assert.equal(await readFile(file,"utf8"),original);
  checks.verifiedSource={before:48,accepted:24,undone:48};
  console.log("Verified an integer default, rebuilt the saved page as verified and restored its source");
}

async function reviewEvolution(page, cwd) {
  const sheet = resolve(cwd,"entaxis.ui.css"), dest = cwd+"-site";
  await page.locator("#ui-summary").filter({hasText:/7 pages .* 21 viewport checks/}).waitFor();
  const pages = await page.locator("#live-page option").allTextContents();
  assert.equal(pages.length,7);
  assert(await page.locator("#ui-objective").isHidden());
  // Page zoom scales both CSS and devicePixelRatio. Force the first scan to
  // fail independently so retry also gets exercised if rounding changes.
  await page.addInitScript(()=>{
    if (window!==top) return;
    Object.defineProperty(window,"devicePixelRatio",{value:0.9});
    document.addEventListener("DOMContentLoaded",()=>{
      document.body.style.zoom="0.9";
      const fault=document.createElement("style");
      fault.id="force-mismatch";
      fault.textContent='[inert] iframe[width="768"] {width:767px!important}';
      document.head.append(fault);
    });
  });
  await page.reload();
  const failed=page.locator("#ui-tuning[data-state=failed]");
  await failed.waitFor();
  assert.match(await page.innerText("#ui-search-status"),/767 × 1024 instead of 768 × 1024/);
  await page.click("#ui-evolve");
  await failed.waitFor();
  assert(await page.isEnabled("#ui-evolve"));
  await page.evaluate(()=>document.getElementById("force-mismatch").remove());
  await page.locator("#ui-evolve").click();
  // The search ends in one of these states; Studio's own bound for it ends it as failed.
  await page.locator("#ui-tuning:is([data-state=proposed],[data-state=failed],[data-state=unchanged])")
    .waitFor();
  const status = await page.locator("#ui-search-status").innerText();
  assert.equal(await page.locator("#ui-tuning").getAttribute("data-state"),"proposed",status);
  assert.match(status,/21 views each/);
  const stats=await page.locator("#ui-count").innerText();
  assert.match(stats,/\d+ measured .* [1-9]\d* smaller/);
  await page.selectOption("#ui-width","768");
  const home = await screenshots(page);
  assert(home.every(([,w])=>w===768));
  assert(await page.evaluate(()=>[...document.querySelectorAll("[inert] iframe")].every(frame=>{
    sizeProjection(frame,768,1024);
    return frame.contentWindow.matchMedia("(width:768px)").matches;
  })));
  console.log("Fractional zoom, failed measurement retry and 768px captures passed");
  await page.locator("#ui-improved").check();
  const top=page.locator("#ui-list details").first();
  const id=await top.getAttribute("data-id"), name=await top.getAttribute("data-page");
  assert(Number(await top.getAttribute("data-saved"))>0);
  await top.locator("summary").click();
  assert.match(await top.innerText(),/390 .*768 .*1280 /s);
  await top.locator("button[data-source]").click();
  await page.locator("#component-source[open]").waitFor();
  assert.match(await page.innerText("#component-source-location"),/\.spec:\d+/);
  await page.keyboard.press("Escape");
  await top.getByRole("button",{name:/^Compare /}).click();
  const component=await screenshots(page);
  assert.equal(await page.inputValue("#ui-target"),id);
  assert.equal(await page.inputValue("#live-page"),name);
  await page.locator("#ui-improved").uncheck();
  await page.locator("#ui-filter").fill("#top");
  assert((await page.locator('#ui-list details[data-id="top"]').count())>1);
  await page.locator("#ui-filter").fill("");
  for (const width of [320,390,768,1280]) {
    await page.setViewportSize({width,height:900});
    assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),"component report overflows at "+width);
  }
  await page.selectOption("#ui-target",{label:"Full page"});
  await page.selectOption("#ui-route","guide.html");
  const guide = await screenshots(page);
  assert.equal(await page.inputValue("#live-page"),"guide.html");
  assert.notDeepEqual(guide,home);
  await page.locator("#ui-tuning").screenshot({path:out+"/website-proposal.png"});
  assert(await page.isDisabled("#ui-accept"));
  await page.click("#ui-verify");
  // Stop immediately on an error, even when it leaves no evidence panel.
  const complete=async expected=>{
    const outcome=page.locator('#ui-evidence[data-origin="proposal"][data-passed]');
    const stopped=page.locator('#ui-tuning[data-state="failed"], #ui-search-status:text-is("No browser approval issued.")');
    await outcome.or(stopped).first().waitFor(browserJob);
    if (!await outcome.isVisible()) {
      // Name the observer's own failure: Studio's queue keeps the job's record.
      const text=await page.innerText("#ui-search-status")+" "+await page.innerText("#ui-verdict");
      const id=/See job ([\w-]+)/.exec(text)?.[1];
      const job=id ? await page.evaluate(id=>fetch("/api/jobs/"+encodeURIComponent(id)).then(r=>r.text()),id) : "";
      assert.fail(text+(job ? " · job record: "+job.slice(-3000) : ""));
    }
    assert.equal(await outcome.getAttribute("data-passed"),String(expected),await page.innerText("#ui-verdict"));
    console.log("Website comparison",expected?"verified":"blocked");
  };
  await complete(false);
  assert(await page.isDisabled("#ui-accept"));
  assert.match(await page.innerText("#ui-verdict"),/Blocked.*[1-9]\d* changed without a check/);
  assert.match(await page.textContent("#ui-witnesses"),/Changed without a check · Changed .*? px/);
  await assert.rejects(readFile(sheet),{code:"ENOENT"});
  // Studio offers the retry only when the current build has no problem and some page passed.
  // Name the blocked views (marked ⚠) instead of waiting for a hidden button.
  assert(await page.isVisible("#ui-refine"),"Retry without edits is hidden: "+await page.innerText("#ui-verdict")+
    " · "+(await page.locator("#ui-evidence-sample option").allTextContents()).filter(v=>v.startsWith("⚠")).join(" | "));
  await page.click("#ui-refine");
  await complete(true);
  assert.match(await page.innerText("#ui-scope"),/Browser checks passed/);
  // Read every displayed pair, including the width never used to pick spacing.
  const comparisons=()=>page.locator("#ui-evidence-sample").evaluate(select=>
    Array.from(select.options,(option,i)=>{
      select.selectedIndex=i;
      select.dispatchEvent(new Event("change"));
      const pair=label=>{
        const card=Array.from(document.querySelectorAll("#ui-kpi-pair > div"))
          .find(el=>el.firstChild.textContent===label);
        return card.querySelector("strong").textContent.match(/\d+/g).map(Number);
      };
      return {view:option.value,heldOut:option.text.includes("Held out of search"),
        height:pair("Body height"),scroll:pair("Scroll")};
    }));
  const reviewed=await comparisons();
  assert.deepEqual(reviewed.map(row=>row.view).sort(),
    pages.flatMap(name=>[320,390,768,1280].map(width=>name+"@"+width)).sort());
  for(const row of reviewed) {
    assert.equal(row.heldOut,row.view.endsWith("@320"));
    for (const [before,after] of [row.height,row.scroll]) assert(after<=before,row.view);
  }
  assert(reviewed.some(row=>row.heldOut && row.height[1]<row.height[0]));
  const css = await page.locator("#ui-result pre").first().textContent();
  assert(css.includes("data-entaxis-page"));
  await assert.rejects(readFile(sheet),{code:"ENOENT"});
  await page.locator("#ui-accept").click();
  await page.locator('#ui-tuning:is([data-state="accepted"],[data-state="failed"])').waitFor(browserJob);
  assert.equal(await page.getAttribute("#ui-tuning","data-state"),"accepted",await page.innerText("#ui-search-status"));
  assert.equal(await page.getAttribute("#ui-evidence","data-origin"),"saved");
  assert.deepEqual(await comparisons(),reviewed);
  checks.comparisons=reviewed;
  assert.equal(await readFile(sheet,"utf8"),css);
  execFileSync(resolve(cli),["build","--out",dest],{cwd,env:{...process.env,ENTAXIS_HOME:release}});
  assert.equal(await readFile(resolve(dest,"entaxis.ui.css"),"utf8"),css);
  for (const name of pages) assert((await readFile(resolve(dest,name),"utf8"))
    .includes('<link rel="stylesheet" href="entaxis.ui.css">'),name);
  const published=await browser.newPage();
  published.setDefaultTimeout(0);
  try {
    await published.setViewportSize({width:1280,height:800});
    await published.goto(pathToFileURL(resolve(dest,"index.html")).href);
    const [current,original]=await published.evaluate(()=>{
      const body=document.body,top=document.getElementById("top");
      const height=()=>parseFloat(getComputedStyle(top).minHeight);
      const measured=height();
      body.removeAttribute("data-entaxis-page");
      return [measured,height()];
    });
    assert(current<original,"accepted scoped CSS must change the built page");
  } finally {await published.close();}
  await page.locator("#ui-undo").click();
  await page.locator("#ui-tuning[data-state=ready]").waitFor();
  await assert.rejects(readFile(sheet),{code:"ENOENT"});
  assert(await page.locator("#ui-measured").isHidden());
  // A shared ID can have different winners. The final check rejects a missing control.
  const independent=await page.evaluate(async()=>{
    const sheet=height=>'<style>div,button{min-height:'+height+'px;width:60px}</style>'+
      '<div id="shared">Title</div><button id="control">Open</button><button id="held" hidden>Later</button>';
    const a=await auditApp({"a.html":sheet(46),"b.html":sheet(60)});
    const job=entaxisWorker(evolutionWorker);
    const simulate=payload=>new Promise((resolve,reject)=>{
      job.onmessage=({data})=>data.error ? reject(Error(data.error)) : resolve(data);
      job.onerror=e=>reject(Error(e.message));
      job.postMessage(payload);
    });
    try {
      const {choices}=await simulate({...entaxisProject,owner:document.getElementById("system").textContent});
      const runs=choices.map(choice=>{
        const sweep=new Map(a.tunable.map(k=>[k,choice]));
        return a.assess(a.read(a.changes(sweep)),sweep);
      });
      const components=a.tunable.map(k=>({samples:runs.map(run=>run.scores.get(k))}));
      const {winners}=await simulate({params:{components}});
      const mixed=a.changes(new Map(a.tunable.map((k,i)=>[k,choices[winners[i]]])));
      const final=a.assess(a.read(mixed));
      const reject=a.assess(a.read('#control{display:none}'));
      const pages=[a.baseline.page,reject.page];
      const {passed}=await simulate({params:{pages,improved:1}});
      return {winners,heights:final.observed.map(x=>x.components.get("shared").height),passed};
    } finally {a.close();job.terminate();}
  });
  assert.deepEqual(independent,{winners:[1,0,4,0],heights:[44,44,44,56,56,56],passed:false});
  checks.evolution = {pages,status,stats,home,guide,id,name,component,independent};
  console.log("Website search, page screenshots, stylesheet publication and undo passed");
}

async function stageDriver(sdk,home) {
  const files=packageFiles(home,"observer");
  const observer=resolve(sdk,"browser");
  assert(files.includes("targets/web/static-review.mjs"));
  for (const file of files) {
    assert(!file.startsWith("/") && !file.split("/").includes(".."));
    if(file.endsWith("/")) {
      for (const entry of await readdir(file,{recursive:true,withFileTypes:true})) {
        if(!entry.isFile() || !entry.name.endsWith(".spec"))continue;
        const path=resolve(entry.parentPath,entry.name);
        await cp(path,resolve(observer,relative(".",path)));
      }
    } else await cp(file,resolve(observer,file));
  }
  const [bundle]=packageFiles(home,"installation");
  for (const file of bundle.examples) {
    assert.match(file,/^examples\/[a-z-]+\/[a-z-]+\.(spec|ui\.json)$/);
    await cp(file,resolve(sdk,file));
  }
}

// A release check uses the two installed commands and the installed SDK as-is.
// Only the source-build path stages files from the checkout.
async function localDriver(root,command,home) {
  const bin=await mkdtemp(resolve(root,"observer-"));
  const sdk=resolve(command ? dirname(bin) : home,"entaxis-ui");
  if (command) await stageDriver(sdk,home);
  const cli=command ? resolve(command) : resolve(home,"bin/entaxis-ui");
  const browser=command ? resolve(sdk,"browser/targets/web/static-review.mjs") : resolve(home,"bin/entaxis-ui-browser");
  await symlink(process.execPath,resolve(bin,"node"));
  await symlink(cli,resolve(bin,"entaxis-ui"));
  await symlink(browser,resolve(bin,"entaxis-ui-browser"));
  const books=resolve(sdk,"examples/books");
  assert.deepEqual((await readdir(books)).sort(),["books-app.spec","entaxis.ui.json"]);
  return {command:cli,books,observer:resolve(sdk,"browser"),env:{...process.env,PATH:bin,ENTAXIS_HOME:home}};
}

// Exercise the installed protocol as an independent IDE process. Receipt renames
// wake the test. A slow machine must never turn a second submission into a retry.
async function reviewJobs(bin,project,driver) {
  bound.step("the Studio job protocol on "+basename(project));
  const state=await mkdtemp(resolve(bin,"../job-state-"));
  const cwd=await mkdtemp(resolve(bin,"../job-source-"));
  await cp(project,cwd,{recursive:true});
  const env={...driver.env,XDG_STATE_HOME:state};
  const command=(action,body={})=>JSON.parse(execFileSync(resolve(bin,"entaxis-ui-browser"),
    ["studio",action],{env,cwd,input:JSON.stringify(body)}));
  const initial=command("inspect");
  assert.equal(initial.status,"idle");
  const {revision}=initial;
  assert.match(revision,/^[a-f0-9]{64}$/);
  assert.equal(command("run",{revision,url:"https://invalid.invalid/"}).status,"unavailable");
  assert.equal(command("replay",{revision,id:"a".repeat(32)}).status,"stale");
  const parent=resolve(state,"entaxis-ui/studio");
  const [key]=await readdir(parent),store=resolve(parent,key);
  const completed=async id=>{
    await new Promise((done,fail)=>{
      const timer=setTimeout(()=>{listener.close();fail(Error("Studio worker did not finish"))},browserJob.timeout);
      const listener=watch(store,check);
      function check() {
        try {
          if(JSON.parse(readFileSync(resolve(store,id+".json"),"utf8")).pid)return;
          done();
        } catch(e) {fail(e)}
        clearTimeout(timer);
        listener.close();
      }
      check();
    });
    const result=command("status");
    assert.equal(result.id,id);
    assert.equal(result.status,"passed",JSON.stringify(result));
    assert(result.kpis.length>0);
    return result;
  };
  const first=command("run",{revision});
  assert.equal(first.status,"queued");
  assert.equal(command("run",{revision}).id,first.id);
  const result=await completed(first.id);
  const replay=command("replay",{id:first.id,revision});
  assert.equal(replay.status,"queued");
  assert.notEqual(replay.id,first.id);
  assert.equal((await completed(replay.id)).checked,result.checked);
  const path=resolve(store,replay.id+".json");
  const row=JSON.parse(await readFile(path,"utf8"));
  row.report.status="running";
  await writeFile(path,JSON.stringify(row));
  assert.equal(command("status").status,"interrupted");
  await writeFile(resolve(cwd,"entaxis.ui.css"),"/* Revision changed. */");
  assert.equal(command("status").status,"stale");
  assert.equal(command("replay",{revision,id:replay.id}).status,"stale");
  const fresh=command("inspect");
  assert.equal(fresh.status,"idle");
  assert.equal(fresh.id,"");
  assert.notEqual(fresh.revision,revision);
  assert.doesNotMatch(JSON.stringify(result),/https?:|@|[\\/](home|Users)[\\/]/);
  console.log("Installed Studio jobs passed duplicate, replay, interruption and revision checks");
  return result;
}

async function reviewStudio(browser) {
  await review(browser, false);
  await review(browser, true);
  if (failing && starter) await checkFailure(browser);
  if (cli) {
    const generated = execFileSync(process.execPath, [
      fileURLToPath(new URL("./static-test.mjs",import.meta.url)),
      await mkdtemp(resolve(app,"../static-"))
    ], {encoding:"utf8"}).trim();
    await reviewDevelopment(browser,generated,async page=>{
      await page.locator("#ui-evolve:enabled").waitFor();
      assert.deepEqual(await page.locator("#live-page option").allTextContents(),["guide/index.html"]);
      await page.locator("#open-metrics").click();
      await page.locator("#metric-detail").filter({hasText:"Interaction checks"}).waitFor();
      assert.match(await page.innerText("#metric-detail"),/6 \/ 6/);
      await page.locator("#page-tree button").filter({hasText:"guide"}).first().click();
      await page.locator("#metric-detail summary").filter({hasText:"Interaction checks"}).click();
      await page.locator("#metric-detail button").filter({hasText:"disclosure"}).click();
      await page.locator("#metric-detail p").filter({hasText:"Derived disclosure · Passed"}).waitFor();
      await page.locator("#back-metrics").click();
      await page.locator("#ui-evolve").click();
      await searched(page,"proposed");
      assert.deepEqual(await page.locator("#ui-width option").allTextContents(),["390 × 844","960 × 640"]);
      await page.selectOption("#ui-width","960");
      assert.deepEqual((await screenshots(page)).map(s=>s[1]),[960,960]);
      assert.match(await page.locator("#ui-result").textContent(),/Total page height\s+(\d+) → (\d+) px/);
      assert.match(await page.locator("#ui-result pre").first().textContent(),/data-entaxis-page/);
      await page.locator("#ui-toggle").click();
      assert.equal(await page.locator("#ui-toggle").textContent(),"Show current");
      await page.locator("#ui-discard").click();
      await page.locator("#ui-tuning[data-state=ready]").waitFor();
      assert(await page.locator("#ui-shots").isHidden());
      assert(await page.locator("#ui-accept").isHidden());
      await assert.rejects(readFile(resolve(generated,"entaxis.ui.css")),{code:"ENOENT"});
      console.log("Generated publication and local spacing comparison passed");
    });
    await reviewDevelopment(browser,resolve(generated,"../smaller"),async page=>{
      await page.locator("#open-metrics").click();
      await page.locator("#compare-tree:enabled").click();
      await page.locator("#tree-progress").filter({hasText:/Browser review/}).waitFor();
      assert.match(await page.innerText("#tree-progress"),/^Rejected .*Browser review failed.*[1-9]\d* regressions/);
    });
    await reviewDevelopment(browser, inline, reviewInline);
    await reviewDevelopment(browser, inline, async page=>{
      await page.locator("#history-plot strong").waitFor();
      await page.locator("#stop-tree").waitFor({state:"hidden"});
      assert.equal(await page.locator("#history-base option").count(),1,"Restart duplicated the browser run");
    });
    await reviewDevelopment(browser, app, reviewReload);
    // Keep the installed command and ordinary Studio tests independent of the optional driver.
    const driver=await localDriver(resolve(app,".."),cli,release);
    await reviewStateful(browser,driver);
    const fixture=await mkdtemp(resolve(app,"../optimization-"));
    await cp("fixtures/optimization.spec",resolve(fixture,"optimization.spec"));
    await writeFile(resolve(fixture,"entaxis.ui.json"),JSON.stringify({system:"ui-optimization/Site"}));
    await reviewDevelopment(browser,fixture,reviewVerifiedSource,driver);
    await reviewJobs(driver.env.PATH,"website/hello",driver);
    for (const [source,review] of [["examples/form",reviewSearch],["website",reviewEvolution]]) {
      const copy = await mkdtemp(resolve(app,"../tuning-"));
      // Train on the original project. The website review checks the published
      // stylesheet with scripts on at the held-out viewports.
      await cp(source,copy,{recursive:true,filter:f=>!f.endsWith("/entaxis.ui.css")});
      await reviewDevelopment(browser, copy, review,driver);
    }
  }
  await writeFile(out+"/browser.json", JSON.stringify(checks,null,2)+"\n");
  assert.deepEqual(checks.errors, []);
  console.log("Runner passed save, refuse, retry, Run all, exploration, cold reload, step navigation, " +
    checks.screens.length + " layout checks and " + checks.audits.length + " accessibility scans");
}

async function stageStateful(root,{books="examples/books",observer="."}={}) {
  const write=async (name,spec,manifest)=>{
    const dir=resolve(root,name)
    await mkdir(dir,{recursive:true})
    for (const [file,body] of [[basename(spec),await readFile(spec,"utf8")],["entaxis.ui.json",manifest]]) {
      const path=resolve(dir,file)
      try { await writeFile(path,body,{flag:"wx"}) }
      catch (error) {
        if(error.code!=="EEXIST" || await readFile(path,"utf8")!==body)throw error
      }
    }
    return dir
  }
  const screen=await write("project",resolve(books,"books-app.spec"),
    await readFile(resolve(books,"entaxis.ui.json"),"utf8"))
  const served=await write("served",resolve(observer,"runner/inline/entaxis-ui-inline.spec"),
    JSON.stringify({flow:"entaxis-ui-inline/Review",journey:"run",stateful:{fixture:"shelf"}},null,2)+"\n")
  return {screen,served}
}

async function reviewStateful(browser,driver) {
  const root=await mkdtemp(resolve(out,"stateful-"));
  const projects=await stageStateful(root,driver);
  for (const [target,project] of Object.entries(projects)) {
    const screen=target==="screen";
    await reviewDevelopment(browser,project,async page=>{
      const errors=[];
      page.on("pageerror",error=>errors.push(error.message));
      const panel=page.locator("#ui-stateful"),status=panel.locator("[role=status]");
      const run=page.locator("#ui-run-stateful"),repeat=page.locator("#ui-replay-stateful");
      await run.waitFor();
      assert(await repeat.isDisabled());
      let trace;
      for (const button of [run,repeat]) {
        await button.press("Enter");
        await page.locator("#ui-stateful:is([data-state=passed],[data-state=blocked])").waitFor(browserJob);
        const text=await status.innerText();
        assert.match(text,button===repeat?/^Replay · Passed/:/^Run · Passed/);
        const summary=await panel.innerText();
        assert.doesNotMatch(summary,/\b(abc|Blue|Green|reader|Northanger|member|loaned)\b|http:\/\//);
        if(screen) {
          assert.match(summary,/1 site · 1 modeled · 1 exercised/);
          assert.match(summary,/20 states · 14 derived scenarios/);
          assert.match(summary,/88 paths per viewport · 72 keyboard paths/);
          assert.equal(await panel.locator(".state-checks").count(),4);
          assert.equal(await panel.locator(".state-checks li").count(),80);
          const routes=panel.locator(".walk-evidence");
          const sequence=await routes.evaluateAll(views=>views.map(view=>({
            viewport:view.querySelector(":scope > summary").textContent,
            walks:Array.from(view.querySelectorAll(":scope > details"),walk=>
              Array.from(walk.querySelectorAll("ol > li"),item=>item.textContent))
          })));
          assert.deepEqual(sequence.map(s=>s.viewport),["320 × 568","375 × 700","768 × 1024","1280 × 800"]
            .map(size=>size+" · 16 browser walks · 192 steps · 0 failed walks · Seed 104729"));
          for (const {walks} of sequence) {
            assert.equal(walks.length,16);
            for (const steps of walks) assert.equal(steps.length,12);
          }
          if (trace) assert.deepEqual(sequence,trace,"Replay must preserve every walk at every viewport");
          trace=sequence;
          const route=routes.first();
          await route.locator("summary").first().press("Enter");
          await route.locator(":scope > details > summary").first().press("Enter");
          assert.equal(await route.locator("li:visible").count(),12);
          if (button===run) await panel.screenshot({path:out+"/browser-walks.png"});
          assert.equal(await panel.locator(".keyboard-trace li").count(),72);
          assert.doesNotMatch(await panel.textContent(),/\b(abc|Blue|Green|reader|Northanger|member|loaned)\b|http:\/\//);
          await panel.locator(".source-link").first().click();
          assert.match(await page.locator("#component-source code").innerText(),/component Books\(\)/);
          await page.keyboard.press("Escape");
        } else {
          assert.match(summary,/3 keyboard submissions · 2 refused · 1 accepted · Fresh read matched after restart/);
          assert.match(summary,/390 × 844 · \d+ components · 0 failed/);
        }
      }
      await fit(page,[[320,568],[1280,800]],"stateful "+target,true);
      await audit(page,"Stateful "+target,"#ui-stateful");
      assert.deepEqual(errors,[]);
      console.log("Studio run + replay passed",target);
    },driver);
  }
  bound.step("the refused stateful replays");
  const {runStateful}=await import(pathToFileURL(resolve(driver.observer,"targets/web/static-review.mjs")));
  const project=projects.screen;
  await writeFile(resolve(project,"entaxis.ui.json"),"null");
  assert.equal(await runStateful({project}),undefined);
  await writeFile(resolve(project,"entaxis.ui.json"),JSON.stringify({Flow:"ui-books/Library",Journey:"change"}));
  await assert.rejects(runStateful({project,replay:"0".repeat(64)}),/Stale/);
  const candidateRoot=await mkdtemp(resolve(root,"changed-"));
  // The target has its normal size on arrival. It shrinks only when keyboard focus returns.
  await writeFile(resolve(candidateRoot,"entaxis.ui.css"),"#editNorth:focus-visible{min-height:0!important;height:20px!important;padding:0!important}");
  const proof=await runStateful({project,candidateRoot});
  assert.equal(proof.passed,false);
  assert(proof.failures.some(f=>f.component==="ActionButton" && f.reason==="undersized-target"));
  assert(proof.failures.some(f=>f.component==="ActionButton" && f.reason==="regression" && f.file==="books-app.spec"));
  assert.equal(proof.samples.length,4);
  for (const sample of proof.samples) {
    assert(sample.walks.some(w=>w.passed));
    assert(sample.walks.some(w=>!w.passed && w.failed[0]>0 && w.regressions>0));
    assert(sample.states.some(v=>!v.passed && v.visits>1));
  }
  await writeFile(resolve(project,"entaxis.ui.json"),JSON.stringify({stateful:{fixture:"shelf",origin:"https://example.test"}}));
  await assert.rejects(runStateful({project}),/Unsupported/);
  const external=resolve(root,"owner.spec");
  const source=(await readFile("fixtures/http/entaxis-ui-http-fixtures.spec","utf8"))
    .replaceAll("entaxis-ui-http-fixtures","test-library");
  const previous=process.env.ENTAXIS_UI_FIXTURE;
  try {
    const project=projects.served;
    const link=owner=>writeFile(resolve(project,"entaxis.ui.json"),JSON.stringify({
      flow:"entaxis-ui-inline/Review",journey:"run",stateful:{owner}
    }));
    await link("test-library/Desk");
    delete process.env.ENTAXIS_UI_FIXTURE;
    await assert.rejects(runStateful({project}),/trusted external/);
    await writeFile(external,source);
    await mkdir(resolve(root,"owner"));
    await writeFile(resolve(root,"owner/extra.spec"),"Unread sibling");
    process.env.ENTAXIS_UI_FIXTURE=await realpath(external);
    const review=await runStateful({project});
    assert(review.passed && review.restarted && review.coverage.verified===1,JSON.stringify(review.failures));
    const inspect=()=>JSON.parse(execFileSync(resolve(driver.env.PATH,"entaxis-ui-browser"),["studio","inspect"],{
      cwd:project,input:"{}",env:{...driver.env,XDG_STATE_HOME:root,ENTAXIS_UI_FIXTURE:process.env.ENTAXIS_UI_FIXTURE}
    })).revision;
    const revision=inspect();
    await writeFile(external,source+"\n");
    assert.notEqual(inspect(),revision);
    await assert.rejects(runStateful({project,replay:review.build}),/Stale/);
    await link("test-library/Other");
    const wrong=await runStateful({project});
    assert(!wrong.passed && !wrong.keyboard && wrong.failures[0].reason==="model");
  } finally {
    if (previous===undefined) delete process.env.ENTAXIS_UI_FIXTURE;
    else process.env.ENTAXIS_UI_FIXTURE=previous;
  }
  console.log("Verified a separate owner. Refused stale replay, a degraded control and an untrusted owner");
}

async function reviewScreen(browser) {
  bound.step("the Books screen replay");
  const receipt = resolve(out,"browser.json");
  await rm(receipt,{force:true});
  const read = async name=>JSON.parse(await readFile(resolve(out,name),"utf8"));
  const plan = await read("coverage.json");
  assert(plan.paths.length && plan.observed.length);
  const files = {};
  const assets = ["index.html","theme.css","simulation.js"];
  if ((await readdir(resolve(out,"site"))).includes("entaxis.ui.css")) assets.push("entaxis.ui.css");
  for (const name of assets) files[name] = await readFile(resolve(out,"site",name),"utf8");
  let pickerGuard;
  async function auditDialog(page,child,origin) {
    // On macOS an arrow opens the native picker without committing a choice.
    // Exercise that constraint on every runner, including rapid reversals.
    pickerGuard ??= await page.addInitScript(()=>{
      document.addEventListener("keydown",event=>{
        if (event.target instanceof HTMLSelectElement && ["ArrowUp","ArrowDown"].includes(event.key))
          event.preventDefault();
      });
    });
    await child.goto(origin+"index.html");
    await child.addScriptTag({content:axe});
    const audit = async()=>assert.deepEqual(await child.evaluate(async()=>(await axe.run()).violations.map(v=>v.id)),[]);
    await audit();
    const trigger = child.getByRole("button").first();
    await trigger.press("Enter");
    await audit();
    // An obstruction inside the active dialog must still fail the target invariant.
    assert(await page.evaluate(()=>{
      const doc=document.querySelector("iframe").contentDocument;
      const dialog=doc.querySelector("dialog:modal");
      const cover=doc.createElement("div");
      cover.style.cssText="position:fixed;inset:0;z-index:99";
      dialog.append(cover);
      const blocked=readObservation(doc).components.some(n=>n.measures.controls && n.measures.occluded);
      cover.remove();
      return blocked;
    }));
    await child.locator("dialog[open]").press("Escape");
    assert(await trigger.evaluate(el=>document.activeElement===el));
    // Earlier actions must never claim a dialog opened by a select or a native form.
    await child.setContent('<main data-preview><button id="prior">Next</button>'+
      '<select id="choice"><option>a</option><option>b</option></select>'+
      '<form id="form"><button id="send" type="submit">Show</button></form>'+
      '<dialog id="detail"><button>Inside</button></dialog></main>');
    await child.evaluate(()=>{
      const controls={prior:"ActionButton",choice:"Choice",form:"Form",send:"SubmitButton",detail:"Dialog"};
      const closed={values:{detail:"closed",choice:"a"},moves:[
        {id:"prior",value:"",to:0},{id:"choice",value:"a",to:0},
        {id:"choice",value:"b",to:1},{id:"form",value:"",to:1}
      ]};
      const open={values:{detail:"open"},moves:[{id:"detail",value:"",to:0}]};
      document.querySelector("main").dataset.preview=JSON.stringify({controls,playback:{first:0,frames:[closed,open]}});
    });
    await child.addScriptTag({url:origin+"simulation.js"});
    for (const [id,key] of [["choice","b"],["send","Enter"]]) {
      await child.locator("#prior").press("Enter");
      await child.locator("#"+id).press(key);
      assert(await child.locator("dialog").isVisible());
      await page.keyboard.press("Escape");
      await child.locator("dialog").waitFor({state:"hidden"});
      assert.equal(await child.evaluate(()=>document.activeElement.id),id);
    }
  }
  async function inspectTrials(page) {
    // Probe only tunable declarations with a matching rule in Studio's actual stylesheet.
    const trials=await page.evaluate(async ({files,tuning})=>{
      const app=await auditApp(files);
      try {
        return app.tunable.flatMap(key=>{
          const {id}=app.components.get(key);
          const choices=tuning[id] ?? [];
          if(!choices.length) return [];
          const samples=choices.map(choice=>{
            const selected=new Map([[key,choice]]);
            return app.assess(app.read(app.changes(selected)),selected).scores.get(key);
          });
          return [{id,samples}];
        });
      } finally {app.close();}
    },{files,tuning:plan.tuning});
    assert(trials.length);
    return trials;
  }
  const {results,trials}=await replayScreen(browser,files,plan,{audit:auditDialog,probe:inspectTrials});
  assert.deepEqual(checks.errors,[]);
  await writeFile(resolve(out,"trials.json"),JSON.stringify(trials)+"\n");
  await writeFile(receipt,JSON.stringify(results)+"\n");
  await stageStateful(out);
  console.log(results.map(({width,attempts,paths,views,keyboard})=>({
    width,attempts,paths,states:views.length,keyboard:keyboard.length
  })));
}

// The one bound of this review. Its longest mode, the Studio step, took 18 to 22 minutes at a load
// of 35; a stage whose review runs past 25 minutes is past its 30 minutes in any case. The bound
// ends a review that never finishes before the Studio plan's own step limit, naming its step.
const browser = await chromium.launch({ignoreDefaultArgs:["--hide-scrollbars"]});
const bound = jobBound(browser,25,"The Studio review");
try {
  if (site === "--screen") {
    await reviewScreen(browser);
  } else if (site === "--stateful") {
    const driver=await localDriver(out,inputs[0],process.env.ENTAXIS_HOME);
    await reviewStateful(browser,driver);
    const {screen,served}=await stageStateful(await mkdtemp(resolve(out,"jobs-")),driver);
    const books=await reviewJobs(driver.env.PATH,screen,driver);
    assert.equal(books.checked,4*72);
    const values=Object.fromEntries(books.kpis.map(k=>[k.name,k.value]));
    assert.equal(values["Browser walks"],4*16);
    assert.equal(values["Walk steps"],4*16*12);
    assert.equal(values["Blocked walks"],0);
    assert(Number.isInteger(values["Maximum walk reach"]));
    assert(!JSON.stringify(books).includes("walkTrace"));
    const shelf=await reviewJobs(driver.env.PATH,served,driver);
    assert.equal(shelf.kpis.find(k=>k.name==="Accepted writes").value,1);
    assert.equal(shelf.kpis.find(k=>k.name==="Refusal checks").value,2);
    assert.deepEqual(checks.errors,[]);
  } else if (site === "--install") {
    const home = await mkdtemp(resolve(out,"consumer-"));
    try { await reviewInstallation(browser,home,...inputs); }
    finally { await rm(home,{recursive:true}); }
  } else {
    await reviewStudio(browser);
  }
} catch (error) {
  bound.fail(error);
} finally {
  bound.end();
  await browser.close();
}
