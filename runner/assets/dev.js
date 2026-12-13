// The existing Entaxis server owns file observation. Rebuild on the world's
// versioned event, and keep the last rendered page through an invalid edit.
(() => {
  "use strict";
  const get = id=>document.getElementById(id);
  const publisher = globalThis.entaxisProject.live;
  const selector = get("live-page"), canvas = get("canvas"), app = get("application");
  const status = get("build-status"), issue = get("build-error");
  let candidate;
  let version, generation = 0, pages, task, deadline;

  function resize() {
    const width = Number(get("size").value) || canvas.clientWidth;
    const scale = Math.min(1,canvas.clientWidth/width);
    app.style.width = width + "px";
    app.style.transform = "scale(" + scale + ")";
    app.style.height = canvas.clientHeight/scale + "px";
  }
  new ResizeObserver(resize).observe(canvas);
  get("size").onchange = resize;
  function show() {
    if (!pages) return;
    get("ui-painted").textContent="";
    resize();
    renderProjection(app,candidate || pages,selector.value,get("page-latency"),!candidate).catch(error=>{
      issue.textContent=error.message;
      issue.hidden=false;
    });
  }
  const tuning = setupTuning(next=>{ candidate=next; show(); },css=>{
    pages=withStyles(pages,css);
    candidate=null;
    show();
  });
  selector.onchange = show;
  window.addEventListener("message",event=>{
    if (event.source===app.querySelector("iframe")?.contentWindow && Array.isArray(event.data?.paints)) {
      get("ui-painted").textContent="First visible text or image on "+selector.value+" · "+
        event.data.paints.map(([key,ms])=>key+" "+ms+" ms").join(" · ");
      return;
    }
    const name = event.data?.page;
    if (event.source !== app.querySelector("iframe")?.contentWindow || !pages ||
      typeof name !== "string" || !name.endsWith(".html") || !Object.hasOwn(pages,name)) return;
    selector.value = name;
    selector.dispatchEvent(new Event("change"));
  });

  function publish({load, instance, evaluate}) {
    self.onmessage = async ({data}) => {
      try {
        await load(data.module);
        const api = instance();
        const run = data.live.scenario ? evaluate({op:"simulate",system:data.live.system,
          scenario:data.live.scenario,files:data.files},api) : evaluate({op:"check",files:data.files},api);
        if (!run.ok) throw Error(run.error || run.failures?.[0] || "The publication failed.");
        self.postMessage({pages:run.state?.files || {},objective:run.state?.ui_search,
          target:run.state?.ui_target,measures:run.measures,params:run.params,
          names:evaluate({op:"scenarios",system:data.owner},api).scenarios});
      } catch (error) { self.postMessage({error:error.message}); }
    };
  }
  async function rebuild(event) {
    const next = JSON.parse(event.data).version;
    if (version === next) return;
    version = next;
    const id = ++generation, start = performance.now();
    task?.terminate();
    clearTimeout(deadline);
    status.textContent = "Building…";
    window.dispatchEvent(new Event("model-changing"));
    function fail(message) {
      if (id !== generation) return;
      clearTimeout(deadline);
      task?.terminate();
      version = null;
      status.textContent = pages ? "Build failed · Showing the last working page" : "Build failed";
      issue.textContent = message;
      issue.hidden = false;
    }
    try {
      const response = await fetch("/api/files",{cache:"no-store"});
      if (!response.ok) throw Error("Cannot read the Entaxis world.");
      const files = await response.json();
      if (id !== generation) return;
      task = entaxisWorker(publish);
      deadline = setTimeout(()=>fail("Publication timed out."),30000);
      task.onerror = e=>fail(e.message);
      task.onmessage = async ({data})=>{
        if (id !== generation) return;
        if (data.error) return fail(data.error);
        clearTimeout(deadline);
        task.terminate();
        try {
          data.css=await projectStyles();
          if (id!==generation) return;
          data.pages=withStyles(data.pages,data.css);
        } catch (error) { return fail(error.message); }
        issue.hidden = true;
        const names = Object.keys(data.pages).filter(name=>name.endsWith(".html"));
        const selected = selector.value || "index.html";
        selector.replaceChildren(...names.map(name=>new Option(name,name)));
        if (names.includes(selected)) selector.value = selected;
        pages = names.length ? data.pages : null;
        canvas.hidden = !pages;
        selector.disabled = get("size").disabled = !pages;
        candidate = null;
        if (pages) show();
        status.textContent = (pages ? "Live" : "Model ready") + " · Build " +
          (performance.now()-start).toFixed(1) + " ms";
        globalThis.entaxisProject.files = files;
        tuning(data);
        window.dispatchEvent(new CustomEvent("model-ready",{detail:data.names}));
      };
      task.postMessage({files,live:publisher,module:globalThis.entaxisProject.module,owner:get("system").textContent});
    } catch (error) { fail(error.message); }
  }
  const stream = new EventSource("/api/events");
  for (const kind of ["hello","world"]) stream.addEventListener(kind,rebuild);
  stream.onerror = () => {
    version = null;
    generation++;
    task?.terminate();
    clearTimeout(deadline);
    window.dispatchEvent(new Event("model-changing"));
    status.textContent = "Disconnected · Reconnecting…";
  };
})();
