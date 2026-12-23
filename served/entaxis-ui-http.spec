systems 2

/// The requests a page sends to a served unit over the routes of that unit's table. Nothing here
/// knows a browser or the catalog.
///
/// The contract, for the page and for the service it calls:
/// - A command is a POST, a query is a GET, each at the path of its route. A segment
///   `{in.<input>}` of the path takes the value of that input.
/// - The inputs that the route places in its body are one JSON object, under the names the route
///   gives them. A command without such an input sends `{}`. A query sends no body.
/// - An input that the route reads from a header is the gateway's. The page neither sends nor
///   shows it.
/// - An accepted request answers with a status from 200 to 299 and the value as JSON.
/// - A refused request answers with another status and `{"reason": "<reason>"}`.
///
/// This is not the contract of a service that Spec builds (`spec-service/2`, whose answers are
/// trace lines). A route that says more than this contract holds is refused by name.
package entaxis-ui-http;

/// One route of a table, with the members of `spec routes --json`.
struct ServedRoute {
    /// The name of the route.
    route: String,
    method: String,
    path: String,
    /// `fire <system>.<operation>` or `ask <system>.<query>`.
    target: String,
    /// The status of the answer `ok` and of each refusal that has one of its own.
    status: Map<Int>?,
    /// The header each input of the gateway is read from.
    header: Map<String>?,
    /// The member of the body each input is.
    body: Map<String>?,
    query: Any?,
    unsafe: Any?,
    wholeBody: Any?,
    media: Any?,
    omit: Any?,
    errors: Any?,
    answer: Any?,
}

/// The table a unit is served from, as `spec routes --json` writes it.
struct RouteTable {
    format: String,
    build: String,
    /// The identity of the routes. A service that answers with another one has another table.
    digest: String,
    routes: List<ServedRoute>,
}

/// An operation or a query of the placed system.
struct HttpOperation {
    name: String,
    query: Bool,
    /// The type of each input, as Spec writes it. A type that ends in `?` may be left out.
    input: Map<String>,
}

/// One use of an operation by a page: the inputs that a screen gives it.
struct HttpUse {
    name: String,
    fields: List<String>,
    /// Whether the page sends it once, before anything else.
    opening: Bool,
}

/// What a page needs to know of a route.
struct HttpRequestPlan {
    name: String,
    method: String,
    path: String,
    body: Map<String>,
}

/// A page sends its requests to the origin it came from, or to one of this machine.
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

/// Whether a name can be a member of an object of the page.
fn http_id(x: String) -> Bool {
    matches_regex(x, "^[a-zA-Z_][a-zA-Z0-9_-]*$")
        && !contains(["__proto__", "constructor", "prototype"], x)
}

examples http_id {
    case("title") => true;
    case("in-stock") => true;
    case("constructor") => false;
    case("2nd") => false;
    case("") => false;
}

/// The input that a segment of a path takes; empty for a segment that takes none.
fn http_segment_input(segment: String) -> String {
    if startswith(segment, "{in.") && endswith(segment, "}") {
        slice(segment, 4, len(segment) - 1)
    } else {
        ""
    }
}

examples http_segment_input {
    case("{in.book}") => "book";
    case("{id}") => "";
    case("books") => "";
}

/// The segments of a path after its first slash.
fn http_segments(path: String) -> List<String> {
    let parts = split(path, "/");
    slice(parts, 1, len(parts))
}

/// The inputs that a path takes, in their order.
fn http_path_inputs(path: String) -> List<String> {
    filter(map(http_segments(path), |s| http_segment_input(s)), |f| f != "")
}

examples http_path_inputs {
    case("/shelves/{in.shelf}/books/{in.book}") => ["shelf", "book"];
    case("/books") => [];
}

/// A path is absolute, and each segment is a plain name or one input. `{id}`, `{event}` and
/// `{query}` name an instance or an operation, which a page does not choose.
fn http_path_ok(path: String) -> Bool {
    startswith(path, "/") && all(
        http_segments(path),
        |s| matches_regex(s, "^[a-zA-Z0-9_][a-zA-Z0-9._~-]*$") || http_id(http_segment_input(s)),
    )
}

examples http_path_ok {
    case("/books/{in.id}") => true;
    case("/books/{id}") => false;
    case("//elsewhere") => false;
    case("/books/..") => false;
    case("/books/%2e%2e") => false;
    case("/books/{in.id}?other=1") => false;
    case("/books/{in.constructor}") => false;
    case("/books//items") => false;
    case("/books/{in.id}/.") => false;
    case("/books/{in.id}x") => false;
    case("/books/{in.id}#details") => false;
    case("/.entaxis/app") => false;
    case("") => false;
}

/// How a table names the operation of a system: `<package>/<System>` is `<package>::<System>`
/// there.
fn http_target(placement: String, op: HttpOperation) -> String {
    (if op.query { "ask " } else { "fire " }) + replace(placement, "/", "::") + "." + op.name
}

examples http_target {
    case("shop/Till", {name: "sell", query: false, input: {}}) => "fire shop::Till.sell";
    case("Till", {name: "total", query: true, input: {}}) => "ask Till.total";
}

/// The routes of a table that reach an operation.
fn http_routes_of(table: RouteTable, placement: String, op: HttpOperation) -> List<ServedRoute> {
    filter(table.routes, |r| r.target == http_target(placement, op))
}

/// The members of a route that the contract does not hold.
fn http_unserved(route: ServedRoute) -> List<String> {
    filter(
        [
            if route.query == null { "" } else { "query" },
            if route.unsafe == null { "" } else { "unsafe" },
            if route.wholeBody == null { "" } else { "wholeBody" },
            if route.media == null { "" } else { "media" },
            if route.omit == null { "" } else { "omit" },
            if route.errors == null { "" } else { "errors" },
            if route.answer == null { "" } else { "answer" },
        ],
        |m| m != "",
    )
}

/// The answers of a route whose status says something else than the answer does. A page reads the
/// value of an accepted request, so a status without a body is no answer to it.
fn http_status_problems(status: Map<Int>) -> List<String> {
    let mismatched = filter(
        keys(status),
        |k| {
            let code = status[k];
            let accepted = code >= 200 && code <= 299 && code != 204 && code != 205;
            if k == "ok" { !accepted } else { code < 400 || code > 599 }
        },
    );
    map(mismatched, |k| "answers " + k + " with the status " + str(status[k]))
}

examples http_status_problems {
    case({ok: 201, sold: 409}) => [];
    case({ok: 204}) => ["answers ok with the status 204"];
    case({ok: 200, sold: 200}) => ["answers sold with the status 200"];
    case({}) => [];
}

/// The headers that carry a credential.
fn http_credential_headers(header: Map<String>) -> List<String> {
    filter(
        values(header),
        |h| contains(["authorization", "cookie", "proxy-authorization"], lower(h)),
    )
}

examples http_credential_headers {
    case({who: "Authorization", desk: "X-Desk"}) => ["Authorization"];
    case({desk: "X-Desk"}) => [];
}

/// What is wrong with the route of an operation, apart from the inputs a screen gives.
fn http_route_problems(op: HttpOperation, route: ServedRoute) -> List<String> {
    let body = default(route.body, {});
    let header = default(route.header, {});
    let placed = http_path_inputs(route.path) + keys(body) + keys(header);
    let method = if op.query { "GET" } else { "POST" };
    let unserved = http_unserved(route);
    let credentials = http_credential_headers(header);
    let unknown = filter(placed, |f| !has(op.input, f));
    let unplaced = filter(keys(op.input), |f| !contains(placed, f));
    filter(
        [
            if len(unserved) > 0 {
                "has a route with " + join_with(unserved, ", ") + ", which a page does not serve"
            } else {
                ""
            },
            if route.method != method {
                "needs the method " + method + ", not " + route.method
            } else {
                ""
            },
            if http_path_ok(route.path) { "" } else { "has the path " + route.path
                + ", which a page cannot fill" },
            if op.query && len(body) > 0 { "is a query with a body" } else { "" },
            if len(credentials) > 0 {
                "takes a credential from the header " + join_with(credentials, ", ")
            } else {
                ""
            },
            if len(placed) != len(set(placed)) || len(body) != len(set(values(body))) {
                "places an input twice"
            } else {
                ""
            },
            if all(keys(body) + values(body), |n| http_id(n)) { "" } else {
                "has a member of the body that is no plain name"
            },
            if len(unknown) > 0 {
                "has a route for the input " + join_with(unknown, ", ")
                    + ", which the app does not show"
            } else {
                ""
            },
            if len(unplaced) > 0 {
                "has the input " + join_with(unplaced, ", ") + ", which its route places nowhere"
            } else {
                ""
            },
        ]
            + http_status_problems(default(route.status, {})),
        |p| p != "",
    )
}

/// What is wrong with the inputs a screen gives an operation over a route.
fn http_input_problems(call: HttpUse, op: HttpOperation, route: ServedRoute) -> List<String> {
    let header = keys(default(route.header, {}));
    let path = http_path_inputs(route.path);
    let gateway = filter(call.fields, |f| contains(header, f));
    let needed = filter(
        keys(op.input),
        |f| !contains(header, f) && (contains(path, f) || !endswith(op.input[f], "?")),
    );
    let missing = filter(needed, |f| !contains(call.fields, f));
    if call.opening {
        if op.query || len(needed) > 0 {
            ["cannot open the page: only a command without inputs can"]
        } else {
            []
        }
    } else {
        filter(
            [
                if len(gateway) > 0 {
                    "takes " + join_with(gateway, ", ") + " from the gateway, never from a screen"
                } else {
                    ""
                },
                if len(missing) > 0 {
                    "needs the input " + join_with(missing, ", ") + " of the screen"
                } else {
                    ""
                },
            ],
            |p| p != "",
        )
    }
}

/// Every reason why a use of an operation cannot be sent over the routes of a table, each with the
/// name of the operation.
fn http_use_problems(call: HttpUse, ops: List<HttpOperation>, placement: String,
    table: RouteTable) -> List<String> {
    let op = find(ops, |o| o.name == call.name);
    let found = if op == null {
        ["is no operation of " + placement + " itself"]
    } else {
        let routes = http_routes_of(table, placement, op);
        if len(routes) == 0 {
            ["has no route in the table of the build " + table.build]
        } else if len(routes) > 1 {
            ["has " + str(len(routes)) + " routes in the table of the build " + table.build]
        } else {
            http_route_problems(op, routes[0]) + http_input_problems(call, op, routes[0])
        }
    };
    map(found, |p| call.name + " " + p)
}

/// Whether the members of a table are those this package reads.
fn http_table_problems(table: RouteTable) -> List<String> {
    if contains(
        ["spec-routes/1", "spec-routes/2", "spec-routes/3", "spec-routes/4", "spec-routes/5"],
        table.format,
    ) {
        []
    } else {
        ["the route table has the unknown format " + table.format]
    }
}

/// What the page keeps of the route of an operation.
fn http_request_plan(op: HttpOperation, route: ServedRoute) -> HttpRequestPlan {
    {
        name: op.name,
        method: route.method,
        path: route.path,
        body: default(route.body, {}),
    }
}

/// A table of one shelf, for the examples below.
fn http_shelf_table() -> RouteTable {
    {
        format: "spec-routes/3",
        build: "shelf",
        digest: "sha256:00",
        routes: [
            {
                route: "addFire",
                method: "POST",
                path: "/shelves/{in.shelf}/books",
                target: "fire shelf::Shelf.add",
                status: {ok: 201, full: 409},
                header: {member: "X-Member"},
                body: {title: "book-title", note: "note"},
            },
            {route: "countAsk", method: "GET", path: "/count", target: "ask shelf::Shelf.count"},
        ],
    }
}

/// The operations of that shelf.
fn http_shelf_operations() -> List<HttpOperation> {
    [
        {
            name: "add",
            query: false,
            input: {shelf: "String", title: "String", note: "String?", member: "String"},
        },
        {name: "count", query: true, input: {}},
        {name: "clear", query: false, input: {}},
    ]
}

/// The problems of a use of `add` that gives the inputs `fields`, over the route of `add` with the
/// members `change`.
fn http_shelf_add(fields: List<String>, change: Any) -> List<String> {
    let table = http_shelf_table();
    http_use_problems(
        {name: "add", fields: fields, opening: false},
        http_shelf_operations(),
        "shelf/Shelf",
        put(table, "routes", [merge(table.routes[0], change)]),
    )
}

examples http_shelf_add {
    case(["shelf", "title"], {}) => [];
    case(["shelf", "title", "note"], {}) => [];
    case(["shelf"], {}) => ["add needs the input title of the screen"];
    case(["title"], {}) => ["add needs the input shelf of the screen"];
    case(["shelf", "title", "member"], {}) => [
        "add takes member from the gateway, never from a screen",
    ];
    case(["shelf", "title"], {target: "fire other::Shelf.add"}) => [
        "add has no route in the table of the build shelf",
    ];
    case(["shelf", "title"], {method: "PUT"}) => ["add needs the method POST, not PUT"];
    case(["shelf", "title"], {path: "/shelves/{id}/books"}) => [
        "add has the path /shelves/{id}/books, which a page cannot fill",
        "add has the input shelf, which its route places nowhere",
    ];
    case(["shelf", "title"], {media: "application/x-www-form-urlencoded", omit: ["note"]}) => [
        "add has a route with media, omit, which a page does not serve",
    ];
    case(["shelf", "title"], {header: {member: "Cookie"}}) => [
        "add takes a credential from the header Cookie",
    ];
    case(["shelf", "title"], {body: {title: "note", note: "note"}}) => [
        "add places an input twice",
    ];
    case(["shelf", "title"], {body: {title: "title", note: "note", colour: "colour"}}) => [
        "add has a route for the input colour, which the app does not show",
    ];
    case(["shelf", "title"], {status: {ok: 200, full: 200}}) => [
        "add answers full with the status 200",
    ];
}

/// The problems of a use without inputs.
fn http_shelf_plain(name: String, opening: Bool) -> List<String> {
    http_use_problems(
        {name: name, fields: [], opening: opening},
        http_shelf_operations(),
        "shelf/Shelf",
        http_shelf_table(),
    )
}

examples http_shelf_plain {
    case("count", false) => [];
    case("count", true) => ["count cannot open the page: only a command without inputs can"];
    case("clear", false) => ["clear has no route in the table of the build shelf"];
    case("add", true) => ["add cannot open the page: only a command without inputs can"];
    case("room.count", false) => ["room.count is no operation of shelf/Shelf itself"];
}
