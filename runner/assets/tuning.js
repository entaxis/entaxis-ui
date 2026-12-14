// Entaxis owns the search, checks and source spans. The host compares the
// rendered pages and can only replace the integer defaults tested below.
globalThis.setupTuning = function setupTuning(preview,apply) {
  "use strict";
  const get = id=>document.getElementById("ui-"+id);
  const panel=get("tuning"), search=get("search"), accept=get("accept"), undo=get("undo"), toggle=get("toggle");
  let source, review, restore, pending, worker, deadline, showing=false;
  const label = key=>key.replace(/_px$/,"").replaceAll("_"," ").replace(/^./,c=>c.toUpperCase());
  const unit = key=>key.endsWith("_px") ? " px" : "";
  const format = values=>Object.entries(values).map(([k,v])=>label(k)+" "+v+unit(k)).join(" · ");
  function status(state,message) {
    panel.dataset.state=state;
    get("search-status").textContent=message;
    search.disabled=["searching","saving","loading"].includes(state);
    get("evolve").disabled=search.disabled || panel.hidden;
    get("objective").disabled=search.disabled;
    accept.hidden=toggle.hidden=get("discard").hidden=state!=="proposed";
    undo.hidden=!restore || search.disabled || state==="proposed";
  }

  function optimize({load,instance,evaluate}) {
    self.onmessage=async({data})=>{
      try {
        const {project:{module,files,live},objective,params,measures,owner}=data;
        const {system,scenario}=live;
        await load(module);
        const api=instance();
        const result=evaluate({op:"optimize",system,objective,files},api);
        const {error,best,expression,sense}=result;
        if (error) throw Error(error);
        const metric=expression?.match(/^measures\.(\w+)$/)?.[1];
        const from=measures?.[metric];
        if (!metric || !Number.isFinite(from)) throw Error("Use one numeric measure as the objective.");
        if (!best?.feasible || !best.scenario_ok || !Number.isFinite(best.value) ||
            !(sense==="minimize" ? best.value<from : best.value>from)) {
          self.postMessage({result});
          return;
        }
        // A span is a UTF-8 byte range, even if a comment contains non-ASCII text.
        const {spans}=evaluate({op:"spans",decl:system,files},api);
        const changes=Object.keys(best.params).filter(k=>best.params[k]!==params[k]).map(key=>{
          const matches=spans.filter(s=>s.kind==="param" && s.decl===system+".params."+key);
          if (matches.length!==1 || !Number.isSafeInteger(best.params[key]) || best.params[key]<0)
            throw Error("Only literal, non-negative Int defaults can be changed.");
          return {...matches[0],key};
        }).sort((a,b)=>b.start-a.start);
        const file=changes[0]?.file;
        if (!file || !/^(?:\.\/)?[\w-]+\.spec$/.test(file) || changes.some(s=>s.file!==file))
          throw Error("Keep the tuned defaults in one .spec file at the project root.");
        const decoder=new TextDecoder("utf-8",{fatal:true,ignoreBOM:true});
        const bytes=new TextEncoder().encode(files[file]);
        let text="", end=bytes.length;
        for (const s of changes) {
          const field=decoder.decode(bytes.slice(s.start,s.end));
          const literal=field.match(/^([\w-]+\s*:\s*Int\s*=\s*)(\d+)$/);
          if (!literal || !field.startsWith(s.key) || Number(literal[2])!==params[s.key])
            throw Error("Default does not match the live value of "+s.key+".");
          text=literal[1]+best.params[s.key]+decoder.decode(bytes.slice(s.end,end))+text;
          end=s.start;
        }
        text=decoder.decode(bytes.slice(0,end))+text;
        const check=instance();
        const run=evaluate({op:"simulate",system,scenario,files:{...files,[file]:text}},check);
        if (!run.ok || run.measures?.[metric]!==best.value || changes.some(s=>run.params[s.key]!==best.params[s.key]))
          throw Error("The edited source did not reproduce the score.");
        for (const name of new Set([owner,system])) {
          const tests=evaluate({op:"test",system:name},check);
          if (!tests.ok || !tests.scenarios) throw Error("Scenario checks failed in "+name+".");
        }
        self.postMessage({result,change:{file,text,pages:run.state.files,values:run.state.ui_measurements,rules:run.state.ui_rules??[],metric,from}});
      } catch(error) { self.postMessage({error:error.message}); }
    };
  }

  function clearPreview() {
    if (showing) preview(null);
    showing=false;
    toggle.textContent="Preview change";
  }

  let audit, scanError;
  const route=()=>document.getElementById("live-page").value;
  const failures=x=>x.overflow+x.clipped+x.small+x.missing+x.growth+x.outside;
  const regressions=x=>failures(x)+x.smaller+x.farther;
  // Inspect only the final publication. A rule for a named component belongs
  // on every page containing it. An unmatched rule must never silently pass.
  async function approved(job,original,candidate,css="",values=source.values) {
    if (worker!==job) return false;
    const readings=[];
    const rules=source.rules ?? [], unmatched=new Set(rules.map(rule=>rule.key));
    const before=original.read("",readObservation), after=candidate.read(css,readObservation);
    if (!before.length || before.length!==after.length) throw Error("Page coverage changed.");
    for (const [i,{name,w,h,components}] of after.entries()) {
      const base=before[i];
      if (base.name!==name || base.w!==w || base.h!==h) throw Error("Page coverage changed.");
      const baseline=componentMeasures(base.components,source.values), nodes=componentMeasures(components,values);
      const keys=new Set(["*",...baseline.map(n=>n.key),...nodes.map(n=>n.key)]);
      const selected=rules.filter(rule=>keys.has(rule.key));
      for (const rule of selected) unmatched.delete(rule.key);
      const {regressions,comparisons}=await inspectUI({nodes,baseline,rules:selected,compare:true});
      if (worker!==job) return false;
      if (regressions.length) {
        status("unchanged","Inspector rejected "+name+" at "+w+" × "+h+" · "+
          "Regression on "+regressions[0]+". Nothing saved.");
        return false;
      }
      const pairs=new Map();
      for (const [id,key] of base.sites) {
        if (after[i].sites.get(id)===key && Object.hasOwn(comparisons,key))
          pairs.set(id,comparisons[key]);
      }
      if (!pairs.has("")) throw Error("Missing page comparison.");
      readings.push({name,w,h,pairs});
    }
    if (unmatched.size) throw Error("No matching component for a UI rule.");
    return readings;
  }
  let capture;
  async function pictures(change,target=source.target,width) {
    const name=route(), id=capture={};
    const [before,after]=await Promise.all([source.pages,change.pages].map(p=>captureProjection(p,name,source.sizes)));
    if (name!==route() || review!==change || id!==capture) return;
    const selector=get("route"), live=document.getElementById("live-page");
    selector.replaceChildren(...Array.from(live.options,o=>new Option(o.text,o.value)));
    selector.value=name;
    selector.onchange=()=>{
      live.value=selector.value;
      live.dispatchEvent(new Event("change"));
    };
    get("scope").textContent=entaxisProject.sandbox ?
      "Accept changes the preview in this tab. Undo restores the previous layout." : source.staticReview ?
      "Static preview · Accept saves "+change.file+" in this review only. Replay the browser checks before publishing." :
      "Accept writes "+change.file+" to this project. Undo restores the previous version.";
    if (source.staticReview) {
      const {actionable,exploration}=source.staticReview;
      const evidence=document.createElement("strong");
      evidence.textContent="Original browser run · "+actionable+" actionable"+
        (exploration?" · "+exploration.checked+" / "+exploration.planned+" steps · "+
          exploration.failed+" failed · "+exploration.unsupported+" unsupported":"");
      get("scope").append(evidence);
    }
    compareShots(before,after,target,width,change.readings.filter(r=>r.name===name),source.rules??[]);
    if (width) get("shots").scrollIntoView({block:"start"});
  }
  function inspect(name,id,w) {
    if (!review || panel.dataset.state!=="proposed") return;
    const select=document.getElementById("live-page");
    select.value=name;
    select.onchange();
    get("shots").hidden=true;
    pictures(review,id,w).catch(e=>status("failed",e.message));
  }
  get("evolve").onclick=()=>{
    panel.scrollIntoView({block:"start"});
    search.click();
  };
  search.onclick=async()=>{
    clearPreview();
    review=null;
    get("result").textContent="";
    get("shots").hidden=true;
    get("ranking").replaceChildren();
    get("ranked").hidden=false;
    get("ranked").open=true;
    status("searching","Checking the project and every published page…");
    if (scanError) scan(source);
    const start=performance.now(), job=worker=entaxisWorker(evolutionWorker);
    const simulate=payload=>new Promise((resolve,reject)=>{
      job.onerror=e=>reject(Error(e.message));
      job.onmessage=({data})=>data.error ? reject(Error(data.error)) : resolve(data);
      job.postMessage(payload);
    });
    try {
      deadline=setTimeout(()=>{
        if (worker!==job) return;
        job.terminate();
        worker=null;
        status("failed","Search timed out.");
      },90000);
      const {module,files,policy,live}=entaxisProject;
      const [a,{choices}]=await Promise.all([audit,simulate({module,files,policy,live,owner:document.getElementById("system").textContent})]);
      if(worker!==job) return;
      if(!a) throw scanError || Error("Page measurements unavailable. Retry the search.");
      componentReport(a);
      if (!a.tunable.length) return status("unchanged","No adjustable vertical spacing on visible components.");
      const groups=a.tunable.map(()=>({samples:[]}));
      for(const [i,opt] of choices.entries()){
        status("searching","Measuring "+a.tunable.length+" components together · Pass "+(i+1)+" of "+choices.length+"…");
        await new Promise(requestAnimationFrame);
        if(worker!==job) return;
        const sweep=new Map(a.tunable.map(k=>[k,opt]));
        const trial=i ? a.assess(a.read(a.changes(sweep)),sweep) : a.baseline;
        let improved=0;
        a.tunable.forEach((k,j)=>{
          const s=trial.scores.get(k);
          groups[j].samples.push(s);
          if (s.edits && !regressions(s) && s.height<a.baseline.scores.get(k).height) improved++;
        });
        const li=document.createElement("li");
        li.textContent=(i ? "Spacing −"+opt.gap+" px · Padding −"+opt.padding+" px" : "Current")+
          " → "+trial.page.height+" px · "+improved+" smaller · "+
          trial.page.smaller+" reduced targets · "+trial.page.farther+" farther away · "+failures(trial.page)+" other violations";
        get("ranking").append(li);
      }
      status("searching","Choosing a variant for each component in Entaxis…");
      const {winners}=await simulate({params:{components:groups}});
      if(worker!==job) return;
      const selected=new Map();
      winners.forEach((n,j)=>{if(n) selected.set(a.tunable[j],choices[n]);});
      if(!selected.size) return status("unchanged","No further reduction passed the component checks.");
      status("searching","Checking the combined changes across all pages…");
      const rules=a.changes(selected), combined=a.assess(a.read(rules),selected);
      const improved=[...combined.scores].filter(([k,s])=>s.height<a.baseline.scores.get(k).height).length;
      const pages=[a.baseline.page,combined.page];
      const {passed}=await simulate({params:{pages,improved}});
      if(worker!==job) return;
      if (!passed) return status("unchanged","Combined changes rejected · "+regressions(combined.page)+" regressions. Nothing saved.");
      const readings=await approved(job,a,a,rules);
      if (!readings || worker!==job) return;
      const css=(source.css||"")+"\n/* Entaxis UI · measured spacing */\n"+rules+"\n";
      const change=review={file:"entaxis.ui.css",text:css,original:source.css,css:true,readings,pages:withStyles(source.pages,css)};
      get("result").textContent=improved+" smaller components · "+selected.size+" adjusted directly\n"+
        "Total page height  "+pages[0].height+" → "+pages[1].height+" px · "+Math.round(performance.now()-start)+" ms search\n"+
        "Scroll  "+pages[0].scroll+" → "+pages[1].scroll+" px · Offscreen controls  "+pages[0].offscreen+" → "+pages[1].offscreen+"\n"+
        "No smaller targets or extra scrolling to reach a control."+(entaxisProject.sandbox?"":" Accept saves entaxis.ui.css.");
      const details=document.createElement("details"), summary=document.createElement("summary"), code=document.createElement("pre");
      summary.textContent="Proposed stylesheet";code.textContent=css;
      details.append(summary,code);get("result").append(details);
      await pictures(change);
      if(worker!==job) return;
      componentReport(a,combined,selected,inspect);
      get("ranked").open=false;
      status("proposed",choices.length+" passes · "+combined.page.observations+" views each · No new layout violations in the preview.");
    } catch (e) {
      if(worker===job) status("failed",e.message);
    } finally {
      if(worker===job) {clearTimeout(deadline); job.terminate(); worker=null;}
    }
  };

  function scan(data) {
    scanError=null;
    get("summary").textContent="Measuring published pages…";
    audit?.then(previous=>previous?.close());
    const now=auditApp(data.pages,data.sizes).then(a=>{
      if (audit!==now) {a.close();return null;}
      a.display();
      componentReport(a);
      return a;
    }).catch(error=>{
      if(audit===now) {
        scanError=error;
        get("summary").textContent="";
        status("failed",error.message);
      }
      return null;
    });
    audit=now;
  }
  get("objective").onclick=()=>{
    clearPreview();
    review=null;
    get("result").textContent="";
    get("shots").hidden=get("ranked").hidden=true;
    audit?.then(a=>{if(a) componentReport(a);});
    status("searching","Running "+source.objective+" in Entaxis…");
    const job=worker=entaxisWorker(optimize);
    const fail=message=>{
      if (worker!==job) return;
      clearTimeout(deadline);
      job.terminate();
      status("failed",message);
    };
    deadline=setTimeout(()=>fail("Search timed out."),30000);
    job.onerror=e=>fail(e.message);
    job.onmessage=async({data})=>{
      if (worker!==job) return;
      job.terminate();
      clearTimeout(deadline);
      if (data.error) return fail(data.error);
      const {result:r,change}=data;
      const stats=r.candidates+" variants · "+r.feasible+" feasible";
      get("ranking").replaceChildren(...r.ranking.map(row=>{
        const item=document.createElement("li");
        item.textContent=format(row.params)+" → "+row.value+
          (!row.scenario_ok ? " · Scenario failed" : row.feasible ? "" : " · Outside constraints");
        return item;
      }));
      get("ranked").hidden=!r.ranking.length;
      if (!change) return status("unchanged",stats+" · No eligible improvement.");
      status("searching",stats+" · Checking all pages and viewports…");
      try {
        change.pages=withStyles(change.pages,source.css);
        const baseline=await audit, proposed=await auditApp(change.pages,source.sizes);
        try {
          if (!baseline || proposed.original.length!==baseline.original.length ||
              failures(baseline.assess(proposed.original).page)) throw Error("A page regressed at a tested width.");
          if(change.rules && JSON.stringify(change.rules)!==JSON.stringify(source.rules??[]))
            throw Error("The proposal changes the rules used to evaluate it.");
          change.readings=await approved(job,baseline,proposed,"",change.values??{});
          if (!change.readings || worker!==job) return;
        } finally { proposed.close(); }
        review={...change,original:entaxisProject.files[change.file]};
        await pictures(review);
        if (worker!==job) return;
        const diff=Object.entries(r.best.params).filter(([k,v])=>source.params[k]!==v)
          .map(([k,v])=>k+"  "+source.params[k]+" → "+v).join("   ·   ");
        get("result").textContent=label(change.metric)+"   "+change.from+" → "+r.best.value+unit(change.metric)+
          "\n"+change.file+"   "+diff;
        status("proposed",stats+" · Scenarios passed. Review before saving.");
      } catch (error) { fail(error.message); }
    };
    job.postMessage({project:entaxisProject,objective:source.objective,measures:source.measures,
      params:source.params,owner:document.getElementById("system").textContent});
  };

  toggle.onclick=()=>{
    if (showing) return clearPreview();
    showing=true;
    toggle.textContent="Show current";
    preview(review.pages);
  };

  // A queue receipt alone is not a successful edit. Confirm the exact text
  // on the next checked publication. Both directions use the reviewed base.
  async function save(reverse) {
    const selected=reverse ? restore : review;
    if (!selected || pending || search.disabled) return;
    const {file,text,original}=selected;
    const edit=pending={file,reverse,before:reverse?text:original,after:reverse?original:text};
    clearPreview();
    status("saving","Saving "+file+"…");
    try {
      const hash=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(edit.before));
      const base=edit.before===null ? "none" : Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,"0")).join("");
      if (pending!==edit || panel.dataset.state!=="saving") {
        if (pending===edit) pending=null;
        return;
      }
      const session=entaxisProject.sandbox;
      let job;
      if (session) {
        if (!selected.css || file!=="entaxis.ui.css" || session.css!==edit.before)
          throw Error("Only the reviewed stylesheet can change in this tab.");
        session.css=edit.after;
      } else {
        const response=await fetch("/api/store/write",{method:"POST",headers:{"Content-Type":"application/json"},
          body:JSON.stringify({path:file.replace(/^\.\//,""),...(edit.after===null?{remove:true}:{text:edit.after}),base,by:"entaxis-ui"})});
        job=await response.json();
        if (!response.ok || !job.id) throw Error(job.error || "Edit refused.");
      }
      if (selected.css && !session) {
        const end=performance.now()+8000;
        let receipt;
        do {
          await new Promise(requestAnimationFrame);
          receipt=await fetch("/api/jobs/"+encodeURIComponent(job.id),{cache:"no-store"}).then(r=>r.json());
          if (receipt.status==="refused") throw Error(receipt.reason);
        } while (receipt.status!=="accepted" && performance.now()<end);
        if (receipt.status!=="accepted" || await projectStyles()!==edit.after) throw Error("Could not verify the saved stylesheet.");
      }
      if (selected.css) {
        if (pending!==edit) return;
        apply(edit.after);
        source.css=edit.after;
        source.pages=withStyles(source.pages,edit.after);
        pending=null;
        restore=reverse ? null : selected;
        get("result").textContent="";
        get("shots").hidden=get("ranked").hidden=true;
        scan(source);
        status(reverse?"ready":"accepted",reverse?"Original layout restored.":session?
          "Applied in this tab. Undo or reload to restore the original layout.":source.staticReview?
          "Saved entaxis.ui.css in this review only. Replay it against the original publication.":
          "Accepted · entaxis.ui.css applied across the app.");
        return;
      }
      setTimeout(async()=>{
        if (pending!==edit) return;
        const receipt=await fetch("/api/jobs/"+encodeURIComponent(job.id)).then(r=>r.json()).catch(()=>null);
        if (pending!==edit) return;
        pending=null;
        status("failed",receipt?.reason || "Reload to verify the queued edit.");
      },8000);
    } catch (error) {
      if (pending===edit) { pending=null; status("failed",error.message); }
    }
  }
  accept.onclick=()=>save(false);
  undo.onclick=()=>save(true);
  get("discard").onclick=async()=>{
    if (!review || panel.dataset.state!=="proposed") return;
    clearPreview();
    capture=review=null;
    get("result").replaceChildren();
    get("shots").hidden=get("ranked").hidden=true;
    status("ready","Proposal discarded. No files changed.");
    search.focus();
    const current=audit, baseline=await current;
    if (current===audit && baseline && panel.dataset.state==="ready") componentReport(baseline);
  };

  document.getElementById("live-page").addEventListener("change",()=>{
    if (review && panel.dataset.state==="proposed") {
      get("shots").hidden=true;
      pictures(review).catch(error=>status("failed",error.message));
      return;
    }
    if (!source || pending || !["proposed","searching"].includes(panel.dataset.state)) return;
    worker?.terminate();
    worker=review=null;
    clearTimeout(deadline);
    clearPreview();
    get("result").textContent="";
    get("shots").hidden=get("ranked").hidden=true;
    status("ready","Page changed. Search again to check this page.");
  });
  function invalidate() {
    capture=null;
    worker?.terminate();
    worker=null;
    clearTimeout(deadline);
    clearPreview();
    get("result").textContent="";
    get("shots").hidden=get("ranked").hidden=true;
  }
  window.addEventListener("model-changing",()=>{
    invalidate();
    status("loading","Checking the current source…");
  });
  // Color scheme can change native control sizes as well as paint. Discard
  // proposals scored in the other scheme, while retaining the last undo.
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change",()=>{
    if (!source || panel.hidden || pending || panel.dataset.state==="loading") return;
    invalidate();
    review=null;
    scan(source);
    status("ready","Theme changed. Measuring layouts with the new colors.");
  });
  return data=>{
    source=data;
    panel.hidden=!Object.keys(data.pages).some(key=>key.endsWith(".html"));
    get("objective").hidden=!data.objective;
    get("objective").textContent="Optimize "+(data.objective||"");
    if (!panel.hidden) scan(data);
    get("kpis").textContent=format(data.measures || {});
    const edit=pending;
    pending=null;
    if (edit && entaxisProject.files[edit.file]===edit.after && !edit.reverse) {
      restore=review;
      status("accepted","Accepted · "+edit.file+" rebuilt from the tested source.");
    } else {
      review=restore=null;
      status("ready",edit ? (entaxisProject.files[edit.file]===edit.after ? "Original settings restored." : "Source changed. Search again.") :
        "Evolve UI measures all components together. No selection needed.");
    }
  };
};
