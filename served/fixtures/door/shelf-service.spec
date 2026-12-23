systems 2

/// The service of the shelf in the browser test: it answers the routes of the shelf's build over
/// one listener, a connection at a time, and closes each connection after its answer.
///
/// It speaks the contract of the package `entaxis-ui-http`. Every answer names the digest of the
/// table the service was built from in the header `Routes-Digest`.
package shelf-service;
use shelf, entaxis-ui-http;

/// The table of the build that serves the shelf (`spec routes --json`).
fn served_routes() -> entaxis-ui-http::RouteTable;

/// One request: the operation or query its route names, and its inputs. `fault` says why the
/// request is none that the service takes.
struct Asked {
    name: String,
    book: String,
    days: Int,
    member: String,
    fault: String,
}

/// The value of a header, without the spaces around it, or nothing.
fn header_value(lines: List<String>, name: String) -> String {
    let found = filter(
        slice(lines, 1, len(lines)),
        |l| lower(trim(first(split(l, ":")))) == lower(name),
    );
    if len(found) != 1 {
        ""
    } else {
        trim(slice(found[0], index_of(found[0], ":") + 1, len(found[0])))
    }
}

examples header_value {
    case(["GET / HTTP/1.1", "Host: a:1", "x-member:  ada "], "X-Member") => "ada";
    case(["GET / HTTP/1.1", "Host: a:1"], "host") => "a:1";
    case(["GET / HTTP/1.1"], "host") => "";
    case(["GET / HTTP/1.1", "X-Member: ada", "X-Member: ben"], "X-Member") => "";
}

/// Whether a path is one of a route: an input stands for one segment that is not empty.
fn path_fits(pattern: String, path: String) -> Bool {
    let want = split(pattern, "/");
    let got = split(path, "/");
    len(want) == len(got) && all(
        range(0, len(want)),
        |i| if startswith(want[i], "{in.") { got[i] != "" } else { want[i] == got[i] },
    )
}

examples path_fits {
    case("/books/{in.book}/loans", "/books/atlas/loans") => true;
    case("/books/{in.book}/loans", "/books//loans") => false;
    case("/books/{in.book}/loans", "/books/atlas") => false;
    case("/loans", "/visits") => false;
}

/// What a request asks of the shelf, read by the routes of the table.
fn asked(table: entaxis-ui-http::RouteTable, head: String, body: String) -> Asked {
    let lines = split(head, "\r\n");
    let words = split(lines[0], " ");
    let found = if len(words) != 3 {
        []
    } else {
        filter(table.routes, |r| r.method == words[0] && path_fits(r.path, words[1]))
    };
    let none = {name: "", book: "", days: 0, member: "", fault: "no-route"};
    if len(found) != 1 {
        none
    } else {
        let route = found[0];
        let name = slice(route.target, len("fire shelf::Shelf."), len(route.target));
        let query = startswith(route.target, "ask ");
        let sent = if body == "" { {} } else { default(parse_json_result(body).value, {}) };
        let days = if type_of(sent) == "map" { default(sent["for-days"], 0) } else { 0 };
        let member = header_value(lines, "X-Member");
        if query {
            merge(none, {name: slice(route.target, len("ask shelf::Shelf."), len(route.target)), fault: ""})
        } else {
            if name == "connect" {
                merge(none, {name: name, fault: ""})
            } else {
                {
                    name: name,
                    book: split(words[1], "/")[2],
                    days: if type_of(days) == "number" { days } else { 0 },
                    member: member,
                    fault: if member == "" { "no-member" } else { "" },
                }
            }
        }
    }
}

/// The status of an answer in words of the protocol.
fn status_line(status: Int) -> String {
    let words = {
        "200": "OK",
        "201": "Created",
        "400": "Bad Request",
        "404": "Not Found",
        "409": "Conflict",
    };
    "HTTP/1.1 " + str(status) + " " + default(words[str(status)], "Unknown")
}

/// The octets of an answer with a JSON value.
fn answer_text(status: Int, value: Any, digest: String) -> String {
    let body = to_json(value);
    join_with(
        [
            status_line(status),
            "Content-Type: application/json",
            "Cache-Control: no-store",
            "Routes-Digest: " + digest,
            "Content-Length: " + str(octets_len(octets(body, "utf8"))),
            "Connection: close",
            "",
            body,
        ],
        "\r\n",
    )
}

examples answer_text {
    case(409, {reason: "reserved"}, "sha256:0") =>
        "HTTP/1.1 409 Conflict\r\nContent-Type: application/json\r\nCache-Control: no-store\r\nRoutes-Digest: sha256:0\r\nContent-Length: 21\r\nConnection: close\r\n\r\n{\"reason\":\"reserved\"}";
}

/// The listener, the connection and the frames of its requests.
system Door {
    effects network;

    params {
        table: entaxis-ui-http::RouteTable = served_routes();
        loans: List<shelf::Loan> = [];
    }

    state {
        lis: ListenerHandle? = null;
        bound: String = "";
        stream: StreamHandle? = null;
        inbuf: String = "";
        out: String = "";
        asked: String = "";
    }

    event Framed {}
    event Connect {}
    event Reserve { book: String, days: Int, member: String }
    event Ended {}

    port out: requires shelf::requests;
    port heard: offers shelf::news;

    let head_end = octets_index_of(state.inbuf, "DQoNCg");
    let head = if let.head_end < 0 {
        ""
    } else {
        let h = bytes_octets(slice(octets_bytes(state.inbuf), 0, let.head_end));
        if utf8_valid(h) { octets_text(h, "utf8") } else { "" }
    };
    let length = {
        let v = header_value(split(let.head, "\r\n"), "Content-Length");
        if v == "" { 0 } else { default(parse_number(v), 0) }
    };
    let whole = let.head_end >= 0
        && octets_len(state.inbuf) >= let.head_end + 4 + let.length;
    let body = if !let.whole {
        ""
    } else {
        let b = bytes_octets(
            slice(octets_bytes(state.inbuf), let.head_end + 4, let.head_end + 4 + let.length),
        );
        if utf8_valid(b) { octets_text(b, "utf8") } else { "" }
    };
    let request = asked(params.table, let.head, let.body);

    #[auto(true)]
    operation listen() answers { listener: ListenerHandle?, bound: String, failure: String }
        via boundary::tcp_listen { name: "shelf" }
    {
        require state.lis == null;
        require answer.failure == "";
        update { lis: answer.listener, bound: answer.bound };
    }

    /// The next connection waits until the present one is closed.
    operation accept() answers { stream: StreamHandle?, peer: String, failure: String }
        via boundary::tcp_try_accept { listener: if state.stream == null { state.lis } else { null } }
    {
        require answer.failure == "";
        update { stream: answer.stream, inbuf: "", out: "", asked: "" };
    }

    operation receive() answers { data: String, closed: Bool, failure: String }
        via boundary::tcp_try_recv { stream: state.stream, size: 0 }
    {
        emit Framed {} when !answer.closed;
        emit Ended {} when answer.closed;
        update {
            inbuf: if answer.closed {
                state.inbuf
            } else {
                bytes_octets(flatten([octets_bytes(state.inbuf), octets_bytes(answer.data)]))
            },
        };
    }

    /// Takes a request once it is whole, and answers a query and a fault itself.
    #[on([{system: Door, event: Framed}])]
    operation frame() {
        require let.whole && state.asked == "" else more;
        let r = let.request;
        emit Connect {} when r.fault == "" && r.name == "connect";
        emit Reserve {book: r.book, days: r.days, member: r.member}
            when r.fault == "" && r.name == "reserve";
        update {
            asked: if r.name == "" { "?" } else { r.name },
            out: if r.fault != "" {
                octets(
                    answer_text(
                        if r.fault == "no-route" { 404 } else { 400 },
                        {reason: r.fault},
                        params.table.digest,
                    ),
                    "utf8",
                )
            } else {
                if r.name == "loans" {
                    octets(answer_text(200, params.loans, params.table.digest), "utf8")
                } else {
                    state.out
                }
            },
        };
    }

    /// The shelf accepted the request.
    operation accepted() {
        update {
            out: octets(
                answer_text(if state.asked == "reserve" { 201 } else { 200 }, {}, params.table.digest),
                "utf8",
            ),
        };
    }

    /// The shelf refused the request.
    operation refused(reason: String) {
        update {
            out: octets(answer_text(409, {reason: reason}, params.table.digest), "utf8"),
        };
    }

    operation drain() answers { sent: Int, failure: String, pending: Bool }
        via boundary::tcp_try_send { stream: state.stream, data: state.out }
    {
        emit Ended {} when answer.failure != "" || answer.sent == octets_len(state.out);
        update {
            out: if answer.failure != "" {
                ""
            } else {
                bytes_octets(slice(octets_bytes(state.out), answer.sent, octets_len(state.out)))
            },
        };
    }

    #[on([{system: Door, event: Ended}])]
    operation close() answers { ok: Bool }
        via boundary::tcp_close { stream: state.stream }
    {
        update { stream: null, inbuf: "", out: "", asked: "" };
    }
}

/// The shelf behind its door.
system Library {
    part door: Door;
    part shelf: shelf::Shelf;

    #[failure({"door.Reserve": door.refused})]
    link requests: door.out -> shelf.desk {
        deliver door.Connect => shelf.connect;
        deliver door.Reserve => shelf.reserve;
        carry door.params.loans = parts.shelf.loans;
    };

    link news: shelf.told -> door.heard {
        deliver shelf.Visited => door.accepted;
        deliver shelf.Reserved => door.accepted;
    };
}

instance library {
    system: Library;
}
