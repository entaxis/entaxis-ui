// Core already journals world scores. Keep the rendering target's measured tree beside
// that journal, keyed by publisher and sample. The UI never appends to Core's own log.
globalThis.setupHistory=function setupHistory(compare,query,inspectCoverage) {
  const get=id=>document.getElementById(id);
  const el=(tag,text="")=>{const n=document.createElement(tag);n.textContent=text;return n};
  const tools=get("history-tools"),status=get("history-status"),plot=get("history-plot");
  const metric=get("history-metric"),base=get("history-base");
  const stamp=at=>new Date(at).toLocaleString();
  const sha=async data=>Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",
    new TextEncoder().encode(JSON.stringify(data)))),n=>n.toString(16).padStart(2,"0")).join("");
  const endpoint=(api,path)=>"/api/store/"+api+"?"+new URLSearchParams({[api==="list"?"under":"path"]:path});
  const read=async url=>{
    const r=await fetch(url,{cache:"no-store"});
    if(!r.ok)throw Error("History read failed");
    return r.json();
  };
  // Snapshot files are immutable. Reopening the same browser review must not add
  // a point. Concurrent tabs may race to create the same one.
  async function write(path,snapshot) {
    const response=await fetch("/api/store/write",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({path,text:JSON.stringify(snapshot),base:"none",by:"entaxis-ui"})});
    const {id}=await response.json();
    if(!response.ok || !id)throw Error("History write refused");
    const until=performance.now()+15000;
    let job;
    do {
      await new Promise(resolve=>requestAnimationFrame(resolve));
      job=await read("/api/jobs/"+encodeURIComponent(id));
      if(job.status==="accepted")return snapshot;
      if(job.status==="refused") {
        const previous=await read(endpoint("read",path));
        if(previous.id===snapshot.id)return previous;
        throw Error("Conflicting history entry");
      }
    } while (performance.now()<until);
    throw Error("History write unconfirmed");
  }
  async function pack(value) {
    const bytes=await new Response(new Blob([JSON.stringify(value)]).stream()
      .pipeThrough(new CompressionStream("gzip"))).arrayBuffer();
    let binary="";
    for(let i=0;i<bytes.byteLength;i+=8192)
      binary+=String.fromCharCode(...new Uint8Array(bytes.slice(i,i+8192)));
    return btoa(binary);
  }
  async function unpack(data) {
    const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));
    return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).json();
  }
  const routeId=row=>sha([row.name,row.route?.path,row.route?.page,row.route?.expected,row.width,row.height]);
  const total=(rows,f)=>rows.reduce((n,row)=>n+f(row),0);
  const hard=["hidden","clipped","occluded","overflow","object_text"];
  const low=new Set([...hard,"violations","reach","scroll","small","offscreen","scrolling","subtree_reach",
    "subtree_small","subtree_offscreen","subtree_hidden","subtree_object_text","screen_ready_ms","load_ms","first_paint_ms","projection_ms"]);
  const numeric=value=>typeof value==="number" && Number.isFinite(value);
  // Compare coverage only for the same declaration set. Layout KPIs retain their
  // own scope even when a command was added, removed or assigned different fields.
  function recordCoverage(values,counts,inventory,autosave=false) {
    if(!counts)return;
    values[autosave?"Pending autosave transitions":"Pending change sets"]=[counts.pending,"lower",inventory];
    values[autosave?"Autosave transitions":"Structural change sets"]=[counts.total,"neutral",inventory];
  }
  let group,files,review,request=0,epoch=0,series=[],target,runs=[],ready,storageError,pinned=false;
  function reset() {
    epoch++;request++;target=null;runs=[];series=[];ready=null;storageError=null;pinned=false;
    metric.replaceChildren();base.replaceChildren();plot.replaceChildren();
    tools.hidden=true;
    status.textContent="Waiting for measurements…";
  }
  async function load(data,report) {
    files=data;review=report;
    if(entaxisProject.sandbox) {
      runs=entaxisProject.sandbox.runs;
      ready=refresh();
      return;
    }
    const generation=epoch;
    const {system,scenario}=entaxisProject.live;
    const dir=".entaxis-run/ui-history/v1/"+await sha([system,scenario]);
    if(epoch!==generation)return;
    group=dir;
    ready=read(endpoint("list",dir)).then(async names=>{
      const paths=names.filter(s=>s.startsWith(dir+"/") && /^\d{13}-[0-9a-f]{64}\.json$/.test(s.slice(dir.length+1))).sort().slice(-30);
      const points=await Promise.all(paths.map(path=>read(endpoint("read",path))));
      if(epoch!==generation)return;
      if(points.some((s,i)=>s.format!=="entaxis-ui/kpis/1" || paths[i]!==dir+"/"+s.at+"-"+s.id+".json"))
        throw Error("Invalid KPI history");
      runs=[...new Map(points.map(s=>[s.id,s])).values()].sort((a,b)=>a.at-b.at);
      await refresh();
    }).catch(error=>{if(generation===epoch){storageError=error;status.textContent=error.message}});
  }
  async function save(rows,valid) {
    if(!ready)return;
    const generation=epoch;
    const live=()=>generation===epoch && valid();
    const data=files,report=review;
    try {
      await ready;
      if(!live())return;
      const session=entaxisProject.sandbox;
      const core=session ? undefined : (await read("/api/history")).findLast(point=>point.version===data.version);
      // A geometry-only capture cannot establish a text baseline.
      const checked=rows.filter(r=>Object.hasOwn(r.nodes[0].measures,"object_text")).length;
      if(checked && checked!==rows.length)throw Error("Text check coverage differs. Recapture all pages.");
      const policy=await sha(checked?[hard,data.rules||[]]:data.rules||[]),css=await sha(data.css);
      const captured=!!rows[0].route;
      const at=captured?Date.parse(report.at):session?Date.now():core?.t;
      if(!Number.isSafeInteger(at))throw Error("Missing observation time");
      const ids=await Promise.all(rows.map(routeId));
      if(new Set(ids).size!==ids.length)throw Error("Ambiguous viewport sample");
      const coverage=await sha([...ids].sort());
      const origin=captured?"browser":"projection";
      const id=await sha([origin,coverage,policy,captured?report.hash:data.version,css,captured?report.at:core?.t]);
      if(storageError)throw storageError;
      if(!live() || runs.some(s=>s.id===id))return;
      if(runs.some(s=>s.at===at))throw Error("Ambiguous observation time");
      const definitions=new Map(core?.scores?await query(uiMeasureQuery):[]);
      const site={};
      let interactions,inventory,autosaves,autosaveInventory;
      if(captured && report.sites?.length && report.total>0 && Array.isArray(report.gaps) &&
          report.passed===report.planned) {
        const {sites,gaps,total,remaining}=report;
        interactions=await inspectCoverage({total,remaining,sites:sites.map(({page,path,count})=>({page,path,count})),
          gaps:gaps.map(({path,remaining})=>({path,remaining}))});
        inventory=await sha(sites.map(({path,page,command,count,fields})=>
          JSON.stringify([path,page,command,count,fields])).sort());
        recordCoverage(site,interactions.site,inventory);
        if(report.autosaveInventory) {
          autosaveInventory=report.autosaveInventory.inventory;
          autosaves=await inspectCoverage(report.autosaveInventory.counts);
          recordCoverage(site,autosaves.site,autosaveInventory,true);
        }
      }
      const put=(key,value,direction="neutral")=>{
        if(numeric(value))site[key]=[value,direction];
      };
      put("Violations",total(rows,r=>r.check.measures.failures),"lower");
      if(checked)put("Unprojected object text",total(rows,r=>r.nodes[0].result.kpis.subtree_object_text),"lower");
      put("Small targets",total(rows,r=>r.nodes[0].result.kpis.subtree_small),"lower");
      put("Outside viewport",total(rows,r=>r.nodes[0].result.kpis.subtree_offscreen),"lower");
      put("Maximum reach · px",Math.max(...rows.map(r=>r.nodes[0].result.kpis.subtree_reach)),"lower");
      put("Page scroll · px",total(rows,r=>r.nodes[0].measures.scroll),"lower");
      put("Scroll regions",total(rows,r=>total(r.nodes,n=>n.measures.scrolling)),"lower");
      put("Visible controls",total(rows,r=>total(r.nodes,n=>n.measures.visible?n.measures.controls:0)));
      const drawers=rows.filter(r=>r.sample?.keyboard?.focusReturned===true);
      if(drawers.length)put("Drawers checked by keyboard",drawers.length);
      put("Checks",total(rows,r=>r.check.measures.tested));
      put("Components",total(rows,r=>r.nodes.length));
      put("Samples",rows.length);
      const clean=get("clean-build");
      if(clean)put("Clean build · ms",parseInt(clean.textContent),"lower");
      for(const field of ["elapsedMs","loadMs","firstPaintMs","projectionMs"]) {
        const values=rows.map(r=>(r.route||r.sample)[field]);
        if(values.every(numeric))put("Mean "+field,Math.round(total(values,v=>v)/values.length),"lower");
      }
      for(const [k,v] of Object.entries(data.measures||{}))put("Publisher · "+k,v);
      const score=(owner,name,value,{unit,better}={})=>
        put(owner+" · "+name+(unit?" · "+unit:""),value,better);
      for(const s of report.scores||[])if(!Object.hasOwn(core?.scores||{},s.metaspec))
        for(const m of s.measures)score(s.metaspec,m.measure,m.value,m);
      for(const [k,s] of Object.entries(core?.scores||{}))
        for(const [name,v] of Object.entries(s.measures||{}))score(k,name,v,definitions.get(k)?.[name]);
      const tree={};
      for(const [i,row] of rows.entries()) {
        const r=row.route;
        const timing=r?{screen_ready_ms:r.elapsedMs,load_ms:r.loadMs,first_paint_ms:r.firstPaintMs}:
          {projection_ms:row.sample.projectionMs};
        tree[ids[i]]=row.nodes.map(({key,parent,tag,measures,result})=>{
          const item=[key,parent,tag,
            {...measures,...result.kpis,violations:result.violations.length+result.descendants,...(key==="$"?timing:{})}];
          const counts=key==="$"?interactions?.pages[r?.page]:interactions?.components[key];
          const saves=key==="$"?autosaves?.pages[r?.page]:autosaves?.components[key];
          if(counts?.total || saves?.total)item.push(counts,saves);
          return item;
        });
      }
      const directions=(data.rules||[]).map(({key,name,better})=>({key,name,better}));
      const snapshot={format:"entaxis-ui/kpis/1",at,id,origin,coverage,policy,directions,site,inventory,autosaveInventory,
        version:data.version,revision:core?.revision,commit:core?.commit,css,tree:await pack(tree)};
      if(!live())return;
      // Use the immutable sample id as a second check when two tabs review concurrently.
      const saved=session?snapshot:await write(group+"/"+at+"-"+id+".json",snapshot);
      if(!live())return;
      runs=[...runs.filter(s=>s.id!==id && s.at!==at),saved].sort((a,b)=>a.at-b.at).slice(-30);
      if(session)session.runs=runs;
      await refresh();
    } catch(error) {
      if(live())status.textContent="History unavailable · "+error.message;
    }
  }
  async function refresh() {
    const token=++request;
    const previous=metric.value,baseline=base.value;
    const where=target;
    tools.hidden=true;plot.replaceChildren();
    if(!runs.length) {status.textContent=storageError?.message||"A complete check saves the first baseline.";return}
    const items=[];
    const route=where && await routeId(where.row);
    for(const run of runs) {
      if(token!==request)return;
      let values=run.site,identity=run.coverage;
      if(where) {
        const records=await unpack(run.tree);
        const row=records[route]?.find(n=>n[0]===where.key);
        identity=[route,row?.[1],row?.[2]];
        const rules=run.directions.filter(rule=>rule.key==="*"||rule.key===where.key);
        values=Object.fromEntries(Object.entries(row?.[3]||{}).filter(([,v])=>numeric(v)).map(([k,v])=>[k,
          [v,rules.find(r=>r.name===k)?.better??(low.has(k)?"lower":k==="visible"?"higher":"neutral")]]));
        recordCoverage(values,row?.[4],run.inventory);
        recordCoverage(values,row?.[5],run.autosaveInventory,true);
      }
      items.push({run,values,scope:JSON.stringify([run.origin,run.policy,identity])});
    }
    if(token!==request)return;
    series=items;
    const names=[...new Set(items.slice().reverse().flatMap(i=>Object.keys(i.values)))];
    if(!names.length) {status.textContent="No recorded measurement for this component.";return}
    metric.replaceChildren(...names.map(k=>new Option(k,k)));
    if(names.includes(previous))metric.value=previous;
    else if(names.includes("violations"))metric.value="violations";
    base.replaceChildren(...items.map(({run})=>new Option(stamp(run.at),run.id)));
    if(items.some(({run})=>run.id===baseline))base.value=baseline;
    status.textContent=items.length+(items.length===1?" recorded run":" recorded runs")+" · "+
      (where?where.row.name+" · "+where.row.width+" × "+where.row.height+" · "+where.key:"Site")+
      " · Latest "+stamp(items.at(-1).run.at);
    tools.hidden=false;
    await render();
  }
  function chart(points,flags) {
    const ns="http://www.w3.org/2000/svg";
    const svg=document.createElementNS(ns,"svg");
    svg.setAttribute("viewBox","0 0 480 78");svg.setAttribute("aria-hidden","true");
    const values=points.filter((p,i)=>flags[i]).map(p=>p.value);
    const lo=Math.min(...values),hi=Math.max(...values);
    const first=points[0].at,duration=points.at(-1).at-first;
    let last;
    for(const [i,p] of points.entries()) {
      if(!flags[i]) {last=null;continue}
      const x=duration?8+(p.at-first)*464/duration:240;
      const y=lo===hi?39:69-60*(p.value-lo)/(hi-lo);
      if(last) {
        const line=document.createElementNS(ns,"line");
        for(const [key,value] of Object.entries({x1:last.x,y1:last.y,x2:x,y2:y}))line.setAttribute(key,value);
        svg.append(line);
      }
      const dot=document.createElementNS(ns,"circle");
      dot.setAttribute("cx",x);dot.setAttribute("cy",y);dot.setAttribute("r",base.selectedIndex===i?5:3);
      svg.append(dot);last={x,y};
    }
    return svg;
  }
  async function render() {
    const token=++request, name=metric.value;
    const entries=series.map(s=>Object.hasOwn(s.values,name)?s.values[name]:[]);
    // Older captures may predate a KPI. Default to the first actual measurement.
    // A reference chosen by the user stays fixed even if it has no value.
    if(!pinned)base.selectedIndex=Math.max(0,entries.findIndex(([v])=>numeric(v)));
    const baseline=base.selectedIndex;
    const direction=entries.at(-1)?.[1]||"neutral";
    const scale=entries.every(([v])=>v==null || Number.isSafeInteger(v))?1:1000;
    const points=series.map(({run,scope},i)=>({at:run.at,scope:JSON.stringify([scope,entries[i][1],entries[i][2]]),
      value:numeric(entries[i][0])?Math.round(entries[i][0]*scale):null}));
    const {delta,change,comparable}=await compare({points,baseline,direction});
    if(token!==request)return;
    const words={initial:"Baseline",missing:"Missing measurement",incompatible:"Coverage or rules changed",
      unchanged:"Unchanged",improved:"Improved",regressed:"Regressed",increased:"Increased",decreased:"Decreased"};
    const arrow=direction==="lower"?" ↓":direction==="higher"?" ↑":"";
    const latest=entries.at(-1)[0],message=el("strong",words[change]+" · "+(latest??"Unavailable")+arrow+
      (delta==null?"":" · "+(delta>0?"+":"")+delta/scale+" from "+entries[baseline][0]));
    message.dataset.change=change;
    const history=el("details");
    history.append(el("summary","Recorded values"));
    for(const [i,{run}] of series.entries()) {
      const version=String(run.commit||run.revision||run.version).replace(/^sha256:/,"").slice(0,9);
      history.append(el("p",stamp(run.at)+" · "+version+" · "+(entries[i][0]??"Unavailable")+
        (comparable[i]?"":" · Excluded")));
    }
    plot.replaceChildren(message);
    if(points.length>1)plot.append(chart(points,comparable));
    plot.append(history);
  }
  const failed=e=>{status.textContent="History unavailable · "+e.message};
  metric.onchange=()=>render().catch(failed);
  base.onchange=()=>{pinned=true;render().catch(failed)};
  function select(row,key) {
    target=row?{row,key}:null;
    refresh().catch(failed);
  }
  return {reset,load,save,select};
};
