// The page never executes project code in the DOM. Entaxis evaluates and checks
// the selected scenario inside a worker with no host bindings.
(() => {
  "use strict";
  function simulator({load, instance, evaluate}) {
    let files;
    self.onmessage = async ({data}) => {
      try {
        if (data.project) {
          files = data.project.files;
          await load(data.project.module);
          self.postMessage({ready:true});
          return;
        }
        if (data.listings) {
          const listings = {};
          for (const [id,text] of Object.entries(data.listings)) {
            const result = evaluate({op:"tokens",text});
            if (result.tokens) listings[id] = result.tokens;
          }
          self.postMessage({listings,revision:data.revision});
          return;
        }
        if (data.explore) {
          self.postMessage({sample:evaluate({op:"explore",system:data.system,files,...data.explore})});
          return;
        }
        const start = performance.now();
        const run = evaluate({
          op:"simulate",system:data.system,scenario:data.name,trace:true,files
        },instance());
        self.postMessage({run,ms:performance.now()-start});
      } catch (error) {
        self.postMessage({error:error.message});
      }
    };
  }

  const get = id => document.getElementById(id);
  const write = (id,text) => { get(id).textContent = text; };
  const host = get("runner");
  let cases = [...get("cases").querySelectorAll("button")];
  const system = get("system").textContent;
  const reports = new Map();
  const duration = ms => ms.toFixed(1) + " ms";
  let selected, current, position, worker, revision = 0, pending, busy = false, batch = 0;
  let script, watchdog;
  const nextFrame = () => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
  const showLoad = () => {
    const timing = performance.getEntriesByType("navigation")[0];
    const elapsed = timing?.loadEventEnd;
    write("load-time", elapsed > 0 ? duration(elapsed) : "Unavailable");
  };
  window.addEventListener("load", () => requestAnimationFrame(showLoad), {once:true});

  // The interpreter and project sources are separate from the initial catalog.
  async function connect(token) {
    if (worker) return;
    if (!script && !globalThis.entaxisProject) {
      script = new Promise((resolve,reject) => {
        const tag = document.createElement("script");
        tag.src = "project.js";
        tag.onload = resolve;
        tag.onerror = () => {
          script = null;
          tag.remove();
          reject(Error("Cannot load this project. Rebuild the test UI."));
        };
        document.head.append(tag);
      });
    }
    const start = performance.now();
    await script;
    if (token !== batch) return;
    const channel = entaxisWorker(simulator);
    worker = channel;
    channel.onmessage = ({data}) => {
      if (worker !== channel) return;
      if (data.listings) {
        if (revision === data.revision) decorate(data.listings);
        return;
      }
      clearTimeout(watchdog);
      if (data.error) disconnect(data.error);
      else {
        const job = pending;
        pending = null;
        job?.resolve(data);
      }
    };
    channel.onerror = event => {
      if (worker === channel) disconnect(event.message || "The interpreter stopped.");
    };
    const {module,files}=globalThis.entaxisProject;
    await request({project:{module,files}});
    write("boot-time",duration(performance.now()-start));
  }

  function request(data) {
    return new Promise((resolve,reject) => {
      pending = {resolve,reject};
      watchdog = setTimeout(()=>disconnect("The interpreter timed out. Run again to retry."),30000);
      worker.postMessage(data);
    });
  }

  function disconnect(message) {
    clearTimeout(watchdog);
    worker?.terminate();
    worker = null;
    pending?.reject(Error(message));
    pending = null;
  }

  globalThis.decorateCode=function decorateCode(node,tokens) {
    const styles = {string:"literal",number:"number",keyword:"keyword",type:"type",comment:"comment"};
    const text = node.textContent;
    const parts = document.createDocumentFragment();
    let offset = 0;
    for (let i=0;i<tokens.length;i++) {
      const t = tokens[i], start = text.indexOf(t.text,offset);
      if (start < 0) break;
      parts.append(text.slice(offset,start));
      const span = document.createElement("span");
      span.className = tokens[i+1]?.text === ":" ? "prop" : styles[t.class] || "";
      span.textContent = t.text;
      parts.append(span);
      offset = start+t.text.length;
    }
    parts.append(text.slice(offset));
    if (parts.textContent === text) node.replaceChildren(parts);
  };

  function decorate(listings) {
    for (const [id,tokens] of Object.entries(listings)) decorateCode(get(id).querySelector("code"),tokens);
  }

  function inspect(index) {
    const run = current.run, trace = run.trace;
    position = index;
    const stage = trace[index], step = run.steps?.[index-1], call = run.calls?.[index-1];
    const refusal = step?.result?.refused;
    const outcome = index === 0 ? "Initial state" : stage.accepted === false
      ? "Refused" + (refusal ? " · " + refusal : "") : "Accepted";
    write("step-title",index === 0 ? "Start" : index + " · " + stage.do);
    write("outcome",outcome);
    get("previous").disabled = index === 0;
    get("next").disabled = index === trace.length-1;
    [...get("steps").children].forEach((b,i) => b.setAttribute("aria-current",i === index ? "step" : "false"));
    const listings = {};
    const values = {
      state:stage.state,input:index === 0 ? run.params : call?.input,
      result:step?.result ?? stage.result,events:stage.events,measures:run.measures
    };
    get("input").querySelector(".code-file").textContent = index === 0 ? "Parameters" : "Input";
    get("events-area").hidden = !stage.events?.length;
    get("measures-area").hidden = !Object.keys(run.measures || {}).length;
    for (const [id,value] of Object.entries(values)) {
      const text = JSON.stringify(value ?? null,null,2);
      get(id).querySelector("code").textContent = text;
      if (text.length <= 24576) listings[id] = text;
    }
    revision++;
    worker?.postMessage({listings,revision});
  }

  // Defer both the renderer and the iframe until a developer asks for a page.
  let previewScript, projection;
  function offerPreview(files) {
    projection = files;
    const pages = Object.keys(files || {}).filter(k => k.endsWith(".html") && typeof files[k] === "string");
    get("preview").open = false;
    get("preview").hidden = !pages.length;
    get("mount").replaceChildren();
    get("page").replaceChildren(...pages.map(name=>new Option(name,name)));
    if (pages.includes("index.html")) get("page").value = "index.html";
  }
  async function preview() {
    if (!projection || !get("preview").open) return;
    write("page-time","Preparing preview…");
    if (!previewScript && !globalThis.renderProjection) previewScript = new Promise((resolve,reject) => {
      const tag = document.createElement("script");
      tag.src = "preview.js";
      tag.onload = resolve;
      tag.onerror = () => { previewScript = null; reject(Error("Cannot load the preview.")); };
      document.head.append(tag);
    });
    try {
      await previewScript;
      if (projection && get("preview").open)
        await renderProjection(get("mount"),projection,get("page").value,get("page-time"));
    } catch (error) { write("page-time",error.message); }
  }
  get("preview").ontoggle = preview;
  get("page").onchange = preview;

  function display(report) {
    current = report;
    const run = report?.run;
    const hasTrace = !!run?.trace?.length;
    offerPreview(run?.state?.files);
    get("trace").hidden = !hasTrace;
    get("empty").hidden = !!report;
    get("issue").hidden = !report || run.ok;
    write("issue",run?.error || (run?.failures || []).map(x=>typeof x==="string" ? x : JSON.stringify(x)).join("\n") ||
      (run?.ok === false ? "Scenario failed." : ""));
    write("run-time",report ? duration(report.ms) : "—");
    write("render-time",report?.render || "—");
    write("status",!run ? "Ready" : run.ok ? "Passed" : "Failed");
    host.dataset.verdict = !run ? "ready" : run.ok ? "pass" : "fail";
    get("steps").replaceChildren();
    if (hasTrace) {
      run.trace.forEach((s,i) => {
        const b = document.createElement("button");
        b.type = "button";
        b.textContent = i ? i + "  " + s.do : "Start";
        if (s.accepted === false) b.className = "refused";
        b.onclick = () => inspect(i);
        get("steps").append(b);
      });
      inspect(run.trace.length-1);
    }
  }

  function choose(button) {
    selected = button;
    for (const b of cases) b.setAttribute("aria-pressed", String(b === button));
    host.dataset.scenario = button.value;
    write("scenario",button.value);
    write("description",button.querySelector(".summary").textContent);
    const report = reports.get(selected);
    display(report);
    host.dataset.state = busy ? "running" : report ? "done" : "ready";
  }

  function progress() {
    const results = [...reports.values()];
    const passed = results.filter(r => r.run.ok).length;
    const failures = results.length-passed;
    write("overall",results.length ? passed + " passed · " + failures + " failed" : "No runs yet");
  }

  function controls(active) {
    busy = active;
    if (get("quick-run")) get("quick-run").disabled = active;
    write("run",active ? "Stop" : "Run");
    get("run-all").disabled = active;
    if (get("explore-run")) get("explore-run").disabled = active;
    cases.forEach(b => {b.disabled = active;});
  }

  function stop(message) {
    batch++;
    disconnect(message);
    controls(false);
    for (const b of cases) {
      if (!reports.has(b)) b.querySelector(".case-result").textContent = "Not run";
    }
    choose(selected);
    host.dataset.state = "stopped";
    write("status","Stopped");
    get("issue").hidden = false;
    write("issue",message);
  }

  async function execute(buttons) {
    const token = ++batch;
    controls(true);
    for (const b of buttons) {
      reports.delete(b);
      b.removeAttribute("data-verdict");
      b.querySelector(".case-result").textContent = "Queued";
    }
    progress();
    try {
      for (const b of buttons) {
        choose(b);
        write("status",worker ? "Running" : "Loading");
        await connect(token);
        if (token !== batch) return;
        write("status","Running");
        b.querySelector(".case-result").textContent = "Running";
        const report = await request({system,name:b.value});
        if (token !== batch) return;
        const start = performance.now();
        display(report);
        await nextFrame();
        if (token !== batch) return;
        report.render = duration(performance.now()-start);
        write("render-time",report.render);
        reports.set(b,report);
        b.dataset.verdict = report.run.ok ? "pass" : "fail";
        b.querySelector(".case-result").textContent = report.run.ok ? "Passed" : "Failed";
        progress();
      }
      controls(false);
      host.dataset.state = "done";
    } catch (error) {
      if (token === batch) stop(error.message);
    }
  }

  if (get("explore-run")) get("explore-run").onclick = async () => {
    if (!get("depth").reportValidity() || !get("walks").reportValidity()) return;
    const steps = get("depth").valueAsNumber, random = get("walks").valueAsNumber;
    const token = ++batch, chart = get("chart");
    chart.replaceChildren();
    get("explore-detail").hidden = true;
    controls(true);
    try {
      await connect(token);
      for (let depth=1;depth<=steps && token===batch;depth++) {
        write("coverage","Exploring depth " + depth + "…");
        const {sample} = await request({system,explore:{depth,random:depth===steps ? random : 0}});
        if (token !== batch) return;
        if (sample.error) throw Error(sample.error);
        const row = document.createElement("div"), bar = document.createElement("span");
        row.append("Depth " + depth,bar,String(sample.states) + " states");
        bar.style.setProperty("--states",sample.states);
        chart.append(row);
        chart.style.setProperty("--max",Math.max(1,sample.states));
        write("coverage", [sample.verdict || (sample.ok ? "Completed" : "Check failed"),
          sample.states + " states", (sample.walks || 0) + " walks",
          (sample.accepted || 0) + " accepted", (sample.refused || 0) + " refused"].join(" · "));
        if (!sample.ok || depth===steps) {
          get("explore-detail").hidden = false;
          const text = JSON.stringify(sample,null,2);
          get("evidence").querySelector("code").textContent = text;
          if (text.length <= 24576) worker.postMessage({listings:{evidence:text},revision});
          break;
        }
        await nextFrame();
      }
    } catch (error) {
      if (token === batch) write("coverage",error.message);
    } finally { if (token === batch) controls(false); }
  };

  for (const b of cases) b.onclick = () => choose(b);
  get("previous").onclick = () => inspect(position-1);
  get("next").onclick = () => inspect(position+1);
  get("run").onclick = () => busy ? stop("Run stopped.") : execute([selected]);
  get("run-all").onclick = () => execute(cases);
  const quick=get("quick-run");
  if (quick) quick.onclick=()=>{
    if (busy || get("run").disabled) return;
    get("run").focus({preventScroll:true});
    get("scenarios-run").scrollIntoView();
    get("run").click();
  };
  choose(cases.find(b => b.value === get("scenario").textContent) || cases[0]);
  if (get("live")) {
    const template = cases[0].cloneNode(true);
    const lock = () => {
      batch++;
      disconnect("Source changed.");
      controls(false);
      get("run").disabled = get("run-all").disabled = true;
      if (quick) quick.disabled=true;
      if (get("explore-run")) get("explore-run").disabled = true;
    };
    lock();
    window.addEventListener("model-changing",lock);
    window.addEventListener("model-ready", ({detail:names}) => {
      controls(false);
      reports.clear();
      if (get("chart")) {
        get("chart").replaceChildren();
        write("coverage","");
        get("explore-detail").hidden = true;
      }
      progress();
      const prior = selected.value;
      const previous = new Map(cases.map(b => [b.value,b]));
      if (!names?.length) {
        cases = [];
        get("cases").replaceChildren();
        get("run").disabled = get("run-all").disabled = true;
        if (quick) quick.disabled=true;
        display(null);
        host.dataset.state = "empty";
        delete host.dataset.scenario;
        write("scenario","No scenarios");
        write("description","");
        return;
      }
      cases = names.map(({scenario})=>{
        const b = previous.get(scenario) || template.cloneNode(true);
        if (!previous.has(scenario)) b.querySelector(".summary").textContent = "";
        b.querySelector(".case-name").textContent = b.value = scenario;
        b.onclick = ()=>choose(b);
        b.removeAttribute("data-verdict");
        b.querySelector(".case-result").textContent = "Not run";
        return b;
      });
      get("cases").replaceChildren(...cases);
      get("run").disabled = false;
      choose(cases.find(b=>b.value===prior) || cases[0]);
    });
  }
})();
