systems 2

/// Direct HTTP for served browser applications. The catalog owns the page renderer. This opt-in
/// target supplies its session function and projects no service state.
package entaxis-ui-http-web;
use entaxis-ui-http, browser-app;

/// Helper: read a field or param from a value-held app declaration without decl() or bapp_param().
fn http_app_field(d: Any, key: String, fallback: Any) -> Any {
    if type_of(d) != "map" {
        fallback
    } else if has(d, key) {
        d[key]
    } else if has(d, "params") && type_of(d.params) == "map" && has(d.params, key) {
        d.params[key]
    } else {
        fallback
    }
}

/// Helper: extract a field->type record map from a value-held declaration without decl().
fn http_record_of(t: Any) -> Map<String, String> {
    if type_of(t) == "map" { default(t.record, t) } else { {} }
}

/// `http_app_uses` reads the world: its body is in the world file, its value open (F20).
fn http_app_uses(app: String, opening: String) -> List<entaxis-ui-http::HttpUse>;

/// `http_app_bindings` reads the world: its body is in the world file, its value open (F20).
fn http_app_bindings(placement: String, names: List<String>) -> List<entaxis-ui-http::HttpBinding>;

/// `http_app_session` reads the world: its body is in the world file, its value open (F20).
fn http_app_session(app: String) -> entaxis-ui-http::HttpSession;

/// `http_session_record` reads the world: its body is in the world file, its value open (F20).
fn http_session_record(t: String, optional: Bool) -> Map<String, String>;

/// `http_app_session_problems` reads the world: its body is in the world file, its value open (F20).
fn http_app_session_problems(app: String) -> List<String>;

/// `http_app_problems` reads the world: its body is in the world file, its value open (F20).
fn http_app_problems(app: String, opening: String) -> List<String>;

/// `http_app_script` reads the world: its body is in the world file, its value open (F20).
fn http_app_script(app: String, opening: String) -> String;

/// Decl-free variant: uses an application declaration value already held by the caller.
fn http_app_uses_from(app_decl: Any, opening: String) -> List<entaxis-ui-http::HttpUse> {
    let screens = http_app_field(app_decl, "screens", []);
    let entries = flatten(map(screens, |s| default(s.elements, [])));
    map(
        filter(entries, |e| contains(["operation", "query"], bapp_element_kind(e))),
        |e| {
            name: default(e.binds.operation, default(e.binds.query, "")),
            query: bapp_element_kind(e) == "query",
            fields: keys(default(e.binds.input, {})),
            opening: false,
        },
    )
        + (if opening == "" {
            []
        } else {
            [{name: opening, query: false, fields: [], opening: true}]
        })
}

/// Decl-free session shape from an application declaration value.
fn http_app_session_from(app_decl: Any) -> entaxis-ui-http::HttpSession {
    let d = app_decl;
    let name = http_app_field(d, "session_read", "");
    let screens = http_app_field(d, "screens", []);
    let fields = flatten(map(screens, |s| default(s.elements, [])));
    let query = find(fields, |e| default(e.binds.query, "") == name);
    {
        read: name,
        input: if name == "" { {} } else { default(query.binds.input, {}) },
        identity: http_app_field(d, "session_identity", []),
        logout: http_app_field(d, "logout_link", ""),
        precondition: http_app_field(d, "session_precondition", ""),
        readback: http_app_field(d, "session_readback", ""),
    }
}

/// Decl-free session checks from an application declaration value (pure systems 2, no decl()).
fn http_app_session_problems_from(app_decl: Any) -> List<String> {
    let d = app_decl;
    let placed = http_app_field(d, "placement", "");
    let session = http_app_session_from(d);
    let screens = http_app_field(d, "screens", []);
    let fields = flatten(map(screens, |s| default(s.elements, [])));
    let uses = filter(fields, |e| default(e.binds.query, "") == session.read);
    let fixed = session.read != "" && len(uses) > 0
        && all(uses, |e| default(e.binds.input, {}) == session.input)
        && all(
            keys(session.input),
            |k| type_of(session.input[k]) == "string"
                && bapp_input(placed, session.input[k], "string").from == "literal",
        );
    let shows = default(default(d.shows, {}).operations, {});
    let ops = if has(d, "operations") && type_of(d.operations) == "list" {
        d.operations
    } else {
        map(
            filter(keys(shows), |k| type_of(shows[k]) == "map"),
            |k| merge(shows[k], {name: k}),
        )
    };
    let query = find(ops, |o| o.name == session.read);
    let record = if query == null {
        {}
    } else {
        default(
            default(query.returns_type, {}).record,
            default(default(query.returns, {}).record, default(query.record, {})),
        )
    };
    let strings = filter(keys(record), |k| record[k] == "string");
    let calls = http_app_uses_from(d, "");
    http_session_problems(session, fixed, strings)
        + (if session.precondition == "" {
            []
        } else {
            map(
                filter(
                    calls,
                    |c| {
                        let op = find(ops, |o| o.name == c.name);
                        let t = default(op.input[session.precondition], {});
                        !http_precondition_ok(
                            session,
                            c,
                            default(op.http.body, []),
                            http_record_of(t),
                        )
                    },
                ),
                |c| c.name
                    + " needs a transport-only session_precondition matching session_identity",
            )
        })
        + (if session.readback == "" {
            []
        } else {
            map(
                filter(
                    filter(calls, |c| c.query && c.name != session.read),
                    |c| {
                        let op = find(ops, |o| o.name == c.name);
                        let reply = default(op.returns_type, default(op.returns, {}));
                        let field = default(default(reply, {}).record[session.readback], {});
                        !http_identity_fields(session, http_record_of(field))
                    },
                ),
                |c| c.name + " needs a required session_readback matching session_identity",
            )
        })
        + (if session.logout != ""
            && (session.logout == http_app_field(d, "refresh_link", "")
                || !any(fields, |e| e.id == session.logout && has(e, "link"))) {
            ["logout_link needs a separate existing link"]
        } else {
            []
        })
}
