// Compare the previous layout and the accepted stylesheet on the same live
// DOM. Six sizes are withheld from search, including both sides of the menu.
import assert from "node:assert/strict";

const primary = {
  "index.html":"#learn", "guide.html":"#visit-kit", "reference.html":"#components-link",
  "components.html":"label[for=night]", "playground.html":"#run", "climb.html":"#start", "source.html":"#back"
};
const fitted = [[390,844],[768,1024],[1280,800]];
const heldOut = [[320,568],[568,320],[704,900],[705,900],[1024,768],[1440,900]];

function pair(selector) {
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
  try {
    sheet.disabled=true;
    const before=read();
    sheet.disabled=false;
    const after=read();
    return {before,after};
  } finally {sheet.disabled=false;}
}

export async function compareLayouts(browser,html,url) {
  const results=[];
  assert.deepEqual([...html].sort(),Object.keys(primary).sort());
  for(const mode of ["light","dark"]) {
    const page=await browser.newPage({offline:true,colorScheme:mode,reducedMotion:"reduce"});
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
          const {before,after}=await page.evaluate(pair,primary[file]);
          assert.equal(after.terms.overflow,0,label);
          assert.deepEqual(after.controls.map(c=>c.id),before.controls.map(c=>c.id),label);
          for (const [i,c] of after.controls.entries()) {
            const old=before.controls[i];
            assert(c.width>=old.width && c.height>=old.height && c.scroll<=old.scroll,label+" "+c.id);
          }
          for (const [metric,value] of Object.entries(after.terms))
            assert(value<=before.terms[metric],label+" "+metric);
          results.push({file,mode,width,height,heldOut:heldOut.includes(size),primary:primary[file],
            controls:after.controls.length,before:before.terms,after:after.terms});
        }
      }
    } finally {await page.close();}
  }
  assert.equal(results.length,html.length*2*(fitted.length+heldOut.length));
  assert(results.some(x=>x.heldOut && x.after.scroll<x.before.scroll),"no gain on withheld screens");
  return results;
}
