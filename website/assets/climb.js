// The clock requests one transition at a time. Only the Entaxis worker evaluates a trial.
(() => {
  "use strict";
  function searchWorker({ load, instance, evaluate }) {
    let api;
    self.onmessage = async ({ data }) => {
      const { id, module, files, params } = data;
      try {
        if (module) {
          await load(module);
          api = instance();
        }
        const result = evaluate({
          op:"simulate", system:"entaxis-ui-climb/Watch", scenario:"tick", files, params
        }, api);
        if (!result.ok) throw Error(result.error || result.failures?.[0] || "The model refused this trial.");
        self.postMessage({id, frame:result.state.frame});
      } catch (error) {
        self.postMessage({id, error:error.message});
      }
    };
  }

  const get = id => document.getElementById(id);
  const search = get("search"), start = get("start"), step = get("step"), restart = get("restart");
  const minimum = get("minimum"), gap = get("gap"), speed = get("speed");
  const clock = { slow:3400, normal:1700, double:850, fast:280 };
  const names = {ready:"Ready", running:"Running", paused:"Paused", done:"Finished",
    impossible:"No fit", loading:"Loading", error:"Stopped", invalid:"Check sizes"};
  const number = n => n.toLocaleString("en-US");
  const write = (id, value) => { get(id).textContent = value; };
  const element = (tag, text, cls) => {
    const node = document.createElement(tag);
    node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };
  let worker, timer, watchdog, id = 0, pending = false, running = false;
  let frame, settings;

  function controls(state) {
    search.hidden = false;
    search.dataset.state = state;
    search.setAttribute("aria-busy", String(pending));
    write("run-state", names[state]);
    start.textContent = running ? "Pause" : state === "paused" ? "Resume" : state === "done" ? "Run again" : "Run";
    start.setAttribute("aria-pressed", String(running));
    start.disabled = state === "loading" || (!running && (pending || !["ready","paused","done"].includes(state)));
    step.disabled = running || !["ready","paused"].includes(state);
    // Keep Restart disabled through startup only. It can cancel later requests
    // without losing keyboard focus while the first turn is recalculated.
    if (state !== "loading") restart.disabled = false;
  }

  // Draw only visited points and their actual direction of arrival.
  function path({cursor, previous, focus}) {
    const point = p => get("point-" + p.one_until + "-" + p.two_until);
    for (const n of search.querySelectorAll(".current,.testing")) n.classList.remove("current","testing","across","down");
    const {phase, kept} = cursor;
    const target = point(focus);
    target.title = focus.one_until + " / " + focus.two_until + " px · " + number(focus.score) + " rows · minimum " + focus.min_width + " px";
    if (phase === "first" || phase === "second") {
      if (target !== point(kept)) {
        target.classList.add(focus.feasible ? "tested" : "rejected","testing",phase === "first" ? "across" : "down");
      }
    } else if (phase === "keep") {
      target.classList.add(previous.one_until !== kept.one_until ? "from-right" : "from-above");
      target.classList.remove("tested");
    }
    point(kept).classList.add(kept.feasible ? "visited" : "rejected","current");
  }

  // Maintain the identities of all cards as their group gains or loses a column.
  function tiles(id, groups, columns, rows, label) {
    const grid = get(id);
    if (!grid.childElementCount) {
      let i = 0;
      for (const count of groups) {
        const group = element("div", "", "card-group");
        for (let k=0; k<count; k++) group.append(element("span", String(++i), "tile"));
        grid.append(group);
      }
    }
    const items = [...grid.querySelectorAll(".tile")];
    const animate = grid.offsetWidth && grid.style.getPropertyValue("--columns") &&
      !matchMedia("(prefers-reduced-motion: reduce)").matches && items[0].animate;
    const rects = animate && items.map(n => n.getBoundingClientRect());
    // A quick Step can interrupt a move. Measure the destination without the old transform.
    if (animate) for (const tile of items) tile.getAnimations().forEach(effect => effect.cancel());
    grid.style.setProperty("--columns", columns);
    grid.style.setProperty("--rows", rows);
    write(id + "-label", label);
    write(id + "-caption", columns + (columns === 1 ? " column" : " columns") + " · " + rows + " rows");
    if (animate) {
      const after = items.map(n => n.getBoundingClientRect());
      items.forEach((tile, i) => {
        const a = rects[i], b = after[i];
        if (!b.width || !b.height || !a.width || !a.height) return;
        // A percentage translation follows the card and its proportional column gap on resize.
        const x = 100 * (a.x - b.x) / b.width, y = 100 * (a.y - b.y) / b.height;
        const transform = `translate(${x}%,${y}%) scale(${a.width/b.width},${a.height/b.height})`;
        tile.animate([{transform}, {transform:"none"}], {duration:Math.min(390,clock[speed.value]*.65),easing:"ease-out"});
      });
    }
  }

  function describe({cursor, focus, previous}) {
    const {phase,kept} = cursor;
    const pair = focus.one_until + " / " + focus.two_until + " px";
    const delta = previous.score - focus.score;
    const width = focus.min_width + " px";
    if (phase === "impossible") return ["No fit","The widest layout gives " + width + " cards. Reduce the minimum or the gap."];
    if (phase === "start") return ["Start","Starting at " + pair + ". Run the search or step through one trial at a time."];
    if (phase === "done") return ["Finished","Neither move improves the fit. Keep " + pair + " with a minimum width of " + width + "."];
    if (phase === "keep") return ["Kept","Keep " + pair + ". This move saves " + number(delta) + " rows."];
    const axis = phase === "first" ? "first" : "second";
    const text = "Test the " + axis + " breakpoint at " + pair + ". ";
    if (!focus.feasible) return ["Rejected",text + width + " is below the " + settings.min_card + " px minimum."];
    if (!delta) return ["At limit","The " + axis + " breakpoint is already at its lower limit."];
    return ["Trial",text + number(kept.score - focus.score) + " fewer rows. The cards fit."];
  }

  function draw(next) {
    frame = next;
    const {cursor, view, groups, focus} = next;
    const {phase, turn, kept} = cursor;
    const trial = phase === "first" || phase === "second";
    const terminal = phase === "done" || phase === "impossible";
    if (terminal) running = false;
    Object.assign(search.dataset, {phase, turn, score:kept.score, one:kept.one_until, two:kept.two_until,
      outcome:!focus.feasible ? "reject" : trial ? "trial" : "kept"});
    write("turn","Turn " + turn);
    write("best-score",kept.feasible ? number(kept.score) : "—");
    write("saved",kept.feasible ? number(cursor.initial.score-kept.score) : "—");
    write("trial-score",trial ? number(focus.score) : "—");
    write("screen-width",view.width + " px viewport");
    const [label, text] = describe(next);
    write("explanation",text);
    write("constraint","Narrowest card " + focus.min_width + " px · " + settings.min_card + " px required");
    path(next);
    // The first state has no prior layout to compare.
    const prior = get("before").parentElement;
    prior.hidden = phase === "start" || phase === "impossible";
    if (!prior.hidden) tiles("before",groups,view.before,view.rows_before,phase === "done" ? "Start" : phase === "keep" ? "Previous" : "Current");
    tiles("cards",groups,view.after,view.rows_after,phase === "start" ? "Starting layout" : phase === "done" ? "Best" : label);
    const item = element("li","");
    item.dataset.outcome = search.dataset.outcome;
    item.append(element("span",String(turn).padStart(2,"0"),"serial"), element("strong",label),
      element("span",focus.one_until + " / " + focus.two_until + " px"),
      element("span",number(focus.score) + " rows"),element("span",focus.min_width + " px minimum"));
    get("rounds").prepend(item);
    controls(terminal ? phase : running ? "running" : turn ? "paused" : "ready");
    schedule();
  }

  function schedule() {
    clearTimeout(timer);
    if (running && !pending) timer = setTimeout(() => request(), clock[speed.value]);
  }

  function cancel() {
    ++id;
    clearTimeout(timer);
    clearTimeout(watchdog);
    // An in-flight WASM call cannot be interrupted by another message.
    // Recreate the worker on resume and give it the last visible cursor.
    if (pending) {
      worker?.terminate();
      worker = null;
    }
    running = pending = false;
  }

  function fail(message) {
    cancel();
    worker?.terminate();
    worker = null;
    controls("error");
    write("explanation",message);
  }

  function request(first = false) {
    if (!first && !frame) return;
    pending = true;
    controls(first ? "loading" : running ? "running" : "paused");
    const message = {id:++id, params:{...settings, prior:first ? null : frame.cursor}};
    try {
      if (!worker) {
        const runtime = globalThis.entaxisPlayground;
        // Load the complete portable package and only the two fitting declarations.
        message.module = runtime.module;
        message.files = {
          ...Object.fromEntries(Object.entries(runtime.files).filter(([name]) =>
            name === "entaxis-ui.spec" || name.startsWith("entaxis-ui/"))),
          "fit.spec":get("fit-source").textContent,
          "watch.spec":get("watch-source").textContent
        };
        worker = entaxisWorker(searchWorker);
        worker.onerror = event => {
          if (event.target === worker) fail(event.message || "Could not load the interpreter.");
        };
        worker.onmessage = ({ data }) => {
          if (data.id !== id) return;
          clearTimeout(watchdog);
          pending = false;
          if (data.error) fail(data.error);
          else draw(data.frame);
        };
      }
      watchdog = setTimeout(() => fail("No response from the model. Choose Restart to try again."),15000);
      worker.postMessage(message);
    } catch (error) { fail(error.message); }
  }

  function reset(autoplay = false) {
    cancel();
    frame = null;
    search.dataset.turn = "0";
    for (const key of ["score","one","two","phase","outcome"]) delete search.dataset[key];
    for (const key of ["best-score","trial-score","saved"]) write(key,"—");
    for (const key of ["turn","constraint","screen-width","cards-caption","before-caption"]) write(key,"");
    write("explanation","Preparing the starting layout…");
    get("rounds").replaceChildren();
    for (const n of get("points").children) {
      n.className = "point";
      n.removeAttribute("title");
    }
    get("before").replaceChildren();
    get("before").parentElement.hidden = true;
    write("before-label","");
    get("cards").replaceChildren();
    if (!minimum.checkValidity() || !gap.checkValidity()) {
      controls("invalid");
      write("explanation","Use a whole card width from 120 to 520 px and a gap from 0 to 64 px.");
      return;
    }
    settings = {min_card:minimum.valueAsNumber, gap:gap.valueAsNumber};
    running = autoplay;
    request(true);
  }

  start.onclick = () => {
    if (running) {
      cancel();
      controls("paused");
    } else if (search.dataset.state === "done") {
      reset(true);
    } else {
      running = true;
      request();
    }
  };
  step.onclick = () => { if (!pending && !running && frame) request(); };
  restart.onclick = () => reset();
  speed.onchange = schedule;
  for (const control of [minimum,gap]) {
    control.onchange = () => reset();
    control.onkeydown = event => { if (event.key === "Enter") control.blur(); };
    control.oninput = () => {
      if (running) {
        cancel();
        controls("paused");
      }
    };
  }
  document.addEventListener("visibilitychange", () => {
    if (document.hidden && running && frame) {
      cancel();
      controls("paused");
    }
  });
  reset();
})();
