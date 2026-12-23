spec 0.1

# The build of the synthetic service ../kinds.spec, and its route table: the
# default table, as `spec routes kinds.spec --default --build kinds` prints
# it, which the console of the writer's tests calls (records/console-design.md
# D160). The profile `moved` moves the tickets to /api/requests by the binding
# alone, as that of ../../todo-docker/build.spec moves the tasks.

kinds : Build {
    sources = ["../kinds.spec"]
}

ticketList : Route {
    build = kinds
    method = GET
    path = "/api/tickets"
    target = "list Ticket"
}

ticketShow : Route {
    build = kinds
    method = GET
    path = "/api/tickets/{id}"
    target = "show Ticket"
}

ticketFire : Route {
    build = kinds
    method = POST
    path = "/api/tickets/{id}/{event}"
    target = "fire Ticket"
}

ticketAsk : Route {
    build = kinds
    method = GET
    path = "/api/tickets/{id}/queries/{query}"
    target = "ask Ticket"
}

ticketAskBody : Route {
    build = kinds
    method = POST
    path = "/api/tickets/{id}/queries/{query}"
    target = "ask Ticket"
}

noteList : Route {
    build = kinds
    method = GET
    path = "/api/notes"
    target = "list Note"
}

noteShow : Route {
    build = kinds
    method = GET
    path = "/api/notes/{id}"
    target = "show Note"
}

noteFire : Route {
    build = kinds
    method = POST
    path = "/api/notes/{id}/{event}"
    target = "fire Note"
}

noteAsk : Route {
    build = kinds
    method = GET
    path = "/api/notes/{id}/queries/{query}"
    target = "ask Note"
}

noteAskBody : Route {
    build = kinds
    method = POST
    path = "/api/notes/{id}/queries/{query}"
    target = "ask Note"
}

moved {
    ticketList {
        path = "/api/requests"
    }

    ticketShow {
        path = "/api/requests/{id}"
    }

    ticketFire {
        path = "/api/requests/{id}/{event}"
    }

    ticketAsk {
        path = "/api/requests/{id}/queries/{query}"
    }

    ticketAskBody {
        path = "/api/requests/{id}/queries/{query}"
    }
}
