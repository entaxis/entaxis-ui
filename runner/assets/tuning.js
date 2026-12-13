// Entaxis owns the search, checks and source spans. The host compares the
// rendered pages and can only replace the integer defaults tested below.
globalThis.setupTuning = function setupTuning(preview) {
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
    accept.hidden=toggle.hidden=state!=="proposed";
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
        self.postMessage({result,change:{file,text,pages:run.state.files,metric,from}});
      } catch(error) { self.postMessage({error:error.message}); }
    };
  }

  function clearPreview() {
    if (showing) preview(null);
    showing=false;
    toggle.textContent="Preview change";
  }

  search.onclick=()=>{
    clearPreview();
    review=null;
    get("result").textContent="";
    get("shots").hidden=get("ranked").hidden=true;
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
      const name=document.getElementById("live-page").value;
      status("searching",stats+" · Checking "+name+" at three widths…");
      try {
        const [before,after]=await Promise.all([captureProjection(source.pages,name),captureProjection(change.pages,name)]);
        if (worker!==job) return;
        compareShots(before,after,source.target);
        const diff=Object.entries(r.best.params).filter(([k,v])=>source.params[k]!==v)
          .map(([k,v])=>k+"  "+source.params[k]+" → "+v).join("   ·   ");
        const readings=[390,768,1280].map((w,i)=>w+" wide   "+before[i].height+" → "+after[i].height).join("   ·   ");
        get("result").textContent=label(change.metric)+"   "+change.from+" → "+r.best.value+unit(change.metric)+
          "\n"+change.file+"   "+diff+"\n"+name+" height in px   ·   "+readings;
        review={...change,original:entaxisProject.files[change.file]};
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
      const base=Array.from(new Uint8Array(hash),n=>n.toString(16).padStart(2,"0")).join("");
      if (pending!==edit || panel.dataset.state!=="saving") {
        if (pending===edit) pending=null;
        return;
      }
      const response=await fetch("/api/store/write",{method:"POST",headers:{"Content-Type":"application/json"},
        body:JSON.stringify({path:file.replace(/^\.\//,""),text:edit.after,base,by:"entaxis-ui"})});
      const job=await response.json();
      if (!response.ok || !job.id) throw Error(job.error || "Edit refused.");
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

  document.getElementById("live-page").addEventListener("change",()=>{
    if (!source || pending || !["proposed","searching"].includes(panel.dataset.state)) return;
    worker?.terminate();
    worker=review=null;
    clearTimeout(deadline);
    clearPreview();
    get("result").textContent="";
    get("shots").hidden=get("ranked").hidden=true;
    status("ready","Page changed. Search again to check this page.");
  });
  window.addEventListener("model-changing",()=>{
    worker?.terminate();
    worker=null;
    clearTimeout(deadline);
    clearPreview();
    status("loading","Checking the current source…");
    get("result").textContent="";
    get("shots").hidden=get("ranked").hidden=true;
  });
  return data=>{
    source=data;
    panel.hidden=!data.objective || !Object.keys(data.pages).some(key=>key.endsWith(".html"));
    get("kpis").textContent=format(data.measures || {});
    const edit=pending;
    pending=null;
    if (edit && entaxisProject.files[edit.file]===edit.after && !edit.reverse) {
      restore=review;
      status("accepted","Accepted · "+edit.file+" rebuilt from the tested source.");
    } else {
      review=restore=null;
      status("ready",edit ? (entaxisProject.files[edit.file]===edit.after ? "Original settings restored." : "Source changed. Search again.") :
        "Current settings · "+(data.objective || ""));
    }
  };
};
