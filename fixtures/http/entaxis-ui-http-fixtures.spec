/// A synthetic placement with a gateway field, a path input and a JSON command.
package entaxis-ui-http-fixtures;
layer world;
use entaxis-ui-http, entaxis-ui-http-web, browser-app, app-demo;

/// A public table row.
struct Book {
    title: String,
}

/// A session key includes both the library and the signed-in person.
struct Viewer {
    branch: String,
    member: String,
}

/// Every list is bound to the identity that received it.
struct Selection {
    books: List<Book>,
    expected: Viewer,
}

/// No step is inferred from a label or a service route.
fn http_fixture_problems(opening: String) -> List<String> {
    http_app_problems("entaxis-ui-http-fixtures/Desk", opening)
}

examples http_fixture_problems {
    case("connect") => [];
    case("missing") => ["missing needs one top-level HTTP binding"];
}

/// Required response fields and optional request fields have different wire contracts.
fn http_fixture_record() -> List<Bool> {
    let name = "entaxis-ui-http-fixtures/Viewer";
    let shape = {member: "string", branch: "string"};
    [
        http_session_record(name, false) == shape,
        http_session_record(name + "?", false) == {},
        http_session_record(name, true) == {},
        http_session_record(name + "?", true) == shape,
    ]
}

examples http_fixture_record {
    case() => [true, true, true, true];
}

/// The generated file uses only the declared session opener and the screen's operations.
fn http_fixture_script() -> List<Bool> {
    let desk = "entaxis-ui-http-fixtures/Desk";
    let script = http_app_script(desk, "connect");
    let calls = http_app_uses(desk, "connect");
    let bindings = http_app_bindings("entaxis-ui-http-fixtures/Shelf", map(calls, |c| c.name));
    [
        map(bindings, |b| b.route.name) == ["connect", "viewer", "count", "add"],
        http_app_session(desk) == {
            read: "viewer",
            input: {branch: "central"},
            identity: ["branch", "member"],
            logout: "exit",
            precondition: "expected",
            readback: "expected",
        },
        all(calls, |c| http_use_problems(c, bindings) == []),
        contains(script, "/books/{section}"),
        !contains(script, "/unused"),
        !contains(script, "Authorization"),
        !contains(script, "/.entaxis/"),
        !contains(script, "EventSource"),
        contains(script, "response.status === 401"),
        http_app_script(desk, "missing") == "",
    ]
}

examples http_fixture_script {
    case() => [true, true, true, true, true, true, true, true, true, true];
}

/// The synthetic application supplies the only data for the disposable service. Neither the browser
/// report nor the IDE has access to the supplied values or identity material.
fn studio_fixture() -> json {
    let desk = "entaxis-ui-http-fixtures/Desk";
    let placement = "entaxis-ui-http-fixtures/Shelf";
    let calls = http_app_uses(desk, "connect");
    let owner = decl(placement);
    let steps = find(owner.scenarios, |s| s.name == "recover").steps;
    let change = last(steps).input;
    let switched = find(steps, |s| default(s.reason, "") == "switched");
    let duplicate = find(steps, |s| default(s.reason, "") == "duplicate");
    let status = find(owner.operations, |o| o.name == last(steps)["do"]).http.status;
    {
        app: desk,
        bindings: http_app_bindings(placement, pluck(calls, "name")),
        session: http_app_session(desk),
        script: http_app_script(desk, "connect"),
        policies: {
            add: {
                partial: false,
                fields: {title: {samples: {change: change.title, canonical: change.title}}},
            },
        },
        readback: {"shelf/add": {element: "count", rows: "books"}},
        fixture: {
            site: "shelf/add",
            opening: "connect",
            principal: change.principal,
            away: bapp_param(decl(desk), "signed_out"),
            peer: switched.input.principal,
            conflict: duplicate.input.title,
            refused: "refused",
            challenge: status[switched.reason],
            duplicate: status[duplicate.reason],
        },
    }
}

/// Only operations the app actually uses belong to its request plan.
#[domain(app-demo::app-demo)]
system Shelf {
    state {
        books: List<Book> = [{title: "Blue"}];
    }

    invariant len(set(pluck(state.books, "title"))) == len(state.books);

    /// Establish a session through the gateway.
    #[http({method: "POST", path: "/session", header: {principal: "Authorization"}})]
    operation connect(principal: String) {
        require principal != "" else anonymous;
        update {}
    }

    /// The gateway supplies the credential independently on each request.
    #[http({method: "GET", path: "/viewer/{branch}", header: {principal: "Authorization"}})]
    query viewer(branch: String, principal: String) -> Viewer {
        require principal != "" else anonymous;
        {branch: branch, member: principal}
    }

    /// Titles on a shelf.
    #[http({method: "GET", path: "/books/{section}", header: {principal: "Authorization"}})]
    query count(section: String, principal: String) -> Selection {
        require principal != "" else anonymous;
        {
            books: if principal == "reader" && section == "abc" { state.books } else { [] },
            expected: {branch: "central", member: principal},
        }
    }

    /// Update one book.
    #[http({
        method: "POST",
        path: "/books/{section}",
        body: ["title", "subtitle", "expected"],
        status: {
            ok: 200,
            anonymous: 401,
            switched: 412,
            denied: 403,
            invalid: 422,
            duplicate: 409,
        },
        header: {principal: "Authorization"},
    })]
    operation add(principal: String, section: String, title: String, subtitle: String?,
        expected: Viewer?) {
        require principal != "" else anonymous;
        require expected == {branch: "central", member: principal} else switched;
        require principal == "reader" && section == "abc" else denied;
        require trim(title) != "" else invalid;
        require !contains(pluck(state.books, "title"), title) else duplicate;
        update {
            books: append(state.books, {title: title}),
        }
    }

    /// No button invokes this command.
    #[http({method: "POST", path: "/unused"})]
    operation unused() {
        update {}
    }

    /// A stale account cannot consume a draft. A conflicting name is recoverable.
    scenario recover {
        step add(
            principal: "other",
            section: "abc",
            title: "Green",
            expected: {branch: "central", member: "reader"},
        ) refused(switched);
        step add(
            principal: "reader",
            section: "abc",
            title: "Blue",
            expected: {branch: "central", member: "reader"},
        ) refused(duplicate);
        step add(
            principal: "reader",
            section: "abc",
            title: "Green",
            expected: {branch: "central", member: "reader"},
        ) expect {
            pluck(state.books, "title") == ["Blue", "Green"];
        };
    }
}

/// A test app with an optional body field omitted.
#[extends(app-demo::DemoApp), domain(app-demo::app-demo)]
system Desk {
    params {
        placement: String = "entaxis-ui-http-fixtures/Shelf";
        transport: browser-app::Transport = {kind: "served", credentials: "include"};
        signed_out: String = "away";
        refresh_link: String = "refresh";
        session_read: String = "viewer";
        session_identity: List<String> = ["branch", "member"];
        session_precondition: String = "expected";
        session_readback: String = "expected";
        logout_link: String = "exit";
        screens: List<Any> = [
            {
                id: "shelf",
                elements: [
                    {
                        id: "count",
                        component: "data-table",
                        binds: {query: "count", input: {section: "abc"}, read: "books"},
                    },
                    {
                        id: "add",
                        component: "button",
                        binds: {operation: "add", input: {section: "abc", title: "entry"}},
                    },
                    {id: "refused", component: "toast", variant: "error", binds: {refusals: true}},
                    {id: "refresh", link: {href: "https://example.test/", text: "Refresh"}},
                    {
                        id: "reader",
                        component: "data-table",
                        binds: {query: "viewer", input: {branch: "central"}},
                    },
                    {id: "exit", link: {href: "https://example.test/exit", text: "Exit"}},
                ],
            },
            {
                id: "away",
                nav: false,
                elements: [{id: "home", link: {href: "https://example.test/", text: "Home"}}],
            },
        ];
    }
}
