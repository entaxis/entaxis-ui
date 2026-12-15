part entaxis-ui-site;

/// Check the visible sequence against the CLI, including a wider fallback, an impossible minimum
/// and a search which reaches both axes' lower bounds.
fn search_parity(min_card: Int, gap: Int) -> Bool {
    let cfg = {min_card: min_card, gap: gap, groups: [2, 3, 2, 7]};
    let start = live_next(null, cfg);
    let path = fold(
        range(36),
        {cursor: start, trace: [start.kept]},
        |a, i| {
            let b = live_next(a.cursor, cfg);
            {cursor: b, trace: if b.phase == "keep" { a.trace + [b.kept] } else { a.trace }}
        },
    );
    let batch = eui_fit_climb(cfg);
    path.trace == batch.trace && path.cursor.kept == batch.best
        && live_next(path.cursor, cfg) == path.cursor
        && path.cursor.turn == (if batch.best.feasible { len(batch.trace) * 3 } else { 0 })
}

examples search_parity {
    case(320, 16) => true;
    case(333, 32) => true;
    case(380, 16) => true;
    case(385, 16) => true;
    case(120, 0) => true;
}

/// Controls for the interactive fitting system. Input changes start a new experiment.
component SearchControls() {
    <div class="search-tools">
      <div class="search-actions">
        <button id="start" type="button" data-ui-action="play" aria-controls="search" aria-pressed="false" disabled="true">Run</button>
        <button id="step" type="button" data-ui-action="advance" aria-controls="search" disabled="true">Step</button>
        <button id="restart" type="button" data-ui-action="restart" aria-controls="search" disabled="true">Restart</button>
      </div>
      <div class="search-settings">
        <div>
          <label for="minimum">Min card (px)</label>
          <input type="number" id="minimum" min={120} max={520} step={1} value="320" required="true" />
        </div>
        <div>
          <label for="gap">Gap (px)</label>
          <input type="number" id="gap" min={0} max={64} step={1} value="16" required="true" />
        </div>
        <div>
          <label for="speed">Speed</label>
          <select id="speed">
            <option value="normal">1×</option>
            <option value="slow">0.5×</option>
            <option value="double">2×</option>
            <option value="fast">6×</option>
          </select>
        </div>
      </div>
    </div>
}

/// Each grid uses the same four groups, at the same viewport width.
component GridPreview(id: String, title: String) {
    <div class="preview-side">
      <p class="grid-label" id={id + "-label"}>{title}</p>
      <div class="grid-preview" id={id} data-ui-output="true" aria-hidden="true" />
      <p class="grid-caption" id={id + "-caption"} />
    </div>
}

/// A single view of the current pair, its pending neighbor and the earlier decisions.
component GridSearch() {
    let xs = map(range(6), |i| 544 + 64 * i);
    let ys = map(range(7), |i| 1280 - 64 * i);
    <noscript>
      <p>Enable JavaScript to step through the model locally. You can also run the search from the command line.</p>
    </noscript>
    <div id="search" hidden="true" data-turn="0" data-state="loading" aria-busy="true">
      <SearchControls />
      <div class="search-progress" role="status" aria-live="polite" aria-atomic="true">
        <span id="run-state">Loading</span>
        <span id="explanation">Starting the local Entaxis interpreter…</span>
      </div>
      <div class="search-charts">
        <section class="search-map">
          <div class="chart-heading">
            <h2>Search path</h2>
            <p id="turn">Turn 0</p>
          </div>
          <div class="chart-figures">
            <div>
              <p>Best score</p>
              <p id="best-score">—</p>
            </div>
            <div>
              <p>Trial score</p>
              <p id="trial-score">—</p>
            </div>
            <div>
              <p>Rows saved</p>
              <p id="saved">—</p>
            </div>
          </div>
          <div class="plot">
            <span class="y-axis">Two columns through (px)</span>
            <div id="y-ticks" aria-hidden="true">
              <Each of={let.ys} as="y">
                <span>{str(y)}</span>
              </Each>
            </div>
            <div id="points" aria-hidden="true">
              <Each of={let.ys} as="y">
                <Each of={let.xs} as="x">
                  <div class="point" id={"point-" + str(x) + "-" + str(y)}>
                    <span />
                  </div>
                </Each>
              </Each>
            </div>
            <div id="x-ticks" aria-hidden="true">
              <Each of={let.xs} as="x">
                <span>{str(x)}</span>
              </Each>
            </div>
            <span class="x-axis">One column through (px)</span>
          </div>
          <p class="chart-legend">
            <span class="mark-kept">Kept</span>
            <span class="mark-trial">Trial</span>
            <span class="mark-invalid">Too narrow</span>
          </p>
        </section>
        <section class="search-preview">
          <div class="chart-heading">
            <h2>Card layout</h2>
            <p id="screen-width" />
          </div>
          <div class="pair">
            <GridPreview id="before" title="Current" />
            <GridPreview id="cards" title="Trial" />
          </div>
          <p id="constraint" />
        </section>
      </div>
      <section class="search-record">
        <div class="chart-heading">
          <h2>Decisions</h2>
          <p>Newest first</p>
        </div>
        <ol id="rounds" data-ui-output="true" />
      </section>
      <details class="search-notes">
        <summary>How the score works</summary>
        <p>Each dot represents two breakpoints. A trial moves one breakpoint down by 64 px, so the grid can add a column sooner. The model tests each direction before keeping the best improvement.</p>
        <p>The tutorial has four groups of 2, 3, 2 and 7 cards. Add their row counts at each viewport width from 320 to 1,440 px. A lower total means fewer rows across those widths.</p>
        <p>The minimum applies to multi-column layouts. The comparison shows the first width affected by each trial. The narrowest card can occur at a different width.</p>
        <p>Changing either size restarts the search. It runs locally and leaves the published tutorial unchanged.</p>
      </details>
      <div hidden="true">
        <pre id="fit-source">{spec_source("entaxis-ui-fitting").text}</pre>
        <pre id="watch-source">{spec_source("entaxis-ui-climb").text}</pre>
      </div>
    </div>
}
