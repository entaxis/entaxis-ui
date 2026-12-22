spec 0.1

# The transport of the synthetic screen Messages.jsx (records/console-design.md
# D83): GET api/entries, the read whose failures the screen names, and POST
# api/entries, the submission of its form. As console/console.spec, it is
# library source in spec 0.1 and checks with `.model/` alone: no JSX form
# writes a route or a use.

use ui::{Action, HttpRoutePlan, HttpUse, Parameter}

entriesRoute : HttpRoutePlan {
    name = "entries"
    method = "GET"
    path = "api/entries"
}

sendRoute : HttpRoutePlan {
    name = "send"
    method = "POST"
    path = "api/entries"
    body = ["facts", "args", "out"]
    emptyRecords = ["facts", "out"]
    records = ["args"]
}

entries : HttpUse {
    name = "entries"
    query = true
    fields = []
    opening = false
    route = entriesRoute
    answer = "List<ui::TraceLine>"
    refresh = 2s
    after = [sendUse]
}

sendUse : HttpUse {
    name = "send"
    query = false
    fields = ["args"]
    opening = false
    route = sendRoute
    answer = "ui::TraceLine"
    timeout = 10s
}

sendEntries : Action {
    name = "sendEntries"
    parameters = [sendEntries_args]
    transport = sendUse
}

sendEntries_args : Parameter {
    name = "args"
    valueType = "Map<Text, Value>"
}
