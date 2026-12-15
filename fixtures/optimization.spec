/// A local publication with a tunable integer and one keyboard interaction.
package ui-optimization;
layer world;
use html;

/// A reading list with collapsible notes.
domain reading;

/// A smaller vertical inset saves space above and below each list.
#[domain(reading)]
system Site {
    params {
        inset: Int = 24;
    }

    state {
        ui_search: String = "compact";
        ui_target: String = "reading";
        files: Map<String, String> = {};
    }

    measure reserved_px = 2 * params.inset;

    operation build() {
        update {
            files: {"index.html": ReadingList(params.inset)},
        }
    }

    scenario publish {
        step build();
        expect {
            contains(state.files["index.html"], "Notes");
        }
    }

    objective compact {
        scenario: "publish";
        minimize: measures.reserved_px;
        subject_to: measures.reserved_px >= 24;
        vary: {inset: {min: 8, max: 24, step: 4}};
    }
}

/// The button keeps its original hit area as the surrounding space changes.
component ReadingList(inset: Int) {
    <doctype />
    <html lang="en">
      <head>
        <title>Reading list</title>
      </head>
      <body>
        <main id="reading" style={"padding-block: " + str(inset) + "px"}>
          <h1>Reading list</h1>
          <details>
            <summary id="notes" style="min-height: 48px">Notes</summary>
            <p>Two books are available.</p>
          </details>
        </main>
      </body>
    </html>
}
