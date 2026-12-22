spec 0.3

// A program run in the page (records/run-host-design.md §2): a declared
// program the page starts in a worker on entaxis-host-web, the grant it runs
// under, the listeners the page's uses reach it on, and the scope that shows
// its phase, exit and output. The page's run of it is RunState (live.spec).
// Everything a page run receives ships with the site: its program, arguments,
// environment and stdin are public, so each is a declared literal and never a
// secret (records/run-host-design.md §7, org adr-0028).
package ui;

// How the program reaches the host in the worker (entaxis-host
// docs/web-host.md §4): a WebAssembly module the browser compiles and runs on
// the host's own build (`{wasm}`), or the bytes of a cir/1 module that cir's
// interpreter cir-run-web runs (`{interpreter, module}`, cir docs/cir.md §3.4).
#[seq(107)]
enum ProgramForm { Compiled, Interpreted }

// What the run may reach: the capabilities a page host answers (entaxis-host
// docs/web-host.md §3), written as entaxis-host's grant JSON. `process`
// grants the arguments and the environment names of `envNames`; `listeners`
// the HTTP listeners the page sends requests to; `records` the record
// collections of a RecordStore, which no page host provides yet
// (records/run-host-design.md §10, HOST-4): the writer refuses a nonempty
// list by name until one does.
// A listener is a lower-case name, as the page's `bound` `page:<name>`
// shows it.
#[seq(108)]
#[rules([
spec01::unique(self.envNames),
spec01::unique(self.listeners),
spec01::unique(self.records),
all(self.envNames, |n| n != ""),
all(self.records, |n| n != ""),
!spec01::nonempty(self.envNames) || self.process,
all(self.listeners, |n| spec01::matches(n, "[a-z][a-z0-9-]*"))
])]
struct RunGrant {
    #[default(true)]
    stdio: Bool;
    #[default(false)]
    process: Bool;
    #[default([])]
    envNames: List<String>;
    #[default(false)]
    clock: Bool;
    #[default(false)]
    entropy: Bool;
    #[default([])]
    listeners: List<String>;
    #[default([])]
    records: List<String>;
}

// The route table a listener answers through `http_listen`'s `routes` (spec
// docs/routes.md §7.3): none, `[]`, or the table of the build the page calls,
// the WriterRequest.routes of its Build's `routesOf`
// (records/console-design.md D160), so the program serves the paths the
// page's calls take.
#[seq(109)]
enum ListenerTable { Empty, Served }

// A listener of the run, by the name the grant gives it.
#[seq(110)]
#[rules([
self.name != ""
])]
struct RunListener {
    name: String;
    #[default(ListenerTable.Empty)]
    table: ListenerTable;
}

// A program the page runs: its bytes as a declared Product resource (a
// declared File resource until spec builds ProgramOf, whose Built resource
// then takes its place, records/run-host-design.md §5.1), how the host runs
// them, the grant, the arguments, the environment and stdin, the listeners,
// whether the page starts it when it loads, how many lines of its output the
// page keeps, and how long Stop waits for the run to end before the page ends
// its worker.
// Open: the program is a file the site ships, a resource of placement
// Product: a Host resource, a file of the machine the build runs on, is
// how a secret is bound (adr-0028), and a page run never receives one.
// A rule names no member of std::core::Placement (gap
// spec-rule-names-no-member-of-a-standard-enum); the writer refuses
// another placement.
#[undeclared]
fn runProgram(program: std::core::Resource) -> Bool;

#[seq(111)]
#[rules([
spec01::matches(self.name, "[a-z][a-z0-9-]*"),
self.keep > spec01::natural(0),
self.stopGrace > 0,
spec01::unique(map(self.listeners, |item| item.name)),
all(self.listeners, |l| spec01::contains(self.grant.listeners, l.name)),
all(self.grant.listeners, |n| spec01::contains(map(self.listeners, |item| item.name), n)),
all(spec01::keys(self.env), |k| spec01::contains(self.grant.envNames, k)),
!spec01::nonempty(self.args) || self.grant.process,
runProgram(self.program)
])]
struct ProgramRun {
    name: String;
    form: ProgramForm;
    program: std::core::Resource;
    grant: RunGrant;
    #[default([])]
    args: List<String>;
    #[default({})]
    env: Map<String, String>;
    #[default("")]
    stdin: String;
    #[default([])]
    listeners: List<RunListener>;
    #[default(true)]
    autostart: Bool;
    #[default(1000)]
    keep: Natural;
    #[default(10)]
    stopGrace: Duration;
}

// The stream a line of output came on: the program's standard output and
// error, and the host's channel, where the runtime of a boundary module or
// the interpreter writes a panic's text (entaxis-host docs/web-host.md §4).
#[seq(112)]
enum OutputStream { Stdout, Stderr, Channel }

// One line of a run's output, numbered from 0 in the order the run wrote it;
// the number keys a log's repetition.
// Open: no two lines of one run hold one number, so a log keys its
// lines by it. Needs a rule over the items of a list that holds the
// record.
#[seq(113)]
#[rules([
identity(self.seq)
])]
struct OutputLine {
    seq: Natural;
    stream: OutputStream;
    text: String;
}

// Where a use's requests go on a page: the run's listener in place of the
// page's origin (records/run-host-design.md §8). A use without a base calls
// the page's origin, as before.
#[seq(114)]
#[rules([
self.listener != "",
spec01::contains(map(self.run.listeners, |item| item.name), self.listener)
])]
struct ApiBase {
    use: HttpUse;
    run: ProgramRun;
    listener: String;
}

// The command of an action on a run: start it, or ask it to stop.
#[seq(115)]
enum RunCommand { Start, Stop }

// The body form Program: a scope over `body`, bound under `as` to the page's
// run of `run` (live.spec RunState). Two scopes of one ProgramRun on one
// page show the same run. `messages` are the texts of the run's `error`
// (records/console-design.md D83): `isolation` (placeholder `detail`) when
// the page is not cross-origin isolated, `start` (`code`, `detail`) when the
// host refuses the start, `load` (`detail`) when the host module or the
// program does not load or its digest is not the one the build wrote,
// `refused` (`primitive`, `refused`, `detail`) when a refusal of the host
// ends the run, and `trap` (`detail`) when the run ends in a trap or the page
// ends its worker.
#[seq(116)]
#[rules([
self.as != "",
spec01::unique(self.messages),
spec01::unique(map(self.messages, |item| item.code)),
all(self.messages, |m| m.code == "isolation" || m.code == "start" || m.code == "load" || m.code == "refused" || m.code == "trap")
])]
struct ProgramScope {
    run: ProgramRun;
    as: String;
    body: Body;
    #[default([])]
    messages: List<MessageText>;
}
