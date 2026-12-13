// Offline developer runner built from examples/form. Only the Run actions need the project.
import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { once } from "node:events";
import { createRequire } from "node:module";
import { cp, mkdir, mkdtemp, readFile, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const axe = await readFile(require.resolve("axe-core/axe.min.js"), "utf8");
const [site, out, failing, starter, cli, release, app] = process.argv.slice(2);
await mkdir(out, { recursive:true });
const url = pathToFileURL(resolve(site,"index.html")).href;
const checks = { screens:[], runs:[], audits:[], errors:[] };
const controls = "#run, #run-all, #cases button, #steps button, #previous, #next, #ui-tuning button";
const mobile = [[257,568], [320,568], [844,390], [390,844]];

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

async function audit(page, name) {
  await page.addScriptTag({content:axe});
  // Axe otherwise attempts a second stylesheet load using XHR, forbidden on file URLs.
  // Keep the real document, computed styles and the application's network guard intact.
  const violations = await page.evaluate(async () => (await axe.run(document, {
    preload:false,
    runOnly:{type:"tag", values:["wcag2a","wcag2aa","wcag21a","wcag21aa"]},
  })).violations.map(v => [v.id, v.nodes.slice(0,3).map(n => n.target)]));
  if (violations.length) checks.errors.push({name,violations});
  checks.audits.push(name);
}

async function review(browser, touch) {
  // A new context gives the touch run an empty cache and a separate worker.
  const page = await browser.newPage({
    offline:true, hasTouch:touch, isMobile:touch, viewport:touch ? {width:390,height:844} : {width:1440,height:920},
  });
  page.setDefaultTimeout(15000);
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
  const page = await browser.newPage({offline:true,viewport:{width:320,height:640}});
  page.setDefaultTimeout(12000);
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

async function reviewDevelopment(browser, cwd, review) {
  const page = await browser.newPage({viewport:{width:1280,height:850}});
  const dev = spawn(resolve(cli), ["dev","--ui","--no-open"], {
    cwd, env:{...process.env,ENTAXIS_HOME:release}, stdio:["ignore","pipe","pipe"]
  });
  const closed = once(dev,"exit");
  let diagnostic = "";
  dev.stderr.on("data",chunk=>{diagnostic = (diagnostic+chunk).slice(-600);});
  page.setDefaultTimeout(15000);
  try {
    const [chunk] = await Promise.race([once(dev.stdout,"data"),closed.then(()=>{throw Error(diagnostic);})]);
    const url = chunk.toString().trim();
    assert.match(url,/^http:\/\/127\.0\.0\.1:\d+\/site\/index\.html$/);
    await page.goto(url);
    await review(page, cwd);
  } finally {
    dev.kill("SIGTERM");
    await closed;
    await page.close();
  }
}

async function reviewReload(page, cwd) {
  const file = resolve(cwd,"index.spec"), source = await readFile(file,"utf8");
  const heading=page.frameLocator("#application iframe").locator("h1");
  await heading.filter({hasText:"Hello, world."}).waitFor();
  await page.selectOption("#size","390");
  await fit(page, mobile, "live");
  await writeFile(file, source.replace("world","Rae"));
  await heading.filter({hasText:"Hello, Rae."}).waitFor();
  await page.locator("#run").click();
  await page.locator("#runner[data-state=done]").waitFor();
  assert.match(await page.locator("#state code").textContent(),/Hello, Rae/);
  await writeFile(file,"package app; broken declaration");
  await page.locator("#build-error").waitFor();
  assert.equal(await heading.textContent(),"Hello, Rae.");
  await writeFile(file, source);
  await heading.filter({hasText:"Hello, world."}).waitFor();
  assert.equal(await page.locator("#build-error").isVisible(),false);
  assert.equal(await page.locator("#steps button").count(),0);
  checks.hotReload = true;
  console.log("Live edit, refreshed scenario, diagnostic, last working page and recovery passed");
}

async function reviewSearch(page, cwd) {
  const file = resolve(cwd,"entaxis-ui-form-site.spec");
  const source = await readFile(file,"utf8");
  const gap = "layout_gap: Int = 16";
  const winner = source.replace(gap,"layout_gap: Int = 12")
    .replace("control_height: Int = 52","control_height: Int = 44");
  const kpi = value => page.locator("#ui-kpis").filter({hasText:String(value)}).waitFor();
  const styles = () => page.frameLocator("#application iframe").locator("#editor").evaluate(form =>
    [getComputedStyle(form).rowGap, getComputedStyle(form.querySelector("#handle")).minBlockSize]);
  const search = async () => {
    await page.locator("#ui-search").click();
    await page.locator("#ui-tuning[data-state=proposed]").waitFor();
    assert.match(await page.locator("#ui-result").innerText(),/148/);
    assert.equal(await readFile(file,"utf8"),source);
  };
  await kpi(184);
  assert.deepEqual(await styles(),["16px","52px"]);
  await search();
  await fit(page, mobile, "proposal", true);
  await fit(page, [[1280,850]], "proposal");
  const images=()=>page.locator("#ui-shots img").evaluateAll(async nodes=>Promise.all(nodes.map(async img=>{
    await img.decode();
    return [img.currentSrc.startsWith("data:image/png"),img.naturalWidth,img.naturalHeight];
  })));
  assert.equal(await page.inputValue("#ui-target"),"editor");
  const [before,after]=await images();
  assert(before[0] && after[0] && before[2]>after[2]);
  await page.selectOption("#size","390");
  assert.equal(before[1],await page.frameLocator("#application iframe").locator("#editor").evaluate(el=>el.offsetWidth));
  await page.locator("#ui-tuning").screenshot({path:out+"/proposal.png"});
  await page.selectOption("#ui-target","submit");
  const [button,next]=await images();
  assert(button[1]<before[1] && next[2]<button[2]);
  await page.selectOption("#ui-target",{label:"Full page"});
  for (const width of ["390","768","1280"]) {
    await page.selectOption("#ui-width",width);
    assert.deepEqual((await images()).map(v=>v[1]),[+width,+width]);
  }
  await page.locator("#ui-toggle").click();
  await page.locator('#application iframe[sandbox=""]').waitFor();
  assert.deepEqual(await styles(),["12px","44px"]);
  await page.locator("#ui-toggle").click();
  await page.locator('#application iframe[sandbox="allow-scripts"]').waitFor();
  assert.deepEqual(await styles(),["16px","52px"]);
  await page.locator("#ui-accept").click();
  await kpi(148);
  assert.equal(await readFile(file,"utf8"),winner);
  assert.deepEqual(await styles(),["12px","44px"]);
  await page.locator("#ui-search").click();
  await page.locator("#ui-tuning[data-state=unchanged]").waitFor();
  assert.equal(await page.locator("#ui-accept:visible").count(),0);
  await page.locator("#ui-undo").click();
  await kpi(184);
  assert.equal(await readFile(file,"utf8"),source);
  assert.deepEqual(await styles(),["16px","52px"]);
  await search();
  const edited = source.replace(gap,"layout_gap: Int = 15");
  await writeFile(file,edited);
  await kpi(179);
  assert.equal(await page.locator("#ui-accept:visible:enabled").count(),0);
  assert.equal(await readFile(file,"utf8"),edited);
  checks.tuning = {before:184,accepted:148,undone:184,external:179};
  console.log("Search, accept, undo and stale proposal invalidation passed");
}

const browser = await chromium.launch({ignoreDefaultArgs:["--hide-scrollbars"]});
try {
  await review(browser, false);
  await review(browser, true);
  if (failing && starter) await checkFailure(browser);
  if (cli) {
    await reviewDevelopment(browser, app, reviewReload);
    const copy = await mkdtemp(resolve(app,"../tuning-"));
    await cp("examples/form",copy,{recursive:true});
    await reviewDevelopment(browser, copy, reviewSearch);
  }
  await writeFile(out+"/browser.json", JSON.stringify(checks,null,2)+"\n");
  assert.deepEqual(checks.errors, []);
  console.log("Runner passed save, refuse, retry, Run all, exploration, cold reload, step navigation, " +
    checks.screens.length + " layout checks and " + checks.audits.length + " accessibility scans");
} finally {
  await browser.close();
}
