systems 2

/// A direct HTTP client projects only routes used by this application's screens. The host owns
/// authentication, authorization, command execution and storage.
package entaxis-ui-http;

/// The public part of an operation's request. Header fields are never client inputs.
struct HttpRoutePlan {
    name: String,
    method: String,
    path: String,
    body: List<String>,
}

/// The service declaration, projected before emitting any target code.
struct HttpBinding {
    route: HttpRoutePlan,
    query: Bool,
    fields: List<String>,
    required: List<String>,
    headers: List<String>,
    supported: Bool,
}

/// One use of a binding. Opening is an explicitly selected input-free command.
struct HttpUse {
    name: String,
    query: Bool,
    fields: List<String>,
    opening: Bool,
}

/// A session is identified by a constant GET and required string fields on its answer. The
/// application names a logout link only when it has one.
struct HttpSession {
    read: String,
    input: Map<String, String>,
    identity: List<String>,
    logout: String,
    precondition: String?,
    readback: String?,
}

/// With no opt-in, the ordinary credentialed transport needs no identity query.
fn http_session_problems(session: HttpSession, fixed_read: Bool,
    strings: List<String>) -> List<String> {
    let pre = default(session.precondition, "");
    let reply = default(session.readback, "");
    if session.read == "" && len(session.identity) == 0 && session.logout == "" && pre == ""
        && reply == "" {
        []
    } else if !http_id(session.read) || !fixed_read {
        ["session_read needs a screen query with identical literal inputs"]
    } else if len(session.identity) == 0 || len(set(session.identity)) != len(session.identity)
        || !all(session.identity, |k| http_id(k) && contains(strings, k)) {
        ["session_identity needs distinct required string fields of the session answer"]
    } else if pre != "" && !http_id(pre) {
        ["session_precondition needs a field name"]
    } else if reply != "" && !http_id(reply) {
        ["session_readback needs a field name"]
    } else {
        []
    }
}

/// Identity evidence in both requests and replies has just the configured string fields.
fn http_identity_fields(session: HttpSession, record: Map<String, String>) -> Bool {
    len(keys(record)) == len(session.identity) && all(
        session.identity,
        |f| default(record[f], "") == "string",
    )
}

/// The service compares the asserted identity with its own authenticated subject at write time.
/// Only an optional closed record contributes fields. The screen cannot choose this value.
fn http_precondition_ok(session: HttpSession, call: HttpUse, body: List<String>,
    record: Map<String, String>) -> Bool {
    let key = default(session.precondition, "");
    key == ""
        || !contains(call.fields, key)
            && (call.query || call.opening
                || contains(body, key) && http_identity_fields(session, record))
}

/// A precondition requires every identity field and no additional fields.
fn http_precondition_check() -> List<Bool> {
    let session = {
        read: "viewer",
        input: {},
        identity: ["member"],
        logout: "",
        precondition: "expected",
    };
    let call = {name: "save", query: false, fields: ["note"], opening: false};
    let body = ["expected", "note"];
    let record = {member: "string"};
    [
        http_precondition_ok(session, call, body, record),
        http_precondition_ok(session, put(call, "opening", true), [], {}),
        http_precondition_ok(put(session, "precondition", ""), call, [], {}),
        !http_precondition_ok(session, put(call, "fields", ["expected"]), body, record),
        !http_precondition_ok(session, call, [], record),
        !http_precondition_ok(session, call, body, {}),
        !http_precondition_ok(session, call, body, {member: "string?"}),
        !http_precondition_ok(session, call, body, {member: "string", other: "string"}),
    ]
}

examples http_precondition_check {
    case() => [true, true, true, true, true, true, true, true];
}

/// Absent, valid and incomplete identity policies.
fn http_session_check() -> List<Bool> {
    let s = {read: "viewer", input: {}, identity: ["member"], logout: ""};
    [
        http_session_problems({read: "", input: {}, identity: [], logout: ""}, false, []) == [],
        http_session_problems(s, true, ["member"]) == [],
        len(http_session_problems(s, false, ["member"])) == 1,
        len(http_session_problems(s, true, ["title"])) == 1,
        len(http_session_problems(put(s, "identity", []), true, ["member"])) == 1,
        len(http_session_problems(put(s, "identity", ["member", "member"]), true, ["member"]))
            == 1,
    ]
}

examples http_session_check {
    case() => [true, true, true, true, true, true];
}

/// A browser session owns its credential. Only the deployment origin may receive it.
fn http_origin_ok(base: String) -> Bool {
    base == "" || matches_regex(
        base,
        "^https://[a-zA-Z0-9]([a-zA-Z0-9.-]*[a-zA-Z0-9])?(:[0-9]+)?$",
    )
        || matches_regex(base, "^http://(localhost|127[.]0[.]0[.]1|\\[::1\\])(:[0-9]+)?$")
}

examples http_origin_ok {
    case("") => true;
    case("https://api.example.test") => true;
    case("http://127.0.0.1:8080") => true;
    case("http://localhost.example.test") => false;
    case("https://user@example.test") => false;
    case("https://example.test/other") => false;
}

/// Field names are identifiers, never inherited object properties.
fn http_id(x: String) -> Bool {
    matches_regex(x, "^[a-zA-Z_][a-zA-Z0-9_-]*$")
        && !contains(["__proto__", "constructor", "prototype"], x)
}

/// A path is an absolute sequence of literal segments or whole input placeholders.
fn http_path_ok(path: String) -> Bool {
    startswith(path, "/") && !startswith(path, "/.entaxis")
        && all(
            slice(split(path, "/"), 1, len(split(path, "/"))),
            |s| matches_regex(s, "^[a-zA-Z0-9._~-]+$") && !contains([".", ".."], s)
                || startswith(s, "{") && endswith(s, "}") && http_id(slice(s, 1, len(s) - 1)),
        )
}

examples http_path_ok {
    case("/books/{id}") => true;
    case("//elsewhere") => false;
    case("/books/..") => false;
    case("/books/%2e%2e") => false;
    case("/books/{id}?other=1") => false;
    case("/books/{constructor}") => false;
    case("/books//items") => false;
    case("/books/{id}/.") => false;
    case("/books/{id}x") => false;
    case("/books/{id}#details") => false;
    case("/.entaxis/app") => false;
    case("") => false;
}

/// Inputs taken from the path, in wire order.
fn http_segments(path: String) -> List<String> {
    map(
        filter(split(path, "/"), |s| startswith(s, "{") && endswith(s, "}")),
        |s| slice(s, 1, len(s) - 1),
    )
}

/// Check each use independently. Every field has one source. Headers are supplied by the gateway
/// and never by the screen, even for an optional input or a session opener.
fn http_use_problems(call: HttpUse, bindings: List<HttpBinding>) -> List<String> {
    let matches = filter(bindings, |b| b.route.name == call.name);
    if !http_id(call.name) || len(matches) != 1 {
        [call.name + " needs one top-level HTTP binding"]
    } else {
        let binding = matches[0];
        let r = binding.route;
        let path = http_segments(r.path);
        let user = path + r.body;
        let mapped = user + binding.headers;
        let required = filter(binding.required, |f| !contains(binding.headers, f));
        map(
            filter(
                [
                    if !binding.supported { "unsupported HTTP binding" } else { "" },
                    if call.query != binding.query
                        || r.method != (if call.query { "GET" } else { "POST" }) {
                        "wrong operation kind or HTTP method"
                    } else {
                        ""
                    },
                    if !http_path_ok(r.path) { "unsafe HTTP path" } else { "" },
                    if call.query && len(r.body) > 0 { "GET body" } else { "" },
                    if len(mapped) != len(set(mapped))
                        || !all(mapped, |f| http_id(f) && contains(binding.fields, f))
                        || !all(binding.fields, |f| contains(mapped, f)) {
                        "missing or ambiguous field mapping"
                    } else {
                        ""
                    },
                    if !all(call.fields, |f| contains(user, f))
                        || !all(path + required, |f| contains(call.fields, f)) {
                        "screen inputs do not match request"
                    } else {
                        ""
                    },
                    if call.opening && (call.query || len(user) != 0 || len(call.fields) != 0) {
                        "opening needs an input-free command"
                    } else {
                        ""
                    },
                ],
                |item| item != "",
            ),
            |item| call.name + " " + item,
        )
    }
}

/// A checked write has one service route, one path argument and one required body field. The
/// authenticated header belongs to the gateway even when the page supplies a value.
fn http_binding_check() -> List<Bool> {
    let route = {name: "save", method: "POST", path: "/records/{id}", body: ["note"]};
    let binding = {
        route: route,
        query: false,
        fields: ["id", "note", "owner"],
        required: ["id", "note", "owner"],
        headers: ["owner"],
        supported: true,
    };
    let call = {name: "save", query: false, fields: ["id", "note"], opening: false};
    [
        http_use_problems(call, [binding]) == [],
        len(http_use_problems(call, [])) == 1,
        len(http_use_problems(call, [binding, binding])) == 1,
        http_use_problems(put(call, "query", true), [binding])
            == ["save wrong operation kind or HTTP method", "save GET body"],
        len(http_use_problems(put(call, "opening", true), [binding])) == 1,
        len(http_use_problems(put(call, "fields", ["id"]), [binding])) == 1,
        len(http_use_problems(put(call, "fields", ["note"]), [binding])) == 1,
        len(http_use_problems(put(call, "fields", ["id", "note", "owner"]), [binding])) == 1,
        len(http_use_problems(call, [put(binding, "supported", false)])) == 1,
        len(http_use_problems(call, [put(binding, "route", put(route, "method", "PATCH"))])) == 1,
        len(http_use_problems(call, [put(binding, "route", put(route, "body", ["note", "id"]))]))
            == 1,
        len(http_use_problems(call, [put(binding, "route", put(route, "path", "/../{id}"))])) == 1,
    ]
}

examples http_binding_check {
    case() => [true, true, true, true, true, true, true, true, true, true, true, true];
}
