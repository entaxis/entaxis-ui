spec 0.1

# The build and the default route table of the articles of the machine page.

machine : Build {
    sources = ["../../jsx/machine/service.spec"]
}

articleList : Route {
    build = machine
    method = GET
    path = "/api/articles"
    target = "list Article"
}

articleShow : Route {
    build = machine
    method = GET
    path = "/api/articles/{id}"
    target = "show Article"
}

articleFire : Route {
    build = machine
    method = POST
    path = "/api/articles/{id}/{event}"
    target = "fire Article"
}

articleAsk : Route {
    build = machine
    method = GET
    path = "/api/articles/{id}/queries/{query}"
    target = "ask Article"
}

articleAskBody : Route {
    build = machine
    method = POST
    path = "/api/articles/{id}/queries/{query}"
    target = "ask Article"
}
