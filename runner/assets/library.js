// A view over Core's checked declarations. Refresh it with the same version as the live preview.
globalThis.setupLibrary = function setupLibrary(openPage) {
  const get = id=>document.getElementById(id);
  const el = (tag,text)=>{const n=document.createElement(tag); n.textContent=text; return n};
  const query = async q=>{
    const r=await fetch("/api/query?"+new URLSearchParams({q}),{cache:"no-store"});
    const result=await r.json();
    if (!r.ok || !result.rows) throw Error(result.error || "Cannot inspect components");
    return result.rows;
  };
  const views={library:get("app-library"),derived:get("app-derived")};
  const anchors={library:"#components",derived:"#scenarios"};
  const show = (name,update=true)=>{
    if (update) history.replaceState(null,"",location.pathname+location.search+(anchors[name]||""));
    for (const [k,v] of Object.entries(views)) {
      v.hidden=k!==name;
      get("open-"+k).setAttribute("aria-expanded",String(!v.hidden));
    }
    get("runner").dataset.view=name;
    get("live").hidden=!!name;
    if (name) get(name==="library"?"library-query":"review-query").focus();
    else get("live-page").focus();
    window.scrollTo(0,0);
  };
  for (const [k,v] of Object.entries(views)) get("open-"+k).onclick=()=>show(v.hidden?k:"");
  get("back-live").onclick=get("back-derived").onclick=()=>show("");
  get("ui-evolve").addEventListener("click",()=>show(""),true);

  const linked=()=>Object.keys(anchors).find(k=>anchors[k]===location.hash);
  window.addEventListener("hashchange",()=>show(linked()||"",false));
  if (linked()) show(linked(),false);

  const search=get("library-query"), kind=get("library-kind"), use=get("library-use");
  const list=get("library-list"), detail=get("library-detail");
  let all=[],selected,revision=0;
  function select(c) {
    selected=c;
    for (const b of list.children) b.setAttribute("aria-pressed",String(b.value===c.id));
    detail.replaceChildren(el("small",c.kind+" · "+c.owner),el("h2",c.name));
    if (c.description) detail.append(el("p",c.description));
    if (c.params?.length) detail.append(el("code",c.params.join(" · ")));
    if (c.rule) {
      const field=el("input",""), label=el("label",c.uses[0]?.field||c.name), message=el("p","");
      field.id="library-sample"; label.htmlFor=field.id;
      message.setAttribute("role","status");
      const sample=el("div","");
      sample.className="library-sample";
      sample.append(label,field,message,el("small","Local example · No data is sent"));
      field.value=c.rule.example || "";
      detail.append(sample);
      import("./input.mjs").then(({normalizedInput,bindInput})=>{
        bindInput(field,c.rule);
        field.oninput=()=>{
          const result=normalizedInput(c.rule,field.value);
          field.setAttribute("aria-invalid",String(result===null));
          message.textContent=result===null?c.rule.message:result?"Stored value · "+result:"Empty";
        };
        field.oninput();
      }).catch(()=>{message.textContent="Validation unavailable";field.disabled=true});
    }
    detail.append(el("h3",c.uses.length?"Used in · "+c.uses.length:"No declared uses"));
    for (const s of c.uses) {
      const row=el("div",""), caption=s.source+(s.field?" · "+s.field:"");
      row.className="library-ref";
      row.append(el("strong",caption),el("small",[s.page,s.command].filter(Boolean).join(" · ")));
      if (s.page?.startsWith("pages/") && openPage(s.page,true)) {
        const b=el("button","Open page");
        b.onclick=()=>{show("");openPage(s.page)};
        row.append(b);
      }
      detail.append(row);
    }
  }
  function filter() {
    const term=search.value.toLowerCase().trim();
    const matches=all.filter(c=>(!kind.value||kind.value===c.kind) &&
      (!use.value||Boolean(c.uses.length)===(use.value==="used")) && c.index.includes(term));
    list.replaceChildren();
    for(const c of matches) {
      const b=el("button",""); b.type="button"; b.value=c.id;
      b.append(el("strong",c.name),el("small",c.kind+" · "+c.uses.length));
      b.onclick=()=>select(c);
      list.append(b);
    }
    if (matches.length) select(matches.find(c=>c.id===selected?.id)||matches[0]);
    else detail.replaceChildren(el("p","No matching components."));
  }
  search.oninput=kind.onchange=use.onchange=filter;

  async function catalog(id,files) {
    const component="components | select {name:it.name,owner:it.package,description:default(it.summary,\"\"),params:keys(default(it.args,{})),template:it.template}";
    const fields='functions | where it.returns == "entaxis-ui-surface/InputRule" | select {name:it.name,owner:it.package,params:keys(it.params),description:it.summary}';
    const [jsx,custom]=await Promise.all([query(component),query(fields)]);
    const items=new Map();
    function add(kind,scope,name,owner,info={}) {
      const key=scope+"/"+name;
      const item={id:key,kind,name,owner,uses:[],...info};
      items.set(key,item);
      return item;
    }
    for (const c of custom) add("Field","fields",c.name,c.owner,c);
    if (Object.hasOwn(files,"assets/application.json")) {
      const [data]=await query("functions | where it.name == \"surfaces\" | select surface_library(surfaces(),browser_profile(),input_policies())");
      if (data) {
        for(const name of data.controls) add("Control","controls",name,"Host");
        for(const {scope,names} of data.pages) for(const n of names) add("View",scope,n,scope);
        for(const page of data.pages) for(const r of page.refs) {
          const c=items.get(r.scope+"/"+r.name) || add("Field",r.scope,r.name,"Fields");
          c.uses.push(r);
          if (r.field) c.rule ??= data.inputs[r.command].fields[r.field];
        }
      }
    }
    // Walk structured JSX nodes only. Never infer a call from source text, examples or labels.
    const calls=new Map();
    for (const c of jsx) {
      const item=add("Component",c.owner,c.name,c.owner,c);
      const group=calls.get(c.name) || [];
      group.push(item);calls.set(c.name,group);
    }
    for (const c of jsx) {
      function visit(value) {
        if (Array.isArray(value)) return value.forEach(visit);
        if (!value || typeof value!=="object") return;
        for (const [key,body] of Object.entries(value)) {
          const group=calls.get(key);
          const target=group?.find(x=>x.owner===c.owner) || (group?.length===1 && group[0]);
          if (target) target.uses.push({source:c.name,page:c.owner});
          visit(body);
        }
      }
      visit(c.template);
    }
    if (id!==revision) return;
    all=[...items.values()];
    for (const c of all) c.index=JSON.stringify([c.name,c.owner,c.uses]).toLowerCase();
    const used=all.filter(c=>c.uses.length).length;
    get("library-count").textContent=all.length+" available · "+used+" used · "+(all.length-used)+" without declared uses";
    get("open-library").textContent="Components · "+all.length;
    filter();
  }
  const reviewKind=get("review-kind"), text=get("review-query"), more=get("review-more");
  let sets={},limit=40;
  function draw() {
    const set=sets[reviewKind.value];
    if(!set)return;
    const term=text.value.trim().toLowerCase();
    let rows=[],count=0;
    if(Array.isArray(set)) {
      const match=set.filter(r=>r.join(" ").toLowerCase().includes(term));
      count=match.length;
      rows=match.slice(0,limit);
    } else {
      // Filter the small inventory before expanding individual field combinations.
      for (const s of set.sites) {
        if (![s.path,s.command,...s.fields].join(" ").toLowerCase().includes(term)) continue;
        count+=s.count;
        for(let i=0;i<s.count && rows.length<limit;i++) rows.push([s.path+" · "+(i+1),s.command||"No command",
          s.fields.filter((k,j)=>Math.floor(i/2**j)%2).join(", ")||"Unchanged"]);
      }
    }
    get("review-size").textContent="Showing "+rows.length+" of "+count;
    more.hidden=limit>=count;
    get("review-list").replaceChildren(...rows.map(([name,value,detail])=>{
      const row=el("details",""), title=el("summary",name);
      title.append(el("small",value)); row.append(title,el("p",detail)); return row;
    }));
  }
  text.oninput=reviewKind.onchange=()=>{limit=40;draw()};
  more.onclick=()=>{limit+=40;draw()};
  async function report(id,files) {
    const path="build/ui-review.json";
    const exists=await fetch("/api/store/digest?path="+path,{cache:"no-store"});
    if(!exists.ok || !await exists.json()) return;
    const r=await fetch("/api/store/read?path="+path,{cache:"no-store"});
    const data=await r.json();
    if(data.format!=="entaxis-ui/review/1") return;
    const paths=Object.keys(files).filter(k=>k.startsWith("./") && k.endsWith(".spec") &&
      !k.startsWith("./build/")).map(k=>k.slice(2)).sort();
    const input=paths.map(p=>p+"\0"+(files["./"+p]??"").trimEnd()+"\0").join("");
    const hash=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(input));
    if(id!==revision)return;
    const current=JSON.stringify(paths)===JSON.stringify(data.sources) && data.hash===Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,"0")).join("");
    const {models,receipts,remaining,total,passed,planned,gaps,metrics,spacing,routes=[]}=data;
    const scenarios=models.flatMap(m=>m.scenarios);
    const count=k=>models.reduce((n,m)=>n+m[k],0);
    const title=scenarios.length+" Core scenarios · "+planned+" browser cases"+(routes.length?" · "+routes.length+" route checks":"");
    get("open-derived").textContent=current?title:"Previous review · "+title;
    get("open-derived").hidden=false;
    get("file-budget").textContent=(metrics||[]).map(m=>m.value+" "+m.name+" files ↓").join(" · ");
    get("review-result").textContent=(current?"Source matches":"Source changed · Previous run")+" · "+new Date(data.at).toLocaleString();
    const facts=[count("states")+" states · "+count("transitions")+" transitions",
      passed+" of "+planned+" browser cases passed",remaining+" of "+total+" change sets pending"];
    for(const m of models) facts.push(m.exploration.walks+" random walks · "+m.exploration.verdict,m.audit);
    for (const m of models) facts.push((m.unreached?.length??"Unknown")+" unreached model targets");
    if (routes.length) facts.push(routes.filter(r=>r.page===r.expected).length+" of "+routes.length+" route checks passed · "+
      new Set(routes.map(r=>r.name)).size+" pages");
    if (spacing) facts.push("Form gap reduction · Hill climb "+(spacing.climb.best==null?"no safe step":spacing.climb.best+" px")+
      " · Full search "+(spacing.grid==null?"no safe result":spacing.grid+" px"));
    get("review-kpis").replaceChildren(...facts.map(x=>el("p",x)));
    sets={
      "Browser cases":receipts.map(t=>[t.path+" · "+t.setup+" · State "+t.state,
        (t.passed?"Passed":"Failed")+" · "+t.outcome+(t.status?" · HTTP "+t.status:""),
        Object.entries(t.inputs).map(([k,v])=>k+" = "+v).join(" · ")+(t.witnesses?" · "+t.witnesses.join(", "):"")]),
      "Core witnesses":scenarios.map(s=>[s.name,s.steps.length+" steps",s.steps.map(v=>v.do+" "+Object.values(v.input||{}).join(" ")+(v.refused?" ("+v.reason+")":"")).join(" → ")||"Initial state"]),
      "Coverage gaps":gaps.map(g=>[g.path,g.remaining+" pending",g.command||"No command"]),
      "Change sets":{sites:data.sites,length:total},
      ...(routes.length?{"Routes":routes.map(r=>[r.path+" · "+r.width+" px",
        (r.expected===r.page?"Passed":"Failed")+" · "+r.elapsedMs+" ms",r.name+" → "+r.page])}:{}),
      ...(models.some(m=>m.unreached?.length)?{"Unreached":models.flatMap(m=>
        m.unreached.map(t=>[m.path,"Unreached",t]))}:{}),
    };
    reviewKind.replaceChildren(...Object.entries(sets).map(([key,rows])=>new Option(key+" · "+rows.length,key)));
    draw();
  }
  return files=>{
    const id=++revision;
    get("library-count").textContent="Reading declarations…";
    sets={};
    get("review-list").replaceChildren();
    get("review-kpis").replaceChildren();
    get("review-result").textContent="No review for this project.";
    get("review-size").textContent="";
    get("review-kind").replaceChildren();
    more.hidden=true;
    get("open-derived").hidden=true;
    get("file-budget").textContent="";
    catalog(id,files.pages).catch(e=>{if(id===revision)get("library-count").textContent=e.message});
    report(id,files.sources).catch(()=>{if(id===revision)get("file-budget").textContent="Review unavailable"});
  };
};
