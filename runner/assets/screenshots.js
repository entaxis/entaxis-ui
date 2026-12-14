// Capture the same script-free DOM that supplied the geometry. Both sides
// use the browser's rasterizer at the same CSS viewport and fit tall pages into the canvas limit.
globalThis.captureProjection = async function captureProjection(pages,name,sizes=projectionSizes) {
  const mount=document.createElement("div");
  mount.style.cssText="position:fixed;inset:0 auto auto 0;visibility:hidden;pointer-events:none";
  document.body.append(mount);
  try {
    const frame=await renderProjection(mount,pages,name,null);
    frame.style.cssText="border:0;box-sizing:content-box;max-width:none";
    frame.scrolling="no";

    const doc=frame.contentDocument, samples=[];
    await doc.fonts.ready;
    const html=new XMLSerializer().serializeToString(doc.documentElement);
    for (const [width,viewport] of sizes) {
      sizeProjection(frame,width,viewport);
      await new Promise(requestAnimationFrame);
      const height=Math.ceil(doc.body.getBoundingClientRect().height);
      if (!height) throw Error("Cannot capture an empty page.");
      const targets=new Map([["",{x:0,y:0,width,height}]]);
      for (const el of doc.body.querySelectorAll("[id],[data-eui-id]")) {
        const site=projectionSite(el);
        const rect=el.getBoundingClientRect();
        if (site && rect.width && rect.height && rect.bottom>0 && el.checkVisibility({opacityProperty:true,visibilityProperty:true}))
          targets.set(site.id,{x:rect.x,y:rect.y,width:rect.width,height:rect.height,label:site.label});
      }
      const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+width+'" height="'+height+'">'+
        '<foreignObject width="100%" height="'+viewport+'" overflow="visible">'+html+'</foreignObject></svg>';
      const image=new Image();
      image.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(svg);
      await image.decode();
      samples.push({width,viewport,height,targets,image});
    }
    return samples;
  } finally { mount.remove(); }
};

globalThis.compareShots = function compareShots(before,after,initial,atWidth,readings,rules) {
  const get=id=>document.getElementById("ui-"+id);
  const target=get("target"), width=get("width");
  if (!before.length || before.length!==after.length || before.length!==readings.length ||
    readings.some(({w,h},i)=>[before[i],after[i]].some(s=>s.width!==w || s.viewport!==h)))
    throw Error("The screenshots do not match the measured viewports.");
  const choices=readings.map(({w,h})=>new Option(w+" × "+h,
    readings.filter(r=>r.w===w).length===1 ? String(w) : w+"x"+h));
  width.replaceChildren(...choices);
  function paint(sample,side) {
    const rect=sample.targets.get(target.value), canvas=document.createElement("canvas");
    // Round origin and size separately. A half-pixel inset must not widen a control.
    const x=Math.round(rect.x), y=Math.round(rect.y);
    const scale=Math.min(1,16000/Math.max(rect.width,rect.height));
    canvas.width=Math.max(1,Math.round(rect.width*scale));
    canvas.height=Math.max(1,Math.round(rect.height*scale));
    const ctx=canvas.getContext("2d");
    ctx.scale(scale,scale);
    ctx.drawImage(sample.image,-x,-y);
    const link=document.createElement("a"), img=new Image();
    const id=target.value || "page";
    link.download=id+"-"+side+"-"+width.value+".png";
    img.src=link.href=canvas.toDataURL();
    img.alt=side+" screenshot of "+id;
    link.textContent=side+" · "+canvas.width+" × "+canvas.height+(scale<1 ? " · Scaled PNG" : " · PNG");
    link.append(img);
    get(side.toLowerCase()).replaceChildren(link);
  }
  target.onchange=()=>{
    const i=width.selectedIndex;
    const pair=readings[i].pairs.get(target.value);
    paint(before[i],"Current");
    paint(after[i],"Proposed");
    const cells=[
      ["height","Height","px"],["scroll","Scroll","px"],["subtree_reach","Max reach","px"],
      ["subtree_controls","Controls"],["subtree_small","Small targets"],["violations","Rule violations"]
    ];
    for (const rule of rules) {
      if (Object.hasOwn(pair.current,rule.name) && !cells.some(([key])=>key===rule.name))
        cells.push([rule.name,rule.name]);
    }
    const grid=document.createElement("dl");
    for (const [key,label,unit] of cells) {
      const a=pair.current[key], b=pair.proposed[key];
      if (!Number.isSafeInteger(a) || !Number.isSafeInteger(b)) continue;
      const box=document.createElement("div"),name=document.createElement("dt"),value=document.createElement("dd");
      name.textContent=label;
      value.textContent=a+" → "+b+(unit?" "+unit:"");
      if (a!==b) {
        const delta=document.createElement("small");
        delta.textContent=(a>b?"−":"+")+Math.abs(b-a);
        value.append(delta);
        box.dataset.changed="true";
      }
      box.append(name,value);
      grid.append(box);
    }
    get("deltas").replaceChildren(grid);
  };
  width.onchange=()=>{
    const index=width.selectedIndex, old=initial ?? target.value;
    initial=null;
    const keys=[...before[index].targets.keys()].filter(k=>after[index].targets.has(k) && readings[index].pairs.has(k));
    target.replaceChildren(...keys.map(k=>new Option(k ? before[index].targets.get(k).label : "Full page",k)));
    if (keys.includes(old)) target.value=old;
    target.onchange();
  };
  const selected=Number(document.getElementById("size").value);
  width.selectedIndex=Math.max(0,readings.findIndex(r=>atWidth ?
    r.w===atWidth.w && r.h===atWidth.h : r.w===selected));
  width.onchange();
  get("shots").hidden=false;
};
