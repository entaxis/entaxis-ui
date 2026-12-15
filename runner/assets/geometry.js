// Read the projection's own boxes. Its host frame may be hidden during measurement.
globalThis.readLayout = function readLayout(doc,fields) {
  const root=doc.documentElement;
  const result={
    height:Math.ceil(doc.body.getBoundingClientRect().height),
    overflow:Math.max(0,root.scrollWidth-root.clientWidth),
    vertical:Math.max(0,root.scrollHeight-root.clientHeight),
    components:new Map(), targets:new Map(), scrolling:0, clipped:0, small:0, visible:[], hidden:[], issues:[]
  };
  let index=0;
  for (const el of doc.body.querySelectorAll("*")) {
    index++;
    const site=projectionSite(el);
    const component=site && {id:site.id,tag:el.localName,status:"inactive",issues:[]};
    if (component) result.components.set(site.id,component);
    // Missing boxes include inactive tabs and collapsed responsive regions.
    if (!el.getClientRects().length || el.closest('[hidden],[aria-hidden=true],details:not([open]) > :not(summary)')) continue;
    const style=doc.defaultView.getComputedStyle(el), box=el.getBoundingClientRect();
    const choice=el.matches("input[type=radio],input[type=checkbox]") && el.labels.length;
    if (Math.min(box.width,box.height)<=1 && (style.clipPath!=="none" || style.clip!=="auto" || choice)) continue;
    const link=el.matches("a");
    if (link && box.bottom<0 && style.position==="absolute") continue;
    const action=link || el.matches("input,button,select,textarea,summary,[role=button],[role=link],[role=tab]");
    const text=Array.from(el.childNodes,n=>n.nodeType===3 ? n.data : "").join("").trim().replace(/\s+/g," ");
    const content=action || text || el.matches("img[alt]");
    const shown=el.checkVisibility?.({opacityProperty:true}) ?? style.opacity!=="0";
    const reason=!box.width || !box.height ? "zero area" :
      style.visibility!=="visible" || !shown ? "invisible" :
      box.right<=0 || box.bottom<=0 || box.left>=root.clientWidth ||
      (style.position==="fixed" && box.top>=root.clientHeight) ? "off canvas" : "";
    if (reason) {
      if (component) component.status=reason;
      if (content && site && !choice) {
        component.hidden=true;
        result.hidden.push(site.label+" ("+reason+")");
      }
      continue;
    }
    const key=site ? site.label : el.localName+"["+index+"]";
    if (component) {
      const margin=Math.max(0,parseFloat(style.marginTop)||0)+Math.max(0,parseFloat(style.marginBottom)||0);
      component.lengths={};
      for (const field of fields?.(site.id) || []) {
        const value=parseFloat(style.getPropertyValue(field));
        if (Number.isFinite(value)) component.lengths[field]=value;
      }
      Object.assign(component,{status:"visible",width:Math.round(box.width),height:Math.round(box.height),
        footprint:Math.round(box.height+margin)});
    }
    function issue(reason) {
      if (component) component.issues.push(reason);
      result.issues.push(key+" ("+reason+")");
    }
    if (content) result.visible.push(key);
    if (action || el.matches("label[for]")) {
      const target={width:Math.round(box.width),height:Math.round(box.height),
        reach:Math.max(0,Math.ceil(box.bottom-root.clientHeight))};
      result.targets.set(key,target);
      if (component) component.target=target;
    }
    if (action && !(link && style.display==="inline") && Math.min(box.width,box.height)<44 &&
        !(choice && Array.from(el.labels).some(l=>l.offsetWidth>=44 && l.offsetHeight>=44))) {
      result.small++; issue("small target");
    }

    let scroll=false, clip=false;
    for (const axis of ["X","Y"]) {
      const dim=axis==="X" ? "Width" : "Height";
      if (el["scroll"+dim]<=el["client"+dim]+1) continue;
      const mode=style["overflow"+axis];
      if (mode==="hidden" || mode==="clip") clip=true;
      if (mode!=="auto" && mode!=="scroll") continue;
      scroll=true;
      const allowed=el.dataset.scroll;
      if (!el.matches("pre,code,textarea") && allowed!=="both" && allowed!==axis.toLowerCase()) clip=true;
    }
    if (scroll) { result.scrolling++; issue("scroll region"); }
    if (clip) { result.clipped++; issue("clipped"); }
  }
  return result;
};
