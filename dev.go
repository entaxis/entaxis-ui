package main

import (
	"bufio"
	"bytes"
	"compress/gzip"
	"context"
	"crypto/sha256"
	"encoding/json"
	"fmt"
	"io"
	"io/fs"
	"net"
	"net/http"
	"os"
	"os/signal"
	"path/filepath"
	"strings"
	"syscall"
	"time"
)

type liveProject struct {
	System   string `json:"system"`
	Scenario string `json:"scenario"`
	Preview  string `json:"preview,omitempty"`
}

const localReviewHTML = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Entaxis UI Review &amp; Evolve</title>
<link rel="stylesheet" href="/studio/assets/site.css">
<link rel="stylesheet" href="/studio/assets/runner.css">
<style>
  body { margin: 0; font-family: system-ui, -apple-system, sans-serif; background: #0f1115; color: #e8ecf2; }
  header { display: flex; align-items: center; justify-content: space-between; padding: 14px 20px; border-bottom: 1px solid #262b36; background: #151922; }
  header h1 { margin: 0; font-size: 1.05rem; font-weight: 600; }
  nav { display: flex; gap: 8px; }
  nav button { background: #1f2633; color: #e8ecf2; border: 1px solid #30384a; border-radius: 6px; padding: 6px 12px; cursor: pointer; font-size: 0.9rem; }
  nav button[aria-pressed="true"] { background: #2d5bff; border-color: #4d74ff; color: #fff; }
  main { max-width: 1200px; margin: 0 auto; padding: 20px; }
  .kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-bottom: 20px; }
  .kpi { background: #151922; border: 1px solid #262b36; border-radius: 8px; padding: 12px 14px; }
  .kpi .label { font-size: 0.78rem; color: #9aa4b5; text-transform: uppercase; letter-spacing: 0.04em; }
  .kpi .value { font-size: 1.4rem; font-weight: 600; margin-top: 4px; }
  .controls { display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 14px; }
  .controls input, .controls select { background: #151922; color: #e8ecf2; border: 1px solid #30384a; border-radius: 6px; padding: 6px 10px; }
  table { width: 100%; border-collapse: collapse; background: #151922; border: 1px solid #262b36; border-radius: 8px; overflow: hidden; }
  th, td { text-align: left; padding: 9px 12px; border-bottom: 1px solid #232834; font-size: 0.88rem; }
  th { background: #1a202c; color: #aeb8c9; font-weight: 600; }
  .ok { color: #5ce08c; }
  .bad { color: #ff7b7b; }
  textarea#css-editor { width: 100%; min-height: 260px; background: #11151d; color: #e8ecf2; border: 1px solid #30384a; border-radius: 8px; padding: 12px; font-family: ui-monospace, monospace; font-size: 0.88rem; box-sizing: border-box; }
  .evolve-actions { display: flex; gap: 10px; align-items: center; margin: 12px 0; flex-wrap: wrap; }
  .evolve-actions button { background: #2d5bff; color: #fff; border: 0; border-radius: 6px; padding: 8px 14px; cursor: pointer; font-weight: 500; }
  .evolve-actions button.secondary { background: #1f2633; border: 1px solid #30384a; }
  .card { background: #151922; border: 1px solid #262b36; border-radius: 8px; padding: 14px; margin-bottom: 14px; }
  pre { overflow: auto; max-height: 360px; background: #11151d; padding: 12px; border-radius: 6px; font-size: 0.82rem; }
</style>
</head>
<body>
<header>
  <h1>Entaxis UI &middot; Local Review &amp; Evolve</h1>
  <nav role="tablist">
    <button id="tab-measurements" type="button" aria-pressed="true">Measurements</button>
    <button id="tab-evolve" type="button" aria-pressed="false">Evolve UI</button>
    <button id="tab-raw" type="button" aria-pressed="false">Receipt JSON</button>
  </nav>
</header>
<main id="main">
  <p id="status" role="status">Loading local review receipt&hellip;</p>
  <section id="panel-measurements">
    <div id="review-kpis" class="kpis"></div>
    <div class="controls">
      <input id="filter-query" type="search" placeholder="Filter routes or findings&hellip;">
      <select id="filter-status">
        <option value="all">All rows</option>
        <option value="actionable">Actionable only</option>
        <option value="ok">Passing only</option>
      </select>
    </div>
    <table>
      <thead><tr><th>Route / Page</th><th>Width</th><th>Components</th><th>Actionable</th><th>Scroll</th><th>Status</th></tr></thead>
      <tbody id="measurements-body"></tbody>
    </table>
  </section>

  <section id="panel-evolve" hidden>
    <div class="card">
      <h2 style="margin-top:0">CSS Proposals &amp; Live Stylesheet (<code>entaxis.ui.css</code>)</h2>
      <p style="color:#9aa4b5">Propose scoped layout/spacing rules against this local review capture. Changes write only to <code>entaxis.ui.css</code> inside the review directory; policy checks run locally via <code>/runtime/spec_sim_web.wasm</code>.</p>
      <div class="evolve-actions">
        <button id="btn-suggest" type="button" class="secondary">Generate Compactness Proposal</button>
        <button id="btn-save-css" type="button">Save entaxis.ui.css</button>
        <button id="btn-verify-wasm" type="button" class="secondary">Check Runtime WASM</button>
        <span id="evolve-status" role="status"></span>
      </div>
      <textarea id="css-editor" spellcheck="false" placeholder="/* entaxis.ui.css overrides */"></textarea>
    </div>
  </section>

  <section id="panel-raw" hidden>
    <div class="card">
      <h2 style="margin-top:0">Static Review Receipt (<code>/_review.json</code>)</h2>
      <pre id="raw-json"></pre>
    </div>
  </section>
</main>
<script type="module">
import { loadSpecSimWeb } from "/runtime/spec-sim-web.js";

const $ = (id) => document.getElementById(id);
const panels = { measurements: $("panel-measurements"), evolve: $("panel-evolve"), raw: $("panel-raw") };
const tabs = { measurements: $("tab-measurements"), evolve: $("tab-evolve"), raw: $("tab-raw") };

function selectTab(name) {
  for (const [k, sec] of Object.entries(panels)) {
    sec.hidden = k !== name;
    tabs[k].setAttribute("aria-pressed", String(k === name));
  }
}
for (const [k, btn] of Object.entries(tabs)) btn.onclick = () => selectTab(k);

let rows = [];
let receipt = null;

function extractRows(doc) {
  if (!doc || typeof doc !== "object") return [];
  if (Array.isArray(doc.samples)) return doc.samples;
  if (Array.isArray(doc.arrivals)) return doc.arrivals;
  if (Array.isArray(doc.pages)) return doc.pages;
  if (Array.isArray(doc.routes)) return doc.routes;
  return [];
}

function renderTable() {
  const q = ($("filter-query").value || "").toLowerCase();
  const mode = $("filter-status").value;
  const tbody = $("measurements-body");
  tbody.textContent = "";
  for (const r of rows) {
    const route = r.path || r.route || r.page || r.name || "-";
    const width = r.width ?? r.viewport?.width ?? "-";
    const comps = r.components?.length ?? r.componentCount ?? r.observation?.components?.length ?? "-";
    const actionable = r.actionable ?? (Array.isArray(r.issues) ? r.issues.length : (Array.isArray(r.findings) ? r.findings.length : 0));
    const scroll = r.scroll ?? r.scrollChecks ?? "-";
    const isOk = r.ok !== undefined ? Boolean(r.ok) : actionable === 0;
    if (mode === "actionable" && actionable === 0) continue;
    if (mode === "ok" && !isOk) continue;
    if (q && !JSON.stringify(r).toLowerCase().includes(q)) continue;
    const tr = tbody.insertRow();
    tr.insertCell().textContent = String(route);
    tr.insertCell().textContent = String(width);
    tr.insertCell().textContent = String(comps);
    tr.insertCell().textContent = String(actionable);
    tr.insertCell().textContent = String(scroll);
    const st = tr.insertCell();
    st.textContent = isOk ? "OK" : "Actionable";
    st.className = isOk ? "ok" : "bad";
  }
}

$("filter-query").oninput = renderTable;
$("filter-status").onchange = renderTable;

function renderKpis(doc) {
  const box = $("review-kpis");
  box.textContent = "";
  const cov = doc.coverage || doc.verdict?.coverage || doc.summary || {};
  const entries = [
    ["Status", doc.passed === false || doc.ok === false ? "Needs Review" : "Passed"],
    ["Samples", rows.length],
    ["Actionable", cov.actionable ?? rows.reduce((n, r) => n + (Number(r.actionable) || 0), 0)],
    ["Planned", cov.planned ?? "-"],
    ["Checked", cov.checked ?? "-"],
    ["Failed", cov.failed ?? 0],
  ];
  for (const [label, value] of entries) {
    const div = document.createElement("div");
    div.className = "kpi";
    div.innerHTML = '<div class="label"></div><div class="value"></div>';
    div.querySelector(".label").textContent = label;
    div.querySelector(".value").textContent = String(value);
    box.append(div);
  }
}

async function loadCss() {
  const r = await fetch("/api/store/read?path=entaxis.ui.css", { cache: "no-store" });
  if (r.ok) $("css-editor").value = await r.text();
}

$("btn-suggest").onclick = () => {
  const existing = $("css-editor").value.trim();
  const proposal = [
    "/* Proposed spacing & overflow guardrails (Evolve UI) */",
    "main { max-width: 100%; overflow-x: clip; }",
    "table { max-width: 100%; border-collapse: collapse; }",
    "section + section { margin-block-start: 1rem; }",
  ].join("\n");
  $("css-editor").value = existing ? existing + "\n\n" + proposal : proposal;
  $("evolve-status").textContent = "Proposal inserted; review and save to apply.";
};

$("btn-save-css").onclick = async () => {
  const resp = await fetch("/api/store/write?path=entaxis.ui.css", {
    method: "PUT",
    headers: { "Content-Type": "text/css; charset=utf-8" },
    body: $("css-editor").value,
  });
  $("evolve-status").textContent = resp.ok ? "Saved entaxis.ui.css." : "Save failed: " + resp.status;
};

$("btn-verify-wasm").onclick = async () => {
  try {
    const sim = await loadSpecSimWeb("/runtime/spec_sim_web.wasm");
    $("evolve-status").textContent = "Native runtime ready: " + sim.version();
  } catch (err) {
    $("evolve-status").textContent = "WASM error: " + err.message;
  }
};

(async () => {
  try {
    let r = await fetch("/_review.json", { cache: "no-store" });
    if (!r.ok) r = await fetch("/build/ui-review.json", { cache: "no-store" });
    if (!r.ok) throw new Error("No static-review.json or ui-review.json found in review directory");
    receipt = await r.json();
    rows = extractRows(receipt);
    renderKpis(receipt);
    renderTable();
    $("raw-json").textContent = JSON.stringify(receipt, null, 2);
    $("status").textContent = "Loaded review receipt (" + rows.length + " sample rows).";
    await loadCss();
  } catch (err) {
    $("status").textContent = "Error: " + err.message;
  }
})();
</script>
</body>
</html>
`

// serveLocalReview serves a local static review or UI directory on loopback 127.0.0.1 with the
// interactive Measurements + Evolve UI at `/` (when no `index.html` exists) and the embedded
// zero-import spec_sim_web.wasm and spec-sim-web.js runtime — zero Zig or legacy entaxis-systems
// dependency required (#57b, #57d).
func serveLocalReview(dir string, port int, open bool) error {
	absDir, err := filepath.Abs(dir)
	if err != nil {
		return err
	}
	gz, err := gzip.NewReader(bytes.NewReader(interpreter))
	if err != nil {
		return fmt.Errorf("decompress spec_sim_web.wasm.gz: %w", err)
	}
	wasmBytes, err := io.ReadAll(gz)
	_ = gz.Close()
	if err != nil {
		return fmt.Errorf("read spec_sim_web.wasm: %w", err)
	}

	runnerAssets, _ := fs.Sub(runner, "runner/assets")
	siteAssets, _ := fs.Sub(runner, "website/assets")
	fileServer := http.FileServer(http.Dir(absDir))

	mux := http.NewServeMux()
	mux.HandleFunc("/runtime/spec_sim_web.wasm", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/wasm")
		w.Header().Set("Cache-Control", "no-store")
		_, _ = w.Write(wasmBytes)
	})
	mux.HandleFunc("/runtime/spec-sim-web.js", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/javascript; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		_, _ = w.Write(simWebLoader)
	})
	mux.HandleFunc("/studio/assets/", func(w http.ResponseWriter, r *http.Request) {
		name := strings.TrimPrefix(r.URL.Path, "/studio/assets/")
		if data, err := fs.ReadFile(runnerAssets, name); err == nil {
			serveAssetBytes(w, name, data)
			return
		}
		if data, err := fs.ReadFile(siteAssets, name); err == nil {
			serveAssetBytes(w, name, data)
			return
		}
		http.NotFound(w, r)
	})
	mux.HandleFunc("/_review.json", func(w http.ResponseWriter, r *http.Request) {
		for _, candidate := range []string{
			filepath.Join(absDir, "build", "static-review.json"),
			filepath.Join(absDir, "build", "ui-review.json"),
		} {
			if data, err := os.ReadFile(candidate); err == nil {
				w.Header().Set("Content-Type", "application/json; charset=utf-8")
				w.Header().Set("Cache-Control", "no-store")
				_, _ = w.Write(data)
				return
			}
		}
		http.Error(w, "review receipt not found", http.StatusNotFound)
	})
	mux.HandleFunc("/api/store/digest", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Query().Get("path") != "entaxis.ui.css" {
			http.Error(w, "unsupported path", http.StatusBadRequest)
			return
		}
		w.Header().Set("Content-Type", "application/json; charset=utf-8")
		data, err := os.ReadFile(filepath.Join(absDir, "entaxis.ui.css"))
		if err != nil {
			_, _ = w.Write([]byte("null\n"))
			return
		}
		sum := sha256.Sum256(data)
		_ = json.NewEncoder(w).Encode(fmt.Sprintf("%x", sum))
	})
	mux.HandleFunc("/api/store/read", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Query().Get("path") != "entaxis.ui.css" {
			http.Error(w, "unsupported path", http.StatusBadRequest)
			return
		}
		data, err := os.ReadFile(filepath.Join(absDir, "entaxis.ui.css"))
		if err != nil {
			http.NotFound(w, r)
			return
		}
		w.Header().Set("Content-Type", "text/css; charset=utf-8")
		w.Header().Set("Cache-Control", "no-store")
		_, _ = w.Write(data)
	})
	mux.HandleFunc("/api/store/write", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != http.MethodPut && r.Method != http.MethodPost {
			http.Error(w, "method not allowed", http.StatusMethodNotAllowed)
			return
		}
		if r.URL.Query().Get("path") != "entaxis.ui.css" {
			http.Error(w, "unsupported path", http.StatusBadRequest)
			return
		}
		body, err := io.ReadAll(io.LimitReader(r.Body, 1<<20))
		if err != nil {
			http.Error(w, err.Error(), http.StatusBadRequest)
			return
		}
		if err := os.WriteFile(filepath.Join(absDir, "entaxis.ui.css"), body, 0o600); err != nil {
			http.Error(w, err.Error(), http.StatusInternalServerError)
			return
		}
		w.WriteHeader(http.StatusNoContent)
	})
	mux.HandleFunc("/", func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/" {
			if _, err := os.Stat(filepath.Join(absDir, "index.html")); err != nil {
				w.Header().Set("Content-Type", "text/html; charset=utf-8")
				w.Header().Set("Cache-Control", "no-store")
				_, _ = w.Write([]byte(localReviewHTML))
				return
			}
		}
		fileServer.ServeHTTP(w, r)
	})

	addr := fmt.Sprintf("127.0.0.1:%d", port)
	ln, err := net.Listen("tcp", addr)
	if err != nil {
		return err
	}
	link := "http://" + ln.Addr().String() + "/"
	fmt.Println(link)
	if open {
		openRunner(link)
	}

	srv := &http.Server{Handler: mux}
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	go func() {
		<-ctx.Done()
		shutCtx, cancel := context.WithTimeout(context.Background(), 2*time.Second)
		defer cancel()
		_ = srv.Shutdown(shutCtx)
	}()
	if err := srv.Serve(ln); err != nil && err != http.ErrServerClosed {
		return err
	}
	return nil
}

func serveAssetBytes(w http.ResponseWriter, name string, data []byte) {
	switch filepath.Ext(name) {
	case ".css":
		w.Header().Set("Content-Type", "text/css; charset=utf-8")
	case ".js":
		w.Header().Set("Content-Type", "text/javascript; charset=utf-8")
	case ".svg":
		w.Header().Set("Content-Type", "image/svg+xml")
	case ".woff2":
		w.Header().Set("Content-Type", "font/woff2")
	default:
		w.Header().Set("Content-Type", "application/octet-stream")
	}
	w.Header().Set("Cache-Control", "no-store")
	_, _ = w.Write(data)
}

// Entaxis serves the developer application and watches the selected world.
// Its event stream drives the browser. The CLI only owns the child lifetime.
func serve(root, work string, args []string, open bool) error {
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()
	cmd := engine(ctx, root, work, "systems", args)
	log, err := cmd.StderrPipe()
	if err != nil {
		return err
	}
	if err = cmd.Start(); err != nil {
		return err
	}
	lines := bufio.NewScanner(log)
	for lines.Scan() {
		line := lines.Text()
		if address, ok := strings.CutPrefix(line, "world model at http://127.0.0.1:"); ok {
			link := "http://127.0.0.1:" + strings.TrimSuffix(address, "/") + "/site/index.html"
			fmt.Println(link)
			if open {
				openRunner(link)
			}
		} else {
			fmt.Fprintln(os.Stderr, line)
		}
	}
	if lines.Err() != nil {
		stop()
		_ = cmd.Wait()
		return lines.Err()
	}
	err = cmd.Wait()
	if ctx.Err() != nil {
		return nil
	}
	return err
}
