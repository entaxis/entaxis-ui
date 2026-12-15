// The browser supplies observations. One isolated Core instance owns rule evaluation,
// composition, regression checks and the bounded walk over measured states.
(() => {
  function inspector({load,instance,evaluate}) {
    let ready;
    self.onmessage=async({data:{id,wasm,source,system,params}})=>{
      try {
        ready??=load(wasm).then(()=>({api:instance(),files:source}));
        const core=await ready;
        if (system==="tokens") {
          const result=evaluate({op:"tokens",text:params},core.api);
          self.postMessage({id,output:result.tokens});
          return;
        }
        const owner=["Trend","Coverage"].includes(system)?"entaxis-ui-history":"entaxis-ui-observations";
        const result=evaluate({op:"simulate",system:owner+"/"+system,
          scenario:"run",files:core.files,params},core.api);
        if(!result.ok) throw Error(result.error||result.failures?.[0]||"Invalid measurements or rule");
        delete core.files;
        self.postMessage({id,output:{...result.state,measures:result.measures}});
      } catch(error) { self.postMessage({id,error:error.message}); }
    };
  }
  let worker,serial=0;
  const pending=new Map();
  function compute(system,params) {
    return new Promise((resolve,reject)=>{
      const id=++serial, message={system,params,id};
      if (!worker) {
        worker=entaxisWorker(inspector);
        message.wasm=entaxisProject.module;
        message.source=entaxisProject.inspection;
        worker.onmessage=({data:{id,error,output}})=>{
          const task=pending.get(id);
          pending.delete(id);
          if(error) task.reject(Error(error));
          else task.resolve(output);
        };
        worker.onerror=e=>{
          worker.terminate();
          worker=null;
          for(const task of pending.values()) task.reject(Error(e.message));
          pending.clear();
        };
      }
      pending.set(id,{resolve,reject});
      worker.postMessage(message);
    });
  }
  globalThis.inspectUI=params=>compute("Inspector",params);

  const get=id=>document.getElementById(id);
  const el=(tag,text="")=>{const n=document.createElement(tag); n.textContent=text; return n};
  const fixed={hidden:0,clipped:0,occluded:0,object_text:0,overflow:1};
  const title={width:"Width",height:"Height",controls:"Controls",visible:"Visible",inactive:"Inactive",
    hidden:"Hidden",clipped:"Clipped",occluded:"Covered",overflow:"Horizontal overflow",scroll:"Vertical scroll",
    object_text:"Unprojected object text",reach:"Reach",scrolling:"Scroll regions",small:"Small targets",offscreen:"Outside viewport"};
  const unit=k=>["width","height","overflow","scroll","reach"].includes(k)?" px":"";
  const label=r=>r.width+" × "+r.height;
  const phone=[[360,800],[768,1024],[1440,900]];
  const sum=(rows,f)=>rows.reduce((n,r)=>n+f(r),0);
  const number=n=>n.toLocaleString("en-US");
  const counted=(n,noun)=>number(n)+" "+noun+(n===1?"":"s");
  function coverage(run,label) {
    const pending=run.planned-run.checked;
    return [[label,number(run.checked)+" / "+number(run.planned),"Derived · "+run.limit+" max per viewport",pending>0],
      ["Failed steps",number(run.failed),"↓ · Browser checks",run.failed>0],
      ["Unsupported",number(run.unsupported),"Outside derived coverage",run.unsupported>0]];
  }
  const button=(name,action)=>{
    const b=el("button",name);b.type="button";b.onclick=action;return b;
  };
  function values(rows) {
    const grid=el("dl");
    grid.className="metric-values";
    for (const [k,v,how,failed] of rows) {
      const row=el("div"),value=el("dd",v??"Unavailable");
      if(failed)row.dataset.bad="true";
      if(how)value.append(el("small",how));
      row.append(el("dt",k),value);
      grid.append(row);
    }
    return grid;
  }
  // Inspect inert markup for local publishers. No app script runs in the inspector's origin.
  async function project(pages,route) {
    const mount=el("div"),start=performance.now();
    mount.style.cssText="position:fixed;left:0;top:0;opacity:0;pointer-events:none;z-index:-1";
    mount.inert=true;
    document.body.append(mount);
    try {
      const frame=await renderProjection(mount,pages,route.name,null);
      frame.style.cssText="border:0;max-width:none;box-sizing:content-box";
      frame.scrolling="no";
      sizeProjection(frame,route.width,route.height);
      const doc=frame.contentDocument;
      await doc.fonts.ready;
      const projectionMs=Math.round(performance.now()-start);
      const baseline=readObservation(doc);
      const style=el("style",uiTrial.css);
      doc.head.append(style);
      return {...baseline,projectionMs,trial:{...uiTrial,...readObservation(doc)}};
    } finally {mount.remove()}
  }
  async function captured(route) {
    if(!/^[a-f0-9]{64}$/.test(route.digest))throw Error("Invalid observation reference");
    const r=await fetch("/api/store/read?path=build/ui-tree/"+route.digest+".json",{cache:"no-store"});
    if(!r.ok)throw Error("Observation unavailable");
    const bytes=await r.arrayBuffer();
    const hash=await crypto.subtle.digest("SHA-256",bytes);
    if(route.digest!==Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,"0")).join(""))
      throw Error("Observation changed. Refresh the review.");
    const tree=JSON.parse(new TextDecoder().decode(bytes));
    if(tree.width!==route.width || tree.height!==route.height || tree.components.length!==route.count)
      throw Error("Observation does not match the page");
    return tree;
  }

  globalThis.setupMetrics=function setupMetrics(queryCore) {
    const history=setupHistory(params=>compute("Trend",params),queryCore,params=>compute("Coverage",params));
    const tree=get("page-tree"),detail=get("metric-detail"),status=get("measurement-status");
    const query=get("metric-query"),viewport=get("metric-viewport"),scope=get("metric-scope");
    const progress=get("tree-progress"),trace=get("tree-trace"),stop=get("stop-tree");
    const all=get("measure-all"),walk=get("walk-tree"),compare=get("compare-tree");
    let files,review,current,rows=[],rules=[],extra=[],active,key,started,revision=0,selection=0;
    const relevant=row=>!viewport.value || viewport.value===label(row);
    const enabled=()=>!!current && rows.length>0;
    function buttons(busy) {
      stop.hidden=!busy;
      for(const b of [all,walk,compare]) b.disabled=busy || !enabled();
      viewport.disabled=busy;
    }
    function reset() {
      revision++;
      selection++;
      rows=[];
      active=null;
      files=null;
      history.reset();
      started=false;
      rules=extra=[];
      current=false;
      status.textContent="Waiting for the project…";
      tree.replaceChildren();
      detail.replaceChildren();
      trace.replaceChildren();
      progress.textContent="";
      viewport.replaceChildren();
      buttons(false);
    }
    function load(data,report={},fresh=true) {
      reset();
      files=data;
      review=fresh?report:{};
      const recorded=review.routes?.filter(r=>r.digest)??[];
      const names=Object.keys(data.pages).filter(name=>name.endsWith(".html"));
      rows=recorded.length?recorded.map(r=>({name:r.name,route:r,width:r.width,height:r.height,count:r.count})):
        data.remote?[]:names.flatMap(name=>phone.map(([width,height])=>({name,width,height})));
      for (const row of rows) {
        row.interactions=review.staticReview?.exploration?.rows.find(r=>
          r.page===row.name && r.width===row.width && r.height===row.height);
      }
      current=fresh || (!data.remote && names.length>0);
      rules=files.rules||[];
      history.load(files,review);
      const source=recorded.length?"Browser captures · "+new Date(report.at).toLocaleString():
        rows.length?"Static previews · Scripts disabled":"No measured pages. Run the isolated browser review.";
      status.textContent=(fresh?"":"Source changed · Previous samples excluded · ")+source;
      const sizes=Array.from(new Set(rows.map(label))).sort((a,b)=>parseInt(a)-parseInt(b));
      viewport.replaceChildren(new Option("All viewports",""),...sizes.map(s=>new Option(s,s)));
      get("open-metrics").textContent="Measurements"+(rows.length?" · "+counted(new Set(rows.map(r=>r.name)).size,"page"):"");
      buttons(false);
      home();
      if(!get("app-metrics").hidden)open();
    }
    function open() {
      if(enabled() && !started)run("check");
    }
    function home() {
      if(active || !started)history.select();
      active=null;selection++;
      const done=rows.filter(r=>r.check);
      const counts=new Set(rows.map(r=>r.name)).size;
      const clean=get("clean-build")?.textContent;
      const kpis=[["Pages",counts],["Viewport samples",rows.length],["Checked",done.length+" / "+rows.length],
        ["Components",number(sum(rows,r=>r.count||0)),"Instances across samples"],
        ["Invariant checks",number(sum(done,r=>r.check.measures.tested))],
        ["Violations",number(sum(done,r=>r.check.measures.failures)),"↓",done.some(r=>r.check.measures.failures)]];
      const text=done.map(row=>row.nodes[0].result.kpis.subtree_object_text);
      const measured=text.filter(Number.isInteger);
      const defects=sum(measured,n=>n);
      kpis.push([title.object_text,measured.length?number(defects):null,
        "↓ · "+measured.length+" / "+rows.length+" samples",defects>0]);
      if(review.staticReview) {
        const {inactive,scroll,actionable,activated,exploration,candidateExploration}=review.staticReview;
        kpis.push(["Proven inactive",number(inactive)],["Keyboard scroll",number(scroll)],
          ["Additional findings",number(activated),"Activated states"],["Actionable",number(actionable),"↓",actionable>0]);
        for(const [measure,n] of Object.entries(review.staticReview.unresolved??{}))
          kpis.push([title[measure],number(n),"↓ · Still unresolved",true]);
        if(exploration)kpis.push(...coverage(exploration,"Interaction checks"));
        if(candidateExploration)kpis.push(...coverage(candidateExploration,"Candidate replay"));
      }
      if(clean) kpis.push(["Clean build",clean,"↓ · CLI at startup"]);
      for(const [name,value] of Object.entries(files.measures||{})) kpis.push([name,
        typeof value==="number"?value:JSON.stringify(value),"Publisher"]);
      for(const m of review.metrics||[]) kpis.push([m.name+" files",m.value,"↓ · Project"]);
      for(const m of review.models||[]) {
        kpis.push(["States",m.states,m.path],["Transitions",m.transitions,m.path],
          ["Walks",m.exploration.walks,"Depth "+m.exploration.depth],
          ["Derived witnesses",m.scenarios.length],["Unreached",m.unreached.length,"↓ · Model targets"]);
      }
      detail.replaceChildren(el("small","Site"),el("h2",get("system").textContent),values(kpis));
      if(rows.length)detail.append(el("p","Open a page and viewport to inspect its components. Check all evaluates every sample. A walk changes page or viewport at each step."));
      for(const {path,grid,climb} of review.spacing||[]) {
        detail.append(el("h3",path||"Form spacing"),values([["Hill climb",climb.best??"None","px reduction"],
          ["Full search",grid??"None","px reduction"]]));
      }
      const unmatched=rules.filter(r=>r.key!=="*" && !done.some(row=>row.nodes.some(n=>n.key===r.key)));
      if(unmatched.length) detail.append(el("p","Rules awaiting a matching component · "+unmatched.map(r=>r.name).join(", ")));
      for(const score of review.scores||[]) {
        const group=el("details");
        group.append(el("summary",score.metaspec+" · "+score.measures.length+" measures"),
          values(score.measures.map(m=>[m.measure,m.value,[m.unit,m.better==="lower"?"↓":m.better==="higher"?"↑":"",m.rating].filter(Boolean).join(" · ")])));
        detail.append(group);
      }
      renderTree();
    }
    function renderTree() {
      const term=query.value.trim().toLowerCase(),items=[];
      const stepFailures=row=>row.interactions?.failed??0;
      const pageCount=new Set(rows.map(r=>r.name)).size;
      const entry=(caption,summary,depth,selected,action,bad)=>{
        const b=button("",action);
        b.style.setProperty("--level",Math.min(depth,6));
        b.append(el("span",caption),el("small",summary));
        b.setAttribute("aria-pressed",String(selected));
        if(bad)b.dataset.bad="true";
        items.push(b);
      };
      entry("Site",counted(pageCount,"page"),0,!active,home);
      const pages=new Map();
      for(const row of rows.filter(relevant)) {
        const broken=row.check?.measures.failures || stepFailures(row);
        if(scope.value==="failed" && !broken || scope.value==="untested" && row.check) continue;
        const pageMatch=row.name.toLowerCase().includes(term);
        const matches=n=>(pageMatch || (n.key+" "+n.tag).toLowerCase().includes(term)) &&
          (scope.value!=="failed" || n.result.violations.length || n.result.descendants);
        if(!pageMatch && !row.nodes?.some(matches))continue;
        if(!pages.has(row.name))pages.set(row.name,[]);
        pages.get(row.name).push({row,matches});
      }
      for(const [name,group] of pages) {
        const expanded=group.some(g=>g.row===active) || term || viewport.value;
        const failed=sum(group,g=>g.row.check?.measures.failures||0);
        const gestures=sum(group,g=>stepFailures(g.row));
        const checked=group.filter(g=>g.row.check).length;
        entry(name,gestures?counted(gestures,"failed step"):failed?failed+" failed":checked+" / "+group.length,1,false,
          ()=>select(group[0].row,"$"),failed||gestures);
        if(!expanded)continue;
        for(const {row,matches} of group) {
          const failed=row.check?.measures.failures;
          const suffix=group.some(other=>other.row!==row && label(other.row)===label(row))?" · "+row.route.path:"";
          const errors=stepFailures(row);
          entry(label(row)+suffix,errors?counted(errors,"failed step"):failed?failed+" failed":row.check?"Passed":"Unchecked",2,
            row===active && key==="$",()=>select(row,"$"),failed||errors);
          if(row!==active && !term || !row.nodes) continue;
          for(const n of row.nodes.slice(1).filter(matches)) {
            const count=n.result.violations.length+n.result.descendants;
            entry(n.key.split("/").at(-1).split("::").at(-1),count?count+" failed":n.tag,
              n.depth+2,row===active && n.key===key,()=>select(row,n.key),count);
          }
        }
      }
      tree.replaceChildren(...items);
    }
    query.oninput=scope.onchange=renderTree;
    viewport.onchange=()=>active && !relevant(active)?home():renderTree();


    async function read(row,version=revision) {
      if(row.check)return;
      const sample=row.sample??await(row.route?captured(row.route):project(files.pages,row));
      if(version!==revision)return;
      const nodes=row.sample?sample.components:componentMeasures(sample.components,files.values), keys=new Set(nodes.map(n=>n.key));
      const limits=[...rules,...extra.filter(r=>r.page===row.name).map(r=>r.rule)]
        .filter(r=>r.key==="*" || keys.has(r.key));
      const result=await inspectUI({nodes,rules:limits});
      if(version!==revision)return;
      row.sample??={...sample,components:nodes,trial:sample.trial && {...sample.trial,components:componentMeasures(sample.trial.components,files.values)}};
      row.check=result;
      row.limits=limits;
      row.count=nodes.length;
      const byId=new Map();
      row.nodes=nodes.map((n,i)=>{
        const local={...n,result:result.results[i],depth:n.parent?1+byId.get(n.parent).depth:0};
        byId.set(n.key,local);
        return local;
      });
    }
    function ruleForm(row,node) {
      const area=el("details"),box=el("div");
      area.append(el("summary","Add a KPI or invariant"));
      box.className="rule-form";
      function field(caption,options) {
        const label=el("label",caption),input=el(options?"select":"input");
        if(options)for(const [v,k] of Object.entries(options))input.add(new Option(k,v));
        label.append(input);box.append(label);return input;
      }
      const measures=Object.fromEntries(Object.keys(node.measures).map(k=>[k,Object.hasOwn(title,k)?title[k]:k]));
      const name=field("Name"),metric=field("Measure",measures);
      const group=field("Components",{self:"This component",sum:"Subtree sum",max:"Subtree maximum"});
      const direction=field("Better",{lower:"Lower",higher:"Higher"}),limit=field("Limit · optional");
      metric.onchange=()=>{
        group.disabled=!Object.hasOwn(title,metric.value);
        if(group.disabled)group.value="self";
      };
      metric.value="offscreen";
      group.value="sum";
      name.value="Outside viewport";
      limit.type="number";limit.min="0";limit.value="0";
      const error=el("p");
      const add=button("Apply to this page",async()=>{
        const rule={key:node.key,name:name.value.trim(),measure:metric.value,aggregate:group.value,better:direction.value,
          limit:limit.value===""?null:Number(limit.value)};
        if(!rule.name || !limit.checkValidity() || rule.limit!==null && !Number.isSafeInteger(rule.limit)) {
          error.textContent="Use a name and a whole, nonnegative limit.";return;
        }
        const attempt=revision;
        try {
          await inspectUI({nodes:row.sample.components,rules:[...row.limits,rule]});
          if(attempt!==revision)return;
          extra.push({page:row.name,rule});
          invalidate(row,node.key);
        } catch {error.textContent="Invalid or duplicate KPI. Use a unique name."}
      });
      box.append(add);
      area.append(el("p","Try a rule for checks, walks and comparisons. A subtree includes this component. Publish it in ui_rules for Evolve UI."),box,error);
      return area;
    }
    function invalidate(row,k) {
      revision++;
      trace.replaceChildren();progress.textContent="";
      for(const r of rows)if(r.name===row.name){r.check=null;r.nodes=null}
      buttons(false);
      select(row,k);
    }
    function show(row,n) {
      const m=n.measures, result=n.result,limits=row.limits.filter(r=>r.key===n.key||r.key==="*");
      const cells=Object.entries({...m,...result.kpis}).map(([name,value])=>{
        if(name.startsWith("subtree_")) {
          const field=name.slice(8);
          return [title[field]+" · subtree",value+unit(field),field==="controls"?"Sum":field==="reach"?"↓ Maximum":"↓ Sum"];
        }
        const rule=limits.find(r=>r.name===name);
        const dir=rule?.better || (name==="visible"?"higher":Object.hasOwn(result.kpis,name) || Object.hasOwn(fixed,name)?"lower":"");
        const limit=rule?.limit??(Object.hasOwn(fixed,name)?fixed[name]:null);
        const description=[dir==="higher"?"↑":dir?"↓":"",limit!=null?(dir==="higher"?"≥ ":"≤ ")+limit:"",
          rule?rule.aggregate+" · "+rule.measure:Object.hasOwn(title,name)?"Self":"Publisher"].filter(Boolean).join(" ");
        return [Object.hasOwn(title,name)?title[name]:name,value+unit(rule?.measure||name),description,result.violations.includes(name)];
      });
      detail.replaceChildren(el("small",row.name+" · "+label(row)),el("h2",n.key==="$"?"Page":n.key),
        el("p",result.passed+" / "+result.tested+" checks passed · "+counted(result.descendants,"violation")+" below"));
      appendSourceLink(detail,row.name,n.key);
      if(!Object.hasOwn(m,"object_text")) detail.append(el("p","Text check unavailable. Recapture this page."));
      if(row.sample.opened?.includes(n.key)) detail.append(el("p","Measured with the disclosure open."));
      if(row.sample.keyboard?.focusReturned && (n.key==="$" || row.sample.opened?.includes(n.key)))
        detail.append(el("p","Enter opened the drawer and moved focus inside. Escape returned focus to its button."));
      if(n.key==="$") {
        const replay=review.staticReview?.candidateExploration?.rows.find(r=>
          r.page===row.name && r.width===row.width && r.height===row.height);
        for(const [caption,sample] of [["Interaction checks",row.interactions],["Candidate replay",replay]]) {
          if(!sample)continue;
          detail.append(values(coverage(sample,caption)));
          if(sample.steps.length) {
            const group=el("details"), list=el("ol");
            group.append(el("summary",caption+" · "+label(row)),list);
            for(const step of sample.steps) {
              const info=step.kind+" · Site "+step.site+" · "+
                (step.violations?counted(step.violations,"violation"):"Passed");
              const item=el("li"), owner=row.nodes[step.component];
              if(owner) {
                item.append(button(info,()=>jump(row,owner.key)));
                appendSourceLink(item,row.name,owner.key);
              }
              else item.textContent=info;
              list.append(item);
            }
            detail.append(group);
          }
        }
        const t=row.route;
        const timing=t?[["Screen ready",t.elapsedMs,"Journey"],["Document load",t.loadMs,"Navigation"],
          ["First contentful paint",t.firstPaintMs,"Browser"],["Inspection",t.inspectionMs,"Observer"]]:
          [["Static projection",row.sample.projectionMs,"Inert frame"]];
        detail.append(values(timing.map(([k,v,s])=>[k,v!=null?v+" ms":null,"↓ · "+s])));
      }
      for (const step of row.interactions?.steps??[]) {
        if(row.nodes[step.component]===n) detail.append(el("p","Derived "+step.kind+
          " · "+(step.violations?counted(step.violations,"violation"):"Passed")));
      }
      if(result.violations.length)detail.append(el("p","Failed · "+result.violations.join(", ")));
      detail.append(values(cells));
      if(enabled())detail.append(ruleForm(row,n));
      for(const entry of extra.filter(r=>r.page===row.name && r.rule.key===n.key)) {
        const remove=button("Remove "+entry.rule.name,()=>{
          extra=extra.filter(v=>v!==entry);
          invalidate(row,n.key);
        });
        detail.append(el("code",JSON.stringify(entry.rule)),remove);
      }
      if(result.descendants) {
        const branch=new Set([n.key]);
        for(const child of row.nodes)if(branch.has(child.parent)) {
          branch.add(child.key);
          if(child.result.violations.length) {
            const finding=el("div");
            finding.append(button(child.key+" · "+child.result.violations.join(", "),()=>select(row,child.key)));
            appendSourceLink(finding,row.name,child.key);
            detail.append(finding);
          }
        }
      }
    }
    async function select(row,k) {
      const id=++selection;
      active=row;key=k;
      history.select(row,k);
      renderTree();
      detail.replaceChildren(el("p","Inspecting "+row.name+"…"));
      try {
        await read(row);
        if(id!==selection || !row.nodes)return;
        const node=row.nodes.find(n=>n.key===k);
        if(!node)throw Error("Component unavailable");
        renderTree();
        show(row,node);
      } catch(e) {if(id===selection)detail.replaceChildren(el("p",e.message))}
    }
    function jump(row,k) {
      query.value="";
      scope.value="all";
      if(!relevant(row))viewport.value="";
      select(row,k);
    }
    function difference(k,prior,current) {
      if(!prior || !current)return k+" · "+(prior?"Removed":"Added");
      const changes=Object.keys(prior).filter(name=>prior[name]!==current[name]).map(name=>
        (title[name]||name)+" "+prior[name]+" → "+(current[name]??"Unavailable")+unit(name));
      return [k,...changes].join(" · ");
    }
    function listTrace(steps,mode) {
      if(!steps.length)return;
      let shown=0;
      const panel=el("details"),entries=el("div");
      panel.open=mode==="walk" || mode==="blocked";
      const names={check:"Samples with violations",walk:"Walk trace",compare:"Layout comparisons",blocked:"Component regressions"};
      panel.append(el("summary",names[mode]+" · "+steps.length),entries);
      trace.append(panel);
      const more=button("More visits",()=>draw());
      function draw() {
        more.remove();
        const end=Math.min(shown+40,steps.length);
        for(;shown<end;shown++) {
          const {row,why,key}=steps[shown];
          const b=button((shown+1)+" · "+row.name+" · "+label(row)+" · "+why,()=>jump(row,key));
          if(mode==="blocked" || key!=="$")b.dataset.bad="true";
          entries.append(b);
          appendSourceLink(entries,row.name,key);
        }
        if(shown<steps.length)entries.append(more);
      }
      draw();
    }
    async function run(mode,chosen=rows.filter(relevant)) {
      if(!enabled() || !chosen.length)return;
      started=true;
      const id=++revision;
      selection++;
      buttons(true);
      trace.replaceChildren();
      progress.textContent="Preparing "+chosen.length+" samples…";
      let n=0,tested=0,broken=0,from=0,to=0,description="";
      const steps=[],blocked=[];
      const unmatched=new Set([...rules,...extra.filter(e=>chosen.some(r=>r.name===e.page)).map(e=>e.rule)]);
      try {
        if(mode==="walk") {
          const seed=get("walk-seed").valueAsNumber,depth=get("walk-depth").valueAsNumber;
          if(!Number.isInteger(depth) || !Number.isInteger(seed) || !get("walk-seed").checkValidity() || !get("walk-depth").checkValidity())
            throw Error("Use a nonnegative seed and 1 to 10,000 visits.");
          const {indices}=await compute("Walk",{seed,depth,pages:chosen.map(r=>r.name),viewports:chosen.map(label)});
          chosen=indices.map(i=>chosen[i]);
          description="Measured-state walk · Seed "+seed+" · ";
        }
        for(const row of chosen) {
          if(id!==revision)return;
          await read(row,id);
          if(id!==revision)return;
          const {measures}=row.check;
          for (const rule of row.limits) unmatched.delete(rule);
          const first=row.nodes.find(node=>node.result.violations.length);
          tested+=measures.tested;broken+=measures.failures;
          let why=first?measures.failures+" failed · "+first.result.violations.join(", "):"Passed",key=first?.key||"$";
          if(mode==="compare") {
            const {components:nodes,trial}=row.sample;
            if(!trial)throw Error("No paired trial for "+row.name);
            const keys=new Set(trial.components.map(n=>n.key));
            const candidateOnly=[...rules,...extra.filter(r=>r.page===row.name).map(r=>r.rule)]
              .filter(rule=>keys.has(rule.key) && !row.limits.includes(rule));
            if(candidateOnly.length)throw Error("A constrained component lacks a baseline on "+row.name);
            const next=await inspectUI({nodes:trial.components,baseline:nodes,rules:row.limits});
            if(id!==revision)return;
            const a=sum(nodes,node=>node.measures.small),b=sum(trial.components,node=>node.measures.small);
            from+=a;to+=b;
            why=a+" → "+b+" small targets";
            key="$";
            if(next.regressions.length) {
              const index=xs=>new Map(xs.map(n=>[n.key,n.measures]));
              const before=index(nodes),after=index(trial.components);
              for(const k of next.regressions)
                blocked.push({row,key:before.has(k)?k:"$",why:difference(k,before.get(k),after.get(k))});
            }
          }
          n++;
          if(mode!=="check" || first) steps.push({row,why,key});
          if(n%8===0) {
            if(n%32===0 && !active)home();
            progress.textContent=description+n+" / "+chosen.length+" · "+number(tested)+" checks · "+number(broken)+" violations";
            await new Promise(resolve=>requestAnimationFrame(resolve));
          }
        }
        if(id!==revision)return;
        progress.textContent=description+n+" visits · "+new Set(chosen).size+" distinct samples · "+number(tested)+
          " checks · "+number(broken)+" violations";
        if(unmatched.size && mode!=="walk") progress.textContent+=" · "+unmatched.size+" unmatched rules";
        if(mode==="compare") {
          if(unmatched.size)throw Error("Unmatched rules · "+[...unmatched].map(rule=>rule.name).join(", "));
          const trial=chosen[0].sample.trial;
          const regressed=blocked.length;
          // A filtered view cannot override a failed browser replay elsewhere in the publication.
          const receipt=review.staticReview;
          const paired=receipt && Object.hasOwn(receipt,"candidateActionable");
          const refused=paired && receipt.passed!==true;
          const verdict=regressed || refused?"Rejected":to<from?"Improvement":"No improvement";
          progress.textContent=verdict+" · "+trial.name+" · "+n+" samples · "+from+" → "+to+" small targets · "+regressed+" component regression"+(regressed===1?"":"s")+
            (paired?" · Browser review "+(refused?"failed or incomplete":"passed")+" · "+
              receipt.candidateActionable+" candidate findings · "+receipt.regressions+" regressions across all samples":"");
          trace.append(el("code",trial.css));
        }
        if(mode==="check" && chosen.length===rows.length && !extra.length && !unmatched.size)
          await history.save(rows,()=>id===revision);
        if(id!==revision)return;
        listTrace(blocked,"blocked");
        listTrace(steps,mode);
        if(!active)home();else renderTree();
      } catch(e) {
        if(id===revision)progress.textContent="Incomplete after "+n+" visits · "+e.message;
      } finally {if(id===revision)buttons(false)}
    }
    stop.onclick=()=>{revision++;progress.textContent="Stopped. Partial checks retained.";buttons(false);home()};
    walk.onclick=()=>run("walk");
    all.onclick=()=>run("check");
    compare.onclick=()=>run("compare");
    function check(routes) {
      started=true;
      if(get("app-metrics").hidden)get("open-metrics").click();
      const selected=new Set(routes);
      run("check",rows.filter(row=>selected.has(row.route)));
    }
    return {load,check,reset,open,tokens:text=>compute("tokens",text)};
  };
})();
