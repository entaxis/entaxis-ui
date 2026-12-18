spec 0.1

# The build of the synthetic machine service ../transport.spec, and its
# route table: the default table of its API, as `spec routes --default
# --build machine` prints it for the type Article and its Api, which the
# machine page of the writer's tests is built on (records/console-design.md
# D160): the page's service types are the types the table's targets name.

machine : Build {
    sources = ["../transport.spec"]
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
