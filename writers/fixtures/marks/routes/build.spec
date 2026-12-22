spec 0.1

# The build and the default route table of the tasks of the marks page.

marks : Build {
    sources = ["../../jsx/marks/transport.spec"]
}

taskList : Route {
    build = marks
    method = GET
    path = "/api/tasks"
    target = "list Task"
}

taskShow : Route {
    build = marks
    method = GET
    path = "/api/tasks/{id}"
    target = "show Task"
}

taskFire : Route {
    build = marks
    method = POST
    path = "/api/tasks/{id}/{event}"
    target = "fire Task"
}

taskAsk : Route {
    build = marks
    method = GET
    path = "/api/tasks/{id}/queries/{query}"
    target = "ask Task"
}

taskAskBody : Route {
    build = marks
    method = POST
    path = "/api/tasks/{id}/queries/{query}"
    target = "ask Task"
}
