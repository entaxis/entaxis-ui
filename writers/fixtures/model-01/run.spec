spec 0.1

# A program run in the page (records/run-host-design.md §2): a declared
# program the page starts in a worker on entaxis-host-web, the grant it runs
# under, the listeners the page's uses reach it on, and the scope that shows
# its phase, exit and output. The page's run of it is RunState (live.spec).
# Everything a page run receives ships with the site: its program, arguments,
# environment and stdin are public, so each is a declared literal and never a
# secret (records/run-host-design.md §7, org adr-0028).

package ui

# How the program reaches the host in the worker (entaxis-host
# docs/web-host.md §4): a WebAssembly module the browser compiles and runs on
# the host's own build (`{wasm}`), or the bytes of a cir/1 module that cir's
# interpreter cir-run-web runs (`{interpreter, module}`, cir docs/cir.md §3.4).
type ProgramForm = Compiled | Interpreted

# What the run may reach: the capabilities a page host answers (entaxis-host
# docs/web-host.md §3), written as entaxis-host's grant JSON. `process`
# grants the arguments and the environment names of `envNames`; `listeners`
# the HTTP listeners the page sends requests to; `records` the record
# collections of a RecordStore, which no page host provides yet
# (records/run-host-design.md §10, HOST-4): the writer refuses a nonempty
# list by name until one does.
type RunGrant {
    stdio : Bool = true
    process : Bool = false
    envNames : List<Text> = []
    clock : Bool = false
    entropy : Bool = false
    listeners : List<Text> = []
    records : List<Text> = []

    check unique(envNames)
    check unique(listeners)
    check unique(records)
    check all n in envNames : n != ""
    check all n in records : n != ""
    check nonempty(envNames) implies process
    # A listener is a lower-case name, as the page's `bound` `page:<name>`
    # shows it.
    check all n in listeners : matches(n, "[a-z][a-z0-9-]*")
}

# The route table a listener answers through `http_listen`'s `routes` (spec
# docs/routes.md §7.3): none, `[]`, or the table of the build the page calls,
# the WriterRequest.routes of its Build's `routesOf`
# (records/console-design.md D160), so the program serves the paths the
# page's calls take.
type ListenerTable = Empty | Served

# A listener of the run, by the name the grant gives it.
type RunListener {
    name : Text
    table : ListenerTable = Empty

    check name != ""
}

# A program the page runs: its bytes as a declared Product resource (a
# declared File resource until spec builds ProgramOf, whose Built resource
# then takes its place, records/run-host-design.md §5.1), how the host runs
# them, the grant, the arguments, the environment and stdin, the listeners,
# whether the page starts it when it loads, how many lines of its output the
# page keeps, and how long Stop waits for the run to end before the page ends
# its worker.
type ProgramRun {
    name : Text
    form : ProgramForm
    program : Resource
    grant : RunGrant
    args : List<Text> = []
    env : Map<Text, Text> = []
    stdin : Text = ""
    listeners : List<RunListener> = []
    autostart : Bool = true
    keep : Natural = 1000
    stopGrace : Duration = 10s

    check matches(name, "[a-z][a-z0-9-]*")
    check keep > 0
    check stopGrace > 0ms
    check unique(listeners.name)
    check all l in listeners : contains(grant.listeners, l.name)
    check all n in grant.listeners : contains(listeners.name, n)
    check all k in keys(env) : contains(grant.envNames, k)
    check nonempty(args) implies grant.process
    # Open: the program is a file the site ships, a resource of placement
    # Product: a Host resource, a file of the machine the build runs on, is
    # how a secret is bound (adr-0028), and a page run never receives one.
    # A rule names no member of std::core::Placement (gap
    # spec-rule-names-no-member-of-a-standard-enum); the writer refuses
    # another placement.
    check runProgram(program)
}

# The stream a line of output came on: the program's standard output and
# error, and the host's channel, where the runtime of a boundary module or
# the interpreter writes a panic's text (entaxis-host docs/web-host.md §4).
type OutputStream = Stdout | Stderr | Channel

# One line of a run's output, numbered from 0 in the order the run wrote it;
# the number keys a log's repetition.
type OutputLine {
    seq : Natural
    stream : OutputStream
    text : Text

    # Open: no two lines of one run hold one number, so a log keys its
    # lines by it. Needs a rule over the items of a list that holds the
    # record.
    check identity(seq)
}

# Where a use's requests go on a page: the run's listener in place of the
# page's origin (records/run-host-design.md §8). A use without a base calls
# the page's origin, as before.
type ApiBase {
    use : HttpUse
    run : ProgramRun
    listener : Text

    check listener != ""
    check contains(run.listeners.name, listener)
}

# The command of an action on a run: start it, or ask it to stop.
type RunCommand = Start | Stop

# The body form Program: a scope over `body`, bound under `as` to the page's
# run of `run` (live.spec RunState). Two scopes of one ProgramRun on one
# page show the same run. `messages` are the texts of the run's `error`
# (records/console-design.md D83): `isolation` (placeholder `detail`) when
# the page is not cross-origin isolated, `start` (`code`, `detail`) when the
# host refuses the start, `load` (`detail`) when the host module or the
# program does not load or its digest is not the one the build wrote,
# `refused` (`primitive`, `refused`, `detail`) when a refusal of the host
# ends the run, and `trap` (`detail`) when the run ends in a trap or the page
# ends its worker.
type ProgramScope {
    run : ProgramRun
    as : Text
    body : Body
    messages : List<MessageText> = []

    check as != ""
    check unique(messages)
    check unique(messages.code)
    check all m in messages : m.code == "isolation" or m.code == "start" or m.code == "load" or m.code == "refused" or m.code == "trap"
}
