import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { mkdir, readFile, readdir, writeFile } from "node:fs/promises";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";

const require = createRequire(import.meta.url);
const { chromium } = require("playwright");
const axe = await readFile(require.resolve("axe-core/axe.min.js"), "utf8");
const [site, out] = process.argv.slice(2);
await mkdir(out, { recursive: true });
const html = (await readdir(site)).filter(file => file.endsWith(".html")).sort();
assert.deepEqual(html, ["components.html", "guide.html", "index.html", "playground.html", "reference.html", "source.html"]);
const url = file => pathToFileURL(resolve(site, file)).href;
const checks = { pages: [], screens: [], touch: [], views: [], errors: [] };
const browser = await chromium.launch();
try {
  const page = await browser.newPage({ javaScriptEnabled: false });
  page.setDefaultTimeout(4500);
  page.on("pageerror", e => checks.errors.push(e.message));
  page.on("requestfailed", r => checks.errors.push(r.url()));
  page.on("request", r => {
    if (!r.url().startsWith("file:") && !r.url().startsWith("data:")) checks.errors.push(r.url());
  });
  for (const file of html) {
    await page.goto(url(file));
    assert.deepEqual(await page.locator("script").evaluateAll(nodes=>nodes.map(e=>e.getAttribute("src"))),
      file === "playground.html" ? ["playground-runtime.js","playground.js"] : []);
    assert.deepEqual(await page.locator("#menu a").allTextContents(), ["Get started", "Reference", "Playground"]);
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
      assert(href.startsWith("#") ? ids.includes(href.slice(1)) : html.includes(href), file + " " + href);
    }
    await page.evaluate(() => document.fonts.ready);
    assert(await page.evaluate(() => [...document.images].every(i => i.complete && i.naturalWidth)));
    checks.pages.push(file);
    for (const width of [320, 360, 390, 430, 568, 768, 844, 928, 1024, 1153, 1440]) {
      await page.setViewportSize({ width, height: 920 });
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      assert.equal(overflow, 0, file + " at " + width + "px overflowed by " + overflow);
      if (width === 320 || width === 390) {
        const small = await page.evaluate(() => [...document.querySelectorAll('a:not(.skip), .kit-tools label')]
          .filter(a=>a.offsetHeight < 44).map(a=>a.id||a.textContent));
        assert.deepEqual(small,[], file + " has small tap targets");
        await page.evaluate(()=>document.documentElement.style.fontSize="200%");
        assert(await page.evaluate(()=>document.documentElement.scrollWidth <= innerWidth), file + " enlarged");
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
  await page.locator("#components-link").click();
  assert.equal(page.url(), url("components.html"));
  const gallery = await readFile("website/entaxis-ui-gallery.spec", "utf8");
  const demos = page.locator(".kit-entry");
  assert.equal(await demos.count(), 8);
  for (const demo of await demos.all()) {
    const call = await demo.locator(".kit-pair > .code-panel code").textContent();
    assert(gallery.includes(call), call);
    assert.doesNotMatch(call, /\s(source|text)=/);
    if (call.startsWith("<Code ")) {
      assert.equal(call, '<Code id="command" filename="Terminal" language="Shell">entaxis-ui test hello</Code>');
    }
    assert(call.startsWith("<" + await demo.locator(":scope > h2").textContent() + " "), call);
    assert(await demo.locator(".specimen").isVisible());
  }
  const shade = () => page.locator(".specimen").first().evaluate(n => getComputedStyle(n).backgroundColor);
  const light = await shade();
  await page.locator("label[for=night]").click();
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
  const touch = await browser.newPage({ viewport:{width:390,height:844}, hasTouch:true, isMobile:true, offline:true });
  touch.setDefaultTimeout(7500);
  touch.on("pageerror", e => checks.errors.push(e.message));
  touch.on("request", r => { if (/^https?:/.test(r.url())) checks.errors.push(r.url()); });
  const tap = selector => touch.locator(selector).tap();
  async function follow(selector) {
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
  await follow("#brand");
  assert.equal(touch.url(), url("index.html"));
  await follow("#try");
  await built();
  assert.equal(touch.url(), url("playground.html"));
  const editor = touch.locator("#editor");
  const initial = await editor.inputValue();
  const heading = () => touch.frameLocator("#frame").locator("h1").textContent();
  const result = () => touch.locator("#markup").textContent();
  assert.equal(initial, await readFile("website/hello/index.spec","utf8"));
  assert.equal(await result(), await readFile(resolve(out,"../starter/index.html"),"utf8"));
  assert.deepEqual(JSON.parse(await touch.locator("#json").textContent()),
    JSON.parse(await readFile(resolve(out,"../starter.json"),"utf8")));
  assert.equal(await touch.locator("#frame").getAttribute("sandbox"), "");
  await touch.locator("#tokens .keyword").first().waitFor();
  for (const [width,height] of [[320,568],[568,320],[390,844],[844,390],[768,1024],[1024,768]]) {
    await touch.setViewportSize({width,height});
    await touch.locator("#editor").scrollIntoViewIfNeeded();
    assert.deepEqual(await touch.evaluate(() => [
      innerWidth, document.documentElement.scrollWidth,
      document.querySelectorAll(".lab-controls button, .lab-controls select, .lab-tabs label").length,
      [...document.querySelectorAll(".lab-controls button, .lab-controls select, .lab-tabs label")].every(el=>el.offsetHeight>=44)
    ]), [width,width,9,true], "Editor controls at " + width);
    assert(await touch.frameLocator("#frame").locator("body").evaluate(b => b.scrollWidth <= b.ownerDocument.documentElement.clientWidth));
    checks.touch.push([width,height]);
  }
  await touch.setViewportSize({width:390,height:844});
  for (const [name,text] of [["hello","Hello, world."], ["reading","Reading list"], ["command","Test your page"]]) {
    await touch.selectOption("#project",name);
    await built();
    for (const [mode,selector] of [["tree","#json"],["html-code","#markup"],["preview","#frame"]]) {
      await tap("label[for="+mode+"]");
      assert(await touch.locator(selector).isVisible());
      if (mode === "preview") assert.equal(await heading(),text);
      else assert((await touch.locator(selector).textContent()).includes(text));
      checks.views.push([name,mode]);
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
  assert.deepEqual(checks.errors, []);
  const audit = await browser.newPage({ reducedMotion:"reduce" });
  for (const file of html) {
    for (const theme of ["light", "dark"]) {
      await audit.emulateMedia({ colorScheme:theme });
      await audit.setViewportSize({width:theme === "light"?1280:375,height:900});
      await audit.goto(url(file));
      await audit.evaluate(() => document.fonts.ready);
      if (file === "playground.html") await audit.locator("#studio[data-state=ready]").waitFor();
      await audit.addScriptTag({content:axe});
      const violations = await audit.evaluate(async () => (await axe.run(document, { runOnly: {type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa"]} })).violations.map(v=>[v.id,v.nodes.slice(0,3).map(n=>n.target)]));
      if (violations.length) checks.errors.push({file,theme,violations});
      if (theme === "dark") await audit.screenshot({path:out+"/"+file+"-dark.png",fullPage:true});
    }
  }
  await writeFile(out + "/browser.json", JSON.stringify(checks, null, 2));
  assert.deepEqual(checks.errors, []);
  console.log(checks.pages.length + " pages, " + checks.screens.length + " page and width combinations, " + checks.views.length + " playground views, 8 kit demos, touch, keyboard and 12 accessibility scans passed");
} finally {
  await browser.close();
}
