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
assert.deepEqual(html, ["components.html", "guide.html", "index.html", "source.html"]);
const url = file => pathToFileURL(resolve(site, file)).href;
const source = await readFile("website/entaxis-ui-samples.spec", "utf8");
const checks = { pages: [], screens: [], views: [], errors: [] };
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
    assert.equal(await page.locator("script").count(), 0);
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
    for (const width of [320, 390, 768, 928, 1024, 1153, 1440]) {
      await page.setViewportSize({ width, height: 920 });
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      assert.equal(overflow, 0, file + " at " + width + "px overflowed by " + overflow);
      if (width === 390 || width === 1440)
        await page.screenshot({path: out + "/" + file + "-" + width + ".png", fullPage:true});
      checks.screens.push([file, width]);
    }
  }
  await page.goto(url("index.html"));
  await page.locator("#try").click();
  assert.equal(new URL(page.url()).hash, "#examples");
  const samples = [["collection", "Lessons", "Reading list"], ["condition", "Progress", "Ready to publish"], ["greeting", "Welcome", "Hello, world."]];
  for (const [tab, name, title] of samples) {
    await page.locator("label[for=" + tab + "]").click();
    assert(await page.locator("#" + tab).isChecked());
    const code = await page.locator(".editor .sample:visible pre").textContent();
    assert(code.startsWith("component " + name + "(") && source.includes(code), code);
    for (const [mode, selector] of [["tree", ".tree"], ["html-code", ".markup"], ["preview", ".render"]]) {
      await page.locator("label[for=" + mode + "]").click();
      const shown = page.locator(".result .sample:visible " + selector + ":visible");
      assert.equal(await shown.count(), 1);
      const content = await shown.textContent();
      assert(content.includes(title), mode + " " + content);
      if (mode === "tree") assert.equal(JSON.parse(content).kind, "Column");
      if (mode === "html-code") assert(content.includes("<div"));
      checks.views.push([name,mode]);
    }
  }
  await page.locator("#start").click();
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
  await page.locator("#visit-kit").click();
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
  await page.locator("#begin").click();
  assert.equal(page.url(), url("guide.html"));
  await page.locator("#next").click();
  assert.equal(page.url(), url("source.html"));
  const shown = await page.locator(".source-listing code").textContent();
  assert.equal(shown.trim(), (await readFile("website/entaxis-ui-landing.spec","utf8")).trim());
  assert(await page.locator(".source-listing .tag").count());
  await page.locator("#back").click();
  await page.locator("#greeting").focus();
  await page.keyboard.press("ArrowRight");
  assert(await page.locator("#collection").isChecked());
  await page.locator("#preview").focus();
  await page.keyboard.press("ArrowRight");
  assert(await page.locator("#tree").isChecked());
  assert.deepEqual(checks.errors, []);
  const audit = await browser.newPage({ reducedMotion:"reduce" });
  for (const file of html) {
    for (const theme of ["light", "dark"]) {
      await audit.emulateMedia({ colorScheme:theme });
      await audit.setViewportSize({width:theme === "light"?1280:375,height:900});
      await audit.goto(url(file));
      await audit.evaluate(() => document.fonts.ready);
      await audit.addScriptTag({content:axe});
      const violations = await audit.evaluate(async () => (await axe.run(document, { runOnly: {type:"tag",values:["wcag2a","wcag2aa","wcag21a","wcag21aa"]} })).violations.map(v=>[v.id,v.nodes.slice(0,3).map(n=>n.target)]));
      if (violations.length) checks.errors.push({file,theme,violations});
      if (theme === "dark") await audit.screenshot({path:out+"/"+file+"-dark.png",fullPage:true});
    }
  }
  await writeFile(out + "/browser.json", JSON.stringify(checks, null, 2));
  assert.deepEqual(checks.errors, []);
  console.log(checks.pages.length + " static pages, " + checks.screens.length + " page and width combinations, " + checks.views.length + " playground views, 8 kit demos, keyboard and 8 accessibility scans passed");
} finally {
  await browser.close();
}
