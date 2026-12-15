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
  const replay=document.createElement("dialog");
  replay.id="ui-replay-dialog";
  replay.setAttribute("aria-labelledby","ui-replay-title");
  replay.append(...get("replay-controls").children);
  get("replay-controls").replaceWith(replay);
  const evidence=get("evidence"), verify=get("verify"), verdict=get("verdict"), sample=get("evidence-sample");
  const theme=()=>matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";
  const paired=()=>review && !source.staticReview && !entaxisProject.sandbox;
  const digest=async text=>{
    if (text===null) return null;
    const bytes=await crypto.subtle.digest("SHA-256",typeof text==="string"?new TextEncoder().encode(text):text);
    return Array.from(new Uint8Array(bytes),n=>n.toString(16).padStart(2,"0")).join("");
  };
  let check, published;
  const gesture={
    tab:"Switch tabs and check the panel",focus:"Focus the control and check its description",
    disclosure:"Press Enter to open and close the disclosure",fragment:"Press Enter and check the destination",
    choice:"Select a radio option with the arrow keys and restore the selection",
    choose:"Change the selection and restore it with the arrow keys",
    spin:"Adjust the number and restore it with the arrow keys",
    edit:"Insert a space and delete it with Backspace",
    play:"Press Enter to play, check progress and pause",
    advance:"Press Enter and check one step of progress",
    restart:"Advance one step, restart and check the initial position",
    refresh:"Press Enter and check that the update finishes",
    reset:"Edit the field, reset and check the original text",
    download:"Press Enter and compare the saved file with the editor"
  };

  // The host runs the pinned observer through Core. Only a completed observation
  // can unlock a write. Subscribe before checking the job to cover a fast exit.
  async function observe(request) {
    const body=JSON.stringify({...request,colorScheme:theme()});
    const args=["--no-stdlib","-w",entaxisProject.verification,"observe","entaxis-ui-browser/Verify",
      "--param","request="+JSON.stringify(body)];
    const response=await fetch("/api/jobs",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify({by:"entaxis-ui",args})});
    if (!response.ok) throw Error("The project queue refused the browser check.");
    const {id}=await response.json();
    if (!id) throw Error("Missing browser job.");
    const events=new EventSource("/api/events");
    let timer;
    try {
      return await new Promise((resolve,reject)=>{
        timer=setTimeout(()=>reject(Error("Browser check expired. No approval was issued.")),600000);
        const finish=async()=>{
          try {
            const job=await fetch("/api/jobs/"+encodeURIComponent(id),{cache:"no-store"}).then(r=>r.json());
            if (["queued","running"].includes(job.status)) {
              if (!request.inspect && ["checking","saving"].includes(panel.dataset.state))
                verdict.textContent=job.status==="queued"?"Browser run queued…":
                  "Chromium is replaying "+(request.params || request.delta?"both builds":"the build")+
                  " at four sizes · "+Math.round(job.run_ms/1000)+" s elapsed";
              return;
            }
            if (job.status!=="done") throw Error("Browser check unavailable. Check entaxis-ui-browser, Playwright and the project build. See job "+id+".");
            const receipt=JSON.parse(job.out);
            if (receipt.params.request!==body || receipt.system!=="entaxis-ui-browser/Verify") throw Error("Unrelated job.");
            resolve(JSON.parse(receipt.state.report));
          } catch (error) { reject(error); }
        };
        events.addEventListener("hello",finish);
        events.addEventListener("activity",e=>{
          const event=JSON.parse(e.data);
          if (event.job===id && event.event==="end") finish();
        });
        events.addEventListener("heartbeat",finish);
      });
    } finally { clearTimeout(timer); events.close(); }
  }

  const interactions=get("stateful"),runInteractions=get("run-stateful"),repeat=get("replay-stateful");
  const progress=get("stateful-status"),results=get("stateful-results");
  let active,last;
  function resetInteractions(enabled) {
    active=last=null;
    interactions.hidden=!enabled;
    interactions.dataset.state="ready";
    runInteractions.disabled=false;
    repeat.disabled=true;
    progress.textContent="Check model witnesses, keyboard interactions and readback in a fresh browser.";
    results.replaceChildren();
  }
  function showInteractions(receipt,again) {
    const {samples,failures,build,passed,states,paths,keyboard,refused,witnesses,pending,bounds}=receipt;
    const screen=receipt.target==="screen";
    interactions.dataset.state=passed?"passed":"blocked";
    progress.textContent=(again?"Replay":"Run")+" · "+(passed?"Passed":"Blocked")+" · "+build.slice(0,10)+
      (pending?" · "+pending+" pending":"");
    results.replaceChildren();
    function line(text) {
      const row=document.createElement("p");
      row.textContent=text;
      results.append(row);
      return row;
    }
    for (const {component,reason,file,line:at,owner} of failures) {
      const label=reason==="undersized-target"?"Increase the target to at least 44 × 44 px":reason.replaceAll("-"," ");
      const problem=line(component+" · "+label+" · "+file+":"+at);
      if (owner) appendOwnerLink(problem,owner);
    }
    const coverage=receipt.coverage;
    if (coverage) line(coverage.discovered+(coverage.discovered===1?" site":" sites")+" · "+coverage.modeled+" modeled · "+
      coverage.exercised+" exercised · "+coverage.verified+" independently verified · "+coverage.pending+" pending");
    if (receipt.target==="application") {
      line(receipt.forms+" forms · "+paths+" trials planned · "+witnesses+" derived scenarios");
      line("Writes require a disposable owner. This run never submits to the preview.");
      for (const site of coverage?.sites??[]) line(site.key+" · "+site.kind+" · "+site.status);
    }
    if (receipt.screens) {
      for (const [i,view] of receipt.screens.entries())
        line("Screen "+(i+1)+" · "+view.states+" states · "+view.witnesses+" derived scenarios · "+view.keyboard+" keyboard paths");
    }
    if (!samples.length) return;
    if (!receipt.screens) line((screen?"Screen model":"Inline submission model")+" · "+states+" states · "+witnesses+
      " derived scenarios · depth "+bounds.depth+
      (screen?" · "+receipt.walks+" walks · seed "+receipt.seed:""));
    if (screen && !receipt.screens) {
      const row=line(paths+" paths per viewport · "+keyboard+" keyboard paths · "+(paths-keyboard)+
        " unchanged selections with no keyboard event · "+refused+" model refusals ");
      if (receipt.owner) appendOwnerLink(row,receipt.owner);
      const trace=document.createElement("details"),summary=document.createElement("summary"),list=document.createElement("ul");
      trace.className="keyboard-trace";
      summary.textContent="Keyboard paths by control position";
      for (const {index,state,controls} of receipt.trace) {
        const item=document.createElement("li");
        item.textContent="Path "+(index+1)+" · "+controls.map(c=>c.kind+" "+(c.at+1)).join(" → ")+" · State "+state;
        list.append(item);
      }
      trace.append(summary,list);
      results.append(trace);
    } else if (receipt.target==="served") {
      line("Disposable service · "+keyboard+" keyboard submissions · "+refused+" refused · "+
        receipt.accepted+" accepted"+(receipt.readback && receipt.restarted?" · Fresh read matched after restart":""));
    }
    const reach=v=>v.reach==null?"unavailable":(v.before==null?"":v.before+" → ")+v.reach+" px";
    for (const s of samples) {
      const model=receipt.screens?.[s.screen]??receipt;
      const title=(receipt.screens?"Screen "+(s.screen+1)+" · ":"")+s.width+" × "+s.height+
        " · "+s.checked+(s.states?" keyboard paths":" components")+" · "+s.failed+(s.states?" failed states":" failed");
      if (!s.states) {line(title);continue;}
      const detail=document.createElement("details"),summary=document.createElement("summary"),list=document.createElement("ul");
      detail.className="state-checks";
      summary.textContent=title+" · "+s.states.length+" states";
      detail.open=s.failed>0;
      for (const v of s.states) {
        const item=document.createElement("li");
        item.textContent="State "+v.state+" · "+(v.passed?"Passed":"Blocked")+" · "+v.tested+
          " checks · "+v.visits+" visits · Peak reach "+reach(v)+
          (v.regressions?" · "+v.regressions+" regressions":"");
        list.append(item);
      }
      detail.append(summary,list);
      results.append(detail);
      if (!s.walks?.length || !model.walkTrace) continue;
      const walks=document.createElement("details"),heading=document.createElement("summary");
      walks.className="walk-evidence";
      const count=s.walks.reduce((n,w)=>n+w.steps,0);
      const failures=s.walks.filter(w=>!w.passed).length;
      heading.textContent=s.width+" × "+s.height+" · "+s.walks.length+" browser walks · "+count+
        " steps · "+failures+" failed walks · Seed "+model.seed;
      walks.open=failures>0;
      walks.append(heading);
      for (const [i,w] of s.walks.entries()) {
        const path=document.createElement("details"),label=document.createElement("summary");
        const trace=document.createElement("ol");
        label.textContent="Walk "+(i+1)+" · "+(w.passed?"Passed":"Blocked at step "+(w.failed[0]+1))+
          " · "+w.states+" states · "+w.tested+" checks · Peak reach "+reach(w);
        path.open=!w.passed;
        for (const [j,step] of model.walkTrace[i].entries()) {
          const item=document.createElement("li");
          item.textContent=step.kind+" "+(step.at+1)+" → State "+step.state+(w.failed.includes(j)?" · Failed":"");
          trace.append(item);
        }
        path.append(label,trace);
        walks.append(path);
      }
      results.append(walks);
    }
  }
  async function runStateful(again) {
    if (active || interactions.hidden || (again && !last)) return;
    const job=active={};
    runInteractions.disabled=repeat.disabled=true;
    interactions.dataset.state="running";
    progress.textContent="Checking the model and replaying interactions in Chromium…";
    results.replaceChildren();
    try {
      const proof=await observe({stateful:true,replay:again?last:undefined});
      if (job!==active) return;
      if (proof.format!=="entaxis-ui/stateful/1" || proof.colorScheme!==theme() ||
          !/^[0-9a-f]{64}$/.test(proof.build) || again && last!==proof.build)
        throw Error("The project changed. Run interactions again.");
      last=proof.build;
      showInteractions(proof,again);
    } catch (error) {
      if (job!==active) return;
      last=null;
      interactions.dataset.state="blocked";
      progress.textContent=error.message;
    } finally {
      if (job===active) {
        active=null;
        runInteractions.disabled=false;
        repeat.disabled=!last;
      }
    }
  }
  runInteractions.onclick=()=>runStateful(false);
  repeat.onclick=()=>runStateful(true);

  const problems=s=>s.actionable || s.steps.length!==s.planned || s.steps.some(a=>a.violations) ||
    s.regressions?.length || s.affected?.some(a=>!a.supported) || s.layoutLoss;
  const blocked=s=>problems(s) || s.candidate && problems(s.candidate);
  function showEvidence(proof,origin) {
    const {totals,samples}=proof;
    if (proof.stateful && !interactions.hidden) showInteractions(proof.stateful,false);
    const report=(row,actionable)=>row.checked+"/"+row.planned+" keyboard checks · "+row.failed+
      " failed · "+row.unsupported+" unsupported · "+actionable+" actionable";
    const both=samples.some(row=>row.candidate);
    const heading={published:"Published build",local:"Current build",saved:"Saved and replayed",proposal:"Before and after"}[origin];
    evidence.dataset.origin=origin;
    evidence.dataset.passed=proof.passed;
    verdict.textContent=heading+" · "+(proof.passed?"Passed":"Blocked")+" · "+samples.length+" views · "+
      report(totals.exploration,totals.actionable)+
      (both?" → "+report(totals.candidateExploration,totals.candidateActionable)+
        " · "+totals.regressions+" regressions · "+totals.unverified+" changed without a check":"")+
      (proof.cleanBuildMs!==undefined?" · Clean build "+proof.cleanBuildMs+" ms":"")+
      " · "+proof.colorScheme+" · "+proof.build.slice(0,10);
    const omitted=new Set(samples.filter(blocked).map(s=>s.path.slice(1)));
    const refine=get("refine");
    refine.hidden=origin!=="proposal" || !review?.css || proof.passed || !omitted.size ||
      samples.every(s=>omitted.has(s.path.slice(1))) || samples.some(problems);
    refine.textContent="Retry without edits to "+[...omitted].join(", ");
    refine.onclick=()=>propose(new Set([...review.omitted,...omitted]));
    const selected=sample.value;
    sample.replaceChildren(...samples.map(s=>{
      const folio=s.path.slice(1);
      const heldOut=both && !(source.sizes??projectionSizes).some(([w,h])=>w===s.width && h===s.height);
      return new Option((blocked(s)?"⚠ ":"")+folio+" · "+s.width+" × "+s.height+
        (heldOut?" · Held out of search":""),folio+"@"+s.width);
    }));
    if (Array.from(sample.options).some(o=>o.value===selected)) sample.value=selected;
    if (!proof.passed && !blocked(samples[sample.selectedIndex]))
      sample.selectedIndex=Math.max(0,samples.findIndex(blocked));
    get("replay").hidden=origin!=="published";
    sample.onchange=()=>{
      const s=samples[sample.selectedIndex], after=s.candidate, page=s.path.slice(1);
      const cards=get("kpi-pair");
      cards.replaceChildren();
      for (const [label,key,unit] of [["Body height","bodyPx","px"],["Scroll","scrollPx","px"],
        ["Arrival (one run)","elapsedMs","ms"],["Load","loadMs","ms"],["First paint","firstPaintMs","ms"],["Actionable","actionable",""]]) {
        const card=document.createElement("div"),value=document.createElement("strong");
        value.textContent=(s[key]??"—")+(after?" → "+(after[key]??"—"):"")+" "+unit;
        card.append(label,value);cards.append(card);
      }
      if (after?.screen) {
        const card=document.createElement("div"),value=document.createElement("strong");
        value.textContent=s.screen===after.screen?"Unchanged":"Changed";
        card.append(origin==="saved"?"Viewport pixels at proposal":"Viewport pixels",value);cards.append(card);
      }
      const template=document.createElement("template");
      template.innerHTML=source.pages[page];
      const nodes=template.content.querySelectorAll("[id],[data-eui-id]");
      const locate=(line,i)=>{
        const site=nodes[i] && projectionSite(nodes[i]);
        if (!site) return;
        line.append(" · "+site.label+" ");
        appendSourceLink(line,page,site.id);
      };
      const list=get("witnesses");
      get("coverage").textContent=s.steps.length+" keyboard checks · "+s.gaps.length+" unsupported · "+
        (s.planned-s.steps.length)+" unvisited"+(after?" · "+after.affected.length+" changed controls":"");
      list.replaceChildren();
      const before=[...s.steps,...s.gaps], sites=new Map(before.map(step=>[step.site,step]));
      for (const step of [...after?.steps??[],...after?.gaps??[],...after?.affected??[]])
        if (!sites.has(step.site)) sites.set(step.site,step);
      for (const step of sites.values()) {
        const line=document.createElement("li"), next=after?.steps.find(a=>a.site===step.site && a.kind===step.kind);
        const change=after?.affected.find(a=>a.site===step.site);
        line.textContent="Control "+step.site+" · "+(gesture[step.kind]||"Unsupported")+
          (change && !change.supported?" · Changed without a check":!step.kind?"":step.violations || (after && (!next || next.violations))?
          " · Failed":after && before.includes(step)?" · Passed twice":" · Passed");
        if (change?.stage) {
          const size=box=>box?box.join(" × ")+" px":"No box";
          line.append(" · "+(change.stage==="arrival"?"Changed on arrival":
            (change.stage==="focus"?"Changed on focus at control ":"Changed during replay of control ")+change.trigger)+
            " · "+size(change.before)+" → "+size(change.after));
        }
        locate(line,step.owner);
        list.append(line);
      }
      for (const [stage,rows] of [["Original",s.findings],["Proposed",after?.findings]]) for (const item of rows??[]) {
        const row=document.createElement("li");
        row.textContent=stage+" · "+item.measure+" "+item.value;
        locate(row,item.owner);
        list.append(row);
      }
      if (after) for (const key of after.regressions) {
        const row=document.createElement("li");
        row.textContent="Regression · "+key;
        list.append(row);
      }
      get("replay").onclick=async()=>{
        if (!await matches(proof) || evidence.dataset.origin!=="published") return resetEvidence();
        const frame=document.createElement("iframe");
        frame.id="ui-browser-frame";
        frame.title="Replay "+page;
        frame.setAttribute("sandbox","allow-scripts allow-same-origin");
        frame.width=s.width;frame.height=s.height;
        frame.src=page;
        get("replay-host").replaceChildren(frame);
        get("guidance").textContent=page+" · "+s.width+" × "+s.height+" · "+
          ([...new Set(s.steps.map(step=>gesture[step.kind]))].join(". ")||"Inspect this page manually")+
          ". Manual replay does not change the recorded result.";
        get("replay-dialog").showModal();
      };
    };
    sample.onchange();
    get("measured").hidden=false;
  }
  get("replay-close").onclick=()=>get("replay-dialog").close();
  get("replay-dialog").onclose=()=>get("replay-host").replaceChildren();

  async function matches(proof) {
    try {
      if (!Array.isArray(proof.assets) || proof.build!==await digest(JSON.stringify(proof.assets)) ||
        proof.version!=="sha256:"+await digest(JSON.stringify(entaxisProject.files)) ||
        proof.sheet!==await digest(entaxisProject.sandbox.css)) return false;
      const assets=new Map(proof.assets);
      if (!proof.samples.every(s=>assets.has(s.path.slice(1)))) return false;
      return (await Promise.all(proof.assets.map(async ([name,hash])=>{
        if (!/^[\w.-]+$/.test(name) || name.startsWith(".")) return false;
        const file=await fetch(name,{cache:"no-cache"});
        return file.ok && await digest(await file.arrayBuffer())===hash;
      }))).every(Boolean);
    } catch { return false; }
  }
  function resetEvidence() {
    check=null;
    published=null;
    get("refine").hidden=true;
    const session=entaxisProject.sandbox;
    evidence.hidden=!!source.staticReview || (!session && !entaxisProject.verification);
    verify.hidden=!!session;
    get("measured").hidden=true;
    delete evidence.dataset.origin;
    delete evidence.dataset.passed;
    const proof=session?.proof;
    if (session) {
      verdict.textContent="This preview has no matching published evidence.";
      if (proof?.version && proof.version===session.version && proof.format==="entaxis-ui/browser-proof/1" &&
          proof.samples?.length && proof.samples.every(s=>/^\/[\w.-]+\.html$/.test(s.path) && Object.hasOwn(source.pages,s.path.slice(1)))) {
        const key=published={};
        matches(proof).then(ok=>{
          if (published!==key) return;
          if (ok) showEvidence(proof,"published");
          else evidence.dataset.origin="mismatch";
        });
      }
    } else {
      verdict.textContent="Replay keyboard actions in Chromium at 320, 390, 768 and 1280 px.";
    }
  }

  verify.onclick=async()=>{
    if (check || pending || search.disabled) return;
    const change=paired()?review:null, key=check={};
    if (change) {
      delete change.proof;
      describePreview(change);
    }
    get("refine").hidden=true;
    get("measured").hidden=true;
    delete evidence.dataset.passed;
    status("checking",change?"Replaying current and proposed pages…":"Replaying the published pages…");
    verdict.textContent="Checking every page at four sizes in an isolated browser…";
    try {
      const proof=await observe({base:await digest(source.css),params:change?.params,
        delta:change?.css?change.text.slice(source.css?.length||0):undefined});
      if (key!==check) return;
      if (proof.format!=="entaxis-ui/browser-proof/1" || !proof.samples?.length || proof.colorScheme!==theme() ||
          (change && !proof.proposed)) throw Error("Incomplete browser evidence.");
      showEvidence(proof,change?"proposal":"local");
      if (proof.passed && change) change.proof=proof;
      if (change?.proof) describePreview(change);
      status(change?"proposed":"ready",proof.passed?(change?"Verified · Review the diff before saving.":"Browser checks passed."):
        "Checks blocked this run. Review the affected pages.");
    } catch (error) {
      if (key!==check) return;
      verdict.textContent=error.message;
      status(change?"proposed":"ready","No browser approval issued.");
    } finally { if (key===check) check=null; }
  };
  function status(state,message) {
    panel.dataset.state=state;
    get("search-status").textContent=message;
    search.disabled=["searching","saving","loading","checking"].includes(state);
    get("evolve").disabled=search.disabled || panel.hidden;
    get("objective").disabled=search.disabled;
    accept.hidden=toggle.hidden=get("discard").hidden=state!=="proposed";
    verify.disabled=search.disabled || (state==="proposed" && !paired());
    verify.textContent=state==="proposed" && paired()?"Verify change":"Run keyboard checks";
    accept.disabled=!!paired() && !review.proof?.passed;
    accept.textContent=entaxisProject.sandbox?"Try in this tab":source?.staticReview?"Save draft":"Accept";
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
        const chosen=Object.fromEntries(changes.map(s=>[s.key,best.params[s.key]]));
        self.postMessage({result,change:{file,text,params:chosen,pages:run.state.files,values:run.state.ui_measurements,rules:run.state.ui_rules??[],metric,from}});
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
  function describePreview(change) {
    const action=entaxisProject.sandbox ?
      "Try a local preview in this tab. The published evidence covers the original only." : source.staticReview ?
      "Save a draft in this review only. Replay the browser checks before publishing." :
      (change.proof?.passed?"Browser checks passed. ":"Verify this change first. ")+
      "Accept writes "+change.file+". Undo restores the previous version.";
    get("scope").textContent="These images show a script-free layout preview. Browser evidence covers live interactions. "+action;
    if (source.staticReview) {
      const {actionable,exploration}=source.staticReview;
      const evidence=document.createElement("strong");
      evidence.textContent="Original browser run · "+actionable+" actionable"+
        (exploration?" · "+exploration.checked+" / "+exploration.planned+" steps · "+
          exploration.failed+" failed · "+exploration.unsupported+" unsupported":"");
      get("scope").append(evidence);
    }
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
    describePreview(change);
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
  search.onclick=()=>propose(new Set());
  async function propose(omitted) {
    clearPreview();
    review=null;
    resetEvidence();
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
      winners.forEach((n,j)=>{
        if(n && !omitted.has(a.tunable[j].split("\n")[0])) selected.set(a.tunable[j],choices[n]);
      });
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
      const change=review={file:"entaxis.ui.css",text:css,original:source.css,css:true,readings,omitted,pages:withStyles(source.pages,css)};
      get("result").textContent=improved+" smaller components · "+selected.size+" adjusted directly\n"+
        "Total page height  "+pages[0].height+" → "+pages[1].height+" px · "+Math.round(performance.now()-start)+" ms search\n"+
        "Scroll  "+pages[0].scroll+" → "+pages[1].scroll+" px · Offscreen controls  "+pages[0].offscreen+" → "+pages[1].offscreen+"\n"+
        "No smaller targets or extra scrolling in the preview."+
        (omitted.size?"\nUnchanged pages · "+[...omitted].join(", "):"");
      const details=document.createElement("details"), summary=document.createElement("summary"), code=document.createElement("pre");
      summary.textContent="Proposed stylesheet";code.textContent=css;
      details.append(summary,code);get("result").append(details);
      const diff=document.createElement("details"), heading=document.createElement("summary"), lines=document.createElement("pre");
      heading.textContent="Diff · "+change.file;
      lines.textContent=css.slice(change.original?.length||0).trimEnd().split("\n").map(line=>"+ "+line).join("\n");
      diff.append(heading,lines);get("result").append(diff);
      await pictures(change);
      if(worker!==job) return;
      componentReport(a,combined,selected,inspect);
      get("ranked").open=false;
      status("proposed",choices.length+" passes · "+combined.page.observations+" views each · No new layout violations in the preview.");
      if (omitted.size) verify.click();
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
    resetEvidence();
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
  async function recheck(edit,expected) {
    status("saving","Saved. Rebuilding and replaying the saved pages…");
    const proof=await observe({base:await digest(source.css)});
    if (pending!==edit || panel.dataset.state!=="saving") return false;
    const witness=step=>[step.site,step.component,step.owner,step.kind,step.target,step.violations];
    const evidenceKey=s=>JSON.stringify([s.bodyPx,s.scrollPx,s.planned,s.steps.map(witness),s.gaps.map(witness)]);
    const matches=proof.samples.length===expected.samples.length && proof.samples.every((row,i)=>{
      const prior=expected.samples[i];
      return row.path===prior.path && row.width===prior.width && row.height===prior.height &&
        evidenceKey(row)===evidenceKey(prior.candidate);
    });
    if (!proof.passed || !matches || proof.build!==expected.proposed || proof.colorScheme!==expected.colorScheme ||
        proof.stateful?.build!==expected.stateful?.proposed) {
      showEvidence({...proof,passed:false},"saved");
      throw Error("The saved build did not match the proposal. Undo is available.");
    }
    showEvidence({...expected,build:proof.build,samples:expected.samples.map((row,i)=>({
      ...row,candidate:{...row.candidate,...proof.samples[i],screen:row.candidate.screen}
    }))},"saved");
    return true;
  }
  async function save(reverse) {
    const selected=reverse ? restore : review;
    if (!selected || pending || search.disabled || (!reverse && accept.disabled)) return;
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
      if (!reverse && paired()) {
        const fresh=await observe({inspect:true});
        if (pending!==edit || panel.dataset.state!=="saving") return;
        if (fresh.build!==selected.proof.build || fresh.stateful!==selected.proof.stateful?.build ||
            theme()!==selected.proof.colorScheme)
          throw Error("The project changed. Search and verify again.");
      }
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
        restore=reverse ? null : selected;
        review=null;
        get("result").textContent="";
        get("shots").hidden=get("ranked").hidden=true;
        scan(source);
        resetEvidence();
        if (!reverse && selected.proof && !await recheck(edit,selected.proof)) return;
        pending=null;
        status(reverse?"ready":"accepted",reverse?"Original layout restored.":session?
          "Applied in this tab. Undo or reload to restore the original layout.":source.staticReview?
          "Saved entaxis.ui.css in this review only. Replay it against the original publication.":
          "Accepted · entaxis.ui.css applied across the app.");
        return;
      }
      setTimeout(async()=>{
        if (pending!==edit || edit.rebuilt) return;
        const receipt=await fetch("/api/jobs/"+encodeURIComponent(job.id)).then(r=>r.json()).catch(()=>null);
        if (pending!==edit || edit.rebuilt) return;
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
    resetEvidence();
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
    check=null;
    published=null;
    get("measured").hidden=true;
    capture=null;
    worker?.terminate();
    worker=null;
    clearTimeout(deadline);
    clearPreview();
    get("result").textContent="";
    get("shots").hidden=get("ranked").hidden=true;
  }
  window.addEventListener("model-changing",()=>{
    resetInteractions(false);
    invalidate();
    status("loading","Checking the current source…");
  });
  // Color scheme can change native control sizes as well as paint. Discard
  // proposals scored in the other scheme, while retaining the last undo.
  matchMedia("(prefers-color-scheme: dark)").addEventListener("change",()=>{
    if (!interactions.hidden) resetInteractions(true);
    if (!source || panel.hidden || pending || panel.dataset.state==="loading") return;
    invalidate();
    review=null;
    scan(source);
    resetEvidence();
    status("ready","Theme changed. Measuring layouts with the new colors.");
  });
  return async data=>{
    source=data;
    resetInteractions(data.stateful);
    resetEvidence();
    panel.hidden=!Object.keys(data.pages).some(key=>key.endsWith(".html"));
    get("objective").hidden=!data.objective;
    get("objective").textContent="Optimize "+(data.objective||"");
    if (!panel.hidden) scan(data);
    get("kpis").textContent=format(data.measures || {});
    const edit=pending;
    if (edit && !edit.rebuilt && entaxisProject.files[edit.file]===edit.after && !edit.reverse) {
      edit.rebuilt=true;
      restore=review;
      review=null;
      try {
        if (!await recheck(edit,restore.proof)) return;
      } catch (error) {
        if (pending===edit) {pending=null;status("failed",error.message);}
        return;
      }
      pending=null;
      status("accepted","Accepted · "+edit.file+" rebuilt from the tested source.");
    } else {
      pending=null;
      review=restore=null;
      status("ready",edit ? (entaxisProject.files[edit.file]===edit.after ? "Original settings restored." : "Source changed. Search again.") :
        "Evolve UI measures all components together. No selection needed.");
    }
  };
};
