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

/// No step is inferred from a label or a service route.
fn http_fixture_problems(opening: String) -> List<String> {
    http_app_problems("entaxis-ui-http-fixtures/Desk", opening)
}

examples http_fixture_problems {
    case("connect") => [];
    case("missing") => ["missing needs one top-level HTTP binding"];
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

/// Only operations the app actually uses belong to its request plan.
#[domain(app-demo::app-demo)]
system Shelf {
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
        {branch: branch, member: "reader"}
    }

    /// Titles on a shelf.
    #[http({method: "GET", path: "/books/{section}", header: {principal: "Authorization"}})]
    query count(section: String, principal: String) -> List<Book> {
        require principal != "" else anonymous;
        [{title: "Blue"}]
    }

    /// Update one book.
    #[http({
        method: "POST",
        path: "/books/{section}",
        body: ["title", "subtitle"],
        header: {principal: "Authorization"},
    })]
    operation add(principal: String, section: String, title: String, subtitle: String?) {
        require principal != "" else anonymous;
        update {}
    }

    /// No button invokes this command.
    #[http({method: "POST", path: "/unused"})]
    operation unused() {
        update {}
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
        logout_link: String = "exit";
        screens: List<Any> = [
            {
                id: "shelf",
                elements: [
                    {
                        id: "count",
                        component: "data-table",
                        binds: {query: "count", input: {section: "abc"}},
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
