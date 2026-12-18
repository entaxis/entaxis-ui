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
