systems 2

/// A page over the shelf of a small library, written from the route table of the shelf's build.
package shelf-desk;
use browser-app, entaxis-ui-http, entaxis-ui-http-web;

/// The table of the build that serves the shelf (`spec routes --json`).
fn shelf_routes() -> entaxis-ui-http::RouteTable;

/// What the page does besides the requests of its screens.
fn desk_page() -> entaxis-ui-http-web::HttpPage {
    {opening: "connect", refresh: "again"}
}

/// The elements of the desk. Two buttons reserve the same book, each for a time of its own.
fn desk_elements() -> List<Any> {
    [
        {
            id: "day",
            component: "button",
            variant: "primary",
            text: "Reserve for a day",
            binds: {operation: "reserve", input: {book: "atlas", days: 1}},
        },
        {
            id: "week",
            component: "button",
            variant: "secondary",
            text: "Reserve for a week",
            binds: {operation: "reserve", input: {book: "primer", days: 7}},
        },
        {
            id: "typed",
            component: "button",
            variant: "secondary",
            text: "Reserve by name",
            binds: {operation: "reserve", input: {book: "entry", days: 2}},
        },
        {id: "again", link: {href: "https://library.example/desk", text: "Refresh"}},
        {id: "loans", component: "data-table", binds: {query: "loans"}},
        {id: "refused", component: "toast", variant: "error", binds: {refusals: true}},
    ]
}

/// The app over the shelf with the elements and the transport given.
fn desk_with(elements: List<Any>, transport: browser-app::Transport) -> browser-app::DeclaredApp {
    {
        name: "shelf-desk/Desk",
        brand: {name: "Library"},
        library: plain_library(),
        chrome: plain_chrome(),
        placement: "shelf/Shelf",
        shows: {
            operations: {
                connect: {kind: "command", input: {}},
                reserve: {
                    kind: "command",
                    input: {book: "String", days: "Int", member: "String"},
                    refusals: [{reason: "reserved", summary: "The book is reserved."}],
                    header: {member: "X-Member"},
                },
                loans: {
                    kind: "query",
                    title: "Reserved books",
                    input: {},
                },
            },
        },
        screens: [{id: "desk", title: "Desk", elements: elements}],
        transport: transport,
    }
}

/// The app as its own unit serves it.
fn desk() -> browser-app::DeclaredApp {
    desk_with(desk_elements(), {kind: "served", credentials: "none"})
}

#[extends(browser-app::App)]
system Desk {
    params {
        app = desk();
    }
}

/// The page of the desk.
#[extends(entaxis-ui-http-web::HttpAppPage)]
system DeskPage {
    params {
        app = desk();
        table = shelf_routes();
        page = desk_page();
    }

    /// The page is the four files of the catalog, and its script holds the digest of the table.
    scenario render {
        step render();
        expect {
            sorted(keys(state.files)) == ["app.css", "app.js", "app.json", "index.html"];
            contains(state.files["app.js"], shelf_routes().digest);
        }
    }
}

/// The routes of the page: only the operations of the screens, none with a header.
fn desk_requests(elements: List<Any>) -> List<entaxis-ui-http::HttpRequestPlan> {
    http_app_routes(
        desk_with(elements, {kind: "served", credentials: "none"}),
        shelf_routes(),
        {},
    )
}

examples desk_requests {
    case([{id: "loans", component: "data-table", binds: {query: "loans"}}]) => [
        {name: "loans", method: "GET", path: "/loans", body: {}},
    ];
    case(
        [
            {
                id: "day",
                component: "button",
                binds: {operation: "reserve", input: {book: "atlas", days: 1}},
            },
        ],
    ) => [
             {
                 name: "reserve",
                 method: "POST",
                 path: "/books/{in.book}/loans",
                 body: {days: "for-days"},
             },
         ];
}

/// The problems of the page when the table has the routes `kept` alone.
fn desk_problems(kept: List<String>, elements: List<Any>, transport: Any,
    page: Any) -> List<String> {
    let table = shelf_routes();
    http_app_problems(
        desk_with(elements, transport),
        put(
            table,
            "routes",
            filter(table.routes, |r| any(kept, |k| endswith(r.target, "." + k))),
        ),
        page,
    )
}

/// The problems of a page with the button of a day alone.
fn desk_day_problems(kept: List<String>, transport: Any, page: Any) -> List<String> {
    desk_problems(
        kept,
        [
            {
                id: "day",
                component: "button",
                binds: {operation: "reserve", input: {book: "atlas", days: 1}},
            },
        ],
        transport,
        page,
    )
}

examples desk_day_problems {
    case(["reserve"], {kind: "served", credentials: "none"}, {}) => [];
    case(["loans"], {kind: "served", credentials: "none"}, {}) => [
        "reserve has no route in the table of the build shelfService",
    ];
    case(["reserve"], {kind: "served", credentials: "none"}, {opening: "connect"}) => [
        "connect has no route in the table of the build shelfService",
    ];
    case(["reserve"], {kind: "served", credentials: "none"}, {refresh: "again"}) => [
        "refresh again names no link of a screen",
    ];
    case(["reserve"], {kind: "served"}, {}) => [
        "credentials bearer are not served: this page sends no credential",
    ];
    case(["reserve"], {kind: "served", credentials: "include"}, {}) => [
        "credentials include needs a signed_out screen",
        "credentials include are not served: this page sends no credential",
    ];
    case(["reserve"], {kind: "served", base: "http://localhost/desk", credentials: "none"}, {}) => [
        "the base http://localhost/desk is no origin",
    ];
}

/// The problems of a page with one element that chains, or that gives the input of the gateway.
fn desk_element_problems(element: Any) -> List<String> {
    desk_problems(
        ["connect", "reserve", "loans"],
        [element],
        {kind: "served", credentials: "none"},
        {},
    )
}

examples desk_element_problems {
    case(
        {
            id: "both",
            component: "button",
            binds: {
                operation: "reserve",
                input: {book: "atlas", days: 1},
                then: ["connect"],
            },
        },
    ) => ["a chain of operations is not served: both"];
    case(
        {
            id: "forged",
            component: "button",
            binds: {operation: "reserve", input: {book: "atlas", days: 1, member: "ada"}},
        },
    ) => ["reserve takes member from the gateway, never from a screen"];
}
