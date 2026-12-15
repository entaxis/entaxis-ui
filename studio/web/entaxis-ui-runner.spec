/// Studio renders local projects and explicitly published browser examples.
package entaxis-ui-runner;
use entaxis-ui-code-web, entaxis-ui-styles, entaxis-ui-surface-web, html;

/// Inspect the trace of a declared Entaxis scenario.
domain scenarios;

/// The local tool supplies the catalog from the selected system.
struct Entry {
    name: String,
    summary: String,
    steps: Int,
    explore: Bool,
}

/// The initial selection comes from the command line or the project's journey.
struct Catalog {
    live: Bool,
    sandbox: Bool?,
    clean_build_ms: Int?,
    owner: String,
    selected: String,
    scenarios: List<Entry>,
}

/// The tool compiles this page independently from the application under test.
#[domain(scenarios)]
system App {
    params {
        project: Catalog = {
            live: false,
            owner: "account/Profile",
            selected: "save",
            scenarios: [{name: "save", summary: "Save a profile.", steps: 2, explore: true}],
        };
    }

    state {
        files: Map<String, String> = {};
    }

    /// A clean command invocation, measured once at dev startup. Omit for model-only projects.
    #[better(lower)]
    measure clean_build_ms: ms = params.project.clean_build_ms;

    operation prepare() {
        let cases = params.project.scenarios;
        require len(cases) > 0 && contains(
                    pluck(cases, "name"),
                    params.project.selected,
                ) else missing-scenario;
        update {
            files: {
                "index.html": Runner(params.project),
                "code.css": code_styles(),
                "input.mjs": input_module(),
            },
        }
    }

    scenario build {
        step prepare();
        expect {
            contains(state.files["index.html"], "id=\"runner\"");
            contains(state.files["index.html"], "src=\"project.js\"") == params.project.live;
        }
    }
}

/// The catalog stays readable before the interpreter loads.
component ScenarioList(project: Catalog) {
    <section class="chooser">
      <h2>Declared scenarios</h2>
      <div id="cases">
        <Each of={project.scenarios} as="entry">
          <button type="button" value={entry.name}>
            <span class="case-name">{entry.name}</span>
            <span class="case-result">{str(entry.steps) + " steps"}</span>
            <span class="summary" hidden="true">{entry.summary}</span>
          </button>
        </Each>
      </div>
      <p id="overall" role="status">No runs yet</p>
    </section>
}

/// Each point is a separate call to the Entaxis explorer. Random walks run at the final depth.
component Exploration() {
    <section id="explore">
      <h2>Explore states</h2>
      <p>Chart states reached at each depth. Run additional random walks at the last depth.</p>
      <div class="explore-controls">
        <div>
          <label for="depth">Depth</label>
          <input id="depth" type="number" value="4" min={1} max={12} step={1} required="true" />
        </div>
        <div>
          <label for="walks">Random walks</label>
          <input id="walks" type="number" value="100" min={1} max={10000} step={1} required="true" />
        </div>
        <button type="button" id="explore-run">Explore</button>
      </div>
      <div id="chart" />
      <p id="coverage" role="status" />
      <div id="explore-detail" hidden="true">
        <CodeBlock id="evidence" filename="Exploration" language="JSON" source="{}" />
      </div>
    </section>
}

/// Local durations are independent of simulated time and the project's measures.
component Timings() {
    <section class="readings" aria-label="Browser timings">
      <dl>
        <div>
          <dt>Runner load</dt>
          <dd id="load-time">—</dd>
        </div>
        <div>
          <dt>Interpreter</dt>
          <dd id="boot-time">—</dd>
        </div>
        <div>
          <dt>Simulation</dt>
          <dd id="run-time">—</dd>
        </div>
        <div>
          <dt>Trace render</dt>
          <dd id="render-time">—</dd>
        </div>
      </dl>
      <details>
        <summary>How timings are measured</summary>
        <p>Runner load ends at the browser load event. The first run loads the project and starts the interpreter. Simulation includes checking the model and recording a trace.</p>
        <p>Trace render measures the browser update through the frame after the trace is drawn. It estimates when results are visible. The model reports its own measures separately.</p>
      </details>
    </section>
}

/// The page renderer is loaded only when a developer opens this section.
component PagePreview() {
    <details id="preview" hidden="true">
      <summary>Page preview</summary>
      <label for="page">Published page</label>
      <select id="page" />
      <p id="page-time" role="status" />
      <div id="mount" />
      <p>Static preview with local styles. Times cover this frame. Scripts, requests and navigation are disabled.</p>
    </details>
}

/// State and input are separate. A refused operation can be an expected step.
component TraceInspector() {
    <div id="trace" hidden="true">
      <section class="timeline">
        <h3>Steps</h3>
        <div id="steps" />
      </section>
      <section class="inspection">
        <div class="step-nav">
          <h3 id="step-title">Start</h3>
          <div class="buttons">
            <button type="button" id="previous">Previous</button>
            <button type="button" id="next">Next</button>
          </div>
        </div>
        <p id="outcome" role="status" />
        <CodeBlock id="state" filename="State" language="JSON" source="{}" />
        <div class="pair">
          <CodeBlock id="input" filename="Input" language="JSON" source="{}" />
          <CodeBlock id="result" filename="Result" language="JSON" source="{}" />
        </div>
        <div id="events-area" hidden="true">
          <CodeBlock id="events" filename="Events" language="JSON" source="[]" />
        </div>
        <div id="measures-area" hidden="true">
          <CodeBlock id="measures" filename="Scenario KPIs · final measures" language="JSON" source="{}" />
        </div>
      </section>
    </div>
}

/// Local observation inventory. The target supplies logical pixels and component paths.
component MeasurementTree() {
    <section id="app-metrics" hidden="true" aria-labelledby="metrics-title">
      <div class="live-tools">
        <h1 id="metrics-title">{"Measurements & KPIs"}</h1>
        <button type="button" id="back-metrics">Back to preview</button>
      </div>
      <p id="measurement-status" role="status">Waiting for the project…</p>
      <div id="metric-controls" class="live-tools">
        <button type="button" id="measure-all">Check all</button>
        <label for="walk-seed">Seed</label>
        <input type="number" id="walk-seed" min="0" max="2147483647" value="104729" />
        <label for="walk-depth">Visits</label>
        <input type="number" id="walk-depth" min="1" max="10000" value="24" />
        <button type="button" id="walk-tree">Random walk</button>
        <button type="button" id="compare-tree">Compare layouts</button>
        <button type="button" id="stop-tree" hidden="true">Stop</button>
      </div>
      <p id="tree-progress" role="status" />
      <div id="tree-trace" />
      <div class="library-work">
        <div class="library-tools">
          <label for="metric-query">Find a page or component</label>
          <input type="search" id="metric-query" placeholder="Page, path or control" />
          <div class="library-filters">
            <select id="metric-viewport" aria-label="Viewport" />
            <select id="metric-scope" aria-label="Show checks">
              <option value="all">All checks</option>
              <option value="failed">Violations</option>
              <option value="untested">Unchecked</option>
            </select>
          </div>
          <nav id="page-tree" aria-label="Site, pages and components" data-scroll="y" />
        </div>
        <div class="metric-column">
          <section id="metric-history" aria-labelledby="history-title">
            <h2 id="history-title">KPI history</h2>
            <p id="history-status" role="status" />
            <div id="history-tools" hidden="true">
              <label>
                Metric
                <select id="history-metric" />
              </label>
              <label>
                Baseline
                <select id="history-base" />
              </label>
            </div>
            <div id="history-plot" />
          </section>
          <section id="metric-detail" aria-label="Measurements and limits" />
        </div>
      </div>
    </section>
}

/// The catalog is built from the same world as the preview, including inactive controls.
component ComponentLibrary() {
    <section id="app-library" hidden="true" aria-labelledby="library-title">
      <div class="live-tools">
        <h1 id="library-title">Component library</h1>
        <button type="button" id="back-live">Back to preview</button>
      </div>
      <p id="library-count" role="status">Reading component declarations…</p>
      <div class="library-work">
        <div class="library-tools">
          <label for="library-query">Find a component</label>
          <input type="search" id="library-query" placeholder="Name, page or command" />
          <div class="library-filters">
            <select id="library-kind" aria-label="Component type">
              <option value="">All types</option>
              <option value="Field">Fields</option>
              <option value="Control">Controls</option>
              <option value="View">Page and shell views</option>
              <option value="Component">JSX components</option>
            </select>
            <select id="library-use" aria-label="Component usage">
              <option value="">All uses</option>
              <option value="used">Used</option>
              <option value="unused">Unused</option>
            </select>
          </div>
          <div id="library-list" role="region" aria-label="Component results" data-scroll="y" />
        </div>
        <section id="library-detail" aria-label="Component details" />
      </div>
    </section>
}

/// The native Entaxis server feeds the live view and the scenario inspector together.
component LivePage() {
    <section id="live">
      <div class="live-tools">
        <header>
          <h1>Live preview</h1>
          <p id="build-status" role="status">Connecting to Entaxis…</p>
        </header>
        <div>
          <label for="live-page">Page</label>
          <select id="live-page" />
        </div>
        <div>
          <label for="size">Width</label>
          <select id="size">
            <option value="0">Fit</option>
            <option value="390">Mobile · 390</option>
            <option value="768">Tablet · 768</option>
            <option value="1280">Desktop · 1280</option>
          </select>
        </div>
      </div>
      <p id="build-error" role="alert" hidden="true" />
      <div id="canvas">
        <div id="application" />
      </div>
      <p id="page-latency" />
      <section id="ui-stateful" hidden="true" aria-labelledby="ui-stateful-title">
        <div class="selected">
          <h2 id="ui-stateful-title">Stateful interactions</h2>
          <div class="buttons">
            <button type="button" id="ui-run-stateful">Run interactions</button>
            <button type="button" id="ui-replay-stateful" disabled="true">Replay</button>
          </div>
        </div>
        <p id="ui-stateful-status" role="status" />
        <div id="ui-stateful-results" />
      </section>
      <section id="ui-tuning" hidden="true">
        <div class="selected">
          <h2>App performance and layout</h2>
          <div class="buttons">
            <button type="button" id="ui-search">Search variants</button>
            <button type="button" id="ui-objective" hidden="true">Run objective</button>
            <button type="button" id="ui-undo" hidden="true">Undo</button>
          </div>
        </div>
        <p id="ui-summary" />
        <details id="ui-audit">
          <summary>Page checks and first paint</summary>
          <p>Each page loads in an isolated frame. Layout time covers browser reflow. Scroll values include the page and nested regions. Closed controls and inactive panels are excluded.</p>
          <div id="ui-pages" />
          <p id="ui-painted" />
        </details>
        <div id="ui-kpis" />
        <p id="ui-search-status" role="status" />
        <div id="ui-result" />
        <section id="ui-evidence" hidden="true" aria-labelledby="ui-evidence-title">
          <div class="selected">
            <h3 id="ui-evidence-title">Browser evidence</h3>
            <button type="button" id="ui-verify" hidden="true">Run keyboard checks</button>
          </div>
          <p id="ui-verdict" role="status" />
          <button type="button" id="ui-refine" hidden="true">Retry without blocked changes</button>
          <div id="ui-measured" hidden="true">
            <div class="selected">
              <label for="ui-evidence-sample">Page and viewport</label>
              <select id="ui-evidence-sample" />
              <button type="button" id="ui-replay" hidden="true">Try these steps</button>
            </div>
            <div id="ui-kpi-pair" />
            <details>
              <summary id="ui-coverage" />
              <ol id="ui-witnesses" />
            </details>
          </div>
          <div id="ui-replay-controls" hidden="true">
            <div class="selected">
              <h3 id="ui-replay-title">Manual replay</h3>
              <button type="button" id="ui-replay-close">Close</button>
            </div>
            <p id="ui-guidance" />
            <div id="ui-replay-host" />
          </div>
        </section>
        <section id="ui-shots" hidden="true" aria-labelledby="ui-proposal">
          <div class="selected">
            <h3 id="ui-proposal">Review changes</h3>
            <div class="buttons">
              <button type="button" id="ui-toggle" hidden="true">Preview change</button>
              <button type="button" id="ui-discard" hidden="true">Discard</button>
              <button type="button" id="ui-accept" hidden="true">Accept</button>
            </div>
          </div>
          <p id="ui-scope" />
          <div class="live-tools">
            <div>
              <label for="ui-route">Page</label>
              <select id="ui-route" />
            </div>
            <div>
              <label for="ui-target">Component</label>
              <select id="ui-target" />
            </div>
            <div>
              <label for="ui-width">Viewport</label>
              <select id="ui-width" />
            </div>
          </div>
          <div id="ui-deltas" aria-live="polite" />
          <div class="pair">
            <div id="ui-current" />
            <div id="ui-proposed" />
          </div>
        </section>
        <details id="ui-components">
          <summary id="ui-count">Component KPIs</summary>
          <p>Each score adds the component height and positive vertical margins at each visible width. Lower is better. Nested scores overlap. Open any row for measurements.</p>
          <div class="component-controls">
            <label for="ui-filter">Find</label>
            <input id="ui-filter" type="search" placeholder="Page or component" />
            <label>
              <input id="ui-improved" type="checkbox" />
              {" Smaller only"}
            </label>
          </div>
          <div id="ui-list" />
          <button type="button" id="ui-more">Show more</button>
        </details>
        <details id="ui-ranked" hidden="true">
          <summary>Search passes</summary>
          <ol id="ui-ranking" />
        </details>
      </section>
    </section>
}

/// A hosted example borrows the parent publication's verified interpreter and public assets.
component Runner(project: Catalog) {
    let sandbox = default(project.sandbox, false);
    let title = if sandbox {
        "Try Studio · Entaxis UI"
    } else if project.live {
        "Development · Entaxis UI"
    } else {
        "Scenario runner · Entaxis UI"
    };
    let mode = if project.live { "Development" } else { "Local session" };
    let hint = if sandbox {
        "Reload to reset this session. Run entaxis-ui dev website --ui in the repository to edit \
            files."
    } else if project.live {
        "Watching the project’s Entaxis source files."
    } else {
        "Private test files include project source. Rebuild after edits."
    };
    <doctype />
    {"\n"}
    <html lang="en">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <title>{let.title}</title>
        <link rel="icon" type="image/svg+xml" href="mark.svg" />
        <link rel="stylesheet" href="site.css" />
        <link rel="stylesheet" href="code.css" />
        <link rel="stylesheet" href="runner.css" />
        <script src="interpreter.js" defer="true" />
        <If test={project.live}>
          <If test={let.sandbox}>
            <script src="playground-runtime.js" defer="true" />
            <Else>
              <script src="project.js" defer="true" />
            </Else>
          </If>
          <script src="preview.js" defer="true" />
          <script src="screenshots.js" defer="true" />
          <script src="geometry.js" defer="true" />
          <script src="evolve.js" defer="true" />
          <script src="components.js" defer="true" />
          <script src="observation.js" defer="true" />
          <script src="history.js" defer="true" />
          <script src="metrics.js" defer="true" />
          <script src="replay.js" defer="true" />
          <script src="review.js" defer="true" />
          <script src="library.js" defer="true" />
          <script src="tuning.js" defer="true" />
          <script src="dev.js" defer="true" />
        </If>
        <script src="runner.js" defer="true" />
      </head>
      <body>
        <main id="runner">
          <header class="mast">
            <div class="identity">
              <img src="mark.svg" alt="" width="34" height="34" />
              <span>entaxis</span>
              <small>
                UI
                <If test={let.sandbox}>
                  {" Studio"}
                </If>
              </small>
              <If test={let.sandbox}>
                <a id="back-docs" href="index.html">Back to docs</a>
              </If>
            </div>
            <If test={project.live}>
              <div class="buttons">
                <button id="open-library" type="button" aria-controls="app-library" aria-expanded="false">Components</button>
                <button id="open-metrics" type="button" aria-controls="app-metrics" aria-expanded="false">Measurements</button>
                <button id="ui-evolve" type="button" disabled="true">Evolve UI</button>
              </div>
              <Else>
                <p>{let.mode}</p>
              </Else>
            </If>
          </header>
          <If test={let.sandbox}>
            <aside id="sandbox" aria-label="Try Studio">
              <div>
                <strong>Explore the docs</strong>
                <span>Changes stay in this tab.</span>
                <a class="inline" href="reference.html#runner-stateful" target="_blank" rel="noopener" aria-label="Run Books locally (opens a new tab)">Run Books locally</a>
              </div>
              <button id="quick-run" type="button" disabled="true">Run scenario</button>
            </aside>
          </If>
          <If test={project.live}>
            <div class="review-stats">
              <If test={default(project.clean_build_ms, -1) >= 0}>
                <span>
                  {"Clean build "}
                  <strong id="clean-build">{str(project.clean_build_ms) + " ms"}</strong>
                  {" ↓"}
                </span>
              </If>
              <span id="file-budget" />
              <button type="button" id="open-derived" hidden="true" aria-controls="app-derived" aria-expanded="false">Derived scenarios</button>
            </div>
            <section id="app-derived" hidden="true" aria-label="Derived scenarios">
              <div class="live-tools">
                <h1>Derived scenarios</h1>
                <button type="button" id="back-derived">Back to preview</button>
              </div>
              <p id="review-result" role="status" />
              <div id="review-kpis" />
              <div class="live-tools">
                <select id="review-kind" aria-label="Review type" />
                <input type="search" id="review-query" aria-label="Search derived cases" placeholder="Page, field or outcome" />
                <button id="review-more" type="button">More results</button>
              </div>
              <div class="live-tools">
                <button id="run-derived" type="button" hidden="true">Run matching</button>
                <button id="run-matrix" type="button" hidden="true">Check every command</button>
                <button id="stop-derived" type="button" hidden="true">Stop</button>
              </div>
              <p id="replay-note" />
              <p id="replay-status" role="status" />
              <div id="replay-detail" />
              <p id="review-size" />
              <div id="review-list" />
            </section>
            <MeasurementTree />
            <ComponentLibrary />
            <LivePage />
          </If>
          <div class="head" id="scenarios-run">
            <div>
              <h1>Scenario runner</h1>
              <p id="system">{project.owner}</p>
            </div>
            <div class="buttons">
              <button id="run-all" type="button">Run all</button>
              <button id="run" type="button">Run</button>
            </div>
          </div>
          <noscript>Enable JavaScript for the local runner.</noscript>
          <div class="workspace">
            <ScenarioList project={project} />
            <section class="detail">
              <div class="selected">
                <h2 id="scenario">{project.selected}</h2>
                <span id="status" role="status">Ready</span>
              </div>
              <p id="description" />
              <Timings />
              <p id="issue" role="alert" hidden="true" />
              <div id="empty">
                <h3>Inspect a run</h3>
                <p>Choose Run to see state, inputs and results at each step. The project loads on your first run and stays on this device.</p>
              </div>
              <PagePreview />
              <TraceInspector />
            </section>
          </div>
          <If test={project.scenarios[0].explore}>
            <Exploration />
          </If>
          <footer>{let.hint}</footer>
        </main>
      </body>
    </html>
}

/// Local scripts are declared by the tool. A project can supply no script or URL.
element script {
    attributes: {src: "url", defer: "bool"};
}
