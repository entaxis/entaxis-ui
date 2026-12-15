// A review is an immutable browser receipt. Replays always get fresh Core instances.
globalThis.setupReview = function setupReview(metrics) {
  const get=id=>document.getElementById(id);
  const el=(tag,text)=>{const n=document.createElement(tag);n.textContent=text;return n};
  const kind=get("review-kind"), text=get("review-query"), more=get("review-more");
  const batch=get("run-derived"), matrix=get("run-matrix"), stop=get("stop-derived");
  const status=get("replay-status"), detail=get("replay-detail"), list=get("review-list");
  let sets={},limit=40,worker,current=false,busy=false,models=[],generation=0;
  const command=s=>[s.do,...Object.values(s.input||{})].join(" ");
  function cancel() {
    generation++;
    worker?.terminate();
    worker=null;
    busy=false;
    stop.hidden=true;
    status.textContent="Stopped. No result recorded.";
  }
  stop.onclick=()=>{cancel();draw()};
  function reset() {
    cancel();
    current=false;
    models=[];
    sets={};
    kind.replaceChildren();
    list.replaceChildren();
    detail.replaceChildren();
    get("review-kpis").replaceChildren();
    get("review-result").textContent="No review for this project.";
    for (const id of ["review-size","replay-status","replay-note","file-budget"]) get(id).textContent="";
    more.hidden=batch.hidden=matrix.hidden=get("open-derived").hidden=true;
  }
  function options(selected) {
    kind.replaceChildren(...Object.entries(sets).map(([key,rows])=>new Option(key+" · "+rows.length,key)));
    if (selected) kind.value=selected;
    limit=40;
    draw();
  }
  function trace(c) {
    const group=el("details",""), steps=el("ol","");
    group.open=!c.ok;
    group.append(el("summary",c.name+" · "+(c.failure || "Passed")+" · "+c.steps.length+" steps"));
    for (const s of c.steps) steps.append(el("li",s.source+" → "+s.target+" · "+command(s)+" · "+
      (s.accepted?"Accepted":"Refused · "+s.reason+(s.guard!=null?" · guard "+s.guard:""))));
    group.append(steps,el("code",JSON.stringify({state:c.state,measures:c.measures})));
    return group;
  }
  function replay(jobs) {
    if (!current || busy || !jobs.length) return;
    const run=++generation, start=performance.now(), results=[],refusals=[];
    const total=jobs.reduce((n,j)=>n+(j.indices?.length??(j.all?j.model.states*j.model.bounds.commands:1)),0);
    let done=0,passed=0,failed=0,refused=0,shownEdges=0,omitted=0;
    function message(n,p,f,r) {
      return "Core · "+n+" / "+total+" · "+p+" passed · "+f+" failed · "+r+" refused";
    }
    function finish(note) {
      cancel();
      status.textContent=note;
      draw();
    }
    function next() {
      const job=jobs.shift();
      if (!job) {
        finish(message(done,passed,failed,refused)+" · "+Math.round(performance.now()-start)+" ms");
        const nodes=results.sort((a,b)=>a.ok-b.ok).map(trace);
        if (nodes.length===1) nodes[0].open=true;
        detail.replaceChildren(...nodes);
        if (omitted) detail.prepend(el("p",omitted+" transition traces omitted. Run a single case for its full trace."));
        if (refusals.length) {
          sets.Refusals=refusals;
          text.value="";
          options("Refusals");
          const reasons=new Map();
          for(const row of refusals) reasons.set(row.value,(reasons.get(row.value)||0)+1);
          detail.prepend(el("p",Array.from(reasons,([reason,n])=>reason+" × "+n).join(" · ")));
        }
        return;
      }
      const {model,all,...request}=job;
      worker=entaxisWorker(globalThis.replayWorker);
      worker.onerror=e=>{if(run===generation)finish(e.message)};
      worker.onmessage=({data})=>{
        if(run!==generation)return;
        if(data.type==="error") return finish("Replay failed · "+data.message);
        status.textContent=message(done+data.done,passed+data.passed,failed+data.failed,refused+data.refused);
        if(data.type!=="result") return;
        worker.terminate();
        done+=data.done;passed+=data.passed;failed+=data.failed;refused+=data.refused;
        if (job.mode==="edge") {
          const traces=data.cases.filter(c=>!c.ok || shownEdges++<50);
          omitted+=data.total-traces.length;
          results.push(...traces);
        } else results.push(...data.cases);
        if(all) for(const {source,action,reason} of data.refusals) refusals.push({
          name:"State "+source+" · "+command(model.replay.graph.actions[action]),value:reason,info:model.path,
          job:{model,mode:"matrix",index:source,action}
        });
        next();
      };
      worker.postMessage({wasm:entaxisProject.module,...model.replay,scenarios:model.scenarios,...request});
    }
    busy=true;
    stop.hidden=false;
    status.textContent=message(0,0,0,0);
    detail.replaceChildren();
    draw();
    next();
  }
  const eligible=()=>models.filter(m=>m.replay && m.bounds);
  matrix.onclick=()=>replay(eligible().map(model=>({model,mode:"matrix",all:true})));
  function draw() {
    const set=sets[kind.value];
    if(!set)return;
    const term=text.value.trim().toLowerCase();
    let rows=[],count=0,selected=[];
    if(Array.isArray(set)) {
      const match=set.filter(r=>[r.name,r.value,r.info].join(" ").toLowerCase().includes(term));
      count=match.length;
      rows=match.slice(0,limit);
      // Multiple browser receipts may use the same path through a shared Core model.
      // Keep each receipt in the list and send each selected model path to the worker once.
      const seen=new Set();
      selected=match.filter(({route,job})=>{
        if(route?.digest)return true;
        if(!job || job.mode==="matrix")return false;
        const key=JSON.stringify([job.model.path,job.mode,job.index]);
        if(seen.has(key))return false;
        seen.add(key);
        return true;
      });
    } else {
      for (const s of set.sites) {
        if (![s.path,s.command,...s.fields].join(" ").toLowerCase().includes(term)) continue;
        count+=s.count;
        for(let i=0;i<s.count && rows.length<limit;i++) rows.push({name:s.path+" · "+(i+1),value:s.command||"No command",
          info:s.fields.filter((k,j)=>Math.floor(i/2**j)%2).join(", ")||"Unchanged"});
      }
    }
    get("review-size").textContent="Showing "+rows.length+" of "+count;
    more.hidden=limit>=count;
    batch.hidden=!current || !selected.length;
    matrix.hidden=!current || !eligible().length;
    batch.disabled=matrix.disabled=busy;
    batch.textContent=(kind.value==="Collection journeys"?"Run model paths":term?"Run matching":"Run all")+" · "+selected.length;
    matrix.textContent="Check every command · "+eligible().reduce((n,m)=>n+m.states*m.bounds.commands,0);
    batch.onclick=()=>{
      if(selected[0]?.route) return metrics.check(selected.map(r=>r.route));
      const jobs=new Map();
      for(const {job:{model,mode,index}} of selected) {
        const key=JSON.stringify([model.path,mode]);
        if(!jobs.has(key)) jobs.set(key,{model,mode,indices:[]});
        jobs.get(key).indices.push(index);
      }
      replay([...jobs.values()]);
    };
    get("replay-note").textContent=!current?"Source changed. Refresh the review before running.":
      kind.value==="Routes"?"Run checks the recorded browser tree with the current invariants.":
      kind.value==="Autosaves"?"Run replays the selected transition in Core. Older receipts replay the target state. HTTP results come from the last isolated browser run.":
      kind.value==="Collection journeys" && set.some(r=>r.draft)?"Run replays the selected draft in Core without sending requests. Open Core witnesses for the shared create and delete journey.":
      ["Browser cases","Collection journeys"].includes(kind.value)?"Run replays a model path in Core. HTTP results come from the last isolated browser run.":
      kind.value==="Change sets"?"Structural combinations. Only cases with a checked model can run.":
      kind.value==="Inline journeys"?"Verified browser receipts. Run the isolated owner fixture again to repeat writes.":
      kind.value==="Action evidence"?"Each action shows the strongest evidence recorded for it. Incomplete actions still need verification.":
      "Core replay runs locally. Check every command covers each reachable state, including refusals.";
    list.replaceChildren(...rows.map(({name,value,info,job,route})=>{
      const line=el("div",""),row=el("details",""),title=el("summary",name);
      title.append(el("small",value)); row.append(title,el("p",info)); line.append(row);
      if (current && (job || route?.digest)) {
        const run=el("button","Run");
        run.disabled=busy;
        run.setAttribute("aria-label","Run "+name);
        run.onclick=()=>job ? replay([job]) : metrics.check([route]);
        line.append(run);
      }
      return line;
    }));
  }
  text.oninput=kind.onchange=()=>{limit=40;draw()};
  more.onclick=()=>{limit+=40;draw()};
  function browserCase(t,model) {
    const autosave=t.setup==="autosave",graph=model?.replay?.graph;
    let name=t.path+" · "+t.setup+" · State "+t.state;
    let job=graph && {model,mode:"state",index:t.state};
    // A directed edge can share its target with many other edits. Never downgrade a
    // mismatched edge receipt to the shortest path to its target.
    if(autosave && (Object.hasOwn(t,"edge") || model?.coverage)) {
      const offset=3*t.edge;
      const source=graph?.edges?.[offset],target=graph?.edges?.[offset+1];
      const action=graph?.actions?.[graph.edges?.[offset+2]];
      const state=i=>Number.isSafeInteger(i) && i>=0 && i<graph?.states?.count;
      const valid=Number.isSafeInteger(t.edge) && t.edge>=0 && state(source) && state(target) &&
        target===t.state && typeof t.field==="string" && action?.do==="flip" && action.input?.field===t.field;
      name=t.path+" · "+t.field+" · "+(valid?source+" → "+target:"Unmatched transition");
      job=valid && {model,mode:"edge",index:t.edge};
    }
    return {name,value:[t.passed?"Passed":"Failed",t.simulation?"Simulation":"",t.outcome,
      t.status?"HTTP "+t.status:""].filter(Boolean).join(" · "),
      info:(autosave?"Edited "+t.field+(t.refetched && t.readback?" · Refresh and independent read matched. ":" "):"")+
        Object.entries(t.inputs).map(([k,v])=>k+" = "+v).join(" · ")+(t.witnesses?" · "+t.witnesses.join(", "):""),
      job};
  }
  // The shared lifecycle proves the create and delete steps. A draft belongs
  // to its own form, including when a required field prevented any write.
  function collectionCases(collections) {
    const forms=new Map();
    for (const model of models) if(model.replay?.system==="entaxis-ui-creation/Draft") {
      const {files,graph}=model.replay;
      const keys=JSON.parse(files["./profile.json"]).fields.map(f=>f.key);
      const at=(name,i)=>{
        const col=graph.fields.find(f=>f.name===name);
        return col?.values[col.of[i]];
      };
      forms.set(model.path,{model,keys,at});
    }
    return collections.map(c=>{
      const form=forms.get(c.path);
      if(!form && !["fields","outcome","state"].some(k=>Object.hasOwn(c,k))) {
        const model=models.find(m=>m.path===c.model);
        const index=model?.scenarios.findIndex(s=>s.name===c.witness);
        return {name:c.path,value:(c.passed?"Passed":"Failed")+(c.simulation?" · Simulation":" · Isolated owner"),
          info:"Create · "+(c.created??"Unverified")+
          (c.kept?" · Cancel retained row":"")+" · "+c.removal+" · "+(c.deleted??"Unverified")+
          (c.restored?" · Original collection restored":""),
          job:model?.replay && index>=0 && {model,mode:"scenario",index}};
      }
      const mask=form?.at("draft",c.state);
      const match=Number.isSafeInteger(c.state) && c.state>=0 && Array.isArray(mask) &&
        mask.length===form.keys.length && form.at("phase",c.state)===c.outcome &&
        ["accepted","blocked"].includes(c.outcome) &&
        JSON.stringify(form.keys.filter((_,i)=>mask[i]))===JSON.stringify(c.fields);
      if(!match)return {draft:true,name:c.path,value:"Unmatched draft",info:"Check the form model and receipt."};
      const verified=c.passed===true && c.simulation===true;
      const posted=verified && c.outcome==="accepted" && c.witness && c.kept && c.restored &&
        c.created>=200 && c.created<300 && c.deleted>=200 && c.deleted<300;
      const blocked=verified && c.outcome==="blocked" && !c.witness && c.unchanged && c.focused &&
        c.created==null && c.deleted==null;
      return {draft:true,posted,blocked,
        name:c.path+" · "+form.keys.map((k,i)=>k+(mask[i]?" present":" omitted")).join(" · "),
        value:(blocked?"Blocked · No write":posted?"Posted · POST "+c.created+" · DELETE "+c.deleted:"Unverified")+
          (c.simulation?" · Simulation":""),
        info:"State "+c.state+(blocked?" · Invalid field focused · Collection unchanged":
          posted?" · Cancel retained row · "+c.removal+" · Original collection restored":""),
        job:{model:form.model,mode:"state",index:c.state}};
    });
  }
  async function load(files,valid) {
    if(globalThis.entaxisProject?.sandbox) {
      if(valid()) metrics.load(files);
      return;
    }
    const path="build/ui-review.json";
    const exists=await fetch("/api/store/digest?path="+path,{cache:"no-store"});
    if(!exists.ok || !await exists.json()) {
      if(valid()) metrics.load(files);
      return;
    }
    const r=await fetch("/api/store/read?path="+path,{cache:"no-store"});
    const data=await r.json();
    if(data.format!=="entaxis-ui/review/1") throw Error("Unsupported review format");
    const local=Object.fromEntries(Object.entries(files.sources).map(([k,v])=>[k.replace(/^\.\//,""),v])
      .filter(([k])=>!k.startsWith("/") && !k.startsWith("../") && !k.startsWith("build/") && k.endsWith(".spec")));
    if(typeof files.css==="string")local["entaxis.ui.css"]=files.css;
    const paths=Object.keys(local).sort();
    const input=paths.map(p=>p+"\0"+local[p].trimEnd()+"\0").join("");
    const hash=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(input));
    if(!valid())return;
    current=JSON.stringify(paths)===JSON.stringify(data.sources) && data.hash===Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,"0")).join("");
    models=data.models||[];
    if(data.spacing && !Array.isArray(data.spacing)) data.spacing=[data.spacing];
    metrics.load(files,data,current);
    const {receipts=[],remaining,total,passed,planned,gaps=[],metrics:budget,spacing,routes=[],journeys=[],collections=[],requirements=[]}=data;
    const cases=collectionCases(collections),drafts=cases.filter(r=>r.draft);
    const count=k=>models.reduce((n,m)=>n+m[k],0);
    const title=[models.length && models.reduce((n,m)=>n+m.scenarios.length,0)+" Core scenarios",
      planned && planned+" browser cases",journeys.length && journeys.length+" inline journeys",
      collections.length && collections.length+(drafts.length?" creation drafts":" collection journeys"),
      requirements.length && requirements.length+" forms with required fields",
      routes.length && routes.length+" route checks"].filter(Boolean).join(" · ");
    get("open-derived").textContent="Scenarios · "+title;
    get("open-derived").hidden=false;
    get("file-budget").textContent=(current && budget || []).map(m=>m.value+" "+m.name+" files ↓").join(" · ");
    get("review-result").textContent=(current?"Source matches":"Source changed · Previous run")+" · "+new Date(data.at).toLocaleString();
    const facts=[];
    if(data.coverage) {
      const {discovered,modeled,exercised,verified,pending,failed}=data.coverage;
      facts.push(discovered+" actions · "+modeled+" modeled · "+exercised+" exercised · "+
        verified+" with owner readback · "+pending+" pending · "+failed+" failed");
    }
    if(journeys.length)facts.push(journeys.length+" verified inline submissions · "+(data.pending??"Unknown")+" operation sites pending");
    if(models.length) facts.push(count("states")+" states · "+count("transitions")+" accepted transitions");
    if(planned) facts.push(passed+" of "+planned+" browser cases passed");
    const boundaries=data.boundaries??[];
    if(boundaries.length)facts.push(boundaries.filter(b=>b.passed).length+" integer drafts blocked without a write · "+
      new Set(boundaries.map(b=>b.path)).size+" fields");
    const autosaves=receipts.filter(t=>t.setup==="autosave");
    if(autosaves.length) {
      const verified=autosaves.filter(t=>t.passed && t.refetched && t.readback);
      const configurations=rows=>new Set(rows.map(t=>JSON.stringify([t.path,t.state]))).size;
      const count=configurations(verified),forms=new Set(autosaves.map(t=>t.path)).size;
      facts.push(count+" autosave configuration"+(count===1?"":"s")+" verified · "+
        forms+" form"+(forms===1?"":"s")+" · "+configurations(verified.filter(t=>t.simulation))+" in simulation");
    }
    const coverage=data.autosaveCoverage??[];
    if(coverage.length) {
      const sum=k=>coverage.reduce((n,c)=>n+c[k],0);
      facts.push(sum("verified")+" of "+sum("transitions")+" autosave transitions verified");
      for (const c of coverage) facts.push(c.path+" · "+c.verified+" of "+c.transitions+" transitions verified · "+c.states+" states");
    }
    if(drafts.length)facts.push(drafts.filter(r=>r.posted).length+" create and delete journeys restored the collection",
      drafts.filter(r=>r.blocked).length+" creation drafts blocked without a write");
    else if(collections.length)facts.push(collections.filter(c=>c.passed).length+" of "+data.collectionPlanned+
      " collection journeys verified by owner readback");
    const blocked=requirements.filter(r=>r.passed);
    if(requirements.length)facts.push(blocked.length+" of "+requirements.length+
      " forms blocked blank submission · "+blocked.reduce((n,r)=>n+r.checked.length,0)+
      " of "+requirements.reduce((n,r)=>n+r.fields.length,0)+" marked controls checked individually");
    if(total)facts.push(remaining+" of "+total+" change sets pending");
    for(const m of models) {
      const bounds=m.replay?.graph.bounds;
      if(bounds)facts.push(m.path+" · "+m.bounds.commands+" commands · Depth reached "+bounds.depth_reached+
        " · Limit "+bounds.max_states+" states / "+bounds.max_mb+" MB · "+(bounds.truncated?"Truncated":"Fixed point")+
        " · Derivation depth "+m.bounds.depth+" / "+m.bounds.maxStates+" states");
      facts.push(m.exploration.walks+" random walks · Depth "+m.exploration.depth+" · "+m.exploration.verdict,m.audit,
        (m.unreached?.length??"Unknown")+" unreached model targets");
    }
    if (routes.length) facts.push(routes.filter(r=>r.page===r.expected).length+" of "+routes.length+" route checks passed · "+
      new Set(routes.map(r=>r.name)).size+" pages");
    for (const {path,climb,grid} of spacing||[]) facts.push((path||"Form")+" · Gap reduction · Hill climb "+
      (climb.best==null?"no safe step":climb.best+" px")+" · Full search "+(grid==null?"no safe result":grid+" px"));
    get("review-kpis").replaceChildren(...facts.map(x=>el("p",x)));
    sets={};
    if(models.length) {
      sets["Core witnesses"]=models.flatMap(model=>model.scenarios.map((s,index)=>({name:s.name,
        value:s.steps.length+" steps · "+model.path,info:s.steps.map(v=>command(v)+(v.refused?" ("+v.reason+")":"")).join(" → ")||"Initial state",
        job:model.replay && {model,mode:"scenario",index}})));
      if(receipts.length) {
        const byPath=new Map(models.map(m=>[m.path,m]));
        sets["Browser cases"]=receipts.map(t=>browserCase(t,byPath.get(t.path)));
      }
      if(autosaves.length)sets.Autosaves=sets["Browser cases"].filter((_,i)=>receipts[i].setup==="autosave");
      if(cases.length)sets["Collection journeys"]=cases;
      if(gaps.length)sets["Coverage gaps"]=gaps.map(g=>({name:g.path,value:g.remaining+" pending",info:g.command||"No command"}));
      if(total)sets["Change sets"]={sites:data.sites,length:total};
      if(models.some(m=>m.unreached?.length)) sets.Unreached=models.flatMap(m=>
        m.unreached.map(t=>({name:m.path,value:"Unreached",info:t})));
    }
    if(boundaries.length)sets["Integer limits"]=boundaries.map(b=>({
      name:b.path,value:b.passed?"Blocked without a write":"Failed",
      info:[b.component,b.reason,b.simulation?"Simulation":"", "Owner row checked"].filter(Boolean).join(" · ")
    }));
    if(requirements.length)sets["Required fields"]=requirements.map(r=>({
      name:r.path,value:r.passed?"Blank submission blocked"+(r.simulation?" · Simulation":""):"Pending",
      info:(r.reason || "First invalid field focused · No write")+" · "+
        (r.returned ? "Focus returned"+(r.draftChecked?" · Parent draft retained":"")+" · " : "")+
        (r.steps?.length ? r.steps.map(step=>step.action).join(" → ")+" · " : "")+
        r.fields.map(f=>f+" ("+(r.checked?.includes(f)?"Checked alone":"Pending")+")").join(" · ")
    }));
    if(routes.length) sets.Routes=routes.map(route=>({route,name:route.path+" · "+route.width+" px",
      value:(route.expected===route.page?"Passed":"Failed")+(route.elapsedMs!=null?" · "+route.elapsedMs+" ms":""),
      info:route.name+" → "+route.page}));
    if(journeys.length) sets["Inline journeys"]=journeys.map(j=>({name:j.name,value:(j.passed?"Passed":"Failed")+" · "+j.steps.length+" steps",
      info:j.steps.map(s=>[s.verb,s.how].filter(Boolean).join(" ")).join(" → ")}));
    if(data.coverage?.sites?.length)sets["Action evidence"]=data.coverage.sites.map(s=>({
      name:s.key,value:s.kind+" · "+s.status,info:s.complete?"Verified":"Incomplete"
    }));
    options();
    return journeys.length && !files.live?.scenario && !Object.keys(files.pages).length;
  }
  return {load,reset};
};
