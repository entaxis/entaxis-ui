/// The private test application. Only its scenario catalog is needed for the initial page.
package entaxis-ui-runner;
use entaxis-ui-code-web, html;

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

    operation prepare() {
        let cases = params.project.scenarios;
        require len(cases) > 0 && contains(
                    pluck(cases, "name"),
                    params.project.selected,
                ) else missing-scenario;
        update {
            files: {"index.html": Runner(params.project), "code.css": code_styles()},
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
      <h2>Scenarios</h2>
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

/// The native Entaxis server feeds the live view and the scenario inspector together.
component LivePage() {
    <section id="live">
      <div class="live-tools">
        <h1>Live preview</h1>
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
      <p id="build-status" role="status">Connecting to Entaxis…</p>
      <p id="build-error" role="alert" hidden="true" />
      <div id="canvas">
        <div id="application" />
      </div>
      <p id="page-latency" />
      <section id="ui-tuning" hidden="true">
        <div class="selected">
          <h2>App performance and layout</h2>
          <div class="buttons">
            <button type="button" id="ui-search">Search variants</button>
            <button type="button" id="ui-objective" hidden="true">Run objective</button>
            <button type="button" id="ui-toggle" hidden="true">Preview change</button>
            <button type="button" id="ui-accept" hidden="true">Accept</button>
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
        <details id="ui-components">
          <summary id="ui-count">Component KPIs</summary>
          <p>Each score adds the component height and positive vertical margins at each visible width. Lower is better. Nested scores overlap. Open any row for measurements.</p>
          <div class="component-controls">
            <label for="ui-filter">Find</label>
            <input id="ui-filter" type="search" placeholder="Page or component" />
            <label>
              <input id="ui-improved" type="checkbox" />
              {" Improved only"}
            </label>
          </div>
          <div id="ui-list" />
          <button type="button" id="ui-more">Show more</button>
        </details>
        <div id="ui-shots" hidden="true">
          <div class="live-tools">
            <div>
              <label for="ui-target">Screenshot</label>
              <select id="ui-target" />
            </div>
            <div>
              <label for="ui-width">Width</label>
              <select id="ui-width">
                <option value="390">Mobile · 390</option>
                <option value="768">Tablet · 768</option>
                <option value="1280">Desktop · 1280</option>
              </select>
            </div>
          </div>
          <div class="pair">
            <div id="ui-current" />
            <div id="ui-proposed" />
          </div>
        </div>
        <details id="ui-ranked" hidden="true">
          <summary>Search passes</summary>
          <ol id="ui-ranking" />
        </details>
      </section>
    </section>
}

/// A local tool, with no route from an ordinary application.
component Runner(project: Catalog) {
    let title = if project.live {
        "Development · Entaxis UI"
    } else {
        "Scenario runner · Entaxis UI"
    };
    let mode = if project.live { "Development" } else { "Local session" };
    let hint = if project.live {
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
          <script src="project.js" defer="true" />
          <script src="preview.js" defer="true" />
          <script src="screenshots.js" defer="true" />
          <script src="geometry.js" defer="true" />
          <script src="evolve.js" defer="true" />
          <script src="components.js" defer="true" />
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
              <small>UI</small>
            </div>
            <If test={project.live}>
              <button id="ui-evolve" type="button" disabled="true">Evolve UI</button>
              <Else>
                <p>{let.mode}</p>
              </Else>
            </If>
          </header>
          <If test={project.live}>
            <LivePage />
          </If>
          <div class="head">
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
