spec 0.1

# The served build of todo.spec, whose table routes.spec declares, and the
# profile `moved`, which moves the service's API from /api/todotasks to
# /api/todos (spec docs/routes.md §5): the five paths of the table here, and
# the collection the Go service serves in moved.spec, since the Go service
# serves the default table of the model's collections until it is built from
# a table (spec docs/routes.md §8.2, table-not-served). A console's Build
# names `todo` in routesOf and calls the table of the active profile
# (records/console-design.md D110).

todo : Build {
    sources = ["todo.spec", "moved.spec"]
}

moved {
    todoTaskList {
        path = "/api/todos"
    }

    todoTaskShow {
        path = "/api/todos/{id}"
    }

    todoTaskFire {
        path = "/api/todos/{id}/{event}"
    }

    todoTaskAsk {
        path = "/api/todos/{id}/queries/{query}"
    }

    todoTaskAskBody {
        path = "/api/todos/{id}/queries/{query}"
    }
}
