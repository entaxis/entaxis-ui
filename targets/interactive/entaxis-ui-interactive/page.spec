part entaxis-ui-interactive;

/// The external binding emitted only for an interactive profile.
element script {
    attributes: {src: "url", defer: "bool"};
}

/// The shell owns the book jacket and the draft. The public projection owns the action,
/// its accessible label and status. Unknown on startup until the first offer arrives.
component LendingPage(view: entaxis-ui::BorrowView) {
    <doctype/>
    <html lang="en">
        <head>
            <meta charset="utf-8"/>
            <meta name="viewport" content="width=device-width, initial-scale=1"/>
            <title>The state space · Entaxis library</title>
            <link rel="stylesheet" href="library.css"/>
            <script src="library.js" defer/>
        </head>
        <body>
            <header><span class="mark" aria-hidden="true">[ ]</span>Entaxis library</header>
            <main>
                <article aria-labelledby="book" data-library={view.book}>
                    <div class="jacket" aria-hidden="true">
                        <span class="series">Entaxis editions</span>
                        <div class="rings"><span></span></div>
                        <span class="issue">04</span>
                    </div>
                    <div class="details">
                        <p class="series">Field guide · 04</p>
                        <h1 id="book">The state space</h1>
                        <p class="blurb">Explore reachable states and trace how one choice changes the next.</p>
                        <div class="controls">
                            <button id="borrow" type="button" aria-describedby="status" disabled={!view.enabled} data-action={view.action}>{view.label}</button>
                            <button id="refresh" type="button">Refresh</button>
                        </div>
                        <p id="status" role="status" aria-live="polite">{view.message}</p>
                        <label for="draft">Reading note</label>
                        <textarea id="draft" rows={2} placeholder="What would you like to explore?" aria-describedby="privacy"></textarea>
                        <small id="privacy">Only on this page. Cleared when you leave.</small>
                    </div>
                </article>
            </main>
            <footer>Practice library · Loans reset with the host</footer>
        </body>
    </html>
}

/// Translation is atomic. The static target never receives a disabled placeholder.
struct LibraryArtifacts {
    findings: List<entaxis-ui-engine::UiFinding>,
    files: Map<String, String>,
}

/// T01. Validate before emitting the shell, binding program or styles.
fn library_artifacts(target: String) -> LibraryArtifacts {
    let d = eui_borrow_definition();
    let program = eui_compile(d,target);
    let diagnostics = if target == "web-interactive/1" || len(program.findings) > 0 {
        program.findings
    } else {
        [eui_issue(d,d.root,target,"compile","UI401","Interactive web only")]
    };
    let initial = eui_borrow("state","unknown","Checking availability…",0);
    {
        findings: diagnostics,
        files: if len(diagnostics) == 0 {
            {"index.html": LendingPage(initial), "library.js": library_binding(), "library.css": library_sheet()}
        } else { {} },
    }
}

/// A target mismatch returns only the stable diagnostic.
fn library_check(target: String) -> String {
    let result = library_artifacts(target);
    if len(result.findings) == 0 { join_with(sort_by(keys(result.files),|k| k),",") }
    else if len(keys(result.files)) == 0 { result.findings[0].code }
    else { "partial-output" }
}

examples library_check {
    case("web-static/1") => "UI401";
    case("web-interactive/1") => "index.html,library.css,library.js";
    case("headless/1") => "UI401";
}
