spec 0.1

# The transport of the synthetic screens of the run host (records/run-host-design.md
# §3, §9.2): the program echo-api.wasm, a boundary module compiled from
# echo-api.wat beside it, run in the page on the grant its requirement names
# (`echoRun`), a second run of it (`otherRun`), and a third on a grant that
# lacks what it requires (`narrowRun`); the cir/1 program mirror.json, which
# cir's interpreter runs (`mirrorRun`); their Start and Stop; and the uses whose
# requests a page sends to a run's listener `api` in place of its origin
# (page.spec, `bases`). As the other fixtures' transports, it is library source in spec 0.1 of the root
# package and checks with `.model/` alone: no JSX form writes a type, a
# program run, a use or an action.

use ui::{Action, HttpRoutePlan, HttpUse, Parameter, ProgramRun, RunGrant, RunListener}

# What the program answers each request: its target, and the POSTs the run
# took so far.
type Echo {
    target : Text
    posts : Natural
}

echoModule : Resource {
    path = "echo-api.wasm"
    media = "application/wasm"
}

echoGrant : RunGrant {
    process = true
    envNames = ["NAME"]
    listeners = ["api"]
}

echoListener : RunListener {
    name = "api"
}

echoRun : ProgramRun {
    name = "echo"
    form = Compiled
    program = echoModule
    grant = echoGrant
    env = [["NAME", "page"]]
    listeners = [echoListener]
}

otherRun : ProgramRun {
    name = "other"
    form = Compiled
    program = echoModule
    grant = echoGrant
    env = [["NAME", "other"]]
    listeners = [echoListener]
}

# A grant of the listener alone: the program requires the environment's NAME
# too, so its start is refused.
narrowGrant : RunGrant {
    listeners = ["api"]
}

narrowRun : ProgramRun {
    name = "narrow"
    form = Compiled
    program = echoModule
    grant = narrowGrant
    listeners = [echoListener]
}

# A cir/1 program, which cir's interpreter runs in the page. It answers as the
# echo does and requires the listener alone.
mirrorProgram : Resource {
    path = "mirror.json"
    media = "application/json"
}

mirrorRun : ProgramRun {
    name = "mirror"
    form = Interpreted
    program = mirrorProgram
    grant = narrowGrant
    listeners = [echoListener]
}

stopMirror : Action {
    name = "stopMirror"
    run = mirrorRun
    command = Stop
}

startEcho : Action {
    name = "startEcho"
    run = echoRun
    command = Start
}

stopEcho : Action {
    name = "stopEcho"
    run = echoRun
    command = Stop
}

startOther : Action {
    name = "startOther"
    run = otherRun
    command = Start
}

stopOther : Action {
    name = "stopOther"
    run = otherRun
    command = Stop
}

itemsRoute : HttpRoutePlan {
    name = "items"
    method = "GET"
    path = "api/items"
}

items : HttpUse {
    name = "items"
    query = true
    opening = false
    route = itemsRoute
    answer = "Echo"
    after = [add]
}

# The same read, sent to another run by the page that holds both.
otherItems : HttpUse {
    name = "otherItems"
    query = true
    opening = false
    route = itemsRoute
    answer = "Echo"
    after = [add]
}

addRoute : HttpRoutePlan {
    name = "add"
    method = "POST"
    path = "api/items"
    body = ["facts", "args", "out"]
    emptyRecords = ["facts", "out"]
    records = ["args"]
}

add : HttpUse {
    name = "add"
    query = false
    fields = ["args"]
    opening = false
    route = addRoute
    answer = "Echo"
    timeout = 10s
}

addItem : Action {
    name = "addItem"
    parameters = [addItem_args]
    transport = add
}

addItem_args : Parameter {
    name = "args"
    valueType = "Map<Text, Value>"
}
