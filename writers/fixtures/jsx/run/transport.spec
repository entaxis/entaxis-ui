spec 0.1

# The transport of the synthetic screen Echo.jsx (records/run-host-design.md
# §3, §9.2): the program echo-api.wasm, a boundary module compiled from
# echo-api.wat beside it, run in the page on the grant its requirement names,
# its Start and Stop, and two uses whose requests the page sends to its
# listener `api` in place of the page's origin (page.spec, `bases`). As the
# other fixtures' transports, it is library source in spec 0.1 of the root
# package and checks with `.model/` alone: no JSX form writes a type, a
# program run, a use or an action.

use ui::{Action, HttpRoutePlan, HttpUse, Parameter, ProgramRun, RunGrant, RunListener}

# What the program answers each request: its target.
type Echo {
    target : Text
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
