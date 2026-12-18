// Compare the previous layout and the accepted stylesheet on the same live
// DOM. Six sizes are withheld from search, including both sides of the menu.
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { resolve } from "node:path";
import { measureLayout } from "../targets/web/web-driver.mjs";
import { optimizeLayout, spacingGaps } from "../runner/plan.mjs";

const primary = {
  "index.html":"#learn", "guide.html":"#visit-kit", "reference.html":"#components-link",
  "components.html":"label[for=night]", "playground.html":"#run", "climb.html":"#start", "source.html":"#back"
};
const fitted = [[390,844],[768,1024],[1280,800]];
const heldOut = [[320,568],[568,320],[704,900],[705,900],[1024,768],[1440,900]];

// Keep the docs and the proposal fixed while testing Studio's own layout.
// The same reduction has to win in every view before it can ship.
export async function compareStudio(page,home,out) {
  const element=page.locator("#runner"), property="--studio-trim";
  const viewport=page.viewportSize();
  const gaps=spacingGaps(home), withheld=[[375,844],...heldOut], results=[];
  const chosen=await element.evaluate((node,p)=>getComputedStyle(node).getPropertyValue(p).trim(),property);
  const index=gaps.findIndex(g=>g+"px"===chosen);
  assert(index>=0,"Studio spacing is outside the search");
  await assert.rejects(measureLayout({page,element,property:"--undeclared"},fitted,gaps),/Undeclared/);
  for (const view of ["preview","library","metrics","proposal"]) {
    if (view==="library") await page.click("#open-library");
    if (view==="metrics") {
      await page.click("#open-metrics");
      await page.locator("#history-plot strong").waitFor();
    }
    if (view==="proposal") {
      await page.click("#ui-evolve");
      // The search ends proposed, failed or unchanged; Studio's own bound for it ends it as
      // failed. Wait for its end, then require a proposal, so a failed search fails with its status.
      await page.locator("#ui-tuning:is([data-state=proposed],[data-state=failed],[data-state=unchanged])").waitFor();
      assert.equal(await page.locator("#ui-tuning").getAttribute("data-state"),"proposed",
        await page.innerText("#ui-search-status"));
    }
    const original=await element.getAttribute("style");
    const rows=await measureLayout({page,element,property},[...fitted,...withheld],gaps);
    assert.equal(await element.getAttribute("style"),original);
    assert.deepEqual(page.viewportSize(),viewport);
    const dir=resolve(out,"studio",view);
    const fit=optimizeLayout(rows.slice(0,fitted.length),resolve(dir,"fit"),{home});
    assert.equal(fit.grid,gaps[index],view+" grid");
    assert.equal(fit.climb.best,fit.grid,view+" climb");
    const test=optimizeLayout(rows.slice(fitted.length),resolve(dir,"held"),{home,held:fit.grid});
    assert(test.passed && test.measured[index].scroll<test.measured[0].scroll,view+" held-out screens");
    const scroll=samples=>({before:samples[0].scroll,after:samples[index].scroll});
    results.push({view,chosen,climb:fit.climb.path,fit:scroll(fit.measured),held:scroll(test.measured)});

    // Both results panes have intentional vertical scrolling. Keyboard users
    // must still be able to reach and see the last control in each pane.
    const list={library:"#library-list",metrics:"#page-tree"}[view];
    if (list) for (const [width,height] of [[375,844],[1280,800]]) {
      await page.setViewportSize({width,height});
      const buttons=page.locator(list+" button");
      await buttons.nth(-2).focus();
      await page.keyboard.press("Tab");
      assert(await buttons.last().evaluate(n=>{
        const box=n.getBoundingClientRect(), pane=n.parentElement.getBoundingClientRect();
        return document.activeElement===n && box.bottom<=Math.min(pane.bottom,innerHeight)+1 &&
          box.top>=Math.max(pane.top,0)-1;
      }),view+" keyboard reach at "+width);
    }
    // The top-level tree ends at the frame. Check the real preview action
    // against both viewports at the shipping setting, before any scrolling.
    if (view==="preview") {
      for (const [width,height] of [...fitted,...withheld]) {
        await page.setViewportSize({width,height});
        await page.evaluate(async()=>{
          scrollTo({top:0,behavior:"instant"});
          await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
        });
        const frame=await page.locator("#application iframe").boundingBox();
        const link=await page.frameLocator("#application iframe").locator("#learn").boundingBox();
        const shortfall=Math.ceil(link.y+link.height-Math.min(height,frame.y+frame.height));
        if (height>=768) assert(shortfall<=1,width+" requires "+shortfall+" px scrolling to Get started");
      }
      await page.setViewportSize(viewport);
    }
  }
  return results;
}

function pair({selector,previous}) {
  const sheet=document.querySelector('link[href="entaxis.ui.css"]').sheet;
  function read() {
    const root=document.documentElement;
    const rect=document.querySelector(selector).getBoundingClientRect();
    if (!rect.width || !rect.height) throw Error(selector+" has no box");
    const controls=[];
    for(const [i,n] of document.querySelectorAll("a[href],button,label[for],input,textarea,select,summary").entries()){
      if (n.id==="skip" || n.closest("[hidden],[aria-hidden=true]") ||
          !n.checkVisibility({opacityProperty:true,visibilityProperty:true})) continue;
      const r=n.getBoundingClientRect();
      if (Math.min(r.width,r.height)<=1) continue;
      controls.push({id:n.id || n.localName+i, width:Math.round(r.width), height:Math.round(r.height),
        scroll:Math.max(0,Math.ceil(r.bottom-innerHeight)), offscreen:r.bottom>innerHeight+.5 || r.top<-.5});
    }
    return {controls,terms:{
      overflow:root.scrollWidth-root.clientWidth, scroll:root.scrollHeight-root.clientHeight,
      offscreen:controls.filter(c=>c.offscreen).length, reach:Math.max(0,Math.ceil(rect.bottom-innerHeight))
    }};
  }
  window.scrollTo({top:0,behavior:"instant"});
  const prior=document.createElement("style");
  prior.textContent=previous;
  try {
    sheet.disabled=true;
    const before=read();
    sheet.ownerNode.after(prior);
    const released=read();
    prior.remove();
    sheet.disabled=false;
    const after=read();
    return {before,released,after};
  } finally {prior.remove();sheet.disabled=false;}
}

export async function compareLayouts(browser,html,url) {
  const results=[];
  // Evolve appends a marked block on acceptance. Compare the latest edit
  // against the preceding blocks as well as against the unmodified layout.
  const sheet=await readFile(new URL(url("entaxis.ui.css")),"utf8");
  const boundary=sheet.lastIndexOf("/* Entaxis UI · measured spacing */");
  assert(boundary>0,"No saved spacing change");
  const previous=sheet.slice(0,boundary);
  assert.deepEqual([...html].sort(),Object.keys(primary).sort());
  for(const mode of ["light","dark"]) {
    const page=await browser.newPage({offline:true,colorScheme:mode,reducedMotion:"reduce"});
    // Each wait ends on the page's own state; the caller's one bound ends a run that never does.
    page.setDefaultTimeout(0);
    try {
      for (const file of html) {
        await page.goto(url(file));
        if (file==="playground.html") await page.locator("#studio[data-state=ready]").waitFor();
        if (file==="climb.html") await page.locator("#search[data-state=ready]").waitFor();
        await page.evaluate(()=>document.fonts.ready);
        for (const size of [...fitted,...heldOut]) {
          const [width,height]=size, label=[file,mode,width,height].join(" ");
          await page.setViewportSize({width,height});
          await page.evaluate(()=>new Promise(requestAnimationFrame));
          const {before,released,after}=await page.evaluate(pair,{selector:primary[file],previous});
          assert.equal(after.terms.overflow,0,label);
          for (const baseline of [before,released]) {
            assert.deepEqual(after.controls.map(c=>c.id),baseline.controls.map(c=>c.id),label);
            for (const [i,c] of after.controls.entries()) {
              const old=baseline.controls[i];
              assert(c.width>=old.width && c.height>=old.height && c.scroll<=old.scroll,label+" "+c.id);
            }
            for (const [metric,value] of Object.entries(after.terms))
              assert(value<=baseline.terms[metric],label+" "+metric);
          }
          results.push({file,mode,width,height,heldOut:heldOut.includes(size),primary:primary[file],
            controls:after.controls.length,before:before.terms,released:released.terms,after:after.terms});
        }
      }
    } finally {await page.close();}
  }
  assert.equal(results.length,html.length*2*(fitted.length+heldOut.length));
  assert(results.some(x=>x.heldOut && x.after.scroll<x.released.scroll),"no gain on withheld screens");
  return results;
}
