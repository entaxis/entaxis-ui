systems 2

/// The page of a declared app whose operations reach a served unit over the routes of that unit's
/// table.
///
/// The catalog (`browser-app`) writes the page of a `DeclaredApp`: its document, its style, its
/// resolved screens and the script that draws them. This package replaces one file of that page,
/// the script: `http_app_script` binds each operation and each query of the screens to the one
/// route the table has for it. The package `entaxis-ui-http` holds the contract that the requests
/// of the page speak.
///
/// The app is served with `credentials: none`. A session (`include`) and a token (`bearer`) are
/// refused by name.
package entaxis-ui-http-web;
use browser-app, entaxis-ui-http;

/// What a page does besides the requests of its screens.
struct HttpPage {
    /// A command without inputs that the page sends once, before it reads anything.
    opening: String?,
    /// The id of a link that draws the screen again and keeps what the person has typed.
    refresh: String?,
}

/// The session part of the page's script.
fn http_js_session() -> String;

/// The elements of all screens of an app.
fn http_app_elements(app: browser-app::DeclaredApp) -> List<Any> {
    flatten(map(app.screens, |s| default(s.elements, [])))
}

/// The operations and the queries that an app shows of its placed system.
fn http_app_operations(app: browser-app::DeclaredApp) -> List<entaxis-ui-http::HttpOperation> {
    let shown = default(app.shows.operations, {});
    map(
        keys(shown),
        |k| {name: k, query: shown[k].kind == "query", input: default(shown[k].input, {})},
    )
}

/// Every request that the screens of an app make, and the opening command.
fn http_app_uses(app: browser-app::DeclaredApp,
    page: HttpPage) -> List<entaxis-ui-http::HttpUse> {
    let bound = filter(
        http_app_elements(app),
        |e| contains(["operation", "query"], bapp_element_kind(e)),
    );
    let opening = default(page.opening, "");
    map(
        bound,
        |e| {
            name: default(e.binds.operation, default(e.binds.query, "")),
            fields: keys(default(e.binds.input, {})),
            opening: false,
        },
    )
        + (if opening == "" { [] } else { [{name: opening, fields: [], opening: true}] })
}

/// What an app declares that this page does not serve.
fn http_app_unserved(app: browser-app::DeclaredApp, page: HttpPage) -> List<String> {
    let t = bapp_transport(app);
    let credentials = default(t.credentials, "bearer");
    let fields = http_app_elements(app);
    let refresh = default(page.refresh, "");
    let chained = filter(fields, |e| len(default(default(e.binds, {}).then, [])) > 0);
    filter(
        [
            if t.kind == "served" { "" } else { "the transport " + t.kind
                + " has no routes: a page over routes needs a served app" },
            if t.kind == "served" && credentials != "none" {
                "credentials " + credentials + " are not served: this page sends no credential"
            } else {
                ""
            },
            if http_origin_ok(t.base) { "" } else { "the base " + t.base + " is no origin" },
            if len(chained) > 0 {
                "a chain of operations is not served: "
                    + join_with(map(chained, |e| default(e.id, "?")), ", ")
            } else {
                ""
            },
            if refresh != "" && !any(fields, |e| default(e.id, "") == refresh && has(e, "link")) {
                "refresh " + refresh + " names no link of a screen"
            } else {
                ""
            },
        ],
        |p| p != "",
    )
}

/// Every reason why the page of an app cannot be written over a route table. Each operation that a
/// screen uses counts, on every screen of the app.
fn http_app_problems(app: browser-app::DeclaredApp, table: entaxis-ui-http::RouteTable,
    page: HttpPage) -> List<String> {
    let ops = http_app_operations(app);
    let found = flatten(
        map(http_app_uses(app, page), |c| http_use_problems(c, ops, app.placement, table)),
    );
    bapp_problems(app) + http_app_unserved(app, page) + http_table_problems(table)
        + sorted(set(found))
}

/// The routes the page sends its requests to: those of the operations its screens use, and no other
/// of the table.
fn http_app_routes(app: browser-app::DeclaredApp, table: entaxis-ui-http::RouteTable,
    page: HttpPage) -> List<entaxis-ui-http::HttpRequestPlan> {
    let used = map(http_app_uses(app, page), |c| c.name);
    let ops = filter(http_app_operations(app), |o| contains(used, o.name));
    flatten(
        map(
            ops,
            |o| map(
                http_routes_of(table, app.placement, o),
                |r| http_request_plan(o, r),
            ),
        ),
    )
}

/// The script of the page of an app (`app.js`), or nothing when `http_app_problems` names a
/// problem. The page carries the digest of the table it was written from.
fn http_app_script(app: browser-app::DeclaredApp, table: entaxis-ui-http::RouteTable,
    page: HttpPage) -> String {
    let policy = {
        app: app.name,
        placement: app.placement,
        base: bapp_transport(app).base,
        digest: table.digest,
        opening: default(page.opening, ""),
        refresh: default(page.refresh, ""),
        routes: http_app_routes(app, table, page),
    };
    if len(http_app_problems(app, table, page)) != 0 {
        ""
    } else {
        bapp_js_head() + "      const policy = " + to_json(policy) + ";\n" + http_js_session()
            + bapp_js_tail()
            + (if any(http_app_elements(app), |e| has(e, "link")) { bapp_js_link() } else { "" })
            + bapp_js_end()
    }
}

/// The files of the page of an app: path in the page directory to content.
fn http_app_files(app: browser-app::DeclaredApp, table: entaxis-ui-http::RouteTable,
    page: HttpPage) -> Map<String> {
    merge(bapp_files(app), {"app.js": http_app_script(app, table, page)})
}

/// The writer of the page of an app over a route table. It refuses an app with a problem and names
/// each one.
#[abstract(true)]
system HttpAppPage {
    params {
        app: browser-app::DeclaredApp = blank_app();
        /// The table of the build that serves the app's placed system.
        table: entaxis-ui-http::RouteTable = {format: "", build: "", digest: "", routes: []};
        page: HttpPage = {};
    }

    state {
        /// Path in the page directory to content.
        files: Map<String> = {};
    }

    operation render() {
        #[data({problems: http_app_problems(params.app, params.table, params.page)})]
        require len(http_app_problems(params.app, params.table, params.page)) == 0 else app;
        update {
            files: http_app_files(params.app, params.table, params.page),
        }
    }
}
