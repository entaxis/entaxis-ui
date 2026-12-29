// web/entaxis-ui-http-web.spec: the world pieces of the systems/1 file, taken out by the systems/1 → systems/N converter
// (spec-formats docs/systems-n-design.md §3.3), as written.

package entaxis-ui-http-web;
use entaxis-ui-http, browser-app;

/// Collect the calls from the same screen declarations that the catalog renders. Chained operations
/// cannot be made atomic by submitting independent HTTP requests.
fn http_app_uses(app: String, opening: String) -> List<entaxis-ui-http::HttpUse> {
    let screens = default(bapp_param(decl(app), "screens"), []);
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

/// One direct route. A gateway field is used only when checking the declaration. No header names,
/// credentials or application input values enter the generated plan.
fn http_app_bindings(placement: String, names: List<String>) -> List<entaxis-ui-http::HttpBinding> {
    let ops = default(default(decl(placement), {}).operations, []);
    map(
        filter(ops, |o| contains(names, default(o.name, "")) && has(o, "http")),
        |o| {
            route: {
                name: o.name,
                method: default(o.http.method, ""),
                path: default(o.http.path, ""),
                body: default(o.http.body, []),
            },
            query: default(o.kind, "command") == "query",
            fields: keys(default(o.input, {})),
            required: filter(keys(default(o.input, {})), |k| !endswith(str(o.input[k]), "?")),
            headers: keys(default(o.http.header, {})),
            supported: all(
                keys(o.http),
                |k| contains(["method", "path", "body", "header", "status"], k),
            )
                && !has(o, "allocate")
                && !default(o.internal, false),
        },
    )
}

/// Only fixed screen inputs are suitable for checking the same identity across screens.
fn http_app_session(app: String) -> entaxis-ui-http::HttpSession {
    let d = decl(app);
    let name = default(bapp_param(d, "session_read"), "");
    let fields = flatten(map(default(bapp_param(d, "screens"), []), |s| default(s.elements, [])));
    let query = find(fields, |e| default(e.binds.query, "") == name);
    {
        read: name,
        input: if name == "" { {} } else { default(query.binds.input, {}) },
        identity: default(bapp_param(d, "session_identity"), []),
        logout: default(bapp_param(d, "logout_link"), ""),
        precondition: default(bapp_param(d, "session_precondition"), ""),
        readback: default(bapp_param(d, "session_readback"), ""),
    }
}

/// The request field is optional. Every successful query must include its required proof.
fn http_session_record(t: String, optional: Bool) -> Map<String, String> {
    if t == "" || endswith(t, "?") != optional {
        {}
    } else {
        let r = decl(if optional { slice(t, 0, len(t) - 1) } else { t });
        if default(r.open, false) { {} } else { default(r.record, {}) }
    }
}

/// Check the identity against the declared query result and the app's fixed inputs.
fn http_app_session_problems(app: String) -> List<String> {
    let d = decl(app);
    let placed = default(bapp_param(d, "placement"), "");
    let session = http_app_session(app);
    let fields = flatten(map(default(bapp_param(d, "screens"), []), |s| default(s.elements, [])));
    let uses = filter(fields, |e| default(e.binds.query, "") == session.read);
    let fixed = session.read != "" && len(uses) > 0
        && all(uses, |e| default(e.binds.input, {}) == session.input)
        && all(
            keys(session.input),
            |k| type_of(session.input[k]) == "string"
                && bapp_input(placed, session.input[k], "string").from == "literal",
        );
    let ops = default(decl(placed).operations, []);
    let query = find(ops, |o| o.name == session.read);
    let record = if query == null {
        {}
    } else {
        default(decl(default(query.returns_type, "")).record, {})
    };
    let strings = filter(keys(record), |k| record[k] == "string");
    let calls = http_app_uses(app, "");
    http_session_problems(session, fixed, strings)
        + (if session.precondition == "" {
            []
        } else {
            map(
                filter(
                    calls,
                    |c| {
                        let op = find(ops, |o| o.name == c.name);
                        let t = default(op.input[session.precondition], "");
                        !http_precondition_ok(
                            session,
                            c,
                            default(op.http.body, []),
                            http_session_record(t, true),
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
                        let reply = decl(default(op.returns_type, ""));
                        let field = default(reply.record[session.readback], "");
                        !http_identity_fields(session, http_session_record(field, false))
                    },
                ),
                |c| c.name + " needs a required session_readback matching session_identity",
            )
        })
        + (if session.logout != ""
            && (session.logout == default(bapp_param(d, "refresh_link"), "")
                || !any(fields, |e| e.id == session.logout && has(e, "link"))) {
            ["logout_link needs a separate existing link"]
        } else {
            []
        })
}

/// Validate the application and all uses before publishing the script. Missing routes fail the
/// writer even if the screen is not initially visible.
fn http_app_problems(app: String, opening: String) -> List<String> {
    let d = decl(app);
    let t = bapp_transport(d);
    let screens = default(bapp_param(d, "screens"), []);
    let refresh = default(bapp_param(d, "refresh_link"), "");
    let fields = flatten(map(screens, |s| default(s.elements, [])));
    let uses = http_app_uses(app, opening);
    let names = set(map(uses, |c| c.name));
    let bindings = http_app_bindings(default(bapp_param(d, "placement"), ""), names);
    bapp_problems(app) + filter(
        [
            if t.kind != "served" || default(t.credentials, "") != "include"
                || !http_origin_ok(t.base) {
                "direct HTTP needs a served app and an origin with browser credentials"
            } else {
                ""
            },
            if any(fields, |e| len(default(default(e.binds, {}).then, [])) > 0) {
                "direct HTTP does not support chained operations"
            } else {
                ""
            },
            if refresh != "" && !any(fields, |e| e.id == refresh && has(e, "link")) {
                "refresh_link needs an existing link"
            } else {
                ""
            },
        ],
        |p| p != "",
    )
        + flatten(map(uses, |c| http_use_problems(c, bindings)))
        + http_app_session_problems(app)
}

/// Return the complete catalog script or no script at all on a validation error. A page writer can
/// expose http_app_problems in its own refusal.
fn http_app_script(app: String, opening: String) -> String {
    let d = decl(app);
    let placed = default(bapp_param(d, "placement"), "");
    let uses = http_app_uses(app, opening);
    let bindings = http_app_bindings(placed, set(map(uses, |c| c.name)));
    let screens = default(bapp_param(d, "screens"), []);
    let linked = any(screens, |s| any(default(s.elements, []), |e| has(e, "link")));
    let policy = {
        app: app,
        placement: placed,
        transport: bapp_transport(d),
        refresh: default(bapp_param(d, "refresh_link"), ""),
        session: http_app_session(app),
        opening: opening,
        routes: map(bindings, |b| b.route),
    };
    if len(http_app_problems(app, opening)) != 0 {
        ""
    } else {
        bapp_js_head() + "const policy = " + to_json(policy) + ";\n" + http_app_binding()
            + bapp_js_tail()
            + (if linked { bapp_js_link() } else { "" })
            + bapp_js_end()
    }
}

/// Decl-free variant: uses an application declaration value already held by the caller.
fn http_app_uses_from(app_decl: Any, opening: String) -> List<entaxis-ui-http::HttpUse> {
    let screens = default(
        bapp_param(app_decl, "screens"),
        default(app_decl.screens, []),
    );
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
    let name = default(bapp_param(d, "session_read"), default(d.session_read, ""));
    let screens = default(bapp_param(d, "screens"), default(d.screens, []));
    let fields = flatten(map(screens, |s| default(s.elements, [])));
    let query = find(fields, |e| default(e.binds.query, "") == name);
    {
        read: name,
        input: if name == "" { {} } else { default(query.binds.input, {}) },
        identity: default(bapp_param(d, "session_identity"), default(d.session_identity, [])),
        logout: default(bapp_param(d, "logout_link"), default(d.logout_link, "")),
        precondition: default(
            bapp_param(d, "session_precondition"),
            default(d.session_precondition, ""),
        ),
        readback: default(bapp_param(d, "session_readback"), default(d.session_readback, "")),
    }
}

/// Decl-free session checks. Operations come from the supplied declaration value.
fn http_app_session_problems_from(app_decl: Any) -> List<String> {
    let d = app_decl;
    let placed = default(bapp_param(d, "placement"), default(d.placement, ""));
    let session = http_app_session_from(d);
    let screens = default(bapp_param(d, "screens"), default(d.screens, []));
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
                        let t = default(op.input[session.precondition], "");
                        !http_precondition_ok(
                            session,
                            c,
                            default(op.http.body, []),
                            http_session_record(t, true),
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
                        let field = default(default(reply, {}).record[session.readback], "");
                        !http_identity_fields(session, http_session_record(field, false))
                    },
                ),
                |c| c.name + " needs a required session_readback matching session_identity",
            )
        })
        + (if session.logout != ""
            && (session.logout == default(bapp_param(d, "refresh_link"), default(d.refresh_link, ""))
                || !any(fields, |e| e.id == session.logout && has(e, "link"))) {
            ["logout_link needs a separate existing link"]
        } else {
            []
        })
}

