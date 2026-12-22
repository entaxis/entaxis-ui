spec 0.3

// The direct HTTP client of an application's screens (0.6.x
// entaxis-ui-http): only routes the screens use. The host owns
// authentication, authorization, command execution and storage.
package ui;

// The public part of an operation's request. Header fields are never client
// inputs. Of the body members, `emptyRecords` are sent as the empty record
// `{}` whatever the inputs (the facts and results of a service step), and
// `records` take a record of named values (a form's draft), not a scalar.
// `queryParameters` are the names and types of the query parameters of a
// GET (spec batch 2b, A-8): each is sent once, as `name=` and the
// percent-encoded JSON text of one tagged value (docs/contracts.md §1), and
// a parameter given twice is `bad-input`.
// The query parameters have distinct names.
// A path is absolute (http_path_ok), or relative to the site's root, on
// the origin that serves the front end; any path of spec docs/routes.md
// §3's grammar (adr-0046, "Any path"), none assumed under `api/`: the
// studio's routes lie under `_/studio` (records/console-design.md D67).
// It never names another host (`//elsewhere`). The paths routes.md §3.1
// holds, for health, the dev controls and the front end's files, are the
// writer's to refuse: they depend on the origin and on the files it
// writes, and a placeholder takes one only through its value. A path may
// also be one placeholder of a whole path, `{field...}`: the use's field
// holds the path of each call, a relative path of that grammar known
// when the page is built, whose placeholders name other fields of the
// use. The console's plans take so the paths of the service's route
// table (`ServiceType.listPath`, `ServiceEvent.firePath`, spec
// docs/routes.md §8.4, records/console-design.md D160).
// Every segment, after the leading `/` of an absolute path, is a literal
// ^[a-zA-Z0-9._~-]+$ other than . and .., or a whole input placeholder
// {id}, an input's name in braces (http_id); or the path is one
// placeholder of a whole path, {field...}.
// The empty and record members are body members, and none is both.
#[seq(35)]
#[rules([
self.name != "",
spec01::unique(self.body),
spec01::unique(self.emptyRecords),
spec01::unique(self.records),
spec01::unique(self.queryParameters),
!spec01::nonempty(self.queryParameters) || self.method == "GET",
spec01::unique(map(self.queryParameters, |item| item.name)),
self.path != "",
!spec01::startsWith(self.path, "//"),
!spec01::contains(spec01::split(self.path, "/"), ".") && !spec01::contains(spec01::split(self.path, "/"), ".."),
!spec01::startsWith(self.path, "/") || all(spec01::split(spec01::slice(self.path, spec01::natural(1), spec01::length(self.path)), "/"), |s| spec01::matches(s, "[a-zA-Z0-9._~-]+") && s != "." && s != ".." || spec01::matches(s, "[{][a-zA-Z_][a-zA-Z0-9_-]*[}]")),
!!spec01::startsWith(self.path, "/") || (spec01::matches(self.path, "[{][a-zA-Z_][a-zA-Z0-9_-]*[.][.][.][}]") || all(spec01::split(self.path, "/"), |s| spec01::matches(s, "[a-zA-Z0-9._~-]+") && s != "." && s != ".." || spec01::matches(s, "[{][a-zA-Z_][a-zA-Z0-9_-]*[}]"))),
all(self.emptyRecords, |m| spec01::contains(self.body, m) && !spec01::contains(self.records, m)),
all(self.records, |m| spec01::contains(self.body, m))
])]
struct HttpRoutePlan {
    name: String;
    method: String;
    path: String;
    #[default([])]
    body: List<String>;
    #[default([])]
    emptyRecords: List<String>;
    #[default([])]
    records: List<String>;
    #[default([])]
    queryParameters: List<Parameter>;
}

// The service declaration of a binding, projected before any target code is
// emitted: whether it is a query, its fields, the required ones, those the
// gateway supplies as headers, and whether the client supports it.
// Each field has one source, a path placeholder `{field}`, a body member
// or a header, so every field is mapped (http_use_problems).
#[seq(36)]
#[rules([
spec01::unique(self.fields),
spec01::unique(self.headers),
all(self.fields, |f| spec01::count(spec01::split(self.route.path, "/"), "{" + f + "}") + spec01::count(self.route.body, f) + spec01::count(self.headers, f) == spec01::natural(1))
])]
struct HttpBinding {
    route: HttpRoutePlan;
    query: Bool;
    fields: List<String>;
    required: List<String>;
    headers: List<String>;
    supported: Bool;
}

// The model of the tagged values an HTTP use exchanges (spec
// docs/contracts.md §1, records/console-design.md D144): spec-model/1
// (`text`, `nat`, a member by its name, a Decimal as the member named by its
// numeral, a Map as a list of pairs) or spec-model/2 (`string`, `int`,
// `number`, `decimal`, `time`, a member with its enum's type, `record`,
// `map`, `null`, and JSON `null` for an unknown value). A use names its
// model, since a page may read one model's service and the other's
// simulation; a value of the other model is refused by name.
#[seq(37)]
enum ValueModel { SpecModel1, SpecModel2 }

// One use of a binding by a screen. Opening is an explicitly selected
// input-free command. A front end without a service placement gives a use
// its own `route` and the type of its `answer` (a host type, as
// Parameter.valueType). A query without a route whose answer is
// `ui::PageTimes` asks no service: the page answers it with the times it
// measured of itself (live.spec). A query may read again every `refresh` and
// once after each answer of the commands in `after`. `timeout` bounds the wait
// for an answer, after which the outcome is unknown (§8). `fields` names
// the inputs a screen gives the use, none unless it says so.
// `queryArguments` bind the values of the route's query parameters: each
// names one and gives a literal text, a binding of a constant (`50`,
// `true`) or a binding of one of the use's `fields`, whose value the screen
// supplies as it supplies a path placeholder. `unread` names the keys the
// records of its answer carry that the page does not read and the answer
// type does not name, such as an instance's `type`, which no record type
// can name since `type` is a keyword of spec; the page refuses an answer
// that holds any other key its type does not name, by the key and its
// place (records/console-design.md D109). `values` names the model whose
// tagged values the answer's `Value` fields, the body's records and the
// query's values carry (records/console-design.md D144).
// Only a query reads again, and only a query has query parameters.
// Open: one argument per query parameter of the route, each a constant
// of the parameter's type or a field of the use. Needs paths through
// `Option` (route.queryParameters) and the type of a binding's
// expression.
// Open: needs `present` evaluated at check time.
// Open: a use without a route of its own names one binding of its kind
// with method GET for a query and POST for a command, no body on a GET,
// and the screen inputs match the request (http_use_problems). Needs
// `absent` evaluated at check time (a use without a route of its own);
// a rule over the bindings, instances of another type, is there.
// Open: a route of its own is held to the same rules: route.name ==
// name, the method, no body on a GET, and the inputs are the path
// placeholders and the body members other than the empty records. Needs
// paths through `Option` (route.name, route.method, ...).
// Each use in `after` is a command.
#[undeclared]
fn queryArgumentsBound(route: HttpRoutePlan?, queryArguments: List<Argument>, fields: List<String>) -> Bool;

#[undeclared]
fn matchesBinding(name: String, query: Bool, fields: List<String>) -> Bool;

#[undeclared]
fn ownRoute(route: HttpRoutePlan?, name: String, query: Bool, fields: List<String>) -> Bool;

#[seq(38)]
#[rules([
spec01::unique(self.fields),
spec01::unique(self.unread),
!self.opening || !self.query && spec01::empty(self.fields),
self.answer != "",
self.refresh > 0,
self.timeout > 0,
spec01::unique(self.after),
spec01::unique(self.queryArguments),
!spec01::nonempty(self.after) || self.query,
!spec01::nonempty(self.queryArguments) || self.query,
queryArgumentsBound(self.route, self.queryArguments, self.fields),
!spec01::present(self.refresh) || self.query,
matchesBinding(self.name, self.query, self.fields),
ownRoute(self.route, self.name, self.query, self.fields),
all(self.after, |u| !u.query)
])]
struct HttpUse {
    name: String;
    query: Bool;
    #[default([])]
    fields: List<String>;
    opening: Bool;
    route: HttpRoutePlan?;
    answer: String?;
    refresh: Duration?;
    #[default([])]
    after: List<HttpUse>;
    timeout: Duration?;
    #[default([])]
    queryArguments: List<Argument>;
    #[default([])]
    unread: List<String>;
    #[default(ValueModel.SpecModel1)]
    values: ValueModel;
}

// A session identified by a constant GET and required string fields of its
// answer. The application names a logout link only when it has one.
// Field names are identifiers (http_id): the identity fields, the
// precondition and the readback.
// Open: the read is a screen query with identical literal inputs and the
// identity fields are required string fields of its answer
// (http_session_problems). Needs the fields of the answer's type, a host
// type the model names by text (HttpUse.answer), and a rule over the
// screen's queries.
#[undeclared]
fn validSession(read: String, identity: List<String>) -> Bool;

#[seq(39)]
#[rules([
spec01::unique(self.identity),
!(self.read != "") || spec01::nonempty(self.identity),
!spec01::nonempty(self.identity) || self.read != "",
all(self.identity, |f| spec01::matches(f, "[a-zA-Z_][a-zA-Z0-9_-]*") && f != "__proto__" && f != "constructor" && f != "prototype"),
spec01::matches(self.precondition, "[a-zA-Z_][a-zA-Z0-9_-]*") && self.precondition != "__proto__" && self.precondition != "constructor" && self.precondition != "prototype",
spec01::matches(self.readback, "[a-zA-Z_][a-zA-Z0-9_-]*") && self.readback != "__proto__" && self.readback != "constructor" && self.readback != "prototype",
validSession(self.read, self.identity)
])]
struct HttpSession {
    read: String;
    input: Map<String, String>;
    identity: List<String>;
    logout: String;
    precondition: String?;
    readback: String?;
}
