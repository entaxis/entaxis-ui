spec 0.1

# The direct HTTP client of an application's screens (0.6.x
# entaxis-ui-http): only routes the screens use. The host owns
# authentication, authorization, command execution and storage.

package ui

# The public part of an operation's request. Header fields are never client
# inputs. Of the body members, `emptyRecords` are sent as the empty record
# `{}` whatever the inputs (the facts and results of a service step), and
# `records` take a record of named values (a form's draft), not a scalar.
# `queryParameters` are the names and types of the query parameters of a
# GET (spec batch 2b, A-8): each is sent once, as `name=` and the
# percent-encoded JSON text of one tagged value (docs/contracts.md §1), and
# a parameter given twice is `bad-input`.
type HttpRoutePlan {
    name : Text
    method : Text
    path : Text
    body : List<Text> = []
    emptyRecords : List<Text> = []
    records : List<Text> = []
    queryParameters : List<Parameter> = []

    check name != ""
    check unique(body)
    check unique(emptyRecords)
    check unique(records)
    check unique(queryParameters)
    check nonempty(queryParameters) implies method == "GET"
    # The query parameters have distinct names.
    check unique(queryParameters.name)
    # A path is absolute (http_path_ok), or relative to the site's root, on
    # the origin that serves the front end; any path of spec docs/routes.md
    # §3's grammar (adr-0046, "Any path"), none assumed under `api/`: the
    # studio's routes lie under `_/studio` (records/console-design.md D67).
    # It never names another host (`//elsewhere`). The paths routes.md §3.1
    # holds, for health, the dev controls and the front end's files, are the
    # writer's to refuse: they depend on the origin and on the files it
    # writes, and a placeholder takes one only through its value. A path may
    # also be one placeholder of a whole path, `{field...}`: the use's field
    # holds the path of each call, a relative path of that grammar known
    # when the page is built, whose placeholders name other fields of the
    # use. The console's plans take so the paths of the service's route
    # table (`ServiceType.listPath`, `ServiceEvent.firePath`, spec
    # docs/routes.md §8.4, records/console-design.md D160).
    check path != ""
    check not startsWith(path, "//")
    check not contains(split(path, "/"), ".") and not contains(split(path, "/"), "..")
    # Every segment, after the leading `/` of an absolute path, is a literal
    # ^[a-zA-Z0-9._~-]+$ other than . and .., or a whole input placeholder
    # {id}, an input's name in braces (http_id); or the path is one
    # placeholder of a whole path, {field...}.
    check startsWith(path, "/") implies all s in split(slice(path, 1, length(path)), "/") : matches(s, "[a-zA-Z0-9._~-]+") and s != "." and s != ".." or matches(s, "[{][a-zA-Z_][a-zA-Z0-9_-]*[}]")
    check not startsWith(path, "/") implies matches(path, "[{][a-zA-Z_][a-zA-Z0-9_-]*[.][.][.][}]") or (all s in split(path, "/") : matches(s, "[a-zA-Z0-9._~-]+") and s != "." and s != ".." or matches(s, "[{][a-zA-Z_][a-zA-Z0-9_-]*[}]"))
    # The empty and record members are body members, and none is both.
    check all m in emptyRecords : contains(body, m) and not contains(records, m)
    check all m in records : contains(body, m)
}

# The service declaration of a binding, projected before any target code is
# emitted: whether it is a query, its fields, the required ones, those the
# gateway supplies as headers, and whether the client supports it.
type HttpBinding {
    route : HttpRoutePlan
    query : Bool
    fields : List<Text>
    required : List<Text>
    headers : List<Text>
    supported : Bool

    check unique(fields)
    check unique(headers)
    # Each field has one source, a path placeholder `{field}`, a body member
    # or a header, so every field is mapped (http_use_problems).
    check all f in fields : count(split(route.path, "/"), "{" + f + "}") + count(route.body, f) + count(headers, f) == 1
}

# The model of the tagged values an HTTP use exchanges (spec
# docs/contracts.md §1, records/console-design.md D144): spec-model/1
# (`text`, `nat`, a member by its name, a Decimal as the member named by its
# numeral, a Map as a list of pairs) or spec-model/2 (`string`, `int`,
# `number`, `decimal`, `time`, a member with its enum's type, `record`,
# `map`, `null`, and JSON `null` for an unknown value). A use names its
# model, since a page may read one model's service and the other's
# simulation; a value of the other model is refused by name.
type ValueModel = SpecModel1 | SpecModel2

# One use of a binding by a screen. Opening is an explicitly selected
# input-free command. A front end without a service placement gives a use
# its own `route` and the type of its `answer` (a host type, as
# Parameter.valueType). A query without a route whose answer is
# `ui::PageTimes` asks no service: the page answers it with the times it
# measured of itself (live.spec). A query may read again every `refresh` and
# once after each answer of the commands in `after`. `timeout` bounds the wait
# for an answer, after which the outcome is unknown (§8). `fields` names
# the inputs a screen gives the use, none unless it says so.
# `queryArguments` bind the values of the route's query parameters: each
# names one and gives a literal text, a binding of a constant (`50`,
# `true`) or a binding of one of the use's `fields`, whose value the screen
# supplies as it supplies a path placeholder. `unread` names the keys the
# records of its answer carry that the page does not read and the answer
# type does not name, such as an instance's `type`, which no record type
# can name since `type` is a keyword of spec; the page refuses an answer
# that holds any other key its type does not name, by the key and its
# place (records/console-design.md D109). `values` names the model whose
# tagged values the answer's `Value` fields, the body's records and the
# query's values carry (records/console-design.md D144).
type HttpUse {
    name : Text
    query : Bool
    fields : List<Text> = []
    opening : Bool
    route : Option<HttpRoutePlan>
    answer : Option<Text>
    refresh : Option<Duration>
    after : List<HttpUse> = []
    timeout : Option<Duration>
    queryArguments : List<Argument> = []
    unread : List<Text> = []
    values : ValueModel = SpecModel1

    check unique(fields)
    check unique(unread)
    check opening implies not query and empty(fields)
    check answer != ""
    check refresh > 0ms
    check timeout > 0ms
    check unique(after)
    check unique(queryArguments)
    # Only a query reads again, and only a query has query parameters.
    check nonempty(after) implies query
    check nonempty(queryArguments) implies query
    # Open: one argument per query parameter of the route, each a constant
    # of the parameter's type or a field of the use. Needs paths through
    # `Option` (route.queryParameters) and the type of a binding's
    # expression.
    check queryArgumentsBound(route, queryArguments, fields)
    # Open: needs `present` evaluated at check time.
    check present(refresh) implies query
    # Open: a use without a route of its own names one binding of its kind
    # with method GET for a query and POST for a command, no body on a GET,
    # and the screen inputs match the request (http_use_problems). Needs
    # `absent` evaluated at check time (a use without a route of its own);
    # a rule over the bindings, instances of another type, is there.
    check matchesBinding(name, query, fields)
    # Open: a route of its own is held to the same rules: route.name ==
    # name, the method, no body on a GET, and the inputs are the path
    # placeholders and the body members other than the empty records. Needs
    # paths through `Option` (route.name, route.method, ...).
    check ownRoute(route, name, query, fields)
    # Each use in `after` is a command.
    check all u in after : not u.query
}

# A session identified by a constant GET and required string fields of its
# answer. The application names a logout link only when it has one.
type HttpSession {
    read : Text
    input : Map<Text, Text>
    identity : List<Text>
    logout : Text
    precondition : Option<Text>
    readback : Option<Text>

    check unique(identity)
    check read != "" implies nonempty(identity)
    check nonempty(identity) implies read != ""
    # Field names are identifiers (http_id): the identity fields, the
    # precondition and the readback.
    check all f in identity : matches(f, "[a-zA-Z_][a-zA-Z0-9_-]*") and f != "__proto__" and f != "constructor" and f != "prototype"
    check matches(precondition, "[a-zA-Z_][a-zA-Z0-9_-]*") and precondition != "__proto__" and precondition != "constructor" and precondition != "prototype"
    check matches(readback, "[a-zA-Z_][a-zA-Z0-9_-]*") and readback != "__proto__" and readback != "constructor" and readback != "prototype"
    # Open: the read is a screen query with identical literal inputs and the
    # identity fields are required string fields of its answer
    # (http_session_problems). Needs the fields of the answer's type, a host
    # type the model names by text (HttpUse.answer), and a rule over the
    # screen's queries.
    check validSession(read, identity)
}
