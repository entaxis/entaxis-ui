// The existing Entaxis server owns file observation. Rebuild on the world's
// versioned event, and keep the last rendered page through an invalid edit.
(() => {
  "use strict";
  const get = id=>document.getElementById(id);
  const sandbox = get("sandbox");
  let publisher = globalThis.entaxisProject?.live;
  const selector = get("live-page"), canvas = get("canvas"), app = get("application");
  const status = get("build-status"), issue = get("build-error");
  let candidate,publication;
  let version, generation = 0, pages, task, deadline;

  const remote = publisher?.preview && new URL(publisher.preview);
  if (remote && (!["127.0.0.1","localhost","[::1]"].includes(remote.hostname) ||
    !["http:","https:"].includes(remote.protocol) || remote.origin===location.origin || remote.username || remote.password))
    throw Error("Use a separate loopback preview origin.");
  const library=setupLibrary((name,check)=>{
    const option=Array.from(selector.options).find(o=>o.dataset.id===name);
    if (!option) return false;
    if (!check) { selector.value=option.value; show(); }
    return true;
  });
  function resize() {
    if (!canvas.clientWidth) return;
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
    if(remote) {
      const frame=document.createElement("iframe"), dest=new URL(selector.value,remote);
      if (dest.origin!==remote.origin) throw Error("Unexpected preview origin");
      frame.title="Local application preview";
      frame.setAttribute("sandbox","allow-scripts allow-same-origin allow-forms");
      frame.referrerPolicy="no-referrer";
      frame.src=dest.href;
      app.replaceChildren(frame);
      get("page-latency").textContent="Running app · "+dest.origin+" · Source review runs separately";
      return;
    }
    renderProjection(app,candidate || pages,selector.value,get("page-latency"),!candidate).catch(error=>{
      issue.textContent=error.message;
      issue.hidden=false;
    });
  }
  const tuning = setupTuning(next=>{ candidate=next; show(); },css=>{
    pages=withStyles(pages,css);
    library({...publication,pages,css});
    candidate=null;
    show();
  });

  // Only projects produced by the standalone static reviewer opt in. Keep large
  // generated pages outside the model and the interpreter's result size limit.
  async function staticPages() {
    if (publisher.system!=="entaxis-ui-static/Review" || publisher.scenario) return {};
    const report=await fetch("/api/store/read?path=build/ui-review.json",{cache:"no-store"});
    if(!report.ok)throw Error("Missing static review.");
    const {routes,staticReview}=await report.json();
    const rows=staticReview?.projection || [];
    const pages=Object.create(null);
    for (const {key,hash,text} of rows) {
      if(!/^[\w][\w./-]*$/.test(key) || key.includes("..") || !/^[0-9a-f]{64}$/.test(hash))
        throw Error("Invalid preview reference.");
      const location=text?"/api/store/read?path=build/ui-static/"+hash+".json":"app/"+key;
      const response=await fetch(location,{cache:"no-store"});
      if(!response.ok)throw Error("Missing static preview file.");
      const value=text?await response.json():await response.arrayBuffer();
      const bytes=text?new TextEncoder().encode(value):value;
      const check=await crypto.subtle.digest("SHA-256",bytes);
      if(hash!==Array.from(new Uint8Array(check),n=>n.toString(16).padStart(2,"0")).join(""))
        throw Error("Changed static preview file.");
      if(text)pages[key]=value;
    }
    // The local review already names the exact viewports, including narrow phones.
    // Never silently substitute Studio's default sizes for a requested check.
    const sizes=new Map();
    for (const {width,height} of routes) {
      if (![width,height].every(x=>Number.isSafeInteger(x) && x>=10 && x<=9999))
        throw Error("Invalid static review viewport.");
      sizes.set(width+"x"+height,[width,height]);
    }
    if (rows.length && !sizes.size) throw Error("No static review viewports.");
    return {pages,sizes:[...sizes.values()],staticReview};
  }
  async function statefulReview() {
    if (sandbox || !entaxisProject.verification) return false;
    const digest=await fetch("/api/store/digest?path=entaxis.ui.json",{cache:"no-store"});
    if (!digest.ok || await digest.json()===null) return false;
    const file=await fetch("/api/store/read?path=entaxis.ui.json",{cache:"no-store"});
    if (!file.ok) throw Error("Cannot read the project manifest.");
    if (Object.hasOwn(await file.json()??{},"stateful")) return true;
    // The launcher already resolved flow, system and aliases for this session.
    const owner=get("system").textContent.split("/")[0];
    if (!/^[a-zA-Z][\w-]*$/.test(owner)) return false;
    const q='functions | where it.package == "'+owner+'" && len(it.params) == 0 | select {name:it.name,result:it.returns}';
    const result=await fetch("/api/query?"+new URLSearchParams({q}),{cache:"no-store"});
    if (!result.ok) throw Error("Cannot inspect the application.");
    const {rows}=await result.json();
    return rows.some(f=>f.result==="entaxis-ui-compose/BoundView") ||
      rows.some(f=>f.name==="surfaces" && f.result==="list<entaxis-ui-surface/Surface>") &&
        rows.some(f=>f.name==="transport");
  }
  selector.onchange = show;
  window.addEventListener("message",event=>{
    if (remote) return;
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
        self.postMessage({pages:run.state?.files || {},definitions:run.state?.definitions,objective:run.state?.ui_search,
          rules:run.state?.ui_rules ?? [],values:run.state?.ui_measurements ?? {},
          target:run.state?.ui_target,measures:run.measures,params:run.params,
          names:evaluate({op:"scenarios",system:data.owner},api).scenarios});
      } catch (error) { self.postMessage({error:error.message}); }
    };
  }
  async function rebuild(next, sources) {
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
      window.dispatchEvent(new CustomEvent("model-failed",{detail:message}));
    }
    try {
      let files = sources;
      if (!files) {
        const response = await fetch("/api/files",{cache:"no-store"});
        if (!response.ok) throw Error("Cannot read the Entaxis world.");
        files = await response.json();
      }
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
          data.stateful=await statefulReview();
          if(!Object.keys(data.pages).length)Object.assign(data,await staticPages());
          if (id!==generation) return;
          data.pages=withStyles(data.pages,data.css);
        } catch (error) { return fail(error.message); }
        issue.hidden = true;
        publication={...data,sources:files,remote:!!remote,version:next};
        library(publication);
        const names = Object.keys(data.pages).filter(name=>name.endsWith(".html"));
        const selected = selector.value || "index.html";
        selector.replaceChildren(...names.map(name=>new Option(name,name)));
        if (names.includes(selected)) selector.value = selected;
        if (remote) {
          const registry=JSON.parse(data.pages["assets/application.json"]||"{}").pages || {};
          const options=Object.entries(registry).filter(([,p])=>/^\/(?!\/)/.test(p.path) && !p.params?.length)
            .map(([id,p])=>{const o=new Option(p.label||id,p.path);o.dataset.id="pages/"+id;return o});
          if(!options.some(o=>o.value===remote.pathname))options.unshift(new Option("Start",remote.pathname));
          selector.replaceChildren(...options);
          selector.value=options.some(o=>o.value===selected)?selected:remote.pathname;
        }
        pages = remote || names.length ? data.pages : null;
        canvas.hidden = !pages;
        selector.disabled = get("size").disabled = !pages;
        candidate = null;
        if (pages) show();
        status.textContent = (sandbox ? "" : pages ? "Live · " : "Model ready · ") + "Build " +
          (performance.now()-start).toFixed(1) + " ms";
        globalThis.entaxisProject.files = files;
        tuning(remote?{...data,pages:{}}:data);
        window.dispatchEvent(new CustomEvent("model-ready",{detail:data.names}));
      };
      task.postMessage({files,live:publisher,module:globalThis.entaxisProject.module,owner:get("system").textContent});
    } catch (error) { fail(error.message); }
  }
  // Only a published page can select this host. Never fall back to a server API
  // when a browser session is missing, damaged or still downloading.
  async function startSandbox() {
    status.textContent="Loading the documentation project…";
    canvas.hidden=true;
    selector.disabled=get("size").disabled=true;
    try {
      const [session,sheet]=await Promise.all([fetch("session.json"),fetch("entaxis.ui.css")]);
      if (!session.ok || !sheet.ok || !globalThis.entaxisPlayground?.module)
        throw Error("The project or its interpreter is unavailable.");
      const {files,version,live,components,inspection,policy,proof}=await session.json();
      if (!files || !Object.keys(files).length || !version || !live?.scenario ||
        live.system!==get("system").textContent || !components?.length || !inspection || !policy)
        throw Error("The published project is incomplete.");
      publisher=live;
      globalThis.entaxisProject={module:entaxisPlayground.module,live,inspection,policy,
        sandbox:{css:await sheet.text(),components,version,proof,runs:[]}};
      await rebuild(version,files);
    } catch (error) {
      status.textContent="Could not start Studio. Reload to try again.";
      issue.textContent=error.message;
      issue.hidden=false;
    }
  }
  if (sandbox) return void startSandbox();
  const stream = new EventSource("/api/events");
  for (const kind of ["hello","world"]) stream.addEventListener(kind,event=>rebuild(JSON.parse(event.data).version));
  stream.onerror = () => {
    version = null;
    generation++;
    task?.terminate();
    clearTimeout(deadline);
    window.dispatchEvent(new Event("model-changing"));
    status.textContent = "Disconnected · Reconnecting…";
  };
})();
