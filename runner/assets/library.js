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
  const metrics=setupMetrics(query), review=setupReview(metrics);
  const views={library:get("app-library"),derived:get("app-derived"),metrics:get("app-metrics")};
  const preview=get("runner").querySelectorAll(":scope > :is(#sandbox,#live,#scenarios-run,.workspace,#explore)");
  const anchors={library:"#components",derived:"#scenarios",metrics:"#metrics"};
  const show = (name,update=true)=>{
    if (update) history.replaceState(null,"",location.pathname+location.search+(anchors[name]||""));
    for (const [k,v] of Object.entries(views)) {
      v.hidden=k!==name;
      get("open-"+k).setAttribute("aria-expanded",String(!v.hidden));
    }
    get("runner").dataset.view=name;
    for (const section of preview) section.hidden=!!name;
    if(name==="metrics")metrics.open();
    if (name) get(({library:"library-query",metrics:"metric-query",derived:"review-query"})[name]).focus();
    else get("live-page").focus();
    window.scrollTo(0,0);
  };
  for (const [k,v] of Object.entries(views)) get("open-"+k).onclick=()=>show(v.hidden?k:"");
  get("back-live").onclick=get("back-derived").onclick=get("back-metrics").onclick=()=>show("");
  get("ui-evolve").addEventListener("click",()=>show(""),true);

  const linked=()=>Object.keys(anchors).find(k=>anchors[k]===location.hash);
  window.addEventListener("hashchange",()=>show(linked()||"",false));
  if (linked()) show(linked(),false);

  const search=get("library-query"), kind=get("library-kind"), use=get("library-use");
  const list=get("library-list"), detail=get("library-detail");
  let all=[],selected,revision=0,catalogReady,definitions;
  const declarations=new Map();
  // Decode the original UTF-8 bytes. Core spans are not JavaScript string indices.
  function sourceIndex(files) {
    const bytes=new Map(), format=new TextDecoder("utf-8",{fatal:true});
    return location=>{
      if (!location?.span) return;
      const {file,span:{line,start,end}}=location;
      if (!Object.hasOwn(files,file) || typeof files[file]!=="string" ||
          ![line,start,end].every(Number.isSafeInteger) || line<1 || start<0 || end<=start) return;
      if (!bytes.has(file)) bytes.set(file,new TextEncoder().encode(files[file]));
      const data=bytes.get(file);
      if (end>data.length) return;
      const path=/^(?:[A-Za-z]:|[/\\]|\.\.[/\\])/.test(file)?file.split(/[/\\]/).pop():file.replace(/^\.\//,"");
      try { return {at:path+":"+line,text:format.decode(data.subarray(start,end))}; }
      catch { return; }
    };
  }
  function sourceButton(c,container=false) {
    const link=el("button",(container?"Container":"Source")+" · "+c.name);
    link.type="button";
    link.className="source-link";
    link.dataset.source=c.id;
    link.setAttribute("aria-haspopup","dialog");
    link.append(el("small",c.source.at));
    link.onclick=()=>openSource(c);
    return link;
  }
  function openSource(c) {
    const dialog=get("component-source") || el("dialog","");
    dialog.id="component-source";
    dialog.setAttribute("aria-labelledby","component-source-title");
    const header=el("header",""), title=el("h2",c.name), close=el("button","Close");
    title.id="component-source-title";
    close.id="component-source-close";
    close.type="button";
    close.onclick=()=>dialog.close();
    header.append(title,close);
    const at=el("span",c.source.at), block=el("pre",""), uses=el("div","");
    at.id="component-source-location";
    dialog.setAttribute("aria-describedby",at.id);
    const panel=el("div",""), caption=el("div",""), code=el("code",c.source.text), language=el("span","Entaxis JSX");
    panel.className="code-panel";
    caption.className="code-heading";
    at.className="code-file";
    language.className="code-lang";
    block.className="code";
    caption.append(at,language);
    block.append(code);
    panel.append(caption,block);
    if (c.source.text.length<=24576) metrics.tokens(c.source.text).then(tokens=>{
      if (code.isConnected && tokens) decorateCode(code,tokens);
    }).catch(()=>{language.textContent="Plain text"});
    uses.id="component-source-uses";
    for (const id of new Set(c.uses.map(u=>u.declaration).filter(Boolean))) {
      const caller=declarations.get(id);
      uses.append(caller?.source?sourceButton(caller):el("span",id));
    }
    for (const [page,count] of c.instances)
      uses.append(el("span",page+" · "+count+" node"+(count===1?"":"s")));
    dialog.replaceChildren(header,panel);
    if (uses.childElementCount) dialog.append(el("h3","Used in"),uses);
    if (!dialog.open) {
      get("runner").append(dialog);
      dialog.showModal();
    }
    dialog.scrollTop=0;
    close.focus();
  }
  // Target renderers can insert their own controls inside a JSX node. Index only
  // unique IDs in the published markup. A containing declaration is useful context,
  // but must never contribute an extra authored instance to the library.
  const sourceLinks=new Map();
  function indexPage(page,html,owners) {
    const template=document.createElement("template"), nodes=new Map(), links=new Map();
    template.innerHTML=html;
    for (const node of template.content.querySelectorAll("[id],[data-eui-id]")) {
      const id=projectionSite(node)?.id;
      if (id) nodes.set(id,nodes.has(id)?null:node);
    }
    for (const [id,node] of nodes) {
      for (let ancestor=node;ancestor;ancestor=ancestor.parentElement) {
        const key=projectionSite(ancestor)?.id;
        if (!key || !Object.hasOwn(owners,key)) continue;
        if (nodes.get(key)===ancestor && typeof owners[key]==="string")
          links.set(id,{name:owners[key],container:ancestor!==node});
        break;
      }
    }
    sourceLinks.set(page,links);
  }
  // Page-local identifiers are resolved only against this publication. A measurement
  // may arrive before the catalog query, or be replaced while it is still in flight.
  globalThis.appendSourceLink=(parent,page,key)=>{
    if (!key || typeof key!=="string") return;
    const id=key.startsWith("#")?key.slice(1):key;
    const location=sourceLinks.get(page)?.get(id);
    if (location) appendOwnerLink(parent,location.name,location.container);
  };
  globalThis.appendOwnerLink=(parent,name,container=false)=>{
    const marker=document.createComment("source"), current=revision;
    parent.append(marker);
    catalogReady.then(()=>{
      const c=declarations.get(name);
      if (current===revision && c?.source) marker.replaceWith(sourceButton(c,container));
      else marker.remove();
    });
  };
  function select(c) {
    selected=c;
    for (const b of list.children) b.setAttribute("aria-pressed",String(b.value===c.id));
    detail.replaceChildren(el("small",c.kind+" · "+c.owner),el("h2",c.name));
    if (c.source) detail.append(sourceButton(c));
    if (c.description) detail.append(el("p",c.description));
    if (c.params?.length) detail.append(el("code",c.params.join(" · ")));
    if (c.layout) {
      detail.append(el("h3",c.layout.label+" · Fields in reading order"));
      const fields=el("ol","");
      fields.className="library-fields";
      for (const f of c.layout.fields) {
        const row=el("li",""),control=all.find(x=>x.id==="fields/"+f.control);
        row.append(el("strong",f.label),el("code",f.key+" · "+f.kind));
        if (control?.rule) {
          const inspect=el("button","Try "+f.control);
          inspect.onclick=()=>{select(control);get("library-sample")?.focus()};
          row.append(inspect);
        }
        fields.append(row);
      }
      detail.append(fields);
    }
    if (c.rule) {
      const field=el("input",""), label=el("label",c.uses[0]?.field||c.name), message=el("p","");
      field.id="library-sample"; label.htmlFor=field.id;
      message.setAttribute("role","status");
      const sample=el("div","");
      sample.className="library-sample";
      sample.append(label,field,message,el("small","Local example · No data is sent"));
      field.value=c.rule.example || "";
      detail.append(sample);
      import("./input.mjs").then(({normalizedInput,bindInput,inputLabels,bindInteger})=>{
        if (c.rule.kind==="number") {
          const hint=el("small",""),error=el("small","");
          sample.insertBefore(hint,message);
          sample.insertBefore(error,message);
          error.setAttribute("role","alert");
          const read=bindInteger(field,c.rule.range,{hint,error});
          field.value=String(c.rule.range.minimum);
          field.oninput=()=>{
            const value=read();
            message.textContent=value===undefined?"":value===null?"Empty":"Stored value · "+value;
          };
          field.oninput();
          return;
        }
        if (c.rule.kind==="toggle") {
          field.type="checkbox";
          sample.insertBefore(el("small",c.rule.nullable===false?"Accepts true or false.":"Accepts true, false or null."),message);
          field.onchange=()=>{message.textContent="Stored value · "+field.checked};
          field.onchange();
          return;
        }
        bindInput(field,c.rule);
        const labels=c.rule.limit>0;
        if (labels) field.placeholder="Separate labels with commas";
        field.oninput=()=>{
          const result=normalizedInput(c.rule,labels?inputLabels(field.value):field.value);
          field.setAttribute("aria-invalid",String(result===null));
          message.textContent=result===null?c.rule.message:result.length?
            "Stored value · "+(labels?result.join(", "):result):"Empty";
        };
        field.oninput();
      }).catch(()=>{message.textContent="Validation unavailable";field.disabled=true});
    }
    detail.append(el("h3",c.uses.length?"Used in · "+c.uses.length:"No declared uses"));
    for (const s of c.uses) {
      const row=el("div",""), caption=s.source+(s.field?" · "+s.field:"");
      row.className="library-ref";
      row.append(el("strong",caption),el("small",[s.page,s.command].filter(Boolean).join(" · ")));
      const caller=declarations.get(s.declaration);
      if (caller?.source) row.append(sourceButton(caller));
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
    const exact=matches.filter(c=>c.name.toLowerCase()===term);
    if (matches.length) select(exact.length===1 ? exact[0] : matches.find(c=>c.id===selected?.id)||matches[0]);
    else detail.replaceChildren(el("p","No matching components."));
  }
  search.oninput=kind.onchange=use.onchange=filter;

  async function catalog(id,publication) {
    const files=publication.pages;
    const component="components | select {name:it.name,owner:it.package,description:default(it.summary,\"\"),params:keys(default(it.args,{})),template:it.template}";
    const fields='functions | where it.returns == "entaxis-ui-surface/InputRule" | select {name:it.name,owner:it.package,params:keys(it.params),description:it.summary}';
    const snapshot=globalThis.entaxisProject?.sandbox;
    const locations='package | where it.name == "entaxis-ui-author" | select jsx_sources(flatten(map(decl("world").packages, |p| pluck(jsx_components(p),"qualified"))))';
    const [jsx,custom,[spans=[]]]=snapshot ? [snapshot.components,[],[]] :
      await Promise.all([query(component),query(fields),query(locations)]);
    if (id!==revision) return;
    const index=new Map(spans.map(s=>[s.name,s])), source=sourceIndex(publication.sources);
    const items=new Map();
    function add(kind,scope,name,owner,info={}) {
      const key=scope+"/"+name;
      const item={id:key,kind,name,owner,uses:[],...info};
      items.set(key,item);
      return item;
    }
    for (const c of custom) add("Field","fields",c.name,c.owner,c);
    const calls=new Map();
    for (const c of jsx) {
      const item=add("Component",c.owner,c.name,c.owner,c);
      item.source=source(snapshot?c.location:index.get(item.id));
      item.instances=new Map();
      const group=calls.get(c.name) || [];
      group.push(item);calls.set(c.name,group);
    }
    if (Object.hasOwn(files,"assets/application.json")) {
      const [data]=await query("functions | where it.name == \"surfaces\" | select surface_library(surfaces(),browser_profile(),input_policies())");
      if (data) {
        for (const layout of data.layouts??[]) {
          const c=items.get(layout.owner+"/"+layout.name);
          if (c) c.layout=layout;
        }
        for(const name of data.controls) add("Control","controls",name,"Host");
        for(const {scope,names} of data.pages) for(const n of names) add("View",scope,n,scope);
        for(const page of data.pages) for(const r of page.refs) {
          const c=items.get(r.scope+"/"+r.name) || add("Field",r.scope,r.name,"Fields");
          c.uses.push(r);
          if (r.field) c.rule ??= r.kind?{kind:r.kind,range:r.range,nullable:r.nullable}:data.inputs[r.command].fields[r.field];
        }
      }
    }
    // Both hosts resolve structured JSX calls, including both branches of a condition.
    for (const c of jsx) {
      function record(key) {
        const group=calls.get(key);
        const target=group?.find(x=>x.owner===c.owner) || (group?.length===1 && group[0]);
        if (target) target.uses.push({source:c.name,page:c.owner,declaration:c.owner+"/"+c.name});
      }
      function visit(value) {
        if (Array.isArray(value)) return value.forEach(visit);
        if (!value || typeof value!=="object") return;
        for (const [key,body] of Object.entries(value)) {
          record(key);
          visit(body);
        }
      }
      if (snapshot) c.calls.forEach(record);
      else visit(c.template);
    }
    if (id!==revision) return;
    all=[...items.values()];
    for (const c of all) if (c.kind==="Component") declarations.set(c.id,c);
    for (const [page,owners] of Object.entries(definitions??{})) {
      if (!Object.hasOwn(files,page) || !owners) continue;
      for (const id of Object.values(owners)) {
        const c=declarations.get(id);
        if (c) c.instances.set(page,(c.instances.get(page)??0)+1);
      }
    }
    for (const c of all) c.index=JSON.stringify([c.name,c.owner,c.uses]).toLowerCase();
    const used=all.filter(c=>c.uses.length).length;
    get("library-count").textContent=all.length+" available · "+used+" used · "+(all.length-used)+" without declared uses";
    get("open-library").textContent="Components · "+all.length;
    filter();
  }
  function reset() {
    revision++;
    definitions=null;
    sourceLinks.clear();
    declarations.clear();
    get("component-source")?.close();
    get("component-source")?.remove();
    for (const link of get("runner").querySelectorAll("button.source-link")) link.remove();
    all=[];
    selected=null;
    list.replaceChildren();
    detail.replaceChildren();
    get("library-count").textContent="Waiting for the project…";
    get("open-library").textContent="Components";
    get("open-metrics").textContent="Measurements";
    review.reset();
    metrics.reset();
  }
  window.addEventListener("model-changing",reset);
  return files=>{
    reset();
    const id=revision;
    get("library-count").textContent="Reading declarations…";
    definitions=files.definitions;
    for (const [page,owners] of Object.entries(definitions??{})) {
      if (owners && Object.hasOwn(files.pages,page) && typeof files.pages[page]==="string")
        indexPage(page,files.pages[page],owners);
    }
    catalogReady=catalog(id,files).catch(e=>{if(id===revision)get("library-count").textContent=e.message});
    review.load(files,()=>id===revision).then(standalone=>{
      if(standalone && !location.hash) show("metrics");
    }).catch(e=>{if(id===revision)get("file-budget").textContent="Review unavailable · "+e.message});
  };
};
