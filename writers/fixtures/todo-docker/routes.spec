spec 0.1

# The HTTP routes of the service of `todo` (docs/routes.md §5), the default
# table that `spec create` writes. Edit a path to move a route: todo.spec,
# its model and its digest stay as they are.

todoTaskList : Route {
    build = todo
    method = GET
    path = "/api/todotasks"
    target = "list TodoTask"
}

todoTaskShow : Route {
    build = todo
    method = GET
    path = "/api/todotasks/{id}"
    target = "show TodoTask"
}

todoTaskFire : Route {
    build = todo
    method = POST
    path = "/api/todotasks/{id}/{event}"
    target = "fire TodoTask"
}

todoTaskAsk : Route {
    build = todo
    method = GET
    path = "/api/todotasks/{id}/queries/{query}"
    target = "ask TodoTask"
}

todoTaskAskBody : Route {
    build = todo
    method = POST
    path = "/api/todotasks/{id}/queries/{query}"
    target = "ask TodoTask"
}
