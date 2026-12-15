// Native browser controls around the Entaxis page interpreter.
(() => {
  "use strict";

  // The worker has no DOM, file or service adapters. The interpreter imports nothing.
  function compiler({ load, instance, evaluate }) {
    let files;
    self.onmessage = async ({ data }) => {
      const { action, id } = data;
      try {
        if (action === "load") {
          await load(data.runtime.module);
          files = data.runtime.files;
          self.postMessage({ action });
        } else if (action === "tokens") {
          const result = evaluate({ op: "tokens", text: data.text });
          self.postMessage({ action, id, tokens: result.tokens });
        } else {
          const api = instance();
          const result = evaluate({
            op: "simulate", system: "entaxis-ui-starter/Site", scenario: "publish",
            files: { ...files, "index.spec": data.index, "theme.spec": data.theme }
          }, api);
          if (!result.ok) {
            const message = result.error || result.failures?.[0] || "The project did not compile.";
            const hint = message.includes("refused missing-index") ? "Define component Index() in package app."
              : message.includes("refused invalid-view") ? "Check component arguments, text bodies and unique IDs."
              : message.includes("refused invalid-theme") ? "Check the theme colors, contrast and spacing."
              : message.includes("refused unsupported-page") ? "Check page roles and local links." : "";
            throw Error(hint ? hint + "\n" + message : message);
          }
          const { files: output, trees } = result.state;
          const html = output["index.html"], tree = JSON.stringify(trees["index.html"], null, 2);
          const listings = evaluate({
            op: "simulate", system: "entaxis-ui-output/Highlight", scenario: "listings",
            params: { markup: html, tree }
          }, api);
          if (!listings.ok) throw Error(listings.error || "Cannot display the build output.");
          self.postMessage({ action, id, html, css: output["theme.css"], listings: listings.state });
        }
      } catch (e) {
        self.postMessage({ action, id, error: e.message });
      }
    };
  }

  const get = id => document.getElementById(id);
  const editor = get("editor"), tokens = get("tokens"), project = get("project");
  const runtime = globalThis.entaxisPlayground;
  const drafts = new Map();
  let worker, timer, inkTimer, ready = false, change = 0, paint = 0;
  let active, undo, pending, file = "index";
  const maxLength = 24576;
  get("studio").hidden = false;
  editor.spellcheck = false;
  editor.autocapitalize = "off";
  editor.setAttribute("autocorrect", "off");
  editor.autocomplete = "off";

  function status(state, message, error = "") {
    get("studio").dataset.state = state;
    get("studio").setAttribute("aria-busy", String(state === "building" || state === "loading"));
    get("status").textContent = message;
    get("diagnostic").hidden = !error;
    get("diagnostic").textContent = error;
  }

  // Keep the text control native, including selection, undo, keyboard navigation and IME.
  function sync() {
    tokens.scrollTop = editor.scrollTop;
    tokens.scrollLeft = editor.scrollLeft;
  }
  editor.addEventListener("scroll", sync);
  function finishHighlight() {
    clearTimeout(inkTimer);
    ++paint;
    tokens.setAttribute("aria-busy", "false");
  }
  function highlight(immediate = false) {
    finishHighlight();
    editor.parentElement.classList.remove("colored");
    // Lay out all lines, including a trailing empty line, during input and file changes.
    tokens.textContent = editor.value + "\n";
    if (!ready || editor.value.length > maxLength) return;
    tokens.setAttribute("aria-busy", "true");
    const id = paint;
    const request = () => {
      // Retain the plain text if the highlighter stalls. A late reply cannot
      // overwrite a newer edit or clear its busy state.
      inkTimer = setTimeout(finishHighlight, 10000);
      worker.postMessage({ action: "tokens", id, text: editor.value });
    };
    if (immediate) request();
    else inkTimer = setTimeout(request, 90);
  }
  function colorize(parts) {
    if (!parts) return;
    const classes = { doc: "comment", comment: "comment", keyword: "keyword", string: "literal", type: "tag", number: "number" };
    const source = editor.value, fragment = document.createDocumentFragment();
    let offset = 0;
    for (const token of parts) {
      const at = source.indexOf(token.text, offset);
      if (at < 0) return;
      const span = document.createElement("span");
      span.className = classes[token.class] || "";
      span.textContent = token.text;
      fragment.append(source.slice(offset, at), span);
      offset = at + token.text.length;
    }
    fragment.append(source.slice(offset), "\n");
    tokens.replaceChildren(fragment);
    editor.parentElement.classList.add("colored");
    sync();
  }

  // Update just the text runs inside each existing Code component.
  function listing(id, parts = []) {
    const panel = get(id);
    const code = panel.querySelector("code");
    code.dataset.uiOutput = "true";
    const content = document.createDocumentFragment();
    for (const { style, text } of parts) {
      if (!style) { content.append(text); continue; }
      const span = document.createElement("span");
      span.className = style;
      span.textContent = text;
      content.append(span);
    }
    code.replaceChildren(content);
    code.parentElement.tabIndex = 0;
    code.parentElement.setAttribute("aria-label", panel.querySelector(".code-file").textContent);
    code.parentElement.scrollTop = 0;
  }

  // Show the exact build in a separate, opaque-origin document with no script permission.
  function present({ html, css, listings }) {
    let frame = get("frame");
    if (!frame) {
      frame = document.createElement("iframe");
      frame.id = "frame";
      frame.title = "Rendered page";
      frame.setAttribute("sandbox", "");
      frame.referrerPolicy = "no-referrer";
    }
    // A reused frame can still show the previous document until navigation ends.
    const revision = change;
    frame.onload = () => {
      frame.onload = null;
      if (revision === change && frame.isConnected) status("ready", "Built locally");
    };
    const policy = '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; base-uri \'none\'; form-action \'none\'">';
    frame.srcdoc = html.replace("<head>", "<head>" + policy)
      .replace('<link rel="stylesheet" href="theme.css">', () => "<style>" + css + "</style>")
      .replaceAll('href="index.html"', 'href="#"')
      .replaceAll('href="#', 'href="about:srcdoc#');
    if (!frame.isConnected) get("preview-mount").append(frame);
    listing("markup", listings.markup);
    listing("json", listings.tree);
  }
  function clearOutput() {
    get("preview-mount").replaceChildren();
    listing("markup");
    listing("json");
  }
  function fail(error) {
    finishHighlight();
    clearOutput();
    status("error", "Build failed", error);
  }
  function run(focusResult = false) {
    if (!ready) { start(); return; }
    if (active.index.length > maxLength || active.theme.length > maxLength) {
      fail("Each file can contain up to " + maxLength + " characters. Save your work before shortening it.");
      return;
    }
    if (pending) {
      // A newer build must get its own deadline, even when the previous input never terminates.
      start();
      return;
    }
    pending = ++change;
    clearTimeout(timer);
    status("building", "Building…");
    worker.postMessage({ action: "build", id: pending, ...active });
    timer = setTimeout(() => {
      worker.terminate();
      ready = false;
      pending = null;
      fail("The compiler reached its time limit. Edit your project and run it again.");
    }, 10000);
    if (focusResult && matchMedia("(max-width: 58rem)").matches) {
      editor.blur();
      document.querySelector(".lab-output").scrollIntoView({ block: "start" });
    }
  }
  function start() {
    status("loading", "Loading Entaxis…");
    clearTimeout(timer);
    finishHighlight();
    pending = null;
    ready = false;
    get("run").disabled = true;
    worker?.terminate();
    const unavailable = message => {
      worker?.terminate();
      ready = false;
      get("run").disabled = false;
      clearTimeout(timer);
      fail("The local compiler could not start. " + message);
    };
    try {
      if (!runtime || !window.WebAssembly || !window.DecompressionStream)
        throw Error("Use a browser with WebAssembly and gzip support.");
      worker = entaxisWorker(compiler);
      worker.onerror = e => { if (e.target === worker) unavailable(e.message); };
      worker.onmessage = ({ data, target }) => {
        if (target !== worker) return;
        if (data.action === "load") {
          clearTimeout(timer);
          if (data.error) { unavailable(data.error); return; }
          get("run").disabled = false;
          ready = true;
          // Finish token rendering before the first ready signal.
          highlight(true);
          run();
        } else if (data.action === "tokens") {
          if (data.id !== paint) return;
          try { colorize(data.tokens); }
          finally { finishHighlight(); }
        } else if (data.id === pending) {
          pending = null;
          clearTimeout(timer);
          if (data.id !== change) return;
          if (data.error) fail(data.error);
          else present(data);
        }
      };
      timer = setTimeout(() => unavailable("Reload to retry."), 15000);
      worker.postMessage({ action: "load", runtime });
    } catch (e) { unavailable(e.message); }
  }
  function openFile(name) {
    file = name;
    get(name).checked = true;
    editor.value = active[file];
    editor.setAttribute("aria-label", "Edit " + file + ".spec");
    editor.setSelectionRange(0, 0);
    editor.scrollTop = 0;
    highlight();
  }
  function remember(draft) {
    undo = draft;
    get("reset").textContent = draft ? "Undo" : "Reset";
  }
  function choose(reset = false) {
    const key = project.value;
    const initial = { index: get(key + "-source").textContent, theme: runtime?.files["theme.spec"] || "" };
    if (reset && undo) {
      drafts.set(key, undo);
      remember(null);
    } else {
      const changed = reset && (active.index !== initial.index || active.theme !== initial.theme);
      remember(changed ? active : null);
      if (reset || !drafts.has(key)) drafts.set(key, initial);
    }
    active = drafts.get(key);
    openFile("index");
    get("preview").checked = true;
    if (ready) run();
  }
  editor.addEventListener("input", () => {
    remember(null);
    active[file] = editor.value;
    ++change;
    status("edited", "Edited · Run to update the output");
    highlight();
  });
  editor.addEventListener("keydown", event => {
    if ((event.ctrlKey || event.metaKey) && event.key === "Enter" && !event.isComposing) {
      event.preventDefault();
      run(true);
    }
  });
  for (const control of document.querySelectorAll('input[name="file"]')) {
    control.addEventListener("change", () => openFile(control.id));
  }
  get("run").onclick = () => run(true);
  get("reset").onclick = () => choose(true);
  project.onchange = () => choose();
  get("download").onclick = () => {
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([editor.value], { type: "text/plain;charset=utf-8" }));
    a.download = file + ".spec";
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  };
  const example = new URLSearchParams(location.search).get("example");
  if ([...project.options].some(option => option.value === example)) project.value = example;
  choose();
  start();
})();
