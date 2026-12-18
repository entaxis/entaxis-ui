spec 0.1

# The served build of todo.spec, whose table routes.spec declares, and the
# profile `moved`, which moves the service's API from /api/todotasks to
# /api/todos by the binding alone (spec docs/routes.md §5): the five paths of
# the table, the model untouched. The profile `renamed` of renamed.spec
# renames the collection in the model too, which the Go service needs until
# it is built from a table (S-16, spec docs/routes.md §8.2,
# `table-not-served`). A console's Build names `todo` in routesOf and calls
# the table of the active profiles (records/console-design.md D160, D163).

todo : Build {
    sources = ["todo.spec", "renamed.spec"]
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
