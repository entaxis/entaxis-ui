// Measure the complete publication. The selected route only controls the comparison.
globalThis.projectStyles=async()=>{
  if(globalThis.entaxisProject?.sandbox)return entaxisProject.sandbox.css;
  const digest=await fetch("/api/store/digest?path=entaxis.ui.css",{cache:"no-store"});
  if (!digest.ok) throw Error("Cannot check the project stylesheet.");
  if (await digest.json()===null) return null;
  const response=await fetch("/api/store/read?path=entaxis.ui.css",{cache:"no-store"});
  if (!response.ok) throw Error("Cannot read the project stylesheet.");
  return response.text();
};
globalThis.withStyles=(files,css)=>{
  const pages={...files};
  if (css===null) delete pages["entaxis.ui.css"];
  else pages["entaxis.ui.css"]=css;
  return pages;
};

globalThis.auditApp=async function auditApp(pages,sizes=projectionSizes) {
  const views=[], rules=[], components=new Map();
  const names=Object.keys(pages).filter(k=>k.endsWith(".html"));
  const text=(tag,s)=>{const el=document.createElement(tag);el.textContent=s;return el;};
  const key=(name,id)=>name+"\n"+id;
  // Scope the author's lengths to matching component IDs on this page. Keep
  // media queries and selector specificity so shared styles can diverge.
  function discover(list,doc,name,media=[]) {
    for (const rule of list) {
      if (rule.media && rule.cssRules) { discover(rule.cssRules,doc,name,[...media,rule.media.mediaText]); continue; }
      const sel=rule.selectorText, style=rule.style;
      if (!sel || sel.includes("::") || sel.includes("<")) continue;
      // Preserve list specificity. Avoid splitting commas inside functions or values.
      if (sel.includes(",") && /[[(\\]/.test(sel)) continue;
      const props=[];
      for(const field of ["row-gap","padding-top","padding-bottom","padding-block-start","padding-block-end",
          "margin-top","margin-bottom","margin-block-start","margin-block-end","min-height","min-block-size"]) {
        const val=style.getPropertyValue(field);
        if (!/^(?:\d*\.?\d+(?:px|rem)|var\(--[\w-]+\)|clamp\([\d., %a-z]+\))$/.test(val)) continue;
        const floor=field.startsWith("min") ? 44 : 8;
        if (parseFloat(val)*(val.endsWith("rem")?16:1)<=floor) continue;
        props.push({field,val,floor});
      }
      if (!props.length) continue;
      const targets=[];
      for (const el of doc.body.querySelectorAll(sel)) {
        const site=projectionSite(el);
        if (!site || !doc.body.contains(el) || el===doc.body || el.matches("pre,code,textarea,img,svg")) continue;
        const k=key(name,site.id);
        targets.push(k);
        for (const {field} of props) components.get(k).fields.add(field);
      }
      if (targets.length) rules.push({media,sel,props,targets,name});
    }
  }
  function changes(choices) {
    const lines=[];
    for(const {media,sel,props,targets,name} of rules){
      const groups=new Map();
      for (const k of targets) {
        const choice=choices.get(k);
        if (!choice) continue;
        const values=[];
        for(const {field,val,floor} of props){
          const by=field.startsWith("padding") ? choice.padding : choice.gap;
          if (by) values.push(field+":max("+floor+"px,calc("+val+" - "+by+"px))");
        }
        if (!values.length) continue;
        const body=values.join(";");
        if (!groups.has(body)) groups.set(body,[]);
        groups.get(body).push(components.get(k).selector);
      }
      for(const [body,ids] of groups) {
        const scope='[data-entaxis-page="'+CSS.escape(name)+'"]';
        const selectors=sel.split(",").map(s=>s.trim()+":where("+scope+" :is("+ids.join(",")+"))");
        const css=selectors.join(",")+"{"+body+"}";
        lines.push(media.reduceRight((s,m)=>"@media "+m+"{"+s+"}",css));
      }
    }
    return lines.join("\n");
  }
  const mount=document.createElement("div");
  mount.style.cssText="position:fixed;inset:0 auto auto 0;opacity:0;pointer-events:none;z-index:-1";
  mount.inert=true;
  document.body.append(mount);
  function close(){mount.remove();}
  try {
    for (const name of names) {
      const holder=document.createElement("div"), start=performance.now();
      mount.append(holder);
      const frame=await renderProjection(holder,pages,name,null);
      frame.style.cssText="border:0;max-width:none;box-sizing:content-box";
      frame.scrolling="no";
      const doc=frame.contentDocument;
      await doc.fonts.ready;
      const load=performance.now()-start;
      for (const el of doc.body.querySelectorAll("[id],[data-eui-id]")) {
        const site=projectionSite(el);
        if (!site) continue;
        const k=key(name,site.id);
        if (components.has(k)) throw Error("Ambiguous component "+site.label+" on "+name);
        components.set(k,{name,...site,fields:new Set(),views:[]});
      }
      for(const sheet of doc.styleSheets) if (!sheet.ownerNode.hasAttribute("data-accepted"))
        discover(sheet.cssRules,doc,name);
      const style=doc.createElement("style");
      doc.head.append(style);
      views.push({name,frame,doc,style,load});
    }
    // The final Inspector comparison uses these same frames, cascade and sizes.
    // Keep the search passes on the cheaper layout measurements.
    function read(css="",measure=readLayout) {
      const results=[];
      for (const {name,frame,doc,style,load} of views) {
        style.textContent=css;
        for(const [w,h] of sizes){
          const start=performance.now();
          sizeProjection(frame,w,h);
          const layout=performance.now()-start;
          results.push({name,w,h,load,layout,...measure(doc,id=>components.get(key(name,id)).fields)});
        }
      }
      return results;
    }
    const original=read();
    for (const {name,w,h,components:boxes} of original) for (const [id,box] of boxes)
      components.get(key(name,id)).views.push({w,h,...box});
    function display() {
      const sum=k=>original.reduce((n,x)=>n+x[k],0);
      document.getElementById("ui-summary").textContent=names.length+" pages · "+original.length+" viewport checks · "+
        components.size+" components · "+tunable.length+" tunable · "+sum("overflow")+" px horizontal overflow · "+sum("clipped")+" clipped · "+
        original.reduce((n,x)=>n+x.hidden.length,0)+" hidden"+
        (typeof pages["entaxis.ui.css"]==="string" ? " · entaxis.ui.css active" : "");
      const report=document.getElementById("ui-pages");
      report.replaceChildren();
      for (const {name,load} of views) {
        const block=document.createElement("section");
        block.append(text("strong",name+" · Load "+load.toFixed(1)+" ms"));
        for (const x of original.filter(y=>y.name===name)) {
          const sample=text("p",x.w+" × "+x.h+" · Layout "+x.layout.toFixed(1)+" ms · Scroll ↓ "+x.vertical+
            " px → "+x.overflow+" px · "+x.scrolling+" nested · "+x.clipped+" clipped · "+x.small+
            " small targets · "+x.hidden.length+" hidden "+[...x.hidden,...x.issues].join(", "));
          if (x.issues.length || x.hidden.length) for (const [id,c] of x.components)
            if (c.hidden || c.issues.length) appendSourceLink(sample,name,id);
          block.append(sample);
        }
        report.append(block);
      }
    }
    const tunable=[...components].filter(([,c])=>c.fields.size && c.views.some(x=>x.status==="visible")).map(([k])=>k);
    const empty=()=>({observations:0,height:0,overflow:0,clipped:0,small:0,missing:0,growth:0,edits:0,outside:0,smaller:0,farther:0,offscreen:0,scroll:0});
    function assess(observed,choices) {
      const page=empty(), scores=new Map();
      for (const k of components.keys()) scores.set(k,empty());
      for(const [i,x] of observed.entries()){
        const base=original[i];
        if (!base || base.name!==x.name || base.w!==x.w || base.h!==x.h) throw Error("Page coverage changed.");
        page.observations++;
        page.height+=x.height;
        page.scroll+=x.vertical;
        for (const [id,control] of x.targets) {
          if (control.reach) page.offscreen++;
          const old=base.targets.get(id);
          if (!old) continue;
          const score=id.startsWith("#") ? scores.get(key(x.name,id.slice(1))) :
            id.startsWith("@") && scores.get(key(x.name,id));
          if (control.width<old.width || control.height<old.height) {
            page.smaller++;
            if (score) score.smaller++;
          }
          if (control.reach>old.reach) {
            page.farther++;
            if (score) score.farther++;
          }
        }
        for(const issue of x.issues) if (!base.issues.includes(issue)) {
          if (issue.endsWith("(small target)")) page.small++;
          else page.clipped++;
        }
        page.overflow+=Math.max(0,x.overflow-base.overflow);
        page.growth+=Math.max(0,x.height-base.height,x.vertical-base.vertical);
        const present=new Set(x.visible);
        // Inert frames strip hrefs. Keep checking known link targets even
        // when a replacement with the same ID still renders its label.
        for (const id of base.targets.keys()) if (present.has(id) && !x.targets.has(id)) page.missing++;
        page.missing+=base.visible.filter(v=>!present.has(v)).length+
          x.hidden.filter(v=>!base.hidden.includes(v)).length;
        for (const [id,before] of base.components) {
          const now=x.components.get(id), score=scores.get(key(x.name,id));
          if (!now || now.status!==before.status) { score.missing++; page.missing++; continue; }
          if (before.status!=="visible") continue;
          score.observations++;
          const choice=choices?.get(key(x.name,id));
          if (choice) for (const [field,from] of Object.entries(before.lengths)) {
            const delta=from-now.lengths[field];
            const by=field.startsWith("padding") ? choice.padding : choice.gap;
            if (!Number.isFinite(delta) || delta<-.02 || delta>by+.02) {score.outside++; page.outside++;}
            if (delta>.02) score.edits++;
          }
          score.height+=now.footprint;
          if (now.target) {
            score.scroll+=now.target.reach;
            if (now.target.reach) score.offscreen++;
          }
          if (now.footprint>before.footprint) { score.growth++; page.growth++; }
          for (const issue of now.issues) if (!before.issues.includes(issue)) {
            if (issue==="small target") score.small++;
            else score.clipped++;
          }
        }
      }
      return {page,scores,observed};
    }
    const baseline=assess(original);
    return {original,display,close,changes,read,assess,baseline,components,tunable};
  } catch(error) {close();throw error;}
};

// The browser supplies observations. The built-in Entaxis system defines the
// candidates, enforces invariants and selects the smallest eligible layout.
globalThis.evolutionWorker=function evolutionWorker({load,instance,evaluate}) {
  let api;
  self.onmessage=async({data})=>{
    try {
      if(data.module) {
        await load(data.module);
        const app=instance();
        for(const system of new Set([data.owner,data.live.system])){
          const r=evaluate({op:"test",system,files:data.files},app);
          if(!r.ok) throw Error(r.error || "Scenario checks failed in "+system);
        }
        api=instance();
      }
      const result=evaluate({op:"simulate",system:"entaxis-ui-evolve/Search",scenario:"run",
        files:data.policy ? {"entaxis-ui-evolve.spec":data.policy} : undefined,
        params:data.params || {}},api);
      if(!result.ok) throw Error(result.error||"The layout model rejected this comparison.");
      self.postMessage(result.state);
    } catch (e) { self.postMessage({error:e.message}); }
  };
};
