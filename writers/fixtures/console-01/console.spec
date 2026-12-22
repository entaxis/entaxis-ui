spec 0.1

package ui::console

use ui::{Action, HttpRoutePlan, HttpUse, Parameter}

# The console's two routes take their paths from the service's route table
# (spec docs/routes.md §8.4, records/console-design.md D160): each call
# gives the whole path, a type's `listPath` or an event's `firePath`, which
# the writer fills in when the page is built; nothing here names a path.

listRoute : HttpRoutePlan {
    name = "instances"
    method = "GET"
    path = "{path...}"
}

fireRoute : HttpRoutePlan {
    name = "fire"
    method = "POST"
    path = "{path...}"
    body = ["facts", "args", "out"]
    emptyRecords = ["facts", "out"]
    records = ["args"]
}

instances : HttpUse {
    name = "instances"
    query = true
    fields = ["path"]
    opening = false
    route = listRoute
    answer = "List<ui::ServiceInstance>"
    refresh = 2s
    after = [fire]
    unread = ["type"]
}

fire : HttpUse {
    name = "fire"
    query = false
    fields = ["path", "id", "event", "args"]
    opening = false
    route = fireRoute
    answer = "ui::TraceLine"
    timeout = 10s
}

# The same list and step on spec-service/4 (spec docs/build.md §5.1), the
# API of a service built from spec-model/2: an instance with its lifecycle,
# params, state, lets and the operations it admits, values and bodies of
# spec-model/2, and the trace line of contracts §4 (On spec-model/2). A
# console built from a model of spec-model/2 reads these (ui::ServiceType
# model, records/spec-0.3.md), on the same two routes, each call giving
# the whole path.
instances4 : HttpUse {
    name = "instances4"
    query = true
    fields = ["path"]
    opening = false
    route = listRoute
    answer = "List<ui::ServiceInstance4>"
    refresh = 2s
    after = [fire4]
    unread = ["type"]
    values = SpecModel2
}

fire4 : HttpUse {
    name = "fire4"
    query = false
    fields = ["path", "id", "event", "args"]
    opening = false
    route = fireRoute
    answer = "ui::TraceLine4"
    timeout = 10s
    values = SpecModel2
}

fireEvent4 : Action {
    name = "fireEvent4"
    parameters = [pathInput, idInput, eventInput, argsInput]
    transport = fire4
}

fireEvent : Action {
    name = "fireEvent"
    parameters = [pathInput, idInput, eventInput, argsInput]
    transport = fire
}

pathInput : Parameter {
    name = "path"
    valueType = "Text"
}

idInput : Parameter {
    name = "id"
    valueType = "Text"
}

eventInput : Parameter {
    name = "event"
    valueType = "Text"
}

argsInput : Parameter {
    name = "args"
    valueType = "Map<Text, Value>"
}
