spec 0.1

use ui::{Action, HttpRoutePlan, HttpUse, Page, Parameter}

consolePage : Page {
    file = "index.html"
    title = "Service console"
    entry = console
}

listRoute : HttpRoutePlan {
    name = "instances"
    method = "GET"
    path = "api/{collection}"
}

fireRoute : HttpRoutePlan {
    name = "fire"
    method = "POST"
    path = "api/{collection}/{id}/{event}"
    body = ["facts", "args", "out"]
    emptyRecords = ["facts", "out"]
    records = ["args"]
}

instances : HttpUse {
    name = "instances"
    query = true
    fields = ["collection"]
    opening = false
    route = listRoute
    answer = "List<ui::ServiceInstance>"
    refresh = 2s
    after = [fire]
}

fire : HttpUse {
    name = "fire"
    query = false
    fields = ["collection", "id", "event", "args"]
    opening = false
    route = fireRoute
    answer = "ui::TraceLine"
    timeout = 10s
}

fireEvent : Action {
    name = "fireEvent"
    parameters = [collectionInput, idInput, eventInput, argsInput]
    transport = fire
}

collectionInput : Parameter {
    name = "collection"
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
    valueType = "ui::FormDraft" # S-2
}
