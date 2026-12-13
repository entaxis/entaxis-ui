// Capture the same script-free DOM that supplied the geometry. Both sides
// use the browser's rasterizer at the same CSS viewport and fit tall pages into the canvas limit.
globalThis.captureProjection = async function captureProjection(pages,name) {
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
    for (const [width,viewport] of [[390,844],[768,1024],[1280,800]]) {
      frame.height=String(viewport);
      frame.width=String(width);
      await new Promise(requestAnimationFrame);
      if (doc.documentElement.clientWidth!==width) throw Error("Viewport width changed during capture.");
      const height=Math.ceil(doc.body.getBoundingClientRect().height);
      if (!height) throw Error("Cannot capture an empty page.");
      const targets=new Map([["",{x:0,y:0,width,height}]]);
      for (const el of doc.body.querySelectorAll("[id]")) {
        const rect=el.getBoundingClientRect();
        if (el.id && rect.width && rect.height && rect.bottom>0) targets.set(el.id,rect);
      }
      const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+width+'" height="'+height+'">'+
        '<foreignObject width="100%" height="'+viewport+'">'+html+'</foreignObject></svg>';
      const image=new Image();
      image.src="data:image/svg+xml;charset=utf-8,"+encodeURIComponent(svg);
      await image.decode();
      samples.push({width,height,targets,image});
    }
    return samples;
  } finally { mount.remove(); }
};

globalThis.compareShots = function compareShots(before,after,initial,atWidth) {
  const get=id=>document.getElementById("ui-"+id);
  const target=get("target"), width=get("width");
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
    paint(before[width.selectedIndex],"Current");
    paint(after[width.selectedIndex],"Proposed");
  };
  width.onchange=()=>{
    const index=width.selectedIndex, old=initial ?? target.value;
    initial=null;
    const keys=[...before[index].targets.keys()].filter(k=>after[index].targets.has(k));
    target.replaceChildren(...keys.map(k=>new Option(k ? "#"+k : "Full page",k)));
    if (keys.includes(old)) target.value=old;
    target.onchange();
  };
  width.value=String(atWidth || Number(document.getElementById("size").value) || 390);
  width.onchange();
  get("shots").hidden=false;
};
